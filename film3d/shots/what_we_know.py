"""What We Know: the odds, two nights we imagined, how wrong we could be, and one light among a great many.

Every time comes from the scene file, and every count from the model, through the plan. Nothing here is typed in.
Slot A is the southpaw, slot B the orthodox man. The two imagined fights are in imagined.py.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import replace

import arena
import bmesh
import bpy
import highlights as hl
import moves
import numpy as np
import stage
from blows import digs, shaken
from exchange import LEFT, RIGHT, Exchange, drawn_at, on_twos, put
from imagined import FirstNight, SecondNight, moments
from mathutils import Matrix, Vector
from moves import go, southpaw
from shoot import CameraPath, Flight, World, view
from sky import CHALK, GREY, OUT, SLOT_A, SLOT_B, Field, SmallRings

HOME = Vector((0, 0, 0))
SHEET, WOOD, CLOTH = 150, 98, 118  # part numbers: pale paper, a pencil, a tablecloth


class WhoWins:
    """The referee has them both by the wrist, and nobody has been told yet."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b", team=3)
        beat = w.beat("who_wins")
        self.path = CameraPath(
            (beat.start, view(-13, 4.7, 1.32, (0, 0, 1.10), 36)),
            (beat.lines[1], view(-3, 4.1, 1.26, (0, 0, 1.13), 36)),
            (beat.end + 0.3, view(6, 3.7, 1.22, (0, 0, 1.15), 36)),
        )
        self.stand()
        if not w.bare:
            stage.light((-3.4, -2.8, 5.8), 3.2, 0.25)
            arena.lights()

    def stand(self) -> None:
        """He takes the wrist nearer to him on each side."""
        w = self.world
        self.referee = w.team[2] if len(w.team) > 2 else w.men["other"]
        here = moves.walk((0, 1), (0, 0.10), 9)
        self.holds = replace(here, facing=0, chin=2, left=(0.13, 0.275, 0.90), right=(0.13, -0.275, 0.90), left_foot=(0.02, 0.13, 0), right_foot=(-0.02, -0.13, 0))  # fmt: skip
        spots = self.referee.apply(self.holds)
        self.poses = {}
        for who, x, turn, near, hand in (
            ("a", 0.66, 9, "right", "glove.L"),
            ("b", -0.66, -9, "left", "glove.R"),
        ):
            pose = put(moves.WAITING, x, 0.0, 0)
            pose = replace(southpaw(pose) if who == "a" else pose, facing=turn)
            below = spots[hand] + Vector((0, -0.01, -0.085))  # their fists hang from his hands
            self.poses[who] = hl.reaches(w.men[who], pose, near, below)

    def frame(self, t: float) -> None:
        w, now = self.world, on_twos(t, 0.0)
        for man in w.team[:2]:
            man.rig.location.z = -900
        self.referee.apply(moves.alive(self.holds, now, 0.25, 3.0))
        for who, phase in (("a", 0.0), ("b", 1.3)):
            spots = w.men[who].apply(moves.alive(self.poses[who], now, 0.4, phase))
            w.label(f"head_{who}", spots["head"] + Vector((0, 0, 0.18)))
        w.crowd.move(now, 0.10)
        w.look(self.path.at(t))

    def proof(self) -> dict:
        his = self.referee.apply(self.holds)
        out = {}
        for who, glove, hand in (("a", "glove.R", "glove.L"), ("b", "glove.L", "glove.R")):
            fist = self.world.men[who].apply(self.poses[who])[glove]
            out[f"{who}_wrist_to_his_hand_cm"] = 100 * (fist - his[hand]).length
        return out


class DontBet(FirstNight):
    """The last thing the bell heard, held still, on paper."""

    def frame(self, t: float) -> None:
        super().frame(t)
        stage.wipe("trail")  # nothing moves here, and on paper the streaks look like torn edges

    def proof(self) -> dict:
        t = self.world.beat("dont_bet").start
        return {"held_since_the_bell": self.pieces[-1].clock.at(t)[1] is not None}


class TwoNights:
    """The same two men, twice. The first night is on the left, on the ropes. The second is out in the middle."""

    LEFT_AT, RIGHT_AT = Vector((-2.40, 1.55, 0)), Vector((0.98, 1.45, 0))

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NEW", crowd=True, men="other b other2 b2")
        assert not w.southpaw("other") and not w.southpaw("b"), "both men are orthodox"
        beat = w.beat("two_nights")
        self.start, self.end, self.lines = beat.start, beat.end, beat.lines
        self.first, self.second = self.mauled(), self.at_range()
        opens = self.misses[0] - 0.7
        self.path = Flight(
            (self.start, (-1.70, -1.60, 1.30), (-2.36, 1.55, 1.12), 36),
            (self.start + 3.2, (-2.05, -1.40, 1.32), (-2.36, 1.55, 1.12), 36),
            (opens - 0.2, (-2.20, -1.45, 1.34), (-2.30, 1.55, 1.10), 36),
            (opens + 1.2, (-0.50, -4.25, 1.70), (-0.50, 1.50, 0.56), 34),
            (self.end, (-0.50, -4.05, 1.66), (-0.50, 1.50, 0.56), 34),
        )
        if len(w.men) and not w.bare:  # it is the same man, so he wears the same colour in both
            for part in w.men["other2"].rig["parts"]:
                bpy.data.objects[part].pass_index -= 10
        if not w.bare:
            stage.light((-3.4, -2.8, 5.8), 3.2, 0.34)

    def _heard(self, sound: str, left: bool) -> list[float]:
        return [c["at"] for c in self.world.scene["sounds"] if c["sound"] == sound and self.start <= c["at"] < self.end and (c["pan"] < 0) == left]  # fmt: skip

    def _pair(self, turn: float) -> Exchange:
        x = Exchange(self.world, self.start - 1, 0.5, men={"a": "other", "b": "b"}, ink={"a": 3, "b": 3}, turn=turn, both_orthodox=True)  # fmt: skip
        x.keys = {"a": [], "b": []}
        return x

    def mauled(self) -> Exchange:
        """He leans on him, and keeps hitting whatever he can reach."""
        x, m, s = self._pair(-9), moves, self.start
        close = replace(m.GUARD, bend=22, hips=(0.08, 0, 0.755), chin=16)
        at, back = 0.29, -0.36
        x.key("a", s - 1, close, at)
        x.key("b", s - 1, hl.ON_THE_ROPES, back)
        self.scored = []
        blows = sorted([(t, "guard") for t in self._heard("punch_blocked", True)] + [(t, "ribs") for t in self._heard("punch_body", True)] + [(t, "chin") for t in self._heard("punch_head", True)])  # fmt: skip
        for t, does in blows:
            if does == "ribs":
                self.scored.append((t, digs(x, t, at - 0.02, back, load=0.22, glove="R")))
                x.key("a", t + 0.42, close, at, 0.03, "settle")
                x.key("b", t + 0.5, hl.ON_THE_ROPES, back)
            elif does == "guard":
                x.throw(
                    "a",
                    t,
                    m.BACK_HOOK,
                    "L",
                    at + 0.03,
                    0.02,
                    back=close,
                    load=0.2,
                    after=0.3,
                    rest=at,
                )
                x.blocked(
                    t, "a", "L", (replace(hl.ON_THE_ROPES, bend=9), back, 0.0), "glove.R", 0.05
                )
            else:
                x.throw(
                    "a",
                    t,
                    m.STRAIGHT,
                    "R",
                    at + 0.08,
                    0.02,
                    back=close,
                    load=0.22,
                    after=0.34,
                    rest=at,
                )
                x.lands(t, "a", "R", (hl.ROCKED, back, 0.0))
                x.key("b", t + 0.4, hl.ON_THE_ROPES, back, 0.0, "settle")
        # Nothing more is heard from them, but he goes on leaning and shoving, and the other man goes on trying to turn.
        t, way = blows[-1][0] + 0.85, 1
        while t < self.end + 0.6:
            shoves = replace(close, bend=22 + 5 * way, tip=4 * way, twist=close.twist + 9 * way)
            turns = replace(hl.ON_THE_ROPES, tip=-5 * way, look=9 * way, bend=hl.ON_THE_ROPES.bend - 3 * way)  # fmt: skip
            x.key("a", t, shoves, at - 0.04 * way, 0.03 * way)
            x.key("b", t + 0.12, turns, back - 0.03 * way, 0.03 * way)
            t, way = t + 0.58, -way
        return x.ready()

    def at_range(self) -> Exchange:
        """The same punches, and he isn't there."""
        x, m, s = self._pair(-6), moves, self.start
        self.misses = self._heard("punch_miss", False)
        x.key("a", s - 1, m.GUARD, 0.74)
        x.key("b", s - 1, m.SHELL, -0.70)
        for n, t in enumerate(self.misses):
            x.key("b", t - 0.22, m.SHELL, -0.56)
            x.throw("a", t, m.STRAIGHT, "R", 0.46, 0.0, load=0.24, after=0.40, rest=0.66)
            x.key(
                "b", t - 0.02, (hl.LEANS_BACK, m.DUCK)[n % 2], (-0.70, -0.62)[n % 2], 0.0, "settle"
            )
            x.key("b", t + 0.55, m.SHELL, -0.78)
        jab = (self.misses[0] + self.misses[1]) / 2 + 0.2
        x.throw("b", jab, m.JAB, "L", -0.62, 0.0, load=0.18, after=0.3, rest=-0.80, back=m.SHELL)
        x.key("a", jab, replace(m.GUARD, bend=6), 0.70)
        return x.ready()

    def frame(self, t: float) -> None:
        w = self.world
        now = drawn_at(t, [b[0] for x in (self.first, self.second) for b in x.blows])
        one = self.first.play(now, "", self.LEFT_AT, calm=0.9, twos=False)
        for when, ribs in self.scored:
            if 0 <= t - when < 0.5:
                stage.sweat(ribs + self.LEFT_AT, Vector((0.6, 0.4, 0.7)), 0.05 + t - when, count=26)
        two = self.second.play(now, "2", self.RIGHT_AT, calm=1.0, twos=False)
        w.crowd.move(now, 0.16)
        w.look(self.path.at(t))
        for name, spots in (("first", one), ("second", two)):
            w.label(name, (spots["a"]["head"] + spots["b"]["head"]) / 2 + Vector((0, 0, 0.30)))
            w.label(f"{name}_floor", (spots["a"]["foot.L"] + spots["b"]["foot.R"]) / 2)

    def proof(self) -> dict:
        chin = self._heard("punch_head", True)
        return {
            "first_night_right_to_chin_cm": [self.first.gap_cm(t, "R") for t in chin],
            "first_night_body_shots": len(self.scored),
            "second_night_nearest_miss_cm": min(self.second.gap_cm(t, "R") for t in self.misses),
        }


class AnotherNight:
    """A hundred fights, each on a different night for both men. Some of them end the other way."""

    SMALL = 0.50
    STEP = 9.4 * SMALL

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="a b")
        beat = w.beat("another_night")
        self.start, self.end, self.ripple = beat.start, beat.end, beat.lines[0] + 0.7
        self.turns = w.cues("tick", self.start, self.end)[0]
        usual = plan["reading"]["usual_of_100"]
        self.before = [SLOT_B] * usual["b_win"] + [GREY] * usual["draw"] + [SLOT_A] * usual["a_win"]
        order = np.random.default_rng(12).permutation(100)
        self.changed = {
            int(n): k for k, n in enumerate(order[: plan["another_night_changes_of_100"]])
        }
        front = -4.5 * self.STEP + 0.35
        self.path = CameraPath(
            (self.start, view(-14, 10.4, 3.8, (-4.2, front, 0.0), 32)),
            (self.start + 1.5, view(-4, 16.6, 11.8, (-2.1, front + 6.2, 0.0), 31)),
            (self.start + 3.6, view(0, 45.8, 63.9, (0.0, -3.5, 0.0), 30, 0, 0.13)),
            (self.end, view(0, 41.6, 66.0, (0.0, -3.2, 0.0), 30, 0, 0.13)),
        )
        if not w.bare:
            w.rings[0].show(False)
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            self.field = Field(
                SmallRings(w.men["a"], w.men["b"], moments()[:4]), self.STEP, self.SMALL
            )
            for man in w.men.values():
                man.rig.location.z = -900

    def owners(self, t: float) -> list[int]:
        out = []
        for n, whose in enumerate(self.before):
            # A new night passes over every one of them, a column at a time.
            dark = self.ripple + 0.17 * (n // 10) + 0.03 * (n % 10)
            turned = n in self.changed and t >= self.turns + 1.9 * self.changed[n] / len(
                self.changed
            )
            out.append(OUT if dark <= t < dark + 0.22 else CHALK if turned else whose)
        return out

    def frame(self, t: float) -> None:
        self.field.show(self.owners(t))
        self.world.look(self.path.at(t))
        self.world.anchors["count"] = self.field.count(CHALK)

    def proof(self) -> dict:
        seen = self.owners(self.end - 0.05)
        first = self.owners(self.start + 0.05)
        return {
            "changed": seen.count(CHALK),
            "before": [first.count(c) for c in (SLOT_A, GREY, SLOT_B)],
        }


class WrongNumbers:
    """Two hundred answers, painted on the canvas like a fan. The further right, the more of them he wins."""

    PIVOT, LONG, WIDE = Vector((0, -1.75, 0)), 3.65, 78.0

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NEW", crowd=True, men="a b")
        beat = w.beat("wrong_numbers")
        self.start, self.end, self.lines = beat.start, beat.end, beat.lines
        self.drawn = w.cues("tick", self.start, self.end)[0]
        self.each = plan["reruns"]["each"]
        self.low, self.middle, self.high = plan["reruns"]["low_middle_high"]
        self.order = np.random.default_rng(5).permutation(len(self.each))
        ranges, guess = self.lines[1], self.lines[2]
        self.path = Flight(
            (self.start, (0.0, -4.3, 2.9), (0.0, 0.9, 0.75), 30),
            (self.drawn - 0.3, (0.0, -5.2, 6.2), (0.0, 0.95, 0.10), 29),
            (ranges, (0.0, -3.9, 7.9), (0.0, 0.92, 0.0), 29),
            (guess - 0.7, (0.0, -3.6, 8.1), (0.0, 0.92, 0.0), 29),
            (guess + 1.2, (0.0, -4.7, 0.62), (0.0, 1.6, 0.86), 31),
            (self.end, (0.0, -4.2, 0.58), (0.0, 1.6, 0.90), 31),
        )
        self.poses = {
            "a": southpaw(put(moves.WAITING, 2.42, 2.42, RIGHT + 45)),
            "b": put(moves.WAITING, -2.42, 2.42, LEFT - 45),
        }
        if not w.bare:
            stage.light((-3.4, -2.8, 5.8), 3.2, 0.25)
            self.fan = [self.line(a_win, b_win) for a_win, b_win in self.each]

    def angle(self, a_win: float) -> float:
        """From straight ahead, in degrees. Half of them is the middle."""
        return self.WIDE * (2 * a_win / 100 - 1)

    def tip(self, a_win: float, long: float | None = None) -> Vector:
        turn = math.radians(self.angle(a_win))
        return self.PIVOT + (long or self.LONG) * Vector((math.sin(turn), math.cos(turn), 0))

    def line(self, a_win: float, b_win: float) -> bpy.types.Object:
        whose = 1 if a_win > b_win else 2 if b_win > a_win else 3
        obj = stage.mark(
            [self.tip(a_win, 0.35 + (self.LONG - 0.35) * k / 6) for k in range(7)],
            0.020,
            whose,
            0.85,
        )
        obj.name = "fan"  # it stays from one frame to the next
        return obj

    def arc(self, t: float) -> None:
        """Eight in ten of them end between these two marks."""
        shown = go(t, self.lines[1] + 0.2, self.lines[1] + 1.5)
        if shown < 0.03:
            return
        reach = self.LONG + 0.17
        spread = [self.low + (self.high - self.low) * shown * k / 40 for k in range(41)]
        stage.mark([self.tip(p, reach) for p in spread], 0.055, 4, 0.95, 0.006)
        for p in (self.low, self.high)[: 1 + (shown > 0.98)]:
            stage.mark(
                [self.tip(p, reach - 0.10), self.tip(p, reach), self.tip(p, reach + 0.10)],
                0.045,
                4,
                0.95,
                0.006,
            )

    def shown(self, t: float) -> int:
        """How many of the lines are there yet. One, then faster and faster."""
        return round(len(self.each) * go(t, self.drawn, self.drawn + 2.2) ** 1.6)

    def frame(self, t: float) -> None:
        w, now, up = self.world, on_twos(t, 0.0), self.shown(t)
        for k, n in enumerate(self.order):
            self.fan[n].hide_render = k >= up
        self.arc(t)
        for who, phase in (("a", 0.0), ("b", 1.3)):
            spots = w.men[who].apply(moves.alive(self.poses[who], now, 0.4, phase))
            w.label(f"head_{who}", spots["head"] + Vector((0, 0, 0.2)))
        w.crowd.move(now, 0.08)
        w.look(self.path.at(t))
        for name, p in (("none", 0), ("low", self.low), ("high", self.high), ("all", 100)):
            w.label(name, self.tip(p, self.LONG + 0.36))
        w.anchors["count"] = [up]

    def proof(self) -> dict:
        inside = sum(self.low <= a <= self.high for a, _ in self.each)
        return {
            "lines": len(self.each),
            "a_ahead": sum(a > b for a, b in self.each),
            "in_the_arc": inside,
            "all_there_by": self.shown(self.lines[1]) == len(self.each),
            "his_side": self.tip(100).x > 0 > self.tip(0).x
            and self.poses["a"].at[0] > 0 > self.poses["b"].at[0],
        }


class TheTable:
    """Three cards, and then the form we marked ourselves on. What is written on them is laid over the film later."""

    CARD, FORM = (0.300, 0.420), (0.820, 0.456)
    CARDS = ((-0.40, 0.015, 7.0), (0.005, -0.010, -3.0), (0.405, 0.020, 5.0))  # across, up, turned
    FORM_AT = Vector((2.05, 0.0, 0))

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="")
        beat, test = w.beat("the_judges"), w.beat("final_test")
        self.start, self.end = beat.start, test.end
        self.land = w.cues("page", self.start, beat.end)
        assert len(self.land) == len(self.CARDS), "one sound for each judge"
        self.stamp = w.cues("step_heavy", test.start, test.end)[0]
        x, slide = self.FORM_AT.x, test.start
        self.path = Flight(
            (self.start, (-0.08, -0.92, 1.12), (0.0, 0.075, 0), 37),
            (slide - 0.6, (0.03, -0.84, 1.14), (0.0, 0.075, 0), 37),
            (slide + 0.75, (x - 0.02, -0.55, 1.16), (x, 0.012, 0), 40),
            (self.stamp - 0.2, (x, -0.42, 1.17), (x, 0.012, 0), 40),
            (self.end, (x, -0.34, 1.15), (x, 0.012, 0), 40),
        )
        if not w.bare:
            self.build()

    def build(self) -> None:
        w = self.world
        w.rings[0].show(False)
        stage.light((-2.2, 1.6, 4.2), 3.0, 0.40)
        bm = bmesh.new()
        arena._box(bm, (1.0, 0.0, -0.03), (5.2, 1.9, 0.05))
        self._thing("table", bm, 1, stage.FLOOR_KIND)
        self.cards = [self._sheet(f"card{n}", *self.CARD, SHEET + n) for n in range(3)]
        self.form = self._sheet("form", *self.FORM, SHEET + 4)
        self.form.location = self.FORM_AT + Vector((0, 0, 0.002))
        self.form.rotation_euler.z = math.radians(-0.7)
        bm = bmesh.new()
        arena._tube(bm, [Vector((-0.085, 0, 0)), Vector((0.075, 0, 0))], 0.0042, 6)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.0042, radius2=0.0005, depth=0.018, matrix=Matrix.Translation((0.084, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))  # fmt: skip
        self.pencil = arena._object("pencil", bm, WOOD, arena.WHITE)
        self.pencil.location = self.FORM_AT + Vector((0.475, 0.02, 0.006))
        self.pencil.rotation_euler.z = math.radians(74)

    @staticmethod
    def _thing(name: str, bm: bmesh.types.BMesh, part: int, kind: float) -> bpy.types.Object:
        obj = arena._object(name, bm, part, kind)
        for face in obj.data.polygons:
            face.use_smooth = False
        return obj

    def _sheet(self, name: str, wide: float, high: float, part: int) -> bpy.types.Object:
        bm = bmesh.new()
        arena._box(bm, (0, 0, 0), (wide, high, 0.0016))
        return self._thing(name, bm, part, arena.PAINT)

    def card_at(self, n: int, t: float) -> tuple[Vector, float]:
        """It comes down flat, from over the viewer's shoulder, and slides the last few centimetres."""
        x, y, turn = self.CARDS[n]
        lands = self.land[n]
        falls, slides = go(t, lands - 0.42, lands), 1 - (1 - go(t, lands - 0.02, lands + 0.30)) ** 2
        from_ = Vector((0.10 * (n - 1), -0.05, 0))
        up = 0.55 * (1 - falls**2) + 0.002 + 0.0012 * n
        return Vector((x, y, up)) + from_ * -(1 - slides), turn + 16 * (1 - slides) * (
            1 if n % 2 else -1
        )

    def frame(self, t: float) -> None:
        w = self.world
        for n, card in enumerate(self.cards):
            spot, turn = self.card_at(n, t)
            card.location, card.rotation_euler.z = spot, math.radians(turn)
            card.hide_render = t < self.land[n] - 0.42
        shot = self.path.at(t)
        # The stamp comes down hard enough for the table to jump.
        shot.aim = tuple(Vector(shot.aim) + shaken(t, [self.stamp], 0.012))
        w.look(shot)
        for name, obj, (wide, high) in [(f"card{n}", c, self.CARD) for n, c in enumerate(self.cards)] + [("form", self.form, self.FORM)]:  # fmt: skip
            if obj.hide_render:
                continue
            bpy.context.view_layer.update()
            for k, (sx, sy) in enumerate(
                ((-1, 1), (1, 1), (1, -1), (-1, -1))
            ):  # clockwise from its top left
                w.label(
                    f"{name}_{k}", obj.matrix_world @ Vector((sx * wide / 2, sy * high / 2, 0.0008))
                )

    def proof(self) -> dict:
        return {
            "cards": len(self.CARDS),
            "down_on_the_sound": all(
                self.card_at(n, t)[0].z < 0.006 for n, t in enumerate(self.land)
            ),
            "in_the_air_before": all(
                self.card_at(n, t - 0.2)[0].z > 0.05 for n, t in enumerate(self.land)
            ),
        }


class EmptyRoom:
    """Two microphones, two chairs, and rows of seats for people to ask questions. There is nobody in it."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="")
        beat = w.beat("our_opinion")
        s, e, (_left, but, ease, his, nobody) = beat.start, beat.end, beat.lines
        self.path = Flight(
            (s, (-2.35, -5.60, 1.52), (0.10, 0.4, 0.86), 30),
            (but, (-1.35, -4.35, 1.40), (0.10, 0.4, 0.90), 31),
            (ease + 1.0, (-0.42, -2.85, 1.30), (0.06, 0.4, 0.98), 33),
            (his, (-0.62, -1.95, 1.26), (-0.52, 0.4, 1.02), 36),
            (nobody, (-0.80, -1.28, 1.24), (-0.76, 0.4, 1.02), 40),
            (e + 0.2, (-0.82, -1.12, 1.24), (-0.76, 0.4, 1.02), 40),
        )
        if not w.bare:
            self.build()

    def build(self) -> None:
        self.world.rings[0].show(False)
        stage.light((-3.0, -3.4, 5.2), 3.1, 0.42)
        stage.floor(26)
        bm = bmesh.new()
        arena._box(bm, (0, 0, 0.755), (3.5, 0.72, 0.03))
        arena._object("table_top", bm, 141, arena.WHITE)
        self._cloth()
        bm = bmesh.new()  # the wall behind them, in panels
        arena._box(bm, (0, 1.55, 1.35), (8.7, 0.05, 2.90))
        TheTable._thing("wall", bm, 45, arena.WHITE)
        bm = bmesh.new()
        for k in range(-3, 5):
            arena._tube(bm, [Vector((1.24 * (k - 0.5), 1.50, z)) for z in (0.0, 2.80)], 0.028, 10)
        for z in (0.05, 2.80):
            arena._tube(bm, [Vector((x, 1.50, z)) for x in (-4.35, 4.35)], 0.045, 10)
        arena._object("battens", bm, arena.POST, arena.WHITE)
        for x in (-0.78, 0.78):
            self._microphone(Vector((x, -0.02, 0.77)))
        # One is pushed in. The other is pushed back and turned away, as if somebody got up.
        self._chair(Vector((0.80, 0.62, 0)), 0, 121)
        self._chair(Vector((-0.92, 0.94, 0)), 38, 122)
        for row in range(3):
            for k in range(-4, 5):
                if k == 0:
                    continue  # the gap the camera comes down
                nudge = 7 * math.sin(5.1 * k + 2.3 * row)
                self._chair(
                    Vector((0.66 * k + 0.12 * (k > 0) - 0.06, -2.55 - 1.05 * row, 0)),
                    180 + nudge,
                    120 + (k + row) % 2,
                )

    @staticmethod
    def _cloth() -> None:
        """It hangs in folds to the floor."""
        bm = bmesh.new()
        path = [(-1.76, 0.36), (-1.76, -0.37), (1.76, -0.37), (1.76, 0.36)]
        spots = []
        for (x0, y0), (x1, y1) in itertools.pairwise(path):
            many = max(2, round(math.dist((x0, y0), (x1, y1)) / 0.02))
            spots += [(x0 + (x1 - x0) * k / many, y0 + (y1 - y0) * k / many) for k in range(many)]
        rows = []
        for z in np.linspace(0.77, 0.02, 9):
            loose = (0.77 - z) / 0.75
            rows.append([
                bm.verts.new((x * (1 + 0.012 * loose), y * (1 + 0.05 * loose) - 0.018 * loose * math.sin(31 * (x + y) + math.sin(7 * x)), z))
                for x, y in spots
            ])  # fmt: skip
        for a, b in itertools.pairwise(rows):
            for k in range(len(spots) - 1):
                bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        arena._object("cloth", bm, CLOTH, arena.WHITE, 0.1)

    @staticmethod
    def _microphone(at: Vector) -> None:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.072, radius2=0.066, depth=0.024, matrix=Matrix.Translation(at + Vector((0, 0, 0.012))))  # fmt: skip
        neck = [at + Vector((0, 0.19 * (k / 16) ** 2.2, 0.02 + 0.33 * k / 16)) for k in range(17)]
        arena._tube(bm, neck, 0.0075, 10)
        arena._object("stand", bm, 147, arena.PAINT, 0.2)
        bm = bmesh.new()
        along = (neck[-1] - neck[-2]).normalized()
        turn = along.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.036, matrix=Matrix.Translation(neck[-1] + along * 0.045) @ turn @ Matrix.Diagonal((1, 1, 1.5, 1)))  # fmt: skip
        arena._object("microphone", bm, 146, arena.PAINT, 0.4)

    @staticmethod
    def _chair(at: Vector, facing: float, part: int) -> None:
        """A folding chair. 0 looks towards the usual camera."""
        bm = bmesh.new()
        place = Matrix.Translation(at) @ Matrix.Rotation(math.radians(facing), 4, "Z")
        for middle, size in (
            ((0, 0, 0.46), (0.42, 0.40, 0.03)),
            ((0, 0.205, 0.80), (0.42, 0.022, 0.26)),
        ):
            bmesh.ops.create_cube(
                bm,
                size=1.0,
                matrix=place @ Matrix.Translation(middle) @ Matrix.Diagonal((*size, 1)),
            )
        for x in (-0.205, 0.205):
            for a, b in (((x, 0.215, 0.93), (x, -0.19, 0.0)), ((x, -0.17, 0.46), (x, 0.24, 0.0))):
                arena._tube(bm, [place @ Vector(a), place @ Vector(b)], 0.011, 8)
        TheTable._thing("chair", bm, part, arena.WHITE)

    def frame(self, t: float) -> None:
        self.world.look(self.path.at(t))

    def proof(self) -> dict:
        return {"men": 0}


class Suppose:
    """The same hundred fights twice: as we ran them, and with one of the two men having a bad night."""

    SMALL = 0.25
    STEP, APART = 9.4 * SMALL, 18.0

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="a b")
        beat = w.beat("suppose")
        self.start, self.end = beat.start, beat.end
        self.turns = w.cues("tick", self.start, self.end)[0]
        self.usual, self.head = plan["reading"]["usual_of_100"], plan["in_his_head_of_100"]
        dive = w.cues("time_starts", self.turns, self.end)[0]
        right = (self.APART, 0.0, 0.0)
        self.path = CameraPath(
            (self.start, view(-3, 25.0, 64.0, (0.0, 3.4, 0.0), 30)),
            (dive - 0.1, view(0, 21.0, 62.5, (0.0, 3.4, 0.0), 30)),
            (self.end + 0.1, view(4, 5.0, 7.0, right, 32)),
        )
        if not w.bare:
            w.rings[0].show(False)
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            small = SmallRings(w.men["a"], w.men["b"], moments()[:4])
            self.fields = [
                Field(small, self.STEP, self.SMALL, Vector((x, 0, 0)))
                for x in (-self.APART, self.APART)
            ]
            for man in w.men.values():
                man.rig.location.z = -900

    @staticmethod
    def owners(b_win: int, draw: int) -> list[int]:
        return [SLOT_B if n < b_win else GREY if n < b_win + draw else SLOT_A for n in range(100)]

    def his(self, t: float) -> list[int]:
        k = go(t, self.turns, self.turns + 1.7)
        b_win, draw = (
            round(self.usual[who] + (self.head[who] - self.usual[who]) * k)
            for who in ("b_win", "draw")
        )
        return self.owners(b_win, draw)

    def frame(self, t: float) -> None:
        w = self.world
        self.fields[0].show(self.owners(self.usual["b_win"], self.usual["draw"]))
        self.fields[1].show(self.his(t))
        w.look(self.path.at(t))
        half = 5 * self.STEP
        for name, x in (("usual", -self.APART), ("head", self.APART)):
            w.label(f"{name}_top", Vector((x - half, half + 1.0, 0)))
            w.label(f"{name}_low", Vector((x + half, -half, 0)))
        w.anchors["count"] = self.fields[1].count(SLOT_A, GREY, SLOT_B)

    def proof(self) -> dict:
        end, start = self.his(self.end - 0.1), self.his(self.start)
        return {
            name: [seen.count(c) for c in (SLOT_A, GREY, SLOT_B)]
            for name, seen in (("before", start), ("then", end))
        }


SHOTS = {
    "who_wins": WhoWins,
    "first_night": FirstNight,
    "dont_bet": DontBet,
    "two_nights": TwoNights,
    "another_night": AnotherNight,
    "wrong_numbers": WrongNumbers,
    "the_judges": TheTable,
    "our_opinion": EmptyRoom,
    "suppose": Suppose,
    "second_night": SecondNight,
}
