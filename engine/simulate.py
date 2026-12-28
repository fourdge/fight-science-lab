"""Symmetric 4-Zone Style State Machine Monte Carlo simulator (v0.3).

Measured rates in fighters/<slug>.yaml are what a fighter does against average opposition
(engine/adjusted_rates.py), so they already contain his usual range, pacing, fatigue and
mid-fight learning. No man fights to his average every night, so each simulated night also draws
how far his output and accuracy stray from it, as widely as real fights stray. Each fighter
is therefore calibrated first: against sports/boxing/league_average.yaml the engine must give
back that fighter's own measured rates. In a real matchup, the zone, fatigue, adaptation and
psychology terms only move output away from those rates, never count them a second time.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset
from engine.schemas import (
    CampEcosystemProfile,
    CampMode,
    FighterProfile,
    VerificationStatus,
    ZoneId,
)
from engine.validate import audit_placeholders

ZONE_ORDER: tuple[ZoneId, ZoneId, ZoneId, ZoneId] = (
    "outer_range",
    "entry_battle",
    "mid_pocket",
    "clinch_reset",
)
ZONE_IDX: dict[ZoneId, int] = {z: i for i, z in enumerate(ZONE_ORDER)}
Z_90 = 1.2815515655446004
ENGINE_VERSION = "0.6.1"

# Calibration runs per lever setting: fixed-point passes and bouts per pass.
CALIBRATION_PASSES = 4
CALIBRATION_BOUTS = 4000
BAND_CALIBRATION_BOUTS = 1000
# Accuracy feeds back on itself through adaptation, so a full step overshoots.
CALIBRATION_STEP = 0.75


@dataclass(frozen=True)
class FighterNorm:
    """Divisors and scales that make a fighter reproduce their own measured rates."""

    volume: tuple[float, ...]  # mean output modifier per round against average opposition
    offense: float  # scale on own connect rate
    defense: float  # scale on opponents' connect rate (1.0 for the league average)
    knockdown: float  # scale on shock probability


_NORM_CACHE: dict[str, FighterNorm] = {}


def _norm_ppf(p: np.ndarray) -> np.ndarray:
    """High-precision Acklam rational approximation of standard normal inverse CDF (<1e-9 error)."""
    p = np.clip(p, 1e-12, 1.0 - 1e-12)
    a = np.array(
        [
            -3.969683028665376e01,
            2.209460984245205e02,
            -2.759285104469687e02,
            1.383577518672690e02,
            -3.066479806614716e01,
            2.506628277459239e00,
        ]
    )
    b = np.array(
        [
            -5.447609879822406e01,
            1.615858368580409e02,
            -1.556989798598866e02,
            6.680131188771972e01,
            -1.328068155288572e01,
        ]
    )
    c = np.array(
        [
            -7.784894002430293e-03,
            -3.223964580411365e-01,
            -2.400758277161838e00,
            -2.549732539343734e00,
            4.374664141464968e00,
            2.938163982698783e00,
        ]
    )
    d = np.array(
        [
            7.784695709041462e-03,
            3.224671290700398e-01,
            2.445134137142996e00,
            3.754408661907416e00,
        ]
    )
    p_low = 0.02425
    p_high = 1.0 - p_low
    x = np.zeros_like(p, dtype=np.float64)

    low_mask = p < p_low
    if np.any(low_mask):
        q = np.sqrt(-2.0 * np.log(p[low_mask]))
        x[low_mask] = (
            ((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]
        ) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)

    mid_mask = (~low_mask) & (p <= p_high)
    if np.any(mid_mask):
        q = p[mid_mask] - 0.5
        r = q * q
        x[mid_mask] = (
            ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q)
            / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
        )

    high_mask = p > p_high
    if np.any(high_mask):
        q = np.sqrt(-2.0 * np.log(1.0 - p[high_mask]))
        x[high_mask] = -(
            ((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]
        ) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)

    return x


def _lever_map(
    dataset: RepoDataset, overrides: dict[str, float] | None = None
) -> dict[str, float]:
    """Build flat float lever map from SHELF P50 medians with optional overrides."""
    values = {lv.id: float(lv.p50) for lv in dataset.parameters.shared_levers}
    if overrides:
        for key, val in overrides.items():
            if key not in values:
                raise KeyError(f"Unknown shared lever override: '{key}'")
            values[key] = float(val)
    return values


def _full_config_hash(
    dataset: RepoDataset,
    fighter_a: FighterProfile,
    fighter_b: FighterProfile,
    camp_a: CampEcosystemProfile | None,
    camp_b: CampEcosystemProfile | None,
    lever_values: dict[str, float],
    seed: int,
    num_bouts: int,
    camp_mode: str,
) -> str:
    """Hash ALL input layers (fighters, stance matrix, camps, levers, seed) so no edit escapes provenance."""
    payload = {
        "engine_version": ENGINE_VERSION,
        "seed": seed,
        "num_bouts": num_bouts,
        "camp_mode": camp_mode,
        "fighter_a": fighter_a.model_dump(mode="json"),
        "fighter_b": fighter_b.model_dump(mode="json"),
        "camp_a": camp_a.model_dump(mode="json") if camp_a else None,
        "camp_b": camp_b.model_dump(mode="json") if camp_b else None,
        "stance_matrix": dataset.stance_matrix.model_dump(mode="json"),
        "league_average": dataset.league_average.model_dump(mode="json"),
        "levers": dict(sorted(lever_values.items())),
    }
    encoded = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()[:12]


def _extract_fighter_scalars(
    fighter: FighterProfile,
    league: FighterProfile,
) -> dict[str, float]:
    """Convert measured FighterProfile YAML fields into normalized simulation rates."""
    eb = fighter.empirical_baselines
    bio = fighter.biometrics
    tr = fighter.tactical_traits
    injury = float(tr.injury_output_multiplier)

    thrown_per_round = float(eb.punches_thrown_per_round.value) * injury
    connect_rate = float(eb.total_connect_pct.value) / 100.0
    power_rate = float(eb.power_connect_pct.value) / 100.0
    opp_connect_rate = float(eb.opponent_connect_pct.value) / 100.0
    opp_thrown = float(eb.opponent_punches_thrown_per_round.value)
    body_share = float(eb.body_shot_share_of_landed.value)
    retention = float(eb.late_round_output_retention_ratio.value)
    kd_rate_12 = float(eb.knockdown_rate_per_12_rounds.value) * injury

    ref_thrown = float(league.empirical_baselines.punches_thrown_per_round.value)
    ref_connect = float(league.empirical_baselines.total_connect_pct.value) / 100.0

    # Volume pressure index centered at 0 for a reference fighter
    pressure_index = (thrown_per_round - ref_thrown) / ref_thrown
    # Counter/precision index centered at 0
    precision_index = (connect_rate - ref_connect) / 0.12

    return {
        "height_cm": float(bio.height_cm.value),
        "reach_cm": float(bio.reach_cm.value),
        "thrown_per_round": thrown_per_round,
        "connect_rate": connect_rate,
        "power_rate": power_rate,
        "opp_connect_rate": opp_connect_rate,
        "opp_thrown": opp_thrown,
        "body_share": body_share,
        "retention": retention,
        "kd_rate_12": kd_rate_12,
        "pressure_index": pressure_index,
        "precision_index": precision_index,
        "feint_branches": float(tr.feint_branch_complexity) * (0.55 + 0.45 * injury),
        "download_skill": float(tr.perceptual_download_skill),
        "guard_filter": float(tr.guard_entropy_filter),
        "composure": float(tr.crisis_composure),
        "durability": float(tr.durability_index),
    }


def _camp_scalars(
    camp: CampEcosystemProfile | None, camp_mode: CampMode
) -> tuple[float, float, float]:
    """Return (readiness_ceiling, corner_bandwidth, extra_variance_sigma)."""
    if camp is None:
        return (1.0, 1.0, 0.0)
    eff = camp.camp_modes[camp_mode]
    return (
        float(eff.readiness_ceiling_mult),
        float(eff.corner_adaptation_bandwidth),
        float(eff.outcome_variance_sigma),
    )


def _output_curve(retention: float, rounds: int) -> np.ndarray:
    """Per-round share of average output, falling smoothly so R9-12 / R1-4 = retention."""
    curve = retention ** (np.arange(rounds, dtype=np.float64) / 8.0)
    return curve / curve.mean()


def _night(sigma: float, luck: np.ndarray) -> np.ndarray:
    """Tonight's multiplier on a rate. It averages 1, so the spread moves no one's mean."""
    return np.exp(sigma * luck - 0.5 * sigma**2)


def _calibrate(
    dataset: RepoDataset,
    fighter: FighterProfile,
    overrides: dict[str, float] | None,
    *,
    num_bouts: int,
    league_norm: FighterNorm | None,
) -> FighterNorm:
    """Solve the scales that return a fighter's measured rates against average opposition.

    With league_norm=None the fighter is the league average itself, facing a copy. The
    volume scale is solved inside each run, round by round; the rest by repeated runs.
    """
    cfg = dataset.parameters.simulation_config
    rival = dataset.league_average
    parts = (
        fighter.model_dump_json(),
        rival.model_dump_json(),
        dataset.stance_matrix.model_dump_json(),
        json.dumps(sorted(_lever_map(dataset, overrides).items())),
        f"{cfg.seed}|{cfg.rounds}|{cfg.judges}|{num_bouts}|{league_norm is None}",
    )
    key = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()
    if key in _NORM_CACHE:
        return _NORM_CACHE[key]

    me = _extract_fighter_scalars(fighter, rival)
    curve = _output_curve(me["retention"], cfg.rounds)
    norm = FighterNorm((1.0,) * cfg.rounds, 1.0, 1.0, 1.0)
    weight = 1.0
    for _ in range(CALIBRATION_PASSES):
        seen: dict[str, Any] = {"weight": weight, "mirror": league_norm is None}
        run_monte_carlo(
            dataset,
            fighter_a=fighter,
            fighter_b=rival,
            overrides=overrides,
            seed=cfg.seed + 7919,
            num_bouts=num_bouts,
            norms=(norm, league_norm or norm),
            probe=seen,
        )
        # Early rounds are fought more often than late ones, so weight by rounds fought.
        fought = np.array(seen["fought"], dtype=np.float64)
        next_weight = float(np.sum(curve * fought) / np.sum(fought))
        landed, absorbed = seen["connect_a"], seen["connect_b"]
        if league_norm is None:
            landed = 0.5 * (landed + absorbed)
        norm = FighterNorm(
            volume=tuple(m * weight for m in seen["modifier_a"]),
            offense=norm.offense * (me["connect_rate"] / landed) ** CALIBRATION_STEP,
            defense=1.0
            if league_norm is None
            else norm.defense * (me["opp_connect_rate"] / absorbed) ** CALIBRATION_STEP,
            knockdown=norm.knockdown
            * float(np.clip(me["kd_rate_12"] / max(1e-6, seen["knockdowns_12_a"]), 0.05, 20.0)),
        )
        weight = next_weight
    _NORM_CACHE[key] = norm
    return norm


def matchup_norms(
    dataset: RepoDataset,
    fighter_a: FighterProfile,
    fighter_b: FighterProfile,
    overrides: dict[str, float] | None = None,
    *,
    num_bouts: int = CALIBRATION_BOUTS,
) -> tuple[FighterNorm, FighterNorm]:
    """Calibrate both corners at one lever setting.

    Recalibrating at every lever setting is deliberate: the measured rates are data, so a
    lever may change how a matchup bends them but not what they were.
    """
    league = _calibrate(
        dataset, dataset.league_average, overrides, num_bouts=num_bouts, league_norm=None
    )
    a, b = (
        _calibrate(dataset, f, overrides, num_bouts=num_bouts, league_norm=league)
        for f in (fighter_a, fighter_b)
    )
    return a, b


def run_monte_carlo(
    dataset: RepoDataset,
    *,
    fighter_a: FighterProfile | None = None,
    fighter_b: FighterProfile | None = None,
    camp_a: CampEcosystemProfile | None = None,
    camp_b: CampEcosystemProfile | None = None,
    overrides: dict[str, float] | None = None,
    seed: int | None = None,
    num_bouts: int | None = None,
    camp_mode: CampMode | None = None,
    forced_shock_round_on_a: int | None = None,
    forced_shock_round_on_b: int | None = None,
    norms: tuple[FighterNorm, FighterNorm] | None = None,
    probe: dict[str, Any] | None = None,
    night_seed: tuple[int, int] | None = None,
    stuck_b: tuple[int, int] | None = None,
    hurt_b: tuple[int, bool] | None = None,
) -> dict[str, Any]:
    """Run deterministic N-bout 12-round simulation on the symmetric 4-Zone State Machine.

    Slot A and Slot B pass through identical mathematical equations; identical fighters
    produce symmetric ~50/50 results and swapping Slot A <-> Slot B mirrors all outcomes.

    Three what-ifs for the film, off unless given. `night_seed` replaces the draw of how good each
    man's night is and nothing else. `stuck_b` is (a round, how many): from that round Slot B learns
    nothing new for that many rounds, then carries on from where he was. `hurt_b` is (a round, whether):
    in that round an ordinary hurting shot lands on Slot B in every fight, or in none. Unlike
    `forced_shock_round_on_b` it is no harder than usual and the judges give it nothing extra.
    """
    fa = fighter_a or dataset.fighter_a
    fb = fighter_b or dataset.fighter_b
    ca = camp_a if fighter_a is not None else dataset.camp_a
    cb = camp_b if fighter_b is not None else dataset.camp_b

    cfg = dataset.parameters.simulation_config
    n_bouts = int(num_bouts if num_bouts is not None else cfg.num_bouts)
    n_rounds = int(cfg.rounds)
    n_judges = int(cfg.judges)
    run_seed = int(seed if seed is not None else cfg.seed)
    active_camp_mode: CampMode = camp_mode if camp_mode is not None else cfg.camp_mode

    levers = _lever_map(dataset, overrides)
    stance_data = dataset.stance_matrix
    consts = stance_data.constants
    n_exchanges = int(consts.exchanges_per_round)
    zone_map = stance_data.zone_map()
    mode_map = stance_data.mode_map()

    sa = _extract_fighter_scalars(fa, dataset.league_average)
    sb = _extract_fighter_scalars(fb, dataset.league_average)
    league = _extract_fighter_scalars(dataset.league_average, dataset.league_average)
    norm_a, norm_b = norms or matchup_norms(dataset, fa, fb, overrides)
    curve_a = _output_curve(sa["retention"], n_rounds)
    curve_b = _output_curve(sb["retention"], n_rounds)
    open_stance = fa.stance != fb.stance

    mode_a_def = mode_map[fa.mode_against(fb.stance)]
    mode_b_def = mode_map[fb.mode_against(fa.stance)]
    mode_a_sw = mode_map[fa.open_stance_switch_mode] if fa.open_stance_switch_mode else mode_a_def
    mode_b_sw = mode_map[fb.open_stance_switch_mode] if fb.open_stance_switch_mode else mode_b_def
    can_switch_a = open_stance and fa.open_stance_switch_mode is not None and (
        fa.open_stance_switch_mode != mode_a_def.mode_id
    )
    can_switch_b = open_stance and fb.open_stance_switch_mode is not None and (
        fb.open_stance_switch_mode != mode_b_def.mode_id
    )

    # Extract 4x4 base transition matrix & symmetric zone physics
    base_T = np.zeros((4, 4), dtype=np.float64)
    z_vol = np.zeros(4, dtype=np.float64)
    z_acc = np.zeros(4, dtype=np.float64)
    z_shock = np.zeros(4, dtype=np.float64)
    z_reach_w = np.zeros(4, dtype=np.float64)
    z_press_w = np.zeros(4, dtype=np.float64)
    z_cnt_w = np.zeros(4, dtype=np.float64)
    z_exert = np.zeros(4, dtype=np.float64)

    for z_idx, z_id in enumerate(ZONE_ORDER):
        z_spec = zone_map[z_id]
        for next_idx, next_id in enumerate(ZONE_ORDER):
            base_T[z_idx, next_idx] = float(z_spec.base_transition_probs[next_id])
        m = z_spec.mechanics
        z_vol[z_idx] = m.volume_mult
        z_acc[z_idx] = m.accuracy_mult
        z_shock[z_idx] = m.power_shock_mult
        z_reach_w[z_idx] = m.reach_advantage_weight
        z_press_w[z_idx] = m.pressure_advantage_weight
        z_cnt_w[z_idx] = m.counter_advantage_weight
        z_exert[z_idx] = m.exertion_mult

    rng = np.random.default_rng(run_seed)

    # Layer 4: Symmetric camp readiness, corner bandwidth, and stress-buffered variance
    ceil_a, bw_a, camp_sig_a = _camp_scalars(ca, active_camp_mode)
    ceil_b, bw_b, camp_sig_b = _camp_scalars(cb, active_camp_mode)

    buffer_gain = max(0.4, levers["camp_stress_buffer_gain"])
    base_bout_sigma = 0.045  # Natural fight-night readiness spread active in all camp modes
    readiness_a = np.clip(
        ceil_a + rng.normal(0.0, (base_bout_sigma + camp_sig_a) / buffer_gain, size=n_bouts),
        0.82,
        1.14,
    )
    readiness_b = np.clip(
        ceil_b + rng.normal(0.0, (base_bout_sigma + camp_sig_b) / buffer_gain, size=n_bouts),
        0.82,
        1.14,
    )

    # How far each man strays from his rates tonight. This luck has its own stream, so it never
    # reshuffles the rest. Calibration keeps it on: men tuned on one average night faded too little late.
    luck_out_a, luck_out_b, luck_acc_a, luck_acc_b = np.random.default_rng(
        night_seed or (run_seed, 1)
    ).standard_normal((4, n_bouts))
    out_sig, acc_sig = float(consts.night_output_sigma), float(consts.night_accuracy_sigma)
    night_out_a, night_out_b = _night(out_sig, luck_out_a), _night(out_sig, luck_out_b)

    corner_gain = levers["corner_synergy_adaptation_gain"]
    eff_bw_a = np.clip(corner_gain * bw_a, 0.50, 1.50)
    eff_bw_b = np.clip(corner_gain * bw_b, 0.50, 1.50)

    # Per-bout adaptation speed variation so open-stance mode switches occur across bouts organically
    adapt_noise_a = np.clip(rng.normal(1.0, 0.22, size=n_bouts), 0.45, 1.65)
    adapt_noise_b = np.clip(rng.normal(1.0, 0.22, size=n_bouts), 0.45, 1.65)
    switched_a = np.zeros(n_bouts, dtype=bool)
    switched_b = np.zeros(n_bouts, dtype=bool)
    switch_round_a = np.zeros(n_bouts, dtype=np.int16)
    switch_round_b = np.zeros(n_bouts, dtype=np.int16)

    # Reach & height physical differentials (symmetric: A - B = -(B - A))
    reach_adv_a = (sa["reach_cm"] - sb["reach_cm"]) / 16.0
    reach_adv_b = -reach_adv_a
    height_adv_a = (sa["height_cm"] - sb["height_cm"]) / 20.0
    height_adv_b = -height_adv_a

    # 3 distinct judges with non-collinear weights: (clean_power_impact, effective_volume, defensive_control)
    judge_weights = np.array(
        [
            [0.54, 0.16, 0.30],  # Judge 1: Clean power & defensive craft
            [0.36, 0.34, 0.30],  # Judge 2: Balanced
            [0.24, 0.52, 0.24],  # Judge 3: Effective volume / aggression
            [0.44, 0.26, 0.30],
            [0.32, 0.42, 0.26],
        ],
        dtype=np.float64,
    )[:n_judges]

    active = np.ones(n_bouts, dtype=bool)
    load_a = np.zeros(n_bouts, dtype=np.float64)
    load_b = np.zeros(n_bouts, dtype=np.float64)
    dmg_a = np.zeros(n_bouts, dtype=np.float64)
    dmg_b = np.zeros(n_bouts, dtype=np.float64)
    # Multi-round shock/knockdown carryover impairment & previous-round shock event indicator
    impair_a = np.zeros(n_bouts, dtype=np.float64)
    impair_b = np.zeros(n_bouts, dtype=np.float64)
    prev_shock_flag_a = np.zeros(n_bouts, dtype=np.float64)
    prev_shock_flag_b = np.zeros(n_bouts, dtype=np.float64)

    scores_a = np.zeros((n_bouts, n_judges), dtype=np.int32)
    scores_b = np.zeros((n_bouts, n_judges), dtype=np.int32)
    perceived_diff_a = np.zeros(n_bouts, dtype=np.float64)  # >0 A leads, <0 B leads

    winner = np.zeros(n_bouts, dtype=np.int8)  # 1=A, -1=B, 0=Draw
    method = np.zeros(n_bouts, dtype=np.int8)  # 1=KO/TKO, 2=UD, 3=MD, 4=SD, 5=Draw
    stoppage_round = np.zeros(n_bouts, dtype=np.int16)

    kd_scored_by_a = np.zeros(n_bouts, dtype=np.int32)
    kd_scored_by_b = np.zeros(n_bouts, dtype=np.int32)
    crises_on_a = np.zeros(n_bouts, dtype=np.int32)
    crises_on_b = np.zeros(n_bouts, dtype=np.int32)
    total_thrown_a = np.zeros(n_bouts, dtype=np.float64)
    total_thrown_b = np.zeros(n_bouts, dtype=np.float64)
    total_landed_a = np.zeros(n_bouts, dtype=np.float64)
    total_landed_b = np.zeros(n_bouts, dtype=np.float64)
    total_body_a = np.zeros(n_bouts, dtype=np.float64)
    total_body_b = np.zeros(n_bouts, dtype=np.float64)
    rounds_completed = np.zeros(n_bouts, dtype=np.int32)

    overall_zone_counts = np.zeros(4, dtype=np.float64)
    round_trajectory: list[dict[str, Any]] = []
    phase_wins = {
        "early_r1_r4": {"a": 0.0, "b": 0.0, "even": 0.0, "rounds": 0},
        "middle_r5_r8": {"a": 0.0, "b": 0.0, "even": 0.0, "rounds": 0},
        "late_r9_r12": {"a": 0.0, "b": 0.0, "even": 0.0, "rounds": 0},
    }

    majority_needed = (n_judges // 2) + 1
    exec_sig = float(consts.round_execution_sigma)
    judge_sig = float(consts.judge_observation_sigma)

    for r in range(1, n_rounds + 1):
        t = float(r - 1)

        # Fixed-shape CRN draws for round r (symmetric draws for A and B)
        u_zone = rng.random(size=(n_bouts, n_exchanges))
        noise_a = rng.normal(0.0, exec_sig, size=n_bouts)
        noise_b = rng.normal(0.0, exec_sig, size=n_bouts)
        u_shock_on_b = rng.random(size=n_bouts)
        u_shock_on_a = rng.random(size=n_bouts)
        sev_on_b = rng.uniform(0.70, 1.30, size=n_bouts)
        sev_on_a = rng.uniform(0.70, 1.30, size=n_bouts)
        u_kd_on_b = rng.random(size=n_bouts)
        u_kd_on_a = rng.random(size=n_bouts)
        u_ko_on_b = rng.random(size=n_bouts)
        u_ko_on_a = rng.random(size=n_bouts)
        judge_noise = rng.normal(0.0, judge_sig, size=(n_bouts, n_judges))

        # 1. Perceptual Adaptation (Bayesian Downloading scaled by Corner Synergy)
        adapt_a = 1.0 - np.exp(
            -levers["adaptation_learning_slope"] * sa["download_skill"] * eff_bw_a * adapt_noise_a * t
        )
        t_b = t
        if stuck_b is not None and r >= stuck_b[0]:
            t_b = max(t - stuck_b[1], stuck_b[0] - 2.0)
        adapt_b = 1.0 - np.exp(
            -levers["adaptation_learning_slope"] * sb["download_skill"] * eff_bw_b * adapt_noise_b * t_b
        )

        # Per-bout dynamic open-stance guard switch (no longer synchronized across all 10,000 bouts!)
        if can_switch_a and r >= consts.open_stance_switch_min_round:
            newly_a = (~switched_a) & (adapt_a >= consts.open_stance_switch_threshold)
            switch_round_a = np.where(newly_a, r, switch_round_a)
            switched_a = switched_a | newly_a
        if can_switch_b and r >= consts.open_stance_switch_min_round:
            newly_b = (~switched_b) & (adapt_b >= consts.open_stance_switch_threshold)
            switch_round_b = np.where(newly_b, r, switch_round_b)
            switched_b = switched_b | newly_b

        # Per-bout active tactical mode coefficients (vectorized)
        p_bias_a = np.where(switched_a, mode_a_sw.pocket_entry_bias, mode_a_def.pocket_entry_bias)
        p_bias_b = np.where(switched_b, mode_b_sw.pocket_entry_bias, mode_b_def.pocket_entry_bias)
        o_bias_a = np.where(switched_a, mode_a_sw.outer_range_bias, mode_a_def.outer_range_bias)
        o_bias_b = np.where(switched_b, mode_b_sw.outer_range_bias, mode_b_def.outer_range_bias)
        c_bias_a = np.where(switched_a, mode_a_sw.clinch_reset_bias, mode_a_def.clinch_reset_bias)
        c_bias_b = np.where(switched_b, mode_b_sw.clinch_reset_bias, mode_b_def.clinch_reset_bias)
        exp_a = np.where(
            switched_a, mode_a_sw.open_stance_straight_exposure, mode_a_def.open_stance_straight_exposure
        ) if open_stance else np.zeros(n_bouts)
        exp_b = np.where(
            switched_b, mode_b_sw.open_stance_straight_exposure, mode_b_def.open_stance_straight_exposure
        ) if open_stance else np.zeros(n_bouts)
        cnt_bonus_a = np.where(
            switched_a, mode_a_sw.counter_precision_bonus, mode_a_def.counter_precision_bonus
        )
        cnt_bonus_b = np.where(
            switched_b, mode_b_sw.counter_precision_bonus, mode_b_def.counter_precision_bonus
        )
        pwr_bonus_a = np.where(
            switched_a, mode_a_sw.pocket_power_bonus, mode_a_def.pocket_power_bonus
        )
        pwr_bonus_b = np.where(
            switched_b, mode_b_sw.pocket_power_bonus, mode_b_def.pocket_power_bonus
        )

        # 2. Hick's Law Choice Entropy (routed STRICTLY into 4-zone transitions!)
        prune_a_by_b = np.clip(0.55 * sb["guard_filter"] * adapt_b + 0.10 * switched_b, 0.0, 0.78)
        prune_b_by_a = np.clip(0.55 * sa["guard_filter"] * adapt_a + 0.10 * switched_a, 0.0, 0.78)
        n_eff_a = np.maximum(1.0, sa["feint_branches"] * (1.0 - prune_a_by_b))
        n_eff_b = np.maximum(1.0, sb["feint_branches"] * (1.0 - prune_b_by_a))
        hick_bits_a = np.log2(1.0 + n_eff_a)
        hick_bits_b = np.log2(1.0 + n_eff_b)
        # Centered around 1.65 bits (baseline ~2.1 options)
        overload_a = np.maximum(0.0, hick_bits_a - 1.65)
        overload_b = np.maximum(0.0, hick_bits_b - 1.65)

        # 3. Symmetric Prospect Theory Scorecard Modulation (active for whichever fighter trails/leads!)
        trailing_a = np.clip(-perceived_diff_a, 0.0, 3.0) / 3.0
        leading_a = np.clip(perceived_diff_a, 0.0, 3.0) / 3.0
        trailing_b = leading_a
        leading_b = trailing_a

        prospect_gain = levers["prospect_scorecard_risk_gain"]
        risk_push_a = prospect_gain * trailing_a
        risk_lock_a = prospect_gain * leading_a
        risk_push_b = prospect_gain * trailing_b
        risk_lock_b = prospect_gain * leading_b

        # 4. Central Governor Fatigue Throttle (own output + absorbed body shots!)
        fat_gain = levers["central_governor_fatigue_gain"]
        fatigue_a = np.exp(-fat_gain * load_a / max(0.5, sa["retention"]))
        fatigue_b = np.exp(-fat_gain * load_b / max(0.5, sb["retention"]))

        # 5. SYMMETRIC 4-ZONE STYLE STATE MACHINE (10 sequential Markov exchanges per round)
        # Hick overload acts only here. Other levers also act on accuracy, fatigue or damage.
        hick_gain = levers["hick_overload_breach_gain"]
        clinch_gain = levers["crisis_composure_clinch_gain"]

        # Who wants pocket vs outer_range? Both fighters symmetrically contribute!
        pocket_drive = (
            hick_gain * (overload_a + overload_b)
            + 0.45 * (p_bias_a + p_bias_b)
            + 0.35 * (risk_push_a + risk_push_b)
            + 0.25 * (exp_a + exp_b)
            - 0.30 * (adapt_a * (o_bias_a > 0) + adapt_b * (o_bias_b > 0))
            - 0.22 * ((1.0 - fatigue_a) + (1.0 - fatigue_b))
        )
        outer_drive = (
            0.48 * (o_bias_a + o_bias_b)
            + 0.36 * (adapt_a * (o_bias_a >= 0) + adapt_b * (o_bias_b >= 0))
            + 0.35 * (risk_lock_a + risk_lock_b)
            + 0.20 * abs(reach_adv_a)
            - 0.25 * hick_gain * (overload_a + overload_b)
        )
        # MONOTONIC COMPOSURE FIX: prev_shock_flag_i * composure_i strictly increases with composure!
        clinch_drive = (
            0.45 * (c_bias_a + c_bias_b)
            + 0.26 * (risk_lock_a + risk_lock_b)
            + 0.22 * (adapt_a * (c_bias_a > 0) + adapt_b * (c_bias_b > 0))
            + clinch_gain * (
                prev_shock_flag_a * sa["composure"] + prev_shock_flag_b * sb["composure"]
            )
            + 0.14 * (abs(height_adv_a) * 0.5)
        )

        T = np.broadcast_to(base_T, (n_bouts, 4, 4)).copy()
        T[:, :, 0] *= np.clip(1.0 + outer_drive, 0.35, 2.40)[:, None]
        T[:, :, 1] *= np.clip(1.0 + 0.22 * (pocket_drive + outer_drive), 0.50, 1.90)[:, None]
        T[:, :, 2] *= np.clip(1.0 + 1.25 * pocket_drive, 0.18, 2.80)[:, None]
        T[:, :, 3] *= np.clip(1.0 + 1.15 * clinch_drive, 0.28, 2.80)[:, None]
        T /= np.sum(T, axis=2, keepdims=True)
        T_cdf = np.cumsum(T, axis=2)
        T_cdf[:, :, 3] = 1.0

        curr_zone = np.zeros(n_bouts, dtype=np.int32)
        zone_visits = np.zeros((n_bouts, 4), dtype=np.float64)
        bout_idx = np.arange(n_bouts)
        for ex in range(n_exchanges):
            cdf_row = T_cdf[bout_idx, curr_zone]
            u = u_zone[:, ex : ex + 1]
            curr_zone = np.clip(np.sum(u > cdf_row, axis=1).astype(np.int32), 0, 3)
            zone_visits[bout_idx, curr_zone] += 1.0

        zone_frac = zone_visits / float(n_exchanges)

        # Zone-weighted symmetric physics scalars
        zf_vol = zone_frac @ z_vol
        zf_acc = zone_frac @ z_acc
        zf_shock = zone_frac @ z_shock
        zf_reach = zone_frac @ z_reach_w
        zf_press = zone_frac @ z_press_w
        zf_cnt = zone_frac @ z_cnt_w
        zf_exert = zone_frac @ z_exert
        pocket_frac = zone_frac[:, ZONE_IDX["mid_pocket"]]
        outer_clinch_frac = zone_frac[:, ZONE_IDX["outer_range"]] + zone_frac[:, ZONE_IDX["clinch_reset"]]

        # 6. ZONE-DRIVEN PUNCH OUTPUT ENGINE (Thrown, Landed, Power, Body — 100% Symmetric!)
        # Knockdown carryover impairs output & accuracy until recovered. The measured pace
        # and late-round fade set the level; the modifiers only bend it for this matchup.
        impair_pen_a = np.clip(1.0 - 0.24 * impair_a, 0.58, 1.0)
        impair_pen_b = np.clip(1.0 - 0.24 * impair_b, 0.58, 1.0)

        modifier_a = (
            readiness_a
            * fatigue_a
            * impair_pen_a
            * zf_vol
            * (1.0 + 0.18 * risk_push_a - 0.12 * risk_lock_a + 0.18 * noise_a)
        )
        modifier_b = (
            readiness_b
            * fatigue_b
            * impair_pen_b
            * zf_vol
            * (1.0 + 0.18 * risk_push_b - 0.12 * risk_lock_b + 0.18 * noise_b)
        )
        volume_a, volume_b = norm_a.volume[r - 1], norm_b.volume[r - 1]
        if probe is not None:
            # In a calibration run, this round's scale is whatever makes its mean output right.
            mean_a = float(np.mean(modifier_a[active])) if active.any() else 1.0
            probe.setdefault("modifier_a", []).append(mean_a)
            if "weight" in probe:
                volume_a = mean_a * probe["weight"]
            if probe.get("mirror"):
                volume_b = float(np.mean(modifier_b[active])) * probe["weight"]
        # Output: own pace x how much this opponent lets men throw, relative to average.
        level_a = sa["thrown_per_round"] * sb["opp_thrown"] / league["thrown_per_round"]
        level_b = sb["thrown_per_round"] * sa["opp_thrown"] / league["thrown_per_round"]
        level_a *= curve_a[r - 1] / volume_a
        level_b *= curve_b[r - 1] / volume_b
        thrown_a = np.clip(level_a * modifier_a * night_out_a, 4.0, 160.0)
        thrown_b = np.clip(level_b * modifier_b * night_out_b, 4.0, 160.0)

        # Connect rate: own accuracy x how easily this opponent is hit, relative to average.
        base_acc_a = sa["connect_rate"] * sb["opp_connect_rate"] / league["connect_rate"]
        base_acc_b = sb["connect_rate"] * sa["opp_connect_rate"] / league["connect_rate"]
        # The accuracy spread is in log-odds; (1 - rate) turns it into a relative one.
        night_acc_a = _night(acc_sig * (1.0 - base_acc_a), luck_acc_a)
        night_acc_b = _night(acc_sig * (1.0 - base_acc_b), luck_acc_b)
        base_acc_a *= norm_a.offense * norm_b.defense
        base_acc_b *= norm_b.offense * norm_a.defense

        zone_edge_a = (
            zf_reach * (reach_adv_a + 0.25 * height_adv_a)
            + zf_press * sa["pressure_index"]
            + zf_cnt * (sa["precision_index"] + cnt_bonus_a)
        )
        zone_edge_b = (
            zf_reach * (reach_adv_b + 0.25 * height_adv_b)
            + zf_press * sb["pressure_index"]
            + zf_cnt * (sb["precision_index"] + cnt_bonus_b)
        )

        # Defense modifier centered around 1.0 (strengthened by adaptation & gain-domain discipline)
        def_mod_b = np.clip(
            (0.90 + 0.22 * adapt_b) * (1.0 - 0.65 * exp_b + 0.14 * risk_lock_b - 0.14 * risk_push_b),
            0.68,
            1.42,
        )
        def_mod_a = np.clip(
            (0.90 + 0.22 * adapt_a) * (1.0 - 0.65 * exp_a + 0.14 * risk_lock_a - 0.14 * risk_push_a),
            0.68,
            1.42,
        )

        acc_a = np.clip(
            base_acc_a
            * night_acc_a
            * zf_acc
            * impair_pen_a
            * (0.92 + 0.18 * adapt_a + 0.20 * zone_edge_a + 0.45 * exp_b + 0.28 * impair_b + 0.28 * noise_a)
            / def_mod_b,
            0.06,
            0.68,
        )
        acc_b = np.clip(
            base_acc_b
            * night_acc_b
            * zf_acc
            * impair_pen_b
            * (0.92 + 0.18 * adapt_b + 0.20 * zone_edge_b + 0.45 * exp_a + 0.28 * impair_a + 0.28 * noise_b)
            / def_mod_a,
            0.06,
            0.68,
        )

        landed_a = thrown_a * acc_a
        landed_b = thrown_b * acc_b

        power_ratio_a = np.clip(sa["power_rate"] / max(0.15, sa["connect_rate"]), 0.70, 1.80)
        power_ratio_b = np.clip(sb["power_rate"] / max(0.15, sb["connect_rate"]), 0.70, 1.80)
        power_a = landed_a * (0.45 * power_ratio_a) * (1.0 + pwr_bonus_a * pocket_frac)
        power_b = landed_b * (0.45 * power_ratio_b) * (1.0 + pwr_bonus_b * pocket_frac)

        body_a = landed_a * sa["body_share"]
        body_b = landed_b * sb["body_share"]

        # 7. Clean-Shot Crisis Events, Knockdowns & Multi-Round Carryover
        kd_base_a = norm_a.knockdown * (0.02 + 0.14 * sa["kd_rate_12"])
        kd_base_b = norm_b.knockdown * (0.02 + 0.14 * sb["kd_rate_12"])

        shock_prob_on_b = np.clip(
            kd_base_a
            * zf_shock
            * (power_a / 11.0)
            * (1.0 + 0.35 * exp_b + 0.30 * impair_b)
            / sb["durability"],
            0.004,
            0.46,
        )
        shock_prob_on_a = np.clip(
            kd_base_b
            * zf_shock
            * (power_b / 11.0)
            * (1.0 + 0.35 * exp_a + 0.30 * impair_a)
            / sa["durability"],
            0.004,
            0.46,
        )

        crisis_on_b = (
            active.copy()
            if (forced_shock_round_on_b is not None and r == forced_shock_round_on_b)
            else (active & (u_shock_on_b < shock_prob_on_b))
        )
        crisis_on_a = (
            active.copy()
            if (forced_shock_round_on_a is not None and r == forced_shock_round_on_a)
            else (active & (u_shock_on_a < shock_prob_on_a))
        )

        if hurt_b is not None and r == hurt_b[0]:
            crisis_on_b = active.copy() if hurt_b[1] else np.zeros(n_bouts, dtype=bool)

        # Severity decreases monotonically with victim's composure
        comp_damp_b = np.clip(1.0 - 0.74 * sb["composure"] * (0.65 + 0.55 * clinch_gain), 0.12, 0.95)
        comp_damp_a = np.clip(1.0 - 0.74 * sa["composure"] * (0.65 + 0.55 * clinch_gain), 0.12, 0.95)

        sev_b = np.where(
            crisis_on_b,
            comp_damp_b * sev_on_b * (0.65 + 0.45 * sa["kd_rate_12"]) * (1.25 if forced_shock_round_on_b == r else 1.0),
            0.0,
        )
        sev_a = np.where(
            crisis_on_a,
            comp_damp_a * sev_on_a * (0.65 + 0.45 * sb["kd_rate_12"]) * (1.25 if forced_shock_round_on_a == r else 1.0),
            0.0,
        )

        crises_on_b += crisis_on_b.astype(np.int32)
        crises_on_a += crisis_on_a.astype(np.int32)

        kd_prob_on_b = np.where(
            crisis_on_b,
            np.clip(0.06 + 0.58 * sev_b + 0.10 * dmg_b + 0.14 * impair_b, 0.0, 0.82),
            0.0,
        )
        kd_prob_on_a = np.where(
            crisis_on_a,
            np.clip(0.06 + 0.58 * sev_a + 0.10 * dmg_a + 0.14 * impair_a, 0.0, 0.82),
            0.0,
        )
        if probe is not None:
            # Expected rather than drawn knockdowns: same mean, far less noise.
            hurt = comp_damp_b * sev_on_b * (0.65 + 0.45 * sa["kd_rate_12"])
            falls = np.clip(0.06 + 0.58 * hurt + 0.10 * dmg_b + 0.14 * impair_b, 0.0, 0.82)
            probe.setdefault("fought", []).append(int(np.sum(active)))
            probe.setdefault("expected_kd", []).append(
                float(np.sum((shock_prob_on_b * falls)[active]))
            )
        kd_on_b = (crisis_on_b & (u_kd_on_b < kd_prob_on_b)).astype(np.int32)
        kd_on_a = (crisis_on_a & (u_kd_on_a < kd_prob_on_a)).astype(np.int32)
        kd_scored_by_a += kd_on_b
        kd_scored_by_b += kd_on_a

        # Update cumulative damage & multi-round knockdown/shock carryover impairment
        dmg_b = np.where(active, dmg_b + 0.015 * power_a + 0.88 * sev_b + 0.45 * kd_on_b, dmg_b)
        dmg_a = np.where(active, dmg_a + 0.015 * power_b + 0.88 * sev_a + 0.45 * kd_on_a, dmg_a)

        decay = float(consts.knockdown_carryover_decay)
        impair_b = np.where(
            active,
            np.clip(decay * impair_b + 0.45 * sev_b + 0.55 * kd_on_b, 0.0, 1.5),
            0.0,
        )
        impair_a = np.where(
            active,
            np.clip(decay * impair_a + 0.45 * sev_a + 0.55 * kd_on_a, 0.0, 1.5),
            0.0,
        )
        # Next round's clinch reflex indicator (pure shock flag, NOT multiplied by (1-c)!)
        prev_shock_flag_b = np.where(active, np.where(crisis_on_b, 1.0, 0.45 * prev_shock_flag_b), 0.0)
        prev_shock_flag_a = np.where(active, np.where(crisis_on_a, 1.0, 0.45 * prev_shock_flag_a), 0.0)

        # Stoppage (KO/TKO) threshold
        ko_prob_on_b = np.where(
            active & ((sev_b > 0.16) | (dmg_b > 2.05) | (kd_on_b > 0)),
            np.clip(
                consts.stoppage_from_damage
                * (0.022 * np.maximum(0.0, dmg_b - 1.65) + 0.24 * np.maximum(0.0, sev_b - 0.24))
                + consts.stoppage_per_knockdown
                * kd_on_b
                * np.clip(1.0 - 0.65 * sb["composure"], 0.20, 0.90),
                0.0,
                0.95,
            ),
            0.0,
        )
        ko_prob_on_a = np.where(
            active & ((sev_a > 0.16) | (dmg_a > 2.05) | (kd_on_a > 0)),
            np.clip(
                consts.stoppage_from_damage
                * (0.022 * np.maximum(0.0, dmg_a - 1.65) + 0.24 * np.maximum(0.0, sev_a - 0.24))
                + consts.stoppage_per_knockdown
                * kd_on_a
                * np.clip(1.0 - 0.65 * sa["composure"], 0.20, 0.90),
                0.0,
                0.95,
            ),
            0.0,
        )

        # Symmetric simultaneous-stoppage tiebreaker (higher KO prob wins if both trigger)
        raw_a_stops_b = active & (u_ko_on_b < ko_prob_on_b)
        raw_b_stops_a = active & (u_ko_on_a < ko_prob_on_a)
        a_stops_b = raw_a_stops_b & (~raw_b_stops_a | (ko_prob_on_b >= ko_prob_on_a))
        b_stops_a = raw_b_stops_a & (~a_stops_b)

        winner = np.where(a_stops_b, 1, np.where(b_stops_a, -1, winner))
        method = np.where(a_stops_b | b_stops_a, 1, method)
        stoppage_round = np.where(a_stops_b | b_stops_a, r, stoppage_round)

        stopped_now = a_stops_b | b_stops_a
        still_fighting = active & (~stopped_now)

        # Track punch totals for active rounds
        total_thrown_a = np.where(active, total_thrown_a + thrown_a, total_thrown_a)
        total_thrown_b = np.where(active, total_thrown_b + thrown_b, total_thrown_b)
        total_landed_a = np.where(active, total_landed_a + landed_a, total_landed_a)
        total_landed_b = np.where(active, total_landed_b + landed_b, total_landed_b)
        total_body_a = np.where(active, total_body_a + body_a, total_body_a)
        total_body_b = np.where(active, total_body_b + body_b, total_body_b)
        rounds_completed = np.where(active, rounds_completed + 1, rounds_completed)

        # 8. 3-Judge 10-Point-Must Scoring on 3 genuinely distinct criteria
        # C0: Clean power impact + crisis/KD shock
        crit_power = (power_a - power_b) / 4.5 + 0.85 * (sev_b - sev_a) + 1.15 * (kd_on_b - kd_on_a)
        if forced_shock_round_on_b == r:
            crit_power = crit_power + 0.90
        if forced_shock_round_on_a == r:
            crit_power = crit_power - 0.90
        # C1: Effective volume / total landed activity
        crit_volume = (landed_a - landed_b) / 7.5 + (thrown_a - thrown_b) / 55.0
        # C2: Defensive precision & ring craft (connect % differential + defensive efficiency)
        crit_defense = (acc_a - acc_b) / 0.18 + 0.25 * (def_mod_a - def_mod_b) * outer_clinch_frac

        judge_margin = (
            crit_power[:, None] * judge_weights[None, :, 0]
            + crit_volume[:, None] * judge_weights[None, :, 1]
            + crit_defense[:, None] * judge_weights[None, :, 2]
            + judge_noise
        )

        a_wins_j = judge_margin > 0.015
        b_wins_j = judge_margin < -0.015
        r_a_pts = np.clip(
            np.where(a_wins_j, 10, np.where(b_wins_j, 9, 10)) - kd_on_a[:, None], 7, 10
        )
        r_b_pts = np.clip(
            np.where(b_wins_j, 10, np.where(a_wins_j, 9, 10)) - kd_on_b[:, None], 7, 10
        )

        scores_a = np.where(still_fighting[:, None], scores_a + r_a_pts, scores_a)
        scores_b = np.where(still_fighting[:, None], scores_b + r_b_pts, scores_b)
        perceived_diff_a = np.where(
            still_fighting, np.median(scores_a - scores_b, axis=1), perceived_diff_a
        )

        # 9. Update Central Governor Load: own output workload + OPPONENT BODY SHOTS LANDED!
        body_tax = float(consts.body_shot_fatigue_weight)
        load_a = np.where(
            still_fighting,
            load_a + 0.125 * (thrown_a / league["thrown_per_round"]) * zf_exert + body_tax * (body_b / 6.0),
            load_a,
        )
        load_b = np.where(
            still_fighting,
            load_b + 0.125 * (thrown_b / league["thrown_per_round"]) * zf_exert + body_tax * (body_a / 6.0),
            load_b,
        )

        # Round-level telemetry
        active_count = max(1, int(np.sum(active)))
        active_zone_mean = (
            np.mean(zone_frac[active], axis=0)
            if np.any(active)
            else np.array([0.25, 0.25, 0.25, 0.25])
        )
        overall_zone_counts += np.sum(zone_frac[active], axis=0)

        j_a_rw = np.sum(r_a_pts > r_b_pts, axis=1)
        j_b_rw = np.sum(r_b_pts > r_a_pts, axis=1)
        a_took_r = (still_fighting & (j_a_rw >= majority_needed)) | a_stops_b
        b_took_r = (still_fighting & (j_b_rw >= majority_needed)) | b_stops_a
        even_r = still_fighting & (~a_took_r) & (~b_took_r)

        a_r_share = float(np.sum(a_took_r)) / active_count
        b_r_share = float(np.sum(b_took_r)) / active_count
        even_r_share = float(np.sum(even_r)) / active_count

        if probe is not None and "trace" in probe:
            probe["trace"].append(
                {
                    "active": active,
                    "finished": stopped_now,
                    "hurt_a": crisis_on_a,
                    "hurt_b": crisis_on_b,
                    "down_a": kd_on_a,
                    "down_b": kd_on_b,
                    "took": a_took_r.astype(np.int8) - b_took_r.astype(np.int8),
                    "thrown": np.stack([thrown_a, thrown_b], axis=1),
                    "landed": np.stack([landed_a, landed_b], axis=1),
                    "switched": np.stack([switched_a, switched_b], axis=1),
                    "zones": zone_frac,
                    "scores": np.stack([scores_a, scores_b], axis=1),
                }
            )

        active = still_fighting

        # Live scorecard leader / stoppage share using TRUE majority rule
        j_a_lead = np.sum(scores_a > scores_b, axis=1)
        j_b_lead = np.sum(scores_b > scores_a, axis=1)
        a_live = (winner == 1) | (active & (j_a_lead >= majority_needed))
        b_live = (winner == -1) | (active & (j_b_lead >= majority_needed))
        draw_live = active & (~a_live) & (~b_live)

        round_trajectory.append(
            {
                "round": r,
                "fighter_a_round_win_share": round(a_r_share, 4),
                "fighter_b_round_win_share": round(b_r_share, 4),
                "even_round_share": round(even_r_share, 4),
                "fighter_a_live_lead_share": round(float(np.mean(a_live)), 4),
                "fighter_b_live_lead_share": round(float(np.mean(b_live)), 4),
                "draw_live_share": round(float(np.mean(draw_live)), 4),
                "fighter_a_adaptation_level": round(float(np.mean(adapt_a)), 4),
                "fighter_b_adaptation_level": round(float(np.mean(adapt_b)), 4),
                "fighter_b_switched_pct": round(float(np.mean(switched_b)), 4),
                "effective_hick_branches_a": round(float(np.mean(n_eff_a)), 3),
                "effective_hick_branches_b": round(float(np.mean(n_eff_b)), 3),
                "hick_bits_a": round(float(np.mean(hick_bits_a)), 3),
                "hick_bits_b": round(float(np.mean(hick_bits_b)), 3),
                "zone_shares": {
                    "outer_range": round(float(active_zone_mean[0]), 4),
                    "entry_battle": round(float(active_zone_mean[1]), 4),
                    "mid_pocket": round(float(active_zone_mean[2]), 4),
                    "clinch_reset": round(float(active_zone_mean[3]), 4),
                },
                "stoppage_rate_in_round": round(float(np.sum(stopped_now)) / n_bouts, 4),
                "crisis_event_rate": round(float(np.sum(crisis_on_a | crisis_on_b)) / active_count, 4),
            }
        )

        phase_key = (
            "early_r1_r4" if r <= 4 else ("middle_r5_r8" if r <= 8 else "late_r9_r12")
        )
        phase_wins[phase_key]["a"] += a_r_share
        phase_wins[phase_key]["b"] += b_r_share
        phase_wins[phase_key]["even"] += even_r_share
        phase_wins[phase_key]["rounds"] += 1

    if probe is not None:
        probe["connect_a"] = float(np.sum(total_landed_a) / np.sum(total_thrown_a))
        probe["connect_b"] = float(np.sum(total_landed_b) / np.sum(total_thrown_b))
        probe["knockdowns_12_a"] = 12.0 * sum(probe["expected_kd"]) / sum(probe["fought"])

    # Finalize decisions using EXACT boxing majority scoring (1-0-2 = Majority Draw!)
    j_a_final = np.sum(scores_a > scores_b, axis=1)
    j_b_final = np.sum(scores_b > scores_a, axis=1)

    a_dec = active & (j_a_final >= majority_needed)
    b_dec = active & (j_b_final >= majority_needed)
    draw_dec = active & (~a_dec) & (~b_dec)

    winner = np.where(a_dec, 1, np.where(b_dec, -1, winner))

    def _decision_code(win_mask: np.ndarray, w_cards: np.ndarray, l_cards: np.ndarray) -> np.ndarray:
        ud = win_mask & (w_cards == n_judges)
        sd = win_mask & (~ud) & (l_cards >= 1)
        md = win_mask & (~ud) & (~sd)
        return np.where(ud, 2, np.where(md, 3, np.where(sd, 4, 0)))

    a_dec_code = _decision_code(a_dec, j_a_final, j_b_final)
    b_dec_code = _decision_code(b_dec, j_b_final, j_a_final)
    method = np.where(a_dec, a_dec_code, np.where(b_dec, b_dec_code, np.where(draw_dec, 5, method)))

    a_ko = int(np.sum((winner == 1) & (method == 1)))
    a_ud = int(np.sum((winner == 1) & (method == 2)))
    a_md = int(np.sum((winner == 1) & (method == 3)))
    a_sd = int(np.sum((winner == 1) & (method == 4)))
    a_dec_cnt = a_ud + a_md + a_sd

    b_ko = int(np.sum((winner == -1) & (method == 1)))
    b_ud = int(np.sum((winner == -1) & (method == 2)))
    b_md = int(np.sum((winner == -1) & (method == 3)))
    b_sd = int(np.sum((winner == -1) & (method == 4)))
    b_dec_cnt = b_ud + b_md + b_sd

    draw_cnt = int(np.sum(winner == 0))
    maj_draw_cnt = int(np.sum(draw_dec & ((j_a_final == 1) ^ (j_b_final == 1))))

    if probe is not None:
        probe.update(winner=winner, method=method, stoppage_round=stoppage_round)

    a_win_prob = (a_ko + a_dec_cnt) / n_bouts
    b_win_prob = (b_ko + b_dec_cnt) / n_bouts
    draw_prob = draw_cnt / n_bouts

    completed_mask = method >= 2
    avg_a_card = float(np.mean(scores_a[completed_mask])) if np.any(completed_mask) else 0.0
    avg_b_card = float(np.mean(scores_b[completed_mask])) if np.any(completed_mask) else 0.0

    phase_splits: dict[str, dict[str, float]] = {}
    for pk, bucket in phase_wins.items():
        denom = max(1, bucket["rounds"])
        phase_splits[pk] = {
            "fighter_a_round_win_share": round(bucket["a"] / denom, 4),
            "fighter_b_round_win_share": round(bucket["b"] / denom, 4),
            "even_round_share": round(bucket["even"] / denom, 4),
        }

    total_z = max(1e-9, float(np.sum(overall_zone_counts)))
    zone_occ = {ZONE_ORDER[i]: round(float(overall_zone_counts[i] / total_z), 4) for i in range(4)}

    safe_rds = np.maximum(1, rounds_completed)
    mean_switch_b = (
        round(float(np.mean(switch_round_b[switch_round_b > 0])), 2)
        if np.any(switch_round_b > 0)
        else None
    )

    return {
        "metadata": {
            "engine_version": ENGINE_VERSION,
            "architecture": "symmetric_4_zone_state_machine",
            "matchup_id": dataset.matchup.matchup_id,
            "seed": run_seed,
            "num_bouts": n_bouts,
            "rounds": n_rounds,
            "judges": n_judges,
            "camp_mode": active_camp_mode,
            "fighter_b_median_switch_round": mean_switch_b,
            "fighter_b_switch_rate": round(float(np.mean(switched_b)), 4),
            "config_hash": _full_config_hash(
                dataset, fa, fb, ca, cb, levers, run_seed, n_bouts, active_camp_mode
            ),
        },
        "summary": {
            "fighter_a_win_prob": round(a_win_prob, 6),
            "fighter_b_win_prob": round(b_win_prob, 6),
            "draw_prob": round(draw_prob, 6),
            "majority_draw_prob": round(maj_draw_cnt / n_bouts, 6),
            "fighter_a_ko_prob": round(a_ko / n_bouts, 6),
            "fighter_a_decision_prob": round(a_dec_cnt / n_bouts, 6),
            "fighter_b_ko_prob": round(b_ko / n_bouts, 6),
            "fighter_b_decision_prob": round(b_dec_cnt / n_bouts, 6),
            "decision_breakdown": {
                "fighter_a_ud_prob": round(a_ud / n_bouts, 6),
                "fighter_a_md_prob": round(a_md / n_bouts, 6),
                "fighter_a_sd_prob": round(a_sd / n_bouts, 6),
                "fighter_b_ud_prob": round(b_ud / n_bouts, 6),
                "fighter_b_md_prob": round(b_md / n_bouts, 6),
                "fighter_b_sd_prob": round(b_sd / n_bouts, 6),
            },
            "avg_completed_scorecard": {
                "fighter_a": round(avg_a_card, 2),
                "fighter_b": round(avg_b_card, 2),
            },
        },
        "punch_telemetry": {
            "fighter_a_thrown_per_round": round(float(np.mean(total_thrown_a / safe_rds)), 2),
            "fighter_a_landed_per_round": round(float(np.mean(total_landed_a / safe_rds)), 2),
            "fighter_a_body_per_round": round(float(np.mean(total_body_a / safe_rds)), 2),
            "fighter_b_thrown_per_round": round(float(np.mean(total_thrown_b / safe_rds)), 2),
            "fighter_b_landed_per_round": round(float(np.mean(total_landed_b / safe_rds)), 2),
            "fighter_b_body_per_round": round(float(np.mean(total_body_b / safe_rds)), 2),
        },
        "zone_occupancy": zone_occ,
        "crisis_metrics": {
            "avg_crises_on_b_per_bout": round(float(np.mean(crises_on_b)), 3),
            "avg_crises_on_a_per_bout": round(float(np.mean(crises_on_a)), 3),
            "fighter_a_knockdowns_per_bout": round(float(np.mean(kd_scored_by_a)), 3),
            "fighter_b_knockdowns_per_bout": round(float(np.mean(kd_scored_by_b)), 3),
            "overall_stoppage_prob": round((a_ko + b_ko) / n_bouts, 6),
        },
        "phase_splits": phase_splits,
        "round_trajectory": round_trajectory,
    }


def _sample_correlated_shelf_lhs(
    dataset: RepoDataset,
    n_draws: int,
    rho: float,
    seed: int,
) -> list[dict[str, float]]:
    """Sample true SHELF P10/P50/P90 split-normal quantiles via correlated Latin Hypercube."""
    levers = dataset.parameters.shared_levers
    k = len(levers)
    rng = np.random.default_rng(seed)

    # Generate stratified LHS uniform matrix (n_draws, k)
    u_lhs = np.zeros((n_draws, k), dtype=np.float64)
    for col in range(k):
        perm = rng.permutation(n_draws)
        u_lhs[:, col] = (perm + rng.random(n_draws)) / float(n_draws)

    z = _norm_ppf(u_lhs)
    if rho > 0.0 and k > 1:
        corr = np.full((k, k), rho, dtype=np.float64)
        np.fill_diagonal(corr, 1.0)
        chol = np.linalg.cholesky(corr)
        z = z @ chol.T

    samples: list[dict[str, float]] = []
    for row in range(n_draws):
        draw: dict[str, float] = {}
        for col, lv in enumerate(levers):
            z_val = float(z[row, col])
            sigma = (lv.p50 - lv.p10) / Z_90 if z_val < 0.0 else (lv.p90 - lv.p50) / Z_90
            val = lv.p50 + sigma * z_val
            draw[lv.id] = float(np.clip(val, lv.domain_min, lv.domain_max))
        samples.append(draw)
    return samples


def _run_band_draw(
    dataset: RepoDataset,
    num_bouts: int,
    camp_mode: CampMode | None,
    idx: int,
    overrides: dict[str, float],
) -> dict[str, Any]:
    norms = matchup_norms(
        dataset, dataset.fighter_a, dataset.fighter_b, overrides, num_bouts=BAND_CALIBRATION_BOUTS
    )
    return run_monte_carlo(
        dataset,
        overrides=overrides,
        seed=dataset.parameters.simulation_config.seed + idx,
        num_bouts=num_bouts,
        camp_mode=camp_mode,
        norms=norms,
    )


def compute_credible_bands(
    dataset: RepoDataset,
    *,
    num_draws: int | None = None,
    bouts_per_draw: int | None = None,
    rho: float | None = None,
    camp_mode: CampMode | None = None,
) -> dict[str, Any]:
    """Compute true SHELF P10/P50/P90 credible bands using correlated Latin Hypercube sampling."""
    cfg = dataset.parameters.simulation_config
    n_draws = int(num_draws if num_draws is not None else cfg.credible_band_draws)
    n_bouts_draw = int(
        bouts_per_draw if bouts_per_draw is not None else cfg.credible_band_bouts_per_draw
    )
    corr_rho = float(rho if rho is not None else cfg.prior_correlation_rho)

    draws = _sample_correlated_shelf_lhs(dataset, n_draws, corr_rho, cfg.seed + 1009)

    a_wins: list[float] = []
    b_wins: list[float] = []
    draw_probs: list[float] = []
    a_kos: list[float] = []
    b_decs: list[float] = []

    # Draws are independent and individually seeded, so splitting them across cores cannot
    # change the result.
    job = partial(_run_band_draw, dataset, n_bouts_draw, camp_mode)
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        results = list(pool.map(job, range(n_draws), draws, chunksize=5))

    for res in results:
        s = res["summary"]
        a_wins.append(float(s["fighter_a_win_prob"]))
        b_wins.append(float(s["fighter_b_win_prob"]))
        draw_probs.append(float(s["draw_prob"]))
        a_kos.append(float(s["fighter_a_ko_prob"]))
        b_decs.append(float(s["fighter_b_decision_prob"]))

    def _q(vals: list[float]) -> dict[str, float]:
        arr = np.array(vals, dtype=np.float64)
        return {
            "p10": round(float(np.percentile(arr, 10)), 4),
            "p50": round(float(np.percentile(arr, 50)), 4),
            "p90": round(float(np.percentile(arr, 90)), 4),
        }

    return {
        "method": f"correlated_lhs_split_normal (draws={n_draws}, bouts/draw={n_bouts_draw}, rho={corr_rho})",
        "fighter_a_win_prob": _q(a_wins),
        "fighter_b_win_prob": _q(b_wins),
        "draw_prob": _q(draw_probs),
        "fighter_a_ko_prob": _q(a_kos),
        "fighter_b_decision_prob": _q(b_decs),
    }


def build_markdown_report(payload: dict[str, Any]) -> str:
    """Render human-readable Markdown report for artifacts/report.md and PR diffs."""
    meta = payload["metadata"]
    s = payload["summary"]
    b = payload["credible_bands"]
    fa = payload["fighters"]["fighter_a"]
    fb = payload["fighters"]["fighter_b"]
    pt = payload["punch_telemetry"]
    phases = payload["phase_splits"]
    zones = payload["zone_occupancy"]
    camp_cmp = payload["camp_comparison"]
    backtests = payload.get("backtests", [])
    sensitivity = payload.get("sensitivity", [])
    ablation = payload.get("ablation", [])
    audit = payload.get("citation_audit", {})

    placeholders = audit.get("placeholder_count", 0)
    banner = (
        f"> **Epistemic Status:** `{placeholders}` fields remain tagged `placeholder_needs_citation`. "
        "`make validate-strict` blocks official production renders until verified citations are supplied."
        if placeholders > 0
        else "> **Epistemic Status:** All empirical & editorial records verified under the 3-Tier Evidence Standard."
    )

    lines = [
        f"# Fight Science Lab — Simulation Report (`{meta['matchup_id']}`)",
        "",
        f"**Matchup:** {fa['era_label']} (Slot A) vs. {fb['era_label']} (Slot B)  ",
        (
            f"**Engine:** `v{meta['engine_version']}` (`{meta['architecture']}`) | "
            f"**Camp Mode:** `{meta['camp_mode']}` | **Bouts:** `{meta['num_bouts']:,}` | "
            f"**Seed:** `{meta['seed']}` | **Hash:** `{meta['config_hash']}`"
        ),
        "",
        banner,
        "",
        "## 1. 80% SHELF Credible Probability Bands (`P10 – P50 – P90`)",
        "",
        f"*Sampling:* `{b['method']}`",
        "",
        "| Outcome | Point Median (`seed=42`) | 80% Credible Band (`P10 – P90`) | Method Breakdown |",
        "| --- | ---: | ---: | --- |",
        (
            f"| **{fb['era_label']}** | **{s['fighter_b_win_prob'] * 100:.1f}%** | "
            f"`{b['fighter_b_win_prob']['p10'] * 100:.1f}% – {b['fighter_b_win_prob']['p90'] * 100:.1f}%` | "
            f"Dec {s['fighter_b_decision_prob'] * 100:.1f}% · KO/TKO {s['fighter_b_ko_prob'] * 100:.1f}% |"
        ),
        (
            f"| **{fa['era_label']}** | **{s['fighter_a_win_prob'] * 100:.1f}%** | "
            f"`{b['fighter_a_win_prob']['p10'] * 100:.1f}% – {b['fighter_a_win_prob']['p90'] * 100:.1f}%` | "
            f"Dec {s['fighter_a_decision_prob'] * 100:.1f}% · KO/TKO {s['fighter_a_ko_prob'] * 100:.1f}% |"
        ),
        (
            f"| **Official Draw** (incl. Majority Draws: {s['majority_draw_prob'] * 100:.1f}%) | "
            f"**{s['draw_prob'] * 100:.1f}%** | "
            f"`{b['draw_prob']['p10'] * 100:.1f}% – {b['draw_prob']['p90'] * 100:.1f}%` | — |"
        ),
        "",
        (
            "**These bands are not how sure we are.** They ask only what happens if the seven shared levers are "
            "stronger or weaker. They leave out how wrong each fighter's own numbers could be, which matters far "
            "more: see `how_sure` in `artifacts/story.json`, which is the range the film gives."
        ),
        "",
        (
            "The film's percentages come from a longer run of the same model and settings (`artifacts/story.json`), "
            "so they can differ from this table by about a point."
        ),
        "",
        (
            f"- **Average 12-round scorecard:** {fb['short_name']} `{s['avg_completed_scorecard']['fighter_b']:.2f}` — "
            f"{fa['short_name']} `{s['avg_completed_scorecard']['fighter_a']:.2f}` | "
            + (
                f"**{fb['short_name']} changes guard:** `{meta['fighter_b_switch_rate'] * 100:.0f}%` of bouts "
                f"(mean round `{meta['fighter_b_median_switch_round']}`)"
                if meta["fighter_b_switch_rate"]
                else f"**{fb['short_name']}:** one guard from first bell to last"
            )
        ),
        (
            f"- **Simulated punch telemetry / round:** "
            f"{fa['short_name']} `{pt['fighter_a_landed_per_round']:.1f}/{pt['fighter_a_thrown_per_round']:.1f}` "
            f"(body `{pt['fighter_a_body_per_round']:.1f}`) vs. "
            f"{fb['short_name']} `{pt['fighter_b_landed_per_round']:.1f}/{pt['fighter_b_thrown_per_round']:.1f}` "
            f"(body `{pt['fighter_b_body_per_round']:.1f}`)"
        ),
        (
            f"- **Camp Mode Toggle (`optimal_alignment` → `historical_variance`):** "
            f"{fa['short_name']} `{camp_cmp['optimal_alignment']['fighter_a_win_prob'] * 100:.1f}%` → "
            f"`{camp_cmp['historical_variance']['fighter_a_win_prob'] * 100:.1f}%` | "
            f"{fb['short_name']} `{camp_cmp['optimal_alignment']['fighter_b_win_prob'] * 100:.1f}%` → "
            f"`{camp_cmp['historical_variance']['fighter_b_win_prob'] * 100:.1f}%`"
        ),
        "",
        "## 2. 4-Zone Spatial Occupancy & Phase Win Share",
        "",
        "| Spatial Zone | Overall Occupancy |",
        "| --- | ---: |",
        f"| `outer_range` | {zones['outer_range'] * 100:.1f}% |",
        f"| `entry_battle` | {zones['entry_battle'] * 100:.1f}% |",
        f"| `mid_pocket` | {zones['mid_pocket'] * 100:.1f}% |",
        f"| `clinch_reset` | {zones['clinch_reset'] * 100:.1f}% |",
        "",
        f"| Fight Phase | {fa['short_name']} Round Share | {fb['short_name']} Round Share | Even Round Share |",
        "| --- | ---: | ---: | ---: |",
        (
            f"| **Early (R1–R4)** | {phases['early_r1_r4']['fighter_a_round_win_share'] * 100:.1f}% | "
            f"{phases['early_r1_r4']['fighter_b_round_win_share'] * 100:.1f}% | "
            f"{phases['early_r1_r4']['even_round_share'] * 100:.1f}% |"
        ),
        (
            f"| **Middle (R5–R8)** | {phases['middle_r5_r8']['fighter_a_round_win_share'] * 100:.1f}% | "
            f"{phases['middle_r5_r8']['fighter_b_round_win_share'] * 100:.1f}% | "
            f"{phases['middle_r5_r8']['even_round_share'] * 100:.1f}% |"
        ),
        (
            f"| **Late (R9–R12)** | {phases['late_r9_r12']['fighter_a_round_win_share'] * 100:.1f}% | "
            f"{phases['late_r9_r12']['fighter_b_round_win_share'] * 100:.1f}% | "
            f"{phases['late_r9_r12']['even_round_share'] * 100:.1f}% |"
        ),
        "",
        "## 3. Override-Free 4-Bout Historical Backtest Gate",
        "",
        "| Bout | Type | Slot A Win % | Slot B Win % | Stoppage % | Gate |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]

    for bt in backtests:
        lines.append(
            f"| {bt['title']} | `{bt['test_type']}` | {bt['fighter_a_win_prob'] * 100:.1f}% | "
            f"{bt['fighter_b_win_prob'] * 100:.1f}% | {bt['stoppage_prob'] * 100:.1f}% | "
            f"**{bt['status']}** |"
        )
    lines += [f"\n**Known miss, {bt['title']}:** {bt['known_miss']}" for bt in backtests if bt["known_miss"]]

    lines.extend(
        [
            "",
            "## 4. Asymmetric OAT Tornado Sensitivity (7 Shared SHELF Levers: `P10 → P90`)",
            "",
            f"| Rank | Shared Lever | SHELF `[P10, P50, P90]` | {fa['short_name']} Δ at P10 | {fa['short_name']} Δ at P90 | Total Span |",
            "| ---: | --- | --- | ---: | ---: | ---: |",
        ]
    )

    for idx, row in enumerate(sensitivity, start=1):
        lines.append(
            f"| {idx} | `{row['parameter_id']}` ({row['label']}) | "
            f"`[{row['p10']}, {row['p50']}, {row['p90']}]` | "
            f"{row['fighter_a_delta_at_p10_pp']:+.2f} pp | "
            f"{row['fighter_a_delta_at_p90_pp']:+.2f} pp | "
            f"**{row['total_swing_pp']:.2f} pp** |"
        )

    if ablation:
        lines.extend(
            [
                "",
                "## 5. Leave-One-Out Lever Ablation Report",
                "",
                "| Lever Disabled (Neutral Value) | Slot A Win Δ | Mid-Pocket Δ | Stoppage Δ |",
                "| --- | ---: | ---: | ---: |",
            ]
        )
        for ab in ablation:
            lines.append(
                f"| `{ab['parameter_id']}` (`{ab['neutral_value']}`) | "
                f"{ab['fighter_a_win_delta_pp']:+.2f} pp | "
                f"{ab['mid_pocket_delta_pp']:+.2f} pp | "
                f"{ab['stoppage_delta_pp']:+.2f} pp |"
            )

    lines.extend(
        [
            "",
            "---",
            (
                "*Generated deterministically by `python -m engine.simulate`. "
                "Do not edit manually — submit SHELF `[p10, p50, p90]` PRs and run `make simulate`.*"
            ),
            "",
        ]
    )
    return "\n".join(lines)


def export_full_artifacts(
    root: Path = REPO_ROOT,
    matchup_slug: str = DEFAULT_MATCHUP,
) -> dict[str, Any]:
    """Run full 4-zone simulation, SHELF credible bands, sensitivity, ablation & backtests."""
    from engine.ablation import run_lever_ablation
    from engine.backtest import run_all_backtests
    from engine.sensitivity import run_oat_sensitivity

    dataset = load_repo_dataset(root, matchup_slug=matchup_slug)
    sim_opt = run_monte_carlo(dataset, camp_mode="optimal_alignment")
    sim_var = run_monte_carlo(dataset, camp_mode="historical_variance")
    credible_bands = compute_credible_bands(dataset, camp_mode="optimal_alignment")
    sensitivity_rows = run_oat_sensitivity(dataset, baseline=sim_opt)
    ablation_rows = run_lever_ablation(dataset, baseline=sim_opt, num_bouts=4000)
    backtest_rows = run_all_backtests(dataset, num_bouts=3000)
    placeholders = audit_placeholders(root, matchup_slug=matchup_slug)

    full_payload: dict[str, Any] = {
        **sim_opt,
        "credible_bands": credible_bands,
        "camp_comparison": {
            "optimal_alignment": {
                "fighter_a_win_prob": sim_opt["summary"]["fighter_a_win_prob"],
                "fighter_b_win_prob": sim_opt["summary"]["fighter_b_win_prob"],
                "draw_prob": sim_opt["summary"]["draw_prob"],
            },
            "historical_variance": {
                "fighter_a_win_prob": sim_var["summary"]["fighter_a_win_prob"],
                "fighter_b_win_prob": sim_var["summary"]["fighter_b_win_prob"],
                "draw_prob": sim_var["summary"]["draw_prob"],
            },
        },
        "fighters": {
            "fighter_a": {
                "fighter_id": dataset.fighter_a.fighter_id,
                "full_name": dataset.fighter_a.full_name,
                "short_name": dataset.fighter_a.short_name,
                "era_label": dataset.fighter_a.era_label,
                "era_start_year": dataset.fighter_a.era_start_year,
                "era_end_year": dataset.fighter_a.era_end_year,
                "stance": dataset.fighter_a.stance,
                "accent_color_hex": dataset.matchup.fighter_a.accent_color_hex,
                "corner_label": dataset.matchup.fighter_a.corner_label,
                "tactical_archetype": dataset.fighter_a.tactical_archetype,
            },
            "fighter_b": {
                "fighter_id": dataset.fighter_b.fighter_id,
                "full_name": dataset.fighter_b.full_name,
                "short_name": dataset.fighter_b.short_name,
                "era_label": dataset.fighter_b.era_label,
                "era_start_year": dataset.fighter_b.era_start_year,
                "era_end_year": dataset.fighter_b.era_end_year,
                "stance": dataset.fighter_b.stance,
                "accent_color_hex": dataset.matchup.fighter_b.accent_color_hex,
                "corner_label": dataset.matchup.fighter_b.corner_label,
                "tactical_archetype": dataset.fighter_b.tactical_archetype,
            },
        },
        "mechanisms": [
            {
                "id": m.id,
                "name": m.name,
                "evidence_tier": m.evidence_tier.value,
                "citation_label": m.citation_label,
                "citation_doi_or_url": m.citation_doi_or_url,
                "citation_status": m.citation_status.value,
            }
            for m in dataset.mechanisms.mechanisms
        ],
        "shared_levers": {
            lv.id: {
                "label": lv.label,
                "p10": lv.p10,
                "p50": lv.p50,
                "p90": lv.p90,
                "evidence_tier": lv.evidence_tier,
                "status": lv.status.value,
                "mechanism_id": lv.mechanism_id,
            }
            for lv in dataset.parameters.shared_levers
        },
        "sensitivity": sensitivity_rows,
        "ablation": ablation_rows,
        "backtests": backtest_rows,
        "citation_audit": {
            "placeholder_count": len(placeholders),
            "verified_mechanism_citations": sum(
                1
                for m in dataset.mechanisms.mechanisms
                if m.citation_status == VerificationStatus.VERIFIED
            ),
            "total_mechanisms": len(dataset.mechanisms.mechanisms),
        },
    }

    artifacts_dir = root / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    sim_json_text = json.dumps(full_payload, indent=2) + "\n"
    (artifacts_dir / "simulation.json").write_text(sim_json_text, encoding="utf-8")
    (artifacts_dir / "report.md").write_text(build_markdown_report(full_payload), encoding="utf-8")

    video_data_dir = root / "video" / "src" / "data"
    if (root / "video").exists():
        video_data_dir.mkdir(parents=True, exist_ok=True)
        (video_data_dir / "simulation.json").write_text(sim_json_text, encoding="utf-8")
        storyboard_json = json.dumps(dataset.storyboard.model_dump(mode="json"), indent=2) + "\n"
        (video_data_dir / "storyboard.json").write_text(storyboard_json, encoding="utf-8")

    return full_payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run Fight Science Lab symmetric 4-Zone Monte Carlo simulation."
    )
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP, help="Matchup slug under matchups/.")
    parser.add_argument("--quiet", action="store_true", help="Suppress stdout summary.")
    args = parser.parse_args(argv)

    payload = export_full_artifacts(REPO_ROOT, matchup_slug=args.matchup)
    if not args.quiet:
        s = payload["summary"]
        b = payload["credible_bands"]
        m = payload["metadata"]
        fa = payload["fighters"]["fighter_a"]
        fb = payload["fighters"]["fighter_b"]
        z = payload["zone_occupancy"]
        print(
            f"[simulate] {m['num_bouts']:,} bouts ({m['matchup_id']}, seed={m['seed']}, "
            f"hash={m['config_hash']})"
        )
        print(
            f"  {fb['short_name']:<10}: {s['fighter_b_win_prob']*100:5.2f}% "
            f"[80% band: {b['fighter_b_win_prob']['p10']*100:.1f}%-{b['fighter_b_win_prob']['p90']*100:.1f}%] "
            f"(KO {s['fighter_b_ko_prob']*100:.2f}% / Dec {s['fighter_b_decision_prob']*100:.2f}%)"
        )
        print(
            f"  {fa['short_name']:<10}: {s['fighter_a_win_prob']*100:5.2f}% "
            f"[80% band: {b['fighter_a_win_prob']['p10']*100:.1f}%-{b['fighter_a_win_prob']['p90']*100:.1f}%] "
            f"(KO {s['fighter_a_ko_prob']*100:.2f}% / Dec {s['fighter_a_decision_prob']*100:.2f}%)"
        )
        print(
            f"  Draw      : {s['draw_prob']*100:5.2f}% (Majority Draws: {s['majority_draw_prob']*100:.2f}%)"
        )
        print(
            f"  Zones     : outer={z['outer_range']*100:.1f}% | entry={z['entry_battle']*100:.1f}% | "
            f"pocket={z['mid_pocket']*100:.1f}% | clinch={z['clinch_reset']*100:.1f}%"
        )
    return 0


if __name__ == "__main__":
    _unused_math_guard = math.isfinite(Z_90)
    sys.exit(main())
