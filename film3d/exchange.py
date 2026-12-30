"""Two men trading punches for a few seconds, written once and played in any ring, at any speed, forwards or back.

Slot A is written as a southpaw and slot B as an orthodox man. Each blow has one time, and one place it goes.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import replace
from itertools import pairwise

import moves
import stage
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from moves import Key, Track, alive, go, southpaw
from pose import Joints, Pose, land, mix
from shoot import World

LEFT, RIGHT = 90, -90  # which way a man faces: the one on the left looks right
SEEN = 0.05  # how long one that hits nothing stays out, so that it is seen at its full length
STAYS = 0.085  # how long a fist stays where it landed, in seconds: one more drawing. Without it a punch looks short
WAITS = 0.06  # how long before a blow he starts to feel it. Any longer, and his head leaves before the fist arrives


def put(pose, x: float, y: float, facing: float):
    return replace(pose, at=(x, y), facing=facing)


def on_twos(t: float, hit: float, rate: float = 15.0) -> float:
    """The men are redrawn half as often as the camera moves, and always exactly on the blow."""
    return hit + round((t - hit) * rate) / rate


def drawn_at(t: float, blows: Iterable[float], rate: float = 15.0) -> float:
    """`on_twos`, counted from the nearest blow. A fist is across before two drawings are up, and seems to jump. So around
    a blow every picture in the film gets a drawing of its own, and the fist is seen on its way there and back."""
    near = min(blows, key=lambda b: abs(b - t), default=0.0)
    if -0.24 < t - near < 0.30:
        # A blow half way between two pictures is drawn in the first of them. Rounding would leave it out of both.
        return near + math.floor((t - near) * 30.0 + 0.5 + 1e-6) / 30.0
    return on_twos(t, near, rate)


def reaches(joints: Joints, pose: Pose, side: str, target: Vector) -> Pose:
    """He stays where he is, and only that glove goes to the target."""
    glove = "glove.L" if side == "left" else "glove.R"
    s = joints.rig.scale[0]
    for _ in range(14):
        gap = target - joints.apply(pose)[glove]
        if gap.length < 0.002:
            break
        a = math.radians(pose.facing)
        side_ways, back = gap.x * math.cos(a) + gap.y * math.sin(a), -gap.x * math.sin(a) + gap.y * math.cos(a)  # fmt: skip
        hand = getattr(pose, side)
        pose = replace(
            pose, **{side: (hand[0] - back / s, hand[1] + side_ways / s, hand[2] + gap.z / s)}
        )
    return pose


LIMBS = {"arm": ("upper_arm", "forearm", "hand"), "leg": ("thigh", "shin", "foot")}


def apart_cm(one: Joints, his: str, other: Joints, its: str) -> float:
    """How close two limbs come as both men stand now, bone to bone. An arm is about 5 cm thick each way, a leg about 7."""

    def along(man: Joints, limb: str) -> list[Vector]:
        kind, side = limb.split(".")
        ends = [man.rig.matrix_world @ man.placed[f"{b}.{side}"].translation for b in LIMBS[kind]]
        return [p.lerp(q, k / 12) for p, q in pairwise(ends) for k in range(13)]

    stage.bpy.context.view_layer.update()
    return 100 * min((p - q).length for p in along(one, his) for q in along(other, its))


def meets(
    by: tuple[Joints, list[Key]],
    on: tuple[Joints, list[Key]],
    t: float,
    side: str,
    *,
    chin: bool = True,
    long: float | None = None,
    aside: Vector | None = None,
) -> None:
    """Make a blow look as if it met something: he feels it only when it is there, and the fist stays a moment.

    `by` and `on` are each man and his movements, in order. `chin` is false for a blow that stops on a glove, `long` is
    for a fist that goes back with him, and `aside` for one that lands beside the middle of his chin.
    """
    (him, his), (target, hit) = by, on
    n = next(i for i, k in enumerate(hit) if k.t == t)
    before = hit[n - 1]
    if before.t < t - WAITS - 0.02:
        ready = replace(mix(before.pose, hit[n].pose, 0.08), at=hit[n].pose.at)
        hit.insert(n, Key(t - WAITS, ready))
        n += 1
    blow = next(i for i, k in enumerate(his) if k.t == t)
    if long is None:
        nexts = [keys[i + 1].t for keys, i in ((hit, n), (his, blow)) if i + 1 < len(keys)]
        long = min([STAYS, *(0.55 * (u - t) for u in nexts)])
        if n + 1 < len(hit):
            hit.insert(n + 1, Key(t + long, mix(hit[n].pose, hit[n + 1].pose, 0.15), "even"))
    stays = his[blow].pose
    if chin:
        after = Track(hit, target.rig.scale[0]).at(t + long)
        stays = reaches(him, stays, side, target.apply(after)["chin"] + (aside or Vector()))
    his.insert(blow + 1, Key(t + long, stays, "even"))


class Exchange:
    """Two men trading for a few seconds. Each blow is written once, with where it goes.

    `men` says who plays each part, when a real fight has a third man in it. `ink` is the colour of each man's strokes.
    `turn` swings the whole fight round, in degrees. `both_orthodox` is for a real fight with no southpaw in it.
    """

    def __init__(
        self,
        world: World,
        start: float,
        gap: float = 0.62,
        *,
        men: dict[str, str] | None = None,
        ink: dict[str, int] | None = None,
        turn: float = 0.0,
        both_orthodox: bool = False,
    ):
        self.w, self.start = world, start
        self.turn, self.both_orthodox = turn, both_orthodox
        self.men, self.ink = men or {"a": "a", "b": "b"}, ink or {"a": 1, "b": 2}
        self.keys = {
            "a": [Key(start, self._place("a", moves.GUARD, gap, 0.03))],
            "b": [Key(start, self._place("b", moves.SHELL, -gap + 0.06, 0.0))],
        }
        self.blows: list[tuple[float, str, str]] = []  # when, who, which glove
        self.landed: list[tuple[float, str, Vector]] = []  # when, who by, where
        self.stopped: list[tuple[float, str]] = []  # the same, for blows that hit a glove
        self.follows: dict[tuple[float, str], float] = {}  # a fist that goes with him for longer
        self.aside: dict[
            tuple[float, str], Vector
        ] = {}  # where a hook lands, from the middle of his chin
        self.met = False

    def _place(self, who: str, pose, x: float, y: float):
        """In his own stance, facing the other man, with the whole fight turned if it was asked for."""
        pose = southpaw(pose) if who == "a" and not self.both_orthodox else pose
        c, s = math.cos(math.radians(self.turn)), math.sin(math.radians(self.turn))
        return put(pose, x * c - y * s, x * s + y * c, (RIGHT if who == "a" else LEFT) + self.turn)

    def key(self, who: str, t: float, pose, x: float, y: float = 0.0, ease: str = "smooth") -> None:
        self.keys[who].append(Key(t, self._place(who, pose, x, y), ease))

    def throw(
        self,
        who: str,
        t: float,
        blow,
        glove: str,
        x: float,
        y: float = 0.0,
        *,
        back=moves.GUARD,
        rest: float | None = None,
        load: float = 0.20,
        after: float = 0.34,
        wind: Pose | None = None,
    ) -> None:
        """Gather, throw, and come back. `glove` is his own left or right hand."""
        # Before a hook, the shoulder it comes from goes back. Before anything else, the back hand does.
        round_the_side = blow.left_elbow[0] > 0.1
        wind = wind or (moves.WOUND if round_the_side else moves.COCKED)
        away = 0.10 if who == "a" else -0.10
        self.key(who, t - load, wind, x + away * 0.6, y)
        self.key(who, t, blow, x, y, "snap")
        self.key(who, t + after, back, x + away if rest is None else rest, y, "settle")
        self.blows.append((t, who, glove))

    def lands(self, t: float, who: str, glove: str, hurt, *, jaw: float = 0.0) -> None:
        """Make the blow already thrown at `t` finish exactly on the other man's chin.

        A hook comes from the side. Aimed at the front of his chin, the glove goes through his jaw to get there, so `jaw`
        is how far short of it, along his own forearm, the glove stops: on the near side of the jaw. A straight one seen in slow
        motion needs a little of it too.
        """
        other = "b" if who == "a" else "a"
        self.key(other, t, *hurt, "snap")
        chin = self.w.men[self.men[other]].apply(self.keys[other][-1].pose)["chin"]
        n = next(i for i, k in enumerate(self.keys[who]) if k.t == t)
        man, side = self.w.men[self.men[who]], "left" if glove == "L" else "right"
        pose = land(man, self.keys[who][n].pose, side, chin)
        if jaw:
            spots = man.apply(pose)
            along = (spots[f"glove.{glove}"] - spots[f"elbow.{glove}"]).normalized()
            self.aside[t, who] = along * -jaw
            pose = land(man, pose, side, chin - along * jaw)
        self.keys[who][n] = replace(self.keys[who][n], pose=pose)
        self.landed.append((t, who, chin))

    def blocked(self, t: float, who: str, glove: str, guard, on: str, short: float = 0.085) -> None:
        """Make the blow already thrown at `t` finish on the other man's glove or arm instead. `on` names the spot.

        `short` is how far before the middle of it the fist stops.
        """
        other = "b" if who == "a" else "a"
        self.key(other, t, *guard, "snap")
        spot = self.w.men[self.men[other]].apply(self.keys[other][-1].pose)[on]
        n = next(i for i, k in enumerate(self.keys[who]) if k.t == t)
        before = self.w.men[self.men[who]].apply(self.keys[who][n].pose)
        side = "left" if glove == "L" else "right"
        # Two gloves meet, not two fists.
        back = (spot - before[f"shoulder.{glove}"]).normalized() * short
        pose = land(self.w.men[self.men[who]], self.keys[who][n].pose, side, spot - back)
        self.keys[who][n] = replace(self.keys[who][n], pose=pose)
        self.stopped.append((t, who))

    def follow(self, t: float, who: str, long: float) -> None:
        """This time the fist goes back with his head for as long as `long`, as when all of a man is behind it."""
        self.follows[t, who] = long

    def ready(self) -> Exchange:
        self._ordered()
        if not self.met:
            for t, who in [(t, who) for t, who, _ in self.landed] + self.stopped:
                if (t, "ab".replace(who, "")) not in [(at, by) for at, by, _ in self.landed]:
                    self._meets(t, who)  # two that land together have nowhere to go
            for t, who, _ in self.blows:
                if (t, who) not in [(at, by) for at, by, *_ in [*self.landed, *self.stopped]]:
                    self._stays_out(t, who)
            self._ordered()
            self.met = True
        return self

    def _ordered(self) -> None:
        self.keys = {who: sorted(keys, key=lambda k: k.t) for who, keys in self.keys.items()}
        self.tracks = {
            who: Track(keys, self.w.scale(self.men[who])) for who, keys in self.keys.items()
        }

    def _stays_out(self, t: float, who: str) -> None:
        keys = self.keys[who]
        n = next(i for i, k in enumerate(keys) if k.t == t)
        if n + 1 < len(keys):
            keys.insert(n + 1, Key(t + min(SEEN, 0.45 * (keys[n + 1].t - t)), keys[n].pose, "even"))

    def _meets(self, t: float, who: str) -> None:
        other = "ab".replace(who, "")
        meets(
            (self.w.men[self.men[who]], self.keys[who]),
            (self.w.men[self.men[other]], self.keys[other]),
            t,
            "left" if (t, who, "L") in self.blows else "right",
            chin=(t, who) not in self.stopped,
            long=self.follows.get((t, who)),
            aside=self.aside.get((t, who)),
        )

    def gap_cm(self, t: float, glove: str = "L", who: str = "a") -> float:
        """How far that glove is from the other man's chin at that moment, or from the side of his jaw for a hook that lands there."""
        other = "b" if who == "a" else "a"
        spot = self.spots(other, t)["chin"] + self.aside.get((t, who), Vector())
        return 100 * (self.spots(who, t)[f"glove.{glove}"] - spot).length

    def sinks_cm(self, t: float, glove: str, who: str) -> float:
        """How deep that glove is in the other man's head. A few centimetres is a glove giving way. More is a glove inside him."""
        man, other = (self.w.men[self.men[w]] for w in (who, "b" if who == "a" else "a"))
        self.spots(who, t), self.spots("b" if who == "a" else "a", t)
        stage.bpy.context.view_layer.update()
        objects = stage.bpy.data.objects
        head, fist = (objects[next(p for p in m.rig["parts"] if p.endswith(end))]
                      for m, end in ((other, "_head"), (man, f"_glove.{glove}")))  # fmt: skip
        rest = other.rig.data.bones["head"].matrix_local.inverted()
        skin = BVHTree.FromPolygons(
            [rest @ v.co for v in head.data.vertices], [p.vertices[:] for p in head.data.polygons]
        )
        back = (other.rig.matrix_world @ other.rig.pose.bones["head"].matrix).inverted()
        deepest = 0.0
        for v in fist.data.vertices:
            at = back @ fist.matrix_world @ v.co
            near, out, _, far = skin.find_nearest(at)
            if (at - near).dot(out) < 0:
                deepest = max(deepest, far)
        return 100 * deepest

    def spots(self, who: str, t: float) -> dict[str, Vector]:
        """Where his chin, gloves and feet are at that moment."""
        return self.w.men[self.men[who]].apply(self.tracks[who].at(t))

    def drawn(self, t: float, rate: float = 15.0) -> float:
        """The moment both men are drawn at. For a shot that needs to know it too, and then plays with `twos=False`."""
        return drawn_at(t, [b[0] for b in self.blows] or [self.start], rate)

    def play(
        self,
        now: float,
        pair: str,
        at: Vector,
        *,
        calm: float = 1.0,
        held: float | None = None,
        twos: bool = True,
        rate: float = 15.0,
    ) -> dict[str, dict[str, Vector]]:
        """Set both men, and the strokes, drops and rays that go with it. `pair` is "" or "2".

        `held` is how long time has stood still at `now`. `twos` redraws the men half as often as the camera moves,
        or `rate` times a second, but every time around a blow, and always exactly on it. Returns where each man's chin, gloves and feet are.
        """
        w, still = self.w, held is not None
        if twos and not still:
            now = self.drawn(now, rate)
        spots = {}
        for who in "ab":
            w.men[self.men[who] + pair].ring = at
        for when, who, glove in self.blows:
            if when - 0.14 < now < when + 0.03 or (still and when == now):
                self._trail(who, pair, glove, now, back=0.11 if still else 0.16)
        for who, phase in (("a", 0.0), ("b", 1.3)):
            pose = self.tracks[who].at(now)
            spots[who] = w.men[self.men[who] + pair].apply(
                pose if still else alive(pose, now, calm, phase)
            )
        for when, who, chin in self.landed:
            age = now - when
            way = math.radians(self.turn + (180 if who == "a" else 0))
            spot, away = chin + at, Vector((math.cos(way), math.sin(way), 0))
            if 0 <= age < 0.55:
                flown = 0.055 + (0.010 * held if still else age)
                stage.sweat(
                    spot + Vector((0, 0, 0.05)), away + Vector((0, 0, 0.6)), flown, count=40
                )
            if 0 <= age < 0.13:
                since = held if still else age
                stage.burst(
                    spot,
                    away + Vector((0, 0, 0.25)),
                    0.55 + 0.45 * go(since, 0, 0.12),
                    colour=self.ink[who],
                )
        return spots

    def _trail(self, who: str, pair: str, glove: str, now: float, back: float) -> None:
        joints, track = self.w.men[self.men[who] + pair], self.tracks[who]
        path = [
            joints.apply(track.at(now - back * k / 9))[f"glove.{glove}"] for k in range(9, -1, -1)
        ]
        kept, aim = [path[-1]], path[-1] - path[-3]
        for spot in reversed(path[:-1]):
            if (kept[-1] - spot).dot(aim) < 0.8 * (kept[-1] - spot).length * aim.length:
                break
            if (spot - kept[-1]).length > 0.03:
                kept.append(spot)
        if len(kept) >= 3 and sum((q - p).length for p, q in pairwise(kept)) > 0.34:
            stage.trail(kept[::-1], self.ink[who], lines=7, spread=0.035)
