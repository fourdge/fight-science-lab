"""Too Late: the one fight they had, five years of fights on a printed page, and the ring they never shared.

The page is a map. Five and a half metres to the right is a year. One man's fights run along the near side, the other's
along the far side, and the ring-sized square between them is where both should have been. Every fight on it, and its
result, comes from the timeline in the scene file. The page is filmed as print, then folds up into a real ring.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import replace
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import arena
import bmesh
import bpy
import moves
import numpy as np
import stage
from exchange import LEFT, RIGHT, Exchange, apart_cm, on_twos, put
from mathutils import Matrix, Vector
from moves import Key, Track, go, southpaw
from scales import stand
from shoot import CameraPath, Flight, World, view
from sky import Miniature

HOME = Vector((0, 0, 0))
YEAR = 5.5  # metres of page to a year
ROW = {"a": -5.6, "b": 5.6}  # whose fights run where
PAGE = -0.008  # the page lies just under the canvas, so the square is part of it until it isn't
SERIF = Path("/System/Library/Fonts/Supplemental/Georgia.ttf")
PRINT = -1  # what ink.py takes for type and rules
RULES = ((0.45, 0.42), (0.75, 0.28), (1.05, 0.14), (1.35, 0.0))  # how high each rope ends, and how far outside it was printed  # fmt: skip
TO_HIS_STOOL = 8  # the page of the flip-book where the round is over, and his stool is there


class TheyMet:
    """The picture on the front page: he jabs, makes the other man miss, and lands the clean one."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        beat = w.beat("they_met")
        self.start, self.end = beat.start, beat.end
        self.wakes = w.cue("projector")  # a still picture, until then
        (self.jab,) = w.cues("punch_jab", beat.start, beat.end)
        (self.right,) = w.cues("punch_head", beat.start, beat.end)
        self.miss, self.follow = w.cues("punch_miss", beat.start, beat.end)
        self.fight = self.trade()
        self.path = CameraPath(
            (self.wakes, view(-13, 4.35, 1.42, (0.02, 0, 0.90), 37)),
            (self.right, view(4, 3.95, 1.36, (0.0, 0, 0.94), 37)),
            (self.end + 1.0, view(15, 4.10, 1.40, (-0.12, 0, 0.93), 37)),
        )
        if not w.bare:
            stage.light((-3.8, -2.8, 5.0))

    def trade(self) -> Exchange:
        m, x = moves, Exchange(self.world, self.wakes - 0.4, 0.86, ink={"a": 3, "b": 3})
        x.key("b", self.wakes + 0.6, m.SHELL, -0.74)
        x.key("a", self.wakes + 0.9, m.GUARD, 0.78, 0.02)
        x.key("a", self.jab - 0.3, m.GUARD, 0.62, 0.02)
        x.throw("b", self.jab, m.JAB, "L", -0.42, 0.0, back=m.SHELL, rest=-0.66, load=0.18, wind=m.SHELL)  # fmt: skip
        x.lands(self.jab, "b", "L", (replace(m.GUARD, bend=3, chin=-5), 0.60, 0.02))
        x.key("a", self.jab + 0.4, m.GUARD, 0.74, 0.02, "settle")
        # He comes back with his left. It goes past.
        x.key("a", self.miss - 0.5, m.GUARD, 0.66, 0.03)
        x.key("b", self.miss - 0.35, m.SHELL, -0.62)
        x.throw("a", self.miss, m.STRAIGHT, "L", 0.36, 0.06, load=0.26, after=0.42, rest=0.56)
        x.key("b", self.miss, replace(m.SLIP, hips=(-0.16, -0.05, 0.775), bend=-20, tip=-9), -0.72, -0.05, "settle")  # fmt: skip
        # And the right hand comes back over the top.
        x.key("b", self.right - 0.55, m.SHELL, -0.66)
        x.key("a", self.right - 0.4, m.GUARD, 0.58, 0.02)
        x.throw("b", self.right, m.STRAIGHT, "R", -0.36, 0.0, load=0.22, after=0.55, rest=-0.62, back=m.SHELL)  # fmt: skip
        x.lands(self.right, "b", "R", (m.CAUGHT, 0.50, 0.03))
        x.key("a", self.right + 0.35, replace(m.REELING, bend=-11, hips=(-0.12, 0, 0.77)), 0.66, 0.04, "settle")  # fmt: skip
        x.key("a", self.right + 1.1, m.GUARD, 0.74, 0.03)
        # He keeps coming. The other man isn't there.
        x.key("a", self.follow - 0.4, m.GUARD, 0.62, 0.03)
        x.key("b", self.follow - 0.3, m.SHELL, -0.70)
        x.throw("a", self.follow, m.STRAIGHT, "L", 0.30, 0.05, load=0.24, after=0.4, rest=0.46)
        x.key("b", self.follow + 0.05, m.SLIP, -0.92, -0.16, "settle")
        x.key("b", self.follow + 1.1, m.SHELL, -1.16, -0.40)
        return x.ready()

    def frame(self, t: float) -> None:
        w, now = self.world, max(t, self.wakes)
        self.fight.play(now, "", HOME, calm=0.9, rate=12.0)
        w.crowd.move(now, 0.12 + 0.5 * go(now, self.right, self.right + 0.4))
        w.look(self.path.at(now))

    def proof(self) -> dict:
        x = self.fight
        return {
            "jab_to_chin_cm": x.gap_cm(self.jab, "L", "b"),
            "right_to_chin_cm": x.gap_cm(self.right, "R", "b"),
            "left_misses_by_cm": min(x.gap_cm(self.miss, "L"), x.gap_cm(self.follow, "L")),
        }


# --- The page -----------------------------------------------------------------------------------------


def flat(quads: Iterable[tuple], strength: float, lift: float = 0.004) -> bpy.types.Object:
    """Ink printed on the page. Each quad is (left, near, right, far), in metres."""
    bm = bmesh.new()
    for x0, y0, x1, y1 in quads:
        bm.faces.new([bm.verts.new((x, y, lift)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])  # fmt: skip
    mesh = bpy.data.meshes.new("print")
    bm.to_mesh(mesh)
    bm.free()
    return printed(mesh, strength)


def printed(mesh: bpy.types.Mesh, strength: float) -> bpy.types.Object:
    obj = bpy.data.objects.new("print", mesh)
    bpy.context.scene.collection.objects.link(obj)
    ink = mesh.attributes.new("ink", "FLOAT_VECTOR", "POINT")
    ink.data.foreach_set("vector", [stage.FLOOR_KIND, PRINT, strength] * len(mesh.vertices))
    mesh.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    stage.dress([obj], 1)
    obj.visible_shadow = False
    return obj


def fade(obj: bpy.types.Object, strength: float) -> None:
    """Print that comes or goes."""
    obj.hide_render = strength < 0.02
    ink = obj.data.attributes["ink"]
    ink.data.foreach_set("vector", [stage.FLOOR_KIND, PRINT, strength] * len(obj.data.vertices))


def words(text: str, at: tuple[float, float], high: float, strength: float = 0.8, lift: float = 0.004) -> bpy.types.Object:  # fmt: skip
    """Set in type, lying on the page, to be read from the near side."""
    curve = bpy.data.curves.new("words", "FONT")
    curve.body, curve.size, curve.align_x, curve.align_y = text, high, "CENTER", "CENTER"
    if SERIF.exists():
        curve.font = bpy.data.fonts.load(str(SERIF), check_existing=True)
    obj = bpy.data.objects.new("words", curve)
    obj.location = (*at, lift)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    seen = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bpy.data.meshes.new_from_object(seen)
    mesh.transform(obj.matrix_world)
    bpy.data.objects.remove(obj)
    return printed(mesh, strength)


def square(half: float, wide: float) -> list[tuple]:
    a, b = half - wide / 2, half + wide / 2
    return [(-b, -b, b, -a), (-b, a, b, b), (-b, -a, -a, a), (a, -a, b, a)]


class ThePage:
    """One take. Along the near side, over the empty square, up, down to the night they met, and back to the square."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=True, men="a b other", team=3)
        assert w.southpaw("a") and not w.southpaw("b") and not w.southpaw("other")
        years, missed = w.beat("the_years_between"), w.beat("the_one_they_missed")
        self.start, self.turns, self.end = years.start, missed.start, missed.end
        self.lines, self.last = years.lines, missed.lines
        *self.stopped, self.down = w.cues("punch_head", self.start, self.turns)
        self.lift = w.cue("ropes")
        self.lamp = w.cues("lights", self.turns)
        self.line = plan["scene"]["timeline"]
        self.planned = date.fromisoformat(self.line["planned"])
        self.met = self.x_of(self.line["fought"])
        self.sorted()
        self.knocked_out = self.counter()
        self.entrances()
        if not w.bare:
            self.scenery()

    # --- What is printed on it ----------------------------------------------------------------------

    def x_of(self, day: str) -> float:
        return YEAR * (date.fromisoformat(day) - self.planned).days / 365.25

    def sorted(self) -> None:
        """Every fight in the timeline, where it goes on the page, and what the camera sees happen there."""
        self.fights = []
        for who in "ab":
            for bout in self.line[who]["bouts"]:
                if bout["date"] == self.line["fought"]:
                    continue  # that one belongs to both
                before = bout["date"] < self.line["planned"]
                won = bout["result"] == "win"
                self.fights.append(SimpleNamespace(
                    who=who, x=self.x_of(bout["date"]), stopped_him=won and bout["how"] == "stoppage",
                    was_stopped=not won and bout["how"] == "stoppage", before=before, won=won,
                    how=(bout["ended"] or {}).get("left_him"),
                ))  # fmt: skip
        mine = [f for f in self.fights if f.who == "a"]
        self.early = [f for f in mine if f.before and f.stopped_him]
        self.later = [f for f in mine if not f.before]
        (self.lost,) = [f for f in self.later if f.was_stopped]
        self.wins = [f for f in self.fights if f.who == "b"]
        assert len(self.early) == len(self.stopped), "one sound for each man he stopped"
        for n, f in enumerate(self.fights):
            f.at, f.turn, f.book, f.since = Vector((f.x, ROW[f.who], 0)), 0.0, "work", 0.37 * n
        for n, (f, hit) in enumerate(zip(self.early, self.stopped, strict=True)):
            # Two of them end up lying down, so those are turned out of the way of the men beside them.
            f.book, f.since, f.turn = f.how, hit - 0.5, (-20, 10, 24, -12)[n]
        self.path = self.camera()
        for n, f in enumerate(self.wins):
            f.book, f.since = "wins", self.passes(f.x, 0.14 * n)
        self.raised = self.passes(self.met - 1.6, 0.0)

    def passes(self, x: float, wait: float) -> float:
        """When the camera, going along the far side, draws level with that spot. `wait` spreads out those it starts beside."""
        t = self.lines[3] + 0.3 + wait
        while self.path.between(t)[0] < x - 3.0 and t < self.turns:
            t += 1 / 30
        return t

    # --- The fights -----------------------------------------------------------------------------------

    def _pair(self, **how) -> Exchange:
        x = Exchange(self.world, 0.0, 0.56, men={"a": "a", "b": "other"}, ink={"a": 3, "b": 3}, **how)  # fmt: skip
        x.keys["a"], x.keys["b"] = [], []
        return x

    def work(self) -> Exchange:
        """Nothing settled: his glove meets a glove. The last page runs into the first."""
        x, m = self._pair(), moves
        for t in (0.0, 1.4):
            x.key("a", t, m.GUARD, 0.56)
            x.key("b", t, m.COVER, -0.52)
        x.throw("a", 0.7, m.STRAIGHT, "L", 0.42, 0.03, load=0.24, after=0.30, rest=0.55)
        x.blocked(0.7, "a", "L", (replace(m.COVER, bend=20, hips=(-0.07, 0, 0.755)), -0.53, 0.0), "glove.R")  # fmt: skip
        return x.ready()

    def drops(self, how: str) -> Exchange:
        """One clean shot half a second in, and then what each account says happened to the man it hit."""
        x, m = self._pair(), moves
        down = how in ("face_down", "flat_out")  # both of those were left hands
        blow, glove = (m.STRAIGHT, "L") if down else (m.HOOK, "R")
        x.key("a", 0.0, m.GUARD, 0.56)
        x.key("b", 0.0, m.COVER, -0.52)
        x.key("b", 0.4, m.OPENED, -0.50)
        x.throw("a", 0.5, blow, glove, 0.34, 0.04, load=0.26, after=0.5 if down else 0.3, rest=0.92 if down else 0.50)  # fmt: skip
        x.lands(0.5, "a", glove, (m.CAUGHT, -0.50, 0.0))
        if how == "face_down":
            x.key("b", 0.72, m.SHAKEN, -0.53, 0, "settle")
            x.key("b", 0.96, replace(m.BUCKLED, bend=44, hips=(-0.02, 0, 0.54)), -0.52, 0)
            x.key("b", 1.24, m.FACE_DOWN, -0.40, -0.04, "snap")
        elif how == "flat_out":
            x.key("b", 0.68, m.REELING, -0.60, 0, "settle")
            x.key("b", 0.84, m.mix(m.REELING, m.FLAT_OUT, 0.55), -0.58, 0)
            x.key("b", 1.02, m.FLAT_OUT, -0.52, 0, "snap")
        elif (
            how == "on_his_stool"
        ):  # he was never down. He sat out the end of the round, and stayed there
            x.key("b", 0.70, m.SHAKEN, -0.60, 0, "settle")
            x.key("b", TO_HIS_STOOL / 10, replace(m.mix(m.COVER, m.LOST, 0.6), chin=20), -0.62)
            x.key("b", TO_HIS_STOOL / 10 + 0.45, replace(m.SEATED_BACK, chin=6), -0.66)
            x.key("b", 1.7, replace(m.SEATED, chin=26), -0.66)
        else:  # and the last one was stopped while the punches were still coming
            hides = replace(m.COVER, bend=22, hips=(-0.06, 0, 0.72))
            x.key("b", 0.72, m.SHAKEN, -0.60, 0, "settle")
            x.key("b", 0.95, hides, -0.66)
            for at, blow_, fist, on in ((1.1, m.STRAIGHT, "L", "glove.R"), (1.5, m.HOOK, "R", "glove.L")):  # fmt: skip
                x.throw("a", at, blow_, fist, 0.22, 0.03, load=0.16, after=0.18, rest=0.30)
                x.blocked(at, "a", fist, (replace(hides, tip=6 if fist == "L" else -6), -0.70, 0.0), on)  # fmt: skip
        if how == "on_his_stool":
            x.key("a", 1.7, m.WON, 0.64, 0.02)
        return x.ready()

    def arm_up(self) -> Exchange:
        """The other man's fights, the same way every time: they trade, and his arm goes up."""
        m = moves
        x = Exchange(self.world, 0.0, 0.5, men={"a": "other", "b": "b"}, ink={"a": 3, "b": 3}, both_orthodox=True)  # fmt: skip
        x.keys["a"], x.keys["b"] = [], []
        x.key("a", 0.0, m.GUARD, 0.56)
        x.key("b", 0.0, m.SHELL, -0.54)
        x.key("a", 0.5, m.LOST, 0.60, 0.05)
        x.key("b", 0.5, m.WON, -0.52, 0.02, "settle")
        return x.ready()

    def counter(self) -> Exchange:
        """He goes in behind his jab, and walks on to a right hand."""
        m, hit = moves, self.down
        x = Exchange(self.world, hit - 3.2, 0.80, men={"a": "a", "b": "other"}, ink={"a": 3, "b": 3})  # fmt: skip
        x.key("b", hit - 3.0, m.GUARD, -0.72)
        x.key("a", hit - 2.2, m.GUARD, 0.62, 0.02)
        x.key("a", hit - 1.5, m.GUARD, 0.84, 0.02)
        x.key("b", hit - 1.4, m.GUARD, -0.76)
        x.key("a", hit - 0.7, m.GUARD, 0.78, 0.02)
        x.key("b", hit - 0.5, m.GUARD, -0.66)
        x.key("a", hit - 0.16, m.JAB, 0.50, 0.10, "snap")
        x.throw("b", hit, m.STRAIGHT, "R", -0.36, 0.0, load=0.30, after=0.7, rest=-0.62)
        x.lands(hit, "b", "R", (replace(m.CAUGHT, bend=8, chin=-24), 0.40, 0.08))
        x.key("a", hit + 0.22, replace(m.BUCKLED, bend=30, hips=(0.02, 0, 0.56)), 0.36, 0.06, "settle")  # fmt: skip
        x.key("a", hit + 0.62, m.FACE_DOWN, 0.52, 0.04, "snap")
        x.key("b", hit + 1.6, m.GUARD, -1.05, 0.25)
        return x.ready()

    def together(self) -> tuple:
        """The night they met, once it was over."""
        lost = put(replace(moves.LOST, chin=14), 0.52, 0.05, RIGHT)
        return southpaw(lost), put(moves.WON, -0.50, 0.0, LEFT)

    # --- Both men turn up -----------------------------------------------------------------------------

    def entrances(self) -> None:
        """From their corners to the middle, each with a man from his team behind him, and a referee between them."""
        go_ = self.last[2] + 0.1
        self.walks = {
            "a": SimpleNamespace(goes=go_, pace=1.02, start=(2.45, 2.45), end=(0.50, 0.02), then=RIGHT),
            "b": SimpleNamespace(goes=go_, pace=1.02, start=(-2.45, -2.45), end=(-0.48, 0.0), then=LEFT),
            0: SimpleNamespace(goes=go_ + 0.9, pace=1.0, start=(1.68, 2.66), end=(1.22, 0.30), then=-82),
            1: SimpleNamespace(goes=go_ + 0.9, pace=1.0, start=(-2.72, -1.62), end=(-1.13, 0.24), then=82),
            2: SimpleNamespace(goes=self.last[3] + 1.9, pace=1.0, start=(0.05, 2.45), end=(0.02, 0.62), then=0),
        }  # fmt: skip
        ready = self.end - 2.6
        for who, walk in self.walks.items():
            far = math.dist(walk.start, walk.end)
            walk.there = walk.goes + far / walk.pace
            stopped = moves.walk(walk.start, walk.end, far)
            stands = replace(stopped, facing=walk.then)
            keys = [Key(walk.there, stopped), Key(walk.there + 0.7, stands)]
            if who in ("a", "b"):
                stance = southpaw(moves.GUARD) if who == "a" else moves.GUARD
                x = 0.66 if who == "a" else -0.64
                keys += [Key(ready, stands), Key(ready + 0.8, put(stance, x, 0.02, walk.then))]
            elif who == 2:
                keys += [Key(walk.there + 1.2, replace(stands, left=(0.34, 0.36, 1.12), right=(0.34, -0.36, 1.12), chin=8))]  # fmt: skip
            else:  # a hand on his man's shoulder
                side = "left" if who == 0 else "right"
                hand = {side: (0.52, 0.06 if who == 0 else -0.06, 1.36), f"{side}_elbow": (-0.2, 0.6 if who == 0 else -0.6, -1)}  # fmt: skip
                keys += [Key(walk.there + 1.0, replace(stands, **hand))]
            walk.track = Track(keys, self._joints(who).rig.scale[0])

    def _joints(self, who):
        """The man, or the member of the team. When only poses matter there is no team, so one of the men stands in."""
        w = self.world
        if isinstance(who, str):
            return w.men[who]
        return w.team[who] if len(w.team) > who else w.men["other"]

    def walks_in(self, who, t: float, now: float) -> dict[str, Vector]:
        walk = self.walks[who]
        gone = walk.pace * max(0.0, now - walk.goes)
        pose = walk.track.at(now) if now >= walk.there else moves.walk(walk.start, walk.end, gone)
        much = 0.35 + 0.65 * go(t, self.end - 2.2, self.end - 1.4) * isinstance(who, str)
        phase = {"a": 0.0, "b": 1.3, 0: 2.1, 1: 0.7, 2: 3.0}[who]
        return self._joints(who).apply(moves.alive(pose, now, much, phase))

    # --- Where the camera goes --------------------------------------------------------------------------

    def camera(self) -> Flight:
        s, (first, after, once, other) = self.start, self.lines
        down, out, met = self.lost.x, self.turns, self.met
        saw, missed, here, best = self.last
        near, far = ROW["a"], ROW["b"]
        left, right = self.early[0].x, self.early[-1].x
        return Flight(
            (s, (0, -0.25, 6.3), (0, 0, 0), 42),  # nothing but blank paper
            (first - 0.2, (-0.6, -9.4, 9.4), (-0.9, -1.9, 0), 33),
            (self.stopped[0] - 0.1, (left + 0.9, near - 7.4, 2.5), (left + 1.5, near, 0.95), 34),
            (self.stopped[-1] + 0.1, (right - 1.6, near - 7.0, 2.3), (right - 0.9, near, 0.95), 34),
            (after + 0.2, (0.6, near - 8.4, 3.6), (1.4, near + 1.2, 0.6), 32),
            (once - 0.2, (down - 4.5, near - 7.6, 2.8), (down - 2.6, near, 0.8), 33),
            (self.down - 0.1, (down - 0.7, near - 5.0, 1.55), (down, near, 1.0), 34),
            (self.down + 1.0, (down + 0.2, near - 4.7, 1.35), (down + 0.1, near, 0.62), 34),
            (self.down + 1.35, (down - 3.2, near - 2.6, 4.4), (down - 4.0, 2.0, 0.8), 33),
            (other + 0.25, (4.4, far - 9.6, 2.9), (5.2, far, 1.0), 33),
            (out - 0.1, (met - 3.6, far - 10.2, 2.4), (met - 2.4, 1.6, 1.0), 33),
            (saw + 0.8, (met - 1.6, -5.6, 1.9), (met - 0.1, 0, 0.78), 34),
            (saw + 1.9, (met - 2.1, -5.2, 1.8), (met - 0.3, 0, 0.78), 34),
            (missed - 0.7, (10.5, -9.5, 4.6), (4.0, 0, 0.3), 30),
            (missed + 0.3, (-0.6, -11.2, 7.0), (0, 0.3, 0), 32),
            (self.lamp[0], (-1.0, -10.2, 6.5), (0, 0.3, 0.3), 32),
            (here + 0.2, (-0.6, -7.6, 4.2), (0, 0.3, 0.7), 30),
            (here + 2.2, (-0.7, -2.72, 1.9), (0, 0.4, 1.05), 24),
            (best + 1.8, (-0.8, -2.55, 1.15), (0, 0.2, 1.18), 24),
            (self.end - 1.6, (0.15, -2.70, 0.50), (0.02, 0, 1.24), 23),
            (self.end + 0.4, (0.35, -2.62, 0.42), (0.02, 0, 1.28), 23),
        )  # fmt: skip

    # --- Building it ------------------------------------------------------------------------------------

    def scenery(self) -> None:
        w = self.world
        stage.light((-3.4, -3.0, 6.4), 3.2, 0.30)
        self.page = stage.floor(130)
        self.page.location = (8, 0, PAGE)
        self.printing()
        self.sit_down()
        named = {o.name: o for o in w.rings[0].parts}
        self.skirt = named["skirt"]
        self.rising = [o for name, o in named.items() if name.startswith(("posts", "pad"))]
        self.ropes = [self._rope() for _ in RULES]
        before = set(bpy.data.objects)
        arena.lights()
        self.truss = [o for o in bpy.data.objects if o not in before]
        self.books = self.baking()
        a, b = self.together()
        self.pages = {"met_a": self.small["a"].page(a), "met_b": self.small["b"].page(b)}
        for f in self.fights:
            theirs = (9, 6) if f.who == "b" else (2, 9)  # whose colours they wear
            f.pieces = [self._small(m, tens, f.at, f.turn) for m, tens in zip(self.books["work"][0], theirs, strict=True)]  # fmt: skip
            if f.how == "on_his_stool":
                arena.stool(HOME, LEFT)
                self.stool = bpy.data.objects["stool"]
                turn = Matrix.Rotation(math.radians(f.turn), 3, "Z")
                self.stool.location = f.at + turn @ Vector((-0.70, 0, 0))
                self.stool.rotation_euler.z = math.radians(f.turn)
        self.both = [self._small(self.books["met"][k], tens, Vector((self.met, 0, 0)), 0.0) for k, tens in ((0, 2), (1, 6))]  # fmt: skip
        self.fallen = self.small["a"].page(self.knocked_out.tracks["a"].at(self.down + 2)), self.small["other"].page(self.knocked_out.tracks["b"].at(self.down + 2))  # fmt: skip

    def sit_down(self) -> None:
        """Seen from above, the crowd's coats would hang in the air like posts. Cut them off at the seat."""
        crowd = self.world.crowd
        lowest = np.full(crowd.who.max() + 1, 1e9, np.float32)
        np.minimum.at(lowest, crowd.who, crowd.rest[:, 2])
        crowd.rest[:, 2] = np.maximum(crowd.rest[:, 2], lowest[crowd.who] + 0.92)

    @staticmethod
    def _small(mesh, tens: int, at: Vector, turn: float) -> bpy.types.Object:
        obj = stand(mesh, tens, at)
        obj.rotation_euler.z, obj.visible_shadow = math.radians(turn), True
        return obj

    def baking(self) -> dict[str, list[tuple]]:
        w, m = self.world, moves
        self.small = {
            "a": Miniature(w.men["a"], put(southpaw(m.GUARD), 0, 0, RIGHT), 6000),
            "b": Miniature(w.men["b"], put(m.GUARD, 0, 0, LEFT), 6000),
            "other": Miniature(w.men["other"], put(m.GUARD, 0, 0, LEFT), 6000),
        }
        books, ends = {}, [(f.how, self.drops(f.how), 18) for f in self.early]
        for name, x, pages in (("work", self.work(), 14), *ends, ("wins", self.arm_up(), 6)):
            books[name] = [
                tuple(self.small[x.men[who]].page(x.tracks[who].at(k / 10)) for who in "ab")
                for k in range(pages)
            ]
        books["met"] = (
            self.small["a"].page(put(southpaw(m.GUARD), 0.62, 0, RIGHT)),
            self.small["b"].page(put(m.SHELL, -0.56, 0, LEFT)),
        )
        return books

    def printing(self) -> None:
        """Rules, years and columns of print. What is outside the square goes down with the page."""
        first = min(f.x for f in self.fights) - 1.6
        lines = []
        for who, y in ROW.items():
            mine = [f.x for f in self.fights if f.who == who]
            lines.append((min(mine) - 0.9, y - 0.03, max(mine), y + 0.03))
        outside = [flat(lines, 0.62)]
        for who in "ab":  # both lines end at the same place
            last = max(f.x for f in self.fights if f.who == who)
            outside.append(self._join((last, ROW[who]), (self.met, 0)))
        ticks, begins, ends = [], self.line["from_year"], date.fromisoformat(self.line["fought"]).year  # fmt: skip
        for year in range(begins, ends + 1):
            x = self.x_of(f"{year}-01-01")
            for y0, y1 in ((-6.8, -3.7), (3.7, 7.7)) if abs(x) < 3.7 else ((-6.8, 7.7),):
                ticks.append((x - 0.012, y0, x + 0.012, y1))
            outside.append(words(str(year), (x, -7.45), 0.95, 0.72))
        outside.append(flat(ticks, 0.34))
        columns = []
        for k in range(9):  # nobody can read it, and nothing is claimed in it
            x = first + k * 5.2
            for row in range(26):
                y = 9.6 + 0.62 * row
                long = 4.5 * (0.42 if (row * 7 + k * 5) % 12 == 0 else 0.90 + 0.1 * ((row * 5 + k * 3) % 7) / 7)  # fmt: skip
                columns.append((x, y, x + long, y + 0.20))
        outside.append(flat(columns, 0.26))
        outside.append(words(self._day(self.line["fought"]), (self.met - 0.1, -1.45), 0.56, 0.85))
        for obj in outside:
            obj.parent = self.page
            obj.location = -Vector((self.page.location.x, 0, 0))
        self.rules = [flat(square(arena.ROPES + off, 0.085 - 0.05 * off), 0.8, 0.003) for _, off in RULES]  # fmt: skip
        self.day = words(self._day(self.line["planned"]), (0, -2.35), 0.66, 0.85, 0.003)

    @staticmethod
    def _day(day: str) -> str:
        d = date.fromisoformat(day)
        return f"{d:%B} {d.day}, {d.year}"

    @staticmethod
    def _join(a: tuple, b: tuple) -> bpy.types.Object:
        p, q = Vector((*a, 0.004)), Vector((*b, 0.004))
        side = (q - p).cross(Vector((0, 0, 1))).normalized() * 0.03
        mesh = bpy.data.meshes.new("print")
        mesh.from_pydata([p - side, q - side, q + side, p + side], [], [(0, 1, 2, 3)])
        return printed(mesh, 0.62)

    @staticmethod
    def _rope() -> bpy.types.Object:
        """All four sides of one rope, with a little sag."""
        bm, r = bmesh.new(), arena.ROPES
        corner = [Vector((-r, -r, 0)), Vector((r, -r, 0)), Vector((r, r, 0)), Vector((-r, r, 0))]
        for a, b in zip(corner, corner[1:] + corner[:1], strict=True):
            sag = [a.lerp(b, k / 14) - Vector((0, 0, 0.035 * math.sin(math.pi * k / 14))) for k in range(15)]  # fmt: skip
            arena._tube(bm, sag, 0.019)
        return arena._object("rope_all_round", bm, arena.ROPE, arena.WHITE)

    # --- One frame ----------------------------------------------------------------------------------------

    def frame(self, t: float) -> None:
        w, now = self.world, on_twos(t, self.down)
        folded = t >= self.turns
        up = go(t, self.lift - 0.05, self.lift + 1.25)
        self.page.location.z = PAGE + (arena.GROUND - PAGE) * go(t, self.lift + 0.25, self.lift + 1.5)  # fmt: skip
        self.skirt.hide_render = up < 0.02
        for obj in self.rising:
            obj.scale.z, obj.hide_render = max(up, 0.01), up < 0.02
        for rope, rule, (high, off) in zip(self.ropes, self.rules, RULES, strict=True):
            wide = 1 + off / arena.ROPES * (1 - up)
            # Never flattened. Seen from this high, a flat rope is too thin to draw, and it flickers.
            rope.scale = (wide, wide, 1)
            rope.location.z, rope.hide_render = 0.055 * (1 - up) + high * up + 0.012, up < 0.02
            fade(rule, 0.8 * (1 - go(t, self.lift, self.lift + 0.35)))
        fade(self.day, 0.85 * (1 - go(t, self.lift - 0.7, self.lift - 0.1)))
        self.crowd_comes(t, now)
        for obj in self.truss:
            obj.hide_render = t < self.lamp[0]
        self.small_fights(t)
        if folded and t >= self.lamp[0]:
            self.live(t, now)
        else:
            for n in range(3):
                w.team[n].rig.location.z = -900
            self.close_ups(t, now, folded)
        w.look(self.path.at(t))
        self.labels(t)

    def crowd_comes(self, t: float, now: float) -> None:
        crowd, sits = self.world.crowd, go(t, self.lift + 0.9, self.lift + 2.3)
        crowd.obj.hide_render = sits < 0.01
        if sits >= 0.01:
            crowd.move(now, 0.12 + 0.5 * go(t, self.last[2] + 1.8, self.last[2] + 3.2))
            crowd.obj.location.z = -4.6 * (1 - sits)

    def folds(self, x: float) -> float:
        """When a small fight lies back down, as the camera goes by on its way to the square."""
        begins = self.last[1] - 2.0
        return begins + 1.7 * (self.met - x) / (self.met + 12)

    def small_fights(self, t: float) -> None:
        for f in self.fights:
            pages, since = self.books[f.book], t - f.since
            page = int(since * 10 + 1e-4)
            if f.book != "work" and since < 0:
                pages, page = self.books["work" if f.who == "a" else "wins"], math.floor(since * 10) if f.who == "a" else 0  # fmt: skip
            page = page % len(pages) if pages is self.books["work"] else min(page, len(pages) - 1)
            shown = pages[page]
            close = f is self.lost and t < self.turns  # the men themselves are there for that one
            if f is self.lost:
                shown = self.fallen
            self._lay(f.pieces, shown, t, f.x, close)
            if f.how == "on_his_stool":
                self._lay([self.stool], (self.stool.data,), t, f.x, f.book != "work" and since < 0 or page < TO_HIS_STOOL)  # fmt: skip
        over = t >= self.raised
        self._lay(self.both, (self.pages["met_a"], self.pages["met_b"]) if over else self.books["met"], t, self.met, t >= self.turns)  # fmt: skip

    def _lay(self, pieces: list, meshes: tuple, t: float, x: float, away: bool) -> None:
        flat_ = go(t, self.folds(x), self.folds(x) + 0.35)
        for obj, mesh in zip(pieces, meshes, strict=True):
            obj.data = mesh
            obj.scale.z = 1 - 0.985 * flat_
            obj.hide_render = away or flat_ > 0.99

    def close_ups(self, t: float, now: float, folded: bool) -> None:
        """The two fights the camera goes right up to are played by the men themselves."""
        w = self.world
        for man in w.men.values():
            man.rig.location.z = -900
        if not folded:
            self.knocked_out.play(t, "", self.lost.at, calm=1 - go(t, self.down, self.down + 0.6))
            w.men["b"].rig.location.z = -900
        elif t < self.last[1] - 0.6:
            for who, pose in zip("ab", self.together(), strict=True):
                w.men[who].ring = Vector((self.met, 0, 0))
                w.men[who].apply(moves.alive(pose, now, 0.4, 1.3 * (who == "b")))
            w.men["other"].rig.location.z = -900

    def live(self, t: float, now: float) -> None:
        w = self.world
        w.men["other"].rig.location.z = -900
        for who in "ab":
            w.men[who].ring = HOME
        for who in self.walks:
            self.walks_in(who, t, now)

    def labels(self, t: float) -> None:
        w = self.world
        for n, f in enumerate(self.early):
            w.label(f"stopped_{n}", f.at + Vector((-0.1, 0, 2.05)))
        w.label("knocked_out", self.lost.at + Vector((0.2, 0, 2.05)))
        w.label("met", Vector((self.met, 0, 2.20)))
        w.label("missed", Vector((0, 0, 0)))
        w.label("row_b", Vector((14.4, ROW["b"], 2.6)))

    def proof(self) -> dict:
        x = self.knocked_out
        fell = x.spots("a", self.down + 1.4)
        ends = [self.drops(f.how) for f in self.early]
        on = self.path.at(self.start)
        there = {who: self.walks[who].track.at(self.end) for who in "ab"}
        stand_ = {who: self.world.men[who].apply(there[who]) for who in "ab"}
        return {
            "stopped_before": len(self.early),
            "fights_after": len(self.later) + 1,  # and the night they met
            "stopped_after": sum(f.stopped_him for f in self.later),
            "wins_other": sum(f.won for f in self.wins) + 1,
            "stoppage_to_chin_cm": [min(e.gap_cm(0.5, "L"), e.gap_cm(0.5, "R")) for e in ends],
            "how_it_left_him": [f.how for f in self.early],
            "head_height_after_cm": [100 * e.spots("b", 1.7)["head"].z for e in ends],
            "knockout_right_to_chin_cm": x.gap_cm(self.down, "R", "b"),
            "head_height_when_down_cm": 100 * fell["head"].z,
            "starts_over_blank_paper": on.away < 0.5,
            "front_foot": {
                # Whose foot is nearer the other man, once they square up.
                "a": "R" if stand_["a"]["foot.R"].x < stand_["a"]["foot.L"].x else "L",
                "b": "R" if stand_["b"]["foot.R"].x > stand_["b"]["foot.L"].x else "L",
            },
            "apart_m": stand_["a"]["chin"].x - stand_["b"]["chin"].x,
            "trainers_legs_apart_cm": [self.walks_clear(0, "a"), self.walks_clear(1, "b")],
        }

    def walks_clear(self, trainer: int, his: str) -> float:
        """The nearest a trainer's legs come to his fighter's on the way in."""
        near, t = 999.0, self.walks[his].goes
        while t < self.end:
            self.walks_in(trainer, t, t), self.walks_in(his, t, t)
            pair = self._joints(trainer), self.world.men[his]
            near = min([near, *(apart_cm(pair[0], f"leg.{p}", pair[1], f"leg.{q}") for p in "LR" for q in "LR")])  # fmt: skip
            t += 1 / 15
        return near


SHOTS = {
    "they_met": TheyMet,
    "the_years_between": ThePage,
    "the_one_they_missed": ThePage,
}
