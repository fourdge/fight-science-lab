"""What the film's drawings promise a viewer, whatever the style."""

from __future__ import annotations

import re

import pytest

from engine.loader import REPO_ROOT

SRC = REPO_ROOT / "video" / "src"
DRAWN = [*sorted((SRC / "film").glob("*.tsx")), *sorted((SRC / "compositions").glob("Film*.tsx"))]


def test_no_text_is_too_small_for_a_phone():
    """24 px on a 1920 px frame. A size on a drawing with its own scale still has to pass."""
    small = [
        f"{path.name}: {size}"
        for path in DRAWN
        for size in re.findall(r"fontSize\s*[=:]\s*\{?\s*(\d+(?:\.\d+)?)\b", path.read_text(encoding="utf-8"))
        if float(size) < 24
    ]
    assert not small


def test_real_fights_never_look_like_ours():
    """Our imagined fight and a real one are drawn by the same hand, so the page they are on has to differ."""
    theme = (SRC / "theme.ts").read_text(encoding="utf-8")
    rule = re.search(r"isOnRecord = .*?=>\s*(.*?);", theme, re.DOTALL)
    assert rule and set(re.findall(r'"(\w+)"', rule[1])) == {"real_fight", "real_study"}
    player = (SRC / "film" / "FilmPlayer.tsx").read_text(encoding="utf-8")
    assert "const onRecord = isOnRecord(beat.shows);" in player and "{onRecord && <OnRecord />}" in player
    for path in SRC.joinpath("compositions").glob("Film*.tsx"):
        assert "<FilmPlayer" in path.read_text(encoding="utf-8"), path.name


@pytest.mark.parametrize("claim", [r"\bPULSE\b", r"\bBREATHING\b", r"\bHEART RATE\b", r"nearly level", r"\(unchanged\)"])
def test_nothing_unmeasured_or_unchecked_is_typed_on_screen(claim):
    """Readouts we have no data for, and words that could outlive the number beside them."""
    for path in DRAWN:
        assert not re.search(claim, path.read_text(encoding="utf-8")), path.name
