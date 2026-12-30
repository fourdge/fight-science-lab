"""We Got It Wrong: the answer that works, the theory behind it, and the tape that said no.

It opens on the last frame of scene 6, at full size, and on the same blow as The Scare from the same side. Only his
hands are different. The count is film3d/cards.py: one card for every frame in the log.
"""

from __future__ import annotations

import math
from dataclasses import replace

import moves
import stage
from cards import KINDS, Cards, log_of, walls
from exchange import LEFT, Exchange, on_twos, put
from mathutils import Vector
from moves import go
from pose import mix
from scales import stand
from shoot import CameraPath, Flight, World, view
from sky import Miniature

HOME = Vector((0, 0, 0))
CLOSED = replace(moves.COVER, hips=(-0.04, 0, 0.79), bend=11, chin=18)  # hands high, standing tall


class SameLeft:
    """Answer three, and what it is worth. Two beats, one frozen moment: paper first, then the model's black."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        first, second = w.beat("answer_three"), w.beat("best_answer")
        *self.taps, self.hit = w.cues("punch_blocked", first.start, first.end)
        self.step = w.cue("step_heavy")
        self.fight = self.blow()
        self.touch = self.fight.spots("a", self.hit)["glove.L"].copy()
        middle, face, hit = (-0.02, 0.05, 0.98), (-0.30, 0.03, 1.30), self.hit
        self.path = CameraPath(
            (first.start, view(9, 3.05, 1.12, (-0.12, 0.04, 1.10), 43)),
            (first.start + 2.6, view(-3, 3.45, 1.25, middle, 42)),
            # From here it is The Scare again, to the degree.
            (hit - 0.12, view(9, 3.05, 1.12, (-0.12, 0.04, 1.10), 43)),
            (hit + 0.14, view(14, 2.45, 1.12, face, 43)),
            (hit + 0.95, view(34, 2.35, 1.08, face, 43, 2)),
            (second.start, view(72, 2.45, 1.02, (-0.22, 0.03, 1.28), 42, 2, 0.05)),
            (second.start + 1.3, view(108, 2.75, 1.05, (-0.16, 0.03, 1.22), 40, 0, 0.21)),
            (second.end, view(196, 2.85, 1.30, (-0.12, 0.03, 1.20), 40, 0, 0.21)),
        )
        if not w.bare:
            stage.light((-4.2, -2.0, 4.6))

    def blow(self) -> Exchange:
        m, hit, x = moves, self.hit, Exchange(self.world, -1.0, 0.56)
        x.key("b", -0.6, m.COVER, -0.50)
        for t, blow, glove, on in zip(self.taps, (m.STRAIGHT, m.JAB), "LR", ("glove.R", "glove.L"), strict=True):  # fmt: skip
            x.throw("a", t, blow, glove, 0.40, 0.03, load=0.2, after=0.26, rest=0.56)
            x.blocked(t, "a", glove, (replace(m.COVER, bend=20, hips=(-0.07, 0, 0.755)), -0.52, 0.0), on)  # fmt: skip
            x.key("b", t + 0.24, m.COVER, -0.50, 0.0, "settle")
        x.key("a", self.taps[-1] + 1.2, m.GUARD, 0.74, 0.05)
        x.key("b", self.taps[-1] + 1.2, m.COVER, -0.55)
        x.key("a", self.step - 0.55, m.GUARD, 0.64, -0.03)
        x.key("a", self.step, m.COCKED, 0.38, 0.17, "settle")
        x.key("b", self.step, m.COVER, -0.54)
        x.throw("a", hit, m.STRAIGHT, "L", 0.29, 0.14, load=0.22, after=0.4, rest=0.45)
        x.blocked(
            hit,
            "a",
            "L",
            (replace(m.COVER, bend=19, hips=(-0.08, 0, 0.755)), -0.53, 0.0),
            "glove.R",
        )
        return x.ready()

    def frame(self, t: float) -> None:
        w, held = self.world, t - self.hit if t >= self.hit else None
        self.fight.play(
            min(t, self.hit),
            "",
            HOME,
            calm=1.0 - 0.8 * go(t, self.hit - 0.8, self.hit - 0.2),
            held=held,
        )
        if held is not None:
            grown = 0.55 + 0.45 * go(held, 0, 0.12)
            stage.burst(self.touch, Vector((1, 0, 0.3)), 0.7 * grown, count=16, colour=2)
        w.crowd.move(min(t, self.hit), 0.16 + 0.2 * go(t, self.step, self.hit))
        w.look(self.path.at(t))
        w.label("touch", self.touch)

    def proof(self) -> dict:
        x = self.fight
        gloves = [100 * (self.touch - x.spots("b", self.hit)[f"glove.{g}"]).length for g in "LR"]
        return {
            "left_to_chin_cm": x.gap_cm(self.hit),
            "left_to_his_glove_cm": min(gloves),
            "outside_his_foot_cm": 100 * (x.spots("a", self.hit)["foot.R"].y - x.spots("b", self.hit)["foot.L"].y),
        }  # fmt: skip


class Theory:
    """What we expected to find: twelve rounds in a row, hands low, and then hands high."""

    APART, LIFT = 1.02, 9  # metres between two rounds, and drawings from low to high

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="b")
        beat = w.beat("we_were_sure")
        self.start, self.end = beat.start, beat.end
        self.from_round = w.scene["tape"]["expected_from_round"]
        self.up = beat.lines[1] + 1.95  # "Then up they go"
        self.checked = w.cue("crack")
        row = [self.spot(r).x for r in (1, 4, 6)]
        self.path = Flight(
            (self.start, (row[0] - 1.5, -2.5, 1.35), (row[0] + 0.5, 0.2, 1.08), 38),
            (beat.lines[1] - 0.2, (row[1] - 2.4, -3.7, 1.45), (row[1] - 1.1, 0, 1.0), 36),
            (self.up + 0.2, (row[2] - 1.5, -5.2, 1.6), (row[2] - 0.4, 0, 0.98), 34),
            (beat.lines[2] + 0.1, (0, -12.3, 2.0), (0, 0, 1.12), 33),
            (self.end, (0, -11.9, 1.95), (0, 0, 1.12), 33),
        )
        if not w.bare:
            self.scenery()

    def spot(self, round_: int) -> Vector:
        return Vector(((round_ - 6.5) * self.APART, 0, 0))

    def scenery(self) -> None:
        w = self.world
        w.rings[0].show(False)
        stage.floor(120)
        stage.light((-3.4, -4.6, 5.6))
        small = Miniature(w.men["b"], put(moves.GUARD, 0, 0, LEFT), 30000)
        turned = LEFT - 34
        self.pages = {}
        for k in range(self.LIFT):
            for breath in range(6):
                air = math.sin(2 * math.pi * breath / 6)
                pose = mix(moves.SHELL, CLOSED, k / (self.LIFT - 1))
                pose = replace(
                    pose,
                    bend=pose.bend + 1.1 * air,
                    hips=(pose.hips[0], 0, pose.hips[2] + 0.006 * air),
                )
                if k in (0, self.LIFT - 1) or breath == 0:
                    self.pages[k, breath] = small.page(put(pose, 0, 0, turned))
        w.men["b"].rig.location.z = -900
        self.men = []
        for r in range(1, 13):
            man = stand(self.pages[0, 0], 6, self.spot(r))
            man.visible_shadow = True
            self.men.append(man)

    def frame(self, t: float) -> None:
        w = self.world
        now = round(t * 10) / 10
        for r, man in enumerate(self.men, 1):
            lift = 0.0
            if r >= self.from_round:
                since = now - self.up - 0.10 * (r - self.from_round)
                lift = moves.EASE["settle"](moves.clip(since / 0.55))
            k = round(lift * (self.LIFT - 1))
            breath = int(now * 5 + 2.3 * r) % 6 if k in (0, self.LIFT - 1) else 0
            man.data = self.pages[k, breath]
        w.look(self.path.at(t))
        for r in range(1, 13):
            w.label(f"round_{r}", self.spot(r) + Vector((0, -0.34, 0)))
            w.label(f"head_{r}", self.spot(r) + Vector((0.04, 0, 1.92)))

    def proof(self) -> dict:
        # How far his lower glove is under his chin, in the drawing for each half.
        under = []
        for pose in (moves.SHELL, CLOSED):
            s = self.world.men["b"].apply(put(pose, 0, 0, LEFT))
            under.append(100 * (s["chin"].z - min(s["glove.L"].z, s["glove.R"].z)))
        return {"low_glove_under_chin_cm": under[0], "high_glove_under_chin_cm": under[1]}


class TheCount:
    """2006 again. We stop the tape, and the stopped picture turns out to be one of a great many."""

    HOLD = 0.5  # how long each of the first three stops lasts

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="b other")
        beat = w.beat("the_count")
        self.start, self.end = beat.start, beat.end
        *self.stops, self.cut = w.cues("shutter", beat.start, beat.end)[:4]
        _, _, read, sums, wrong = beat.lines
        self.sort, self.drop, self.again, self.fall = read, sums - 1.4, sums - 0.25, wrong + 1.5
        self.tape, self.split = plan["tape"], w.scene["tape"]["expected_from_round"]
        self.fight = self.rounds()
        self.ring = CameraPath(
            (self.start, view(-22, 4.3, 1.50, (-0.08, 0, 0.98), 36)),
            (self.stops[0], view(-12, 2.9, 1.35, (-0.38, 0, 1.18), 40)),
            (self.stops[2], view(-4, 2.6, 1.35, (-0.40, 0, 1.22), 41)),
            (self.cut, view(0, 2.5, 1.36, (-0.38, 0, 1.24), 41)),
        )
        self.air = Flight(
            (self.cut, (0, -0.64, 1.45), (0, 0, 1.45), 40),
            (self.cut + 0.5, (0, -0.78, 1.45), (0, 0, 1.45), 40),
            (read - 0.5, (0.12, -7.3, 1.62), (0, 0, 1.42), 35),
            (read + 1.5, (0, -6.7, 1.46), (0, 0, 1.30), 34),
            (self.drop, (0, -6.5, 1.44), (0, 0, 1.30), 34),
            (sums + 1.0, (0, -6.6, 1.44), (0, 0, 1.27), 34),
            (self.end, (0, -6.3, 1.40), (0, 0, 1.27), 34),
        )
        if not w.bare:
            stage.light((-4.0, -4.4, 4.6))
            self.cards = Cards(w.men["b"], self.tape, self.split)

    def action(self, t: float) -> float:
        """The film's own clock, which stops each time the shutter goes."""
        return t - sum(min(self.HOLD, max(0.0, t - stop)) for stop in self.stops)

    def rounds(self) -> Exchange:
        m = moves
        high, low, hidden = (self.action(s) for s in self.stops)
        x = Exchange(self.world, self.start - 1.0, 0.72, men={"a": "other", "b": "b"}, ink={"a": 3, "b": 3})  # fmt: skip
        x.key("b", high - 0.7, m.SHELL, -0.56)
        x.throw("a", high, m.JAB, "R", 0.56, -0.05, load=0.2, after=0.3, rest=0.62)
        x.key("b", high - 0.15, m.PARRY, -0.58)
        x.key("b", high + 0.05, m.PARRY, -0.58, 0.0)
        x.key("b", low - 0.12, m.SHELL, -0.56)
        x.key("b", low + 0.12, m.SHELL, -0.55)
        x.key("a", low, m.GUARD, 0.58)
        x.key("b", hidden, m.HOLDING, -0.26, -0.10, "settle")
        x.key("a", hidden, m.HELD, 0.26, 0.10, "settle")
        return x.ready()

    def frame(self, t: float) -> None:
        w = self.world
        live = t < self.cut
        for ring in w.rings:
            ring.show(live)
        w.crowd.obj.hide_render = not live
        if live:
            self.cards.hide(True)
            stopped = any(s <= t < s + self.HOLD for s in self.stops)
            now = self.action(t)
            spots = self.fight.play(
                now, "", HOME, calm=0.0 if stopped else 0.9, rate=12.0, twos=not stopped
            )
            w.crowd.move(round(now * 12) / 12, 0.12)
            w.look(self.ring.at(t))
            w.label("his_hands", spots["b"]["chin"] + Vector((0.08, 0, -0.10)))
            return
        for man in w.men.values():
            man.rig.location.z = -900
        self.cards.show(t, sort=self.sort, drop=self.drop, again=self.again, fall=self.fall)
        w.look(self.air.at(t))
        for k, kind in enumerate(KINDS):
            w.label(f"pile_{kind}", Vector((self.cards.pile_at(k), 0, self.cards.height(k) + 0.06)))
        for name, middle, wall in zip(
            ("early", "late"), self.cards.middles(), self.cards.walls, strict=True
        ):
            half = len(wall) / 10 * 0.315 / 2 + 0.03
            w.label(f"{name}_left", Vector((middle - half, 0, 2.30)))
            w.label(f"{name}_right", Vector((middle + half, 0, 0.14)))
            high = sum(self.cards.log[i][1] == "high" for i in wall) / len(wall)
            w.label(f"{name}_share", Vector((middle - half, 0, self.cards.level(high))))

    def proof(self) -> dict:
        log = log_of(self.tape)
        early, late = walls(log, self.split)
        return {
            "cards": len(log),
            "unclear": sum(kind == "unclear" for _, kind in log),
            "early": [sum(log[i][1] == "high" for i in early), len(early)],
            "late": [sum(log[i][1] == "high" for i in late), len(late)],
        }


class ThreeGuards:
    """The theory is gone. Three men with three guards, and then round five with the hands he really had."""

    ROW = (-2.35, -0.95)  # hands high, hands low. The third man is the one who will box
    AT = Vector((1.0, 0, 0))

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        out, same = w.beat("we_took_it_out"), w.beat("same_hands")
        self.start, self.end, self.clear = out.start, same.end, same.start - 0.9
        self.jab, self.hit = w.cues("punch_miss", out.start, same.end)
        self.step = w.cues("step_heavy", same.start)[0]
        self.go_on = w.cue("time_starts")
        self.fight = self.round_five()
        o, hit = self.AT.x, self.hit
        high, face = (o - 0.02, 0.05, 1.12), (o - 0.30, 0.03, 1.28)
        self.path = CameraPath(
            (self.start, view(-9, 6.3, 1.60, (-0.95, 0, 1.30), 34)),
            (out.lines[1] - 0.4, view(-5, 5.8, 1.50, (-0.95, 0, 1.30), 34)),
            (out.lines[2] - 0.4, view(-2, 5.6, 1.48, (-0.92, 0, 1.30), 34)),
            (out.end - 0.8, view(2, 5.5, 1.45, (-0.86, 0, 1.30), 34)),
            (same.start + 1.6, view(-4, 3.8, 1.28, high, 41)),
            (self.step - 0.3, view(1, 3.50, 1.20, high, 42)),
            (hit - 0.12, view(9, 3.05, 1.12, (o - 0.12, 0.04, 1.10), 43)),
            (hit + 0.14, view(14, 2.55, 1.12, face, 43)),
            # Never far enough round for his glove to pass in front of the chin that it missed.
            (self.go_on, view(4, 2.35, 1.16, face, 43, 2)),
            (self.end, view(-12, 3.10, 1.26, (o - 0.20, 0.03, 1.12), 40)),
        )
        if not w.bare:
            stage.light((-3.4, -3.6, 5.2))
            small = Miniature(w.men["b"], put(moves.GUARD, 0, 0, LEFT), 30000)
            self.pages = [
                [
                    small.page(put(moves.alive(pose, k / 10, 0.9, phase), 0, 0, LEFT - 30))
                    for k in range(26)
                ]
                for pose, phase in ((CLOSED, 0.0), (moves.SHELL, 1.9))
            ]
            self.others = [stand(pages[0], 6, Vector((x, 0, 0))) for pages, x in zip(self.pages, self.ROW, strict=True)]  # fmt: skip
            for man in self.others:
                man.visible_shadow = True

    def action(self, t: float) -> float:
        """Nearly still while the glove goes by his chin."""
        if t < self.hit:
            return t
        slow = self.hit + 0.10 * (min(t, self.go_on) - self.hit)
        return slow + max(0.0, t - self.go_on)

    def round_five(self) -> Exchange:
        m, hit = moves, self.hit
        half = mix(m.SHELL, m.GUARD, 0.5)
        x = Exchange(self.world, self.start - 0.5, 2.70)  # out of the picture until he is wanted
        x.keys["b"] = []
        # As they were on the tape: sometimes up, mostly not.
        for k, guard in enumerate((m.SHELL, half, m.SHELL, m.GUARD, half, m.SHELL, m.SHELL, half, m.SHELL)):  # fmt: skip
            x.key("b", self.start - 0.5 + 1.62 * k, guard, -0.55)
            x.key("b", self.start + 0.6 + 1.62 * k, guard, -0.55)
        x.key("a", self.clear, m.GUARD, 2.70, 0.02)
        x.key("a", self.jab - 0.7, m.GUARD, 0.72, 0.02)
        x.throw("a", self.jab, m.JAB, "R", 0.60, 0.0, load=0.2, after=0.4, rest=0.72)
        x.key("b", self.jab - 0.17, m.SHELL, -0.55)
        x.key("b", self.jab + 0.02, m.SLIP, -0.58, 0.0, "settle")
        x.key("b", self.jab + 0.65, m.SHELL, -0.55)
        x.key("a", self.step - 0.5, m.GUARD, 0.64, -0.03)
        x.key("a", self.step, m.COCKED, 0.38, 0.17, "settle")
        x.throw("a", hit, m.STRAIGHT, "L", 0.29, 0.14, load=0.22, after=0.62, rest=0.52)
        # Time almost stops here, with nothing under his fist. It goes on a little further, and stays out.
        reaching = replace(
            m.STRAIGHT, bend=16, right=(0.88, -0.10, 1.46), hips=(0.17, -0.02, 0.775)
        )
        x.key("a", hit + 0.30, reaching, 0.27, 0.13, "settle")
        x.key("b", hit - 0.24, m.SHELL, -0.54)
        away = replace(m.SLIP, bend=-22, hips=(-0.18, 0, 0.765))
        x.key("b", hit, away, -0.62, 0.0, "settle")
        x.key("b", hit + 0.16, away, -0.63, 0.0)
        x.key("b", hit + 0.8, m.SHELL, -0.74, -0.10)
        x.key("b", hit + 2.0, m.SHELL, -0.80, -0.20)
        return x.ready()

    def frame(self, t: float) -> None:
        w, now = self.world, self.action(t)
        slow = self.hit <= t < self.go_on
        spots = self.fight.play(now, "", self.AT, calm=0.9 if not slow else 0.2, twos=not slow)
        down = go(t, self.clear, self.clear + 0.8)
        for pages, man in zip(self.pages, self.others, strict=True):
            man.data = pages[abs(int(t * 10) % 50 - 25)]
            man.location.z = -2.1 * down
            man.hide_render = down >= 1
        w.crowd.move(on_twos(now, 0.0), 0.10 + 0.35 * go(t, self.clear + 1, self.hit))
        w.look(self.path.at(t))
        for n, x in enumerate((*self.ROW, self.AT.x - 0.55)):
            w.label(f"man_{n}", Vector((x + 0.05, 0, 2.02)))
        w.label("his_eyes", spots["b"]["head"])
        w.label("shoulder", spots["a"]["shoulder.L"])

    def proof(self) -> dict:
        x, hit = self.fight, self.hit
        him = x.spots("b", hit)
        return {
            "left_to_chin_cm": x.gap_cm(hit),
            "front_hand_under_chin_cm": 100 * (him["chin"].z - him["glove.L"].z),
            "outside_his_foot_cm": 100
            * (x.spots("a", hit)["foot.R"].y - x.spots("b", hit)["foot.L"].y),
        }


SHOTS = {
    "answer_three": SameLeft,
    "best_answer": SameLeft,
    "we_were_sure": Theory,
    "the_count": TheCount,
    "we_took_it_out": ThreeGuards,
}
