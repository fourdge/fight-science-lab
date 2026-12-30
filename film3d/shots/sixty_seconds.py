"""Sixty Seconds: once round a man on a stool, in the real minute he has. Whatever passes the lens hides a cut.

The viewer is asked for advice, so the three answers stand on the canvas in front of him like chess pieces. Each piece
is a flip-book: the two men, posed and baked small, with a new page ten times a second.
"""

from __future__ import annotations

import math
from dataclasses import replace

import arena
import bmesh
import bpy
import moves
import stage
import team
from exchange import LEFT, RIGHT, Exchange, apart_cm, drawn_at, on_twos, put, reaches
from mathutils import Matrix, Vector
from moves import clip, go, southpaw
from scales import stand
from shoot import Flight, World
from sky import Miniature

HOME = Vector((0, 0, 0))
SEAT = Vector((-2.42, -2.42, 0))  # his stool, in the blue corner
FACING = 135  # towards the other man's corner
POST = arena.ROPES + 0.22  # how far out his corner post stands, along both sides
BEHIND_POST = (
    -POST - 0.13,
    -POST - 0.13,
    1.12,
)  # close enough to it for its padding to fill the picture
ON_HIS_NECK = Vector((-0.062, -0.062, 0))  # the ice, from the middle of his neck
MOUTH = Vector((0, 0, 0.045))  # from the point of his chin
SPOUT = Vector((0, 0, 0.158))  # from the middle of the bottle
LEANS = 24  # degrees, to reach him
SMALL = 0.27  # how big a chess piece is, next to a man
RING = 0.37  # the chalk circle each piece stands in
# Seconds a page. Every other flip-book turns ten a second. Two of them end in a punch, which would jump at that.
PAGES = {"hold": 0.2, "freed": 1 / 30, "beaten": 1 / 30}


def near(bearing: float, away: float, up: float = 0.0) -> tuple[float, float, float]:
    """A spot round the stool. 135 degrees is straight in front of him."""
    turn = math.radians(bearing)
    return (SEAT.x + math.sin(turn) * away, SEAT.y - math.cos(turn) * away, up)


def beside(pose, bearing: float, away: float, off: float = 0.0):
    """A cornerman standing or kneeling there, turned to the man on the stool."""
    return put(pose, *near(bearing, away)[:2], bearing - 180 + off)


def helper(w: World, n: int, pose, t: float, phase: float) -> dict[str, Vector]:
    """He works quickly, and never quite keeps still."""
    busy = moves.alive(pose, t, 0.55, phase)
    return w.team[n].apply(busy)


class Padding:
    """A sleeve in his colour round the post. Bare, and as close as the camera gets, its pencil lines look like bricks."""

    def __init__(self):
        bm = bmesh.new()
        arena._tube(bm, [Vector((0, 0, z)) for z in (0.36, 1.49)], 0.10, 28)
        self.obj = arena._object("padding", bm, arena.PAD_B, arena.PAINT)
        self.obj.location = (-POST, -POST, 0)

    def meet(self, camera: tuple) -> None:
        """No thicker than the post until the camera is nearly there."""
        near = math.dist(camera[:2], (-POST, -POST))
        wide = 0.52 + 0.48 * go(-near, -1.7, -0.7)
        self.obj.scale = (wide, wide, 1)


def on_his_neck(w: World, pose, ice: team.Thing, his: dict[str, Vector]) -> dict[str, Vector]:
    """The second man keeps the ice where it is with his left hand."""
    at = his["chest"].lerp(his["head"], 0.34) + ON_HIS_NECK
    ice.put(at)
    return w.team[1].apply(reaches(w.team[1], pose, "left", at + 0.75 * ON_HIS_NECK))


class TheStool:
    """From the first bell: round from his side to his back, and the other man is already on his feet."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b", team=2)
        beat = w.beat("the_stool")
        self.start, self.end = beat.start, beat.end
        self.legs, self.up = beat.lines[1], beat.lines[1] + 1.5
        self.drink = w.cue("water")
        # His knee is out to the side, or it would go through the leg of the man on the stool.
        offers = replace(
            team.KNEELING, right=(0.44, -0.06, 0.98), right_fist=-62, left=(0.32, 0.26, 0.80),
            left_foot=(0.14, 0.33, 0),
        )  # fmt: skip
        self.kneels = beside(offers, 116, 0.72)
        # His other hand is on his own knee, clear of the man on the stool.
        self.leans = replace(team.BENDING, right=(0.12, -0.30, 0.66), right_elbow=(-0.8, -0.8, 0))
        self.path = Flight(
            (self.start, near(88, 2.15, 1.05), (-2.14, -2.36, 0.90), 38),
            (3.4, near(68, 2.05, 0.92), (-2.14, -2.30, 0.86), 38),
            (self.drink + 0.4, near(51, 2.45, 0.80), (-2.12, -2.24, 0.93), 36),  # to see him drink
            (self.legs + 0.5, near(34, 2.40, 0.46), (-2.08, -2.12, 0.60), 36),
            (self.up + 0.4, near(6, 1.95, 1.02), (-1.55, -1.30, 0.95), 35),
            (self.up + 2.2, near(-24, 1.62, 1.26), (-0.40, -0.20, 1.02), 35),
            (self.end, BEHIND_POST, (0.0, 0.0, 1.05), 40),
        )
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            arena.stool(SEAT * 1.02, FACING)
            self.bottle, self.ice, self.towel = team.bottle(), team.ice(), team.towel()
            self.padding = Padding()
            team.grips(w.team[0], "R")

    def spent(self, t: float, now: float) -> tuple[dict[str, Vector], float]:
        """His head is down, and one heel won't stay still. Also how far the water is on its way to him."""
        lift = go(t, self.drink - 0.5, self.drink + 0.4) * (
            1 - go(t, self.drink + 1.9, self.drink + 2.8)
        )
        shake = (
            5 * go(t, self.legs - 0.8, self.legs) * (1 - go(t, self.legs + 1.6, self.legs + 2.4))
        )
        slump = replace(
            moves.SEATED_BACK, chin=16 - 24 * lift, bend=4 - 8 * lift, tip=3, cock=5,
            right_heel=shake * (1.2 + math.sin(41 * now)), right_foot=(0.40, -0.23, 0),
        )  # fmt: skip
        sits = moves.panting(put(slump, SEAT.x, SEAT.y, FACING), now, 1.5, 0.0, 1.15)
        return self.world.men["b"].apply(sits), lift

    def frame(self, t: float) -> None:
        w, now = self.world, on_twos(t, 0.0)
        spots, lift = self.spent(t, now)
        # The other man can't wait.
        bounce = 0.05 * abs(math.sin(5.2 * now))
        eager = replace(
            moves.GUARD,
            left=(0.34, 0.20, 1.16),
            right=(0.22, -0.20, 1.18),
            hips=(0.02, 0, 0.80 + bounce),
        )
        w.men["a"].apply(moves.alive(southpaw(put(eager, 1.95, 1.95, -45)), now, 1.6))
        front = moves.alive(self.kneels, now, 0.55, 0.0)
        side = moves.alive(beside(self.leans, 214, 0.60, 8), now, 0.55, 1.9)
        if not w.bare:
            self.bottle.hold(self.drinks(w.team[0], front, spots, lift))
            leaning = on_his_neck(w, side, self.ice, spots)
            self.towel.put(
                leaning["shoulder.L"] + Vector((0, 0, 0.075)),
                Matrix.Rotation(math.radians(214 - 172), 3, "Z"),
            )
            self.padding.meet(self.path.between(t))
            w.crowd.move(now, 0.12)
        w.look(self.path.at(t))
        w.label("head_a", w.men["a"].apply(moves.alive(southpaw(put(eager, 1.95, 1.95, -45)), now, 1.6))["head"] + Vector((0, 0, 0.2)))  # fmt: skip

    def drinks(self, man, waits, his: dict[str, Vector], lift: float) -> Matrix:
        """The trainer's hand is closed round the bottle, and the spout goes to his mouth."""
        pose, lean = waits, 34 * lift
        if lift > 0.01:
            mouth = his["chin"] + MOUTH
            up = replace(waits, right=(0.50, -0.10, 1.22), right_fist=26, bend=waits.bend + LEANS)
            for _ in range(7):
                man.apply(up)
                gap = mouth - team.held_at(man, "R", 34) @ SPOUT
                a, s, hand = math.radians(up.facing), man.rig.scale[0], up.right
                across, back = gap.x * math.cos(a) + gap.y * math.sin(a), -gap.x * math.sin(a) + gap.y * math.cos(a)  # fmt: skip
                up = replace(up, right=(hand[0] - back / s, hand[1] + across / s, hand[2] + gap.z / s))  # fmt: skip
            pose = moves.mix(waits, up, lift)
        man.apply(pose)
        return team.held_at(man, "R", lean)

    def proof(self) -> dict:
        x, y = SEAT.x, SEAT.y
        start, end = (self.path.v[k][:2] for k in (0, -1))
        turn = [math.degrees(math.atan2(p[0] - x, -(p[1] - y))) for p in (start, end)]
        his, lift = self.spent(self.drink + 0.9, 0.0)
        trainer = team.cornerman("trainer", team.FIRST_NUMBER)  # nobody else is here to measure
        spout = self.drinks(trainer, self.kneels, his, lift) @ SPOUT
        return {
            "from_deg": turn[0],
            "to_deg": turn[1],
            "legs_apart_cm": min(
                apart_cm(trainer, f"leg.{a}", self.world.men["b"], f"leg.{b}")
                for a in "LR"
                for b in "LR"
            ),
            "water_to_mouth_cm": 100 * (spout - his["chin"] - MOUTH).length,
        }


class OneMinute:
    """1981, from a newspaper. The trainer talks, the camera swings into the ring, and it is the next round."""

    AT = Vector((-1.05, 1.80, 0))  # where the fight is, with one man's back to the ropes

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="other other2", team=3)
        beat = w.beat("one_minute")
        self.start, self.end = beat.start, beat.end
        self.swing = w.cue("time_starts")
        self.hurt, *_ = w.cues("punch_head", self.swing, self.end)
        self.finish = [*w.cues("punch_head", self.hurt + 0.1, self.end)]
        (self.ribs,) = w.cues("punch_body", self.swing, self.end)
        self.stopped = self.finish[-1] + 0.75
        self.fight = self.rounds()
        self.path = Flight(
            (self.start, BEHIND_POST, (0.0, 0.0, 1.05), 40),
            (self.start + 1.3, near(-76, 1.95, 1.12), (-2.20, -2.24, 0.90), 38, 0, 0.17),
            (self.start + 4.6, near(-126, 2.05, 1.00), (-2.16, -2.20, 0.86), 38, 0, 0.19),
            (self.swing - 0.2, near(-186, 2.35, 1.05), (-2.20, -2.24, 0.86), 38, 0, 0.19),
            (self.swing + 0.6, (-0.60, 0.05, 1.20), (-2.10, -0.30, 1.00), 34, 0, 0.12),
            (self.hurt - 0.1, (1.45, 0.95, 1.12), (-1.05, 1.85, 1.02), 36, 0, 0.25),
            (self.hurt + 0.7, (1.35, 1.05, 1.14), (-1.05, 1.98, 1.06), 36, 0, 0.25),
            (self.finish[-1], (1.25, 1.35, 1.16), (-1.05, 2.15, 1.04), 36, 0, 0.25),
            (self.finish[-1] + 1.3, (1.80, 1.34, 1.28), (-1.08, 2.14, 1.10), 35, 0, 0.25),
            (self.end, (1.66, 1.46, 1.28), (-1.08, 2.16, 1.10), 35, 0, 0.25),
        )
        if not w.bare:
            stage.light((3.2, -3.0, 6.0), 3.2, 0.26)
            arena.stool(SEAT * 1.02, FACING, bucket=0.50)  # clear of the second man's feet
            self.stool = bpy.data.objects["stool"]
            self.towel, self.padding = team.towel(), Padding()

    def rounds(self) -> Exchange:
        """Rounds thirteen and fourteen, run together. The man who was losing is slot "b"."""
        m, hurt, ribs = moves, self.hurt, self.ribs
        x = Exchange(
            self.world, self.swing - 1.0, 0.70, men={"a": "other2", "b": "other"}, ink={"a": 3, "b": 3},
            turn=90, both_orthodox=True,
        )  # fmt: skip
        x.key("b", self.swing, m.GUARD, -0.52)
        x.key("a", hurt - 0.4, m.GUARD, 0.52)
        x.throw("b", hurt, m.STRAIGHT, "R", -0.30, load=0.26, after=0.42, rest=-0.26)
        x.lands(hurt, "b", "R", (m.CAUGHT, 0.54, 0.0))
        x.key("a", hurt + 0.28, m.REELING, 0.66, 0.0, "settle")
        x.key("a", hurt + 1.0, m.BUCKLED, 0.84)
        first, last = self.finish
        x.throw("b", first, m.HOOK, "L", 0.10, load=0.24, after=0.16, rest=0.10)
        x.key("a", first - 0.2, replace(m.COVER, hips=(-0.05, 0, 0.71)), 0.88)
        x.key("a", first + 0.08, replace(m.COVER, hips=(-0.06, 0, 0.70), tip=-10, cock=-8), 0.90, 0, "settle")  # fmt: skip
        x.throw("b", ribs, m.BODY, "R", 0.10, load=0.12, after=0.14, rest=0.12)
        x.key("a", ribs + 0.06, replace(m.BUCKLED, bend=30), 0.90, 0, "settle")
        x.throw("b", last, m.HOOK, "L", 0.14, load=0.14, after=0.40, rest=0.10)
        x.lands(last, "b", "L", (replace(m.BUCKLED, bend=6, chin=-14, tip=8), 0.90, 0.0))
        x.key("a", last + 0.4, replace(m.BUCKLED, bend=-4, chin=-6), 0.94, 0.0, "settle")
        x.key("a", last + 1.4, replace(m.BUCKLED, bend=12, chin=20), 0.94)
        x.key("b", self.stopped + 0.35, m.GUARD, -0.16)
        x.key("b", self.stopped + 1.15, m.WON, -0.50)
        return x.ready()

    def frame(self, t: float) -> None:
        w, now = self.world, on_twos(t, self.hurt, 12.0)
        resting = t < self.swing + 0.45  # by now the stool is out of the picture
        if resting:
            tired = replace(moves.SEATED_BACK, chin=6, bend=2)
            w.men["other"].ring = HOME
            w.men["other"].apply(
                moves.panting(put(tired, SEAT.x, SEAT.y, FACING), now, 1.1, 0.0, 1.4)
            )
            w.men["other2"].rig.location.z = -900
            # He leans in and jabs a finger at the man on the stool.
            jab = max(0.0, math.sin(3.1 * now)) ** 3
            urgent = replace(
                team.KNEELING,
                bend=18 + 5 * jab,
                right=(0.46 + 0.09 * jab, -0.08, 1.12 + 0.05 * jab),
            )
            helper(w, 0, beside(urgent, 128, 0.88), now, 0.0) if w.team else None
            if w.team:
                side = helper(w, 1, beside(team.BENDING, 52, 0.62, -8), now, 1.9)
                self.towel.put(
                    side["shoulder.L"] + Vector((0, 0, 0.075)),
                    Matrix.Rotation(math.radians(60), 3, "Z"),
                )
                w.team[2].rig.location.z = -900
        else:
            for man in w.team:
                man.rig.location.z = -900
            self.towel.away()
            self.stool.hide_render = True
            self.fight.play(t, "", self.AT, calm=0.9, rate=12.0)
            self.referee(t, now)
        w.crowd.move(now, 0.10 + 0.85 * go(t, self.hurt, self.hurt + 0.9))
        w.look(self.path.at(t))
        if not w.bare:
            self.padding.meet(self.path.between(t))
        if t < self.swing + 0.5:  # it would hang in front of the lens as the camera comes in
            w.rings[0].ropes["W"].hide_render = True

    def referee(self, t: float, now: float) -> None:
        """He comes from the far side and steps in between them, facing us, and it is over."""
        man, began = self.world.team[2], self.stopped - 0.35
        if t < began:
            return
        a, b = (-2.55, 1.80), (-1.22, 2.30)
        walked = moves.walk(a, b, 1.9 * (now - began))
        waving = go(t, began + 0.55, began + 0.90)
        over = 0.5 + 0.5 * math.sin(7.5 * now)  # both arms cross above his head, and open again
        arms = replace(
            walked, facing=walked.facing + 12 * waving, bend=2,
            left=tuple(p + (q - p) * waving for p, q in zip(walked.left, (0.20, 0.42 - 0.50 * over, 1.80), strict=True)),
            right=tuple(p + (q - p) * waving for p, q in zip(walked.right, (0.28, -0.42 + 0.50 * over, 1.80), strict=True)),
            left_elbow=(1, 0.4, 0), right_elbow=(1, -0.4, 0), left_shoulder=(-4 * waving, 14 * waving), right_shoulder=(-4 * waving, 14 * waving),
        )  # fmt: skip
        man.apply(arms)

    def proof(self) -> dict:
        x = self.fight
        return {
            "right_to_chin_cm": x.gap_cm(self.hurt, "R", "b"),
            "last_left_to_chin_cm": x.gap_cm(self.finish[-1], "L", "b"),
            "left_foot_ahead_cm": 100 * (x.spots("b", self.swing)["foot.L"].y - x.spots("b", self.swing)["foot.R"].y),
            "other_left_foot_ahead_cm": 100 * (x.spots("a", self.swing)["foot.R"].y - x.spots("a", self.swing)["foot.L"].y),
        }  # fmt: skip


class Answers:
    """The three things a corner could tell him, each acted out by two men a hand high."""

    AWAY, APART = 1.12, 0.90  # from his stool, and from each other
    TURN = 135.0  # so that the viewer, in front of the stool, sees them from the side

    def __init__(self, world: World, *, hits: bool):
        self.w = world
        self.trade, self.cover = self._trade(), self._cover()
        self.freed, self.beaten = self._freed(), self._beaten()
        self.books: dict[str, list] = {}
        self.pieces: list[tuple] = []
        if world.bare:
            return
        self.small = {
            "a": Miniature(world.men["a"], put(southpaw(moves.GUARD), 0, 0, RIGHT)),
            "b": Miniature(world.men["b"], put(moves.GUARD, 0, 0, LEFT)),
        }
        self._hold()
        self._book("trade", self.trade, 16)
        self._book("cover", self.cover, 14)
        if hits:
            self._book("freed", self.freed, 37)
            self._book("beaten", self.beaten, 37)
        for joints in world.men.values():
            joints.rig.location.z = -900
        for n in range(3):
            pair = tuple(
                stand(self.books["cover"][0][k], tens, HOME) for k, tens in enumerate((2, 6))
            )
            for obj in pair:
                obj.scale, obj.rotation_euler = (SMALL,) * 3, (0, 0, math.radians(self.TURN))
                obj.visible_shadow = True
            self.pieces.append(pair)

    # --- What each piece does, written at full size ---------------------------------------------

    def _trade(self) -> Exchange:
        """Two: both of them throw, for ever."""
        x, m = Exchange(self.w, 0.0, 0.50), moves
        x.keys["a"], x.keys["b"] = [], []
        for t in (0.0, 1.6):
            x.key("a", t, m.GUARD, 0.52)
            x.key("b", t, m.GUARD, -0.46)
        x.throw("a", 0.5, m.STRAIGHT, "L", 0.34, 0.04, load=0.2, after=0.3, rest=0.50)
        x.blocked(0.5, "a", "L", (m.COVER, -0.48, 0.0), "glove.R")
        x.throw("b", 1.2, m.STRAIGHT, "R", -0.32, 0.0, load=0.2, after=0.3, rest=-0.46)
        x.blocked(1.2, "b", "R", (m.COVER, 0.54, 0.0), "glove.L")
        return x.ready()

    def _cover(self) -> Exchange:
        """Three: both hands up, whatever comes."""
        x, m = Exchange(self.w, 0.0, 0.50), moves
        x.keys["a"], x.keys["b"] = [], []
        for t in (0.0, 1.4):
            x.key("a", t, m.GUARD, 0.56)
            x.key("b", t, m.COVER, -0.50)
        for t, blow, glove, on in ((0.4, m.STRAIGHT, "L", "glove.R"), (1.0, m.JAB, "R", "glove.L")):
            x.throw("a", t, blow, glove, 0.40, 0.03, load=0.2, after=0.26, rest=0.54)
            x.blocked(
                t, "a", glove, (replace(m.COVER, bend=20, hips=(-0.07, 0, 0.755)), -0.52, 0.0), on
            )
            x.key("b", t + 0.2, m.COVER, -0.50, 0.0, "settle")
        return x.ready()

    def _freed(self) -> Exchange:
        """One, when he can't hold on any longer. The left hand gets out, and there is nothing in its way."""
        x, m = Exchange(self.w, 0.0, 0.50), moves
        x.keys["a"], x.keys["b"] = [], []
        x.key("a", 0.0, m.HELD, 0.34, 0.10)
        x.key("b", 0.0, m.HOLDING, -0.20, -0.10)
        x.key("b", 0.45, m.OPENED, -0.36, -0.02)
        x.throw("a", 0.8, m.STRAIGHT, "L", 0.36, 0.06, load=0.3, after=0.4, rest=0.46)
        x.lands(0.8, "a", "L", (m.CAUGHT, -0.46, 0.0))
        x.key("b", 1.2, m.REELING, -0.54, 0.0, "settle")
        return x.ready()

    def _beaten(self) -> Exchange:
        """Two, when he throws his own right hand. It leaves his chin, and the left goes past it."""
        x, m = Exchange(self.w, 0.0, 0.50), moves
        x.keys["a"], x.keys["b"] = [], []
        x.key("a", 0.0, m.GUARD, 0.52)
        x.key("b", 0.0, m.GUARD, -0.46)
        x.key("b", 0.5, m.COCKED, -0.44)
        x.throw("a", 0.8, m.STRAIGHT, "L", 0.36, 0.06, load=0.3, after=0.4, rest=0.46)
        x.lands(0.8, "a", "L", (replace(m.CAUGHT, right=(0.40, -0.26, 1.20)), -0.46, 0.0))
        x.key("b", 1.2, m.REELING, -0.54, 0.0, "settle")
        return x.ready()

    # --- Making the flip-books ------------------------------------------------------------------

    def _bake(self, poses: tuple) -> tuple:
        return tuple(self.small[who].page(pose) for who, pose in zip("ab", poses, strict=True))

    def _book(self, name: str, x: Exchange, pages: int) -> None:
        self.books[name] = [
            self._bake(tuple(x.tracks[who].at(k * PAGES.get(name, 0.1)) for who in "ab"))
            for k in range(pages)
        ]

    def _hold(self) -> None:
        """One: arms round him, swaying, and nothing happens."""
        self.books["hold"] = []
        for k in range(10):
            sway = math.sin(2 * math.pi * k / 10)
            held = replace(
                moves.HELD, tip=moves.HELD.tip + 3 * sway, bend=moves.HELD.bend + 2 * sway
            )
            holding = replace(
                moves.HOLDING, tip=moves.HOLDING.tip - 3 * sway, hips=(-0.11, 0.012 * sway, 0.775)
            )
            self.books["hold"].append(
                self._bake(
                    (put(southpaw(held), 0.34, 0.10, RIGHT), put(holding, -0.20, -0.10, LEFT))
                )
            )

    # --- On the canvas --------------------------------------------------------------------------

    def spot(self, n: int, x: float = 0.0, y: float = 0.0, z: float = 0.0) -> Vector:
        """A point beside piece `n`, in the piece's own full-size metres."""
        middle, turn = (
            Vector(near(FACING, self.AWAY)),
            Matrix.Rotation(math.radians(self.TURN), 3, "Z"),
        )
        return (
            middle
            + turn @ Vector(((n - 1) * self.APART, 0, 0))
            + SMALL * (turn @ Vector((x, y, z)))
        )

    def show(self, n: int, book: str, since: float, up: float, *, once: bool = False) -> None:
        """Turn piece `n` to the page for `since` seconds into that book. `up` from 0, under the canvas, to 1."""
        pages = self.books[book]
        page = int(max(0.0, since) / PAGES.get(book, 0.1) + 1e-4)
        page = min(page, len(pages) - 1) if once else page % len(pages)
        for obj, mesh in zip(self.pieces[n], pages[page], strict=True):
            obj.data = mesh
            obj.location = self.spot(n) + Vector((0, 0, -0.58 * (1 - up)))
            obj.hide_render = up <= 0

    def gaps(self) -> dict:
        cover = self.cover
        return {
            "one_left_to_chin_cm": self.freed.gap_cm(0.8),
            "two_left_to_chin_cm": self.beaten.gap_cm(0.8),
            "three_nearest_to_chin_cm": min(cover.gap_cm(0.4, "L"), cover.gap_cm(1.0, "R")),
        }


class YourCall:
    """Round to the front, where his trainer was. That place is the viewer's now."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b", team=2)
        call, pick = w.beat("your_call"), w.beat("pick_one")
        self.start, self.end = call.start, pick.end
        self.shown = call.lines[1:]
        self.pick, self.out = pick.lines[0], w.cue("clapper")
        self.answers = Answers(w, hits=False)
        self.path = Flight(
            (self.start, BEHIND_POST, (0.0, 0.0, 1.05), 40),
            (self.start + 1.4, near(-82, 1.95, 1.18), (-2.10, -2.24, 0.94), 36),
            (self.start + 2.9, near(-150, 2.45, 1.22), (-2.12, -2.20, 0.84), 33),
            (self.shown[0] - 0.2, near(-208, 3.55, 0.86), (-1.86, -1.86, 0.56), 31),
            (self.shown[2], near(-221, 3.62, 0.80), (-1.86, -1.86, 0.54), 31),
            (self.pick + 1.2, near(-226, 3.60, 0.80), (-1.86, -1.86, 0.54), 31),
            (self.out + 2.2, near(-234, 3.00, 0.90), (-2.02, -2.02, 0.70), 34),
            (self.end - 3.0, near(-250, 1.95, 1.08), (-2.32, -2.32, 1.00), 42),
            (self.end, near(-259, 1.62, 1.12), (-2.34, -2.34, 1.08), 46),
        )
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            arena.stool(SEAT * 1.02, FACING, bucket=0.50)  # clear of the second man's feet
            self.ice, self.towel, self.padding = team.ice(), team.towel(), Padding()

    def frame(self, t: float) -> None:
        w, now = self.world, on_twos(t, 0.0)
        # Twelve seconds of getting his breath back: the head comes up, and turns to whoever is asking.
        back = go(t, self.pick + 1.5, self.end - 1.0)
        pose = replace(moves.SEATED_BACK, chin=15 - 14 * back, bend=3 - 6 * back, tip=3 * (1 - back), cock=4 * (1 - back))  # fmt: skip
        spots = w.men["b"].apply(
            moves.panting(put(pose, SEAT.x, SEAT.y, FACING), now, 1.4 - 0.8 * back, 0.0, 1.3)
        )
        bounce = 0.05 * abs(math.sin(5.2 * now))
        eager = replace(
            moves.GUARD,
            left=(0.34, 0.20, 1.16),
            right=(0.22, -0.20, 1.18),
            hips=(0.02, 0, 0.80 + bounce),
        )
        w.men["a"].apply(moves.alive(southpaw(put(eager, 1.95, 1.95, -45)), now, 1.6))
        w.team[0].rig.location.z = -900
        self.second(now, spots)
        for n, (said, book) in enumerate(zip(self.shown, ("hold", "trade", "cover"), strict=True)):
            up = go(t, said + 0.15, said + 0.85)
            self.answers.show(n, book, now - said, up)
            stage.circle(
                self.answers.spot(n), RING, 0.024, 3, 0.85, drawn=clip((t - said + 0.45) / 0.8)
            )
            if t > said + 0.2:
                w.label(f"piece_{n}", self.answers.spot(n, 0, 0, 2.15))
        self.padding.meet(self.path.between(t))
        w.crowd.move(now, 0.10)
        w.look(self.path.at(t))
        w.label("stool", SEAT + Vector((0, 0, 1.45)))

    def second(self, now: float, his: dict) -> None:
        """Ice on his neck until the ten-second warning. Then he has to go."""
        w, leaves = self.world, self.out + 0.5
        bent = moves.alive(beside(team.BENDING, 44, 0.62, -8), now, 0.55, 1.9)
        up = go(now, leaves, leaves + 0.5)
        turn = 44 - 172
        if not up:
            side = on_his_neck(w, bent, self.ice, his)
        else:  # he straightens up as he turns to go
            walks = moves.walk(near(44, 0.62)[:2], near(82, 4.4)[:2], 1.5 * max(0.0, now - leaves - 0.25))  # fmt: skip
            round_ = (walks.facing - bent.facing + 180) % 360 - 180  # the short way
            side = w.team[1].apply(moves.mix(bent, replace(walks, facing=bent.facing + round_), up))
            turn += round_ * up
            self.ice.away()
        self.towel.put(
            side["shoulder.L"] + Vector((0, 0, 0.075)), Matrix.Rotation(math.radians(turn), 3, "Z")
        )

    def proof(self) -> dict:
        return self.answers.gaps()


class TwoDoors:
    """The bell. Two of the answers get him hit, and go. The camera ends on the third, as scene 7 will begin."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        beat = w.beat("two_doors")
        self.start, self.end = beat.start, beat.end
        self.road, self.last = beat.lines[2:]
        self.hit = w.cues("punch_head", self.start)[0]
        self.slides = w.cues("stool", self.start)[0]
        self.answers = Answers(w, hits=True)
        # The road each left hand takes, from where it waits to his chin.
        self.roads = [
            (x.spots("a", 0.5)["glove.L"].copy(), x.spots("b", 0.62)["chin"].copy())
            for x in (self.answers.freed, self.answers.beaten)
        ]
        close = self.answers.spot(2, 0.36, -3.01, 1.12)
        self.path = Flight(
            (self.start, near(-259, 1.62, 1.12), (-2.34, -2.34, 1.08), 46),
            (self.start + 2.0, near(-249, 3.75, 1.00), (-1.86, -1.86, 0.80), 27),
            (self.road - 0.4, near(-236, 3.55, 0.84), (-1.76, -1.76, 0.52), 29),
            (self.hit, near(-229, 3.45, 0.74), (-1.70, -1.70, 0.42), 30),
            (self.last - 0.1, near(-227, 3.40, 0.72), (-1.68, -1.68, 0.40), 30),
            (self.end - 0.15, tuple(close), tuple(self.answers.spot(2, -0.12, 0.04, 1.10)), 43),
            (self.end, tuple(close), tuple(self.answers.spot(2, -0.12, 0.04, 1.10)), 43),
        )
        s, m = self.start, moves
        self.rises = moves.Track([
            moves.Key(s + 0.25, put(replace(m.SEATED_BACK, chin=1, bend=-3), SEAT.x, SEAT.y, FACING)),
            moves.Key(s + 0.85, put(replace(m.SEATED, hips=(0.16, 0, 0.62), bend=34, left=(0.46, 0.22, 0.72), right=(0.46, -0.22, 0.71)), SEAT.x, SEAT.y, FACING)),
            moves.Key(s + 1.55, put(m.GUARD, SEAT.x + 0.10, SEAT.y + 0.10, FACING)),
            moves.Key(s + 2.3, put(m.SHELL, SEAT.x + 0.10, SEAT.y + 0.10, FACING)),
        ], w.scale("b"))  # fmt: skip
        if not w.bare:
            stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
            arena.stool(SEAT * 1.02, FACING)
            self.stool = bpy.data.objects["stool"]

    def frame(self, t: float) -> None:
        w, now = self.world, drawn_at(t, [self.hit])
        w.men["b"].apply(
            moves.alive(self.rises.at(now), now, go(t, self.start + 1.4, self.start + 2.2))
        )
        w.men["a"].rig.location.z = -900  # behind the camera
        gone = 1.7 * go(t, self.slides, self.slides + 0.6)
        self.stool.location = (-gone * 0.71, -gone * 0.71, 0)
        self.stool.hide_render = gone > 1.65
        sinks = 1 - go(t, self.last, self.last + 0.8)
        for n, (book, hit) in enumerate((("hold", "freed"), ("trade", "beaten"))):
            begun = now - (self.hit - 0.8)
            if begun < 0:
                self.answers.show(n, book, now, 1.0)
            else:
                self.answers.show(n, hit, begun, sinks, once=True)
            stage.circle(self.answers.spot(n), RING, 0.024, 3, 0.85 * sinks)
        self.answers.show(2, "cover", now - self.end + 0.7 + 1.4 * 12, 1.0)
        lit = go(t, self.last - 0.1, self.last + 0.5)
        stage.circle(self.answers.spot(2), RING, 0.024, 3, 0.85 * (1 - lit))
        stage.circle(self.answers.spot(2), RING, 0.034, 2, 0.95 * lit)
        w.crowd.move(now, 0.10 + 0.55 * go(t, self.start, self.start + 0.6) * (1 - go(t, self.start + 3.5, self.start + 5)))  # fmt: skip
        w.look(self.path.at(t))
        for n in range(3):
            w.label(f"piece_{n}", self.answers.spot(n, 0, 0, 2.15))
        for n, road in enumerate(self.roads):
            for name, p in zip(("from", "to"), road, strict=True):
                w.label(f"road_{name}_{n}", self.answers.spot(n, p.x, p.y, p.z))

    def proof(self) -> dict:
        return self.answers.gaps()


SHOTS = {
    "the_stool": TheStool,
    "one_minute": OneMinute,
    "your_call": YourCall,
    "two_doors": TwoDoors,
}
