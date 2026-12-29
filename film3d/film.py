"""Film the shots of a 3D scene: Blender films them, Python draws them, ffmpeg makes the clips.

    python film3d/film.py the_scare                        every shot, full size
    python film3d/film.py the_scare --shot the_hold --size 0.5 --step 2     a quick look
    python film3d/film.py the_scare --shot the_hold --sheet 12              twelve stills on one page
    python film3d/film.py the_scare --redo                only the frames that would look different from the clips we have
    python film3d/film.py the_scare --shot the_punch --cover     the picture for the thumbnail: that moment, from its own angle

Clips go to video/public/clips/<scene>_<shot>.mp4, which is not in Git, with a note beside each of what every frame
showed (prints.py). Nothing here is simulated: a shot takes its times from the scene file and its men from the fighter
files.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.loader import RepoDataset, load_model, load_repo_dataset
from engine.schemas import FighterProfile, Film3dScene

TOOLS = Path(os.environ.get("FILM3D_TOOLS", ROOT.parent / "film3d-tools"))
BLENDER = TOOLS / "Blender.app/Contents/MacOS/Blender"
PYTHON = TOOLS / "Blender.app/Contents/Resources/5.2/python/bin/python3.13"
CLIPS = ROOT / "video/public/clips"
COVER = ROOT / "video/public/design/cover_frozen_punch.jpg"
ANCHORS = ROOT / "video/src/data/anchors"  # where labels go: small, and kept in Git
COUNTS = ("by_rounds_late", "his_wins_run_late_of_100", "a_draws_level_at", "a_is_favourite_from")
SURFACE = {
    "illustrated": "paper",
    "imagined": "carbon",
    "simulated": "carbon",
    "real_fight": "record",
    "real_study": "record",
}


def plan(data: RepoDataset, scene: Film3dScene) -> dict:
    """Everything a shot needs to know, and nothing it could get wrong by typing it."""

    def man(profile: FighterProfile, hair_cm: float | None) -> dict:
        return {
            "height_cm": profile.biometrics.height_cm.value,
            "reach_cm": profile.biometrics.reach_cm.value,
            "stance": profile.stance,
            "hair_m": hair_cm / 100 if hair_cm else None,
        }

    men = {
        "a": man(data.fighter_a, data.matchup.fighter_a.figure_hair_cm),
        "b": man(data.fighter_b, data.matchup.fighter_b.figure_hair_cm),
    }
    if scene.other_fighter_file:
        men["other"] = man(load_model(data.root / scene.other_fighter_file, FighterProfile), None)
    elif scene.other_stance:
        men["other"] = men["a"] | {"stance": scene.other_stance, "hair_m": None}
    # How many fights in a hundred each man wins, when a shot counts them out.
    story = json.loads((ROOT / "artifacts/story.json").read_text())
    counts = story["solving"]
    return {
        "scene": scene.model_dump(mode="json"),
        "men": men,
        "counts": {k: counts[k] for k in COUNTS},
        "reading": story["reading"],
        "bill": story["bill"],
        "tape": story["tape"],
        "another_night_changes_of_100": story["nights"]["result_changes_of_100"],
        "in_his_head_of_100": story["in_his_head"]["of_100"],
        "reruns": {
            "each": [[w["a_win_pct"], w["b_win_pct"]] for w in story["how_sure"]["each_world"]],
            "low_middle_high": story["how_sure"]["a_win_pct_p10_p50_p90"],
        },
    }


def film(
    plan_: dict,
    shot: str,
    span: tuple[int, int],
    frames: list[int],
    size: float | None,
    work: Path,
    workers: int,
) -> Path:
    """Shoot and draw the given frames. Returns the folder of finished pictures. No size: only look, and draw nothing."""
    raw, png = work / shot / "raw", work / shot / "png"
    shutil.rmtree(work / shot, ignore_errors=True)
    raw.mkdir(parents=True)
    png.mkdir()
    scene = plan_["scene"]
    here = next(b for b in scene["beats"] if round(b["start_sec"] * scene["fps"]) == span[0])
    plan_file, list_file = work / shot / "plan.json", work / shot / "frames.json"
    plan_file.write_text(json.dumps(plan_))
    list_file.write_text(json.dumps(frames))
    beats_file = work / shot / "beats.json"
    beats_file.write_text(json.dumps([f - span[0] for f in frames]))
    log = (work / shot / "log.txt").open("w")
    draw = size and subprocess.Popen(
        [PYTHON, ROOT / "film3d/develop.py", raw, png, beats_file, str(workers), SURFACE[here["shows"]], str(size)],
        stdout=log, stderr=log, start_new_session=True,
    )  # fmt: skip
    shoot = subprocess.run(
        [BLENDER, "-b", "--factory-startup", "--python-exit-code", "3", "-P", ROOT / "film3d/shoot.py", "--",
         plan_file, shot, raw, list_file, str(size or "-")],
        stdout=log, stderr=log, check=False,
    )  # fmt: skip
    if shoot.returncode:
        if draw:
            os.killpg(
                draw.pid, signal.SIGTERM
            )  # and its helpers, or they'd take the next run's frames
        tail = (work / shot / "log.txt").read_text().splitlines()[-14:]
        raise SystemExit(f"[film] {shot} failed:\n" + "\n".join(tail))
    if draw and draw.wait():
        raise SystemExit(f"[film] {shot}: drawing failed, see {work / shot / 'log.txt'}")
    return png


ENCODE = [
    "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
    "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
]  # fmt: skip


def looks_different(old: dict | None, new: dict, tenths: int = 6) -> bool:
    """A man who moved by about half a pixel, in a picture 1920 wide, is not worth filming again."""
    if not old or old["rest"] != new["rest"] or len(old["men"]) != len(new["men"]):
        return True
    return max(abs(a - b) for a, b in zip(old["men"], new["men"], strict=True)) > tenths


def different(old: dict[str, dict], new: dict[str, dict], gap: int = 3) -> list[int]:
    """The frames to film again. A few unchanged ones between two that changed are filmed too, to keep the runs long."""
    out: list[int] = []
    for f in (int(f) for f, print_ in new.items() if looks_different(old.get(f), print_)):
        out += range(out[-1] + 1, f) if out and f - out[-1] <= gap + 1 else []
        out.append(f)
    return out


def runs(frames: list[int]) -> list[tuple[int, int]]:
    """Frames in a row, as (first, how many)."""
    out: list[tuple[int, int]] = []
    for f in frames:
        if out and f == out[-1][0] + out[-1][1]:
            out[-1] = (out[-1][0], out[-1][1] + 1)
        else:
            out.append((f, 1))
    return out


def lay_over(clip: Path, png: Path, frames: list[int], first: int, fps: int) -> None:
    """Put these new pictures where they belong in a clip we already have."""
    new, inputs, steps, last = clip.with_suffix(".new.mp4"), ["-i", clip], [], "0:v"
    for n, (start, count) in enumerate(runs(frames), 1):
        inputs += ["-framerate", str(fps), "-start_number", str(frames.index(start)), "-i", png / "%05d.png"]  # fmt: skip
        a, b = start - first, start - first + count - 1
        steps.append(f"[{n}:v]trim=end_frame={count},setpts=PTS-STARTPTS+{a}/{fps}/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709[n{n}]")  # fmt: skip
        steps.append(
            f"[{last}][n{n}]overlay=enable='between(n,{a},{b})':eof_action=pass:format=yuv420[v{n}]"
        )
        last = f"v{n}"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(steps), "-map", f"[{last}]",
         "-r", str(fps), *ENCODE, new],
        check=True,
    )  # fmt: skip
    new.replace(clip)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("scene")
    parser.add_argument("--shot")
    parser.add_argument("--size", type=float, default=1.0, help="1.0 is full size")
    parser.add_argument("--step", type=int, default=1, help="film every nth frame")
    parser.add_argument("--sheet", type=int, help="this many stills on one page, instead of a clip")
    parser.add_argument("--at", help="stills at these seconds, separated by commas")
    parser.add_argument("--cover", action="store_true", help="one still for the thumbnail")
    parser.add_argument("--redo", action="store_true", help="film only what would look different")
    parser.add_argument(
        "--look", action="store_true", help="with --redo: say what would change, and stop"
    )
    parser.add_argument("--workers", type=int, default=9)
    parser.add_argument("--out", type=Path, default=CLIPS)
    args = parser.parse_args()

    data = load_repo_dataset()
    scene = next(s for s in data.film3d_scenes if s.scene_id == args.scene)
    plan_, fps = plan(data, scene), scene.fps
    # A shot is one unbroken take. It is named after the beat it starts in and runs until the next shot.
    names = [n for n in scene.shots if not args.shot or n == args.shot]
    starts = [next(b.start_sec for b in scene.beats if b.beat_id == n) for n in scene.shots]
    args.out.mkdir(parents=True, exist_ok=True)
    work = Path(os.environ.get("FILM3D_WORK", tempfile.gettempdir())) / f"film3d_{args.scene}"
    for name in names:
        began = time.time()
        first = round(starts[scene.shots.index(name)] * fps)
        last = round(scene.shot_end(name) * fps)
        if args.cover:
            png = film(plan_ | {"cover": True}, name, (first, last), [first], 1.0, work, 1)
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", png / "00000.png", "-q:v", "2", COVER],
                check=True,
            )
            continue
        if args.at:
            frames = [round(float(s) * fps) for s in args.at.split(",")]
        elif args.sheet:
            frames = [
                first + round((last - 1 - first) * k / (args.sheet - 1)) for k in range(args.sheet)
            ]
        else:
            frames = list(range(first, last, args.step))
        clip = args.out / f"{args.scene}_{name}.mp4"
        prints, whole = clip.with_suffix(".prints.json"), args.out == CLIPS and not args.at
        if args.redo:
            film(plan_, name, (first, last), frames, None, work, args.workers)
            now = json.loads((work / name / "prints.json").read_text())
            words = (work / name / "anchors.json").read_bytes()
            frames = different(json.loads(prints.read_text()), now)
            print(
                f"[film] {name}: {len(frames)} of {last - first} frames look different {runs(frames)}"
            )
            if args.look or not frames:
                continue
            png = film(plan_, name, (first, last), frames, args.size, work, args.workers)
            lay_over(clip, png, frames, first, fps)
            prints.write_text(json.dumps(now))
            (ANCHORS / f"{args.scene}_{name}.json").write_bytes(words)
            print(f"[film] {name}: done in {time.time() - began:.0f} s")
            continue
        png = film(plan_, name, (first, last), frames, args.size, work, args.workers)
        out = args.out / f"{args.scene}_{name}"
        base = ["ffmpeg", "-v", "error", "-y"]
        if args.sheet or args.at:
            wide = 3 if len(frames) <= 9 else 4
            grid = f"tile={wide}x{-(-len(frames) // wide)}:padding=6,scale=1980:-1"
            subprocess.run(
                [*base, "-i", png / "%05d.png", "-vf", grid, "-frames:v", "1", f"{out}.png"],
                check=True,
            )
        else:
            subprocess.run(
                [*base, "-framerate", f"{fps}/{args.step}", "-i", png / "%05d.png", *ENCODE, clip],
                check=True,
            )
            if whole and args.step == 1:
                shutil.copy(work / name / "prints.json", prints)
                shutil.copy(work / name / "anchors.json", ANCHORS / f"{args.scene}_{name}.json")
        print(f"[film] {name}: {len(frames)} frames in {time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
