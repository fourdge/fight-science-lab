"""Override-free 4-Bout Historical Backtest & Scenario Runner (v0.3)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset
from engine.observations import TOLERANCE, with_derived_baselines, without_bout
from engine.schemas import FighterProfile, HistoricalBacktestBout, VerificationStatus
from engine.simulate import run_monte_carlo


def _baselines_without_bout(
    dataset: RepoDataset, fighter: FighterProfile, bout_id: str
) -> tuple[FighterProfile, str | None]:
    """Leave `bout_id` out of the baselines, or explain why the test would be circular.

    Verified values were computed from bout rows, so falling back to them would test a bout
    against itself. The rest were already fitted again without this bout.
    """
    profile, problems = with_derived_baselines(dataset, fighter, exclude=bout_id)
    window = dataset.validation.baseline_windows.get(fighter.fighter_id)
    if not (problems and window and bout_id in window.bouts):
        return profile, None
    verified = any(
        getattr(fighter.empirical_baselines, name).status == VerificationStatus.VERIFIED
        for name in TOLERANCE
    )
    if not verified:
        return profile, None
    return profile, f"circular: cannot leave this bout out of {fighter.fighter_id} ({problems[0]})"


def evaluate_backtest(
    dataset: RepoDataset,
    bout: HistoricalBacktestBout,
    *,
    lever_overrides: dict[str, float] | None = None,
    num_bouts: int = 3000,
    stuck_b: tuple[int, int] | None = None,
) -> dict[str, Any]:
    """Run an override-free backtest using ordinary fighters/<slug>.yaml and shared levers.

    `stuck_b` holds back Slot B's learning, as in run_monte_carlo. Only tests use it here.
    """
    # A bout is never "predicted" from its own punch counts.
    dataset = without_bout(dataset, bout.backtest_id)
    (fa, circular_a), (fb, circular_b) = (
        _baselines_without_bout(dataset, dataset.all_fighters[f], bout.backtest_id)
        for f in (bout.fighter_a_file, bout.fighter_b_file)
    )

    def run(forced_round: int | None) -> dict[str, Any]:
        return run_monte_carlo(
            dataset,
            fighter_a=fa,
            fighter_b=fb,
            camp_a=None,
            camp_b=None,
            overrides=lever_overrides,
            num_bouts=num_bouts,
            camp_mode=bout.camp_mode,
            forced_shock_round_on_b=forced_round,
            stuck_b=stuck_b,
        )

    sim = run(bout.forced_shock_round_on_b)
    # The marks for wins, cards and early endings are bookmakers' prices. Nobody priced a hurt we force.
    priced = sim if bout.forced_shock_round_on_b is None else run(None)

    s = priced["summary"]
    exp = bout.expectations
    failures: list[str] = [c for c in (circular_a, circular_b) if c]

    a_win = float(s["fighter_a_win_prob"])
    b_win = float(s["fighter_b_win_prob"])
    a_dec = float(s["fighter_a_decision_prob"])
    b_dec = float(s["fighter_b_decision_prob"])
    stoppage_prob = float(priced["crisis_metrics"]["overall_stoppage_prob"])

    winner_prob = a_win if exp.expected_winner == "fighter_a" else b_win
    winner_dec = a_dec if exp.expected_winner == "fighter_a" else b_dec

    def excusable(mark: str, value: float, missed: bool, says: str) -> None:
        """A declared miss excuses its own mark. It fails the gate once met, or if it gets worse."""
        floor = bout.missed_marks.get(mark)
        if floor is None:
            if missed:
                failures.append(says)
        elif not missed:
            failures.append(f"Listed as a known miss, but the {mark} mark is met: delete known_miss")
        elif value < floor:
            failures.append(f"The known miss on {mark} got worse: {value:.3f}, and its floor is {floor:.3f}")

    excusable(
        "winner",
        winner_prob,
        winner_prob < exp.min_winner_prob,
        f"Expected {exp.expected_winner} win prob >= {exp.min_winner_prob:.2f}, got {winner_prob:.3f}",
    )

    if exp.min_decision_share_of_wins is not None and winner_prob > 0:
        dec_share = winner_dec / winner_prob
        excusable(
            "wins_on_the_cards",
            dec_share,
            dec_share < exp.min_decision_share_of_wins,
            f"Expected decision share of wins >= {exp.min_decision_share_of_wins:.2f}, got {dec_share:.3f}",
        )

    if exp.min_stoppage_prob is not None:
        excusable(
            "too_few_early_endings",
            stoppage_prob,
            stoppage_prob < exp.min_stoppage_prob,
            f"Expected stoppage_prob >= {exp.min_stoppage_prob:.2f}, got {stoppage_prob:.3f}",
        )

    if exp.max_stoppage_prob is not None and stoppage_prob > exp.max_stoppage_prob:
        failures.append(
            f"Expected stoppage_prob <= {exp.max_stoppage_prob:.2f}, got {stoppage_prob:.3f}"
        )

    if exp.require_early_to_late_flip_for_slot_b:
        r1_4_b = float(sim["phase_splits"]["early_r1_r4"]["fighter_b_round_win_share"])
        r5_12_b = 0.5 * (
            float(sim["phase_splits"]["middle_r5_r8"]["fighter_b_round_win_share"])
            + float(sim["phase_splits"]["late_r9_r12"]["fighter_b_round_win_share"])
        )
        # The 0.14 has no source yet. Real round-by-round scorecards should replace it.
        excusable(
            "early_to_late_rise",
            r5_12_b - r1_4_b,
            r5_12_b <= r1_4_b + 0.14,
            f"Expected strong early->late Slot B flip (R1-4={r1_4_b:.3f}, R5-12={r5_12_b:.3f})",
        )
        if r5_12_b <= 0.62:
            failures.append(f"Expected Slot B R5-12 control > 0.62, got {r5_12_b:.3f}")

    if exp.require_round_2_crisis_survival_for_slot_b:
        r2 = sim["round_trajectory"][1]
        r3_12_b = sum(
            float(pt["fighter_b_round_win_share"]) for pt in sim["round_trajectory"][2:]
        ) / max(1, len(sim["round_trajectory"]) - 2)
        if float(r2["stoppage_rate_in_round"]) > 0.20:
            failures.append(
                f"Round 2 crisis stoppage rate too high ({r2['stoppage_rate_in_round']:.3f})."
            )
        if r3_12_b < 0.65:
            failures.append(
                f"Expected Slot B post-crisis R3-12 control >= 0.65, got {r3_12_b:.3f}"
            )

    if exp.min_mid_pocket_share_r1_r4 is not None:
        r1_4_pocket = sum(
            float(pt["zone_shares"]["mid_pocket"]) for pt in sim["round_trajectory"][:4]
        ) / 4.0
        if r1_4_pocket < exp.min_mid_pocket_share_r1_r4:
            failures.append(
                f"Expected R1-4 mid_pocket share >= {exp.min_mid_pocket_share_r1_r4:.2f}, got {r1_4_pocket:.3f}"
            )

    if exp.max_mid_pocket_share_overall is not None:
        overall_pocket = float(sim["zone_occupancy"]["mid_pocket"])
        if overall_pocket > exp.max_mid_pocket_share_overall:
            failures.append(
                f"Expected overall mid_pocket share <= {exp.max_mid_pocket_share_overall:.2f}, got {overall_pocket:.3f}"
            )

    played = sim["summary"]
    return {
        "backtest_id": bout.backtest_id,
        "title": bout.title,
        "year": bout.year,
        "test_type": bout.test_type,
        "status": "FAIL" if failures else "KNOWN MISS" if bout.known_miss else "PASS",
        "known_miss": bout.known_miss,
        "failures": failures,
        "fighter_a_win_prob": round(float(played["fighter_a_win_prob"]), 4),
        "fighter_b_win_prob": round(float(played["fighter_b_win_prob"]), 4),
        "draw_prob": round(float(played["draw_prob"]), 4),
        "stoppage_prob": round(float(sim["crisis_metrics"]["overall_stoppage_prob"]), 4),
        # The same fight with nothing forced: what the prices are compared with.
        "judged_on": {"winner_prob": round(winner_prob, 4), "stoppage_prob": round(stoppage_prob, 4)},
        "fighter_b_switch_rate": sim["metadata"]["fighter_b_switch_rate"],
        "zone_occupancy": sim["zone_occupancy"],
        "phase_splits": sim["phase_splits"],
    }


def run_all_backtests(
    dataset: RepoDataset,
    *,
    lever_overrides: dict[str, float] | None = None,
    num_bouts: int = 3000,
) -> list[dict[str, Any]]:
    """Run all configured historical & scenario backtests."""
    return [
        evaluate_backtest(dataset, bout, lever_overrides=lever_overrides, num_bouts=num_bouts)
        for bout in dataset.backtests.bouts
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run override-free Historical Backtest Suite.")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)

    dataset = load_repo_dataset(REPO_ROOT, matchup_slug=args.matchup)
    results = run_all_backtests(dataset)
    if args.as_json:
        print(json.dumps(results, indent=2))
    else:
        for res in results:
            print(
                f"[backtest] {res['status']} | [{res['test_type']}] {res['title']}: "
                f"A={res['fighter_a_win_prob']*100:.1f}% / B={res['fighter_b_win_prob']*100:.1f}% "
                f"(stop={res['stoppage_prob']*100:.1f}%, sw={res['fighter_b_switch_rate']*100:.0f}%). "
                f"Winner judged at {res['judged_on']['winner_prob']*100:.1f}%"
            )
            for fail in res["failures"]:
                print(f"    - {fail}")
    return 1 if any(r["status"] == "FAIL" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
