"""Score the model against held-out real bouts, using the frozen pass marks.

Not part of `make ci`: running it on every change would turn the held-out bouts into
tuning data. The release gate runs it with --strict.
"""

from __future__ import annotations

import argparse
import json
import sys
from statistics import median
from typing import Any

from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset
from engine.observations import forecast_baselines, mismatch, without_bout
from engine.punch_totals import BoutTotals
from engine.schemas import BoutObservation, HoldoutThresholds
from engine.simulate import run_monte_carlo

# Changing the yardstick and the thing it measures in one PR is refused by CI.
PROTOCOL_PATHS = ("validation.yaml", "validation.lock", "engine/holdout.py",
                  "engine/observations.py")
TUNABLE_PATHS = ("fighters/", "data/", "sports/", "parameters.yaml", "backtests.yaml",
                 "engine/simulate.py", "engine/adjusted_rates.py", "engine/punch_totals.py",
                 "engine/stoppages.py")


def _punches(
    bout: BoutObservation, counted: BoutTotals | None, boxer: str
) -> tuple[float, float] | None:
    """Punches thrown a round and the share landed: from his rows if there are any, else the whole fight."""
    rows = [p for p in bout.punch_rounds if p.boxer == boxer]
    if rows:
        stopped = bout.result.method == "stoppage"
        full = [p for p in rows if not (stopped and p.round == bout.result.ending_round)]
        thrown = sum(p.thrown for p in rows)
        if not (full and thrown):
            return None
        return sum(p.thrown for p in full) / len(full), sum(p.landed for p in rows) / thrown
    total = counted.punches.get(boxer) if counted else None
    if not (counted and total and total.thrown and total.landed):
        return None
    return total.thrown / counted.rounds_fought, total.landed / total.thrown


def score_bout(
    sim: dict[str, Any],
    bout: BoutObservation,
    boxer_a: str,
    boxer_b: str,
    counted: BoutTotals | None = None,
) -> dict[str, Any]:
    """Compare one simulation with one observed bout. Slot A is `boxer_a`.

    `counted` holds the bout's published punch totals, used when it has no round-by-round rows.
    """
    briers: list[float] = []
    for number in sorted({s.round for s in bout.score_rounds}):
        cards = [s.points for s in bout.score_rounds if s.round == number]
        for_a = sum(c[boxer_a] > c[boxer_b] for c in cards)
        for_b = sum(c[boxer_b] > c[boxer_a] for c in cards)
        truth = (1.0, 0.0, 0.0) if for_a >= 2 else (0.0, 1.0, 0.0) if for_b >= 2 else (0, 0, 1.0)
        point = sim["round_trajectory"][number - 1]
        forecast = (
            point["fighter_a_round_win_share"],
            point["fighter_b_round_win_share"],
            point["even_round_share"],
        )
        briers.append(sum((f - t) ** 2 for f, t in zip(forecast, truth, strict=True)))

    thrown_errors: list[float] = []
    connect_errors: list[float] = []
    for slot, boxer in (("a", boxer_a), ("b", boxer_b)):
        seen = _punches(bout, counted, boxer)
        if seen is None:
            continue
        obs_volume, obs_connect = seen
        sim_volume = sim["punch_telemetry"][f"fighter_{slot}_thrown_per_round"]
        sim_connect = sim["punch_telemetry"][f"fighter_{slot}_landed_per_round"] / sim_volume
        thrown_errors.append(abs(sim_volume / obs_volume - 1.0))
        connect_errors.append(abs(sim_connect / obs_connect - 1.0))

    winner = bout.result.winner
    key = "draw_prob" if winner is None else (
        "fighter_a_win_prob" if winner == boxer_a else "fighter_b_win_prob"
    )
    return {
        "bout_id": bout.bout_id,
        "round_briers": briers,
        "round_brier": sum(briers) / len(briers),
        "actual_result_prob": sim["summary"][key],
        "thrown_rel_errors": thrown_errors,
        "connect_rel_errors": connect_errors,
        "punches_from": "rounds" if bout.punch_rounds else "whole-fight totals",
    }


def grade(
    scores: list[dict[str, Any]], levers_off_brier: float, limits: HoldoutThresholds
) -> tuple[dict[str, float], list[str]]:
    """Apply the frozen pass marks to the per-bout scores."""
    every_round = [b for s in scores for b in s["round_briers"]]
    metrics = {
        "mean_round_brier": sum(every_round) / len(every_round),
        "levers_off_round_brier": levers_off_brier,
        "worst_bout_round_brier": max(s["round_brier"] for s in scores),
        "median_thrown_rel_error": median(e for s in scores for e in s["thrown_rel_errors"]),
        "median_connect_rel_error": median(e for s in scores for e in s["connect_rel_errors"]),
        "winner_calls": sum(s["actual_result_prob"] >= 0.5 for s in scores),
    }
    checks = (
        ("mean_round_brier", limits.max_mean_round_brier),
        ("worst_bout_round_brier", limits.max_bout_round_brier),
        ("median_thrown_rel_error", limits.max_median_thrown_rel_error),
        ("median_connect_rel_error", limits.max_median_connect_rel_error),
    )
    failures = [f"{n} {metrics[n]:.3f} > {cap}" for n, cap in checks if metrics[n] > cap]
    if metrics["winner_calls"] < limits.min_winner_calls:
        failures.append(f"winner_calls {metrics['winner_calls']} < {limits.min_winner_calls}")
    if limits.require_beating_levers_off and metrics["mean_round_brier"] >= levers_off_brier:
        failures.append("psychology levers do not improve on levers-off")
    return metrics, failures


def evaluate_holdout(dataset: RepoDataset, *, num_bouts: int = 10000) -> dict[str, Any]:
    """PASS, FAIL, or PENDING while any held-out bout cannot be scored.

    Nothing is simulated until every bout is ready, so nobody can look at one early.
    """
    protocol = dataset.validation
    observed = dataset.bout_observations
    fighters = {f.fighter_id: f for f in dataset.all_fighters.values()}
    off = {lv.id: lv.ablation_neutral_value for lv in dataset.parameters.shared_levers}

    pending: list[str] = []
    ready: list[tuple[Any, ...]] = []
    for spec in protocol.holdout_bouts:
        bout, counted = observed.get(spec.bout_id), dataset.counted_fights.get(spec.bout_id)
        ids = (spec.fighter_a_id, spec.fighter_b_id)
        boxers = [protocol.baseline_windows[i].boxer for i in ids]
        reasons = [] if bout else [f"missing data/bouts/{spec.bout_id}.yaml"]
        if bout:
            if set(boxers) != set(bout.boxers):
                reasons.append(f"file names {bout.boxers}, roster expects {boxers}")
            elif clash := mismatch(bout, counted):
                reasons.append(clash)
            if not bout.score_rounds:
                reasons.append("no official score_rounds")
            if any(_punches(bout, counted, b) is None for b in boxers):
                reasons.append("no punch counts for both men, by round or for the whole fight")

        # Nothing the forecast rests on may have seen this bout, the average man included,
        # nor any fight the opponent had later.
        unseen, profiles = without_bout(dataset, spec.bout_id), []
        for fighter_id in ids:
            if fighter_id not in fighters:
                reasons.append(f"missing fighter file for '{fighter_id}'")
                continue
            profile, problems = forecast_baselines(unseen, fighters[fighter_id], exclude=spec.bout_id)
            profiles.append(profile)
            reasons += problems
        if reasons:
            pending.append(f"{spec.bout_id}: {'; '.join(reasons)}")
        ready.append((unseen, bout, counted, profiles, boxers))
    if pending:
        return {"status": "PENDING", "pending": pending, "failures": [], "metrics": {}}

    scores: list[dict[str, Any]] = []
    off_briers: list[float] = []
    for unseen, bout, counted, profiles, boxers in ready:
        for levers, sink in ((None, scores), (off, None)):
            sim = run_monte_carlo(
                unseen,
                fighter_a=profiles[0],
                fighter_b=profiles[1],
                camp_a=None,
                camp_b=None,
                overrides=levers,
                num_bouts=num_bouts,
            )
            result = score_bout(sim, bout, *boxers, counted)
            if sink is None:
                off_briers += result["round_briers"]
            else:
                sink.append(result)

    off_mean = sum(off_briers) / len(off_briers)
    metrics, failures = grade(scores, off_mean, protocol.thresholds)
    return {
        "status": "FAIL" if failures else "PASS",
        "pending": [],
        "failures": failures,
        "metrics": metrics,
        "bouts": scores,
    }


def protocol_conflicts(changed: list[str]) -> list[str]:
    """Explain why a set of changed files mixes the protocol with what it judges."""
    frozen = [f for f in changed if f.endswith(PROTOCOL_PATHS)]
    tuned = [f for f in changed if any(p in f for p in TUNABLE_PATHS) and f.endswith(
        (".yaml", ".py")) and f not in frozen]
    if not (frozen and tuned):
        return []
    return [f"protocol files {frozen} changed together with {tuned}; split into two PRs"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score held-out bouts against frozen marks.")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    parser.add_argument("--strict", action="store_true", help="Exit 2 unless PASS.")
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--guard", action="store_true",
                        help="Read changed file names on stdin; exit 1 on a mixed change.")
    args = parser.parse_args(argv)

    if args.guard:
        problems = protocol_conflicts(sys.stdin.read().split())
        print("\n".join(problems) or "[guard] protocol and model changes are separate")
        return 1 if problems else 0

    report = evaluate_holdout(load_repo_dataset(REPO_ROOT, matchup_slug=args.matchup))
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[holdout] {report['status']}")
        for line in report["pending"] + report["failures"]:
            print(f"    - {line}")
        for name, value in report["metrics"].items():
            print(f"    {name}: {value:.3f}")
        for bout in report.get("bouts", []):
            print(f"    {bout['bout_id']}: punches checked against {bout['punches_from']}")
    return 2 if args.strict and report["status"] != "PASS" else 0


if __name__ == "__main__":
    sys.exit(main())
