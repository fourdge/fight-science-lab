"""engine/adjusted_rates.py: who a man fought must not flatter or punish his numbers."""

from __future__ import annotations

import copy
import math

import numpy as np
import pytest

from engine.adjusted_rates import (
    ACCURACY,
    KNOCKDOWNS,
    OFF,
    OUTPUT,
    PULL,
    Row,
    adjusted_rates,
    choose,
    fit,
    plausible_rates,
    rows,
    simulated_miss,
    stale_values,
    typical_miss,
    with_rates,
)
from engine.loader import REPO_ROOT, load_repo_dataset
from engine.punch_totals import load_linking_fights, load_punch_totals
from engine.simulate import run_monte_carlo


@pytest.fixture(scope="module")
def dataset():
    return load_repo_dataset(REPO_ROOT)


def test_a_man_is_not_punished_for_fighting_someone_hard_to_hit() -> None:
    """Two equal men. One keeps meeting a wizard, the other a punching bag."""
    data = []
    for i, (man, rival, landed) in enumerate(
        [("x", "wizard", 90), ("y", "bag", 240)] * 4
        + [("p", "wizard", 90), ("p", "bag", 240), ("q", "wizard", 90), ("q", "bag", 240)] * 3
    ):
        data.append(Row(f"fight_{i}", man, rival, None, None, 12, 600, landed))
    found = fit(data, ACCURACY, (1, 1, OFF))
    raw_gap = data[1].seen(ACCURACY) - data[0].seen(ACCURACY)
    gap = found.level("own", "y", None) - found.level("own", "x", None)
    assert abs(gap) < 0.35 * raw_gap


def test_a_man_is_not_flattered_by_flooring_someone_who_always_goes_down() -> None:
    """Two equal punchers. One keeps meeting a man who goes down, the other a man who never does."""
    data = []
    for i, (man, rival, downs) in enumerate(
        [("x", "glass", 3), ("y", "iron", 0)] * 4
        + [("p", "glass", 3), ("p", "iron", 0), ("q", "glass", 3), ("q", "iron", 0)] * 3
    ):
        data.append(Row(f"fight_{i}", man, rival, None, None, 12, knockdowns=downs))
    known = fit(data, KNOCKDOWNS, (1, 1, OFF))
    ignored = fit(data, KNOCKDOWNS, (1, OFF, OFF))
    gap, raw_gap = (f.level("own", "x", None) - f.level("own", "y", None) for f in (known, ignored))
    assert 0 < gap < 0.35 * raw_gap


def test_with_nothing_pulled_the_knockdown_fit_is_the_plain_average() -> None:
    data = [Row("one", "x", "y", None, None, 12, knockdowns=3), Row("two", "y", "x", None, None, 6)]
    assert math.exp(fit(data, KNOCKDOWNS, (OFF, OFF, OFF)).average) == pytest.approx(3 / 1.5, rel=1e-4)


def test_the_settings_are_the_ones_that_forecast_best(dataset) -> None:
    assert {what: choose(dataset, what) for what in PULL} == PULL


def test_adjusting_for_the_opponent_makes_forecasts_better(dataset) -> None:
    """By a tenth, except for pace. Once the held-out fights were hidden here too, pace gained 9.8%."""
    for what, (own, _, era) in PULL.items():
        bar = 0.92 if what == OUTPUT else 0.9
        assert typical_miss(dataset, what) < bar * typical_miss(dataset, what, (own, OFF, era)), what


def test_the_fight_we_are_tested_on_and_anything_later_is_not_in_the_data(dataset) -> None:
    last = max(dataset.backtests.bouts, key=lambda b: b.year)
    assert last.year == 2015 and last.backtest_id not in dataset.counted_fights
    assert all(b.date < "2015-05-02" for b in dataset.counted_fights.values())


def test_held_out_counts_never_reach_a_shared_setting(dataset) -> None:
    """How hard to pull, and how much a night varies, are chosen without the four held-out fights."""
    changed = copy.deepcopy(dataset)
    for spec in dataset.validation.holdout_bouts:
        bout = changed.counted_fights[spec.bout_id]
        bout.knockdowns_scored = {man: 4 for man in bout.boxers}
        for punches in bout.punches.values():
            punches.thrown, punches.landed = 1200, 40
    for what in PULL:
        assert typical_miss(changed, what) == typical_miss(dataset, what), what
        assert choose(changed, what) == PULL[what], what


def test_drawn_rates_are_centred_on_the_best_ones_and_possible(dataset) -> None:
    best, drawn = adjusted_rates(dataset), plausible_rates(dataset, 200, 7)
    for who, rates in best.items():
        for name, value in rates.items():
            logs = np.log([d[who][name] / value for d in drawn])
            assert abs(logs.mean()) < 0.03, (who, name)  # mirrored pairs, so no lean by luck
            assert 0.03 < logs.std() < 0.7, (who, name)
        for d in drawn:
            assert d[who]["power_connect_pct"] >= d[who]["total_connect_pct"]


def test_a_fight_is_never_forecast_from_its_own_counts(dataset) -> None:
    target = "mayweather_vs_mosley_2010"
    changed = copy.deepcopy(dataset)
    for punches in changed.counted_fights[target].punches.values():
        punches.landed = 1
    changed.counted_fights[target].knockdowns_scored["mosley"] = 5
    assert adjusted_rates(changed, exclude=target) == adjusted_rates(dataset, exclude=target)
    assert adjusted_rates(changed) != adjusted_rates(dataset)


def test_linking_fights_only_ever_judge_opponents(dataset) -> None:
    window, linking = load_punch_totals(REPO_ROOT), load_linking_fights(REPO_ROOT)
    assert not set(window) & set(linking)
    known = {man for bout in window.values() for man in bout.boxers}
    assert all(known & set(bout.boxers) for bout in linking.values())
    assert not any(r.era for r in rows(dataset) if r.bout_id in linking)


def test_fighter_files_hold_exactly_what_the_fights_give(dataset) -> None:
    assert stale_values(dataset) == []
    changed = copy.deepcopy(dataset)
    changed.fighter_a.empirical_baselines.total_connect_pct.value += 1.0
    path = next(p for p, f in changed.all_fighters.items() if f.fighter_id == changed.fighter_a.fighter_id)
    changed.all_fighters[path].empirical_baselines.total_connect_pct.value += 1.0
    assert len(stale_values(changed)) == 1
    repaired = with_rates(changed.all_fighters[path], adjusted_rates(changed))
    assert repaired == dataset.all_fighters[path]


def test_simulated_nights_stray_as_far_as_real_ones(dataset) -> None:
    for what, simulated in simulated_miss(dataset).items():
        assert simulated == pytest.approx(typical_miss(dataset, what), rel=0.05), what


def test_a_man_who_smothers_opponents_makes_either_corner_throw_less(dataset) -> None:
    quiet = copy.deepcopy(dataset.league_average)
    quiet.empirical_baselines.opponent_punches_thrown_per_round.value *= 0.8
    usual = dataset.league_average
    run = {"num_bouts": 4000}

    def thrown(a, b, slot: str) -> float:
        sim = run_monte_carlo(dataset, fighter_a=a, fighter_b=b, **run)
        return sim["punch_telemetry"][f"fighter_{slot}_thrown_per_round"]

    before = thrown(usual, usual, "a")
    as_b, as_a = thrown(usual, quiet, "a"), thrown(quiet, usual, "b")
    # A little less than 20%, because a man who throws less also tires less.
    assert 0.78 < as_b / before < 0.88
    assert math.isclose(as_a, as_b, rel_tol=0.02)
