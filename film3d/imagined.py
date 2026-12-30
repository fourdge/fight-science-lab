"""Two nights that never happened, cut like highlight reels. Each is one possible night, and proves nothing.

Every move in them is one of these two men's own, from a real fight named beside it in the scene file, and every blow
is timed by the sound it makes. Both men are in their peak, both have great moments, and both are standing at the end.
Slot A is the southpaw, slot B the orthodox man.
"""

from __future__ import annotations

import math
from dataclasses import replace

import arena
import highlights as hl
import moves
import stage
from exchange import LEFT, RIGHT, Exchange, apart_cm, put
from highlights import Clock, Piece, flurry
from mathutils import Vector
from moves import Key, go, southpaw
from shoot import CameraPath, World, view
from sky import Sky, SmallRings

HOME = Vector((0, 0, 0))
PUNCHES = ("punch_head", "punch_body", "punch_blocked", "punch_miss", "punch_jab")


class Clip:
    """Twenty-two seconds, seven pieces. Both men are in their peak, and both are still up at the end."""

    beat_id = ""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        assert w.southpaw("a") and not w.southpaw("b"), "written for a southpaw in slot A"
        beat = w.beat(self.beat_id)
        self.start, self.end = beat.start, beat.end
        self.heard = sorted(
            (c["at"], c["sound"]) for c in w.scene["sounds"] if c["sound"] in PUNCHES and beat.start <= c["at"] < beat.end
        )  # fmt: skip
        self.pieces = self.cut()
        if not w.bare:
            stage.light((-3.4, -2.8, 5.8), 3.2, 0.25)
            arena.lights()
            self.scenery()

    def scenery(self) -> None:
        """Anything more than a ring and a crowd."""

    def cut(self) -> list[Piece]:
        raise NotImplementedError

    def during(self, start: float, end: float) -> list[float]:
        """When each punch in that stretch is heard, from the start of the clip."""
        return [t for t, _ in self.heard if self.start + start <= t < self.start + end]

    def sounds_in(self, start: float, end: float) -> list[tuple[float, str]]:
        return [(t, s) for t, s in self.heard if self.start + start <= t < self.start + end]

    def piece_at(self, t: float) -> Piece:
        return next((p for p in self.pieces if t < p.end), self.pieces[-1])

    def frame(self, t: float) -> None:
        self.show(self.piece_at(t), t)

    def show(self, piece: Piece, t: float) -> None:
        felt = [h for h, s in self.heard if s in ("punch_head", "punch_body")]
        spots = piece.frame(self.world, t, felt)
        for who in "ab":
            self.world.label(f"head_{who}", spots[who]["head"] + Vector((0, 0, 0.20)))

    def proof(self) -> dict:
        """Every punch we hear, measured at the moment we hear it, and how each man held up."""
        out: dict = {"seconds": round(self.end - self.start, 3), "chin_cm": [], "ribs_cm": [], "kept_off_chin_cm": [],
                     "taps_cm": [], "held_in_cm": [], "arms_apart_cm": [], "unseen": [], "thrown": {"a": 0, "b": 0}, "landed": {"a": 0, "b": 0}, "lowest_head_cm": 999.0}  # fmt: skip
        for piece in self.pieces:
            x = piece.fight
            until = min(piece.end, self.end)
            for t, sound in self.sounds_in(piece.start - self.start, until - self.start):
                now = piece.clock.at(t)[0]
                if sound == "punch_jab":  # not a punch: his own two gloves
                    spots = x.spots("a", now)
                    out["taps_cm"].append(100 * (spots["glove.L"] - spots["glove.R"]).length)
                    continue
                blows = [b for b in x.blows if abs(b[0] - now) < 0.02]
                if not blows:
                    out["unseen"].append(t)
                if len({who for _, who, _ in blows}) == 2:  # both land at once, so their arms cross
                    x.spots("a", now), x.spots("b", now)
                    hand = {who: f"arm.{glove}" for _, who, glove in blows}
                    him, other = (x.w.men[x.men[w]] for w in "ab")
                    out["arms_apart_cm"].append(apart_cm(him, hand["a"], other, hand["b"]))
                for when, who, glove in blows:
                    out["thrown"][who] += 1
                    if sound == "punch_body":
                        out["ribs_cm"].append(hl.rib_gap(x, when))
                    else:
                        gap = x.gap_cm(when, glove, who)
                        out["chin_cm" if sound == "punch_head" else "kept_off_chin_cm"].append(gap)
                        # Where time stops on the blow, there is all the time in the world to see where the glove is.
                        if sound == "punch_head" and piece.clock.at(t + 0.05)[1] is not None:
                            out["held_in_cm"].append(x.sinks_cm(when, glove, who))
                    out["landed"][who] += sound in ("punch_head", "punch_body")
            for k in range(round((until - piece.start) * 8)):
                now = piece.clock.at(piece.start + k / 8)[0]
                for who in "ab":
                    head = 100 * x.spots(who, now)["head"].z
                    out["lowest_head_cm"] = min(out["lowest_head_cm"], head)
        meets = self.pieces[0].fight
        for who, way in (
            ("a", -1),
            ("b", 1),
        ):  # whose front foot is which, when they first square up
            feet = meets.spots(who, self.start)
            out[f"{who}_front_foot"] = (
                "R" if way * (feet["foot.R"].x - feet["foot.L"].x) > 0 else "L"
            )
        return out


class FirstNight(Clip):
    """Slot B's night."""

    beat_id = "first_night"

    def cut(self) -> list[Piece]:
        return [
            self.meets_him(0.0, 3.0),
            self.to_the_body(3.0, 6.0),
            self.leans_back(6.0, 9.0),
            self.on_the_ropes(9.0, 13.0),
            self.check_hook(13.0, 17.0),
            self.waves_him_in(17.0, 20.0),
            self.to_the_bell(20.0, 22.0),
        ]

    def meets_him(self, start: float, end: float) -> Piece:
        """He steps in, and the straight right is already there."""
        (hit,) = self.during(start, end)
        s, e = self.start + start, self.start + end
        m, x = moves, Exchange(self.world, s - 0.8, 0.90)
        x.key("a", s + 0.25, m.GUARD, 0.84, 0.02)
        x.key("a", hit - 0.50, m.GUARD, 0.68, 0.02)
        x.key("a", hit - 0.10, m.LOADED["back"], 0.47, 0.03)
        x.key("b", s + 0.3, m.SHELL, -0.70)
        x.key("b", hit - 0.45, m.SHELL, -0.64)
        x.throw(
            "b", hit, m.STRAIGHT, "R", -0.34, 0.0, load=0.24, after=0.42, rest=-0.62, back=m.SHELL
        )
        x.lands(hit, "b", "R", (hl.SNAPPED, 0.45, 0.03), jaw=0.02)
        x.key("a", hit + 0.26, replace(m.REELING, bend=-14), 0.62, 0.05, "settle")
        x.follow(hit, "b", 0.10)
        x.key("a", hit + 0.85, m.COVER, 0.84, 0.05)
        x.key("a", hit + 1.6, m.GUARD, 0.92, 0.0)
        x.key("b", hit + 1.3, m.SHELL, -0.70, 0.05)
        clock = Clock(
            (s, s), (hit + 0.02, hit + 0.02), (hit + 0.72, hit + 0.15), (hit + 0.9, hit + 0.29)
        )
        path = CameraPath(
            (s, view(66, 3.10, 0.92, (0.20, 0, 1.16), 35)),
            (hit - 0.55, view(56, 2.35, 0.94, (0.12, 0, 1.24), 36, 2)),
            (hit - 0.02, view(33, 1.85, 1.00, (0.18, 0, 1.30), 37, 4)),
            (hit + 0.75, view(8, 2.05, 1.02, (0.30, 0, 1.30), 37, 2)),
            (e + 0.2, view(-14, 2.9, 1.15, (0.10, 0, 1.20), 36)),
        )
        return Piece(s, e, x, path, clock=clock)

    def to_the_body(self, start: float, end: float) -> Piece:
        """Two jabs bring the hands up, and the left goes in underneath."""
        jab, again, body = self.during(start, end)
        s, e = self.start + start, self.start + end
        m, x = moves, Exchange(self.world, s - 0.8, 0.80)
        x.key("b", s + 0.2, m.SHELL, -0.60)
        x.key("a", jab - 0.4, m.GUARD, 0.62, 0.02)
        x.throw("a", jab, m.JAB, "R", 0.42, 0.03, load=0.18, after=0.17, rest=0.44)
        x.blocked(jab, "a", "R", (replace(m.COVER, bend=12), -0.60, 0.0), "glove.R", 0.045)
        x.throw("a", again, m.JAB, "R", 0.36, 0.03, load=0.15, after=0.22, rest=0.40)
        x.blocked(
            again, "a", "R", (hl.halfway(m.COVER, hl.SQUARE_ON), -0.62, 0.0), "glove.R", 0.045
        )
        ribs = hl.digs(x, body, 0.24, -0.64, sinks=0.20)
        x.key("a", body + 1.1, m.GUARD, 0.50, 0.05)
        x.key("b", body + 1.4, m.COVER, -0.94)
        clock = Clock(
            (s, s),
            (body + 0.03, body + 0.03),
            (body + 0.65, body + 0.22),
            (body + 0.8, body + 0.34),
        )
        near = tuple(ribs + Vector((0.10, 0, 0.10)))
        path = CameraPath(
            (s, view(-30, 3.3, 1.85, (-0.02, 0, 1.18), 36)),
            (again, view(-18, 2.7, 1.62, (-0.10, 0, 1.24), 37, -2)),
            (body - 0.02, view(-8, 1.62, 0.60, near, 36, -5)),
            (body + 0.62, view(4, 1.62, 0.56, near, 36, -3)),
            (body + 1.05, view(12, 2.7, 0.84, (-0.10, 0, 1.12), 36, -1)),
            (e + 0.2, view(20, 3.3, 1.02, (-0.16, 0, 1.12), 36)),
        )
        return Piece(s, e, x, path, clock=clock, bodies=[(body, ribs)])

    def leans_back(self, start: float, end: float) -> Piece:
        """He offers his chin, takes it away again, and answers over the jab."""
        jab, right = self.during(start, end)
        s, e = self.start + start, self.start + end
        # The jab falls short in slow motion, and the answer comes at full speed.
        clock = Clock(
            (s, s + 0.3),
            (jab - 0.6, jab - 0.3),
            (jab, jab),
            (jab + 0.42, jab + 0.12),
            (e, e - 0.30),
        )
        T = clock.at(right)[0]
        m, x = moves, Exchange(self.world, s - 0.8, 0.86)
        x.key("a", s + 0.2, m.GUARD, 0.70, 0.02)
        x.key("b", s + 0.1, m.SHELL, -0.66)
        x.key("b", s + 0.62, hl.LEANS_IN, -0.60)
        x.key("b", jab - 0.22, hl.LEANS_IN, -0.60)
        x.throw("a", jab, m.JAB, "R", 0.46, 0.03, load=0.24, after=0.40, rest=0.54)
        x.key("b", jab - 0.02, hl.LEANS_BACK, -0.62, 0, "settle")
        x.key("b", jab + 0.12, hl.LEANS_BACK, -0.62)
        x.throw(
            "b",
            T,
            hl.OVER_THE_TOP,
            "R",
            -0.36,
            0.0,
            load=0.18,
            after=0.42,
            rest=-0.60,
            back=m.SHELL,
        )
        x.keys["a"] = [k for k in x.keys["a"] if not jab < k.t]
        x.key("a", T - 0.10, m.GUARD, 0.50, 0.03)
        x.lands(T, "b", "R", (hl.SNAPPED, 0.49, 0.03))
        x.key("a", T + 0.30, replace(m.REELING, bend=-13), 0.68, 0.05, "settle")
        x.follow(T, "b", 0.07)
        x.key("a", T + 1.0, m.COVER, 0.86, 0.04)
        x.key("b", T + 1.1, m.SHELL, -0.70, 0.04)
        path = CameraPath(
            (s, view(-20, 2.9, 1.42, (-0.06, 0, 1.24), 38)),
            (jab - 0.35, view(-12, 2.0, 1.36, (-0.22, 0, 1.34), 40)),
            (jab + 0.40, view(7, 1.75, 1.34, (-0.26, 0, 1.36), 40, 2)),
            (right, view(14, 2.15, 1.26, (0.14, 0, 1.32), 38, 3)),
            (right + 0.5, view(20, 2.65, 1.22, (0.38, 0, 1.28), 37, 1)),
            (e + 0.2, view(26, 3.0, 1.25, (0.08, 0, 1.18), 37)),
        )
        return Piece(s, e, x, path, clock=clock)

    def on_the_ropes(self, start: float, end: float) -> Piece:
        """Seven in two seconds. He covers, takes three, and ties him up."""
        s, e = self.start + start, self.start + end
        does = {"punch_blocked": "guard", "punch_head": "chin", "punch_body": "ribs"}
        which = ("left", "right", "left", "right", "ribs", "right", "left")
        rain = [
            (t, h, does[k]) for (t, k), h in zip(self.sounds_in(start, end), which, strict=True)
        ]
        m, x = moves, Exchange(self.world, s - 0.8, 0.60)
        x.key("a", rain[0][0] - 0.3, m.GUARD, 0.36, 0.03)
        x.key("b", s - 0.2, hl.ON_THE_ROPES, -0.60)
        bodies = flurry(
            x, "a", rain, at=0.26, other=-0.60, guard=hl.ON_THE_ROPES, hurt=hl.ROCKED, gives=-0.02
        )
        last = rain[-1][0]
        x.key("a", last + 0.42, m.GUARD, 0.20, 0.03)
        x.key("b", last + 0.22, hl.ON_THE_ROPES, -0.56)
        x.key("b", last + 0.62, hl.SMOTHERS, -0.32, -0.03)
        x.key("a", last + 0.66, m.HELD, 0.18, 0.05)
        x.key("b", e + 0.4, m.HOLDING, -0.30, -0.05)
        x.key("a", e + 0.4, m.HELD, 0.16, 0.05)
        back = Vector((-2.10, 0, 0))
        path = CameraPath(
            (s, view(-60, 2.55, 1.62, (-2.12, 0, 1.22), 34)),
            (rain[2][0], view(-52, 2.20, 1.54, (-2.20, 0, 1.28), 35, -3)),
            (rain[5][0], view(-41, 2.05, 1.48, (-2.22, 0, 1.30), 35, 3)),
            (e + 0.2, view(-30, 2.40, 1.52, (-2.26, 0, 1.24), 35)),
        )
        return Piece(
            s, e, x, path, at=back, bodies=bodies, shake=0.055, through_ropes=True, loud=0.8
        )

    def check_hook(self, start: float, end: float) -> Piece:
        """He charges. The other man isn't there any more, and his left hook is."""
        (hit,) = self.during(start, end)
        s, e = self.start + start, self.start + end
        still = 1.30
        m, x = moves, Exchange(self.world, s - 0.8, 0.60, turn=45.0)
        x.keys = {"a": [], "b": []}

        def turned(pose, at: float, y: float, facing: float):
            return replace(x._place("b", pose, at, y), facing=facing + x.turn)

        x.key("a", s - 0.8, m.GUARD, -1.36, 0.0)
        x.key("b", s - 0.8, m.SHELL, -2.80, 0.0)
        x.key("a", s + 0.55, m.GUARD, -1.50, 0.02)
        x.key("b", s + 0.6, m.SHELL, -2.86, 0.0)
        x.key("a", hit - 0.30, hl.CHARGES, -1.76, 0.0)
        x.keys["b"].append(Key(hit - 0.26, turned(replace(m.COCKED, bend=8), -2.80, 0.06, 84)))
        x.keys["b"].append(Key(hit, turned(m.HOOK, -2.70, 0.24, 44), "snap"))
        x.blows.append((hit, "b", "L"))
        x.lands(hit, "b", "L", (hl.TURNED_ROUND, -2.26, -0.10), jaw=0.09)
        # He goes on past, because his own weight takes him.
        x.key("a", hit + 0.34, hl.STUMBLES, -3.02, -0.22, "even")
        x.key("a", hit + 0.62, hl.STUMBLES, -3.62, -0.12, "even")
        x.key("a", hit + 0.80, hl.SAVED, -3.86, -0.04, "settle")
        x.key("a", hit + 2.0, hl.SAVED, -3.84, -0.04)
        struck = x.keys["b"][-1].pose
        x.keys["b"].append(
            Key(
                hit + 0.30,
                replace(
                    struck, facing=struck.facing - 40, at=x._place("b", m.HOOK, -2.62, 0.55).at
                ),
                "settle",
            )
        )
        x.keys["b"].append(Key(hit + 0.85, turned(m.SHELL, -2.42, 0.74, -58)))
        x.keys["b"].append(Key(hit + 2.0, turned(m.SHELL, -2.30, 0.62, -76)))
        clock = Clock((s, s), (hit, hit), (hit + still, hit), (hit + still + 0.36, hit + 0.16))
        face = x.landed[0][2]
        path = CameraPath(
            # Over the shoulder of the man who throws it, then up over them both. Slot B stays on the left throughout.
            (s, view(16, 3.1, 1.36, (-1.75, -1.75, 1.12), 35)),
            (hit - 0.35, view(-8, 2.4, 1.42, (-1.72, -1.72, 1.18), 36, 3)),
            (hit, view(-24, 1.90, 1.56, tuple(face), 37, 4)),
            (hit + 0.65, view(-6, 1.45, 2.45, tuple(face), 34, 0)),
            (
                hit + still,
                view(14, 2.0, 2.10, tuple(face + Vector((-0.10, -0.10, -0.06))), 36, -3),
            ),
            (hit + still + 0.7, view(16, 2.45, 1.52, (-2.42, -2.42, 1.12), 36, -1)),
            (e + 0.2, view(7, 2.65, 1.46, (-2.46, -2.46, 1.08), 36)),
        )
        return Piece(s, e, x, path, clock=clock, shake=0.05, through_ropes=True)

    def waves_him_in(self, start: float, end: float) -> Piece:
        """Two clean right hands. He asks for another."""
        one, two = self.during(start, end)
        s, e = self.start + start, self.start + end
        m, x = moves, Exchange(self.world, s - 0.8, 0.80)
        x.key("b", s, m.SHELL, -0.64)
        x.key("a", s + 0.1, m.GUARD, 0.62, 0.02)
        for n, (t, was) in enumerate(((one, 0.50), (two, 0.58))):
            x.throw(
                "b",
                t,
                m.STRAIGHT,
                "R",
                -0.34 + 0.07 * n,
                0.0,
                load=0.2,
                after=0.30,
                rest=-0.56 + 0.06 * n,
                back=m.SHELL,
            )
            x.lands(t, "b", "R", (hl.SNAPPED, was, 0.03))
            x.key(
                "a",
                t + 0.24,
                replace(m.REELING, bend=-11, hips=(-0.12, 0, 0.77)),
                was + 0.09,
                0.04,
                "settle",
            )
        x.key("a", two - 0.12, replace(m.COVER, bend=8, chin=4), 0.58, 0.03)
        call = two + 0.62
        x.key("a", call, hl.COME_ON, 0.80, 0.03)
        for n in range(2):
            x.key("a", call + 0.24 + 0.46 * n, hl.COME_ON_UP, 0.80, 0.03, "settle")
            x.key("a", call + 0.46 + 0.46 * n, hl.COME_ON, 0.80, 0.03)
        x.key("b", two + 0.9, m.SHELL, -0.62)
        path = CameraPath(
            (s, view(-60, 2.35, 1.72, (0.22, 0, 1.36), 37)),
            (one, view(-54, 1.95, 1.66, (0.32, 0, 1.40), 38, -2)),
            (two, view(-48, 1.85, 1.62, (0.40, 0, 1.40), 38, 2)),
            (e + 0.2, view(-40, 2.05, 1.52, (0.56, 0, 1.32), 38)),
        )
        return Piece(s, e, x, path, shake=0.05)

    def to_the_bell(self, start: float, end: float) -> Piece:
        s, e = self.start + start, self.start + end
        x, bell = trade_to_the_bell(self, s, self.sounds_in(start, end), order="abab")
        path = CameraPath(
            (s, view(-14, 3.1, 1.35, (0.0, 0, 1.18), 36)),
            (bell - 0.45, view(-6, 2.8, 1.60, (0.0, 0, 1.16), 36)),
            (bell + 0.02, view(-2, 2.5, 2.05, (0.0, 0, 1.18), 36)),
            (bell + 0.50, view(3, 1.35, 3.80, (0.0, 0, 0.92), 36)),
            (e + 0.1, view(5, 1.15, 4.15, (0.0, 0, 0.86), 36)),
            (e + 5.0, view(14, 1.05, 4.55, (0.0, 0, 0.84), 36)),
        )
        return Piece(
            s,
            e,
            x,
            path,
            clock=Clock((s, s), (bell, bell), (bell + 30, bell)),
            shake=0.05,
            loud=0.9,
        )


def trade_to_the_bell(
    clip: Clip, s: float, heard: list[tuple[float, str]], order: str
) -> tuple[Exchange, float]:
    """Both throwing, toe to toe. `order` is whose each punch is. The last two land together, on the bell."""
    m, x = moves, Exchange(clip.world, s - 0.8, 0.60)
    *some, (bell, _) = heard
    x.key("a", s - 0.1, m.GUARD, 0.46, 0.03)
    x.key("b", s - 0.1, m.GUARD, -0.46)
    hands = {"a": ["left", "right", "left"], "b": ["right", "left", "right"]}
    for who, (t, sound) in zip(order, some, strict=True):
        flurry(
            x,
            who,
            [(t, hands[who].pop(0), "chin" if sound == "punch_head" else "guard")],
            at=0.32 if who == "a" else -0.32,
            other=-0.46 if who == "a" else 0.46,
            guard=m.GUARD,
            hurt=replace(m.CAUGHT, bend=-3, chin=-12),
            trading=True,
        )
    hl.both_at_once(x, bell, 0.57, -0.60)  # far enough apart for both arms to be nearly straight
    return x, bell


class SecondNight(Clip):
    """Slot A's night. When it is over the camera goes up through the lights, and keeps going."""

    beat_id = "second_night"

    def cut(self) -> list[Piece]:
        return [
            self.in_and_out(0.0, 3.0),
            self.round_the_guard(3.0, 6.0),
            self.steps_back(6.0, 9.0),
            self.fires_back(9.0, 13.0),
            self.big_left(13.0, 17.0),
            self.in_the_corner(17.0, 20.0),
            self.to_the_bell_and_away(20.0, 22.0),
        ]

    def in_and_out(self, start: float, end: float) -> Piece:
        """He claps his gloves together, and goes in twice before the other man can set his feet."""
        tap, tap2, one, two = self.during(start, end)
        s, e = self.start + start, self.start + end
        m, x = moves, Exchange(self.world, s - 0.8, 1.00)
        x.key("a", s - 0.1, hl.APART, 0.98, 0.02)
        x.key("a", tap, hl.TOGETHER, 0.98, 0.02, "snap")
        x.key("a", tap + 0.15, hl.APART, 0.97, 0.02, "settle")
        x.key("a", tap2, hl.TOGETHER, 0.96, 0.02, "snap")
        x.key("a", tap2 + 0.22, m.GUARD, 0.92, 0.02, "settle")
        x.key("b", s, m.SHELL, -0.64)
        x.throw("a", one, m.STRAIGHT, "L", 0.34, 0.06, load=0.20, after=0.30, rest=0.86)
        x.key("b", one - 0.1, m.OPENED, -0.60)
        x.lands(one, "a", "L", (replace(m.CAUGHT, bend=-6), -0.62, 0.0))
        x.key("b", one + 0.32, hl.SPLIT_GUARD, -0.72, 0.0, "settle")
        x.throw("a", two, m.STRAIGHT, "L", 0.24, 0.06, load=0.22, after=0.34, rest=0.90)
        x.lands(two, "a", "L", (replace(m.CAUGHT, chin=-23), -0.74, 0.0))
        x.key("b", two + 0.30, replace(m.REELING, bend=-10), -0.86, 0.0, "settle")
        x.key("b", two + 0.9, m.COVER, -0.98)
        x.key("a", two + 1.0, m.GUARD, 0.86, -0.10)
        path = CameraPath(
            (s, view(24, 1.42, 1.36, (0.66, 0, 1.36), 37)),
            (tap2 + 0.08, view(32, 1.62, 1.36, (0.56, 0, 1.34), 37)),
            (tap2 + 0.40, view(42, 2.45, 1.36, (0.30, 0, 1.27), 36)),
            (one, view(40, 1.72, 1.30, (-0.10, 0, 1.32), 36, 4)),
            (one + 0.36, view(38, 2.75, 1.32, (0.12, 0, 1.24), 36, 0)),
            (two, view(26, 1.62, 1.26, (-0.22, 0, 1.32), 36, -4)),
            (two + 0.16, view(25, 2.35, 1.27, (0.02, 0, 1.28), 36, -2)),
            (two + 0.42, view(24, 2.85, 1.28, (0.02, 0, 1.24), 36, 0)),
            (e + 0.2, view(16, 3.1, 1.32, (-0.04, 0, 1.20), 36)),
        )
        return Piece(s, e, x, path, shake=0.05)

    def round_the_guard(self, start: float, end: float) -> Piece:
        """Both his gloves are in front of his face. The hook goes round them."""
        (hit,) = self.during(start, end)
        s, e = self.start + start, self.start + end
        still = 1.30
        m, x = moves, Exchange(self.world, s - 0.8, 0.86)
        x.key("a", s + 0.2, m.GUARD, 0.66, 0.02)
        x.key("b", s + 0.2, hl.SQUARE_ON, -0.64)
        x.key("a", hit - 0.34, m.LOADED["front"], 0.46, 0.02)
        x.throw("a", hit, m.HOOK, "R", 0.26, 0.05, load=0.20, after=0.36, rest=0.42)
        turned = replace(m.COVER, bend=6, tip=7, chin=2, look=-26, cock=13, hips=(-0.03, 0, 0.78), left=(0.31, -0.03, 1.30), right=(0.22, -0.17, 1.25))  # fmt: skip
        x.lands(hit, "a", "R", (turned, -0.58, 0.0), jaw=0.045)
        x.key(
            "b", hit + 0.30, replace(m.REELING, bend=-6, tip=10, look=-20), -0.72, -0.05, "settle"
        )
        x.key("b", hit + 1.0, m.COVER, -0.92, -0.05)
        x.key("a", hit + 1.0, m.GUARD, 0.40, 0.0)
        clock = Clock((s, s), (hit, hit), (hit + still, hit), (hit + still + 0.36, hit + 0.16))
        face = tuple(x.landed[0][2] + Vector((0.12, 0, -0.04)))
        path = CameraPath(
            # From in front and above, so that the glove is seen to come round the two in its way.
            (s, view(6, 2.9, 1.36, (0.0, 0, 1.20), 37)),
            (hit - 0.35, view(18, 2.4, 1.48, (-0.06, 0, 1.26), 37, 2)),
            (hit, view(27, 1.80, 1.66, face, 37, 3)),
            (hit + 0.65, view(42, 1.60, 1.92, face, 36, 0)),
            (hit + still, view(24, 1.80, 1.80, face, 36, -3)),
            (e + 0.2, view(4, 2.85, 1.42, (-0.24, 0, 1.22), 37, 0)),
        )
        return Piece(s, e, x, path, clock=clock, shake=0.05)

    def steps_back(self, start: float, end: float) -> Piece:
        """Slot B's moment. Half a step back, the left falls short, and the right hand goes over it."""
        left, right = self.during(start, end)
        s, e = self.start + start, self.start + end
        m, x = moves, Exchange(self.world, s - 0.8, 0.86)
        x.key("a", s + 0.3, m.GUARD, 0.66, 0.02)
        x.key("b", s + 0.3, m.SHELL, -0.58)
        x.key("a", left - 0.36, m.LOADED["back"], 0.56, 0.02)
        x.throw("a", left, m.STRAIGHT, "L", 0.40, 0.05, load=0.20, after=0.6, rest=0.58)
        x.keys["a"] = [k for k in x.keys["a"] if not left < k.t]
        x.key("b", left - 0.16, m.SHELL, -0.60)
        x.key("b", left + 0.04, replace(m.SLIP, bend=-12), -0.84, 0.0, "settle")
        x.throw(
            "b", right, m.STRAIGHT, "R", -0.50, 0.0, load=0.16, after=0.44, rest=-0.80, back=m.SHELL
        )
        x.key("a", right - 0.12, replace(m.GUARD, bend=17), 0.40, 0.04)
        x.lands(right, "b", "R", (hl.SNAPPED, 0.42, 0.03), jaw=0.02)
        x.key("a", right + 0.28, replace(m.REELING, bend=-13), 0.60, 0.05, "settle")
        x.follow(right, "b", 0.10)
        x.key("a", right + 1.0, m.COVER, 0.78, 0.04)
        x.key("b", right + 1.2, m.SHELL, -0.92, 0.10)
        clock = Clock(
            (s, s),
            (right + 0.02, right + 0.02),
            (right + 0.68, right + 0.15),
            (right + 0.85, right + 0.28),
        )
        path = CameraPath(
            (s, view(-66, 2.55, 0.98, (-0.12, 0, 1.20), 36)),
            (left - 0.3, view(-56, 2.15, 0.96, (-0.18, 0, 1.26), 36, -2)),
            (right, view(-34, 1.95, 0.98, (-0.02, 0, 1.30), 37, -4)),
            (right + 0.72, view(-10, 2.05, 1.02, (0.10, 0, 1.30), 37, -2)),
            (e + 0.2, view(8, 2.9, 1.14, (0.0, 0, 1.20), 36)),
        )
        return Piece(s, e, x, path, clock=clock)

    def fires_back(self, start: float, end: float) -> Piece:
        """Four on the ropes. Then five of his own, from every side."""
        s, e = self.start + start, self.start + end
        heard = self.sounds_in(start, end)
        does = {"punch_blocked": "guard", "punch_head": "chin", "punch_body": "ribs"}
        takes = [
            (t, h, does[k])
            for (t, k), h in zip(heard[:4], ("right", "left", "jab", "right"), strict=True)
        ]
        gives = [
            (t, h, does[k])
            for (t, k), h in zip(heard[4:], ("left", "right", "ribs", "right", "left"), strict=True)
        ]
        m, x = moves, Exchange(self.world, s - 0.8, 0.60)
        x.key("b", takes[0][0] - 0.3, m.GUARD, -0.36)
        x.key("a", s - 0.2, hl.ON_THE_ROPES, 0.60, 0.0)
        flurry(x, "b", takes, at=-0.26, other=0.60, guard=hl.ON_THE_ROPES, hurt=hl.ROCKED)
        turn = gives[0][0]
        x.key("a", turn - 0.24, m.LOADED["back"], 0.44, 0.03)
        x.key("b", turn - 0.14, replace(m.OPENED, bend=8), -0.40)
        bodies = flurry(
            x,
            "a",
            gives,
            at=0.16,
            other=-0.46,
            guard=m.COVER,
            hurt=replace(m.CAUGHT, bend=-6),
            gives=-0.55,
        )
        last = gives[-1][0]
        x.key("b", last + 0.34, replace(m.REELING, bend=-10), -1.18, 0.0, "settle")
        x.key("b", e + 0.3, m.COVER, -1.42)
        x.key("a", e + 0.3, m.GUARD, -0.50, 0.03)
        path = CameraPath(
            (s, view(60, 2.45, 1.60, (2.14, 0, 1.22), 34)),
            (takes[2][0], view(50, 2.15, 1.54, (2.20, 0, 1.28), 35, 3)),
            (turn, view(36, 2.10, 1.48, (2.12, 0, 1.30), 35, -3)),
            (last, view(20, 2.45, 1.50, (1.50, 0, 1.26), 35, 2)),
            (e + 0.2, view(14, 2.90, 1.54, (1.20, 0, 1.18), 35)),
        )
        return Piece(
            s,
            e,
            x,
            path,
            at=Vector((2.10, 0, 0)),
            bodies=bodies,
            shake=0.055,
            through_ropes=True,
            loud=0.8,
        )

    def big_left(self, start: float, end: float) -> Piece:
        """He walks on to it, his legs go, and he hangs on to the only thing near enough."""
        (hit,) = self.during(start, end)
        held = self.world.cues("clinch", self.start + start, self.start + end)[0]
        s, e = self.start + start, self.start + end
        clock = Clock(
            (s, s + 0.5),
            (hit - 0.7, hit - 0.2),
            (hit, hit),
            (hit + 0.95, hit + 0.17),
            (hit + 1.15, hit + 0.33),
        )
        T = clock.at(held)[0]
        m, x = moves, Exchange(self.world, s - 0.8, 0.90)
        x.key("a", s + 0.4, m.GUARD, 0.62, 0.04)
        x.key("b", s + 0.3, m.SHELL, -0.86)
        x.key("a", hit - 0.30, m.LOADED["back"], 0.52, 0.10)
        x.key("b", hit - 0.36, m.SHELL, -0.70)
        x.key("b", hit - 0.08, replace(m.OPENED, bend=9, hips=(0.08, 0, 0.79)), -0.54)
        x.throw("a", hit, m.STRAIGHT, "L", 0.31, 0.12, load=0.22, after=0.46, rest=0.38)
        x.lands(hit, "a", "L", (hl.SNAPPED, -0.52, 0.0))
        x.key("b", hit + 0.30, hl.STAGGERS, -0.62, 0.02, "settle")
        x.follow(hit, "a", 0.12)
        x.key("b", hit + 0.62, m.BUCKLED, -0.66, 0.02)
        x.key("b", T - 0.06, replace(hl.SMOTHERS, hips=(-0.04, 0, 0.69)), -0.40, -0.03)
        x.key("a", T - 0.04, m.HELD, 0.14, 0.05)
        x.key("b", e + 0.4, hl.SMOTHERS, -0.38, -0.05)
        x.key("a", e + 0.4, m.HELD, 0.12, 0.05)
        path = CameraPath(
            (s, view(-22, 3.0, 0.62, (0.0, 0, 1.10), 34)),
            (hit - 0.2, view(-12, 2.15, 0.26, (-0.10, 0, 1.16), 33, -3)),
            (hit + 0.95, view(14, 1.95, 0.20, (-0.22, 0, 1.18), 33, 3)),
            (held, view(26, 2.5, 0.34, (-0.20, 0, 1.06), 34, 1)),
            (e + 0.2, view(34, 2.6, 0.62, (-0.16, 0, 1.08), 35)),
        )
        return Piece(s, e, x, path, clock=clock, shake=0.05)

    def in_the_corner(self, start: float, end: float) -> Piece:
        """Nine, with nowhere to go. He covers up, and he is still there at the end of it."""
        s, e = self.start + start, self.start + end
        does = {"punch_blocked": "guard", "punch_head": "chin", "punch_body": "ribs"}
        which = ("left", "right", "ribs", "right", "left", "right", "left", "right", "left")
        rain = [
            (t, h, does[k]) for (t, k), h in zip(self.sounds_in(start, end), which, strict=True)
        ]
        m, x = moves, Exchange(self.world, s - 0.8, 0.60, turn=45.0)
        x.keys = {"a": [], "b": []}
        x.key("a", s - 0.4, m.GUARD, -2.84, 0.03)
        x.key("b", s - 0.4, hl.IN_THE_CORNER, -3.92)
        bodies = flurry(
            x, "a", rain, at=-3.05, other=-3.92, guard=hl.IN_THE_CORNER, hurt=hl.SHAKEN_THERE
        )
        last = rain[-1][0]
        x.key("b", last + 0.4, hl.IN_THE_CORNER, -3.90)
        x.key("a", last + 0.4, m.GUARD, -2.90, 0.03)
        near = -2.52
        path = CameraPath(
            (s, view(94, 2.60, 1.40, (near, near, 1.16), 35)),
            (rain[3][0], view(68, 2.15, 1.62, (near, near, 1.20), 35, 3)),
            (rain[6][0], view(36, 2.05, 1.62, (near, near, 1.20), 35, -3)),
            (e + 0.2, view(10, 2.35, 1.50, (near, near, 1.16), 35)),
        )
        return Piece(s, e, x, path, bodies=bodies, shake=0.055, through_ropes=True, loud=0.85)

    def to_the_bell_and_away(self, start: float, end: float) -> Piece:
        s, e = self.start + start, self.start + end
        x, bell = trade_to_the_bell(self, s, self.sounds_in(start, end), order="abaa")
        # Then it is over. They put their arms round each other, as fighters do.
        m, down = (
            moves,
            replace(
                moves.LOST, chin=8, bend=6, left_foot=(0.10, 0.15, 0), right_foot=(-0.10, -0.16, 0)
            ),
        )
        for who, side in (("a", 1), ("b", -1)):
            x.key(who, bell + 0.34, m.GUARD, 0.60 * side, 0.03, "settle")
            x.key(who, bell + 0.75, down, 0.52 * side, 0.02)
            x.key(who, bell + 1.7, hl.ARMS_ROUND, 0.27 * side, 0.05 * side)
        self.bell, self.leaves = bell, e
        path = CameraPath(
            (s, view(14, 3.1, 1.35, (0.0, 0, 1.18), 36)),
            (bell - 0.45, view(6, 2.8, 1.60, (0.0, 0, 1.16), 36)),
            (bell + 0.02, view(2, 2.5, 2.05, (0.0, 0, 1.18), 36)),
            (e, view(-3, 2.1, 3.90, (0.0, 0, 0.90), 34)),
            (e + 1.7, view(-12, 1.9, 9.4, (0.0, 0, 0.40), 30)),
            (e + 3.4, view(-22, 6.0, 26.0, (0.0, 0, 0.0), 29)),
            (e + 6.0, view(-34, 52.0, 64.0, (0.0, 0, 2.0), 28)),
            (e + 9.6, view(-44, 118.0, 92.0, (0.0, 0, 4.0), 28)),
            (e + 16.0, view(-54, 176.0, 112.0, (0.0, 0, 6.0), 28)),
        )
        return Piece(s, self.world.beat("how_long").end + 1, x, path, shake=0.05, loud=0.9)

    def scenery(self) -> None:
        w, start, stop = self.world, self.leaves + 2.4, self.world.beat("how_long").end
        flight = []
        for k in range(90):
            v = self.pieces[-1].path.at(start + (stop - start) * k / 89)
            turn = math.radians(v.round)
            flight.append(
                Vector(
                    (v.aim[0] + math.sin(turn) * v.away, v.aim[1] - math.cos(turn) * v.away, v.up)
                )
            )
        self.sky = Sky(SmallRings(w.men["a"], w.men["b"], moments()), flight, [HOME])
        self.dark: float | None = None

    def frame(self, t: float) -> None:
        super().frame(t)
        # The other rings come up once the roof has gone by, so that none of them shows between the seats.
        shown = go(t, self.leaves + 4.1, self.leaves + 6.0)
        if shown != self.dark:
            self.sky.light(shown)
            self.dark = shown
        self.world.crowd.obj.hide_render = t > self.leaves + 4.4
        self.world.label("home", HOME)


def moments() -> list[tuple]:
    """What the two small men are doing in each of the other rings."""
    m, a = moves, southpaw
    return [
        (put(a(m.GUARD), 0.62, 0, RIGHT), put(m.SHELL, -0.55, 0, LEFT)),
        (put(a(m.STRAIGHT), 0.40, 0.06, RIGHT), put(m.CAUGHT, -0.52, 0, LEFT)),
        (put(a(m.CAUGHT), 0.50, 0, RIGHT), put(m.STRAIGHT, -0.36, 0, LEFT)),
        (put(a(m.HELD), 0.34, 0.1, RIGHT), put(m.HOLDING, -0.20, -0.1, LEFT)),
        (put(a(m.WOBBLE), 0.90, 0.3, RIGHT), put(m.JAB, -0.30, 0, LEFT)),
    ]
