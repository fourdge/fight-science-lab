"""Film one shot. Runs inside Blender, started by film.py.

    Blender -b -P shoot.py -- <plan.json> <shot> <folder for raw frames> <frames.json> <size>

With "-" for the size it films nothing, and only writes down what each frame would show (prints.py).

The plan is what film.py read from the project's own files: the scene's timing, and each man's height, reach,
stance and hair. A shot never contains a name or a number from the simulation.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import arena
import bpy
import fighter
import stage
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from pose import Joints
from prints import fingerprint

NUMBER = {"a": 20, "b": 60, "other": 90, "other2": 100}  # in a real fight, "other2" is a second man


class World:
    """Everything a shot can use: the men, the ring, the crowd, the camera, and the scene's own clock."""

    def __init__(
        self, plan: dict, size: float, *, ropes: str, crowd: bool, men: str, team: int = 0
    ):
        self.plan, self.scene = plan, plan["scene"]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        stage.setup(round(self.scene["width"] * size), round(self.scene["height"] * size))
        self.men: dict[str, Joints] = {}
        for slot in men.split():  # "a2" is the same man as "a", in a second ring
            who = plan["men"][slot.rstrip("2")]
            rig = fighter.build(
                slot, height_cm=who["height_cm"], reach_cm=who["reach_cm"], hair=who["hair_m"]
            )
            stage.dress(
                [bpy.data.objects[n] for n in rig["parts"]],
                NUMBER.get(slot) or NUMBER[slot.rstrip("2")],
            )
            self.men[slot] = Joints(rig)
        self.team: list[Joints] = []  # two men for a corner, and a third to referee
        if team:
            from team import FIRST_NUMBER, cornerman

            self.team = [cornerman(f"team{n}", FIRST_NUMBER + 10 * n, n == 2) for n in range(team)]
        self.rings = [arena.Ring(ropes)]
        self.bare = False  # True when only the poses matter, so a shot can skip its scenery
        self.crowd = arena.Crowd() if crowd else None
        self.clear_ropes = True  # a shot that wants ropes in front of the lens says so
        self.camera = stage.camera()
        self.anchors: dict[str, list[float]] = {}

    def scale(self, slot: str) -> float:
        return self.men[slot].rig.scale[0]

    def southpaw(self, slot: str) -> bool:
        return self.plan["men"][slot.rstrip("2")]["stance"] == "southpaw"

    def cue(self, sound: str, n: int = 0) -> float:
        """When the scene plays that sound for the nth time, so a blow is seen when it is heard."""
        return [c["at"] for c in self.scene["sounds"] if c["sound"] == sound][n]

    def cues(self, sound: str, start: float = 0.0, end: float = 1e9) -> list[float]:
        """Every time the scene plays that sound between two moments."""
        return [
            c["at"] for c in self.scene["sounds"] if c["sound"] == sound and start <= c["at"] < end
        ]

    def beat(self, beat_id: str) -> SimpleNamespace:
        found = next(b for b in self.scene["beats"] if b["beat_id"] == beat_id)
        return SimpleNamespace(
            start=found["start_sec"],
            end=found["end_sec"],
            lines=[ln["at"] for ln in found["lines"]],
        )

    def look(self, view: View) -> None:
        x = view.aim[0] + math.sin(math.radians(view.round)) * view.away
        y = view.aim[1] - math.cos(math.radians(view.round)) * view.away
        stage.look_at(self.camera, (x, y, view.up), view.aim, lens=view.lens, roll=view.roll)
        self.camera.data.shift_x = view.aside
        if self.clear_ropes:
            for ring in self.rings:
                ring.clear(self.camera.location)

    def label(self, name: str, spot: Vector) -> None:
        """Remember where a point falls in the picture, from 0 to 1 across and down, for words laid over it later."""
        bpy.context.view_layer.update()
        at = world_to_camera_view(bpy.context.scene, self.camera, spot)
        self.anchors[name] = [round(at.x, 4), round(1 - at.y, 4)]


class View(SimpleNamespace):
    """Where the camera is: degrees round the point it looks at, metres away along the ground, metres up."""


class CameraPath:
    """A smooth line through (time, View) stops. The camera never halts at one unless two in a row are the same."""

    def __init__(self, *stops: tuple[float, View]):
        self.t = [t for t, _ in stops]
        self.v = [(v.round, v.away, v.up, *v.aim, v.lens, v.roll, v.aside) for _, v in stops]

    def at(self, t: float) -> View:
        out = self.between(t)
        return view(*out[:3], tuple(out[3:6]), *out[6:])

    def between(self, t: float) -> list[float]:
        ts, vs = self.t, self.v
        t = max(ts[0], min(ts[-1], t))
        i = max(0, min(len(ts) - 2, sum(x <= t for x in ts) - 1))
        gap = ts[i + 1] - ts[i]
        k = (t - ts[i]) / gap
        out = []
        for c in range(len(vs[0])):

            def slope(j: int, c: int = c) -> float:
                if j in (0, len(ts) - 1):
                    return 0.0
                before, after = (
                    (vs[j][c] - vs[j - 1][c]) / (ts[j] - ts[j - 1]),
                    (vs[j + 1][c] - vs[j][c]) / (ts[j + 1] - ts[j]),
                )
                # Never overshoot: where it turns round, it slows to a stop first.
                return 0.0 if before * after <= 0 else 2 * before * after / (before + after)

            a, b = vs[i][c], vs[i + 1][c]
            out.append(
                (2 * k**3 - 3 * k**2 + 1) * a + (k**3 - 2 * k**2 + k) * gap * slope(i)
                + (3 * k**2 - 2 * k**3) * b + (k**3 - k**2) * gap * slope(i + 1)
            )  # fmt: skip
        return out


class Flight(CameraPath):
    """The same, for a camera that goes somewhere: each stop is (time, where it is, what it looks at, lens, roll, aside)."""

    def __init__(self, *stops: tuple):
        self.t = [s[0] for s in stops]
        self.v = [(*s[1], *s[2], *(*s[3:], *(42, 0.0, 0.0)[len(s) - 3 :])) for s in stops]

    def at(self, t: float) -> View:
        out = self.between(t)
        return seen_from(out[:3], tuple(out[3:6]), *out[6:])


def view(
    round_: float,
    away: float,
    up: float,
    aim,
    lens: float = 42,
    roll: float = 0.0,
    aside: float = 0.0,
) -> View:
    return View(round=round_, away=away, up=up, aim=tuple(aim), lens=lens, roll=roll, aside=aside)


def seen_from(spot, aim, lens: float = 42, roll: float = 0.0, aside: float = 0.0) -> View:
    """The same, for a camera that is somewhere rather than round something."""
    x, y = spot[0] - aim[0], spot[1] - aim[1]
    return view(math.degrees(math.atan2(x, -y)), math.hypot(x, y), spot[2], aim, lens, roll, aside)


def shots(scene_id: str) -> dict:
    spec = importlib.util.spec_from_file_location(
        f"shots_{scene_id}", HERE / "shots" / f"{scene_id}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.SHOTS


def main() -> None:
    plan_file, name, raw, list_file, size = sys.argv[sys.argv.index("--") + 1 :]
    plan = json.loads(Path(plan_file).read_text())
    frames = json.loads(Path(list_file).read_text())
    look_only = size == "-"
    shot = shots(plan["scene"]["scene_id"])[name](plan, 1.0 if look_only else float(size))
    words, prints = {}, {}
    for n, frame in enumerate(frames):
        stage.wipe()
        shot.world.anchors = {}
        shot.frame(shot.cover_at if plan.get("cover") else frame / plan["scene"]["fps"])
        if plan.get("cover"):
            shot.world.look(shot.cover)
        if shot.world.anchors:
            words[frame] = shot.world.anchors
        prints[frame] = fingerprint()
        if not look_only:
            stage.shoot_frame(raw, n)
    (Path(raw).parent / "anchors.json").write_text(json.dumps(words))
    (Path(raw).parent / "prints.json").write_text(json.dumps(prints))
    print(f"SHOT {name}: {len(frames)} frames")


if __name__ == "__main__":
    sys.modules["shoot"] = sys.modules["__main__"]  # the shot files import this one
    main()
