"""The Mirror: why their front feet meet, what the winner of that patch of floor gets, and how little it usually decides.

Slot A is the southpaw, slot B the orthodox man. Every time comes from the scene file, and every step and blow from its sounds.
"""

from __future__ import annotations

import math
from dataclasses import replace

import arena
import moves
import numpy as np
import scales
import stage
from exchange import Exchange, on_twos, put
from mathutils import Vector
from moves import clip, go, southpaw
from shoot import CameraPath, World, seen_from, view
from sky import small_man

HOME = Vector((0, 0, 0))
PATCH = Vector(
    (0.0, 0.34, 0.0)
)  # the floor outside both front feet: whoever gets there first is outside
TAKEN = 0.24  # how big it is
STUNG = replace(
    moves.CAUGHT, bend=-5, chin=-12, hips=(-0.03, 0, 0.815)
)  # it lands, but it is only round one


class FrontFeet:
    """One take: from the lights down to the canvas, and everything that happens between their front feet."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        assert w.southpaw("a") and not w.southpaw("b"), (
            "this scene is written for a southpaw in slot A"
        )
        mirror, prize = w.beat("the_mirror"), w.beat("the_prize")
        self.usual, self.other_way, self.same = mirror.lines
        self.end = prize.end
        steps = w.cues("step_heavy", 0, self.end)
        self.bumps, (self.a_out, self.b_out) = steps[:-2], steps[-2:]
        self.a_hit, self.b_hit = w.cues("punch_head", 0, self.end)
        self.feet = self.footwork()
        self.path = self.camera()
        if not w.bare:
            stage.light((-3.4, -3.0, 5.6))
            arena.lights()

    def footwork(self) -> Exchange:
        x, m = Exchange(self.world, 0.0, gap=0.92), moves
        x.key("a", 2.8, m.GUARD, 0.66)
        x.key("b", 2.8, m.SHELL, -0.60)
        for n, t in enumerate(
            self.bumps
        ):  # both step in, and neither can put his foot down where he wants it
            side = 0.02 * (-1) ** n
            x.key("a", t - 0.55, m.GUARD, 0.64, side)
            x.key("b", t - 0.45, m.SHELL, -0.60, -side)
            x.key("a", t, m.GUARD, 0.51, 0.01, "settle")
            x.key("b", t + 0.01, replace(m.SHELL, hips=(0.0, 0, 0.80)), -0.47, 0.0, "settle")
            x.key("a", t + 0.75, m.GUARD, 0.66, side)
            x.key("b", t + 0.80, m.SHELL, -0.62, -side)
        # He gets outside, and the left hand has a clear road.
        out, hit = self.a_out, self.a_hit
        x.key("a", out - 0.55, m.GUARD, 0.62)
        x.key("a", out, m.COCKED, 0.37, 0.18, "settle")
        x.key("b", out - 0.3, m.SHELL, -0.56)
        x.key("b", hit - 0.10, m.OPENED, -0.53)
        x.throw("a", hit, m.STRAIGHT, "L", 0.29, 0.15, load=0.24, after=0.6, rest=0.60)
        x.lands(hit, "a", "L", (STUNG, -0.53, 0.0))
        x.key("b", hit + 0.8, m.SHELL, -0.64)
        # Both go for it again. He gets there second.
        out, hit = self.b_out, self.b_hit
        x.key("a", out - 0.55, m.GUARD, 0.62)
        x.key("b", out - 0.55, m.SHELL, -0.60)
        x.key("b", out, m.COCKED, -0.37, 0.18, "settle")
        x.key("a", out + 0.12, m.GUARD, 0.53, -0.05, "settle")
        x.key("a", hit - 0.10, m.GUARD, 0.53, -0.04)
        x.throw(
            "b", hit, m.STRAIGHT, "R", -0.29, 0.15, load=0.24, after=0.6, rest=-0.56, back=m.SHELL
        )
        x.lands(hit, "b", "R", (STUNG, 0.52, 0.0))
        x.key("a", hit + 0.8, m.GUARD, 0.66)
        return x.ready()

    def camera(self) -> CameraPath:
        down, low = 3.3, 0.15
        a_out, a_hit, b_out, b_hit = self.a_out, self.a_hit, self.b_out, self.b_hit
        return CameraPath(
            # From beside the lamps, a swoop down over the ropes, and in between the two of them.
            (0.0, view(-58, 6.2, 7.9, (0.3, 0.3, 0.2), 27, -8)),
            (1.1, view(-44, 4.0, 4.9, (0, 0, 0.35), 27, -4)),
            (2.2, view(-20, 2.2, 1.35, (0, 0.05, 0.30), 27)),
            (down, view(2, 1.42, low, (0, 0.10, 0.17), 27)),
            (self.usual - 0.2, view(5, 1.36, low, (0.0, 0.10, 0.17), 27)),
            # His front foot is his left. The other man's is his right.
            (self.usual + 1.1, view(24, 1.00, 0.20, (-0.24, 0.08, 0.14), 29)),
            (self.other_way - 0.2, view(18, 1.00, 0.20, (-0.22, 0.08, 0.14), 29)),
            (self.other_way + 1.3, view(-24, 1.00, 0.20, (0.30, 0.10, 0.14), 29)),
            (self.same - 0.3, view(-18, 1.02, 0.22, (0.26, 0.10, 0.14), 29)),
            (self.same + 1.4, view(2, 1.30, 0.66, (0.0, 0.24, 0.05), 28)),
            (a_out - 0.7, view(8, 1.26, 0.64, (0.0, 0.24, 0.06), 28)),
            (a_out + 0.5, view(20, 1.24, 0.60, (0.0, 0.24, 0.08), 27)),
            # Up the clear road, from the floor.
            (a_hit - 1.45, view(-12, 2.05, 0.17, (0.0, 0.06, 0.94), 21)),
            (a_hit + 0.5, view(-20, 2.00, 0.16, (-0.08, 0.05, 1.00), 21)),
            (b_out - 0.7, view(-10, 1.28, 0.62, (0.0, 0.24, 0.06), 28)),
            (b_out + 0.5, view(-20, 1.24, 0.60, (0.0, 0.24, 0.08), 27)),
            (b_hit - 0.85, view(13, 2.05, 0.17, (0.0, 0.06, 0.94), 21)),
            (self.end, view(22, 2.00, 0.16, (0.08, 0.05, 1.00), 21)),
        )

    def frame(self, t: float) -> None:
        w = self.world
        spots = self.feet.play(t, "", HOME, calm=0.75)
        self.floor(t, spots)
        cheer = max(
            go(t, h, h + 0.4) * (1 - go(t, h + 1.0, h + 2.4)) for h in (self.a_hit, self.b_hit)
        )
        w.crowd.move(on_twos(t, 0.0), 0.12 + 0.35 * cheer + 0.5 * (1 - go(t, 1.0, 3.0)))
        shot = self.path.at(t)
        for step in (*self.bumps, self.a_out, self.b_out):  # the boards give a little
            if t >= step:
                shot.up += 0.012 * math.exp(-9 * (t - step)) * math.sin(52 * (t - step))
        w.look(shot)
        w.label("front_b", spots["b"]["foot.L"] + Vector((0, 0, 0.10)))
        w.label("front_a", spots["a"]["foot.R"] + Vector((0, 0, 0.10)))
        w.label("patch", PATCH)
        for who, glove, other in (("a", "L", "b"), ("b", "R", "a")):
            w.label(f"road_from_{who}", spots[who][f"glove.{glove}"])
            w.label(f"road_to_{who}", spots[other]["chin"])

    def floor(self, t: float, spots: dict) -> None:
        """What the voice is pointing at, painted on the canvas."""
        for foot, colour, start, end in (
            (spots["b"]["foot.L"], 2, self.usual + 1.4, self.other_way),
            (spots["a"]["foot.R"], 1, self.other_way + 1.2, self.same),
        ):
            shown = go(t, start, start + 0.6) * (1 - go(t, end, end + 0.4))
            stage.circle(foot, 0.20, 0.030, colour, 0.95 * min(1, 2 * shown), shown)
        there = go(t, self.same + 1.1, self.same + 1.9) * (
            1 - go(t, self.end - 0.9, self.end - 0.3)
        )
        pulse = 0.72 + 0.16 * math.sin(5 * t)
        stage.circle(PATCH, TAKEN / 2, TAKEN, 4, pulse * there, 1.0 if there > 0.02 else 0.0)
        stage.circle(PATCH, TAKEN + 0.02, 0.024, 4, 0.95 * there, there, 0.005)
        for colour, step, over in ((1, self.a_out, self.b_out - 0.9), (2, self.b_out, 1e9)):
            mine = go(t, step - 0.03, step + 0.22) * (1 - go(t, over, over + 0.4)) * there
            if mine > 0.03:
                stage.circle(PATCH, TAKEN * mine / 2, TAKEN * mine, colour, 0.9 * mine, 1.0, 0.006)
                stage.circle(PATCH, TAKEN + 0.02, 0.026, colour, 0.95 * mine, 1.0, 0.007)

    def proof(self) -> dict:
        x = self.feet

        def outside(t: float) -> float:
            """How far the southpaw's front foot is outside the other man's. Below 0, the other man is outside."""
            return 100 * (x.spots("a", t)["foot.R"].y - x.spots("b", t)["foot.L"].y)

        meet = [(x.spots("a", t)["foot.R"] - x.spots("b", t)["foot.L"]).length for t in self.bumps]
        start_a, start_b = x.spots("a", 2.8), x.spots("b", 2.8)
        return {
            "a_right_foot_ahead_cm": 100 * (start_a["foot.L"].x - start_a["foot.R"].x),
            "b_left_foot_ahead_cm": 100 * (start_b["foot.L"].x - start_b["foot.R"].x),
            "front_feet_when_they_meet_cm": [100 * d for d in meet],
            "a_outside_cm": outside(self.a_hit),
            "a_left_to_chin_cm": x.gap_cm(self.a_hit),
            "a_outside_when_he_is_second_cm": outside(self.b_hit),
            "b_right_to_chin_cm": x.gap_cm(self.b_hit, "R", "b"),
            "first_to_the_patch_cm": [
                100 * (x.spots("a", self.a_out)["foot.R"] - PATCH).xy.length,
                100 * (x.spots("b", self.b_out)["foot.L"] - PATCH).xy.length,
            ],
        }


class MetBefore:
    """2006. A quick southpaw, a glove on the canvas, and then the fight turns."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="b other")
        beat = w.beat("met_before")
        self.start, self.end, (_, _, self.turn) = beat.start, beat.end, beat.lines
        self.jab, self.over = w.cues("punch_miss", beat.start, beat.end)
        (self.touch,) = w.cues("step_heavy", beat.start, beat.end)
        (self.hit,) = w.cues("punch_head", beat.start, beat.end)
        self.fight = self.rounds()
        s, touch, turn, end = self.start, self.touch, self.turn, self.end
        self.path = CameraPath(
            (s, view(-15, 4.4, 1.45, (0.02, 0, 0.92), 36, 0, 0.20)),
            (self.over - 0.3, view(-9, 4.2, 1.20, (-0.02, 0, 0.92), 36, 0, 0.21)),
            (touch + 0.2, view(-5, 4.0, 0.55, (-0.06, 0, 0.88), 36, 0, 0.21)),
            (touch + 1.8, view(2, 4.0, 0.62, (-0.06, 0, 0.90), 36, 0, 0.21)),
            (turn + 0.6, view(8, 4.2, 1.30, (0.02, 0, 0.92), 36, 0, 0.21)),
            (self.hit, view(12, 3.8, 1.30, (0.10, 0, 0.96), 36, 0, 0.22)),
            (end, view(17, 3.7, 1.35, (0.16, 0, 0.98), 36, 0, 0.23)),
        )
        if not w.bare:
            stage.light((-4.0, -2.4, 4.6))

    def rounds(self) -> Exchange:
        m, jab, over, touch, hit = moves, self.jab, self.over, self.touch, self.hit
        x = Exchange(
            self.world, self.start - 1.0, 0.86, men={"a": "other", "b": "b"}, ink={"a": 3, "b": 3}
        )
        x.throw("a", jab, m.JAB, "R", 0.50, 0.03, load=0.2, after=0.4, rest=0.64)
        x.key("b", jab - 0.2, m.SHELL, -0.58)
        x.key("b", jab, m.SLIP, -0.64, 0, "settle")
        x.key("b", jab + 0.6, m.SHELL, -0.60)
        x.key("a", over - 1.0, m.GUARD, 0.58)
        x.throw("a", over, m.HOOK, "R", 0.34, 0.02, load=0.26, after=0.55, rest=0.52)
        x.key("b", over - 0.28, m.SHELL, -0.56)
        x.key("b", over, replace(m.DUCK, tip=-12, bend=34), -0.50, -0.04, "settle")
        x.key("b", touch, m.TOUCHING, -0.50, -0.06, "snap")  # and he loses his feet
        x.key("b", touch + 1.0, replace(m.TOUCHING, bend=52, chin=-22), -0.52, -0.06)
        x.key("b", touch + 2.0, m.COVER, -0.66, -0.02)
        x.key("a", touch + 1.4, m.GUARD, 0.62)
        # Later in the fight, he is the one coming forward.
        x.key("b", self.turn + 0.2, m.SHELL, -0.60)
        x.key("a", self.turn + 0.2, m.GUARD, 0.66)
        x.key("a", hit - 0.5, m.GUARD, 0.60)
        x.throw(
            "b", hit, m.STRAIGHT, "R", -0.30, 0.0, load=0.26, after=0.5, rest=-0.40, back=m.SHELL
        )
        x.lands(hit, "b", "R", (m.CAUGHT, 0.54, 0.04))
        x.key("a", hit + 0.28, replace(m.REELING, bend=-13), 0.68, 0.05, "settle")
        x.key("a", hit + 1.1, m.COVER, 0.84, 0.02)
        x.key("b", hit + 1.6, m.SHELL, -0.26)
        return x.ready()

    def frame(self, t: float) -> None:
        w = self.world
        self.fight.play(t, "", HOME, calm=0.9, rate=12.0)  # an old film, a little slower than ours
        gasp = go(t, self.touch, self.touch + 0.5) * (1 - go(t, self.touch + 1.8, self.touch + 3.0))
        w.crowd.move(t, 0.12 + 0.6 * gasp + 0.4 * go(t, self.hit, self.hit + 0.5))
        shot, gate = (
            self.path.at(t),
            round(t * 12),
        )  # the picture weaves a hair in the projector's gate
        shot.aim = (shot.aim[0] + 0.0022 * math.sin(gate * 2.3), shot.aim[1], shot.aim[2] + 0.0022 * math.sin(gate * 3.7))  # fmt: skip
        w.look(shot)

    def proof(self) -> dict:
        x = self.fight
        down = x.spots("b", self.touch + 0.3)
        start = x.spots("a", self.start)
        return {
            "other_right_foot_ahead_cm": 100 * (start["foot.L"].x - start["foot.R"].x),
            "nearest_of_his_two_cm": min(x.gap_cm(self.jab, "R"), x.gap_cm(self.over, "R")),
            "glove_off_the_canvas_cm": 100 * down["glove.R"].z,
            "b_right_to_chin_cm": x.gap_cm(self.hit, "R", "b"),
        }


class Weighed:
    """Every boxer in the study, in rows by the way he stands. Then a hundred pairs: whoever has the better record is weighed."""

    DEEP, WIDE_APART, DEEP_APART, FRONT, GAP = 60, 1.15, 1.35, 9.0, 8.5

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="other")
        beat, study = w.beat("southpaw_records"), w.scene["study"]
        self.asked, self.compared, self.pick, self.toss = beat.lines
        self.start, self.end = beat.start, beat.end
        self.southpaws, self.usual = study["southpaws"], study["boxers"] - study["southpaws"]
        self.better = round(study["southpaw_better_pct"])
        # A hundred picks in an order nobody arranged, except that it ends where the study ended.
        order = np.random.default_rng(4).permutation(100) < self.better
        self.goes = [0 if southpaw else 1 for southpaw in order]
        self.path = CameraPath(
            (self.start, seen_from((60.0, 5.0, 2.5), (40.0, 19.0, 1.2), 27)),
            (self.compared - 0.4, seen_from((38.0, 3.6, 2.9), (17.0, 22.0, 1.2), 27)),
            (self.compared + 1.4, seen_from((24.0, -9.0, 8.5), (8.0, 36.0, 4.2), 26)),
            (self.pick - 0.6, seen_from((5.0, -27.0, 9.5), (0.0, 12.0, 6.4), 29)),
            (self.pick + 1.0, seen_from((0.0, -31.0, 7.6), (0.0, 0.0, 7.3), 31)),
            (self.end, seen_from((0.0, -28.8, 6.8), (0.0, 0.0, 6.9), 31)),
        )  # fmt: skip
        self.stood = [0, 0]
        if not w.bare:
            self.scenery()

    def scenery(self) -> None:
        w = self.world
        w.rings[0].show(False)
        stage.floor(420)
        stage.light((-3.4, -3.6, 5.2))
        joints = w.men["other"]
        shapes = {}
        for tens, pose in ((10, southpaw(moves.GUARD)), (9, moves.GUARD)):
            joints.apply(put(pose, 0, 0, 0))
            shapes[tens] = [small_man(joints, n) for n in (5200, 1100, 260)]
        joints.rig.location.z = -900
        flight = np.array(
            [self._where(self.start + (self.end - self.start) * k / 60) for k in range(61)]
        )
        self.in_rows = {}
        for tens, side, count in ((10, -1, self.southpaws), (9, 1, self.usual)):
            n = np.arange(count)
            spots = np.stack([side * (self.GAP + self.WIDE_APART * (n // self.DEEP)),
                              self.FRONT + self.DEEP_APART * (n % self.DEEP), np.zeros(count)], 1)  # fmt: skip
            spots[:, :2] += np.random.default_rng(tens).normal(0, 0.07, (count, 2))
            away = np.min(np.linalg.norm(spots[:, None] - flight[None], axis=2), axis=1)
            self.in_rows[tens] = scales.rows(shapes[tens], [13, 34], spots, away, tens)
        self.scales = scales.Scales()
        self.places = scales.places(100)
        self.men = [
            scales.stand(shapes[(10, 9)[side]][1], (10, 9)[side], Vector((0, 0, -900)))
            for side in self.goes
        ]

    def _where(self, t: float) -> tuple[float, float, float]:
        v = self.path.at(t)
        turn = math.radians(v.round)
        return (v.aim[0] + math.sin(turn) * v.away, v.aim[1] - math.cos(turn) * v.away, v.up)

    def lands(self, n: int) -> float:
        """When the nth pick is standing on the scales."""
        return self.pick + 0.9 + 3.6 * (n + 1) / 100

    def weighed(self, t: float) -> list[int]:
        """How many stand on each side by now."""
        down = [side for n, side in enumerate(self.goes) if t >= self.lands(n)]
        return [down.count(0), down.count(1)]

    def frame(self, t: float) -> None:
        w = self.world
        left, right = self.weighed(t)
        # The beam follows the count, a moment late, like anything heavy.
        lately = [self.weighed(t - 0.05 * k) for k in range(8)]
        lean = sum(b - a for a, b in lately) / len(lately)
        after = max(0.0, t - self.lands(99))
        pans = self.scales.lean(
            lean + (1.6 * math.exp(-0.9 * after) * math.sin(3.4 * after) if after else 0.0)
        )
        taken = [0, 0]
        for n, (man, side) in enumerate(zip(self.men, self.goes, strict=True)):
            falls = 0.34
            k = clip((t - self.lands(n) + falls) / falls)
            spot = pans[side] + self.places[taken[side]]
            taken[side] += 1
            man.hide_render = k <= 0
            man.location = spot + Vector((0, 0, 2.6 * (1 - k * k)))
        w.look(self.path.at(t))
        w.anchors["count"] = [left, right]
        for name, pan in zip(("left_pan", "right_pan"), pans, strict=True):
            w.label(name, pan + Vector((0, -scales.PAN, -0.5)))
        w.label("southpaws", Vector((-self.GAP - 9.0, self.FRONT + 14.0, 2.4)))
        w.label("usual", Vector((self.GAP + 12.0, self.FRONT + 14.0, 2.4)))

    def proof(self) -> dict:
        return {
            "weighed": self.weighed(self.end - 0.05),
            "stood_in_rows": [self.southpaws, self.usual],
        }


class ReadingHim:
    """From the front feet, up to his eyes. The other man shows him a shoulder, and he is already watching it."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        beat = w.beat("reading_him")
        reads, s, end = beat.lines[1], beat.start, beat.end
        self.start = s
        x, m = Exchange(w, s - 1.0, 0.70), moves
        x.key("a", s, m.GUARD, 0.62)
        x.key("b", s, m.SHELL, -0.58)
        for n, t in enumerate(
            (s + 1.0, reads + 0.7, reads + 2.2)
        ):  # a shoulder, and nothing behind it
            x.key("a", t - 0.3, m.GUARD, 0.60)
            x.key("a", t, m.LOADED[("front", "back", "front")[n]], 0.58, 0, "settle")
            x.key("a", t + 0.6, m.GUARD, 0.62)
            x.key("b", t - 0.05, m.SHELL, -0.57)
            x.key(
                "b",
                t + 0.16,
                replace(m.SHELL, bend=-5, tip=(4, -6, 5)[n], chin=18),
                -0.59,
                0,
                "settle",
            )
            x.key("b", t + 0.8, m.SHELL, -0.57)
        self.feint = x.ready()
        self.path = CameraPath(
            (s, view(6, 1.30, 0.15, (0.0, 0.10, 0.16), 27)),
            (s + 1.5, view(16, 2.60, 0.62, (0.0, 0.02, 0.86), 29)),
            (reads + 0.1, view(36, 1.75, 1.26, (-0.32, 0.0, 1.30), 37)),
            (reads + 1.5, view(54, 1.35, 1.52, (-0.44, 0.0, 1.45), 46)),
            (end, view(62, 1.12, 1.54, (-0.44, 0.0, 1.47), 52)),
        )
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)

    def frame(self, t: float) -> None:
        w = self.world
        self.feint.play(t, "", HOME, calm=0.7)
        w.crowd.move(on_twos(t, 0.0), 0.12)
        w.look(self.path.at(t))

    def proof(self) -> dict:
        return {}


SHOTS = {
    "first_bell": FrontFeet,
    "met_before": MetBefore,
    "southpaw_records": Weighed,
    "reading_him": ReadingHim,
}
