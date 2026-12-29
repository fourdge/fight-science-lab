"""The Scare: one clean left hand, seen from all round it, and what he does next.

Slot A is the southpaw on the right, slot B the orthodox man on the left. Every time comes from the scene file.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import replace

import moves
import stage
from exchange import drawn_at, meets, on_twos
from mathutils import Vector
from moves import Key, Track, alive, clip, go, southpaw
from pose import land
from shoot import CameraPath, World, view

LEFT, RIGHT = 90, -90  # which way a man faces: the one on the left looks right


def put(pose, x: float, y: float, facing: float):
    return replace(pose, at=(x, y), facing=facing)


class Shot:
    men, ropes, crowd = "a b", "NESW", True

    def __init__(self, plan: dict, size: float):
        self.world = World(plan, size, ropes=self.ropes, crowd=self.crowd, men=self.men)
        self.set_up()

    def pose_at(self, slot: str, track: Track, t: float) -> dict[str, Vector]:
        """Where his chin, gloves and feet are at that moment."""
        return self.world.men[slot].apply(track.at(t))

    def proof(self) -> dict:
        return {}

    def trail(
        self, slot: str, side: str, track: Track, a: float, colour: int, back: float = 0.17
    ) -> None:
        """The strokes behind a fast glove. Nothing at all behind a slow one."""
        joints = self.world.men[slot]
        path = [joints.apply(track.at(a - back * k / 9))[f"glove.{side}"] for k in range(9, -1, -1)]
        # Only the stroke itself: leave out the part where the hand was still going back, or hardly moving.
        kept = [path[-1]]
        aim = path[-1] - path[-3]
        for spot in reversed(path[:-1]):
            if (kept[-1] - spot).dot(aim) < 0.8 * (kept[-1] - spot).length * aim.length:
                break
            if (spot - kept[-1]).length > 0.03:
                kept.append(spot)
        path = kept[::-1]
        if len(path) < 3:
            return
        far = sum((q - p).length for p, q in itertools.pairwise(path))
        if far > 0.38:
            stage.trail(path, colour, lines=7, spread=0.04)


# --- 1. The punch, frozen, and the same punch from above: one unbroken take --------------------------


class ThePunch(Shot):
    def set_up(self) -> None:
        w = self.world
        assert w.southpaw("a") and not w.southpaw("b"), (
            "this scene is written for a southpaw in slot A"
        )
        stage.light((-4.2, -2.0, 4.6))
        lane = w.beat("the_lane")
        self.hit = hit = w.cue("punch_head", 0)
        self.again = w.cue("punch_head", 1)
        self.back = w.cue("rewind")
        self.step_real, self.step_slow = w.cue("step_heavy", 0), w.cue("step_heavy", 1)
        self.paint = lane.lines[2] + 0.5
        self.end = lane.end
        a, b = southpaw, moves
        A, B = w.men["a"], w.men["b"]
        caught = put(b.STRUCK, -0.52, 0.0, LEFT)
        chin = B.apply(caught)["chin"]
        lands = land(A, put(a(b.STRAIGHT), 0.29, 0.14, RIGHT), "left", chin)
        self.chin = chin
        jab, flick = w.cue("punch_miss", 0), w.cue("punch_blocked", 0)
        self.blows = (jab, flick, hit)
        through = replace(
            lands,
            at=(lands.at[0] - 0.13, lands.at[1]),
            left=(lands.left[0] - 0.02, lands.left[1] - 0.10, lands.left[2] - 0.10),
        )
        self.a = Track(
            [
                Key(0.0, put(a(b.GUARD), 0.74, 0.06, RIGHT)),
                Key(1.1, put(a(b.GUARD), 0.68, 0.0, RIGHT)),
                Key(jab - 0.22, put(a(b.COCKED), 0.68, 0.0, RIGHT)),
                Key(jab, put(a(b.JAB), 0.60, 0.0, RIGHT), "snap"),
                Key(jab + 0.42, put(a(b.GUARD), 0.74, 0.05, RIGHT), "settle"),
                Key(flick - 0.16, put(a(b.GUARD), 0.72, 0.05, RIGHT)),
                Key(flick, put(a(b.PARRY), 0.72, 0.05, RIGHT), "settle"),
                Key(flick + 0.6, put(a(b.GUARD), 0.70, 0.0, RIGHT)),
                Key(self.step_real - 0.55, put(a(b.GUARD), 0.64, -0.03, RIGHT)),
                Key(self.step_real, put(a(b.COCKED), 0.38, 0.17, RIGHT), "settle"),
                Key(hit - 0.22, put(a(b.COCKED), 0.37, 0.17, RIGHT)),
                Key(hit, lands, "snap"),
                Key(hit + 0.26, through, "settle"),
                Key(hit + 0.95, put(a(b.GUARD), 0.30, 0.10, RIGHT)),
            ],
            w.scale("a"),
        )
        self.b = Track(
            [
                Key(0.0, put(b.SHELL, -0.55, 0.0, LEFT)),
                Key(jab - 0.17, put(b.SHELL, -0.54, 0.0, LEFT)),
                Key(jab + 0.02, put(b.SLIP, -0.56, 0.0, LEFT), "settle"),
                Key(jab + 0.7, put(b.SHELL, -0.56, 0.0, LEFT)),
                Key(flick - 0.17, put(b.SHELL, -0.53, 0.0, LEFT)),
                Key(flick, put(b.FLICK, -0.50, 0.0, LEFT), "snap"),
                Key(flick + 0.36, put(b.SHELL, -0.56, 0.0, LEFT), "settle"),
                Key(self.step_real, put(b.SHELL, -0.54, 0.0, LEFT)),
                Key(hit - 0.08, put(b.OPENED, -0.52, 0.0, LEFT)),
                Key(hit, caught, "snap"),
                Key(hit + 0.24, put(b.REELING, -0.58, 0.0, LEFT), "settle"),
                Key(hit + 0.95, put(b.BUCKLED, -0.80, 0.0, LEFT)),
            ],
            w.scale("b"),
        )
        # The second time it is seen from above, where a head thrown back hides its own chin and the glove seems to land
        # on his chest. So his head is still up when it gets there, and it turns with the blow.
        up = put(
            replace(b.CAUGHT, hips=(-0.01, 0, 0.815), bend=5, chin=-6, look=6, cock=-14),
            -0.52,
            0.0,
            LEFT,
        )
        below = B.apply(up)["chin"]
        again = land(A, put(a(b.STRAIGHT), 0.29, 0.14, RIGHT), "left", below)
        self.below = below
        his = [replace(k, pose=again) if k.t == hit else k for k in self.a.keys]
        other = [replace(k, pose=up) if k.t == hit else k for k in self.b.keys]
        meets((A, his), (B, other), hit, "left")
        self.a_again, self.b_again = Track(his, w.scale("a")), Track(other, w.scale("b"))
        # The thumbnail is this blow from the other side of the ring, where you can see all of the man who throws it.
        self.cover_at, self.cover = hit + 0.95, view(200, 2.76, 1.12, (-0.07, 0.03, 1.29), 43)
        middle, face = (-0.02, 0.05, 0.98), (-0.30, 0.03, 1.30)
        above, down = (-0.06, 0.07, 0.30), 0.42
        self.path = CameraPath(
            (0.0, view(-34, 5.3, 2.05, (0.06, 0, 0.85), 37)),
            (2.6, view(-16, 4.3, 1.55, middle, 40)),
            (5.2, view(-2, 3.5, 1.25, middle, 42)),
            (hit - 0.12, view(9, 3.05, 1.12, (-0.12, 0.04, 1.10), 43)),
            (hit + 0.14, view(14, 2.45, 1.12, face, 43)),
            (hit + 0.95, view(34, 2.35, 1.08, face, 43, 2)),
            (hit + 2.5, view(140, 2.60, 0.85, (-0.20, 0.04, 1.30), 41, 4)),
            (hit + 4.2, view(255, 2.72, 1.30, (-0.16, 0.04, 1.27), 41, 0)),
            (hit + 5.6, view(330, 2.70, 2.7, (-0.10, 0.05, 1.00), 41, -3)),
            (self.back - 0.35, view(356, 1.25, 4.05, (-0.06, 0.06, 0.55), 40, 0)),
            (self.back + 0.9, view(360, down, 4.15, above, 40)),
            (self.again - 0.1, view(360, down, 3.75, above, 40)),
            (self.end, view(360, down, 3.60, above, 40)),
        )

    def action(self, t: float) -> float:
        """The fight's own clock. It stops on the blow, runs backwards, and goes again."""
        hit, before = self.hit, self.step_real - 0.55
        if t < hit:
            return t
        stopped = hit + 0.004 * (t - hit)
        if t < self.back:
            return stopped
        if t < self.back + 1.15:
            return stopped + (before - stopped) * go(t, self.back, self.back + 1.15)
        start = self.step_slow - 0.85
        if t < self.step_slow:
            return before + (self.step_real - before) * clip((t - start) / 0.85)
        ready = hit - 0.24
        if t < self.again - 0.24:
            return self.step_real + (ready - self.step_real) * clip(
                (t - self.step_slow) / (self.again - 0.24 - self.step_slow)
            )
        return hit + (t - self.again) * (1.0 if t < self.again else 0.92)

    def frame(self, t: float) -> None:
        w, hit = self.world, self.hit
        a = self.action(t)
        frozen = hit <= a < hit + 0.05 and t < self.back + 0.1
        a = hit if frozen else drawn_at(a, self.blows)
        calm = 0.0 if t >= hit - 0.25 else 1.0 - 0.7 * go(t, hit - 0.8, hit - 0.25)
        above = t >= self.back + 1.15  # from here on it is the second time round
        his, other = (self.a_again, self.b_again) if above else (self.a, self.b)
        chin = self.below if above else self.chin
        if a > hit - 0.30 and not frozen:
            self.trail("a", "L", his, a, 1)
        elif frozen:
            self.trail("a", "L", self.a, hit, 1, 0.11)
        elif t < hit:
            self.trail("a", "R", self.a, a, 1)
            self.trail("b", "L", self.b, a, 2)
        spots_b = w.men["b"].apply(alive(other.at(a), a, 0.7 * calm, 1.3))
        spots_a = w.men["a"].apply(alive(his.at(a), a, calm))

        flown = 0.055 + 0.010 * (t - hit) if frozen else a - hit + 0.055
        if a >= hit:
            stage.sweat(chin + Vector((-0.03, 0, 0.05)), Vector((-1, 0, 0.6)), flown)
        if frozen or hit <= a < hit + 0.14:
            since = t - hit if t < self.back else a - hit
            stage.burst(chin, Vector((-1, 0, 0.25)), 0.55 + 0.45 * go(since, 0, 0.12))

        if self.back + 1.2 < t:
            self.explain(t, spots_a, spots_b)
        rise = 0.12 + 0.88 * go(a, hit + 0.02, hit + 0.7) if a < hit + 5 else 1.0
        still = t if t < hit else hit + max(0.0, a - hit)
        w.crowd.move(still, 0.35 if frozen else rise)
        shot = self.path.at(t)
        jolt = math.exp(-9 * (t - self.again)) if t >= self.again else 0.0
        shot.aim = (
            shot.aim[0] + 0.05 * jolt * math.sin(71 * t),
            shot.aim[1] + 0.04 * jolt * math.sin(93 * t),
            shot.aim[2],
        )
        w.look(shot)
        if t < self.hit - 1:
            for slot, spots in (("a", spots_a), ("b", spots_b)):
                w.label(f"head_{slot}", spots["head"] + Vector((0, 0, 0.30)))
        if t > self.back + 0.9:
            w.label("name_a", spots_a["head"] + Vector((0.55, -0.62, -0.4)))
            w.label("name_b", spots_b["head"] + Vector((-0.45, -0.62, -0.4)))
            w.label("front_foot", spots_b["foot.L"] + Vector((-0.10, 0.17, 0)))
            w.label("outside_foot", spots_a["foot.R"] + Vector((0.12, 0.12, 0)))
            w.label("lane_from", spots_a["glove.L"])
            w.label("lane_to", spots_b["chin"])

    def proof(self) -> dict:
        """What the picture claims, measured. tests/test_film3d.py says what each has to be."""
        a, b = self.pose_at("a", self.a, self.hit), self.pose_at("b", self.b, self.hit)
        start_a, start_b = self.pose_at("a", self.a, 0.0), self.pose_at("b", self.b, 0.0)
        above_a = self.pose_at("a", self.a_again, self.hit)
        above_b = self.pose_at("b", self.b_again, self.hit)
        return {
            "left_glove_to_chin_cm": 100 * (a["glove.L"] - b["chin"]).length,
            "left_glove_to_chin_again_cm": 100 * (above_a["glove.L"] - above_b["chin"]).length,
            "right_glove_to_chin_cm": 100 * (a["glove.R"] - b["chin"]).length,
            "a_right_foot_ahead_cm": 100 * (start_a["foot.L"].x - start_a["foot.R"].x),
            "b_left_foot_ahead_cm": 100 * (start_b["foot.L"].x - start_b["foot.R"].x),
            "a_front_foot_outside_b_front_foot_cm": 100 * (a["foot.R"].y - b["foot.L"].y),
        }

    def explain(self, t: float, a: dict, b: dict) -> None:
        """What the voice says, painted on the canvas: his front foot, and the step round it."""
        gone = go(t, self.again - 0.1, self.again + 0.4)
        ring = go(t, self.step_slow - 1.1, self.step_slow - 0.5) * (
            1 - go(t, self.paint, self.paint + 0.6)
        )
        if ring > 0.02:
            foot = b["foot.L"]
            turn = [2 * math.pi * k / 40 * ring for k in range(41)]
            stage.mark(
                [foot + Vector((0.20 * math.cos(q), 0.20 * math.sin(q), 0)) for q in turn],
                0.028,
                2,
                0.95,
            )
        stride = go(t, self.step_slow - 0.85, self.step_slow) * (1 - gone)
        if stride > 0.05:
            start, end = self._foot(self.step_real - 0.55), self._foot(self.step_real)
            out = Vector((0.10, 0.20, 0))
            curve = [
                start * (1 - k) ** 2 + ((start + end) / 2 + out) * 2 * k * (1 - k) + end * k * k
                for k in (stride * n / 24 for n in range(25))
            ]
            stage.mark(curve, 0.05, 1, 0.9 * (1 - gone))
        landed = go(t, self.step_slow - 0.1, self.step_slow + 0.3) * (1 - gone)
        if landed > 0.05:
            end = a["foot.R"]
            turn = [2 * math.pi * k / 40 * landed for k in range(41)]
            stage.mark(
                [end + Vector((0.20 * math.cos(q), 0.20 * math.sin(q), 0)) for q in turn],
                0.028,
                1,
                0.95,
            )

    def _foot(self, a: float) -> Vector:
        pose = self.a.at(a)
        x, y = self.a._world(pose, pose.right_foot)
        return Vector((x - 0.10, y, 0))


# --- 2. The hold ------------------------------------------------------------------------------------


class TheHold(Shot):
    def set_up(self) -> None:
        w = self.world
        stage.light((-2.6, 2.2, 4.2), 3.6, 0.20)
        beat = w.beat("the_hold")
        self.start, self.end, self.count = beat.start, beat.end, beat.lines[2]
        a, b, s = southpaw, moves, beat.start
        blocked, missed, self.grab = (
            w.cue("punch_blocked", 1),
            w.cue("punch_miss", 1),
            w.cue("clinch"),
        )
        self.blows = (blocked, missed)
        low = replace(b.PARRY, hips=(-0.08, 0, 0.70), bend=17, chin=20)
        duck = replace(
            b.BUCKLED,
            hips=(-0.06, -0.03, 0.62),
            bend=33,
            tip=-9,
            chin=10,
            left=(0.34, 0.10, 1.02),
            right=(0.24, -0.14, 1.04),
        )
        self.b = Track(
            [
                Key(s, put(b.REELING, -0.30, 0.0, LEFT)),
                Key(
                    s + 0.60,
                    put(replace(b.BUCKLED, hips=(-0.08, -0.04, 0.60), tip=11), -0.58, 0.05, LEFT),
                ),
                Key(s + 1.25, put(b.WOBBLE, -0.84, -0.05, LEFT)),
                Key(blocked, put(low, -0.92, 0.0, LEFT), "settle"),
                Key(blocked + 0.55, put(b.BUCKLED, -1.10, 0.04, LEFT)),
                Key(missed - 0.12, put(low, -1.14, 0.0, LEFT)),
                Key(missed + 0.05, put(duck, -1.10, -0.06, LEFT), "settle"),
                Key(missed + 0.9, put(low, -1.16, 0.0, LEFT)),
                Key(self.grab - 0.55, put(duck, -1.12, -0.06, LEFT)),
                Key(self.grab, put(b.TIED_UP, -0.75, -0.09, LEFT), "snap"),
            ],
            w.scale("b"),
        )
        self.a = Track(
            [
                Key(s, put(a(b.GUARD), 0.72, 0.05, RIGHT)),
                Key(s + 0.9, put(a(b.GUARD), 0.42, 0.05, RIGHT)),
                Key(blocked - 0.2, put(a(b.COCKED), 0.24, 0.02, RIGHT)),
                Key(blocked, put(a(b.JAB), 0.16, 0.0, RIGHT), "snap"),
                Key(blocked + 0.4, put(a(b.GUARD), 0.10, 0.0, RIGHT), "settle"),
                Key(missed - 0.24, put(a(b.COCKED), -0.10, 0.05, RIGHT)),
                Key(missed, put(a(b.STRAIGHT), -0.24, 0.05, RIGHT), "snap"),
                Key(missed + 0.55, put(a(b.GUARD), -0.20, 0.0, RIGHT), "settle"),
                Key(self.grab - 0.25, put(a(b.GUARD), -0.34, 0.03, RIGHT)),
                Key(self.grab + 0.10, put(a(b.TRAPPED), -0.42, 0.09, RIGHT), "settle"),
            ],
            w.scale("a"),
        )
        g = self.grab
        self.path = CameraPath(
            (s, view(-18, 2.9, 1.20, (0.05, 0, 1.10), 42, -7)),
            (s + 1.4, view(-6, 2.75, 1.05, (-0.42, 0, 1.05), 42, 6)),
            (s + 3.0, view(6, 2.8, 1.10, (-0.62, 0, 1.05), 42, -5)),
            (g - 0.4, view(2, 2.7, 1.20, (-0.72, 0, 1.08), 42, 2)),
            (g + 0.8, view(-4, 2.15, 1.32, (-0.60, 0, 1.18), 43, 0)),
            (self.count - 0.4, view(2, 1.95, 1.36, (-0.60, 0, 1.18), 43, 0, -0.08)),
            (self.count + 0.9, view(9, 2.05, 1.36, (-0.60, 0, 1.17), 43, 0, -0.17)),
            (self.end, view(22, 2.10, 1.40, (-0.60, 0, 1.17), 43, 0, -0.17)),
        )

    def frame(self, t: float) -> None:
        w = self.world
        a = drawn_at(t, (*self.blows, self.grab))
        held = go(a, self.grab, self.grab + 0.8)
        pa, pb = (
            alive(self.a.at(a), a, 1 - 0.5 * held),
            alive(self.b.at(a), a, 1.3 - 0.6 * held, 1.0),
        )
        if held > 0:  # they lean and turn together, and he tries to work an arm free
            turn = held * (7 * math.sin(0.9 * (a - self.grab)) + 5 * (a - self.grab))
            pull = held * math.sin(2.3 * (a - self.grab))
            pa = self._turned(
                replace(
                    pa,
                    bend=pa.bend - 3 * pull,
                    left=(pa.left[0], pa.left[1], pa.left[2] + 0.05 * pull),
                ),
                turn,
            )
            pb = self._turned(replace(pb, bend=pb.bend + 2.5 * pull), turn)
        if any(-0.25 < a - blow < 0.02 for blow in self.blows):
            self.trail("a", "R", self.a, a, 1)
            self.trail("a", "L", self.a, a, 1)
        w.men["a"].apply(pa)
        w.men["b"].apply(pb)
        w.crowd.move(a, 0.85)
        shot = self.path.at(t)
        dizzy = 1 - held
        shot.aim = (shot.aim[0], shot.aim[1], shot.aim[2] + 0.018 * dizzy * math.sin(5.1 * t))
        shot.round += 1.6 * dizzy * math.sin(2.7 * t)
        w.look(shot)

    def proof(self) -> dict:
        blocked, missed = self.blows
        near = {}
        for name, when, glove in (("blocked", blocked, "glove.R"), ("missed", missed, "glove.L")):
            a, b = self.pose_at("a", self.a, when), self.pose_at("b", self.b, when)
            near[f"{name}_glove_to_chin_cm"] = 100 * (a[glove] - b["chin"]).length
        a, b = (
            self.pose_at("a", self.a, self.grab + 0.5),
            self.pose_at("b", self.b, self.grab + 0.5),
        )
        return near | {"held_chest_to_chest_cm": 100 * (a["chest"] - b["chest"]).length}

    @staticmethod
    def _turned(pose, degrees: float):
        """Both men swing round the spot between them."""
        x, y = pose.at[0] + 0.60, pose.at[1]
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        return replace(pose, at=(x * c - y * s - 0.60, x * s + y * c), facing=pose.facing + degrees)


# --- 3. It happened for real ------------------------------------------------------------------------


class ItHappened(Shot):
    men = "b other"

    def set_up(self) -> None:
        w = self.world
        stage.light((-4.0, -2.4, 4.6))
        beat = w.beat("it_happened")
        self.start, self.end = beat.start, beat.end
        self.hit = hit = w.cue("punch_head", 2)
        b, s, hold = moves, beat.start, beat.lines[2] + 0.7
        B, C = w.men["b"], w.men["other"]
        caught = put(b.CAUGHT, -0.52, 0.0, LEFT)
        self.chin = B.apply(caught)["chin"]
        lands = land(C, put(b.STRAIGHT, 0.34, -0.10, RIGHT), "right", self.chin)
        guard = replace(b.PARRY, hips=(-0.08, 0, 0.71), bend=16, chin=18)
        # He is orthodox too, so his head has to go to the other side.
        inside = replace(b.TRAPPED, tip=-9, cock=-8, look=-12)
        self.c = Track(
            [
                Key(s, put(b.GUARD, 0.74, 0.0, RIGHT)),
                Key(hit - 0.95, put(b.GUARD, 0.66, -0.02, RIGHT)),
                Key(hit - 0.26, put(b.COCKED, 0.46, -0.08, RIGHT)),
                Key(hit, lands, "snap"),
                Key(hit + 0.24, replace(lands, at=(lands.at[0] - 0.10, lands.at[1])), "settle"),
                Key(hit + 0.8, put(b.GUARD, 0.36, -0.04, RIGHT)),
                Key(hit + 1.5, put(replace(b.GUARD, bend=17), 0.20, 0.05, RIGHT)),
                Key(hit + 2.0, put(b.COCKED, 0.14, -0.02, RIGHT)),
                Key(hit + 2.22, put(b.JAB, 0.06, 0.0, RIGHT), "snap"),
                Key(hit + 2.7, put(b.GUARD, 0.08, 0.02, RIGHT), "settle"),
                Key(hit + 3.6, put(b.GUARD, -0.04, -0.02, RIGHT)),
                Key(hold - 0.2, put(b.COCKED, -0.10, 0.03, RIGHT)),
                Key(hold + 0.1, put(inside, -0.31, 0.09, RIGHT), "settle"),
            ],
            w.scale("other"),
        )
        self.b = Track(
            [
                Key(s, put(b.SHELL, -0.55, 0.0, LEFT)),
                Key(hit - 0.09, put(b.OPENED, -0.52, 0.0, LEFT)),
                Key(hit, caught, "snap"),
                Key(hit + 0.26, put(b.REELING, -0.58, 0.0, LEFT), "settle"),
                Key(
                    hit + 0.85,
                    put(replace(b.BUCKLED, hips=(-0.08, -0.04, 0.61), tip=10), -0.74, 0.03, LEFT),
                ),
                Key(hit + 1.45, put(b.WOBBLE, -0.92, -0.05, LEFT)),
                Key(hit + 2.1, put(guard, -0.98, 0.0, LEFT)),
                Key(hit + 2.8, put(guard, -1.02, 0.03, LEFT)),
                Key(hit + 3.5, put(b.BUCKLED, -1.00, -0.03, LEFT)),
                Key(hold - 0.5, put(b.BUCKLED, -0.94, -0.03, LEFT)),
                Key(hold, put(b.TIED_UP, -0.67, -0.09, LEFT), "snap"),
            ],
            w.scale("b"),
        )
        meets((C, self.c.keys), (B, self.b.keys), hit, "right")
        self.b, self.c = Track(self.b.keys, w.scale("b")), Track(self.c.keys, w.scale("other"))
        self.hold, self.jab = hold, hit + 2.22
        self.path = CameraPath(
            (s, view(-14, 4.3, 1.45, (0.00, 0, 0.88), 42, 0, 0.13)),
            (hit, view(-7, 3.8, 1.35, (-0.14, 0, 0.93), 42, 0, 0.14)),
            (hold, view(3, 3.4, 1.35, (-0.52, 0, 0.98), 42, 0, 0.15)),
            (self.end, view(12, 3.0, 1.38, (-0.54, 0, 1.03), 42, 0, 0.17)),
        )

    def frame(self, t: float) -> None:
        w = self.world
        a = drawn_at(
            t, (self.hit, self.jab, self.hold), 12.0
        )  # an old film, a little slower than ours
        calm = 1.0 if a < self.hit - 0.3 else 0.35 + 0.4 * go(a, self.hit + 1, self.hit + 2)
        if -0.3 < a - self.hit < 0.1:
            self.trail("other", "R", self.c, a, 3)
        w.men["other"].apply(alive(self.c.at(a), a, calm if a != self.hit else 0))
        w.men["b"].apply(alive(self.b.at(a), a, calm if a != self.hit else 0, 1.0))
        if self.hit <= a < self.hit + 0.6:
            stage.sweat(
                self.chin + Vector((-0.03, 0, 0.05)),
                Vector((-1, 0, 0.6)),
                a - self.hit + 0.03,
                count=36,
            )
        if self.hit <= a < self.hit + 0.12:
            stage.burst(
                self.chin,
                Vector((-1, 0, 0.25)),
                0.6 + 0.4 * go(t, self.hit, self.hit + 0.1),
                colour=3,
            )
        w.crowd.move(a, 0.1 + 0.8 * go(a, self.hit, self.hit + 0.8))
        shot = self.path.at(t)
        gate = round(t * 12)  # the picture weaves a hair in the projector's gate
        shot.aim = (
            shot.aim[0] + 0.0022 * math.sin(gate * 2.3),
            shot.aim[1],
            shot.aim[2] + 0.0022 * math.sin(gate * 3.7),
        )
        w.look(shot)

    def proof(self) -> dict:
        c, b = self.pose_at("other", self.c, self.hit), self.pose_at("b", self.b, self.hit)
        start = self.pose_at("other", self.c, self.start)
        return {
            "right_glove_to_chin_cm": 100 * (c["glove.R"] - b["chin"]).length,
            "other_left_foot_ahead_cm": 100 * (start["foot.R"].x - start["foot.L"].x),
        }


# --- 4. The bell ------------------------------------------------------------------------------------


class TheBell(Shot):
    def set_up(self) -> None:
        w = self.world
        w.clear_ropes = False
        stage.light((-4.2, -2.0, 5.2))
        beat = w.beat("the_bell")
        self.start, self.end = beat.start, beat.end
        self.path = CameraPath(
            (self.start, view(-20, 4.4, 1.95, (0, 0, 0.85), 38)),
            (self.start + 1.6, view(-12, 5.6, 2.5, (0.02, 0.1, 0.75), 36)),
            (self.end, view(6, 8.2, 5.2, (0.05, 0.25, 0.30), 34)),
        )

    def frame(self, t: float) -> None:
        w = self.world
        a = on_twos(t, self.start)
        gone = max(0.0, a - self.start - 0.25)
        w.men["a"].apply(moves.walk((0.58, 0.20), (2.35, 2.35), gone * 0.78, 0.15))
        w.men["b"].apply(moves.walk((-0.58, -0.10), (-2.35, -2.35), gone * 0.66, 0.9))
        w.crowd.move(a, 0.75 - 0.45 * go(a, self.start, self.end))
        w.look(self.path.at(t))


SHOTS = {"the_punch": ThePunch, "the_hold": TheHold, "it_happened": ItHappened, "the_bell": TheBell}
