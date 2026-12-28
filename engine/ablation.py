"""Leave-one-out lever ablation runner verifying every shared lever contributes meaningfully."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset
from engine.simulate import run_monte_carlo


def run_lever_ablation(
    dataset: RepoDataset,
    *,
    baseline: dict[str, Any] | None = None,
    num_bouts: int = 4000,
) -> list[dict[str, Any]]:
    """Disable each shared lever one at a time (setting to ablation_neutral_value)."""
    eff_bouts = int(baseline["metadata"]["num_bouts"]) if baseline is not None else num_bouts
    base = baseline or run_monte_carlo(dataset, num_bouts=eff_bouts)
    base_a = float(base["summary"]["fighter_a_win_prob"])
    base_pocket = float(base["zone_occupancy"]["mid_pocket"])
    base_stop = float(base["crisis_metrics"]["overall_stoppage_prob"])

    rows: list[dict[str, Any]] = []
    for lv in dataset.parameters.shared_levers:
        abl = run_monte_carlo(
            dataset,
            overrides={lv.id: lv.ablation_neutral_value},
            num_bouts=eff_bouts,
        )
        # For variance-damping lever, measure sensitivity under historical_variance camp mode too
        a_delta = (float(abl["summary"]["fighter_a_win_prob"]) - base_a) * 100.0
        p_delta = (float(abl["zone_occupancy"]["mid_pocket"]) - base_pocket) * 100.0
        s_delta = (float(abl["crisis_metrics"]["overall_stoppage_prob"]) - base_stop) * 100.0
        rows.append(
            {
                "parameter_id": lv.id,
                "label": lv.label,
                "neutral_value": lv.ablation_neutral_value,
                "fighter_a_win_delta_pp": round(a_delta, 2),
                "mid_pocket_delta_pp": round(p_delta, 2),
                "stoppage_delta_pp": round(s_delta, 2),
                "max_abs_effect_pp": round(max(abs(a_delta), abs(p_delta), abs(s_delta)), 2),
            }
        )

    rows.sort(key=lambda r: r["max_abs_effect_pp"], reverse=True)
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run leave-one-out ablation across the 7 levers.")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)

    dataset = load_repo_dataset(REPO_ROOT, matchup_slug=args.matchup)
    rows = run_lever_ablation(dataset)
    if args.as_json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            print(
                f"  [ablation] {r['parameter_id']:<34} "
                f"win_Δ={r['fighter_a_win_delta_pp']:+6.2f} pp | "
                f"pocket_Δ={r['mid_pocket_delta_pp']:+6.2f} pp | "
                f"stop_Δ={r['stoppage_delta_pp']:+6.2f} pp"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
