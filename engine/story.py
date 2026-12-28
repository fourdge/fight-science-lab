"""Per-fight story facts for the film, exported to artifacts/story.json.

The simulator reports averages. A film needs moments: how often Slot B is hurt in a given
round, what it costs him, and one fight run twice with a single thing changed.
Every number a film scene speaks or shows is filled in from here, never typed by hand.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import sys
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from datetime import date
from itertools import pairwise
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

from engine.adjusted_rates import OUTPUT, misses, plausible_rates, rows, with_rates
from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset
from engine.schemas import FighterProfile
from engine.simulate import (
    BAND_CALIBRATION_BOUTS,
    ENGINE_VERSION,
    FighterNorm,
    _sample_correlated_shelf_lhs,
    matchup_norms,
    run_monte_carlo,
)
from engine.stoppages import plausible

STORY_BOUTS = 40_000  # enough that a round-four event is measured to about one point
SCARE_ROUND = 4

# "What if our inputs are wrong?" Punch and knockdown rates are drawn from what the counted fights leave open
# (engine/adjusted_rates.py), and the two stoppage settings from what the real endings do
# (engine/stoppages.py). The rest are assumed errors. Re-runs come in mirrored pairs that err by the same
# amount in opposite directions, so 200 draws do not lean one way by luck.
VARIED_WORLDS = 200
VARIED_BOUTS = 1500
ASSUMED_ERROR = 0.10  # body-shot share, late pace, and how much better power punches land
TRAIT_ERROR = 0.08
# Guards, stances and the cost of a body shot are guesses with nothing to size their error. Each gets the
# same one: 8 in 10 between half and one and a half times our number, as in `if_our_guess_is_off`.
GUESS_ERROR = 0.5 / 1.2816
GUARD_NUMBERS = (
    "pocket_entry_bias",
    "outer_range_bias",
    "clinch_reset_bias",
    "open_stance_straight_exposure",
    "counter_precision_bonus",
    "pocket_power_bonus",
)

# "What if it takes him longer?" Same fights, same luck, but Slot B starts learning this many rounds
# late. In round seven, four rounds late, he knows what he should have known in round three.
LATE_ROUNDS = 4
LATE_CURVE = range(7)

# "What if it was another night?" Same fights, same luck in the ring, other form for both men.
OTHER_NIGHT = 2
OTHER_RING = 7000

# "What if it was in his head?" Our opinion, as a what-if. Slot B turns up to his typical bad night: the
# middle of the worse half of his nights, which one night in four is worse than. How far that is comes
# from real fights (the night sigmas), not from us. The rule was fixed before the BoxRec figures came in.
# The other nights are there so nobody has to take our word for the size.
TYPICAL_BAD_NIGHT = NormalDist().inv_cdf(0.75)
RARE_BAD_NIGHT = NormalDist().inv_cdf(0.90)
A_LITTLE_OFF = 0.03

# "What would you tell him?" From the next bell to the last: hold more, fight back, or never let the
# hands drop. The third is advice, not history. On tape he did not do it (docs/reviews).
HANDS_HIGH, HANDS_LOW = "high_guard_open_stance", "philly_shell_classic"
HOLD_ON = {"clinch_reset_bias": 3.0}  # past the most holding the model allows
FIGHTS_LIKE = "pressure_orthodox"  # fighting back borrows this style's taste for close range
COUNT_FROM, COUNT_ROUND = 3, 8  # the film asks who is ahead, first early and then late
# The film's one fight. Its scenes are written to these rounds: 1 = Slot A's, -1 = Slot B's.
TWIN_ROUNDS = (1, -1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1)
TWIN_ROUNDS_LATE = (1, -1, 1, 1, 1, 1, 1, 1, -1, -1, -1, -1)
TWIN_BATCHES = 1000  # of STORY_BOUTS each
SEARCH_SEEDS = 100_000
FEATURED_FILE = "featured_fight.json"
FINAL_TEST_FILE = "final_test.json"
TWIN_RULE = (
    "The rounds the film is written to: Slot A leads by one after nine and Slot B takes the last three. "
    "Run again with Slot B solving him later, only rounds five and six change, and Slot A wins. "
    "Slot B is hurt in round four, the only time either man is hurt. Nobody goes down, and both go to the cards. "
    "Both times all three judges have Slot A ahead after nine, and Slot B only just outlands him in round nine. "
    "Of those, the fight where the three judges' cards are nearest the rounds shown. "
    "Chosen because being late decides it; see `solving` for how often it does."
)
WORDS = (
    ["zero", "one", "two", "three", "four", "five", "six"]
    + ["seven", "eight", "nine", "ten", "eleven", "twelve"]
)


def _trace(
    dataset: RepoDataset,
    *,
    overrides: dict[str, float] | None = None,
    num_bouts: int = STORY_BOUTS,
    norms: tuple[FighterNorm, FighterNorm] | None = None,
    fighters: tuple[FighterProfile, FighterProfile] | None = None,
    **what_if: Any,
) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    """Run the matchup and keep every fight: arrays shaped (round, fight, ...)."""
    probe: dict[str, Any] = {"trace": []}
    fighter_a, fighter_b = fighters or (None, None)
    sim = run_monte_carlo(
        dataset,
        fighter_a=fighter_a,
        fighter_b=fighter_b,
        overrides=overrides,
        num_bouts=num_bouts,
        norms=norms,
        probe=probe,
        **what_if,
    )
    rounds = probe["trace"]
    fights = {key: np.stack([r[key] for r in rounds]) for key in rounds[0]}
    for key in ("winner", "method", "stoppage_round"):
        fights[key] = probe[key]
    return sim, fights


def _ordinary_stance(dataset: RepoDataset) -> RepoDataset:
    """Slot A with every number unchanged, standing the same way round as Slot B."""
    varied = copy.deepcopy(dataset)
    varied.fighter_a.stance = varied.fighter_b.stance
    return varied


def _b_never_learns(dataset: RepoDataset) -> RepoDataset:
    """Slot B never adapts. Slot A still learns."""
    varied = copy.deepcopy(dataset)
    varied.fighter_b.tactical_traits.perceptual_download_skill = 0.0
    return varied


def _bad_night(fighter: FighterProfile, stray: float, constants: Any) -> dict[str, float]:
    """What a night this many spreads worse than his usual one multiplies his rates by.

    The same sums as the simulator's own nights: the accuracy spread is in log-odds, and (1 - rate)
    turns it into a relative one.
    """
    lands = fighter.empirical_baselines.total_connect_pct.value / 100.0
    return {
        "throws": float(np.exp(-stray * constants.night_output_sigma)),
        "lands": float(np.exp(-stray * constants.night_accuracy_sigma * (1.0 - lands))),
    }


def _off_form(
    dataset: RepoDataset, slot: str, *, throws: float = 1.0, lands: float = 1.0, is_hit: float = 1.0
) -> RepoDataset:
    """The same fight, same teams and same luck, with one man's rates multiplied by these."""
    varied = copy.deepcopy(dataset)
    rates = getattr(varied, f"fighter_{slot}").empirical_baselines
    rates.punches_thrown_per_round.value *= throws
    rates.total_connect_pct.value *= lands
    rates.power_connect_pct.value *= lands
    rates.opponent_connect_pct.value *= is_hit
    return varied


def _guard_all_night(dataset: RepoDataset, mode_id: str) -> RepoDataset:
    """Slot B learns as usual but holds one of the two guards his real one is a mix of."""
    varied = copy.deepcopy(dataset)
    varied.fighter_b.open_stance_mode = mode_id
    return varied


def _from_next_round(dataset: RepoDataset, changed: dict[str, float] | None) -> RepoDataset:
    """Slot B comes out for the round after the scare with a new plan, whatever he has learned.

    None is both hands high for the rest of the night. Otherwise he keeps his usual guard with these
    settings changed. Nobody changes anything before that round, so every plan starts from the same
    fights.
    """
    varied = copy.deepcopy(dataset)
    matrix, b = varied.stance_matrix, varied.fighter_b
    matrix.constants.open_stance_switch_min_round = SCARE_ROUND + 1
    matrix.constants.open_stance_switch_threshold = 0.0
    b.open_stance_switch_mode = HANDS_HIGH
    if changed is not None:
        usual = matrix.mode_map()[b.mode_against(varied.fighter_a.stance)]
        matrix.tactical_modes.append(usual.model_copy(update={"mode_id": "plan", **changed}))
        b.open_stance_switch_mode = "plan"
    return varied


def _plans(dataset: RepoDataset) -> dict[str, RepoDataset]:
    close = next(m for m in dataset.stance_matrix.tactical_modes if m.mode_id == FIGHTS_LIKE)
    ranges = ("pocket_entry_bias", "outer_range_bias", "clinch_reset_bias")
    return {
        "hold": _from_next_round(dataset, HOLD_ON),
        "fight_back": _from_next_round(dataset, {name: getattr(close, name) for name in ranges}),
        "hands_high": _from_next_round(dataset, None),
    }


def _solve_later(
    dataset: RepoDataset, rounds: int = LATE_ROUNDS, **run: Any
) -> dict[str, np.ndarray]:
    """The same fights again, with Slot B learning nothing for this many rounds at the start.

    The simulator draws the same luck for fight number i whatever the settings, so round one is
    identical and everything after it is caused by being late.
    """
    return _trace(dataset, stuck_b=(2, rounds), **run)[1]


def _measured(fighter: FighterProfile) -> dict[str, float]:
    """How busy he is, and how often he gets hit, against an average opponent."""
    rates = fighter.empirical_baselines
    return {
        "thrown_a_round": rates.punches_thrown_per_round.value,
        "hit_pct": rates.opponent_connect_pct.value,
    }


def _pct(mask: np.ndarray) -> float:
    return round(float(np.mean(mask)) * 100.0, 1)


def _outcomes(fights: dict[str, np.ndarray], pick: np.ndarray) -> dict[str, Any]:
    winner, stopped = fights["winner"][pick], fights["method"][pick] == 1
    return {
        "fights": int(pick.sum()),
        "a_win_pct": _pct(winner == 1),
        "a_stoppage_pct": _pct((winner == 1) & stopped),
        "a_decision_pct": _pct((winner == 1) & ~stopped),
        "draw_pct": _pct(winner == 0),
        "b_win_pct": _pct(winner == -1),
    }


def _split_whole(exact: list[float], total: int) -> list[int]:
    """Round to whole numbers that still add up to `total` (largest remainder)."""
    scale = total / sum(exact)
    parts = [x * scale for x in exact]
    whole = [int(x) for x in parts]
    by_remainder = sorted(range(len(parts)), key=lambda i: parts[i] - whole[i], reverse=True)
    for i in by_remainder[: total - sum(whole)]:
        whole[i] += 1
    return whole


def _in_a_hundred(outcomes: dict[str, Any]) -> dict[str, int]:
    """The same outcomes as whole fights out of 100."""
    a_win, draw, b_win = _split_whole(
        [outcomes["a_win_pct"], outcomes["draw_pct"], outcomes["b_win_pct"]], 100
    )
    a_decision, a_stoppage = _split_whole(
        [outcomes["a_decision_pct"], outcomes["a_stoppage_pct"]], a_win
    )
    return {
        "a_win": a_win,
        "a_decision": a_decision,
        "a_stoppage": a_stoppage,
        "draw": draw,
        "b_win": b_win,
    }


def _round_of_a_hundred(fights: dict[str, np.ndarray], round_no: int) -> dict[str, int]:
    """One round fought a hundred times: who wins it."""
    took = fights["took"][round_no - 1][fights["active"][round_no - 1]]
    a_win, draw, b_win = _split_whole([_pct(took > 0), _pct(took == 0), _pct(took < 0)], 100)
    return {"a_win": a_win, "draw": draw, "b_win": b_win}


def _ahead_of_a_hundred(fights: dict[str, np.ndarray], round_no: int) -> dict[str, int]:
    """Who has won more rounds after this one, in a hundred fights that get there."""
    lead = _lead_after(fights, round_no)
    a, level, b = _split_whole([_pct(lead > 0), _pct(lead == 0), _pct(lead < 0)], 100)
    return {"round": round_no, "a_win": a, "draw": level, "b_win": b}


def _lead_after(fights: dict[str, np.ndarray], round_no: int) -> np.ndarray:
    """Slot A's rounds won minus Slot B's, in every fight still going after this round."""
    r = round_no - 1
    return fights["took"][:round_no].sum(axis=0)[fights["active"][r] & ~fights["finished"][r]]


def _opening_sized(dataset: RepoDataset, size: float) -> RepoDataset:
    """How open Slot B's usual guard is to a southpaw, scaled. It is our biggest single guess."""
    varied = copy.deepcopy(dataset)
    for mode in varied.stance_matrix.tactical_modes:
        if mode.mode_id == varied.fighter_b.mode_against(varied.fighter_a.stance):
            mode.open_stance_straight_exposure *= size
    return varied


def _as_open_as_b(dataset: RepoDataset) -> RepoDataset:
    """Slot A as easy to reach across the stances as Slot B's usual guard is."""
    varied = copy.deepcopy(dataset)
    a, b, modes = varied.fighter_a, varied.fighter_b, varied.stance_matrix.mode_map()
    his, other = modes[a.mode_against(b.stance)], modes[b.mode_against(a.stance)]
    his.open_stance_straight_exposure = other.open_stance_straight_exposure
    return varied


def _mirror(dataset: RepoDataset, fights: dict[str, np.ndarray], **run: Any) -> dict[str, Any]:
    """What Slot A's stance is worth in round one, and how much of that is our guess.

    The model knows his stance and how open Slot B's usual guard is to it. It does not know
    feet. That opening is one modeled prior, so it is also halved and made half as big again. The
    last test makes Slot A as open as Slot B. The film does not use any of this: scene 3 shows a study.
    """
    _, ordinary = _trace(_ordinary_stance(dataset), **run)

    def round_one(varied: RepoDataset) -> dict[str, int]:
        norms = matchup_norms(varied, varied.fighter_a, varied.fighter_b, None)
        as_he_is, turned = (
            _round_of_a_hundred(_trace(world, norms=norms)[1], 1)["a_win"]
            for world in (varied, _ordinary_stance(varied))
        )
        return {"a_win": as_he_is, "if_ordinary": turned}

    by_size = [
        {"opening": size, **round_one(_opening_sized(dataset, size))} for size in (0.5, 1.5)
    ]
    return {
        "round_one_of_100": _round_of_a_hundred(fights, 1),
        "if_ordinary_of_100": _round_of_a_hundred(ordinary, 1),
        "fight_if_ordinary_of_100": _in_a_hundred(_outcomes(ordinary, np.ones(STORY_BOUTS, dtype=bool))),
        "if_our_guess_is_off": by_size,
        "if_a_is_as_open_as_b": round_one(_as_open_as_b(dataset)),
    }


def _reading(dataset: RepoDataset, fights: dict[str, np.ndarray], **run: Any) -> dict[str, Any]:
    """Slot A's first rounds slipping away, and the fight if Slot B never learned."""
    _, unread = _trace(_b_never_learns(dataset), **run)
    everything = np.ones(fights["winner"].shape, dtype=bool)
    return {
        "rounds_of_100": [_round_of_a_hundred(fights, r) for r in range(1, SCARE_ROUND)],
        "usual_of_100": _in_a_hundred(_outcomes(fights, everything)),
        "b_never_learns_of_100": _in_a_hundred(_outcomes(unread, everything)),
    }


def _guard(dataset: RepoDataset, **run: Any) -> dict[str, Any]:
    """The whole fight with Slot B's hands low, or high, all night. On tape they were neither."""
    everything = np.ones(STORY_BOUTS, dtype=bool)
    return {
        name: _in_a_hundred(
            _outcomes(_trace(_guard_all_night(dataset, mode), **run)[1], everything)
        )
        for name, mode in (("low_all_night_of_100", HANDS_LOW), ("high_all_night_of_100", HANDS_HIGH))
    }


def _after_the_scare(dataset: RepoDataset, **run: Any) -> tuple[dict[str, int], np.ndarray]:
    """Slot B is hurt in round four of every fight. When he lasts it: who wins, and at what range."""
    _, fights = _trace(dataset, hurt_b=(SCARE_ROUND, True), **run)
    r = SCARE_ROUND - 1
    there = fights["active"][r] & ~fights["finished"][r]
    rest = fights["zones"][r + 1 :][fights["active"][r + 1 :] & there]
    return _in_a_hundred(_outcomes(fights, there)), rest


def _corner(dataset: RepoDataset, **run: Any) -> dict[str, Any]:
    """Slot B is hurt in round four and hears the bell. What each plan is worth from there."""
    plans = {}
    for name, world in _plans(dataset).items():
        of_100, rest = _after_the_scare(world, **run)
        plans[name] = {
            "of_100": of_100,
            "close_range_pct": round(float(rest[:, 2].mean()) * 100.0, 1),
            "clinch_pct": round(float(rest[:, 3].mean()) * 100.0, 1),
        }
    by_size = []
    for size in (0.5, 1.5):
        varied = _opening_sized(dataset, size)
        run["norms"] = matchup_norms(varied, varied.fighter_a, varied.fighter_b, None)
        b_wins = {name: _after_the_scare(w, **run)[0]["b_win"] for name, w in _plans(varied).items()}
        by_size.append({"opening": size, "b_win": b_wins})
    return {"after_round": SCARE_ROUND, "plans": plans, "if_our_guess_is_off": by_size}


def _in_his_head(dataset: RepoDataset, **run: Any) -> dict[str, Any]:
    """The second model: our opinion that the fight was in Slot B's head, as a bad night.

    `norms` must be the usual ones. They are set for each man at his best, so a man who is off form
    really does less.
    """
    constants = dataset.stance_matrix.constants

    def of_100(slot: str, **change: float) -> dict[str, int]:
        _, fights = _trace(_off_form(dataset, slot, **change), **run)
        return _in_a_hundred(_outcomes(fights, np.ones_like(fights["winner"], dtype=bool)))

    def on_a_bad_night(slot: str, stray: float) -> dict[str, int]:
        return of_100(slot, **_bad_night(getattr(dataset, f"fighter_{slot}"), stray, constants))

    typical = _bad_night(dataset.fighter_b, TYPICAL_BAD_NIGHT, constants)
    lands = dataset.fighter_b.empirical_baselines.total_connect_pct.value
    return {
        "of_100": on_a_bad_night("b", TYPICAL_BAD_NIGHT),
        "a_little_off_of_100": of_100(
            "b", throws=1 - A_LITTLE_OFF, lands=1 - A_LITTLE_OFF, is_hit=1 + A_LITTLE_OFF
        ),
        "one_in_ten_of_100": on_a_bad_night("b", RARE_BAD_NIGHT),
        "if_it_was_a_instead_of_100": on_a_bad_night("a", TYPICAL_BAD_NIGHT),
        "spreads_below_usual": round(TYPICAL_BAD_NIGHT, 3),
        "b_throws_less_pct": round(100.0 * (1.0 - typical["throws"]), 1),
        "b_lands_of_100": {"usual": round(lands, 1), "here": round(lands * typical["lands"], 1)},
        "a_little_off_pct": round(100.0 * A_LITTLE_OFF),
    }


def _final_test(dataset: RepoDataset, ran: dict[str, Any]) -> dict[str, Any]:
    """The saved result of the one run on held-out fights, for the film. Nothing is simulated here."""
    limits, seen = dataset.validation.thresholds, ran["metrics"]
    met = {
        "winners": seen["winner_calls"] >= limits.min_winner_calls,
        "rounds": seen["mean_round_brier"] <= limits.max_mean_round_brier,
        "landed": seen["median_connect_rel_error"] <= limits.max_median_connect_rel_error,
        "thrown": seen["median_thrown_rel_error"] <= limits.max_median_thrown_rel_error,
        "worst_fight": seen["worst_bout_round_brier"] <= limits.max_bout_round_brier,
        "levers": seen["mean_round_brier"] < seen["levers_off_round_brier"],
    }
    if list(met.values()).count(False) != len(ran["failures"]):
        raise ValueError("artifacts/final_test.json does not match the pass marks in validation.yaml")
    ours = {dataset.fighter_a.fighter_id: "a", dataset.fighter_b.fighter_id: "b"}
    named = {f.fighter_id: f for f in dataset.all_fighters.values()}
    fights = []
    for spec, bout in zip(dataset.validation.holdout_bouts, ran["bouts"], strict=True):
        him, other = sorted((spec.fighter_a_id, spec.fighter_b_id), key=lambda i: i not in ours)
        fights.append({
            "winner": ours[him],
            "opponent": named[other].short_name.title(),
            "year": named[other].era_end_year,
            "gave_of_100": _whole(100.0 * bout["actual_result_prob"]),
        })
    return {
        "status": ran["status"],
        "run_on": ran["run_on"],
        "met": met,
        "fights": fights,
        "settings": len(dataset.parameters.shared_levers),
        "round_error": {"ours": round(seen["mean_round_brier"], 3), "without": round(seen["levers_off_round_brier"], 3)},
    }


def _pace(fights: dict[str, np.ndarray], slot: int) -> list[float]:
    """Punches thrown per round by the men still there to throw them."""
    return [
        float(thrown[on][:, slot].mean())
        for thrown, on in zip(fights["thrown"], fights["active"], strict=True)
    ]


def _late_over_early(pace: list[float]) -> float:
    return sum(pace[8:]) / sum(pace[:4])


def _late_drop(pace: list[float]) -> int:
    """How many fewer punches a round he throws in the last four rounds than in the first four."""
    return round((sum(pace[:4]) - sum(pace[8:])) / 4)


def _body_shots(fights: dict[str, np.ndarray], slot: int, thrower: FighterProfile) -> float:
    """Body shots landed by one man over twelve rounds, in fights that go twelve."""
    distance = fights["method"] != 1
    share = float(thrower.empirical_baselines.body_shot_share_of_landed.value)
    return float(fights["landed"][:, distance, slot].sum(axis=0).mean()) * share


def _usual_night(
    dataset: RepoDataset, fighter: FighterProfile, **run: Any
) -> dict[str, np.ndarray]:
    """This fighter, as Slot A, against an average opponent."""
    rival = dataset.league_average
    norms = matchup_norms(dataset, fighter, rival, run.get("overrides"), **run.pop("effort", {}))
    return _trace(dataset, **{**run, "norms": norms, "fighters": (fighter, rival)})[1]


def _bill(dataset: RepoDataset, fights: dict[str, np.ndarray], **run: Any) -> dict[str, Any]:
    """The body shots each man takes, tonight and on a usual night, and what they do to his pace.

    How many land comes from the fighters' rates. How much each one costs is our estimate, so
    it is also halved and made half as big again.
    """
    a, b, rival = dataset.fighter_a, dataset.fighter_b, dataset.league_average
    bill: dict[str, Any] = {}
    for side, slot, fighter, other in (("a", 0, a, b), ("b", 1, b, a)):
        usual = _usual_night(dataset, fighter)
        # Whole numbers, because the voice and the picture must say the same one.
        bill[side] = {
            "body_shots_usual": round(_body_shots(usual, 1, rival)),
            "body_shots_here": round(_body_shots(fights, 1 - slot, other)),
            "pace_usual": [round(x, 1) for x in _pace(usual, 0)],
            "pace_here": [round(x, 1) for x in _pace(fights, slot)],
            "late_drop_usual": _late_drop(_pace(usual, 0)),
            "late_drop_here": _late_drop(_pace(fights, slot)),
        }
    # Give Slot B only his usual number of body shots, and see whether he still slows down.
    lighter = copy.deepcopy(dataset)
    share = lighter.fighter_a.empirical_baselines.body_shot_share_of_landed
    share.value *= bill["b"]["body_shots_usual"] / bill["b"]["body_shots_here"]
    bill["b"]["late_pace_if_usual_body_shots"] = round(
        _late_over_early(_pace(_trace(lighter, **run)[1], 1)), 2
    )
    by_size = []
    for size in (0.5, 1.5):
        varied = copy.deepcopy(dataset)
        varied.stance_matrix.constants.body_shot_fatigue_weight *= size
        _, again = _trace(varied, norms=matchup_norms(varied, a, b, None))
        by_size.append(
            {
                "cost": size,
                "b_body_shots": round(_body_shots(again, 0, a), 1),
                "b_late_pace": round(_late_over_early(_pace(again, 1)), 3),
            }
        )
    bill["if_our_guess_is_off"] = by_size
    return bill


def _scare(dataset: RepoDataset, round_no: int, **run: Any) -> dict[str, Any]:
    """What an ordinary hurting shot on Slot B in this round does to the fight.

    Every fight that gets there is run with the shot and without it, on the same luck. Sorting fights by
    whether it happened to land would not do: it lands more often on Slot A's better nights.
    """
    r = round_no - 1
    (_, hit), (_, spared) = (_trace(dataset, hurt_b=(round_no, lands), **run) for lands in (True, False))
    there = hit["active"][r]
    lasts = there & ~hit["finished"][r]
    if_hurt, if_not = _outcomes(hit, there), _outcomes(spared, there)
    return {
        "round": round_no,
        "knocked_down_pct": _pct(hit["down_b"][r][there] > 0),
        "survives_round_pct": _pct(lasts[there]),
        "if_hurt": if_hurt,
        "if_not": if_not,
        "if_hurt_of_100": _in_a_hundred(if_hurt),
        "if_not_of_100": _in_a_hundred(if_not),
        # He was hurt, and he heard the bell.
        "if_he_lasts_of_100": _in_a_hundred(_outcomes(hit, lasts)),
        # Of the stoppages the shot adds, how many come in that same round.
        "stopped_there_pct": _pct((hit["winner"] == 1)[there] & hit["finished"][r][there]),
    }


def _rounds(fights: dict[str, np.ndarray]) -> list[dict[str, Any]]:
    lead = np.cumsum(fights["took"], axis=0)
    rows = []
    for r in range(len(lead)):
        on = fights["active"][r]
        rows.append(
            {
                "round": r + 1,
                "a_wins_round_pct": _pct(fights["took"][r][on] > 0),
                "b_wins_round_pct": _pct(fights["took"][r][on] < 0),
                "a_ahead_pct": _pct(lead[r][on] > 0),
                "level_pct": _pct(lead[r][on] == 0),
                "b_ahead_pct": _pct(lead[r][on] < 0),
            }
        )
    return rows


def _late_fade(dataset: RepoDataset, fights: dict[str, np.ndarray]) -> dict[str, Any]:
    """Late output (R9-12) over early output (R1-4): each man's norm, and in this fight."""
    fade = {}
    for side, slot, fighter in (("a", 0, dataset.fighter_a), ("b", 1, dataset.fighter_b)):
        norm = float(fighter.empirical_baselines.late_round_output_retention_ratio.value)
        fade[side] = {
            "usual": round(norm, 2),
            "here": round(_late_over_early(_pace(fights, slot)), 2),
        }
    return fade


def _one_fight(fights: dict[str, np.ndarray], i: int) -> dict[str, Any]:
    rows = []
    for r in range(len(fights["took"])):
        zones = fights["zones"][r][i]
        rows.append(
            {
                "round": r + 1,
                "won_by": {1: "a", 0: "even", -1: "b"}[int(fights["took"][r][i])],
                "a_landed": round(float(fights["landed"][r][i][0]), 1),
                "a_thrown": round(float(fights["thrown"][r][i][0]), 1),
                "b_landed": round(float(fights["landed"][r][i][1]), 1),
                "b_thrown": round(float(fights["thrown"][r][i][1]), 1),
                "a_hurt": bool(fights["hurt_a"][r][i]),
                "b_hurt": bool(fights["hurt_b"][r][i]),
                "a_down": int(fights["down_a"][r][i]),
                "b_down": int(fights["down_b"][r][i]),
                "pocket_share": round(float(zones[2]), 2),
                "clinch_share": round(float(zones[3]), 2),
            }
        )
    totals = fights["scores"][-1][i]
    return {
        "winner": {1: "a", 0: "draw", -1: "b"}[int(fights["winner"][i])],
        "cards_a_b": [[int(totals[0][j]), int(totals[1][j])] for j in range(totals.shape[1])],
        # Each judge's card after nine rounds, as the film stops there.
        "cards_after_nine": [[int(a), int(b)] for a, b in fights["scores"][8][i].T],
        "rounds": rows,
    }


def _this_late(job: tuple[RepoDataset, Any, int]) -> dict[str, Any]:
    dataset, norms, rounds = job
    late = _solve_later(dataset, rounds, norms=norms)
    split = _in_a_hundred(_outcomes(late, np.ones(late["winner"].shape, dtype=bool)))
    a_win, b_win = (float((late["winner"] == who).mean()) * 100.0 for who in (1, -1))
    return {"rounds": rounds, "of_100": split, "a_win_pct": a_win, "b_win_pct": b_win}


def _solving(
    fights: dict[str, np.ndarray], late: dict[str, np.ndarray], curve: list[dict[str, Any]]
) -> dict[str, Any]:
    """What being late costs Slot B: in every fight, in those he would have won, round by round."""
    everything = np.ones(fights["winner"].shape, dtype=bool)
    his_wins = _outcomes(late, fights["winner"] == -1)
    a_wins = [step["a_win_pct"] for step in curve]
    ahead = next((s["rounds"] for s in curve if s["of_100"]["a_win"] > s["of_100"]["b_win"]), None)
    return {
        "rounds_late": LATE_ROUNDS,
        "on_time": _outcomes(fights, everything),
        "late": _outcomes(late, everything),
        "his_wins_run_late": his_wins,
        "his_wins_run_late_of_100": _in_a_hundred(his_wins),
        "late_helped_him_pct": _pct(late["winner"] < fights["winner"]),
        "by_rounds_late": [{"rounds": s["rounds"], **s["of_100"]} for s in curve],
        "a_gains_each_round": [round(b - a, 1) for a, b in pairwise(a_wins)],
        # In whole fights out of a hundred, as the film shows them.
        # The step before he goes ahead is the closest he gets from behind.
        "a_draws_level_at": ahead - 1 if ahead else None,
        "a_is_favourite_from": ahead,
    }


def _batch_seed(dataset: RepoDataset, batch: int) -> int:
    """Batch 0 is the one every number in the film comes from."""
    return dataset.parameters.simulation_config.seed if batch == 0 else SEARCH_SEEDS + batch


def _card_gap(fights: dict[str, np.ndarray], rounds: int, pick: np.ndarray) -> np.ndarray:
    """The furthest any judge's lead is from the lead shown on screen, after this many rounds."""
    cards = fights["scores"][rounds - 1][pick]
    shown = fights["took"][:rounds][:, pick].sum(axis=0)
    return np.abs(cards[:, 0] - cards[:, 1] - shown[:, None]).max(axis=1)


def _fits_twin_rule(fights: dict[str, np.ndarray], late: dict[str, np.ndarray]) -> np.ndarray:
    downs = sum(f[key].sum(axis=0) for f in (fights, late) for key in ("down_a", "down_b"))
    fits = downs == 0
    for run, rounds, winner in ((fights, TWIN_ROUNDS, -1), (late, TWIN_ROUNDS_LATE, 1)):
        fits &= (run["took"] == np.array(rounds)[:, None]).all(axis=0)
        hurts = run["hurt_a"].sum(axis=0) + run["hurt_b"].sum(axis=0)
        fits &= run["hurt_b"][SCARE_ROUND - 1] & (hurts == 1)
        fits &= (run["winner"] == winner) & (run["method"] != 1)
        after_nine = run["scores"][8]
        fits &= (after_nine[:, 0] > after_nine[:, 1]).all(axis=1)
    # Scene 8 reads both counts of round nine aloud, in whole punches.
    ninth = np.floor(fights["landed"][8] + 0.5)
    fits &= (ninth[:, 1] > ninth[:, 0]) & (ninth[:, 1] <= ninth[:, 0] + 3)
    return np.where(fits)[0]


def _search_batch(job: tuple[RepoDataset, Any, int]) -> list[dict[str, Any]]:
    dataset, norms, batch = job
    run = {"norms": norms, "seed": _batch_seed(dataset, batch)}
    fights, late = _trace(dataset, **run)[1], _solve_later(dataset, **run)
    pick = _fits_twin_rule(fights, late)
    gaps = [_card_gap(f, r, pick) for f, r in ((fights, 9), (fights, 12), (late, 12))]
    return [
        {"batch": batch, "index": int(i), "card_gap": max(g), "card_gaps_total": sum(g)}
        for i, *g in zip(pick, *(g.tolist() for g in gaps), strict=True)
    ]


def find_featured_fight(root: Path, dataset: RepoDataset) -> dict[str, Any]:
    """Search TWIN_BATCHES batches for the film's one fight. Run it again whenever the model changes."""
    norms = matchup_norms(dataset, dataset.fighter_a, dataset.fighter_b, None)
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        jobs = [(dataset, norms, batch) for batch in range(TWIN_BATCHES)]
        found = [f for batch in pool.map(_search_batch, jobs, chunksize=5) for f in batch]
    if not found:
        raise ValueError("No fight fits TWIN_RULE any more. Scene 'two_endings' needs a rethink.")
    best = min(found, key=lambda f: (f["card_gap"], f["card_gaps_total"], f["batch"], f["index"]))
    sim, _ = _trace(dataset, norms=norms)
    featured = {
        "config_hash": sim["metadata"]["config_hash"],
        "rule": TWIN_RULE,
        "fights_searched": TWIN_BATCHES * STORY_BOUTS,
        "fits_the_rule": len(found),
        **best,
    }
    path = root / "artifacts" / FEATURED_FILE
    path.write_text(json.dumps(featured, indent=2) + "\n", encoding="utf-8")
    return featured


def _twins(dataset: RepoDataset, featured: dict[str, Any], config_hash: str, **run: Any) -> dict[str, Any]:
    """The film's one fight, run twice: being late decides it."""
    if featured["config_hash"] != config_hash:
        raise ValueError(
            "The model has changed since the film's fight was picked: python -m engine.story --find-fight"
        )
    run["seed"] = _batch_seed(dataset, featured["batch"])
    (_, fights), late = _trace(dataset, **run), _solve_later(dataset, **run)
    index = featured["index"]
    if index not in _fits_twin_rule(fights, late):
        raise ValueError("The film's fight no longer fits TWIN_RULE: python -m engine.story --find-fight")
    number = featured["batch"] * STORY_BOUTS + index + 1
    return {
        **{k: featured[k] for k in ("rule", "fights_searched", "fits_the_rule")},
        "on_time": {"fight_number": number, **_one_fight(fights, index)},
        "late": {"fight_number": number, **_one_fight(late, index)},
    }


def _rematch(dataset: RepoDataset) -> dict[str, Any]:
    """The same two men twice: of the rematches we have counts for, the two closest together in time.

    `man` is the one who is not in our fight.
    """
    ours = {
        dataset.validation.baseline_windows[f.fighter_id].boxer for f in (dataset.fighter_a, dataset.fighter_b)
    }
    met: dict[frozenset[str], list[Any]] = {}
    for fight in sorted(dataset.counted_fights.values(), key=lambda f: f.date):
        if fight.punches and fight.rounds_fought == 12:
            met.setdefault(frozenset(fight.boxers), []).append(fight)
    pairs = [pair for fights in met.values() for pair in pairwise(fights)]
    nights = min(pairs, key=lambda p: date.fromisoformat(p[1].date) - date.fromisoformat(p[0].date))
    man, other = sorted(nights[0].boxers, key=lambda name: name in ours)
    return {
        "man": man,
        "other": other,
        "nights": [
            {
                "bout_id": fight.bout_id,
                "date": fight.date,
                "thrown": fight.punches[man].thrown,
                "landed": fight.punches[man].landed,
                "other_landed": fight.punches[other].landed,
            }
            for fight in nights
        ],
    }


def _nights(dataset: RepoDataset, fights: dict[str, np.ndarray], **run: Any) -> dict[str, Any]:
    """How much is the night itself? Two real nights, then every fight again on another one.

    The size of a good or bad night comes from how far real men strayed from their forecasts.
    """
    seed = dataset.parameters.simulation_config.seed
    _, other_night = _trace(dataset, night_seed=(seed, OTHER_NIGHT), **run)
    probe = {"seed": seed + OTHER_RING, "night_seed": (seed, 1)}
    _, other_ring = _trace(dataset, **probe, **run)
    held_out = {b.bout_id for b in dataset.validation.holdout_bouts}
    return {
        "rematch": _rematch(dataset),
        # How many fights each man's own punch rates rest on.
        "his_rates_come_from": {
            slot: len(dataset.validation.baseline_windows[f.fighter_id].bouts)
            for slot, f in (("a", dataset.fighter_a), ("b", dataset.fighter_b))
        },
        "sized_from_fights": len({r.bout_id for r, _ in misses(rows(dataset), OUTPUT, held_out)}),
        "result_changes_of_100": round(_pct(other_night["winner"] != fights["winner"])),
        "result_changes_if_only_ring_luck_of_100": round(
            _pct(other_ring["winner"] != fights["winner"])
        ),
    }


def _mirrored(seed: int, index: int) -> Callable[[float], float]:
    """Normal errors of a given size. Re-runs 0 and 1 get the same ones with opposite signs, and so on."""
    rng, side = np.random.default_rng(seed + index // 2), 1.0 if index % 2 == 0 else -1.0
    return lambda size: side * float(rng.normal(0.0, size))


def _other_guesses(world: RepoDataset, index: int, only: str | None) -> None:
    """Our guesses about guards, stances and body shots, each off by its own factor.

    Slot B's usual guard is blended again from the two it is a mix of, so that holding either of them
    all night means the same thing here as in his usual fight.
    """
    err = _mirrored(world.parameters.simulation_config.seed + 6000, index)

    def factor() -> float:
        return max(0.0, 1.0 + err(GUESS_ERROR))

    matrix, modes = world.stance_matrix, world.stance_matrix.mode_map()
    body, mix = factor(), factor()
    if only in (None, "body_shots"):
        matrix.constants.body_shot_fatigue_weight *= body
    if only not in (None, "guards"):
        return
    usual = modes[world.fighter_b.mode_against(world.fighter_a.stance)]
    low, high = modes[HANDS_LOW], modes[HANDS_HIGH]
    opening = "open_stance_straight_exposure"
    share = (getattr(low, opening) - getattr(usual, opening)) / (
        getattr(low, opening) - getattr(high, opening)
    )
    for mode in matrix.tactical_modes:
        for name in GUARD_NUMBERS:
            setattr(mode, name, getattr(mode, name) * factor())
    share = min(1.0, share * mix)
    for name in GUARD_NUMBERS:
        setattr(usual, name, getattr(low, name) + share * (getattr(high, name) - getattr(low, name)))


@dataclass(frozen=True)
class Drawn:
    """What the real fights allow, for one re-run: stoppage settings, and rates by fighter."""

    stops: dict[str, float]
    rates: dict[str, dict[str, float]]


def _nudged(dataset: RepoDataset, index: int, drawn: Drawn, only: str | None = None) -> RepoDataset:
    """The matchup with every input off by a plausible error, or `only` one kind of input."""
    world = copy.deepcopy(dataset)
    if only in (None, "stoppages"):
        for name, value in drawn.stops.items():
            setattr(world.stance_matrix.constants, name, value)
    if only in (None, "guards", "body_shots"):
        _other_guesses(world, index, only)
    kinds = {n: "knockdowns" if "knockdown" in n else "punch_stats" for r in drawn.rates.values() for n in r}
    rates = {
        who: {n: v for n, v in his.items() if only in (None, kinds[n])} for who, his in drawn.rates.items()
    }
    world = replace(
        world,
        **{
            slot: with_rates(getattr(world, slot), rates)
            for slot in ("fighter_a", "fighter_b", "league_average")
        },
    )
    err = _mirrored(dataset.parameters.simulation_config.seed + 5000, index)
    for fighter in (world.fighter_a, world.fighter_b):
        base = fighter.empirical_baselines
        power, body, late = (float(np.exp(err(ASSUMED_ERROR))) for _ in range(3))
        if only in (None, "punch_stats"):
            # Power punches never land less often than punches overall.
            base.power_connect_pct.value = max(base.total_connect_pct.value, power * base.power_connect_pct.value)
            base.body_shot_share_of_landed.value *= body
            retention = base.late_round_output_retention_ratio
            retention.value = min(1.1, late * retention.value)
        for name in ("perceptual_download_skill", "guard_entropy_filter", "crisis_composure"):
            nudged = getattr(fighter.tactical_traits, name) + err(TRAIT_ERROR)
            if only in (None, "traits"):
                setattr(fighter.tactical_traits, name, float(np.clip(nudged, 0.05, 0.99)))
    return world


def _one_kind_of_error(
    job: tuple[RepoDataset, dict[str, float] | None, int, Drawn, str],
) -> float:
    """Slot A's wins when only one kind of input is wrong. "theories" are the seven levers."""
    dataset, levers, index, drawn, kind = job
    world = _nudged(dataset, index, drawn, only=kind)
    norms = matchup_norms(
        world, world.fighter_a, world.fighter_b, levers, num_bouts=BAND_CALIBRATION_BOUTS
    )
    _, fights = _trace(world, overrides=levers, num_bouts=VARIED_BOUTS, norms=norms)
    return float((fights["winner"] == 1).mean())


def _varied_world(
    job: tuple[RepoDataset, dict[str, float], int, Drawn],
) -> dict[str, float]:
    """Re-run the fight with every fighter input and stoppage setting off by a plausible error."""
    dataset, levers, index, drawn = job
    world = _nudged(dataset, index, drawn)
    effort = {"num_bouts": BAND_CALIBRATION_BOUTS}
    norms = matchup_norms(world, world.fighter_a, world.fighter_b, levers, **effort)
    run = {"overrides": levers, "num_bouts": VARIED_BOUTS, "norms": norms}
    _, fights = _trace(world, **run)
    late = _solve_later(world, **run)
    _, other_night = _trace(
        world, night_seed=(world.parameters.simulation_config.seed, OTHER_NIGHT), **run
    )
    _, ordinary = _trace(_ordinary_stance(world), **run)
    _, unread = _trace(_b_never_learns(world), **run)
    _, hands_low = _trace(_guard_all_night(world, HANDS_LOW), **run)
    b_wins = {plan: _after_the_scare(varied, **run)[0]["b_win"] for plan, varied in _plans(world).items()}
    scare = _scare(world, SCARE_ROUND, **run)
    gain = {k: scare["if_hurt"][k] - scare["if_not"][k] for k in ("a_win_pct", "a_stoppage_pct")}
    usual_a, usual_b = (
        _usual_night(world, f, overrides=levers, num_bouts=VARIED_BOUTS, effort=effort)
        for f in (world.fighter_a, world.fighter_b)
    )
    ahead = {r: float(np.sign(_lead_after(fights, r)).mean()) for r in (COUNT_FROM, COUNT_ROUND)}
    first, third = (float((fights["took"][r][fights["active"][r]] > 0).mean()) for r in (0, 2))
    took, on, winner = fights["took"], fights["active"], fights["winner"]
    seen_a, seen_b = _measured(world.fighter_a), _measured(world.fighter_b)
    return {
        "busier": seen_a["thrown_a_round"] - seen_b["thrown_a_round"],
        "easier_to_hit": seen_a["hit_pct"] - seen_b["hit_pct"],
        "a_win": float((winner == 1).mean()),
        "b_win": float((winner == -1).mean()),
        "early": float(took[:4][on[:4]].mean()),
        "late": float(took[8:][on[8:]].mean()),
        "lift": gain["a_win_pct"],
        "lift_by_stoppage": gain["a_stoppage_pct"],
        "distance": float((fights["method"] != 1).mean()),
        "round_one": first,
        "round_one_minus_three": first - third,
        "stance": first - float((ordinary["took"][0] > 0).mean()),
        "unread": float((unread["winner"] == 1).mean()),
        "hands_low": float((hands_low["winner"] == 1).mean() - (winner == 1).mean()),
        "hands_high_edge": b_wins["hands_high"] - max(b_wins["hold"], b_wins["fight_back"]),
        "slows_a": _late_over_early(_pace(usual_a, 0)) - _late_over_early(_pace(fights, 0)),
        "slows_b": _late_over_early(_pace(usual_b, 0)) - _late_over_early(_pace(fights, 1)),
        "body_b": _body_shots(fights, 0, world.fighter_a)
        - _body_shots(usual_b, 1, world.league_average),
        "ahead_after_eight": ahead[COUNT_ROUND],
        "lead_lost": ahead[COUNT_FROM] - ahead[COUNT_ROUND],
        "being_late": float((late["winner"] == 1).mean() - (winner == 1).mean()),
        "other_night": float((other_night["winner"] != winner).mean()),
        # Too few wins to take a share of in some worlds.
        "wins_lost": float((late["winner"][winner == -1] != -1).mean())
        if (winner == -1).sum() >= 30
        else float("nan"),
    }


def _how_sure(
    worlds: list[dict[str, float]], one_kind: dict[str, list[float]]
) -> dict[str, Any]:
    col = {k: np.array([w[k] for w in worlds]) for k in worlds[0]}
    p10, p50, p90 = np.percentile(col["a_win"], [10, 50, 90]) * 100.0
    return {
        "worlds": len(worlds),
        "assumed_errors": (
            "punch and knockdown rates and stoppage settings from what the real fights allow, "
            f"body-shot share, late pace and power accuracy {ASSUMED_ERROR:.0%}, "
            f"traits {TRAIT_ERROR} (one standard deviation), levers from their stated ranges, "
            "guards, stances and the cost of a body shot 50% (8 in 10)"
        ),
        "a_win_pct_p10_p50_p90": [round(float(x), 1) for x in (p10, p50, p90)],
        "a_wins_more_than_b_pct": _pct(col["a_win"] > col["b_win"]),
        # The same spread when only one kind of input is wrong.
        "a_win_pct_p10_p50_p90_if_only": {
            kind: [round(float(x) * 100.0, 1) for x in np.percentile(wins, [10, 50, 90])]
            for kind, wins in one_kind.items()
        },
        # Every re-run, for the film to draw: Slot A's wins, and which findings survived it.
        "each_world": [
            {
                "a_win_pct": round(w["a_win"] * 100.0, 1),
                "b_win_pct": round(w["b_win"] * 100.0, 1),
                "goes_the_distance": bool(w["distance"] > 0.5),
                "late_helps_a": bool(w["being_late"] > 0),
            }
            for w in worlds
        ],
        "a_round_one_gain_from_stance_p10_p50_p90": [
            round(float(x) * 100.0, 1) for x in np.percentile(col["stance"], [10, 50, 90])
        ],
        "a_win_pct_if_b_never_learns_p10_p50_p90": [
            round(float(x) * 100.0, 1) for x in np.percentile(col["unread"], [10, 50, 90])
        ],
        "a_gain_if_b_keeps_hands_low_p10_p50_p90": [
            round(float(x) * 100.0, 1) for x in np.percentile(col["hands_low"], [10, 50, 90])
        ],
        "a_gain_if_b_is_late_p10_p50_p90": [
            round(float(x) * 100.0, 1) for x in np.percentile(col["being_late"], [10, 50, 90])
        ],
        "result_changes_on_another_night_p10_p50_p90": [
            round(float(x) * 100.0, 1) for x in np.percentile(col["other_night"], [10, 50, 90])
        ],
        "b_wins_lost_of_100_if_he_is_late_p10_p50_p90": [
            round(float(x) * 100.0, 1) for x in np.nanpercentile(col["wins_lost"], [10, 50, 90])
        ],
        "holds_in_pct_of_worlds": {
            "most_fights_go_the_distance": _pct(col["distance"] > 0.5),
            "a_does_better_early_than_late": _pct(col["early"] > col["late"]),
            "a_wins_most_early_rounds": _pct(col["early"] > 0),
            "a_wins_round_one_more_often_than_not": _pct(col["round_one"] > 0.5),
            "a_stance_helps_him_in_round_one": _pct(col["stance"] > 0),
            "a_wins_round_three_less_than_round_one": _pct(col["round_one_minus_three"] > 0),
            "a_wins_most_fights_if_b_never_learns": _pct(col["unread"] > 0.5),
            "b_learning_costs_a_fights": _pct(col["unread"] > col["a_win"]),
            "b_wins_most_late_rounds": _pct(col["late"] < 0),
            "hands_high_beats_holding_or_fighting_back": _pct(col["hands_high_edge"] > 0),
            "a_slows_more_than_usual": _pct(col["slows_a"] > 0),
            "b_slows_more_than_usual": _pct(col["slows_b"] > 0),
            "b_takes_more_body_shots_than_usual": _pct(col["body_b"] > 0),
            "b_ahead_after_eight_more_often_than_a": _pct(col["ahead_after_eight"] < 0),
            "a_lead_shrinks_from_round_three_to_eight": _pct(col["lead_lost"] > 0),
            "hurting_b_in_round_four_helps_a": _pct(col["lift"] > 0),
            "most_of_that_is_stoppages": _pct(col["lift_by_stoppage"] > 0.5 * col["lift"]),
            "b_solving_him_later_helps_a": _pct(col["being_late"] > 0),
            "a_throws_more_than_b": _pct(col["busier"] > 0),
            "b_is_harder_to_hit_than_a": _pct(col["easier_to_hit"] > 0),
        },
    }


def build_story(dataset: RepoDataset, featured: dict[str, Any]) -> dict[str, Any]:
    """Collect every story fact for the headline matchup."""
    norms = matchup_norms(dataset, dataset.fighter_a, dataset.fighter_b, None)
    sim, fights = _trace(dataset, norms=norms)
    late = _solve_later(dataset, norms=norms)
    cfg = dataset.parameters.simulation_config
    levers = _sample_correlated_shelf_lhs(
        dataset, VARIED_WORLDS, cfg.prior_correlation_rho, cfg.seed + 2003
    )
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        # Its own seed, so every other error is drawn as it would be without it.
        stops = plausible(dataset, VARIED_WORLDS, cfg.seed + 2004, over=pool.map)
        rates = plausible_rates(dataset, VARIED_WORLDS, cfg.seed + 2005)
        drawn = [Drawn(s, r) for s, r in zip(stops, rates, strict=True)]
        # The workers get on with these while this process does the rest.
        curve = pool.map(_this_late, [(dataset, norms, n) for n in LATE_CURVE])
        worlds = pool.map(
            _varied_world,
            [(dataset, lv, i, drawn[i]) for i, lv in enumerate(levers)],
            chunksize=5,
        )
        kinds = ("punch_stats", "knockdowns", "traits", "theories", "stoppages", "guards", "body_shots")
        one_kind = {
            kind: pool.map(
                _one_kind_of_error,
                [
                    (dataset, lv if kind == "theories" else None, i, drawn[i], kind)
                    for i, lv in enumerate(levers)
                ],
                chunksize=5,
            )
            for kind in kinds
        }
        lead = np.abs(np.cumsum(fights["took"], axis=0)[-1][fights["method"] != 1])
        scares = [_scare(dataset, r, norms=norms) for r in range(1, 13)]
        hurt = [fights["hurt_b"][r][fights["active"][r]] for r in range(12)]
        return {
            "metadata": {
                "engine_version": ENGINE_VERSION,
                "matchup_id": dataset.matchup.matchup_id,
                "config_hash": sim["metadata"]["config_hash"],
                "seed": cfg.seed,
                "fights": STORY_BOUTS,
            },
            "overall": {
                **_outcomes(fights, np.ones(STORY_BOUTS, dtype=bool)),
                "distance_pct": _pct(fights["method"] != 1),
                "decided_by_two_rounds_or_less_pct": _pct(lead <= 2),
                "b_hurt_at_least_once_pct": _pct(fights["hurt_b"].any(axis=0)),
                "a_hurt_at_least_once_pct": _pct(fights["hurt_a"].any(axis=0)),
            },
            "measured": {"a": _measured(dataset.fighter_a), "b": _measured(dataset.fighter_b)},
            "rounds": _rounds(fights),
            "late_fade": _late_fade(dataset, fights),
            "mirror": _mirror(dataset, fights, norms=norms),
            "reading": _reading(dataset, fights, norms=norms),
            "scare": scares[SCARE_ROUND - 1] | {"chance_pct": _pct(hurt[SCARE_ROUND - 1])},
            "corner": _corner(dataset, norms=norms),
            "bill": _bill(dataset, fights, norms=norms),
            "ahead_of_100": [_ahead_of_a_hundred(fights, r) for r in range(1, 13)],
            "scare_by_round": [
                {k: s[k] for k in ("round", "if_hurt_of_100", "if_not_of_100")} | {"chance_pct": _pct(landed)}
                for s, landed in zip(scares, hurt, strict=True)
            ],
            "guard": _guard(dataset, norms=norms),
            "tape": _tape(dataset),
            "solving": _solving(fights, late, list(curve)),
            "nights": _nights(dataset, fights, norms=norms),
            "in_his_head": _in_his_head(dataset, norms=norms),
            "twins": _twins(dataset, featured, sim["metadata"]["config_hash"], norms=norms),
            "how_sure": _how_sure(list(worlds), {kind: list(wins) for kind, wins in one_kind.items()}),
        }


def _whole(value: float) -> int:
    """Rounded the way the film's own code rounds, so the voice and the picture agree."""
    return int(value + 0.5)


def _tape(dataset: RepoDataset) -> dict[str, Any] | None:
    """How high Slot B held his hands in the real fight we coded, before and after our theory's round."""
    tape = next((scene.tape for scene in dataset.film3d_scenes if scene.tape), None)
    if tape is None:
        return None
    with (dataset.root / tape.log).open(encoding="utf-8") as log:
        frames = list(csv.DictReader(log))

    def high_of_100(coder: str, rounds: range) -> int:
        seen = [f[coder] for f in frames if int(f["round"]) in rounds and f[coder] in ("H", "M", "L")]
        return _whole(100.0 * seen.count("H") / len(seen))

    early, late = range(1, tape.expected_from_round), range(tape.expected_from_round, 13)
    both = [(f["coder_1"], f["coder_2"]) for f in frames]
    shared = [pair for pair in both if all(code in ("H", "M", "L") for code in pair)]
    return {
        "frames": len(frames),
        "rounds": [
            {"round": r}
            | {
                name: sum(f["coder_1"] == code for f in frames if int(f["round"]) == r)
                for name, code in (("high", "H"), ("middle", "M"), ("low", "L"), ("unclear", "X"))
            }
            for r in range(1, 13)
        ],
        "high_of_100": {
            name: {"early": high_of_100(coder, early), "late": high_of_100(coder, late)}
            for name, coder in (("first_count", "coder_1"), ("second_count", "coder_2"))
        },
        "counts_agree_of_100": _whole(100.0 * sum(a == b for a, b in shared) / len(shared)),
    }


def scene_facts(story: dict[str, Any]) -> dict[str, Any]:
    """The numbers a scene's narration and captions may refer to by name."""
    scare = story["scare"]
    hurt, unhurt, lasts = (scare[k] for k in ("if_hurt_of_100", "if_not_of_100", "if_he_lasts_of_100"))
    solving, nights = story["solving"], story["nights"]
    head = story["in_his_head"]
    kept = solving["his_wins_run_late_of_100"]["b_win"]
    ours, ours_late = (story["twins"][k]["rounds"] for k in ("on_time", "late"))
    after_nine = [r["won_by"] for r in ours[:9]]
    changed = sum(a["won_by"] != b["won_by"] for a, b in zip(ours, ours_late, strict=True))
    each_round = solving["a_gains_each_round"]
    reading = story["reading"]
    first, second, third = (r["a_win"] for r in reading["rounds_of_100"])
    sure = story["how_sure"]
    plans, bill = story["corner"]["plans"], story["bill"]
    ahead = {split["round"]: split for split in story["ahead_of_100"]}
    return {
        "a_pace": _whole(story["measured"]["a"]["thrown_a_round"]),
        "b_pace": _whole(story["measured"]["b"]["thrown_a_round"]),
        "a_hit": _whole(story["measured"]["a"]["hit_pct"]),
        "b_hit": _whole(story["measured"]["b"]["hit_pct"]),
        "round_one": first,
        "round_two": second,
        "round_three": third,
        "a_win_fight": reading["usual_of_100"]["a_win"],
        "b_win_fight": reading["usual_of_100"]["b_win"],
        "a_win_in_his_head": head["of_100"]["a_win"],
        "b_win_in_his_head": head["of_100"]["b_win"],
        "fights": f"{story['twins']['fights_searched'] // 1_000_000} million",
        "held_out": WORDS[len(story["final_test"]["fights"])],
        "worlds": sure["worlds"],
        "a_win_low": _whole(sure["a_win_pct_p10_p50_p90"][0]),
        "a_win_high": _whole(sure["a_win_pct_p10_p50_p90"][2]),
        "a_win_hands_low": story["guard"]["low_all_night_of_100"]["a_win"],
        "a_win_hands_high": story["guard"]["high_all_night_of_100"]["a_win"],
        "a_win_unread": reading["b_never_learns_of_100"]["a_win"],
        "b_win_hold": plans["hold"]["of_100"]["b_win"],
        "b_win_fight_back": plans["fight_back"]["of_100"]["b_win"],
        "b_win_hands_high": plans["hands_high"]["of_100"]["b_win"],
        "b_body_usual": bill["b"]["body_shots_usual"],
        "b_body_here": bill["b"]["body_shots_here"],
        "b_late_drop": WORDS[bill["b"]["late_drop_here"]],
        "a_ahead_after_three": ahead[COUNT_FROM]["a_win"],
        "a_ahead_after_eight": ahead[COUNT_ROUND]["a_win"],
        "b_ahead_after_eight": ahead[COUNT_ROUND]["b_win"],
        "a_landed_round_nine": _whole(ours[8]["a_landed"]),
        "b_landed_round_nine": _whole(ours[8]["b_landed"]),
        "a_win_unhurt": unhurt["a_win"],
        "a_win_hurt": hurt["a_win"],
        "a_win_extra": WORDS[hurt["a_win"] - unhurt["a_win"]],
        "a_win_if_he_lasts": lasts["a_win"],
        "b_win_if_he_lasts": lasts["b_win"],
        "survives": _whole(scare["survives_round_pct"]),
        "rounds_left": 12 - scare["round"],
        "nine_a": WORDS[after_nine.count("a")],
        "nine_b": WORDS[after_nine.count("b")],
        "late": WORDS[solving["rounds_late"]],
        "rounds_changed": WORDS[changed],
        "early_match": WORDS[COUNT_ROUND - changed].capitalize(),
        "wins_kept": kept,
        "wins_lost": 100 - kept,
        "each_round_late": " or ".join(WORDS[n] for n in sorted({round(x) for x in each_round})),
        "late_level": WORDS[solving["a_draws_level_at"] or 0].capitalize(),
        "late_enough": WORDS[solving["a_is_favourite_from"] or 0].capitalize(),
        "runs_a_ahead": sum(w["a_win_pct"] > w["b_win_pct"] for w in sure["each_world"]),
        "rematch_first": nights["rematch"]["nights"][0]["landed"],
        "rematch_second": nights["rematch"]["nights"][1]["landed"],
        "other_night": nights["result_changes_of_100"],
        "other_luck": nights["result_changes_if_only_ring_luck_of_100"],
        "night_fights": nights["sized_from_fights"],
        "a_fights": WORDS[nights["his_rates_come_from"]["a"]],
        "b_fights": WORDS[nights["his_rates_come_from"]["b"]],
    } | (
        {
            "tape_frames": tape["frames"],
            "tape_unread": sum(r["unclear"] for r in tape["rounds"]),
            "tape_high_early": tape["high_of_100"]["first_count"]["early"],
            "tape_high_late": tape["high_of_100"]["first_count"]["late"],
        }
        if (tape := story["tape"])
        else {}
    )


def export_story(root: Path = REPO_ROOT, *, matchup_slug: str = DEFAULT_MATCHUP) -> dict[str, Any]:
    """Write artifacts/story.json plus the video workspace copies."""
    dataset = load_repo_dataset(root, matchup_slug=matchup_slug)
    featured = json.loads((root / "artifacts" / FEATURED_FILE).read_text(encoding="utf-8"))
    story = build_story(dataset, featured)
    ran = json.loads((root / "artifacts" / FINAL_TEST_FILE).read_text(encoding="utf-8"))
    story["final_test"] = _final_test(dataset, ran)
    facts = scene_facts(story)
    story["facts"] = facts
    text = json.dumps(story, indent=2) + "\n"
    (root / "artifacts" / "story.json").write_text(text, encoding="utf-8")

    video_data = root / "video" / "src" / "data"
    if video_data.exists():
        (video_data / "story.json").write_text(text, encoding="utf-8")
        scenes = [scene.with_facts(facts).model_dump(mode="json") for scene in dataset.film3d_scenes]
        (video_data / "film3dScenes.json").write_text(
            json.dumps(scenes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return story


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export story facts for the film.")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    parser.add_argument(
        "--find-fight", action="store_true", help="first search again for the film's one fight (minutes)"
    )
    args = parser.parse_args(argv)
    if args.find_fight:
        print(find_featured_fight(REPO_ROOT, load_repo_dataset(REPO_ROOT, matchup_slug=args.matchup)))
    story = export_story(matchup_slug=args.matchup)
    scare, sure = story["scare"], story["how_sure"]
    print(
        f"[story] {story['metadata']['fights']:,} fights: Slot B hurt in round {scare['round']} "
        f"moves Slot A from {scare['if_not']['a_win_pct']}% to {scare['if_hurt']['a_win_pct']}% | "
        f"varied worlds P10-P90 {sure['a_win_pct_p10_p50_p90'][0]}-"
        f"{sure['a_win_pct_p10_p50_p90'][2]}%"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
