"""What to ask the narrator for, and how to cut his recording into lines.

    python film3d/narrate.py ask nine_rounds_gone     the text to send, with directions and pauses
    python film3d/narrate.py cut nine_rounds_gone     film3d/voice/<scene>_<narrator>.mp3 into lines, beside it
    python film3d/narrate.py check                    narration.yaml still says what SCRIPT_3D.md says

One read per scene, with a long pause between lines. Cutting picks the pauses that make every line last about as
long as its words need, so a missing or doubled line shows up as a bad fit.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
VOICES = ROOT / "film3d/voice"
RATE = 48_000
QUIET, SHORTEST_PAUSE = 0.02, 0.22  # of the loudest moment; seconds
BAD_FIT = 0.45  # how far a line's length may be from what its words need, as a log ratio
TENS = ["zero", "ten", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def narrations() -> dict[Path, dict[str, list[str]]]:
    """Each matchup's folder, and what the narrator says in each of its scenes."""
    files = sorted(ROOT.glob("matchups/*/scenes3d/narration.yaml"))
    return {f.parents[1]: yaml.safe_load(f.read_text()) for f in files}


def lines_of(scene: str) -> list[str]:
    """Every line of a scene with its numbers filled in, directions included."""
    said = next((s for s in narrations().values() if scene in s), None)
    if said is None:
        sys.exit(f"[narrate] No narration.yaml has a scene called {scene}.")
    facts = json.loads((ROOT / "artifacts/story.json").read_text())["facts"]
    return [line.format_map(facts) for line in said[scene]]


def plain(line: str) -> str:
    return re.sub(r"\[[^\]]*\]\s*", "", line)


def ask(scene: str) -> str:
    who = yaml.safe_load((ROOT / "film3d/narrator.yaml").read_text())
    text = f" {who['between_lines']} ".join(lines_of(scene))
    for word, sound in who["say"].items():
        text = re.sub(rf"\b{word}\b", sound, text)
    return text


def spoken_length(line: str) -> float:
    """Roughly how long a line takes to say, in letters. Digits are counted as the words they become."""

    def words(m: re.Match) -> str:
        n = int(m[0])
        if n > 999:
            return f"{words(re.match(r'.*', str(n // 100)))} {words(re.match(r'.*', str(n % 100)))}"
        hundred = "one hundred and " if n > 99 else ""
        return hundred + (TENS[n % 100 // 10] + " three" if n % 100 > 12 else "seven")

    text = re.sub(r"\d+", words, plain(line).replace(",000", " thousand"))
    return len(text) + 7 * len(re.findall(r"[.?!:](?=\s)", text)) + 3 * text.count(",") + 4


def pauses(wave_: np.ndarray) -> tuple[float, list[tuple[float, float]], float]:
    """Where speech starts, every pause inside it, and where it ends."""
    step = RATE // 100
    level = np.sqrt((wave_[: len(wave_) // step * step].reshape(-1, step) ** 2).mean(1))
    loud = np.flatnonzero(level >= level.max() * QUIET)
    breaks = np.flatnonzero(np.diff(loud) > SHORTEST_PAUSE * 100)
    inner = [((loud[i] + 1) / 100, loud[i + 1] / 100) for i in breaks]
    return loud[0] / 100, inner, (loud[-1] + 1) / 100


def cut(lines: list[str], wave_: np.ndarray) -> list[dict]:
    first, inner, last = pauses(wave_)
    starts, ends = [first, *(b for _, b in inner)], [*(a for a, _ in inner), last]
    need = np.array([spoken_length(line) for line in lines], float)
    talking = last - first - sum(b - a for a, b in inner if b - a > 0.6)
    need *= talking / need.sum()
    count, last_end = len(lines), len(ends)
    if last_end < count:
        sys.exit(f"[narrate] Only {last_end} pieces of speech for {count} lines.")
    best = np.full((last_end + 1, count + 1), np.inf)
    came = np.zeros((last_end + 1, count + 1), int)
    best[0, 0] = 0
    for n in range(1, count + 1):
        for i in range(n, last_end + 1):
            pause = 0 if i == last_end else min(1.2, inner[i - 1][1] - inner[i - 1][0])
            for p in range(n - 1, i):
                cost = (
                    best[p, n - 1]
                    + 2 * np.log((ends[i - 1] - starts[p]) / need[n - 1]) ** 2
                    - pause
                )
                if cost < best[i, n]:
                    best[i, n], came[i, n] = cost, p
    found, i = [], last_end
    for n in range(count, 0, -1):
        p = came[i, n]
        a, b = starts[p], ends[i - 1]
        found.append(
            {"text": plain(lines[n - 1]), "start": round(max(0, a - 0.03), 2), "end": round(b + 0.1, 2),
             "fit": round(float(np.log((b - a) / need[n - 1])), 2)}
        )  # fmt: skip
        i = p
    return found[::-1]


def captions_of(file: Path) -> tuple[str, list[str]]:
    """A scene's name, and every line in its own file. The Scare was recorded before narration.yaml, so it has no other."""
    facts = json.loads((ROOT / "artifacts/story.json").read_text())["facts"]
    scene = yaml.safe_load(file.read_text())
    lines = [
        line["text"].format_map(facts) for beat in scene["beats"] for line in beat.get("lines", [])
    ]
    return scene["scene_id"], lines


def check() -> list[str]:
    """Scenes whose narration no longer matches the approved script."""
    tidy = lambda text: re.sub(r"\s+", " ", text.replace("*", "")).strip()
    wrong = []
    for matchup, said in narrations().items():
        script = (matchup / "SCRIPT_3D.md").read_text()
        parts = re.split(r"^## (?=\d+\. )", script, flags=re.MULTILINE)[1:]
        parts = [p.split("\n### ")[0] for p in parts]
        files = yaml.safe_load((matchup / "matchup.yaml").read_text())["film3d_scene_files"]
        for file, part in zip(files, parts, strict=True):
            scene, lines = captions_of(ROOT / file)
            lines = lines_of(scene) if scene in said else lines
            rows = re.findall(r"^\| \d+:\d+ to \d+:\d+ \| .*? \| ([^|]*) \|$", part, re.MULTILINE)
            spoken = tidy(" ".join(q for row in rows for q in re.findall(r'"([^"]+)"', row)))
            if spoken != tidy(" ".join(plain(line) for line in lines)):
                wrong.append(scene)
    return wrong


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("do", choices=["ask", "cut", "check"])
    parser.add_argument("scene", nargs="?")
    parser.add_argument("--voice", default="david")
    args = parser.parse_args()
    if args.do == "check":
        wrong = check()
        if wrong:
            sys.exit(f"[narrate] Differs from SCRIPT_3D.md: {', '.join(wrong)}")
        print("[narrate] Every line matches the script.")
        return
    if args.do == "ask":
        print(ask(args.scene))
        return
    source = VOICES / f"{args.scene}_{args.voice}.mp3"
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", source, "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout  # fmt: skip
    found = cut(lines_of(args.scene), np.frombuffer(raw, np.float32))
    source.with_suffix(".json").write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n")
    print(
        f"[narrate] {args.scene}: {len(found)} lines, {sum(f['end'] - f['start'] for f in found):.1f} s of speech"
    )
    for f in found:
        if abs(f["fit"]) > BAD_FIT:
            print(
                f"[narrate]   listen to this one ({f['fit']:+.2f}): {f['start']:.1f} s, {f['text']}"
            )


if __name__ == "__main__":
    main()
