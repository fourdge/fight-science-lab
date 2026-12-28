"""Draw every raw frame as it arrives, on several cores, then delete it. Runs in Blender's own Python.

python develop.py <raw folder> <drawn folder> <beats.json> [workers] [surface] [scale]

beats.json has one number for each frame: how far into the shot it is, in frames. A frame filmed again on its own then
gets the very same outlines as its neighbours.
"""

from __future__ import annotations

import functools
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

HOLD = 4  # the outlines are redrawn every fourth frame, like hand-made cels
sys.path.insert(0, str(Path(__file__).resolve().parent))


@functools.cache
def _sheet(shape: tuple[int, int], surface: str):
    """The same sheet of paper for every frame, made once in each worker."""
    import ink

    return ink.paper(shape, surface)


def _one(job: tuple[str, str, int, int, str, float]) -> int:
    import ink

    raw_dir, out_dir, frame, into, surface, scale = job
    raw = Path(raw_dir) / f"{frame:05d}.exr"
    done = Path(raw_dir) / f"{frame:05d}.done"
    waited = 0.0
    while not done.exists():  # stage.shoot writes this when the file is complete
        time.sleep(0.1)
        waited += 0.1
        if waited > 240:
            raise TimeoutError(f"frame {frame} never arrived")
    picture = ink.read(str(raw))
    ink.save(
        ink.draw(
            picture,
            surface=surface,
            beat=into // HOLD,
            sheet=_sheet(picture["solid"].shape, surface),
            scale=scale,
        ),
        str(Path(out_dir) / f"{frame:05d}.png"),
    )
    raw.unlink()
    done.unlink()
    return frame


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    raw_dir, out_dir, into = sys.argv[1], sys.argv[2], json.loads(Path(sys.argv[3]).read_text())
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 7
    surface = sys.argv[5] if len(sys.argv) > 5 else "paper"
    scale = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    began = time.time()
    with mp.get_context("spawn").Pool(workers) as pool:
        for _ in pool.imap_unordered(
            _one, [(raw_dir, out_dir, n, k, surface, scale) for n, k in enumerate(into)]
        ):
            pass
    print(f"[develop] {len(into)} frames in {time.time() - began:.0f} s")
