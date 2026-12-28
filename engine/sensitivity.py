"""Asymmetric One-at-a-Time (OAT) tornado sensitivity across the 7 shared SHELF levers."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset
from engine.simulate import run_monte_carlo


def run_oat_sensitivity(
    dataset: RepoDataset,
    *,
    baseline: dict[str, Any] | None = None,
    num_bouts: int | None = None,
) -> list[dict[str, Any]]:
    """Perturb each shared SHELF lever to its P10 and P90 values under identical CRN seeds.

    Reports TRUE asymmetric shifts relative to the baseline P50 run (`delta_at_p10_pp` and
    `delta_at_p90_pp`) so tornado charts never disguise asymmetry as symmetric +/- bars.
    """
    base_result = baseline or run_monte_carlo(dataset, num_bouts=num_bouts)
    base_a = float(base_result["summary"]["fighter_a_win_prob"])
    base_b = float(base_result["summary"]["fighter_b_win_prob"])

    rows: list[dict[str, Any]] = []
    for lv in dataset.parameters.shared_levers:
        low_res = run_monte_carlo(dataset, overrides={lv.id: lv.p10}, num_bouts=num_bouts)
        high_res = run_monte_carlo(dataset, overrides={lv.id: lv.p90}, num_bouts=num_bouts)

        a_p10 = float(low_res["summary"]["fighter_a_win_prob"])
        a_p90 = float(high_res["summary"]["fighter_a_win_prob"])
        b_p10 = float(low_res["summary"]["fighter_b_win_prob"])
        b_p90 = float(high_res["summary"]["fighter_b_win_prob"])

        delta_p10_pp = (a_p10 - base_a) * 100.0
        delta_p90_pp = (a_p90 - base_a) * 100.0
        min_delta_pp = min(delta_p10_pp, delta_p90_pp, 0.0)
        max_delta_pp = max(delta_p10_pp, delta_p90_pp, 0.0)
        total_span_pp = abs(a_p90 - a_p10) * 100.0

        rows.append(
            {
                "parameter_id": lv.id,
                "label": lv.label,
                "evidence_tier": lv.evidence_tier,
                "status": lv.status.value,
                "mechanism_id": lv.mechanism_id,
                "p10": lv.p10,
                "p50": lv.p50,
                "p90": lv.p90,
                "baseline_fighter_a_win_prob": round(base_a, 6),
                "baseline_fighter_b_win_prob": round(base_b, 6),
                "fighter_a_win_prob_at_p10": round(a_p10, 6),
                "fighter_a_win_prob_at_p90": round(a_p90, 6),
                "fighter_b_win_prob_at_p10": round(b_p10, 6),
                "fighter_b_win_prob_at_p90": round(b_p90, 6),
                "fighter_a_delta_at_p10_pp": round(delta_p10_pp, 2),
                "fighter_a_delta_at_p90_pp": round(delta_p90_pp, 2),
                "min_delta_pp": round(min_delta_pp, 2),
                "max_delta_pp": round(max_delta_pp, 2),
                "total_swing_pp": round(total_span_pp, 2),
                "favors_at_p90": "fighter_a" if a_p90 >= a_p10 else "fighter_b",
            }
        )

    rows.sort(key=lambda r: r["total_swing_pp"], reverse=True)
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run asymmetric OAT tornado sensitivity across the 7 shared SHELF levers."
    )
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)

    dataset = load_repo_dataset(REPO_ROOT, matchup_slug=args.matchup)
    rows = run_oat_sensitivity(dataset)
    if args.as_json:
        print(json.dumps(rows, indent=2))
    else:
        print(f"[sensitivity] Evaluated {len(rows)} shared SHELF levers:")
        for idx, r in enumerate(rows, start=1):
            print(
                f"  {idx}. {r['parameter_id']:<34} "
                f"Δ@P10={r['fighter_a_delta_at_p10_pp']:+6.2f} pp | "
                f"Δ@P90={r['fighter_a_delta_at_p90_pp']:+6.2f} pp | "
                f"span={r['total_swing_pp']:5.2f} pp"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
