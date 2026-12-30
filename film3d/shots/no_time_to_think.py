"""No Time to Think: the viewer stands where he stands, and learns to read a punch the way he has to.

Slot A is the southpaw who throws, slot B the man whose eyes we borrow. Every time comes from the scene file, every step
and blow from its sounds, and every count of rings from the model, through the plan.
"""

from __future__ import annotations

import math
from dataclasses import replace

import bpy
import moves
import stage
from exchange import LEFT, RIGHT, Exchange, apart_cm, on_twos, put
from mathutils import Vector
from moves import Key, clip, go, southpaw
from pose import land
from shoot import CameraPath, View, World, seen_from, view
from sky import GREY, OUT, SLOT_A, SLOT_B, SmallRings

HOME = Vector((0, 0, 0))
HIS_X = -0.60  # where he stands while we look through his eyes
TELLS = ("back", "front", "body")  # the left hand, the right hand, and the one to the body
HIT = replace(  # caught, but his hands stay where he can see them
    moves.EYES_UP, hips=(-0.07, 0, 0.812), bend=-7, chin=-13, cock=-6,
    left=(0.42, 0.24, 1.20), right=(0.33, -0.25, 1.24),
)  # fmt: skip
FOLDED = replace(  # the wind goes out of him
    moves.EYES_UP, hips=(-0.12, 0, 0.745), bend=33, chin=2, left=(0.36, 0.17, 1.02), right=(0.30, -0.13, 1.00),
)  # fmt: skip
LOW = replace(
    moves.EYES_UP, left=(0.26, 0.22, 0.98), right=(0.22, -0.22, 1.00)
)  # hands out of the picture
FELT = 0.07  # seconds from the blow to his head going back: long enough to see the glove arrive
LOWERED = 0.40  # seconds they take to get there, so that they never just vanish
SLIPPED = replace(  # his left glove drops, or the fist going past would go through his arm
    moves.EYES_UP, hips=(-0.03, -0.12, 0.745), tip=-17, cock=8, bend=10, left=(0.40, 0.18, 1.06),
)  # fmt: skip


class HisEyes:
    """One take. Two punches, a guess, the answer he missed, and a second guess, nearly all of it from inside his head."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        assert w.southpaw("a") and not w.southpaw("b"), (
            "this scene is written for a southpaw in slot A"
        )
        self.tell, self.last = w.beat("the_tell"), w.beat("once_more")
        self.end = self.last.end
        self.steps = w.cues("step_heavy", 0, self.end)
        self.left, self.right = w.cues("punch_head", 0, self.end)
        (self.body,) = w.cues("punch_body", 0, self.end)
        (self.miss,) = w.cues("punch_miss", 0, self.end)
        (self.back,) = w.cues("rewind", 0, self.end)
        self.again = self.back + 0.85  # the tape stops, on the moment before the third punch
        looks = self.tell.lines[1]
        self.shown = [
            looks + 1.0,
            looks + 2.2,
            looks + 3.4,
        ]  # each kind of punch, in the order he met them
        self.first, self.second = self.guessing(), self.reading()
        self.outside = CameraPath(
            (self.again, view(-74, 1.50, 1.60, (0.42, 0.0, 1.20), 34)),
            (looks - 0.6, view(-52, 1.46, 1.54, (0.44, 0.0, 1.20), 36)),
            (looks + 1.2, view(-46, 1.36, 1.50, (0.45, 0.0, 1.20), 36)),
            (self.last.start, view(-60, 1.34, 1.50, (0.45, 0.0, 1.18), 36)),
            (self.miss + 1.0, seen_from((-0.02, -2.0, 1.52), (0.02, 0, 1.36), 33)),
            (self.end, seen_from((-0.20, -1.72, 1.52), (-0.06, 0, 1.40), 33)),
        )
        self.hidden = w.men["b"].rig["parts"]
        if not w.bare:
            stage.light((-3.4, -3.0, 5.6))

    # --- What the two men do --------------------------------------------------------------------------

    def _his_eyes(self, start: float, pose) -> Exchange:
        x = Exchange(self.world, start, 0.80)
        x.keys["b"] = [Key(start, put(pose, HIS_X, 0.0, LEFT))]
        return x

    def guessing(self) -> Exchange:
        m = moves
        x = self._his_eyes(-1.0, m.EYES_UP)
        x.key("a", 1.4, m.GUARD, 0.84, 0.16)
        x.key("a", 2.7, m.GUARD, 0.80, 0.02)
        for step, hit, tell, blow, glove, near in (
            (self.steps[0], self.left, "back", m.STRAIGHT, "L", 0.24),
            (self.steps[1], self.right, "front", m.HOOK, "R", 0.14),
        ):
            self._gathers(x, step, hit, tell)
            x.key("b", hit - 0.12, m.EYES_UP, HIS_X)
            x.key("a", hit, blow, near, 0.04, "snap")
            x.blows.append((hit, "a", glove))
            x.lands(hit, "a", glove, (HIT, HIS_X - 0.03, 0.0))
            x.key("a", hit + 0.75, m.GUARD, 0.74, 0.02, "settle")
            x.key("b", hit + 0.9, m.EYES_UP, HIS_X)
        # The third goes under his elbows.
        step, hit = self.steps[2], self.body
        self._gathers(x, step, hit, "body")
        x.key("b", hit, m.EYES_UP, HIS_X)
        self.belly = Vector((HIS_X + 0.14, -0.02, 1.07))
        blow = land(
            self.world.men["a"], put(southpaw(m.BODY), 0.22, 0.03, RIGHT), "left", self.belly
        )
        x.keys["a"].append(Key(hit, blow, "snap"))
        x.blows.append((hit, "a", "L"))
        x.keys["a"].append(Key(hit + 0.12, blow, "even"))
        x.key("b", hit + 0.13, FOLDED, HIS_X - 0.05, 0.0, "settle")
        x.key("a", hit + 0.8, m.GUARD, 0.76, 0.02, "settle")
        x.key("b", hit + 1.3, replace(FOLDED, bend=26), HIS_X - 0.05)
        x.key("b", hit + 2.9, m.EYES_UP, HIS_X)
        x.key("a", self.back + 0.5, m.GUARD, 0.80, 0.06)
        x.ready()  # each fist stays on his chin a moment, as everywhere else
        x.landed = []  # no drops or strokes: from here they would be in our eyes
        return x

    def _gathers(self, x: Exchange, step: float, hit: float, tell: str) -> None:
        """The same step every time, with the same gloves. Only the shoulders know what comes next."""
        x.key("a", step - 0.55, moves.GUARD, 0.78, 0.02)
        x.key("a", step, moves.LOADED[tell], 0.52, 0.02, "settle")
        x.key("a", hit - 0.24, moves.LOADED[tell], 0.49, 0.02)

    def reading(self) -> Exchange:
        m = moves
        x = self._his_eyes(self.again, m.EYES_UP)
        x.key("b", self.again + LOWERED, LOW, HIS_X)
        x.keys["a"] = [Key(self.again, put(southpaw(m.LOADED["body"]), 0.51, 0.02, RIGHT))]
        x.key("a", self.shown[0] - 0.35, m.LOADED["body"], 0.51, 0.02)
        for t, tell in zip(self.shown, TELLS, strict=True):
            x.key("a", t, m.LOADED[tell], 0.51, 0.02)
            x.key("a", t + 0.85, m.LOADED[tell], 0.51, 0.02)
        ask, (step, hit) = self.last.lines[0], (self.steps[3], self.miss)
        x.key("a", ask + 0.6, m.GUARD, 0.80, 0.04)
        x.key("b", ask + 0.35, LOW, HIS_X)
        x.key("b", ask + 1.0, m.EYES_UP, HIS_X)
        self._gathers(x, step, hit, "back")
        # The left hand goes where his chin was.
        aim = self.world.men["b"].apply(put(m.EYES_UP, HIS_X, 0.0, LEFT))["chin"]
        blow = land(
            self.world.men["a"],
            put(southpaw(m.STRAIGHT), 0.20, 0.04, RIGHT),
            "left",
            aim + Vector((-0.10, 0.03, 0.02)),
        )
        x.keys["a"].append(Key(hit, blow, "snap"))
        x.blows.append((hit, "a", "L"))
        x.key("b", hit - 0.26, m.EYES_UP, HIS_X)
        x.key("b", hit - 0.02, SLIPPED, HIS_X - 0.02, -0.05, "settle")
        x.key("a", hit + 0.28, replace(m.STRAIGHT, bend=20), 0.20, 0.05)
        x.key("a", hit + 1.0, m.GUARD, 0.60, 0.04, "settle")
        x.key("b", hit + 0.8, SLIPPED, HIS_X, -0.05)
        # And from outside: a shoulder moves, and his head has already gone.
        x.key("b", hit + 1.7, m.SHELL, HIS_X - 0.02)
        feint = self.last.lines[1] + 1.7
        x.key("a", feint - 0.35, m.GUARD, 0.58, 0.02)
        x.key("a", feint, m.LOADED["back"], 0.55, 0.02, "settle")
        x.key("a", feint + 0.8, m.GUARD, 0.60, 0.02)
        x.key("b", feint - 0.06, m.SHELL, HIS_X - 0.02)
        x.key("b", feint + 0.20, m.SLIP, HIS_X - 0.04, -0.03, "settle")
        x.key("b", feint + 1.1, m.SHELL, HIS_X - 0.03)
        return x.ready()

    # --- Where we are, in time and in space -----------------------------------------------------------

    def moment(self, t: float) -> tuple[Exchange, float]:
        """Which part of the fight is on the screen. Once, the tape runs back."""
        if t < self.back:
            return self.first, t
        if t < self.again:
            # Quickly to the blow, then slowly enough to see it go back where it came from.
            k, blow = (t - self.back) / (self.again - self.back), self.body + 0.55
            if k < 0.22:
                return self.first, self.back + (blow - self.back) * k / 0.22
            return self.first, blow + (self.body - 1.2 - blow) * (k - 0.22) / 0.78
        return self.second, t

    def still(self, t: float) -> float:
        """How nearly time has stopped, 0 to 1, while there is a punch to guess."""
        out = 0.0
        for step, hit in ((self.steps[2], self.body), (self.steps[3], self.miss)):
            out = max(out, go(t, step, step + 0.3) * (1 - go(t, hit - 0.45, hit - 0.2)))
        return max(
            out, go(t, self.back, self.again) * (1 - go(t, self.last.start, self.last.start + 0.6))
        )

    def inside(self, t: float) -> float:
        """1 when the camera is behind his eyes, 0 when it is out in the ring."""
        away = go(t, self.again, self.tell.lines[1] - 0.8)
        home = go(t, self.last.start - 0.2, self.last.lines[0] + 0.9)
        left = go(t, self.miss + 1.0, self.miss + 2.9)
        return 1 - away * (1 - home) - left

    def eyes(self, t: float) -> tuple[Vector, Vector, float]:
        """Where his eyes are, what they are fixed on, and how far his head is tipped."""
        x, now = self.moment(t)
        spots = x.spots("b", now)
        eye = spots["head"] + Vector((0.085, 0, 0.015))
        # His eyes follow the man in front of him, a moment behind.
        seen = [x.spots("a", now - 0.07 * k) for k in range(4)]
        on = sum((s["chest"].lerp(s["head"], 0.18) for s in seen), Vector()) / len(seen)
        for hit in (self.left, self.right, self.body, self.miss):
            # And at the last moment, the glove.
            k = go(now, hit - 0.16, hit) * (1 - go(now, hit + 0.04, hit + 0.22))
            far = 0.9 if hit == self.right else 0.55  # a hook comes from below, so he looks down
            on = on.lerp(seen[0]["glove.R" if hit == self.right else "glove.L"], far * k)
        calm = 1 - self.still(t)
        eye += Vector((0, 0.006 * math.sin(1.9 * t), 0.008 * math.sin(3.8 * t))) * calm
        roll = 0.0
        if x is self.first:
            for hit, way in ((self.left, 1), (self.right, -1)):
                age = now - hit - FELT
                if age >= 0:
                    knock = go(age, 0, 0.09) * math.exp(-4.5 * age)
                    on += Vector((0, 0.20 * way * knock, 0.36 * knock))
                    roll += way * 8 * knock * math.cos(9 * age)
            age = now - self.body
            if age >= 0:
                on.z -= 0.55 * go(age, 0, 0.16) * (1 - go(age, 0.7, 2.6))
                roll += 5 * math.exp(-4 * age) * math.sin(14 * age)
        gone = go(t, self.miss - 0.2, self.miss) * (1 - go(t, self.miss + 0.8, self.miss + 1.6))
        return eye, on, roll - 11 * gone

    def frame(self, t: float) -> None:
        w, k = self.world, self.inside(t)
        eye, on, roll = self.eyes(t)
        x, now = self.moment(t)
        out = self.outside.at(t)
        turn = math.radians(out.round)
        there = Vector(
            (out.aim[0] + math.sin(turn) * out.away, out.aim[1] - math.cos(turn) * out.away, out.up)
        )
        shot: View = seen_from(
            there.lerp(eye, k),
            Vector(out.aim).lerp(on, k),
            out.lens + (25 - out.lens) * k,
            roll * k,
        )
        spots = x.play(now, "", HOME, calm=1 - 0.8 * self.still(t))
        # We can't see his head from inside it, and he isn't there while the camera is out looking at the shoulders.
        head = spots["b"]["head"]
        close = (there.lerp(eye, k) - head).length < 0.48
        gone = self.again + LOWERED < t < self.last.lines[0] + 0.4
        for name in self.hidden:
            bpy.data.objects[name].hide_render = gone or (close and "head" in name)
        w.crowd.move(on_twos(now, 0.0), 0.12)
        w.look(shot)
        for name in ("shoulder.L", "shoulder.R", "glove.L", "glove.R", "head"):
            w.label(name, spots["a"][name])
        w.label("his_eyes", head + Vector((0.10, 0, 0.02)))

    def proof(self) -> dict:
        w, x = self.world, self.first
        guard = w.men["a"].apply(put(southpaw(moves.GUARD), 0.5, 0, RIGHT))
        seen = {k: w.men["a"].apply(put(southpaw(moves.LOADED[k]), 0.5, 0, RIGHT)) for k in TELLS}
        at_body = x.spots("a", self.body)["glove.L"]
        past = []  # his left arm and the arm of the left hand that goes past him
        for k in range(-3, 9):
            self.second.spots("a", self.miss + k / 30), self.second.spots("b", self.miss + k / 30)
            past.append(apart_cm(w.men["a"], "arm.L", w.men["b"], "arm.L"))
        return {
            "left_to_chin_cm": x.gap_cm(self.left, "L"),
            "right_to_chin_cm": x.gap_cm(self.right, "R"),
            "left_to_body_cm": 100 * (at_body - self.belly).length,
            "body_shot_height_cm": 100 * at_body.z,
            "left_misses_by_cm": self.second.gap_cm(self.miss, "L"),
            "and_his_arm_by_cm": min(past),
            # The tells: how much lower his left shoulder is than his right, and how far both have dropped.
            "left_shoulder_lower_cm": {
                k: 100 * (s["shoulder.R"].z - s["shoulder.L"].z) for k, s in seen.items()
            },
            "shoulders_dropped_cm": {
                k: 50 * sum(guard[f"shoulder.{h}"].z - s[f"shoulder.{h}"].z for h in "LR")
                for k, s in seen.items()
            },
            "gloves_differ_cm": max(
                100 * (seen["back"][g] - seen[k][g]).length
                for g in ("glove.L", "glove.R")
                for k in TELLS
            ),
            "held_for_sec": [self.body - 0.24 - self.steps[2], self.miss - 0.24 - self.steps[3]],
        }


class WorkedOut:
    """2004. Down three times in one round, each seen from somewhere else, and then the man who got up finds the answer."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a other")
        beat = w.beat("it_was_done")
        self.start, self.end, (_, _, self.worked) = beat.start, beat.end, beat.lines
        *self.downs, self.counter = w.cues("punch_head", beat.start, beat.end)
        assert len(self.downs) == 3
        cast = {"men": {"a": "a", "b": "other"}, "ink": {"a": 3, "b": 3}}
        cuts = [
            self.start,
            self.downs[0] + 0.72,
            self.downs[1] + 0.72,
            self.worked - 0.1,
            self.end + 1,
        ]
        # In the middle, in the middle, on the ropes, and in the middle again.
        places = [HOME, Vector((0.3, 0.2, 0)), Vector((-1.95, 0, 0)), HOME]
        self.parts = [
            (cuts[n], cuts[n + 1], places[n], act(cast), path)
            for n, (act, path) in enumerate(
                (
                    (
                        self.both_hands,
                        self._looks(
                            (-14, 4.5, 1.45, 36), (-3, 4.1, 1.30, 36), cuts[0], cuts[1], 0.235
                        ),
                    ),
                    (
                        self.hard_left,
                        self._looks(
                            (-30, 3.9, 0.62, 33), (-22, 3.8, 0.56, 33), cuts[1], cuts[2], 0.17
                        ),
                    ),
                    (
                        self.combination,
                        self._looks((46, 3.9, 1.85, 35), (38, 3.6, 1.65, 35), cuts[2], cuts[3]),
                    ),
                    (
                        self.answer,
                        self._looks(
                            (-10, 4.4, 1.40, 35), (13, 3.9, 1.30, 34), cuts[3], self.end, 0.25
                        ),
                    ),
                )
            )
        ]
        if not w.bare:
            stage.light((-4.0, -2.4, 4.6))

    @staticmethod
    def _looks(a, b, start: float, end: float, aside: float = 0.21) -> CameraPath:
        """From one side to the other, always with both men in the left half: the record of the fight has the right."""
        return CameraPath(*(
            (t, view(round_, away, up, (-0.08, 0, 0.90), lens, 0, aside))
            for t, (round_, away, up, lens) in ((start, a), (end, b))
        ))  # fmt: skip

    def _falls(self, x: Exchange, hit: float, how: int) -> None:
        """Three times in one round, and never the same way twice. The accounts don't say how he landed."""
        m = moves
        if how == 0:  # straight down on the seat of his shorts
            x.key("b", hit + 0.16, m.REELING, -0.66, 0, "settle")
            x.key("b", hit + 0.46, m.SITTING, -0.62, 0, "snap")
            x.key("b", hit + 2.0, replace(m.SITTING, bend=-12, chin=20), -0.62)
        elif how == 1:  # his legs fold, and he pitches forward on to his gloves
            x.key("b", hit + 0.18, m.SHAKEN, -0.62, 0, "settle")
            x.key("b", hit + 0.34, replace(m.BUCKLED, bend=46, hips=(-0.08, 0, 0.55)), -0.70, 0)
            x.key("b", hit + 0.50, m.ALL_FOURS, -0.74, 0, "snap")
            x.key("b", hit + 2.0, replace(m.ALL_FOURS, bend=54, chin=22, look=-8), -0.74)
        else:  # spun half round, one glove down to save himself
            turned = replace(m.REELING, twist=-34, tip=-10, look=-22, cock=8)
            x.key("b", hit + 0.18, turned, -0.66, 0.02, "settle")
            x.key("b", hit + 0.50, replace(m.TOUCHING, hips_turn=-48), -0.78, 0.05, "snap")
            x.key("b", hit + 2.0, replace(m.TOUCHING, hips_turn=-48, chin=2), -0.78, 0.05)

    def both_hands(self, cast: dict) -> Exchange:
        """Accounts differ on which hand did it, so both are there."""
        m, hit = moves, self.downs[0]
        x = Exchange(self.world, self.start - 1, 0.92, **cast)
        x.key("b", self.start, m.GUARD, -0.78)
        for n, t in enumerate((self.start + 1.5, self.start + 3.2)):  # he looks for a way in, twice
            x.key("a", t - 0.5, m.GUARD, 0.74, 0.02 * (-1) ** n)
            x.key("a", t, m.LOADED[("front", "back")[n]], 0.60, 0, "settle")
            x.key("a", t + 0.6, m.GUARD, 0.76, 0)
            x.key("b", t - 0.05, m.GUARD, -0.70)
            x.key("b", t + 0.15, m.PARRY, -0.76, 0, "settle")
            x.key("b", t + 0.8, m.GUARD, -0.70)
        x.throw("a", hit - 0.13, m.JAB, "R", 0.42, 0.02, load=0.24, after=0.07, rest=0.32)
        x.key("b", hit - 0.4, m.GUARD, -0.58)
        x.lands(hit - 0.13, "a", "R", (replace(m.GUARD, bend=2, chin=-4), -0.56, 0.0))
        x.throw("a", hit, m.STRAIGHT, "L", 0.26, 0.04, load=0.06, after=0.7, rest=0.50)
        x.lands(hit, "a", "L", (m.CAUGHT, -0.56, 0.0))
        self._falls(x, hit, 0)
        return x.ready()

    def hard_left(self, cast: dict) -> Exchange:
        m, hit = moves, self.downs[1]
        x = Exchange(self.world, hit - 1.2, 0.60, **cast)
        x.key("b", hit - 0.5, m.COVER, -0.56)
        x.key("b", hit - 0.12, m.OPENED, -0.54)
        x.throw("a", hit, m.STRAIGHT, "L", 0.28, 0.04, load=0.26, after=0.7, rest=0.46)
        x.lands(hit, "a", "L", (m.CAUGHT, -0.54, 0.0))
        self._falls(x, hit, 1)
        return x.ready()

    def combination(self, cast: dict) -> Exchange:
        m, hit = moves, self.downs[2]
        x = Exchange(self.world, hit - 1.2, 0.50, **cast)
        x.key("b", hit - 0.6, m.COVER, -0.56)
        x.throw("a", hit - 0.30, m.HOOK, "R", 0.24, 0.02, load=0.18, after=0.12, rest=0.24)
        x.key("b", hit - 0.27, replace(m.COVER, tip=9), -0.57, 0, "settle")
        x.key("b", hit - 0.08, m.OPENED, -0.55)
        x.throw("a", hit, m.STRAIGHT, "L", 0.28, 0.04, load=0.12, after=0.7, rest=0.44)
        x.lands(hit, "a", "L", (m.CAUGHT, -0.55, 0.0))
        self._falls(x, hit, 2)
        return x.ready()

    def answer(self, cast: dict) -> Exchange:
        """The left hand comes, and he isn't there any more. His own right hand is on its way."""
        m, hit = moves, self.counter
        x = Exchange(self.world, self.worked - 1.2, 0.74, **cast)
        x.key("b", self.worked - 0.2, m.GUARD, -0.66)
        x.key("b", hit - 0.75, m.GUARD, -0.62)
        x.key("a", hit - 0.9, m.GUARD, 0.62)
        x.throw("a", hit - 0.42, m.STRAIGHT, "L", 0.36, 0.05, load=0.26, after=0.34, rest=0.42)
        away = replace(m.SLIP, hips=(-0.16, -0.05, 0.775), bend=-20, tip=-9)
        x.key("b", hit - 0.42, away, -0.72, -0.04, "settle")
        x.throw(
            "b", hit, m.STRAIGHT, "R", -0.36, 0.0, load=0.22, after=0.55, rest=-0.56, wind=m.COCKED
        )
        x.lands(hit, "b", "R", (m.CAUGHT, 0.46, 0.04))
        x.key("a", hit + 0.3, replace(m.REELING, bend=-13), 0.62, 0.05, "settle")
        x.key("a", hit + 1.1, m.COVER, 0.76)
        x.key("a", hit + 2.2, m.GUARD, 0.78)
        x.key("b", hit + 1.6, m.GUARD, -0.50)
        return x.ready()

    def frame(self, t: float) -> None:
        w = self.world
        _, _, at, fight, path = next(p for p in self.parts if p[0] <= t < p[1])
        fight.play(t, "", at, calm=0.9, rate=12.0)  # an old film, a little slower than ours
        noise = max(
            go(t, d, d + 0.3) * (1 - go(t, d + 1.6, d + 3.0)) for d in (*self.downs, self.counter)
        )
        w.crowd.move(t, 0.12 + 0.65 * noise)
        shot, gate = path.at(t), round(t * 12)  # the picture weaves a hair in the projector's gate
        shot.aim = (
            shot.aim[0] + at.x + 0.0022 * math.sin(gate * 2.3),
            shot.aim[1] + at.y,
            shot.aim[2] + 0.0022 * math.sin(gate * 3.7),
        )
        w.look(shot)

    def proof(self) -> dict:
        fights = [p[3] for p in self.parts]
        start = fights[0].spots("b", self.start)
        down = [f.spots("b", d + 0.5) for f, d in zip(fights, self.downs, strict=False)]
        last = fights[3]
        return {
            "other_left_foot_ahead_cm": 100 * (start["foot.L"].x - start["foot.R"].x),
            "knockdown_left_to_chin_cm": [
                f.gap_cm(d, "L") for f, d in zip(fights, self.downs, strict=False)
            ],
            "head_height_when_down_cm": [100 * s["head"].z for s in down],
            "left_misses_by_cm": last.gap_cm(self.counter - 0.42, "L"),
            "counter_to_chin_cm": last.gap_cm(self.counter, "R", "b"),
        }


class RoundByRound:
    """A hundred rings hung in the dark like lamps, tipped towards us. First each is a round, then each is a fight."""

    ACROSS, UP, APART, TIP, BEND = 20, 5, 9.0, 52, 800

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="a b")
        beat, reading = w.beat("the_clock"), plan["reading"]
        self.start, self.end = beat.start, beat.end
        first, second, never, _, _ = beat.lines
        second, never = second + 0.2, never + 0.15  # the rings change on the word
        lit, flood = w.cues("time_starts", beat.start, beat.end)
        (wound_back,) = w.cues("rewind", beat.start, beat.end)

        def owners(count: dict) -> list[int]:
            a, draw = count["a_win"], count["draw"]
            return [SLOT_A if n < a else GREY if n < a + draw else SLOT_B for n in range(100)]

        one, two, three = (owners(r) for r in reading["rounds_of_100"][:3])
        usual, unread_ = owners(reading["usual_of_100"]), owners(reading["b_never_learns_of_100"])
        # When each count starts to show, how long the change takes to cross the wall, and whose each ring then is.
        self.counts = [
            (lit, 1.9, one), (second + 0.55, 0.3, two), (second + 2.2, 0.3, three), (never + 0.5, 0.3, usual),
            (flood, 0.9, unread_), (wound_back, 0.7, usual),
        ]  # fmt: skip
        self.target, self.dives = 42, wound_back + 0.5
        self.path = self.camera(first, never, flood - 0.3)
        if not w.bare:
            self.scenery()

    def camera(self, first: float, never: float, unread: float) -> CameraPath:
        near = self.spot(self.target)
        return CameraPath(
            (self.start, seen_from((-78, -40, -9), (-40, 0, -1), 24)),
            (first + 1.6, seen_from((-36, -84, -4), (-8, 0, 6), 22)),
            (first + 3.6, seen_from((-5, -120, 0), (0, 0, 10), 21)),
            (never, seen_from((5, -119, 2), (0, 0, 10), 21)),
            (unread + 1.4, seen_from((7, -118, 4), (0, 0, 10), 21)),
            (self.dives, seen_from((5, -117, 4), (0, 0, 10), 21)),
            (
                self.dives + 1.6,
                seen_from(near + Vector((2.0, -46, 12)), near + Vector((0, 0, 1.0)), 32),
            ),
            (
                self.end + 0.15,
                seen_from(near + Vector((0.8, -6.4, 2.6)), near + Vector((0, 0, 1.0)), 34),
            ),
        )

    def spot(self, n: int) -> Vector:
        """Filled one column at a time from the left, so a count reads like a bar. The wall bends round us a little."""
        across, up = n // self.UP - (self.ACROSS - 1) / 2, n % self.UP - (self.UP - 1) / 2
        x = across * self.APART
        return Vector((x, -x * x / self.BEND, up * self.APART * 0.93))

    def scenery(self) -> None:
        w, m, a = self.world, moves, southpaw
        w.rings[0].show(False)
        stage.light((-3.4, -4.6, 5.4), 3.2, 0.26)
        moments = [
            (put(a(m.STRAIGHT), 0.46, 0.06, RIGHT), put(m.ROLL, -0.60, 0, LEFT)),
            (put(a(m.GUARD), 0.62, 0, RIGHT), put(m.SHELL, -0.55, 0, LEFT)),
            (put(a(m.LOADED["back"]), 0.52, 0, RIGHT), put(m.SLIP, -0.62, 0, LEFT)),
            (put(a(m.GUARD), 0.70, 0.1, RIGHT), put(m.JAB, -0.36, 0, LEFT)),
        ]
        self.small = SmallRings(w.men["a"], w.men["b"], moments)
        self.rings = [
            self.small.add(
                self.spot(n), math.atan(2 * self.spot(n).x / self.BEND), (7 * n + 2) % 4, OUT
            )
            for n in range(100)
        ]
        for man in w.men.values():
            man.rig.location.z = -900
        self.shown = [OUT] * 100

    def owners(self, t: float) -> list[int]:
        """Whose each ring is, at that moment. A change crosses the wall ring by ring."""
        now = [OUT] * 100
        for began, takes, then in self.counts:
            if t < began:
                break
            turned = clip((t - began) / takes)
            if now[0] == OUT:  # the first time, they come on here and there, like windows at dusk
                now = [
                    q if (37 * n) % 100 < 100 * turned else was
                    for n, (was, q) in enumerate(zip(now, then, strict=True))
                ]
                continue
            moved = [n for n in range(100) if now[n] != then[n]]
            if then.count(SLOT_A) < now.count(SLOT_A):
                moved = moved[::-1]  # his lights go out from the edge
            for n in moved[: round(turned * len(moved))]:
                now[n] = then[n]
        return now

    def frame(self, t: float) -> None:
        now = self.owners(t)
        before = [self.owners(t - 0.05 * k) for k in range(1, 10)]
        lands = go(t, self.dives + 0.3, self.dives + 2.0)
        for n, ring in enumerate(self.rings):
            if now[n] != self.shown[n]:
                self.small.colour(ring, now[n])
                self.shown[n] = now[n]
            # A ring that has just changed hands swells for a moment.
            age = next((k for k, was in enumerate(before) if was[n] != now[n]), 9) / 9
            size = 1 + 0.30 * math.sin(math.pi * min(1.0, 0.25 + age)) * (age < 1)
            drift = 0.25 * math.sin(0.9 * t + 1.7 * n)
            tip = self.TIP * (1 - lands) if n == self.target else self.TIP
            for piece in self.small.all[4 * n : 4 * n + 4]:
                piece.scale = (size,) * 3
                piece.rotation_euler.x = math.radians(tip)
                piece.location.z = self.spot(n).z + drift * (1 - lands)
        self.world.look(self.path.at(t))
        # For the words above them. Counted off the rings, not worked out again.
        self.world.anchors["count"] = [now.count(c) for c in (SLOT_A, GREY, SLOT_B)]

    def proof(self) -> dict:
        seen = [self.owners(began + takes + 0.01) for began, takes, _ in self.counts]
        return {"counted": [[s.count(c) for c in (SLOT_A, GREY, SLOT_B)] for s in seen],
                "target_is_his": self.owners(self.end)[self.target] == SLOT_A}  # fmt: skip


SHOTS = dict.fromkeys(("his_eyes", "your_turn", "the_tell", "once_more"), HisEyes) | {
    "it_was_done": WorkedOut,
    "the_clock": RoundByRound,
}
