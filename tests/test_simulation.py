"""Determinism, A/B symmetry, fighter-stat sensitivity, composure sign & credible band tests."""

from __future__ import annotations

import csv
from copy import deepcopy

import numpy as np
import pytest

from engine.ablation import run_lever_ablation
from engine.loader import REPO_ROOT, load_repo_dataset
from engine.sensitivity import run_oat_sensitivity
from engine.simulate import (
    _extract_fighter_scalars,
    _output_curve,
    compute_credible_bands,
    matchup_norms,
    run_monte_carlo,
)


@pytest.fixture(scope="module")
def dataset():
    return load_repo_dataset(REPO_ROOT)


@pytest.fixture(scope="module")
def baseline_sim(dataset):
    return run_monte_carlo(dataset)


def test_determinism_identical_across_repeated_seeded_runs(dataset) -> None:
    run_a = run_monte_carlo(dataset, seed=42, num_bouts=2000)
    run_b = run_monte_carlo(dataset, seed=42, num_bouts=2000)
    assert run_a == run_b


def test_identical_fighters_split_evenly_and_swapping_slots_mirrors_results(dataset) -> None:
    mirror = run_monte_carlo(
        dataset,
        fighter_a=dataset.fighter_a,
        fighter_b=dataset.fighter_a,
        camp_a=None,
        camp_b=None,
        num_bouts=6000,
    )
    sa = mirror["summary"]["fighter_a_win_prob"]
    sb = mirror["summary"]["fighter_b_win_prob"]
    assert abs(sa - sb) < 0.03, f"Identical fighters should split ~50/50, got A={sa:.3f}, B={sb:.3f}"

    orig = run_monte_carlo(
        dataset,
        fighter_a=dataset.fighter_a,
        fighter_b=dataset.fighter_b,
        camp_a=None,
        camp_b=None,
        num_bouts=6000,
    )
    swapped = run_monte_carlo(
        dataset,
        fighter_a=dataset.fighter_b,
        fighter_b=dataset.fighter_a,
        camp_a=None,
        camp_b=None,
        num_bouts=6000,
    )
    assert abs(swapped["summary"]["fighter_a_win_prob"] - orig["summary"]["fighter_b_win_prob"]) < 0.03
    assert abs(swapped["summary"]["fighter_b_win_prob"] - orig["summary"]["fighter_a_win_prob"]) < 0.03


def test_every_measured_fighter_yaml_stat_changes_simulation_output(dataset) -> None:
    """Regression test for inert fighter files: every empirical baseline must affect output."""
    base = run_monte_carlo(dataset, num_bouts=3000)

    def _clone_a(**updates):
        fa = deepcopy(dataset.fighter_a)
        for path, val in updates.items():
            section, field = path.split(".")
            getattr(getattr(fa, section), field).value = val
        return fa

    checks = [
        ("biometrics.reach_cm", 190.0),
        ("empirical_baselines.punches_thrown_per_round", 95.0),
        ("empirical_baselines.total_connect_pct", 46.0),
        ("empirical_baselines.power_connect_pct", 58.0),
        ("empirical_baselines.opponent_connect_pct", 16.0),
        ("empirical_baselines.opponent_punches_thrown_per_round", 40.0),
        ("empirical_baselines.body_shot_share_of_landed", 0.50),
        ("empirical_baselines.late_round_output_retention_ratio", 0.65),
        ("empirical_baselines.knockdown_rate_per_12_rounds", 2.50),
    ]
    for path, new_val in checks:
        alt_fa = _clone_a(**{path: new_val})
        alt = run_monte_carlo(dataset, fighter_a=alt_fa, num_bouts=3000)
        assert alt["metadata"]["config_hash"] != base["metadata"]["config_hash"], (
            f"Changing {path} did not update config_hash!"
        )
        changed = (
            alt["summary"]["fighter_a_win_prob"] != base["summary"]["fighter_a_win_prob"]
            or alt["punch_telemetry"] != base["punch_telemetry"]
        )
        assert changed, f"Measured fighter stat '{path}' had zero effect on simulation!"


def test_every_fighter_reproduces_their_own_measured_rates(dataset) -> None:
    """Measured rates already contain fatigue, range and adaptation; none may count twice."""
    league = dataset.league_average
    for fighter in [*dataset.all_fighters.values(), league]:
        measured = _extract_fighter_scalars(fighter, league)
        norms = matchup_norms(dataset, fighter, league)
        seen: dict = {}
        sim = run_monte_carlo(
            dataset,
            fighter_a=fighter,
            fighter_b=league,
            norms=norms,
            seed=991,
            num_bouts=8000,
            probe=seen,
        )
        level = _output_curve(measured["retention"], 12) / np.array(norms[0].volume)
        output = level * np.array(seen["modifier_a"])
        simulated = {
            "thrown_per_round": sim["punch_telemetry"]["fighter_a_thrown_per_round"],
            "connect_rate": seen["connect_a"],
            "opp_connect_rate": seen["connect_b"],
            "retention": output[8:].mean() / output[:4].mean(),
            "kd_rate_12": seen["knockdowns_12_a"],
        }
        for name, value in simulated.items():
            # Late pace is held tighter: tuned on one average night instead of varied ones, it is up to 2.9% out.
            tolerance = {"kd_rate_12": 0.08, "retention": 0.01}.get(name, 0.03)
            assert value == pytest.approx(measured[name], rel=tolerance), (
                f"{fighter.fighter_id}: {name} in={measured[name]:.3f} out={value:.3f}"
            )


def test_overall_method_and_four_zone_invariants(baseline_sim) -> None:
    s = baseline_sim["summary"]
    total = s["fighter_a_win_prob"] + s["fighter_b_win_prob"] + s["draw_prob"]
    assert total == pytest.approx(1.0, abs=1e-5)

    assert s["fighter_a_ko_prob"] + s["fighter_a_decision_prob"] == pytest.approx(
        s["fighter_a_win_prob"], abs=1e-5
    )
    assert s["fighter_b_ko_prob"] + s["fighter_b_decision_prob"] == pytest.approx(
        s["fighter_b_win_prob"], abs=1e-5
    )

    z = baseline_sim["zone_occupancy"]
    assert sum(z.values()) == pytest.approx(1.0, abs=1e-3)
    assert all(val > 0.05 for val in z.values()), f"All 4 zones should be active: {z}"


def test_the_mixed_guard_is_the_blend_counted_on_tape(dataset, baseline_sim) -> None:
    """Every number in it follows from the two coders' frame counts, not from the result."""
    with (REPO_ROOT / "docs/reviews/judah_2006_guard_log.csv").open(encoding="utf-8") as log:
        frames = list(csv.DictReader(log))
    worth = {"H": 1.0, "M": 0.5, "L": 0.0}
    shares = []
    for coder in ("coder_1", "coder_2"):
        seen = [worth[f[coder]] for f in frames if f[coder] in worth]
        shares.append(sum(seen) / len(seen))
    high_share = sum(shares) / 2
    modes = dataset.stance_matrix.mode_map()
    low, high, mixed = (
        modes[m].model_dump()
        for m in ("philly_shell_classic", "high_guard_open_stance", "mixed_guard_open_stance")
    )
    blended = [k for k, v in mixed.items() if isinstance(v, float)]
    assert len(blended) >= 6
    for key in blended:
        assert mixed[key] == pytest.approx(low[key] + high_share * (high[key] - low[key]), abs=6e-4), key
    # He holds it from the first bell against a southpaw, and nobody changes guard in between.
    assert dataset.fighter_b.mode_against("southpaw") == "mixed_guard_open_stance"
    assert dataset.fighter_b.mode_against("orthodox") == "philly_shell_classic"
    assert baseline_sim["metadata"]["fighter_b_switch_rate"] == 0.0


def test_round_shares_add_up(baseline_sim) -> None:
    for row in baseline_sim["round_trajectory"]:
        round_sum = (
            row["fighter_a_round_win_share"]
            + row["fighter_b_round_win_share"]
            + row["even_round_share"]
        )
        assert round_sum == pytest.approx(1.0, abs=1e-3)
        assert sum(row["zone_shares"].values()) == pytest.approx(1.0, abs=1e-3)


def test_crisis_composure_clinch_sign_is_monotonically_positive_after_shock(dataset) -> None:
    """Regression test for c*(1-c) sign bug: higher composure must INCREASE post-shock clinching."""
    fb_low = deepcopy(dataset.fighter_b)
    fb_low.tactical_traits.crisis_composure = 0.45
    fb_high = deepcopy(dataset.fighter_b)
    fb_high.tactical_traits.crisis_composure = 0.92

    low_res = run_monte_carlo(
        dataset, fighter_b=fb_low, forced_shock_round_on_b=2, num_bouts=4000
    )
    high_res = run_monte_carlo(
        dataset, fighter_b=fb_high, forced_shock_round_on_b=2, num_bouts=4000
    )

    r3_clinch_low = low_res["round_trajectory"][2]["zone_shares"]["clinch_reset"]
    r3_clinch_high = high_res["round_trajectory"][2]["zone_shares"]["clinch_reset"]
    assert r3_clinch_high > r3_clinch_low + 0.015, (
        f"Higher composure should increase R3 clinch_reset after R2 shock "
        f"(low={r3_clinch_low:.4f}, high={r3_clinch_high:.4f})"
    )
    assert high_res["summary"]["fighter_a_ko_prob"] < low_res["summary"]["fighter_a_ko_prob"]


def test_forced_shock_produces_multi_round_carryover_impairment(dataset) -> None:
    clean = run_monte_carlo(dataset, num_bouts=4000)
    shocked = run_monte_carlo(dataset, forced_shock_round_on_b=2, num_bouts=4000)
    # Round 3 share for Slot B must drop noticeably due to multi-round carryover impairment
    r3_clean = clean["round_trajectory"][2]["fighter_b_round_win_share"]
    r3_shock = shocked["round_trajectory"][2]["fighter_b_round_win_share"]
    assert r3_shock < r3_clean - 0.02


def test_hick_overload_gain_operates_through_mid_pocket_transitions(dataset) -> None:
    low = run_monte_carlo(dataset, overrides={"hick_overload_breach_gain": 0.05}, num_bouts=4000)
    high = run_monte_carlo(dataset, overrides={"hick_overload_breach_gain": 0.70}, num_bouts=4000)
    assert high["zone_occupancy"]["mid_pocket"] > low["zone_occupancy"]["mid_pocket"] + 0.04


def test_credible_bands_are_ordered_and_asymmetric_sensitivity_and_ablation_run(dataset) -> None:
    bands = compute_credible_bands(dataset, num_draws=40, bouts_per_draw=400)
    for key in ("fighter_a_win_prob", "fighter_b_win_prob", "draw_prob"):
        b = bands[key]
        assert 0.0 <= b["p10"] <= b["p50"] <= b["p90"] <= 1.0

    sens = run_oat_sensitivity(dataset, num_bouts=1500)
    assert len(sens) == len(dataset.parameters.shared_levers)
    swings = [r["total_swing_pp"] for r in sens]
    assert swings == sorted(swings, reverse=True)

    abl = run_lever_ablation(dataset, num_bouts=1500)
    assert len(abl) == len(dataset.parameters.shared_levers)


def test_longer_arms_help_and_shorter_arms_hurt(dataset) -> None:
    """Two equal men, except for reach. It has to help the longer one, from either corner."""
    average = dataset.league_average
    long = deepcopy(average)
    long.biometrics.reach_cm.value += 12.0
    norms = matchup_norms(dataset, average, average)
    run = {"norms": norms, "num_bouts": 40_000}  # at 10,000, luck alone moves this by 3 points
    in_a = run_monte_carlo(dataset, fighter_a=long, fighter_b=average, **run)["summary"]
    in_b = run_monte_carlo(dataset, fighter_a=average, fighter_b=long, **run)["summary"]
    assert in_a["fighter_a_win_prob"] > in_a["fighter_b_win_prob"] + 0.03
    assert in_b["fighter_b_win_prob"] > in_b["fighter_a_win_prob"] + 0.03


def test_a_knockdown_costs_a_point_on_every_card(dataset) -> None:
    probe: dict = {"trace": []}
    run_monte_carlo(dataset, num_bouts=10_000, probe=probe)
    first = probe["trace"][0]
    gap = first["scores"][:, 0] - first["scores"][:, 1]
    stood = ~first["finished"]
    floored_b = stood & (first["down_b"] == 1) & (first["down_a"] == 0)
    clean = stood & (first["down_b"] == 0) & (first["down_a"] == 0)
    assert floored_b.sum() > 50
    # 10-8 on most cards. Closer only from a judge who had the round even, or the floored man winning it.
    assert gap[floored_b].min() == 0 and gap[floored_b].max() == 2 and (gap[floored_b] == 2).mean() > 0.6
    assert np.abs(gap[clean]).max() == 1


def test_an_ordinary_hurt_changes_only_that_round_and_after(dataset) -> None:
    """The what-if behind scene 5: the same fights, with and without one hurting shot."""
    runs = {}
    for lands in (True, False, None):
        probe: dict = {"trace": []}
        run_monte_carlo(
            dataset, num_bouts=4000, probe=probe, hurt_b=None if lands is None else (4, lands)
        )
        runs[lands] = probe["trace"]
    for lands in (True, False):
        for r in range(3):
            assert np.array_equal(runs[lands][r]["scores"], runs[None][r]["scores"])
    fourth = {lands: runs[lands][3] for lands in runs}
    active = fourth[None]["active"]
    assert fourth[True]["hurt_b"][active].all() and not fourth[False]["hurt_b"].any()
    # Where it would have landed anyway, landing it changes nothing: it is an ordinary shot.
    usual = active & fourth[None]["hurt_b"]
    assert usual.sum() > 100
    for key in ("scores", "down_b", "finished"):
        assert np.array_equal(fourth[True][key][usual], fourth[None][key][usual]), key


def test_turning_southpaw_is_worth_what_the_study_found(dataset) -> None:
    """One to two more wins in 100 for an average man against another (docs/reviews/southpaw_edge.md)."""
    average, southpaws = dataset.league_average, {f.default_tactical_mode for f in dataset.all_fighters.values() if f.stance == "southpaw"}
    modes = dataset.stance_matrix.mode_map()
    openings = {modes[m].open_stance_straight_exposure for m in southpaws}
    assert len(openings) == 1  # the study is about all southpaws, so no style gets its own number
    world = deepcopy(dataset)
    usual = modes[average.default_tactical_mode]
    turned = usual.model_copy(update={"mode_id": "turned", "open_stance_straight_exposure": openings.pop()})
    world.stance_matrix.tactical_modes.append(turned)
    southpaw = deepcopy(average)
    southpaw.stance, southpaw.default_tactical_mode = "southpaw", "turned"
    norms = matchup_norms(world, average, average)
    wins = [
        run_monte_carlo(world, fighter_a=man, fighter_b=average, norms=norms, num_bouts=40_000)["summary"]
        for man in (average, southpaw)
    ]
    before, after = (100 * (w["fighter_a_win_prob"] + w["draw_prob"] / 2) for w in wins)
    assert 1.0 <= after - before <= 2.5
