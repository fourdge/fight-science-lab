"""The web page and the YouTube text, filled from the 3D film's own scenes and numbers.

Templates and shared settings: matchups/<slug>/launch/. Output: site/index.html (published as the project's
web page), docs/launch/youtube.md and docs/launch/captions.srt. Nothing here runs a simulation.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from string import Template
from typing import Any, Literal

import yaml
from pydantic import Field

from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset
from engine.schemas import Film3dScene, StrictModel
from engine.story import WORDS
from engine.validate import audit_placeholders

FINAL_TEST = {
    "not_run": "It has not been run yet. The result will be printed here, pass or fail.",
    "PASS": "It was run once, and the model passed.",
    "FAIL": "It was run once, and the model failed. We have changed nothing since to make it look better.",
}


class LaunchSettings(StrictModel):
    title: str = Field(min_length=1)
    hook: str = Field(min_length=1)
    page_url: str = Field(pattern=r"^https://.+/$")
    repo_url: str = Field(pattern=r"^https://github\.com/.+[^/]$")
    video_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{11}$")
    final_test: Literal["not_run", "PASS", "FAIL"]
    final_test_note: str = ""


def film_clock(scenes: Sequence[Film3dScene]) -> list[tuple[float, Film3dScene]]:
    """When each scene starts in the joined film."""
    starts, at = [], 0.0
    for scene in scenes:
        starts.append((at, scene))
        at += scene.duration_sec
    return starts


def chapters(scenes: Sequence[Film3dScene]) -> str:
    """One line a scene, the way YouTube reads them. The first must be 0:00."""
    return "\n".join(f"{int(at) // 60}:{int(at) % 60:02d} {scene.title}" for at, scene in film_clock(scenes))


def music_credits(root: Path, dataset: RepoDataset) -> str:
    """The credit line for each piece of music in the film, once, in the order it is first heard."""
    listed = yaml.safe_load((root / "film3d" / "music.yaml").read_text(encoding="utf-8"))["tracks"]
    credit = {track["id"]: track["credit"] for track in listed}
    used = dict.fromkeys(cue.track for scene in dataset.film3d_scenes for cue in scene.music)
    return "\n".join(credit[track] for track in used)


def _stamp(seconds: float) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3_600_000:02d}:{ms // 60_000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def captions(scenes: Sequence[Film3dScene]) -> str:
    """Every spoken line as an .srt file. `scenes` must already have their numbers filled in."""
    blocks = []
    for start, scene in film_clock(scenes):
        lines = [line for beat in scene.beats for line in beat.lines]
        nexts = [line.at for line in lines[1:]] + [scene.duration_sec]
        for line, following in zip(lines, nexts, strict=True):
            # As long as the film itself keeps the words up (Subtitle in video/src/film/Overlays.tsx).
            end = min(following, line.at + 1.4 + len(line.text) / 14)
            blocks.append(f"{len(blocks) + 1}\n{_stamp(start + line.at)} --> {_stamp(start + end)}\n{line.text}\n")
    return "\n".join(blocks)


# Both charts are 400 wide so their words can still be read on a phone.
def late_chart(by_rounds_late: list[dict[str, int]], names: tuple[str, str]) -> str:
    """Wins in a hundred for both men, for each round Slot B starts learning late."""
    left, right, top, bottom = 28, 278, 10, 150
    wins = [r[f"{slot}_win"] for r in by_rounds_late for slot in "ab"]
    low, high = min(wins) // 10 * 10, -(-max(wins) // 10) * 10
    last = by_rounds_late[-1]["rounds"]

    def x(rounds: float) -> float:
        return round(left + (right - left) * rounds / last, 1)

    def y(win: float) -> float:
        return round(bottom - (bottom - top) * (win - low) / (high - low), 1)

    out = [
        f'<line class="grid" x1="{left}" x2="{right}" y1="{y(v)}" y2="{y(v)}"/>'
        f'<text class="tick" x="{left - 8}" y="{y(v)}" dy=".35em" text-anchor="end">{v}</text>'
        for v in range(low, high + 1, 10)
    ]
    out += [f'<text class="tick" x="{x(r["rounds"])}" y="{bottom + 22}" text-anchor="middle">{r["rounds"]}</text>' for r in by_rounds_late]
    out.append(f'<text class="tick" x="{(left + right) / 2}" y="{bottom + 42}" text-anchor="middle">rounds late</text>')
    for slot, name in zip("ab", names, strict=True):
        points = [(x(r["rounds"]), y(r[f"{slot}_win"]), r) for r in by_rounds_late]
        out.append(f'<polyline class="line {slot}" points="{" ".join(f"{px},{py}" for px, py, _ in points)}"/>')
        out += [
            f'<g><title>{r["rounds"]} rounds late: {html.escape(name)} wins {r[f"{slot}_win"]} in 100</title>'
            f'<circle class="near" cx="{px}" cy="{py}" r="12"/><circle class="dot {slot}" cx="{px}" cy="{py}" r="3.5"/></g>'
            for px, py, r in points
        ]
        end = points[-1]
        out.append(f'<text class="name" x="{end[0] + 9}" y="{end[1]}" dy=".35em">{html.escape(name)} {end[2][f"{slot}_win"]}</text>')
    return "\n".join(out)


def late_rows(by_rounds_late: list[dict[str, int]]) -> str:
    return "\n".join(
        f"<tr><th scope=\"row\">{r['rounds']}</th><td>{r['a_win']}</td><td>{r['b_win']}</td></tr>" for r in by_rounds_late
    )


def in_his_head_rows(facts: dict[str, Any], head: dict[str, Any], names: tuple[str, str]) -> str:
    """Both answers in one table, with a smaller slip, a bigger one, and the same slip for the other man."""
    a, b = map(html.escape, names)
    usual = {"a_win": facts["a_win_fight"], "b_win": facts["b_win_fight"]}
    rows = (
        ("", "Neither man. The drama is left out", usual),
        ("", f"{b}, {head['a_little_off_pct']}% off in everything", head["a_little_off_of_100"]),
        (' class="pick"', f"{b}, a typical bad night", head["of_100"]),
        ("", f"{b}, a night worse than nine in ten", head["one_in_ten_of_100"]),
        ("", f"{a} instead, a typical bad night", head["if_it_was_a_instead_of_100"]),
    )
    return "\n".join(
        f'<tr{mark}><th scope="row">{who}</th><td>{wins["a_win"]}</td><td>{wins["b_win"]}</td></tr>' for mark, who, wins in rows
    )


def rerun_chart(each_world: list[dict[str, Any]], low: int, high: int) -> str:
    """One block for each re-run, stacked by how often Slot A won it, in Slot A's colour where he led."""
    bin_width, pitch, left, top, bottom = 4, 14.4, 20, 6, 170
    columns: dict[int, list[str]] = {}
    for world in sorted(each_world, key=lambda w: w["a_win_pct"]):
        leader = "a" if world["a_win_pct"] > world["b_win_pct"] else "b"
        columns.setdefault(int(min(world["a_win_pct"], 99.9) // bin_width), []).append(leader)
    size = (bottom - top) / max(len(stack) for stack in columns.values())

    def x(wins: float) -> float:
        return round(left + wins / bin_width * pitch, 1)

    out = []
    for column, stack in columns.items():
        start = column * bin_width
        blocks = "".join(
            f'<rect class="run {leader}" x="{x(start)}" y="{bottom - (row + 1) * size:.1f}" width="{pitch - 2:.1f}" height="{size - 1:.1f}"/>'
            for row, leader in enumerate(stack)
        )
        out.append(f"<g><title>{start} to {start + bin_width} wins in 100: {len(stack)} re-runs</title>{blocks}</g>")
    out.append(f'<line class="axis" x1="{x(0)}" x2="{x(100)}" y1="{bottom + 2}" y2="{bottom + 2}"/>')
    out += [f'<text class="tick" x="{x(v)}" y="{bottom + 20}" text-anchor="middle">{v}</text>' for v in (0, 25, 50, 75, 100)]
    out.append(f'<path class="range" d="M{x(low)} {bottom + 28}v5H{x(high)}v-5"/>')
    out.append(f'<text class="name" x="{x((low + high) / 2)}" y="{bottom + 51}" text-anchor="middle">8 in 10 land from {low} to {high}</text>')
    return "\n".join(out)


def page_numbers(dataset: RepoDataset, story: dict[str, Any], settings: LaunchSettings) -> dict[str, Any]:
    """Every $name the page and the YouTube text may use."""
    facts, by_late, head = story["facts"], story["solving"]["by_rounds_late"], story["in_his_head"]
    names = (dataset.fighter_a.short_name.title(), dataset.fighter_b.short_name.title())
    bouts = dataset.backtests.bouts
    numbers = facts | {
        "fights_title": str(facts["fights"]).title(),
        "a_loses_to_reading": facts["a_win_unread"] - facts["a_win_fight"],
        "worlds_a_behind": facts["worlds"] - facts["runs_a_ahead"],
        "draws": WORDS[100 - facts["a_win_fight"] - facts["b_win_fight"]],
        "real_fights": len(dataset.counted_fights),
        "past_fights": WORDS[len(bouts)],
        "past_right": WORDS[sum("winner" not in b.missed_marks for b in bouts)],
        "past_clean": WORDS[sum(b.known_miss is None for b in bouts)],
        "held_out": WORDS[len(dataset.validation.holdout_bouts)],
        "unsourced": len(audit_placeholders()),
        "late_level_low": facts["late_level"].lower(),
        "late_enough_low": facts["late_enough"].lower(),
        "in_his_head_rows": in_his_head_rows(facts, head, names),
        "b_bad_night_throws": f"{head['b_throws_less_pct']:.0f}%",
        "b_bad_night_lands": f"{head['b_lands_of_100']['here']:.0f}",
        "b_usually_lands": f"{head['b_lands_of_100']['usual']:.0f}",
        "late_chart": late_chart(by_late, names),
        "late_rows": late_rows(by_late),
        "rerun_chart": rerun_chart(story["how_sure"]["each_world"], facts["a_win_low"], facts["a_win_high"]),
        "final_test": FINAL_TEST[settings.final_test],
        "final_test_note": settings.final_test_note,
        "page_url": settings.page_url,
        "repo_url": settings.repo_url,
        "video_id": settings.video_id or "",
        "chapters": chapters(dataset.film3d_scenes),
        "minutes": round(sum(s.duration_sec for s in dataset.film3d_scenes) / 60),
    }
    numbers["hook"] = Template(settings.hook).substitute(numbers | {"fights_title": facts["fights"]})
    numbers["title"] = Template(settings.title).substitute(numbers)
    return numbers


def build(root: Path = REPO_ROOT, *, matchup_slug: str = DEFAULT_MATCHUP) -> dict[str, str]:
    """Every launch file as {path: text}. An unknown $name is an error."""
    source = root / "matchups" / matchup_slug / "launch"
    dataset = load_repo_dataset(root, matchup_slug=matchup_slug)
    story = json.loads((root / "artifacts" / "story.json").read_text(encoding="utf-8"))
    settings = LaunchSettings.model_validate(yaml.safe_load((source / "launch.yaml").read_text(encoding="utf-8")))
    numbers = page_numbers(dataset, story, settings) | {"music": music_credits(root, dataset)}

    def fill(name: str) -> str:
        return Template((source / name).read_text(encoding="utf-8")).substitute(numbers)

    return {
        "site/index.html": fill("page.html"),
        "docs/launch/youtube.md": fill("youtube.md"),
        "docs/launch/captions.srt": captions([s.with_facts(story["facts"]) for s in dataset.film3d_scenes]),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the web page and the YouTube text.")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    args = parser.parse_args(argv)
    for name, text in build(matchup_slug=args.matchup).items():
        path = REPO_ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"[launch] {name}: {len(text):,} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
