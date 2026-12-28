"""Override-free Historical Backtest & Shared-Lever Coupling Suite (v0.3)."""

from __future__ import annotations

from copy import deepcopy

import pytest

from engine.backtest import evaluate_backtest, run_all_backtests
from engine.loader import REPO_ROOT, load_repo_dataset
from engine.schemas import HistoricalBacktestBout


@pytest.fixture(scope="module")
def dataset():
    return load_repo_dataset(REPO_ROOT)


def test_all_configured_historical_and_scenario_backtests_pass(dataset) -> None:
    """Every bout in backtests.yaml passes, or is declared a miss (zero parameter_overrides)."""
    results = run_all_backtests(dataset, num_bouts=3000)
    assert len(results) >= 4
    missed = {b.backtest_id: list(b.missed_marks) for b in dataset.backtests.bouts if b.known_miss}
    assert missed == {
        "mayweather_vs_judah_2006": ["early_to_late_rise"],
        "mayweather_vs_pacquiao_2015": ["winner"],
        "pacquiao_vs_cotto_2009": ["too_few_early_endings"],
    }
    assert {r["backtest_id"] for r in results if r["status"] == "KNOWN MISS"} == set(missed)
    failed = [r for r in results if r["status"] == "FAIL"]
    assert not failed, f"Backtests failed: {[(f['backtest_id'], f['failures']) for f in failed]}"
    # Cotto's miss leaves its early endings without a floor. Bookmakers had it likeliest of the four to end early.
    assert max(results, key=lambda r: r["stoppage_prob"])["backtest_id"] == "pacquiao_vs_cotto_2009"


def test_backtests_depend_on_how_slot_b_learns(dataset) -> None:
    """Anti-blindness gate: past fights must feel the learning the film is about.

    One man's learning is switched off. The shared setting speeds up both men, so it nearly cancels.
    """
    for backtest_id in ("mayweather_vs_judah_2006", "mayweather_vs_mosley_2010"):
        bout = next(b for b in dataset.backtests.bouts if b.backtest_id == backtest_id)
        usual, never = (
            evaluate_backtest(dataset, bout, num_bouts=3000, stuck_b=stuck) for stuck in (None, (2, 12))
        )
        assert usual["fighter_b_win_prob"] - never["fighter_b_win_prob"] > 0.03, backtest_id


def test_backtests_use_the_shared_engine_levers(dataset) -> None:
    """The levers must reach the backtests, not be insulated by overrides."""
    judah_bout = next(b for b in dataset.backtests.bouts if b.backtest_id == "mayweather_vs_judah_2006")
    low = evaluate_backtest(
        dataset,
        judah_bout,
        lever_overrides={"adaptation_learning_slope": 0.05, "hick_overload_breach_gain": 0.70},
        num_bouts=3000,
    )
    high = evaluate_backtest(
        dataset,
        judah_bout,
        lever_overrides={"adaptation_learning_slope": 0.70, "hick_overload_breach_gain": 0.05},
        num_bouts=3000,
    )
    # Slot B learns faster and is fooled less, so his share of the middle rounds goes up by a real amount.
    middle = [r["phase_splits"]["middle_r5_r8"]["fighter_b_round_win_share"] for r in (low, high)]
    assert middle[1] - middle[0] > 0.01, middle
    # Two others that a past fight has to feel, each by at least three wins in a hundred.
    for lever, value in (("prospect_scorecard_risk_gain", 0.9), ("central_governor_fatigue_gain", 0.46)):
        off, on = (
            evaluate_backtest(dataset, judah_bout, lever_overrides={lever: v}, num_bouts=3000)
            for v in (0.0, value)
        )
        assert abs(on["fighter_b_win_prob"] - off["fighter_b_win_prob"]) > 0.03, lever


def test_a_known_miss_excuses_one_mark_and_only_while_it_is_missed(dataset) -> None:
    bouts = {b.backtest_id: b for b in dataset.backtests.bouts}
    judah, miss = bouts["mayweather_vs_judah_2006"], bouts["mayweather_vs_pacquiao_2015"]
    cotto = bouts["pacquiao_vs_cotto_2009"]

    for declared in ({"winner": 0.1}, {"wins_on_the_cards": 0.1}, {}):
        partly = deepcopy(miss)
        partly.missed_marks = declared
        partly.expectations.min_decision_share_of_wins = 0.95
        failures = evaluate_backtest(dataset, partly, num_bouts=1000)["failures"]
        assert len(failures) == 2 - len(declared)

    wrong_elsewhere = deepcopy(miss)
    wrong_elsewhere.expectations.max_stoppage_prob = 0.0
    assert evaluate_backtest(dataset, wrong_elsewhere, num_bouts=1000)["status"] == "FAIL"

    now_right = deepcopy(miss)
    now_right.expectations.min_winner_prob = 0.05
    result = evaluate_backtest(dataset, now_right, num_bouts=1000)
    assert result["status"] == "FAIL" and "delete known_miss" in result["failures"][0]

    # Judah's excuse covers the size of the rise, never the winner.
    wrong_winner = deepcopy(judah)
    wrong_winner.expectations.min_winner_prob = 0.99
    assert evaluate_backtest(dataset, wrong_winner, num_bouts=1000)["status"] == "FAIL"
    undeclared = deepcopy(judah)
    undeclared.known_miss, undeclared.missed_marks = None, {}
    assert evaluate_backtest(dataset, undeclared, num_bouts=3000)["status"] == "FAIL"

    # Cotto's covers ending too few fights early, never the winner, and not once the mark is met.
    for mark, value, declared in (
        ("min_stoppage_prob", 0.67, False),
        ("min_winner_prob", 0.99, True),
        ("min_stoppage_prob", 0.05, True),
    ):
        changed = deepcopy(cotto)
        setattr(changed.expectations, mark, value)
        if not declared:
            changed.known_miss, changed.missed_marks = None, {}
        assert evaluate_backtest(dataset, changed, num_bouts=1000)["status"] == "FAIL", (mark, value)
    assert evaluate_backtest(dataset, cotto, num_bouts=1000)["status"] == "KNOWN MISS"

    # No excuse covers a miss that gets worse.
    for bout in (judah, miss, cotto):
        worse = deepcopy(bout)
        worse.missed_marks = {mark: floor + 0.1 for mark, floor in bout.missed_marks.items()}
        result = evaluate_backtest(dataset, worse, num_bouts=1000)
        assert result["status"] == "FAIL" and "got worse" in result["failures"][0], bout.backtest_id


def test_prices_are_compared_with_a_fight_in_which_nothing_is_forced(dataset) -> None:
    mosley = next(b for b in dataset.backtests.bouts if b.forced_shock_round_on_b)
    forced = evaluate_backtest(dataset, mosley, num_bouts=3000)
    plain = deepcopy(mosley)
    plain.forced_shock_round_on_b = None
    free = evaluate_backtest(dataset, plain, num_bouts=3000)
    assert forced["judged_on"]["winner_prob"] == free["fighter_b_win_prob"]
    assert forced["fighter_b_win_prob"] < free["fighter_b_win_prob"] - 0.05
    # The rounds after the hurt are still judged on the fight with the hurt in it.
    helpless = deepcopy(dataset)
    helpless.all_fighters[mosley.fighter_b_file].tactical_traits.crisis_composure = 0.05
    helpless.all_fighters[mosley.fighter_b_file].tactical_traits.durability_index = 0.5
    failures = evaluate_backtest(helpless, mosley, num_bouts=1000)["failures"]
    assert any("Round 2" in f or "post-crisis" in f for f in failures)


def test_a_known_miss_must_name_a_mark_the_bout_sets(dataset) -> None:
    for bout in dataset.backtests.bouts:
        if set(bout.missed_marks) - {"winner"}:
            data = bout.model_dump()
            data["expectations"] |= {
                "require_early_to_late_flip_for_slot_b": False,
                "min_stoppage_prob": None,
                "min_decision_share_of_wins": None,
            }
            with pytest.raises(ValueError, match="does not set"):
                HistoricalBacktestBout.model_validate(data)


def test_no_fighter_carries_an_injury_handicap(dataset) -> None:
    """2015 once passed only because of one. An injury needs a source for its size, not just a claim."""
    for name, fighter in dataset.all_fighters.items():
        assert fighter.tactical_traits.injury_output_multiplier == 1.0, name
