"""Join the finished 3D scenes into one film, video/out/film3d_full_<voice>.mp4.

    python film3d/join.py                 the film's narrator, David

Pictures come from video/out/film3d_<scene>_<voice>.mp4 and are copied, not made again. Sound is mixed again from the
scene files, and its loudness is set once for the whole film. Scenes set one by one do not match: the narrator comes
out quieter in a scene with a loud fight in it.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mix
import numpy as np

from engine.loader import DEFAULT_MATCHUP, load_repo_dataset, load_yaml_raw
from engine.schemas import Film3dScene

OUT = mix.ROOT / "video/out"


def _run(*command: str) -> bytes:
    return subprocess.run(command, check=True, capture_output=True).stdout


def _frames(clip: Path) -> int:
    ask = ["-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0"]
    return int(_run("ffprobe", "-v", "error", *ask, str(clip)))


def _sound(scene: Film3dScene, who: str, names: dict[str, str]) -> np.ndarray:
    return mix.mix(scene, who, names)[0].astype(np.float32)


def clips(scenes: list[Film3dScene], who: str) -> list[Path]:
    """Each scene's picture, once we know it is as long as its scene file says."""
    found = [OUT / f"film3d_{s.scene_id}_{who}.mp4" for s in scenes]
    for scene, clip in zip(scenes, found, strict=True):
        wanted = round(scene.duration_sec * scene.fps)
        if not clip.exists() or _frames(clip) != wanted:
            raise SystemExit(
                f"[join] {clip.name} is missing, or is not {wanted} frames. make film3d SCENE={scene.scene_id}"
            )
    return found


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--voice", default="david")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    args = parser.parse_args()
    facts = json.loads((mix.ROOT / "artifacts/story.json").read_text())["facts"]
    names = load_yaml_raw(mix.ROOT / "matchups" / args.matchup / "pronunciations.yaml")
    scenes = [
        s.with_facts(facts) for s in load_repo_dataset(matchup_slug=args.matchup).film3d_scenes
    ]
    pictures = clips(scenes, args.voice)
    # Half the cores: this can run while a scene is being filmed.
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:
        jobs = [pool.submit(_sound, s, args.voice, names) for s in scenes]
        whole = np.concatenate([job.result() for job in jobs])

    out = OUT / f"film3d_full_{args.voice}.mp4"
    with tempfile.TemporaryDirectory(prefix="fsl_join3d_") as tmp:
        sound, listing = Path(tmp) / "film.m4a", Path(tmp) / "scenes.txt"
        mix.write(whole, sound)
        silent = [Path(tmp) / p.name for p in pictures]
        for clip, quiet in zip(pictures, silent, strict=True):
            _run("ffmpeg", "-v", "error", "-i", str(clip), "-map", "0:v", "-c", "copy", "-an", str(quiet))  # fmt: skip
        listing.write_text("".join(f"file '{p}'\n" for p in silent))
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listing, "-i", sound,
             "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out],
            check=True,
        )  # fmt: skip
    seconds = sum(s.duration_sec for s in scenes)
    if _frames(out) != round(sum(s.duration_sec * s.fps for s in scenes)):
        raise SystemExit(f"[join] {out.name} does not have as many frames as its scenes.")
    print(f"[join] {out.name}: {int(seconds) // 60}:{int(seconds) % 60:02d}")


if __name__ == "__main__":
    main()
