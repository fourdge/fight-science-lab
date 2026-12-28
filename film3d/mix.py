"""Voice and sound for a 3D scene, in stereo, to video/public/audio/<audio_filename>.

    python film3d/mix.py the_scare                    the film's narrator, David (film3d/narrator.yaml)
    python film3d/mix.py the_scare --voice heart      Heart, made free on this computer, for a quick draft
    python film3d/mix.py the_scare --voice jack       a read saved in film3d/voice/

The narrator always comes first: everything else drops while someone speaks. Music (film3d/music.yaml, and `music` in the
scene file) drops too, but slowly, so it never bobs up and down between two sentences. A saved read is
film3d/voice/<scene>_<name>.mp3, with <scene>_<name>.json saying where each line starts and ends in it. Lines he read
again later come from a second recording, listed under `again` in film3d/narrator.yaml.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import wave
from itertools import pairwise
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.loader import DEFAULT_MATCHUP, load_repo_dataset, load_yaml_raw
from engine.schemas import Film3dMusic, Film3dScene
from engine.voice import speak

SOUNDS, VOICES = ROOT / "film3d/sounds", ROOT / "film3d/voice"
MUSIC = ROOT / "film3d/music"
RATE = 48_000
MIN_GAP_SEC = 0.12  # between the end of one line and the start of the next
SPEECH = 0.16  # how loud the narrator is, before the whole mix is set to the level YouTube plays at
BED = 0.13  # a long sound at level 1.0
LOUDNESS, PEAK = -14.0, -1.0
DUCK = 0.74
MUSIC_DUCK, MUSIC_HOLD = 0.6, 1.4  # music stays down through a pause shorter than this, in seconds
BLOW = 1.9  # a blow at level 1.0, by its peak. The film's loudest moments are punches, not words


@functools.cache
def _long_sounds() -> set[str]:
    listed = load_yaml_raw(ROOT / "film3d/sounds.yaml")["sounds"]
    return {s["id"] for s in listed if s.get("seconds", 0) >= 3}


def read(path: Path, effects: str = "anull") -> np.ndarray:
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-af", effects, "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout  # fmt: skip
    return np.frombuffer(pcm, np.float32).reshape(-1, 2).astype(np.float64)


def sound(name: str, take: int) -> np.ndarray:
    """One recording, at an even level: a blow by its peak, a long sound by how loud it is throughout."""
    wave_ = read(
        SOUNDS / f"{name}_{take}.mp3",
        "silenceremove=start_periods=1:start_threshold=-46dB:detection=peak",
    )
    if name in _long_sounds():
        return wave_ * BED / np.sqrt(np.mean(wave_**2))
    return wave_ * BLOW / np.abs(wave_).max()


@functools.cache
def piece(track: str) -> np.ndarray:
    """A whole piece of music, and only the exact recording we were given leave to use."""
    listed = {t["id"]: t for t in load_yaml_raw(ROOT / "film3d/music.yaml")["tracks"]}[track]
    path = MUSIC / f"{track}.mp3"
    if not path.exists():
        raise SystemExit(f"[mix] {path.relative_to(ROOT)} is missing. Download {listed['file']}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != listed["sha256"]:
        raise SystemExit(
            f"[mix] {path.relative_to(ROOT)} is not the recording film3d/music.yaml lists."
        )
    return read(path)


def scored(whole: np.ndarray, cue: Film3dMusic) -> np.ndarray:
    """The stretch of a piece a scene asks for. At level 1.0 it is as loud as a long sound at level 1.0."""
    first, length = round(cue.start * RATE), round((cue.until - cue.at) * RATE)
    part = whole[first : first + length]
    if len(part) < length:
        raise SystemExit(f"[mix] '{cue.track}' runs out before {cue.until} s.")
    at = np.arange(length) / RATE
    rise = np.clip(at / cue.fade_in, 0, 1) * np.clip((at[-1] - at) / cue.fade_out, 0, 1)
    climb = cue.grows_from + (1 - cue.grows_from) * at / at[-1]
    return part * (cue.level * BED / np.sqrt(np.mean(part**2)) * rise * climb)[:, None]


def held(busy: np.ndarray, spoken: list[tuple[float, float, str]]) -> np.ndarray:
    """Where the music stays down: under every line, and through the short pauses between them."""
    down = busy.copy()
    for (_, end, _), (start, _, _) in pairwise(spoken):
        if start - end < MUSIC_HOLD:
            down[int(end * RATE) : int(start * RATE)] = 1.0
    return down


def spread(busy: np.ndarray, seconds: float) -> np.ndarray:
    """Where someone is speaking, with soft edges this long."""
    kernel = np.hanning(int(seconds * RATE))
    size = len(busy) + len(kernel)
    soft = np.fft.irfft(np.fft.rfft(busy, size) * np.fft.rfft(kernel / kernel.sum(), size), size)
    return np.clip(soft[len(kernel) // 2 :][: len(busy)], 0, 1)


def shaped(wave_: np.ndarray, seconds: float | None) -> np.ndarray:
    """Cut to length with soft ends. A long sound that is too short for its place is laid over itself."""
    if seconds is None:
        return wave_
    want, blend = int(seconds * RATE), int(0.8 * RATE)
    while len(wave_) < want:
        ramp = np.linspace(0, 1, blend)[:, None]
        joined = wave_[-blend:] * np.sqrt(1 - ramp) + wave_[:blend] * np.sqrt(ramp)
        wave_ = np.concatenate([wave_[:-blend], joined, wave_[blend:]])
    wave_ = wave_[:want].copy()
    fade = int(min(0.25, seconds / 4) * RATE)
    wave_[:fade] *= np.linspace(0, 1, fade)[:, None] ** 0.5
    wave_[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return wave_


def placed(wave_: np.ndarray, pan: float) -> np.ndarray:
    """Moved towards one ear, as loud as before. 0 leaves the recording's own stereo alone."""
    if not pan:
        return wave_
    both = wave_.mean(axis=1)
    angle = (pan + 1) * np.pi / 4
    here = np.stack([both * np.cos(angle), both * np.sin(angle)], 1) * np.sqrt(2)
    return wave_ * (1 - abs(pan)) + here * abs(pan)


def _recorded(stem: str) -> tuple[np.ndarray, list[dict]]:
    """One recording at an even level, and where each line is in it."""
    whole = read(VOICES / f"{stem}.mp3").mean(axis=1)
    voiced = whole[np.abs(whole) > 0.02]
    cuts = json.loads((VOICES / f"{stem}.json").read_text())
    return whole * SPEECH / np.sqrt(np.mean(voiced**2)), cuts


def saved_lines(scene: Film3dScene, who: str) -> list[np.ndarray]:
    """Every line of a scene as he read it last. film3d/narrator.yaml names the recordings made after the first."""
    stems = [f"{scene.scene_id}_{who}"]
    if who == "david":
        stems += [f"{name}_{who}" for name in load_yaml_raw(ROOT / "film3d/narrator.yaml")["again"]]
    reads: dict[str, tuple[np.ndarray, dict]] = {}
    for stem in stems:
        whole, cuts = _recorded(stem)
        for cut in cuts:
            if cut.get("scene", scene.scene_id) == scene.scene_id:
                reads[cut["text"]] = (whole, cut)
    out = []
    for text in (ln.text for b in scene.beats for ln in b.lines):
        if text not in reads:
            raise SystemExit(f"[mix] {scene.scene_id}: '{text}' was never recorded. Record it.")
        source, cut = reads[text]
        first, last = max(0, int((cut["start"] - 0.02) * RATE)), int((cut["end"] + 0.06) * RATE)
        line = source[first:last].copy()
        edge = int(0.02 * RATE)
        line[:edge] *= np.linspace(0, 1, edge)
        line[-edge:] *= np.linspace(1, 0, edge)
        out.append(np.clip(line, -0.62, 0.62))
    return out


def drafted(text: str, names: dict[str, str], place: Path, room: float) -> np.ndarray:
    """One line in the free voice, with no silence at either end. The times are David's, so a slower line is hurried."""
    speak(text, names, place)
    trim = "silenceremove=start_periods=1:start_threshold=-45dB:detection=peak"
    effects = f"{trim},areverse,{trim},areverse"
    line = read(place, effects).mean(axis=1)
    if len(line) > room * RATE:
        line = read(place, f"{effects},atempo={len(line) / (room * RATE) + 0.01:.3f}").mean(axis=1)
    return np.clip(line * SPEECH / np.sqrt(np.mean(line[np.abs(line) > 0.02] ** 2)), -0.62, 0.62)


def mix(
    scene: Film3dScene, who: str, names: dict[str, str]
) -> tuple[np.ndarray, list[tuple[float, float, str]]]:
    total = round(scene.duration_sec * RATE)
    voice, rest, music = (np.zeros((total, 2)) for _ in range(3))

    def add(track: np.ndarray, wave_: np.ndarray, at: float) -> None:
        start = round(at * RATE)
        end = min(total, start + len(wave_))
        track[start:end] += wave_[: end - start]

    lines = [ln for b in scene.beats for ln in b.lines]
    limits = [ln.at for ln in lines[1:]] + [scene.duration_sec]
    if who == "heart":
        with tempfile.TemporaryDirectory(prefix="fsl_mix_") as tmp:
            rooms = [limit - MIN_GAP_SEC - ln.at for ln, limit in zip(lines, limits, strict=True)]
            reads = [
                drafted(ln.text, names, Path(tmp) / "line.wav", room)
                for ln, room in zip(lines, rooms, strict=True)
            ]
    else:
        reads = saved_lines(scene, who)
    # A softly spoken line keeps some of its softness, but never sinks under the crowd.
    reads = [r * (SPEECH / np.sqrt(np.mean(r[np.abs(r) > 0.02] ** 2))) ** 0.8 for r in reads]
    spoken, busy = [], np.zeros(total)
    for line, wave_, limit in zip(lines, reads, limits, strict=True):
        end = line.at + len(wave_) / RATE
        if end > limit - MIN_GAP_SEC:
            raise SystemExit(
                f"[mix] '{line.text}' ends at {end:.2f} s, but the next line starts at {limit:.2f} s."
            )
        add(voice, np.repeat(wave_[:, None], 2, axis=1), line.at)
        busy[int(line.at * RATE) : int(end * RATE)] = 1.0
        spoken.append((line.at, end, line.text))
    for cue in scene.sounds:
        length = cue.until - cue.at if cue.until else None
        add(rest, cue.level * placed(shaped(sound(cue.sound, cue.take), length), cue.pan), cue.at)

    for score in scene.music:
        add(music, scored(piece(score.track), score), score.at)
    rest *= (1 - DUCK * spread(busy, 0.34))[:, None]
    music *= (1 - MUSIC_DUCK * spread(held(busy, spoken), 0.9))[:, None]
    return voice + rest + music, spoken


def write(wave_: np.ndarray, out: Path) -> None:
    """Set to the loudness YouTube plays at, with peaks held under -1 dB."""
    with tempfile.TemporaryDirectory(prefix="fsl_mix_") as tmp:
        raw = Path(tmp) / "mix.wav"
        with wave.open(str(raw), "wb") as f:
            f.setnchannels(2)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((wave_ * 0.7 / np.abs(wave_).max() * 32767).astype("<i2").tobytes())
        heard = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", raw, "-af", "ebur128", "-f", "null", "-"],
            check=True, capture_output=True, text=True,
        ).stderr  # fmt: skip
        now = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", heard)[-1])
        out.parent.mkdir(parents=True, exist_ok=True)
        level = f"volume={LOUDNESS - now:.2f}dB,alimiter=limit={10 ** (PEAK / 20) * 0.88:.3f}:attack=2:release=80:level=disabled"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", level, "-ar", str(RATE), "-c:a", "aac", "-b:a", "256k", out],
            check=True,
        )  # fmt: skip


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("scene")
    parser.add_argument("--voice", default="david")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    args = parser.parse_args()
    data = load_repo_dataset(matchup_slug=args.matchup)
    facts = json.loads((ROOT / "artifacts/story.json").read_text())["facts"]
    scene = next(s for s in data.film3d_scenes if s.scene_id == args.scene).with_facts(facts)
    names = load_yaml_raw(ROOT / "matchups" / args.matchup / "pronunciations.yaml")
    wave_, spoken = mix(scene, args.voice, names)
    name = scene.audio_filename.replace(".m4a", f"_{args.voice}.m4a")
    write(wave_, ROOT / "video/public/audio" / name)
    talking = sum(end - start for start, end, _ in spoken)
    print(f"[mix] {name}: {talking:.0f} s of speech in {scene.duration_sec:.0f} s")


if __name__ == "__main__":
    main()
