"""Nine Rounds Gone: one take, from two stools to a sky full of fights and back.

Slot A is the southpaw, slot B the orthodox man. Every time comes from the scene file, and every blow from its sounds.
Each of the four fights in the sky is written as if its ring were in the middle of the world, then moved there.
"""

from __future__ import annotations

import math
from dataclasses import replace

import arena
import moves
import stage
from exchange import LEFT, RIGHT, Exchange, on_twos, put
from mathutils import Vector
from moves import go, southpaw
from shoot import CameraPath, World, view
from sky import Sky, SmallRings

HOME = Vector((0, 0, 0))
# Where the four fights hang, and how much each ring is turned towards the way the camera comes in.
STOPS = (Vector((16, 27, 34)), Vector((40, 46, 40)), Vector((33, 78, 31)), Vector((2, 92, 40)))


class OneTake:
    """The whole scene. Four pieces of it are filmed separately, from this one path."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b a2 b2")
        assert w.southpaw("a") and not w.southpaw("b"), (
            "this scene is written for a southpaw in slot A"
        )
        self.up = w.beat("the_stools").lines[2] + 3.0  # he has said it, and the camera goes
        reasons = w.beat("four_reasons")
        self.reasons = [reasons.lines[k] for k in range(4)]
        self.down = w.beat("go_back").start - 0.6
        self.end = w.beat("go_back").end
        self.fights = [self.pace(), self.read(), self.hard_to_hit(), self.slow_to_read()]
        self.home = self.rewound()
        self.heads: dict[str, Vector] = {}
        self.path = self.camera()
        if not w.bare:
            self.scenery()

    # --- The four fights ----------------------------------------------------------------------------

    def cues(self, *names: str, after: float, before: float) -> list[float]:
        """Every blow heard in that stretch, in order."""
        return sorted(
            c["at"]
            for c in self.world.scene["sounds"]
            if c["sound"] in names and after <= c["at"] < before
        )

    def pace(self) -> Exchange:
        """He throws more. Six punches, one of which gets through, and two come back."""
        hits = self.cues(
            "punch_blocked", "punch_head", after=self.reasons[0], before=self.reasons[1]
        )
        x = Exchange(self.world, self.reasons[0] - 1.4)
        m, at = moves, 0.44
        caught = {
            1: 0.07,
            5: 0.03,
        }  # these two lefts stop on his gloves. Any closer, and they go over his head
        for n, (t, (blow, glove)) in enumerate(
            zip(
                hits,
                (
                    (m.JAB, "R"),
                    (m.STRAIGHT, "L"),
                    (m.HOOK, "R"),
                    (m.STRAIGHT, "L"),
                    (m.JAB, "R"),
                    (m.STRAIGHT, "L"),
                ),
                strict=True,
            )
        ):
            x.throw(
                "a",
                t,
                blow,
                glove,
                at - 0.05 * n + caught.get(n, 0.0),
                0.02 * (n % 2),
                load=0.17,
                after=0.24,
                rest=at - 0.05 * n + 0.05,
            )
        x.key("b", hits[0] - 0.15, m.COVER, -0.56, 0)
        for n, t in enumerate(hits):
            if n != 3:
                x.key(
                    "b",
                    t + 0.06,
                    replace(m.COVER, bend=m.COVER.bend + 5, hips=(-0.09, 0, 0.75)),
                    -0.58 - 0.05 * n,
                    0,
                    "settle",
                )
        x.lands(hits[3], "a", "L", (replace(m.CAUGHT, bend=-6, chin=-12), -0.70, 0))
        x.key("b", hits[3] + 0.4, m.COVER, -0.78, 0)
        x.throw(
            "b",
            hits[3] + 0.68,
            m.JAB,
            "L",
            -0.84,
            back=m.COVER,
            load=0.12,
            after=0.2,
            rest=-0.86,
            wind=m.SHELL,
        )
        x.throw(
            "b",
            hits[5] + 0.62,
            m.JAB,
            "L",
            -0.96,
            back=m.SHELL,
            load=0.16,
            after=0.3,
            rest=-1.00,
            wind=m.SHELL,
        )
        return x.ready()

    def read(self) -> Exchange:
        """The same left hand three times: it lands, it misses, and then it costs him."""
        lands, answer = self.cues("punch_head", after=self.reasons[1], before=self.reasons[2])
        miss, last = self.cues("punch_miss", after=self.reasons[1], before=self.reasons[2])
        self.read_at = (lands, miss, last, answer)
        x, m = Exchange(self.world, self.reasons[1] - 1.4), moves
        for n, t in enumerate((lands, miss, last)):
            x.throw("a", t, m.STRAIGHT, "L", 0.40 - 0.02 * n, 0.08, load=0.24, rest=0.58)
        x.key("b", lands - 0.1, m.SHELL, -0.52)
        x.lands(lands, "a", "L", (replace(m.CAUGHT, bend=-7, chin=-14), -0.54, 0))
        x.key("b", lands + 0.6, m.SHELL, -0.62)
        x.key("b", miss - 0.16, m.SHELL, -0.60)
        x.key("b", miss + 0.02, m.SLIP, -0.66, 0, "settle")
        x.key("b", miss + 0.6, m.SHELL, -0.58)
        x.key("b", last - 0.18, m.SHELL, -0.56)
        x.key(
            "b",
            last,
            replace(m.DUCK, bend=20, tip=-12, hips=(0.02, -0.10, 0.70)),
            -0.52,
            -0.08,
            "settle",
        )
        # He is already inside it, and the right hand goes over the top.
        x.throw(
            "b",
            answer,
            m.STRAIGHT,
            "R",
            -0.42,
            -0.08,
            back=m.SHELL,
            load=0.14,
            after=0.5,
            rest=-0.62,
            wind=replace(m.COCKED, bend=18, tip=-8, hips=(0.06, -0.08, 0.72)),
        )
        x.keys["a"] = [k for k in x.keys["a"] if not last < k.t]
        x.lands(answer, "b", "R", (m.CAUGHT, 0.46, 0.06))
        x.key("a", answer + 0.3, m.REELING, 0.60, 0.06, "settle")
        x.key("a", answer + 1.2, m.GUARD, 0.80, 0.02)
        return x.ready()

    def hard_to_hit(self) -> Exchange:
        """Five punches, five answers: he leans, rolls, ducks, leans again, and catches the last."""
        hits = self.cues(
            "punch_miss", "punch_blocked", after=self.reasons[2], before=self.reasons[3]
        )
        self.hard = hits
        x, m = Exchange(self.world, self.reasons[2] - 1.4), moves
        lean = replace(m.SLIP, bend=-20, hips=(-0.16, 0, 0.77))
        thrown = ((m.STRAIGHT, "L", lean, -0.66), (m.STRAIGHT, "L", m.ROLL, -0.60), (m.HOOK, "R", m.DUCK, -0.52),
                  (m.STRAIGHT, "L", lean, -0.66), (m.JAB, "R", replace(m.PARRY, right=(0.36, 0.02, 1.44)), -0.60))  # fmt: skip
        for t, (blow, glove, dodge, where) in zip(hits, thrown, strict=True):
            x.throw("a", t, blow, glove, 0.42, 0.05, load=0.22, after=0.32, rest=0.56)
            x.key("b", t - 0.20, m.SHELL, -0.55)
            x.key("b", t - 0.01, dodge, where, 0, "settle")
            x.key("b", t + 0.40, m.SHELL, -0.58)
        return x.ready()

    def slow_to_read(self) -> Exchange:
        """The left he should have seen coming by now."""
        (hit,) = self.cues("punch_head", after=self.reasons[3], before=self.down)
        self.hit = hit
        x, m = Exchange(self.world, self.reasons[3] - 1.4), moves
        x.key("a", hit - 1.0, m.GUARD, 0.62, 0.0)
        x.throw("a", hit, m.STRAIGHT, "L", 0.30, 0.14, load=0.26, after=0.5, rest=0.44)
        x.key("b", hit - 0.9, m.SHELL, -0.54)
        x.key("b", hit - 0.08, m.OPENED, -0.52)
        x.lands(hit, "a", "L", (m.STRUCK, -0.52, 0.0))
        x.key("b", hit + 0.26, m.REELING, -0.58, 0.0, "settle")
        x.key("b", hit + 1.0, m.BUCKLED, -0.80)
        return x.ready()

    def rewound(self) -> Exchange:
        """What the rounds look like running backwards, ending on two fresh men in round one."""
        x, m, s = Exchange(self.world, 0.0, 0.92), moves, 0.0
        x.key("a", s + 0.8, m.GUARD, 0.86)
        for n, (blow, glove, dodge) in enumerate(
            (
                (m.JAB, "R", m.SLIP),
                (m.STRAIGHT, "L", m.COVER),
                (m.HOOK, "R", m.DUCK),
                (m.STRAIGHT, "L", m.ROLL),
            )
        ):
            t = s + 1.6 + 0.95 * n
            x.throw("a", t, blow, glove, 0.44, 0.04, rest=0.58)
            x.key("b", t - 0.2, m.SHELL, -0.56)
            x.key("b", t, dodge, -0.62, 0, "settle")
            x.key("b", t + 0.4, m.SHELL, -0.58)
        return x.ready()

    # --- The camera ---------------------------------------------------------------------------------

    def camera(self) -> CameraPath:
        up, down, end = self.up, self.down, self.end
        q = self.reasons
        s1, s2, s3, s4 = STOPS

        def at(stop: Vector, x: float, y: float, z: float) -> tuple[float, float, float]:
            return (stop.x + x, stop.y + y, stop.z + z)

        return CameraPath(
            # Close on the blue man's face, then round him until the red man is there, in the far corner.
            (0.0, view(150, 1.15, 1.02, (-2.36, -2.36, 1.12), 52)),
            (3.4, view(112, 1.45, 1.00, (-2.36, -2.36, 1.02), 48)),
            (6.0, view(64, 1.95, 1.12, (-2.20, -2.20, 0.92), 42)),
            (8.4, view(4, 2.45, 1.45, (-1.80, -1.55, 0.92), 36)),
            (10.6, view(-30, 3.30, 1.62, (-1.05, -0.85, 0.90), 34)),
            (up - 0.3, view(-38, 4.30, 1.85, (-0.45, -0.40, 0.80), 33)),
            # Straight up, looking down at them, past the lamps and out between the beams.
            (up + 1.0, view(-44, 3.90, 4.20, (-0.20, -0.20, 0.50), 28)),
            (up + 2.0, view(-52, 1.50, 9.80, (0.0, 0.0, 0.20), 28)),
            (up + 3.6, view(-50, 1.60, 25.0, (0.0, 0.0, 0.0), 30)),
            # And the head comes up.
            (up + 5.2, view(-36, 16.0, 39.0, (9.0, 12.0, 14.0), 26)),
            (up + 7.4, view(-30, 34.0, 42.0, (17.0, 30.0, 32.0), 25)),
            (q[0] - 2.2, view(-28, 31.0, 41.5, (17.0, 30.0, 33.0), 26)),
            # 1. In through the ropes, and half way round.
            (q[0] + 0.4, view(-22, 4.10, s1.z + 1.70, at(s1, 0.0, 0, 1.00), 38, 0, 0.10)),
            (q[0] + 3.0, view(6, 3.30, s1.z + 1.30, at(s1, -0.12, 0, 1.08), 40, 0, 0.12)),
            (q[1] - 1.6, view(22, 3.40, s1.z + 1.35, at(s1, -0.30, 0, 1.05), 40, 0, 0.12)),
            (q[1] - 0.8, view(8, 12.0, s1.z + 6.5, tuple((s1 + s2) / 2), 30, 7)),
            # 2.
            (q[1] + 0.3, view(-24, 3.70, s2.z + 1.45, at(s2, 0.02, 0, 1.06), 40, 0, 0.12)),
            (q[1] + 3.4, view(-4, 3.10, s2.z + 1.25, at(s2, -0.05, 0, 1.12), 41, 0, 0.12)),
            (q[2] - 1.6, view(12, 3.05, s2.z + 1.25, at(s2, 0.06, 0, 1.12), 41, 0, 0.12)),
            (q[2] - 0.8, view(-6, 12.0, s2.z + 5.0, tuple((s2 + s3) / 2), 30, -7)),
            # 3.
            (q[2] + 0.4, view(24, 3.70, s3.z + 1.35, at(s3, -0.05, 0, 1.04), 40, 0, 0.12)),
            (q[2] + 3.2, view(2, 3.05, s3.z + 1.20, at(s3, -0.12, 0, 1.10), 41, 0, 0.12)),
            (q[3] - 1.5, view(-16, 3.15, s3.z + 1.25, at(s3, -0.12, 0, 1.08), 41, 0, 0.12)),
            (q[3] - 0.7, view(4, 12.0, s3.z + 6.0, tuple((s3 + s4) / 2), 30, 7)),
            # 4. Slower here, then once round the frozen punch.
            (q[3] + 0.5, view(-18, 3.60, s4.z + 1.35, at(s4, 0.0, 0, 1.04), 40, 0, 0.12)),
            (self.hit - 0.15, view(2, 2.95, s4.z + 1.15, at(s4, -0.14, 0.04, 1.12), 42, 0, 0.10)),
            (self.hit + 0.3, view(9, 2.45, s4.z + 1.12, at(s4, -0.28, 0.03, 1.28), 43, 0, 0.12)),
            (self.hit + 2.6, view(52, 2.55, s4.z + 1.00, at(s4, -0.26, 0.03, 1.28), 42, 2, 0.14)),
            (down - 0.1, view(84, 2.80, s4.z + 1.15, at(s4, -0.22, 0.03, 1.25), 41, 0, 0.12)),
            # Down through the roof and the lamps, and level out in front of them.
            (down + 0.8, view(40, 26.0, 62.0, (1.0, 46.0, 24.0), 26, -5)),
            (down + 1.9, view(36, 2.5, 24.0, (0.0, 0.0, 0.0), 28, 0)),  # between two beams
            (down + 2.8, view(16, 2.7, 5.00, (0.0, 0.0, 0.60), 30)),  # and inside the square of lamps
            (down + 4.0, view(-10, 5.6, 1.75, (0.0, 0.0, 0.95), 36)),
            (end, view(2, 5.4, 1.20, (0.0, 0.0, 1.52), 27)),
        )  # fmt: skip

    def scenery(self) -> None:
        w = self.world
        stage.light((-3.4, -2.6, 6.4), 3.2, 0.24)
        self.seats = {"a": ((2.42, 2.42), -45), "b": ((-2.42, -2.42), 135)}
        for (x, y), facing in self.seats.values():
            arena.stool(Vector((x * 1.02, y * 1.02, 0)), facing)
        arena.lights()
        w.rings += [arena.Ring("NESW", stop) for stop in STOPS]
        m, a = moves, southpaw
        moments = [
            (put(a(m.GUARD), 0.62, 0, RIGHT), put(m.SHELL, -0.55, 0, LEFT)),
            (put(a(m.STRAIGHT), 0.40, 0.06, RIGHT), put(m.CAUGHT, -0.52, 0, LEFT)),
            (put(a(m.CAUGHT), 0.50, 0, RIGHT), put(m.STRAIGHT, -0.36, 0, LEFT)),
            (put(a(m.HELD), 0.34, 0.1, RIGHT), put(m.HOLDING, -0.20, -0.1, LEFT)),
            (put(a(m.STRAIGHT), 0.46, 0.06, RIGHT), put(m.ROLL, -0.60, 0, LEFT)),
            (put(a(m.WOBBLE), 0.90, 0.3, RIGHT), put(m.JAB, -0.30, 0, LEFT)),
            (
                put(a(m.SEATED), *self.seats["a"][0], -45),
                put(m.SEATED_BACK, *self.seats["b"][0], 135),
            ),
        ]
        start, stop = self.up + 2.2, self.down + 2.2
        flight = []
        for k in range(120):
            v = self.path.at(start + (stop - start) * k / 119)
            turn = math.radians(v.round)
            flight.append(
                Vector(
                    (v.aim[0] + math.sin(turn) * v.away, v.aim[1] - math.cos(turn) * v.away, v.up)
                )
            )
        small = SmallRings(w.men["a"], w.men["b"], moments)
        self.sky = Sky(small, flight, [HOME, *STOPS])
        # Someone is always in the rings we are going to visit, and in the one we left.
        self.doubles = [small.pair(stop, n % 2) for n, stop in enumerate(STOPS)] + [
            small.pair(HOME, 6)
        ]
        self.dark: float | None = None

    # --- Frame by frame -----------------------------------------------------------------------------

    def frame(self, t: float) -> None:
        w = self.world
        # Dark before the crowd is near enough to be drawn, or rings far below would show between the seats.
        shown = go(t, self.up + 2.7, self.up + 4.6) * (
            1 - go(t, self.down + 0.75, self.down + 1.35)
        )
        if shown != self.dark:
            self.sky.light(shown)
            for ring in w.rings[1:]:
                ring.show(shown > 0)
            self.dark = shown
        self.men(t)
        near = t < self.up + 3.4 or t > self.down + 1.2
        w.crowd.obj.hide_render = not near
        if near:
            rise = 0.10 if t < self.down else 0.10 + 0.55 * go(t, self.down + 2.6, self.down + 4.2)
            w.crowd.move(on_twos(t, 0.0), rise)
        w.look(self.path.at(t))
        if t < self.up:
            for who in "ab":
                w.label(f"head_{who}", self.heads[who] + Vector((0, 0, 0.16)))

    def men(self, t: float) -> None:
        """Two pairs of men take turns, so the next fight is under way before the camera gets there."""
        w, q = self.world, self.reasons
        for who in ("a", "b", "a2", "b2"):
            w.men[
                who
            ].rig.location.z = -900  # out of the picture, unless something below brings him back
        real = {}  # which rings have full-size men in them: 0 to 3 are the fights, 4 is home
        if t < self.up + 3.6:
            real[4] = ""
            self.seated(t, "")
        elif t < self.down:
            now = sum(t >= k - 0.8 for k in q[1:])  # which fight the camera is at, or flying to
            for n in (now, now + 1 if t > self._half(now) or now == 0 else now - 1):
                if 0 <= n < 4:
                    real[n] = "2" if n % 2 else ""
                    self.fight(n, t, real[n])
        else:
            real = {3: "2", 4: ""}
        for n, double in enumerate(self.doubles):
            for obj in double:
                obj.hide_render = n in real or (n == 4 and self.dark == 0)
        if t >= self.down:
            left = max(0.0, self.down + 4.5 - t)
            # Faster, the further there is to go back.
            self.home.play(self._back(left), "", HOME, calm=1.0)
            self.fight(3, t, "2")

    def fight(self, n: int, t: float, pair: str) -> None:
        """One of the four. The last of them stops on the punch."""
        held = t - self.hit if n == 3 and t >= self.hit else None
        self.fights[n].play(min(t, self.hit) if n == 3 else t, pair, STOPS[n], held=held)

    def _half(self, n: int) -> float:
        q = self.reasons
        return q[n] + 2.0 if n < 3 else 1e9

    @staticmethod
    def _back(left: float) -> float:
        return 1.35 * left

    def seated(self, t: float, pair: str) -> None:
        w = self.world
        now = on_twos(t, 0.0)
        for who, base, phase in (("a", southpaw(moves.SEATED), 0.9), ("b", moves.SEATED_BACK, 0.0)):
            (x, y), facing = self.seats[who]
            w.men[who + pair].ring = HOME
            pose = moves.panting(
                put(base, x, y, facing), now, 1.0, phase, 1.35 if who == "b" else 1.2
            )
            self.heads[who] = w.men[who + pair].apply(pose)["head"]

    def proof(self) -> dict:
        pace, read, hard, slow = self.fights
        lands, miss, last, answer = self.read_at
        return {
            "pace_thrown": [sum(who == k for _, who, _ in pace.blows) for k in "ab"],
            "read_first_left_to_chin_cm": read.gap_cm(lands),
            "read_second_left_to_chin_cm": read.gap_cm(miss),
            "read_third_left_to_chin_cm": read.gap_cm(last),
            "read_answer_right_to_chin_cm": read.gap_cm(answer, "R", "b"),
            "hard_to_hit_nearest_cm": min(hard.gap_cm(t, glove) for t, _, glove in hard.blows),
            "slow_left_to_chin_cm": slow.gap_cm(self.hit),
        }


SHOTS = dict.fromkeys(("the_stools", "the_sky", "four_reasons", "go_back"), OneTake)
