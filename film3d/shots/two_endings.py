"""Two Endings: one fight run twice, either side of a sheet of glass.

On the left he starts reading him on time. On the right he starts late. Both pairs are the same two men doing the
same thing, moved apart and never flipped over, so the southpaw is a southpaw on both sides.
"""

from __future__ import annotations

from dataclasses import replace

import arena
import moves
import stage
from exchange import LEFT, RIGHT, Exchange, on_twos, put
from mathutils import Vector
from moves import go, southpaw
from shoot import CameraPath, World, view
from sky import GREY, OUT, SLOT_A, SLOT_B, Field, SmallRings

APART = 1.62  # how far each pair stands from the glass
HOME = Vector((0, 0, 0))
SEATS = {"a": ((2.42, 2.42), -45), "b": ((-2.42, -2.42), 135)}
WAIT = moves.WAITING
LOST = replace(WAIT, bend=13, chin=33, hips=(-0.02, 0.02, 0.84))
WON = replace(
    moves.WON,
    left=(0.11, 0.25, 0.76),
    left_elbow=(-0.7, 0.25, -1),
    left_foot=(0.07, 0.15, 0),
    left_toes=14,
    right_toes=-16,
)


def world(plan: dict, size: float, men: str = "a b a2 b2") -> World:
    w = World(plan, size, ropes="NESW", crowd=True, men=men)
    assert w.southpaw("a") and not w.southpaw("b"), "this scene is written for a southpaw in slot A"
    return w


def middle(side: int, apart: float = APART) -> Vector:
    """The middle of one pair's half of the ring. -1 is the left of the glass, 1 the right."""
    return Vector((side * apart, 0, 0))


class NineGone:
    """The opening shot again, the other way round: from the two of them, in to the man who needs all three."""

    def __init__(self, plan: dict, size: float):
        self.world = w = world(plan, size, "a b")
        needs = w.beat("nine_gone").lines[1]
        self.path = CameraPath(
            # A little higher than the opening, so that both heads stay clear of the round boxes.
            (0.0, view(-37, 4.10, 1.80, (-0.50, -0.45, 1.06), 32)),
            (needs - 1.6, view(-30, 3.30, 1.66, (-1.05, -0.85, 1.08), 33)),
            (needs + 0.2, view(20, 2.20, 1.36, (-1.95, -1.75, 0.94), 37)),
            (needs + 1.8, view(84, 1.60, 1.10, (-2.28, -2.28, 0.98), 44)),
            (w.beat("nine_gone").end, view(112, 1.36, 1.06, (-2.36, -2.36, 1.12), 48)),
        )
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            for (x, y), facing in SEATS.values():
                arena.stool(Vector((x * 1.02, y * 1.02, 0)), facing)

    def frame(self, t: float) -> None:
        w, now, heads = self.world, on_twos(t, 0.0), {}
        for who, base, phase in (("a", southpaw(moves.SEATED), 0.9), ("b", moves.SEATED_BACK, 0.0)):
            (x, y), facing = SEATS[who]
            w.men[who].ring = HOME
            pose = moves.panting(
                put(base, x, y, facing), now, 1.0, phase, 1.35 if who == "b" else 1.2
            )
            heads[who] = w.men[who].apply(pose)["head"]
        w.crowd.move(now, 0.10)
        w.look(self.path.at(t))
        for who, head in heads.items():
            w.label(f"head_{who}", head + Vector((0, 0, 0.16)))

    def proof(self) -> dict:
        return {}


class Split:
    """The last three rounds in both rings at once. Every blow is one blow, seen twice."""

    def __init__(self, plan: dict, size: float):
        self.world = w = world(plan, size)
        self.rounds = self.last_three()
        self.path = self.camera()
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            self.glass = arena.glass()

    def last_three(self) -> Exchange:
        w, m = self.world, moves
        first, last = w.beat("last_three"), w.beat("last_three").end
        cues = [(c["at"], c["sound"]) for c in w.scene["sounds"] if first.start <= c["at"] < last]
        blocked = [t for t, s in cues if s == "punch_blocked"]
        missed = [t for t, s in cues if s == "punch_miss"]
        landed = [t for t, s in cues if s == "punch_head"]
        self.landed, self.bell = landed, next(t for t, s in cues if s == "bell")
        x = Exchange(w, first.start - 1.0, gap=0.80)
        x.throw("a", blocked[0], m.STRAIGHT, "L", 0.49, 0.06, load=0.24, rest=0.58)
        x.key("b", blocked[0] - 0.2, m.SHELL, -0.56)
        x.key("b", blocked[0], m.COVER, -0.60, 0, "settle")
        x.key("b", blocked[0] + 0.5, m.SHELL, -0.58)
        x.throw("a", missed[0], m.JAB, "R", 0.44, 0.04, load=0.2, rest=0.56)
        x.key("b", missed[0] - 0.2, m.SHELL, -0.56)
        x.key("b", missed[0], m.SLIP, -0.64, 0, "settle")
        x.key("b", missed[0] + 0.5, m.SHELL, -0.58)
        x.throw("a", blocked[1], m.JAB, "R", 0.44, 0.04, load=0.2, rest=0.56)
        x.key("b", blocked[1] - 0.2, m.SHELL, -0.56)
        x.key("b", blocked[1], replace(m.PARRY, right=(0.36, 0.02, 1.44)), -0.58, 0, "settle")
        x.key("b", blocked[1] + 0.5, m.SHELL, -0.56)
        # Three rounds, and he finds a different way every time: over the top, round the side, and up from underneath.
        ducks = replace(m.DUCK, bend=20, tip=-12, hips=(0.02, -0.10, 0.70))
        under = replace(m.DUCK, bend=34, tip=13, hips=(0.04, 0.10, 0.58), chin=-6)
        low = replace(m.STRAIGHT, hips=(0.12, 0.03, 0.72), bend=19, tip=7, chin=0)
        spun = replace(m.SHAKEN, twist=-26, look=-24, tip=-7, cock=10)
        dropped = replace(m.REELING, bend=-4, chin=-34, hips=(-0.14, 0, 0.74))
        answers = (
            (m.STRAIGHT, "L", ducks, -0.08, m.STRAIGHT, "R", m.SHAKEN),
            (m.JAB, "R", replace(m.SLIP, bend=-12), 0.0, m.HOOK, "L", spun),
            (m.HOOK, "R", under, 0.07, low, "R", dropped),
        )
        for hit, miss, (his, his_glove, dodge, aside, blow, glove, hurt) in zip(
            landed, missed[1:], answers, strict=True
        ):
            x.key("a", miss - 0.6, m.GUARD, 0.60, 0.0)
            x.throw("a", miss, his, his_glove, 0.40, 0.08, load=0.22, rest=0.50)
            x.keys["a"] = [k for k in x.keys["a"] if not miss < k.t]
            x.key("b", miss - 0.2, m.SHELL, -0.56)
            x.key("b", miss, dodge, -0.52, aside, "settle")
            wind = replace(m.WOUND if blow is m.HOOK else m.COCKED, bend=16, tip=-8, hips=(0.05, -0.06, 0.73))  # fmt: skip
            x.throw("b", hit, blow, glove, -0.42, -0.06, back=m.SHELL, load=0.14, after=0.5, rest=-0.62, wind=wind)  # fmt: skip
            x.lands(hit, "b", glove, (m.CAUGHT, 0.46, 0.06))
            x.key("a", hit + 0.3, hurt, 0.60, 0.06, "settle")
            x.key("a", hit + 1.0, m.GUARD, 0.74, 0.02)
        x.key("a", self.bell - 0.2, m.GUARD, 0.66, 0.0)
        x.key("a", self.bell + 0.7, WAIT, 0.72, 0.0)
        x.key("b", self.bell - 0.2, m.SHELL, -0.62)
        x.key("b", self.bell + 0.7, WAIT, -0.68)
        return x.ready()

    def camera(self) -> CameraPath:
        first, hits = self.world.beat("last_three"), self.landed
        parts = first.lines[0]
        return CameraPath(
            (first.start, view(-14, 3.90, 1.45, (0.0, 0, 1.00), 38)),
            (parts + 0.5, view(-10, 4.10, 1.45, (0.0, 0, 1.00), 37)),
            (parts + 2.6, view(-3, 5.60, 1.62, (0.0, 0, 0.94), 31)),
            (hits[0] - 0.6, view(5, 5.30, 1.45, (0.0, 0, 0.96), 31)),
            (hits[0] + 0.5, view(8, 4.90, 1.40, (0.0, 0, 0.98), 31)),
            (hits[1] - 0.6, view(2, 5.20, 1.55, (0.0, 0, 0.96), 31)),
            (hits[1] + 0.5, view(-3, 4.90, 1.45, (0.0, 0, 0.98), 31)),
            (hits[2] - 0.6, view(-8, 5.20, 1.50, (0.0, 0, 0.96), 31)),
            (hits[2] + 0.5, view(-10, 4.80, 1.38, (0.0, 0, 0.98), 31)),
            (first.end, view(-4, 5.40, 1.55, (0.0, 0, 0.95), 31)),
        )  # fmt: skip

    def frame(self, t: float) -> None:
        w, parts = self.world, self.world.beat("last_three").lines[0]
        apart = APART * go(t, parts + 0.4, parts + 2.2)
        for pair, side in (("", -1), ("2", 1)):
            self.rounds.play(t, pair, middle(side, apart), calm=0.8)
        rise = 0.12 + 0.35 * max(
            go(t, h, h + 0.5) * (1 - go(t, h + 1.2, h + 2.6)) for h in self.landed
        )
        self._glass(go(t, parts + 1.0, parts + 2.4))
        w.crowd.move(on_twos(t, 0.0), rise)
        w.look(self.path.at(t))

    def _glass(self, up: float) -> None:
        """It rises out of the canvas."""
        for obj in self.glass:
            obj.hide_render = up < 0.01
            obj.scale.z = max(0.01, up)

    def proof(self) -> dict:
        x = self.rounds
        gloves = [glove for t, who, glove in x.blows if who == "b"]
        return {"b_glove_to_chin_cm": [x.gap_cm(t, g, "b") for t, g in zip(self.landed, gloves, strict=True)],
                "b_gloves": gloves,
                "a_glove_nearest_cm": min(x.gap_cm(t, g) for t, who, g in x.blows if who == "a")}  # fmt: skip


class Decision(Split):
    """Everybody stops for the judges. A different arm goes up on each side, and then it all runs backwards."""

    def __init__(self, plan: dict, size: float):
        super().__init__(plan, size)
        beat = self.world.beat("decision")
        self.told = [t + 0.95 for t in beat.lines[1:]]  # left, then right
        self.back = self.world.beat("where").lines[0] + 0.4

    def camera(self) -> CameraPath:
        beat, where = self.world.beat("decision"), self.world.beat("where")
        left, right = beat.lines[1:]
        return CameraPath(
            (beat.start, view(-4, 5.30, 1.30, (0.0, 0, 1.08), 31)),
            (left - 0.2, view(-1, 5.10, 1.22, (-0.06, 0, 1.12), 31)),
            (left + 1.6, view(-5, 4.90, 1.12, (-0.30, 0, 1.18), 31)),
            (right + 0.2, view(1, 4.90, 1.12, (0.04, 0, 1.18), 31)),
            (right + 1.8, view(5, 4.90, 1.12, (0.30, 0, 1.18), 31)),
            (where.start + 0.8, view(0, 5.60, 1.45, (0.0, 0, 1.02), 31)),
            (where.end, view(0, 5.20, 1.50, (0.0, 0, 0.98), 31)),
        )

    def frame(self, t: float) -> None:
        w = self.world
        undone = (
            self.back + 0.9
        )  # the arms are down again, and the fight itself starts running backwards
        if t < undone:
            now = t if t < self.back else self.back - 6.5 * (t - self.back)
            self.waiting(on_twos(now, 0.0))
        else:
            now = self.bell + 0.3 - 2.3 * (t - undone)
            for pair, side in (("", -1), ("2", 1)):
                self.rounds.play(now, pair, middle(side), calm=0.8)
        cheer = max(go(t, k, k + 0.6) * (1 - go(t, k + 2.0, k + 3.2)) for k in self.told)
        w.crowd.move(on_twos(t, 0.0), 0.10 + 0.75 * cheer)
        self._glass(1.0)
        w.look(self.path.at(t))
        for pair, side in (("", -1), ("2", 1)):
            w.label(f"over{pair}", middle(side) + Vector((0, 0, 2.05)))

    def waiting(self, t: float) -> None:
        for pair, side, told, winner in (("", -1, self.told[0], "b"), ("2", 1, self.told[1], "a")):
            for who, x, phase in (("a", 0.44, 0.0), ("b", -0.44, 1.3)):
                joints = self.world.men[who + pair]
                joints.ring = middle(side)
                end = WON if who == winner else LOST
                pose = moves.mix(WAIT, end, go(t, told, told + 0.55))
                pose = southpaw(pose) if who == "a" else pose
                joints.apply(moves.alive(put(pose, x, 0, 0), t, 0.45, phase))

    def proof(self) -> dict:
        return {}


class RoundFive:
    """One left hand, twice. It misses, time stops, the camera goes through the glass, and it lands."""

    def __init__(self, plan: dict, size: float):
        self.world = w = world(plan, size)
        beat = w.beat("round_five")
        cues = [
            (c["at"], c["sound"]) for c in w.scene["sounds"] if beat.start <= c["at"] < beat.end
        ]
        self.jabs = [t for t, s in cues if s == "punch_blocked"]
        self.miss = next(t for t, s in cues if s == "punch_miss")
        self.hit = next(t for t, s in cues if s == "punch_head")
        self.turn = next(t for t, s in cues if s == "rewind")
        self.again = self.turn + 1.9  # the clock is back at the start of the punch, and runs on
        self.wind = 1.5  # how much of it is seen again
        self.on_time, self.late = self.punch(False), self.punch(True)
        self.path = self.camera(beat.start, beat.end)
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            arena.glass()

    def punch(self, lands: bool) -> Exchange:
        w, m, t = self.world, moves, self.miss
        x = Exchange(w, w.beat("round_five").start - 1.0, gap=0.80)
        for n, jab in enumerate(self.jabs):
            x.throw("a", jab, m.JAB, "R", 0.46 - 0.02 * n, 0.03, load=0.2, rest=0.58)
            x.key("b", jab - 0.2, m.SHELL, -0.56)
            x.key("b", jab, replace(m.PARRY, right=(0.36, 0.02, 1.44)), -0.58, 0, "settle")
            x.key("b", jab + 0.5, m.SHELL, -0.56)
        x.key("a", t - 0.9, m.GUARD, 0.62, 0.0)
        x.throw("a", t, m.STRAIGHT, "L", 0.31, 0.12, load=0.28, after=0.5, rest=0.44)
        x.key("b", t - 0.8, m.SHELL, -0.54)
        if lands:
            x.key("b", t - 0.10, m.OPENED, -0.53)
            x.lands(t, "a", "L", (m.STRUCK, -0.52, 0.0))
        else:
            # He has seen it coming since the shoulder moved.
            x.key("b", t - 0.22, replace(m.SHELL, bend=-6), -0.56)
            x.key(
                "b", t, replace(m.SLIP, bend=-24, hips=(-0.19, 0, 0.76), tip=-9), -0.66, 0, "settle"
            )
        return x.ready()

    def camera(self, start: float, end: float) -> CameraPath:
        miss, turn, again, hit = self.miss, self.turn, self.again, self.hit
        left, right = -APART, APART
        return CameraPath(
            (start, view(-16, 4.20, 1.50, (left + 0.60, 0, 1.00), 34)),
            (miss - 2.4, view(-10, 3.20, 1.32, (left + 0.15, 0, 1.06), 37)),
            (miss - 0.2, view(2, 2.60, 1.22, (left - 0.05, 0, 1.18), 40)),
            (miss + 0.4, view(6, 2.30, 1.20, (left - 0.10, 0, 1.24), 41)),
            (turn - 0.1, view(-20, 2.35, 1.22, (left + 0.06, 0, 1.22), 38)),
            # Through the glass.
            (turn + 1.0, view(-36, 2.10, 1.28, (0.95, 0, 1.16), 33)),
            (again, view(-6, 2.50, 1.26, (right + 0.05, 0, 1.12), 36)),
            (hit - 0.1, view(14, 2.45, 1.18, (right - 0.12, 0, 1.18), 40)),
            (hit + 0.6, view(24, 2.40, 1.16, (right - 0.20, 0, 1.20), 39)),
            # And back, until both punches are in the picture.
            (hit + 3.6, view(47, 3.30, 1.30, (0.75, 0, 1.10), 33)),
            (end, view(54, 3.70, 1.36, (0.55, 0, 1.08), 32)),
        )

    def clock(self, t: float) -> tuple[float, float | None]:
        """When it is in the fight, and how long it has been standing still."""
        if t < self.miss:
            return t, None
        if t < self.turn:
            return self.miss, t - self.miss
        if t < self.again:
            return self.miss - self.wind * go(t, self.turn, self.again), None
        if t < self.hit:
            return self.miss - self.wind * (self.hit - t) / (self.hit - self.again), None
        return self.miss, t - self.hit

    def frame(self, t: float) -> None:
        w = self.world
        now, held = self.clock(t)
        self.on_time.play(now, "", middle(-1), held=held)
        self.late.play(now, "2", middle(1), held=held)
        shock = go(t, self.hit, self.hit + 0.5)
        w.crowd.move(
            on_twos(t if t < self.miss else self.miss + 0.12 * (t - self.miss), 0.0),
            0.12 + 0.5 * shock,
        )
        w.look(self.path.at(t))
        for pair, side in (("", -1), ("2", 1)):
            w.label(f"over{pair}", middle(side) + Vector((0, 0, 2.0)))

    def proof(self) -> dict:
        return {
            "on_time_left_to_chin_cm": self.on_time.gap_cm(self.miss),
            "late_left_to_chin_cm": self.late.gap_cm(self.miss),
        }


class Hundred:
    """A hundred rings, counted out by colour. The counts come from the model, through the plan."""

    SMALL = 0.72  # each ring beside a real one, so that the camera can stay near enough for them to be bright
    STEP = 9.4 * SMALL

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="a b")
        counts = plan["counts"]
        self.kept = counts["his_wins_run_late_of_100"]
        self.late = counts["by_rounds_late"][: 1 + self.last(plan)]
        self.level, self.ahead = counts["a_draws_level_at"], counts["a_is_favourite_from"]
        self.path = self.camera()
        if not w.bare:
            w.rings[0].show(False)
            self.scenery()

    @staticmethod
    def last(plan: dict) -> int:
        """The dial stops one round past the round where the lead changes hands."""
        return plan["counts"]["a_is_favourite_from"] + 1

    def camera(self) -> CameraPath:
        two, dial, end = (
            self.world.beat("how_often"),
            self.world.beat("every_round"),
            self.world.beat("every_round").end,
        )
        rises, front = two.lines[1] - 1.0, -4.5 * self.STEP + 0.5
        return CameraPath(
            (two.start, view(-9, 13.7, 5.8, (0.0, front, 0.0), 34)),
            (rises, view(5, 12.6, 6.8, (0.0, front, 0.0), 34)),
            # Up, until all hundred are on the left of the picture and the count has the right of it to itself.
            (rises + 2.4, view(0, 66.0, 90.0, (0.0, -5.0, 0.0), 30, 0, 0.13)),
            (dial.start, view(0, 64.0, 92.0, (0.0, -5.0, 0.0), 30, 0, 0.13)),
            (end, view(0, 57.0, 95.0, (0.0, -4.6, 0.0), 30, 0, 0.13)),
        )

    def scenery(self) -> None:
        w, m, a = self.world, moves, southpaw
        stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
        moments = [
            (put(a(m.GUARD), 0.62, 0, RIGHT), put(m.SHELL, -0.55, 0, LEFT)),
            (put(a(m.STRAIGHT), 0.46, 0.06, RIGHT), put(m.ROLL, -0.60, 0, LEFT)),
            (put(a(m.HELD), 0.34, 0.1, RIGHT), put(m.HOLDING, -0.20, -0.1, LEFT)),
            (put(a(m.GUARD), 0.70, 0.1, RIGHT), put(m.JAB, -0.36, 0, LEFT)),
        ]
        self.small = SmallRings(w.men["a"], w.men["b"], moments)
        self.field = Field(self.small, self.STEP, self.SMALL)
        for man in w.men.values():
            man.rig.location.z = -900

    def owners(self, t: float) -> list[int]:
        """Whose each fight is, at that moment."""
        two, dial = self.world.beat("how_often"), self.world.beat("every_round")
        rises = two.lines[1] - 1.0
        if t < rises + 0.5:  # only the two we have been watching
            return [the_two(n) for n in range(100)]
        if t < dial.start:
            asked = two.lines[1]
            lit = 100 * go(t, rises + 0.5, asked + 0.5)
            kept, draws = self.kept["b_win"], self.kept["draw"]
            turned = (100 - kept) * go(t, asked + 1.6, asked + 3.0)  # from the right
            out = []
            for n in range(100):
                if (n * 37) % 100 >= lit:
                    out.append(the_two(n))
                elif n < 100 - turned:
                    out.append(SLOT_B)
                else:
                    out.append(GREY if n < kept + draws else SLOT_A)
            return out
        return self.count(self.rounds_late(t))

    def rounds_late(self, t: float) -> float:
        """Where the dial is. It climbs once, goes back, and then stops where the narrator stops."""
        dial = self.world.beat("every_round")
        climb, on_time, stops = dial.lines[1:]
        top = len(self.late) - 1
        up = top * go(t, climb + 0.2, climb + 4.4) * (1 - go(t, on_time - 0.7, on_time + 0.1))
        return (
            up
            + self.level * go(t, stops - 0.3, stops + 0.3)
            + (self.ahead - self.level) * go(t, stops + 1.7, stops + 2.3)
        )

    def count(self, late: float) -> list[int]:
        low = min(int(late), len(self.late) - 2)
        k = late - low
        b, draw = (
            round(self.late[low][who] * (1 - k) + self.late[low + 1][who] * k)
            for who in ("b_win", "draw")
        )
        return [SLOT_B if n < b else GREY if n < b + draw else SLOT_A for n in range(100)]

    def frame(self, t: float) -> None:
        self.field.show(self.owners(t))
        self.world.look(self.path.at(t))
        # For the words beside them: how late, and whose each fight is.
        late = self.rounds_late(t) if t >= self.world.beat("every_round").start else 0.0
        self.world.anchors["count"] = [
            round(late, 3),
            *self.field.count(SLOT_A, GREY, SLOT_B),
        ]

    def proof(self) -> dict:
        dial = self.world.beat("every_round")
        asked = self.world.beat("how_often")
        seen = {"kept": self.owners(asked.end - 0.05), "on_time": self.owners(dial.lines[2] + 0.5),
                "level": self.owners(dial.lines[3] + 1.0), "ahead": self.owners(dial.end - 0.05)}  # fmt: skip
        return {k: [v.count(SLOT_A), v.count(GREY), v.count(SLOT_B)] for k, v in seen.items()}


def the_two(n: int) -> int:
    """The two rings we have been watching stand side by side in the front row. The rest are dark until we need them."""
    return {40: SLOT_B, 50: SLOT_A}.get(n, OUT)


class TooLate:
    """Back to back, either side of the glass."""

    def __init__(self, plan: dict, size: float):
        self.world = w = world(plan, size, "a b")
        beat = w.beat("too_late")
        once = beat.lines[1]
        self.path = CameraPath(
            (beat.start, view(-44, 2.10, 1.50, (-0.16, 0, 1.40), 40)),
            (once - 0.4, view(-12, 2.15, 1.44, (-0.03, 0, 1.38), 40)),
            (once + 1.6, view(26, 2.20, 1.44, (0.12, 0, 1.38), 40)),
            (beat.end, view(32, 2.45, 1.48, (0.10, 0, 1.36), 40)),
        )
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            arena.glass(high=2.10, deep=0.85)

    def frame(self, t: float) -> None:
        w, now = self.world, on_twos(t, 0.0)
        for who, x, facing, phase in (("a", 0.34, LEFT, 0.0), ("b", -0.34, RIGHT, 1.3)):
            w.men[who].ring = HOME
            pose = replace(WAIT, chin=4) if who == "b" else WAIT
            w.men[who].apply(
                moves.alive(
                    put(southpaw(pose) if who == "a" else pose, x, 0, facing), now, 0.5, phase
                )
            )
        w.crowd.move(now, 0.10)
        w.look(self.path.at(t))

    def proof(self) -> dict:
        return {}


SHOTS = {
    "nine_gone": NineGone,
    "last_three": Split,
    "decision": Decision,
    "round_five": RoundFive,
    "how_often": Hundred,
    "too_late": TooLate,
}
