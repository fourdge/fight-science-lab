"""Compare current artifacts/simulation.json against a base JSON snapshot for PR diff summaries."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def render_delta_markdown(base_path: Path, head_path: Path) -> str:
    """Build a crisp Markdown delta table comparing head vs. base simulation artifacts."""
    head = json.loads(head_path.read_text(encoding="utf-8"))
    if not base_path.exists():
        return "> *No baseline `artifacts/simulation.json` found on base ref; showing full report below.*\n"

    base = json.loads(base_path.read_text(encoding="utf-8"))
    hs, bs = head["summary"], base["summary"]
    hb, bb = head["credible_bands"], base["credible_bands"]
    fa = head["fighters"]["fighter_a"]["short_name"]
    fb = head["fighters"]["fighter_b"]["short_name"]

    def _pp(h: float, b: float) -> str:
        return f"{(h - b) * 100.0:+.2f} pp"

    lines = [
        "## Change vs. Base Branch (`main`)",
        "",
        "| Metric | Base (`main`) | This PR | Delta |",
        "| --- | ---: | ---: | ---: |",
        (
            f"| **{fb} Win % (Median)** | {bs['fighter_b_win_prob'] * 100:.2f}% | "
            f"{hs['fighter_b_win_prob'] * 100:.2f}% | **{_pp(hs['fighter_b_win_prob'], bs['fighter_b_win_prob'])}** |"
        ),
        (
            f"| **{fa} Win % (Median)** | {bs['fighter_a_win_prob'] * 100:.2f}% | "
            f"{hs['fighter_a_win_prob'] * 100:.2f}% | **{_pp(hs['fighter_a_win_prob'], bs['fighter_a_win_prob'])}** |"
        ),
        (
            f"| **Draw %** | {bs['draw_prob'] * 100:.2f}% | "
            f"{hs['draw_prob'] * 100:.2f}% | {_pp(hs['draw_prob'], bs['draw_prob'])} |"
        ),
        (
            f"| **{fa} 80% Band (`P10–P90`)** | "
            f"`{bb['fighter_a_win_prob']['p10']*100:.1f}%–{bb['fighter_a_win_prob']['p90']*100:.1f}%` | "
            f"`{hb['fighter_a_win_prob']['p10']*100:.1f}%–{hb['fighter_a_win_prob']['p90']*100:.1f}%` | "
            f"P10 {_pp(hb['fighter_a_win_prob']['p10'], bb['fighter_a_win_prob']['p10'])} / "
            f"P90 {_pp(hb['fighter_a_win_prob']['p90'], bb['fighter_a_win_prob']['p90'])} |"
        ),
        (
            f"| **Config Hash** | `{base['metadata']['config_hash']}` | "
            f"`{head['metadata']['config_hash']}` | "
            f"{'unchanged' if base['metadata']['config_hash'] == head['metadata']['config_hash'] else 'updated'} |"
        ),
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render Markdown delta between two simulation.json files.")
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--head", default=Path("artifacts/simulation.json"), type=Path)
    args = parser.parse_args(argv)
    print(render_delta_markdown(args.base, args.head))
    return 0


if __name__ == "__main__":
    sys.exit(main())
