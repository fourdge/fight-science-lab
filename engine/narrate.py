"""Beat-synced documentary narration synthesizer using Neural TTS (edge-tts) + ffmpeg.

Reads `storyboard/scenes.yaml` pilot beats, synthesizes each beat individually,
checks beat timing against `[start_sec, end_sec]`, and masters a frame-accurate
MP3 track at `video/public/audio/<narration_audio_filename>`.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, load_repo_dataset


def _probe_duration(path: Path) -> float:
    """Return exact audio duration in seconds via ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def _edge_tts_cmd() -> list[str]:
    """Resolve edge-tts executable (direct or via uvx)."""
    if shutil.which("edge-tts"):
        return ["edge-tts"]
    if shutil.which("uvx"):
        return ["uvx", "--from", "edge-tts", "edge-tts"]
    raise RuntimeError("Neither `edge-tts` nor `uvx` found in PATH.")


def generate_pilot_narration(
    *,
    root: Path = REPO_ROOT,
    matchup_slug: str = DEFAULT_MATCHUP,
    voice: str = "en-US-AndrewMultilingualNeural",
    rate: str = "-3%",
) -> Path:
    """Generate a beat-synced pilot narration MP3 aligned to matchup storyboard.yaml."""
    dataset = load_repo_dataset(root, matchup_slug=matchup_slug)
    storyboard = dataset.storyboard

    pilot_scenes = [
        s for s in storyboard.scenes if s.scene_id in storyboard.pilot_scene_ids
    ]
    beats = sorted(
        [beat for scene in pilot_scenes for beat in scene.beats],
        key=lambda b: b.start_sec,
    )
    if not beats:
        raise ValueError("No pilot beats found in storyboard/scenes.yaml.")

    tts_prefix = _edge_tts_cmd()
    out_dir = root / "video" / "public" / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / storyboard.narration_audio_filename

    with tempfile.TemporaryDirectory(prefix="fsl_tts_") as tmp:
        tmp_dir = Path(tmp)
        beat_files: list[tuple[Path, float]] = []

        for idx, beat in enumerate(beats):
            raw_mp3 = tmp_dir / f"beat_{idx:02d}_raw.mp3"
            fit_wav = tmp_dir / f"beat_{idx:02d}_fit.wav"

            last_err: Exception | None = None
            for attempt in range(1, 5):
                try:
                    subprocess.run(
                        [
                            *tts_prefix,
                            f"--voice={voice}",
                            f"--rate={rate}",
                            f"--text={beat.narration}",
                            f"--write-media={raw_mp3}",
                        ],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.PIPE,
                        timeout=35,
                    )
                    last_err = None
                    break
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                    last_err = exc
                    time.sleep(1.5 * attempt)

            if last_err is not None:
                raise last_err
            time.sleep(0.5)

            # Trim trailing/leading silence lightly and measure real speech length
            trimmed_wav = tmp_dir / f"beat_{idx:02d}_trim.wav"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(raw_mp3),
                    "-af",
                    (
                        "silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,"
                        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse"
                    ),
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    str(trimmed_wav),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            dur = _probe_duration(trimmed_wav)
            slot_len = beat.end_sec - beat.start_sec
            # Leave ~0.25s lead-in and ~0.35s tail breath before next cut
            max_speech = max(1.0, slot_len - 0.55)
            tempo = 1.0
            if dur > max_speech:
                tempo = min(1.25, dur / max_speech)

            if tempo > 1.005:
                subprocess.run(
                    [
                        "ffmpeg",
                        "-y",
                        "-i",
                        str(trimmed_wav),
                        "-af",
                        f"atempo={tempo:.4f}",
                        "-ar",
                        "48000",
                        "-ac",
                        "2",
                        str(fit_wav),
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                final_dur = _probe_duration(fit_wav)
            else:
                fit_wav = trimmed_wav
                final_dur = dur

            lead_in = 0.25 if slot_len >= 5.0 else 0.12
            start_offset = beat.start_sec + lead_in
            end_speech = start_offset + final_dur
            if end_speech > beat.end_sec + 0.05:
                raise RuntimeError(
                    f"Narration for beat '{beat.beat_id}' runs until {end_speech:.2f}s, "
                    f"exceeding its window end ({beat.end_sec:.2f}s). Extend end_sec or shorten text."
                )
            print(
                f"  [beat {idx + 1}/{len(beats)}] {beat.beat_id:<30} "
                f"slot={beat.start_sec:4.1f}-{beat.end_sec:4.1f}s  "
                f"speech={final_dur:4.2f}s (tempo={tempo:.2f}x) @ {start_offset:4.2f}s"
            )
            beat_files.append((fit_wav, start_offset))

        # Assemble exact pilot_duration_seconds stereo mix at 48kHz
        total_sec = float(storyboard.pilot_duration_seconds)
        ffmpeg_inputs: list[str] = [
            "-f",
            "lavfi",
            "-t",
            f"{total_sec:.3f}",
            "-i",
            "anullsrc=r=48000:cl=stereo",
        ]
        filter_parts: list[str] = []
        mix_labels = ["[0:a]"]

        for idx, (wav_path, offset_sec) in enumerate(beat_files, start=1):
            ffmpeg_inputs.extend(["-i", str(wav_path)])
            delay_ms = round(offset_sec * 1000)
            label = f"[b{idx}]"
            filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms}{label}")
            mix_labels.append(label)

        mix_chain = (
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
            "highpass=f=70,"
            "loudnorm=I=-16:TP=-1.5:LRA=11,"
            f"afade=t=out:st={max(0.0, total_sec - 0.5):.3f}:d=0.5[out]"
        )
        filter_complex = ";".join([*filter_parts, mix_chain])

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                *ffmpeg_inputs,
                "-filter_complex",
                filter_complex,
                "-map",
                "[out]",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "192k",
                "-t",
                f"{total_sec:.3f}",
                str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    mastered_dur = _probe_duration(out_path)
    print(
        f"[narrate] Wrote {out_path.relative_to(root)} "
        f"({mastered_dur:.2f}s, voice={voice})"
    )
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Synthesize beat-synced documentary narration MP3 from storyboard/scenes.yaml."
    )
    parser.add_argument(
        "--voice",
        default="en-US-AndrewMultilingualNeural",
        help="Neural TTS voice name for edge-tts.",
    )
    parser.add_argument(
        "--rate",
        default="-3%",
        help="Speech rate adjustment for edge-tts (e.g. '-3%').",
    )
    args = parser.parse_args(argv)
    generate_pilot_narration(root=REPO_ROOT, voice=args.voice, rate=args.rate)
    return 0


if __name__ == "__main__":
    sys.exit(main())
