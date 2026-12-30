"""An imagined fight, cut like a highlight reel: short pieces, each with its own men, camera and clock.

Every move in it is one of these two men's own, from a real fight named in the scene file. Nothing here says who wins.
Slot A is a southpaw and slot B an orthodox man, as everywhere else.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from dataclasses import replace
from itertools import pairwise

import moves
import stage
from blows import digs, on_skin, shaken
from exchange import STAYS, Exchange, reaches
from mathutils import Vector
from moves import Key, go
from pose import Pose, mix
from shoot import CameraPath, World

HOME = Vector((0, 0, 0))

# --- Things these two do that nobody has done in the film so far (all written for an orthodox man) -----------------

APART = replace(  # his gloves, just before he claps them together
    moves.GUARD, bend=11, chin=6, left=(0.33, 0.215, 1.29), right=(0.31, -0.205, 1.30),
    left_elbow=(-0.1, 0.8, -0.8), right_elbow=(-0.1, -0.8, -0.8), left_fist=-25, right_fist=-20,
)  # fmt: skip
TOGETHER = replace(APART, left=(0.345, 0.054, 1.31), right=(0.340, -0.050, 1.31), bend=14)
LEANS_IN = replace(  # chin over his front knee: go on, jab it
    moves.SHELL, hips=(0.13, 0, 0.765), bend=25, twist=-14, chin=2, look=50, right=(0.27, -0.09, 1.30),
    left=(0.33, -0.03, 0.98),
)  # fmt: skip
LEANS_BACK = replace(  # the same feet, and his head is no longer there
    moves.SHELL, hips=(-0.20, 0, 0.765), bend=-27, twist=-18, chin=26, look=60, right=(0.04, -0.09, 1.30),
    left=(0.20, -0.02, 1.00), right_heel=0,
)  # fmt: skip
OVER_THE_TOP = replace(moves.STRAIGHT, bend=17, tip=-4, hips=(0.17, -0.02, 0.775))
COME_ON = replace(  # both gloves low and open: is that all?
    moves.GUARD, hips=(0.03, 0, 0.815), hips_turn=-20, bend=9, twist=-8, chin=-9, look=22,
    left=(0.42, 0.25, 1.00), right=(0.36, -0.27, 1.02), left_elbow=(-0.3, 0.6, -1), right_elbow=(-0.3, -0.6, -1),
    left_fist=-30, right_fist=-30,
)  # fmt: skip
COME_ON_UP = replace(COME_ON, left=(0.29, 0.21, 1.28), right=(0.25, -0.23, 1.30), chin=-13, bend=6)
SNAPPED = replace(moves.CAUGHT, chin=-27, bend=-13, cock=-6)  # his head goes straight back
ON_THE_ROPES = replace(  # he gives with them, and lets them have his weight
    moves.COVER, hips=(-0.13, 0, 0.765), bend=5, chin=24, twist=-8, left=(0.26, 0.08, 1.40), right=(0.24, -0.08, 1.42),
)  # fmt: skip
ROCKED = replace(
    ON_THE_ROPES, bend=-1, chin=-4, cock=7, left=(0.31, 0.16, 1.24), right=(0.25, -0.13, 1.28)
)
SMOTHERS = replace(moves.HOLDING, hips=(-0.04, 0, 0.765), bend=24)
CHARGES = replace(  # head down, all his weight in front of his feet
    moves.COCKED, hips=(0.17, 0, 0.725), bend=30, chin=-10, right=(0.40, -0.26, 1.14), left=(0.60, 0.13, 1.24),
)  # fmt: skip
TURNED_ROUND = replace(  # it catches him on his way in, and turns his head
    moves.CAUGHT, hips=(0.08, 0, 0.77), bend=9, tip=-9, chin=-12, look=-30, cock=16,
    left=(0.20, 0.30, 1.12), right=(0.20, -0.22, 1.08),
)  # fmt: skip
STUMBLES = replace(  # his feet are behind him, and nothing is holding him up
    moves.BUCKLED, hips=(0.10, 0, 0.70), bend=36, chin=-12, tip=8, left=(0.56, 0.22, 1.02), right=(0.50, -0.24, 0.98),
    left_foot=(0.26, 0.17, 0), right_foot=(-0.44, -0.20, 0), right_heel=44,
)  # fmt: skip
SAVED = replace(  # the corner is what holds him up
    STUMBLES, hips=(0.02, 0, 0.76), bend=20, chin=6, tip=3, left=(0.42, 0.34, 1.26), right=(0.42, -0.32, 1.24),
    left_elbow=(-0.2, 1, -0.4), right_elbow=(-0.2, -1, -0.4), right_foot=(-0.30, -0.20, 0),
)  # fmt: skip
SPLIT_GUARD = replace(moves.COVER, left=(0.28, 0.135, 1.36), right=(0.26, -0.13, 1.38), bend=12, chin=17)  # fmt: skip
SQUARE_ON = replace(moves.COVER, bend=14, chin=18, hips=(-0.05, 0, 0.775))
IN_THE_CORNER = replace(ON_THE_ROPES, hips=(-0.10, 0, 0.735), bend=13, chin=26, hips_turn=-20)
SHAKEN_THERE = replace(
    IN_THE_CORNER, bend=4, chin=0, cock=8, left=(0.31, 0.15, 1.27), right=(0.25, -0.14, 1.27)
)
STAGGERS = replace(moves.BUCKLED, hips=(-0.08, 0.03, 0.70), bend=4, chin=-6, cock=-12, tip=-7)
ARMS_ROUND = replace(moves.HOLDING, hips=(0.0, 0, 0.83), bend=11, right_foot=(-0.20, -0.17, 0), right_heel=6, chin=14)  # fmt: skip


class Clock:
    """The fight's own time, from the film's. Straight between (film, fight) stops, and flat while time stands still."""

    def __init__(self, *stops: tuple[float, float]):
        self.stops = stops

    def at(self, t: float) -> tuple[float, float | None]:
        """When it is in the fight, and how long it has been standing still."""
        if t < self.stops[0][0]:
            return self.stops[0][1] + t - self.stops[0][0], None
        for (t0, n0), (t1, n1) in pairwise(self.stops):
            if t < t1:
                return (n0, t - t0) if n1 == n0 else (n0 + (n1 - n0) * (t - t0) / (t1 - t0), None)
        return self.stops[-1][1] + t - self.stops[-1][0], None

    def rate(self, t: float) -> float:
        return (self.at(t + 0.02)[0] - self.at(t - 0.02)[0]) / 0.04


class Piece:
    """A few seconds of it: two men trading, one camera move, and how time runs."""

    def __init__(
        self,
        start: float,
        end: float,
        fight: Exchange,
        path: CameraPath,
        *,
        clock: Clock | None = None,
        at: Vector = HOME,
        bodies: Iterable[tuple[float, Vector]] = (),
        shake: float = 0.035,
        through_ropes: bool = False,
        loud: float = 0.55,
    ):
        self.start, self.end, self.fight, self.path = start, end, fight.ready(), path
        self.clock, self.at = clock or Clock((start, start)), at
        self.bodies, self.shake = list(bodies), shake
        self.through_ropes, self.loud = through_ropes, loud
        self.after: Callable[[float], None] | None = None

    def frame(self, w: World, t: float, on_film: list[float]) -> dict[str, dict[str, Vector]]:
        x = self.fight
        now, held = self.clock.at(t)
        if (
            held is None and self.clock.rate(t) > 0.8
        ):  # redrawn half as often, and always exactly on a blow
            now = x.drawn(now)
        spots = x.play(now, "", self.at, calm=0.9, held=held, twos=False)
        for when, ribs in self.bodies:
            age = now - when
            if 0 <= age < 0.10:
                away = Vector((math.cos(math.radians(x.turn + 180)), math.sin(math.radians(x.turn + 180)), 0.1))  # fmt: skip
                stage.burst(ribs + self.at, away, 0.20 + 0.18 * go(age, 0, 0.12), colour=x.ink["a"])
            if 0 <= age < 0.5:
                stage.sweat(ribs + self.at + Vector((0.02, -0.03, 0.03)), Vector((0.8, 0.3, 0.75)), 0.05 + age, count=34)  # fmt: skip
        # A burst is over in a moment, however slowly the fight is running.
        rate = self.clock.rate(t)
        if held is None and rate < 0.8 and any(0.14 * rate < now - b[0] < 0.2 for b in x.landed):
            stage.wipe("burst")
        w.clear_ropes = not self.through_ropes
        for ring in w.rings:
            if self.through_ropes:
                for rope in ring.ropes.values():
                    rope.hide_render = False
        w.crowd.move(now, self.loud)
        shot = self.path.at(t)
        shot.aim = tuple(Vector(shot.aim) + shaken(t, on_film, self.shake))
        w.look(shot)
        return spots


def both_at_once(x: Exchange, t: float, a_at: float, b_at: float) -> None:
    """The last thing the bell hears: his left and the other man's right, each on the other's chin."""
    m = moves
    him, other = x.w.men[x.men["a"]], x.w.men[x.men["b"]]
    # Two straight arms on one line would go through each other. So his goes over the top, and the other man's comes under it.
    # Neither shoulder comes up to the chin, because that is where the other man's glove lands.
    level = replace(m.STRAIGHT, bend=9, chin=4, right_shoulder=(0, 0))
    his = x._place("a", replace(level, right_elbow=(-0.2, -0.5, 1.0)), a_at, 0.05)
    back = x._place("b", replace(level, right_elbow=(-0.2, -0.3, -1.0)), b_at, 0.09)
    for _ in range(4):
        his = reaches(him, his, "left", other.apply(back)["chin"])
        back = reaches(other, back, "right", him.apply(his)["chin"])
    for who, pose, glove, wind, at in (("a", his, "L", m.COCKED, a_at + 0.05), ("b", back, "R", m.COCKED, b_at - 0.05)):  # fmt: skip
        x.key(who, t - 0.18, wind, at, 0.0)
        x.keys[who] += [Key(t, pose, "snap"), Key(t + STAYS, pose, "even")]
        x.blows.append((t, who, glove))
    x.landed += [(t, "a", other.apply(back)["chin"]), (t, "b", him.apply(his)["chin"])]


BLOWS = {
    "left": (moves.STRAIGHT, "L"),
    "right": (moves.HOOK, "R"),
    "jab": (moves.JAB, "R"),
}  # slot A's, by the hand he throws them with
HIS = {
    "right": (moves.STRAIGHT, "R"),
    "left": (moves.HOOK, "L"),
    "jab": (moves.JAB, "L"),
}  # slot B's


def flurry(
    x: Exchange,
    who: str,
    blows: list[tuple[float, str, str]],
    *,
    at: float,
    other: float,
    guard: Pose,
    hurt: Pose,
    gives: float = 0.0,
    lean: float = 1.0,
    trading: bool = False,
) -> list[tuple[float, Vector]]:
    """Punches as fast as he can throw them. Each is (when, which, what it does): "guard", "chin" or "ribs".

    `at` and `other` are where the two men stand, `gives` how far the second is moved by the whole of it. When they are
    `trading`, a man who is hit goes straight into his own punch, with no time to put his hands up first.
    Returns the ones that went to the body, and where.
    """
    out, target = [], "b" if who == "a" else "a"
    for n, (t, which, does) in enumerate(blows):
        moved = gives * n / max(1, len(blows) - 1)
        mine, his = at + moved, other + moved
        near = min([abs(t - o[0]) for o in blows if o[0] != t] or [0.6])
        load, after = min(0.11 if trading else 0.16, 0.46 * near), min(0.15, 0.44 * near)
        side = 0.035 * (-1) ** n * lean
        if does == "ribs":
            out.append((t, digs(x, t, mine - 0.02, his, load=load)))
            continue
        blow, glove = (BLOWS if who == "a" else HIS)[which]
        if trading and does == "guard" and blow is moves.STRAIGHT:
            blow = (
                moves.BACK_HOOK
            )  # hands held up are closer than a chin: no room for a straight arm
        blow = replace(blow, tip=blow.tip + 5 * lean * (-1) ** n)
        x.throw(who, t, blow, glove, mine, 0.03 + side, load=load, after=after, rest=mine + (0.05 if who == "a" else -0.05))  # fmt: skip
        if does == "chin":
            x.lands(t, who, glove, (hurt, his, 0.0))
            if not trading:
                x.key(target, t + min(0.16, 0.5 * near), guard, his, 0.0, "settle")
        else:
            on = "glove.R" if which == "left" else "glove.L"
            on = on if who == "a" else ("glove.R" if which == "right" else "glove.L")
            x.blocked(t, who, glove, (replace(guard, bend=guard.bend + 3), his, 0.0), on, 0.05)
    return out


def rib_gap(x: Exchange, t: float) -> float:
    """How far the left glove is from his skin, in centimetres."""
    spot = x.spots("a", t)["glove.L"]
    x.spots("b", t)
    return 100 * on_skin(x.w.men[x.men["b"]], spot)[1]


def halfway(a: Pose, b: Pose, k: float = 0.5) -> Pose:
    return mix(a, b, k)
