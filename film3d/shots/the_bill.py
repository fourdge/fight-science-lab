"""The Bill: what the body shots cost him, counted on his own ribs, and the one round he takes back.

Slot A is the southpaw doing the damage, slot B the man paying for it. Every time comes from the scene file, every blow
from its sounds, and every count of marks and gloves from the model, through the plan.
"""

from __future__ import annotations

import math
from dataclasses import replace
from types import SimpleNamespace

import arena
import bmesh
import bpy
import moves
import numpy as np
import stage
from blows import BELT, OPEN_RIBS, SPENT, body_of, digs, on_skin, shaken
from exchange import Exchange, on_twos, put
from mathutils import Vector
from moves import Key, Track, clip, go
from shoot import CameraPath, World, view
from sky import small_man

HOME = Vector((0, 0, 0))


class ClosingIn:
    """Rounds seven and eight. The camera goes in with the left hand: from the side, and then over his shoulder."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        assert w.southpaw("a") and not w.southpaw("b"), "written for a southpaw in slot A"
        beat = w.beat("closing_in")
        self.start, self.end = beat.start, beat.end
        self.hits = w.cues("punch_body", beat.start, beat.end)
        self.blocked = w.cues("punch_blocked", beat.start, beat.end)
        (self.level,) = w.cues("punch_head", beat.start, beat.end)  # how he came to be level
        self.fight = self.pressing()
        seven, eight = self.hits
        r7, r8 = self.ribs
        self.path = CameraPath(
            (self.start, view(-28, 4.6, 1.50, (0.0, 0, 1.10), 37)),
            (seven - 0.85, view(-20, 3.8, 1.34, (-0.10, 0, 1.17), 37)),
            # Close, but never so close that either man leaves the picture.
            (seven - 0.04, view(-9, 2.05, 1.08, tuple(r7 + Vector((0.30, 0, 0.09))), 38, -4)),
            (seven + 0.60, view(-2, 2.00, 1.06, tuple(r7 + Vector((0.30, 0, 0.09))), 38, -2)),
            (seven + 1.35, view(16, 3.4, 1.40, (-0.55, 0, 1.17), 37)),
            (eight - 0.80, view(44, 3.1, 1.62, (-0.95, 0, 1.15), 37)),
            (eight - 0.04, view(58, 1.95, 1.55, tuple(r8 + Vector((0.14, 0.02, 0.02))), 38, 4)),
            (eight + 0.60, view(62, 2.20, 1.50, tuple(r8 + Vector((0.12, 0.02, 0.10))), 37, 2)),
            (eight + 1.90, view(12, 4.9, 1.60, (-1.05, 0, 1.12), 36)),
            (self.end + 0.3, view(-6, 5.3, 1.75, (-1.10, 0, 1.12), 36)),
        )
        if not w.bare:
            stage.light((-3.4, -3.2, 5.2), 3.2, 0.26)

    def pressing(self) -> Exchange:
        m, x = moves, Exchange(self.world, self.start - 0.8, 0.70)
        (jab7, jab8), (seven, eight) = self.blocked, self.hits
        x.throw("b", self.level, m.STRAIGHT, "R", -0.36, 0.0, load=0.24, after=0.40, rest=-0.56, back=m.SHELL)  # fmt: skip
        x.lands(self.level, "b", "R", (m.CAUGHT, 0.48, 0.04))
        x.key("a", self.level + 0.30, replace(m.REELING, bend=-9), 0.60, 0.05, "settle")
        x.key("a", jab7 - 0.5, m.GUARD, 0.56, 0.03)
        x.key("b", jab7 - 0.4, m.SHELL, -0.58)
        x.throw("a", jab7, m.JAB, "R", 0.36, 0.03, load=0.22, after=0.36, rest=0.50)
        x.blocked(jab7, "a", "R", (OPEN_RIBS, -0.58, 0.0), "glove.R")
        self.ribs = [digs(x, seven, 0.24, -0.60, sinks=0.22)]
        # Round eight, a metre nearer the ropes.
        x.key("a", seven + 0.8, m.GUARD, 0.38, 0.03)
        x.key("b", seven + 1.05, SPENT, -1.02)
        x.key("a", jab8 - 0.45, m.GUARD, -0.34, 0.04)
        x.key("b", jab8 - 0.3, m.SHELL, -1.46)
        # This time it is the right hook that keeps the other man's hands up.
        x.throw("a", jab8, m.HOOK, "R", -0.62, 0.03, load=0.24, after=0.34, rest=-0.46)
        x.blocked(jab8, "a", "R", (replace(OPEN_RIBS, tip=-5), -1.46, 0.0), "glove.L")
        self.ribs.append(digs(x, eight, -0.64, -1.48, sinks=0.26))
        x.key("a", eight + 1.1, m.GUARD, -0.42, 0.05)
        x.key("b", eight + 1.5, SPENT, -1.76)
        x.key("a", eight + 1.9, m.GUARD, -0.56, -0.06)
        x.key("b", eight + 2.3, replace(m.SHELL, bend=6, chin=20), -1.74, -0.06)
        x.key("a", eight + 3.0, m.GUARD, -0.40, 0.04)
        x.key("b", eight + 3.4, replace(m.SHELL, bend=9, chin=22), -1.72, 0.02)
        x.key("a", eight + 4.2, m.GUARD, -0.58, 0.0)
        return x.ready()

    def frame(self, t: float) -> None:
        w, x = self.world, self.fight
        now = x.drawn(t)
        x.play(now, "", HOME, calm=0.9 + 0.5 * go(t, self.hits[1] + 1, self.hits[1] + 2), twos=False)  # fmt: skip
        for hit, ribs in zip(self.hits, self.ribs, strict=True):
            age = now - hit
            if 0 <= age < 0.10:
                # Short, and close to the glove. As he folds it would cross his face, and look like blood.
                stage.burst(ribs, Vector((-1, -0.35, 0.1)), 0.20 + 0.18 * go(age, 0, 0.12), colour=1)  # fmt: skip
            if 0 <= age < 0.5:  # past the camera, not into it
                stage.sweat(ribs + Vector((0.02, -0.03, 0.03)), Vector((0.8, 0.3, 0.75)), 0.05 + age, count=34)  # fmt: skip
        w.crowd.move(now, 0.15 + 0.5 * go(t, self.hits[1], self.hits[1] + 0.5) * (1 - go(t, self.end - 1.6, self.end)))  # fmt: skip
        shot = self.path.at(t)
        shot.aim = tuple(Vector(shot.aim) + shaken(t, self.hits, 0.045))
        w.look(shot)

    def proof(self) -> dict:
        x, w = self.fight, self.world
        out = {"to_ribs_cm": [], "above_belt_cm": [], "his_left_hand": []}
        for hit in self.hits:
            glove = x.spots("a", hit)
            x.spots("b", hit)
            out["to_ribs_cm"].append(100 * on_skin(w.men["b"], glove["glove.L"])[1])
            out["above_belt_cm"].append(100 * (glove["glove.L"].z - BELT * w.scale("b")))
            out["his_left_hand"].append(glove["glove.L"].x < glove["glove.R"].x)
        return out


# --- The count ----------------------------------------------------------------------------------------


class Marks:
    """Splashes of ink that stay on his skin, wherever he moves. Every one of them is a body shot he took."""

    def __init__(self, man, count: int, pose):
        self.man, self.count = man, count
        man.apply(pose)
        co, normal = self._skin()
        s = man.rig.scale[0]
        x, y, z = co.T
        ribs = (z > (BELT + 0.03) * s) & (z < 1.255 * s) & (np.abs(x) < 0.17 * s) & (normal[:, 1] < -0.30) & (y < 0.05)  # fmt: skip
        spots = np.flatnonzero(ribs)
        # Each new mark goes where there is most room, so that they can be counted.
        chosen = [spots[np.argmin(np.abs(co[spots] - (0.07 * s, -0.12, 1.16 * s)).sum(1))]]
        far = np.linalg.norm(co[spots] - co[chosen[0]], axis=1)
        while len(chosen) < count:
            chosen.append(spots[int(far.argmax())])
            far = np.minimum(far, np.linalg.norm(co[spots] - co[chosen[-1]], axis=1))
        self.apart = min(np.linalg.norm(co[a] - co[b]) for k, a in enumerate(chosen) for b in chosen[:k])  # fmt: skip
        rng = np.random.default_rng(7)
        self.at = rng.permutation(
            chosen
        )  # we don't know where they land, so neither colour favours a side
        self.shape = rng.uniform(0.72, 1.18, (count, 14))
        self.size = rng.uniform(0.0150, 0.0185, count)

    def _skin(self) -> tuple[np.ndarray, np.ndarray]:
        bpy.context.view_layer.update()
        obj = body_of(self.man).evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = obj.to_mesh()
        world = np.array(obj.matrix_world)
        co = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", co)
        normal = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("normal", normal)
        obj.to_mesh_clear()
        normal = normal.reshape(-1, 3) @ world[:3, :3].T
        return co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3], normal / np.linalg.norm(normal, axis=1, keepdims=True)  # fmt: skip

    def draw(self, t: float, times: list[float], usual: int) -> None:
        co, normal = self._skin()
        for colour, those in ((2, range(usual)), (1, range(usual, self.count))):
            bm = bmesh.new()
            for n in those:
                age = t - times[n]
                if age <= 0:
                    continue
                grown = go(age, -0.05, 0.10) * (1 + 0.55 * math.exp(-11 * age))
                self._splash(bm, Vector(co[self.at[n]]), Vector(normal[self.at[n]]), self.size[n] * grown, n)  # fmt: skip
            if bm.verts:
                stage._air("burst", bm, colour)
            else:
                bm.free()

    def _splash(self, bm, at: Vector, out: Vector, size: float, n: int) -> None:
        side = out.cross(Vector((0.13, 0.05, 1))).normalized()
        up = out.cross(side)
        middle = at + out * 0.009
        rim = []
        for k, far in enumerate(self.shape[n]):
            a = 2 * math.pi * k / len(self.shape[n])
            rim.append(bm.verts.new(middle + (side * math.cos(a) + up * math.sin(a)) * size * far))
        bm.faces.new(rim)


class TheMarks:
    """He stands alone in the light. The marks go on, he feels them, and then he shows what is left."""

    STANDS = moves.Pose(  # arms away from his sides, like a figure in an anatomy book
        hips=(0, 0, 0.865), bend=1, chin=4, left=(0.10, 0.43, 0.90), left_elbow=(-0.3, 1, -0.4),
        right=(0.10, -0.43, 0.90), right_elbow=(-0.3, -1, -0.4), left_foot=(0.02, 0.17, 0), right_foot=(-0.02, -0.18, 0),
        left_toes=16, right_toes=-16,
    )  # fmt: skip
    SAGS = replace(  # hands on his thighs, fighting for air
        STANDS, hips=(-0.17, 0, 0.775), bend=43, chin=-6, left=(0.18, 0.21, 0.62), left_elbow=(-0.3, 1, 0.2),
        right=(0.16, -0.22, 0.62), right_elbow=(-0.3, -1, 0.2),
    )  # fmt: skip
    ACROSS, ROWS, APART, UP = 13, (1.62, 1.36, 1.10), 0.205, 1.22

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="", crowd=False, men="b")
        beat, bill = w.beat("body_shots"), plan["bill"]["b"]
        self.start, self.end = beat.start, beat.end
        self.usual, self.here = bill["body_shots_usual"], bill["body_shots_here"]
        # How many he throws a round in the first four rounds, and how many fewer in the last four.
        self.thrown, self.fewer = round(sum(bill["pace_here"][:4]) / 4), bill["late_drop_here"]
        assert self.thrown <= self.ACROSS * len(self.ROWS), "more punches than places to hang them"
        _, tonight, slows, little, by_the_end, affords = beat.lines
        thuds = w.cues("punch_body", beat.start, beat.end)
        few, many = [t for t in thuds if t < tonight], [t for t in thuds if t > tonight]
        self.times = self.spread(few[0], few[-1] + 0.75, self.usual)
        self.times += self.spread(many[0], many[-1] + 0.65, self.here - self.usual)
        self.jabs = w.cues("punch_miss", beat.start, beat.end)
        self.last = self.jabs.pop()
        self.hang = [self.jabs[0] + 0.02 + 1.35 * n / self.thrown for n in range(self.thrown)]
        self.drop = [w.cue("time_stops") + 0.10 + 0.22 * k for k in range(self.fewer)]
        self.acts = self.act(slows, little, by_the_end)
        self.path = CameraPath(
            (self.start, view(-24, 2.25, 1.34, (0, 0, 1.24), 40, 0, 0.17)),
            (few[0], view(-10, 1.72, 1.28, (0, 0, 1.215), 40, 0, 0.17)),
            (tonight, view(8, 1.62, 1.25, (0, 0, 1.20), 40, 0, 0.17)),
            (slows - 0.3, view(16, 1.66, 1.24, (0, 0, 1.20), 40, 0, 0.17)),
            (slows + 1.4, view(6, 2.20, 1.12, (0, -0.10, 1.08), 40, 0, 0.14)),
            (little - 0.3, view(-14, 2.45, 1.10, (0, -0.10, 1.06), 40, 0, 0.12)),
            (by_the_end + 0.1, view(-83, 4.85, 1.30, (0, -1.62, 1.27), 36)),
            (affords, view(-93, 4.78, 1.28, (0, -1.66, 1.24), 36)),
            (self.last + 0.05, view(-74, 3.35, 1.24, (0, -0.72, 1.24), 38)),
            (self.end + 0.2, view(-66, 3.05, 1.26, (0, -0.60, 1.26), 38)),
        )
        if not w.bare:
            stage.light((-2.6, -3.6, 4.8), 3.3, 0.20)
            for obj in w.rings[0].parts:
                obj.hide_render = obj.name != "canvas"
            self.marks = Marks(w.men["b"], self.here, put(self.STANDS, 0, 0, 0))
            self.gloves = self.hung()

    @staticmethod
    def spread(start: float, end: float, count: int) -> list[float]:
        return [start + (end - start) * n / max(1, count - 1) for n in range(count)]

    def act(self, slows: float, little: float, by_the_end: float) -> Track:
        m, p = moves, self.STANDS
        guard = replace(m.SHELL, bend=3, chin=14)
        keys = [Key(self.start, put(p, 0, 0, 0)), Key(slows - 0.1, put(replace(p, chin=9, bend=4), 0, 0, 0)),
                Key(slows + 1.1, put(self.SAGS, 0, 0, 0)), Key(little - 0.1, put(self.SAGS, 0, 0, 0)),
                Key(little + 0.9, put(guard, 0, 0, 0), "settle")]  # fmt: skip
        for jab in [*self.jabs, self.last]:
            clean = jab == self.last
            keys += [Key(jab - 0.16, put(replace(guard, hips=(-0.02, 0, 0.79)), 0, 0, 0)),
                     Key(jab, put(m.FLICK if not clean else replace(m.JAB, look=60), 0, 0, 0), "snap"),
                     Key(jab + (0.24 if not clean else 0.5), put(guard, 0, 0, 0), "settle")]  # fmt: skip
        return Track(keys, self.world.scale("b"))

    # --- The gloves in the air ----------------------------------------------------------------------

    def hung(self) -> list[bpy.types.Object]:
        """One glove for every punch he throws in a round, copied from his own as it lands."""
        man = self.world.men["b"]
        spots = man.apply(put(moves.JAB, 0, 0, 0))
        self.fist = spots["glove.L"].copy()
        parts = [p for p in man.rig["parts"] if p.endswith(("glove.L", "cuff.L"))]
        mesh = small_man(SimpleNamespace(rig={"parts": parts}), 2600)
        co = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", co)
        mesh.vertices.foreach_set("co", (co.reshape(-1, 3) - np.array(self.fist)).ravel())
        out = []
        for n in range(self.thrown):
            obj = bpy.data.objects.new("hung", mesh)
            obj.scale = (0.84,) * 3  # a gap between one and the next
            obj.pass_index = 60 + n % 10  # neighbours differ, so a line is drawn between them
            bpy.context.scene.collection.objects.link(obj)
            out.append(obj)
        return out

    def place(self, n: int) -> Vector:
        """Read like a page: along the top row first. The last few are at the end of the bottom one."""
        row, along = divmod(n, self.ACROSS)
        return Vector((0, -self.UP - self.APART * along, self.ROWS[row] * self.world.scale("b")))

    def hang_up(self, t: float) -> None:
        for n, (obj, at) in enumerate(zip(self.gloves, self.hang, strict=True)):
            obj.hide_render = t < at
            if t < at:
                continue
            k, home = moves.EASE["settle"](clip((t - at) / 0.36)), self.place(n)
            obj.location = self.fist.lerp(home, k) + Vector((0, 0, 0.010 * math.sin(1.7 * t + n)))
            obj.rotation_euler = (0, 0, 0)
            late = n - (self.thrown - self.fewer)
            if late >= 0 and t > self.drop[late]:
                age = t - self.drop[late]
                floor = 0.075
                high = home.z - 4.9 * age * age
                landed = math.sqrt((home.z - floor) / 4.9)
                if age > landed:  # one small bounce, and it lies there
                    since = age - landed
                    high = floor + max(0.0, 1.1 * since - 4.9 * since * since)
                obj.location.z = high
                obj.rotation_euler = (min(1.0, age / landed) * (1.1 + 0.4 * late), 0.5 * min(1.0, age / landed), 0)  # fmt: skip
                obj.pass_index = 90 + n % 10

    def frame(self, t: float) -> None:
        w = self.world
        now = on_twos(t, self.last if t > self.last - 0.6 else self.times[0])
        slows, little = w.beat("body_shots").lines[2:4]
        hurt = go(t, slows - 0.4, slows + 0.8) * (1 - go(t, little + 0.2, little + 1.6))
        pose = moves.panting(self.acts.at(now), now, 0.55 + 1.5 * hurt, 0.0, 1.5 - 0.35 * hurt)
        w.men["b"].apply(pose)
        self.marks.draw(now, self.times, self.usual)
        self.hang_up(t)
        w.look(self.path.at(t))
        # For the words. Counted from what is on him and in the air, not worked out again.
        w.anchors["marks"] = [sum(a < now for a in self.times[: self.usual]), sum(a < now for a in self.times)]  # fmt: skip
        fallen = sum(t > d for d in self.drop)
        w.anchors["gloves"] = [sum(t >= a for a in self.hang), sum(t >= a for a in self.hang) - fallen]  # fmt: skip
        w.label("hung", self.place(0) + Vector((0, 0.10, 0.20)))
        w.label("fell", self.place(self.thrown - 2) * 1.0 - Vector((0, 0, 0.62)))

    def proof(self) -> dict:
        marks = Marks(self.world.men["b"], self.here, put(self.STANDS, 0, 0, 0))
        co, _ = marks._skin()
        lowest = min(co[i][2] for i in marks.at) - BELT * self.world.scale("b")
        return {
            "marks": [self.usual, self.here],
            "last_mark_before_end": self.times[-1] < self.end,
            "marks_apart_cm": 100 * float(marks.apart),
            "lowest_mark_above_belt_cm": 100 * float(lowest),
            "gloves": [self.thrown, self.thrown - self.fewer],
        }


# --- For real -----------------------------------------------------------------------------------------


class WoreHimDown:
    """2009. Punches in threes and fours, a man going backwards more and more slowly, and the referee."""

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a other", team=3)
        beat = w.beat("it_wore_him_down")
        self.start, self.end = beat.start, beat.end
        _, self.slows, self.stops = beat.lines
        self.heads = w.cues("punch_head", beat.start, beat.end)
        (self.body,) = w.cues("punch_body", beat.start, beat.end)
        self.blocks = w.cues("punch_blocked", beat.start, beat.end)
        self.fight = self.chasing()
        arrives = self.stops + 1.15
        self.steps_in = SimpleNamespace(goes=arrives - 1.3, start=(-2.72, 1.35), end=(-1.42, 0.52), pace=1.25, there=arrives)  # fmt: skip
        self.path = CameraPath(
            (self.start, view(-16, 4.5, 1.45, (-0.10, 0, 0.90), 36, 0, 0.225)),
            (self.heads[1], view(-8, 4.1, 1.38, (-0.55, 0, 0.92), 36, 0, 0.225)),
            (self.slows, view(0, 4.2, 1.35, (-0.95, 0, 0.92), 36, 0, 0.225)),
            (self.heads[3], view(8, 3.9, 1.35, (-1.35, 0, 0.93), 36, 0, 0.225)),
            (self.stops + 0.6, view(12, 4.2, 1.42, (-1.30, 0.1, 1.00), 36, 0, 0.235)),
            (self.end + 0.3, view(16, 4.5, 1.50, (-1.24, 0.1, 1.08), 36, 0, 0.25)),
        )
        if not w.bare:
            stage.light((-3.4, -3.0, 4.8))

    def chasing(self) -> Exchange:
        m = moves
        x = Exchange(self.world, self.start - 0.8, 0.70, men={"a": "a", "b": "other"}, ink={"a": 3, "b": 3})  # fmt: skip
        one, two, three, four = self.heads
        x.key("b", self.start, m.GUARD, -0.62)
        x.key("a", one - 0.55, m.GUARD, 0.50, 0.02)
        x.key("b", one - 0.2, m.GUARD, -0.52)
        x.throw("a", one, m.HOOK, "R", 0.24, 0.02, load=0.22, after=0.18, rest=0.22)
        x.lands(one, "a", "R", (replace(m.CAUGHT, bend=-4, chin=-12), -0.54, 0.0))
        self.ribs = digs(x, self.body, -0.02, -0.74)
        x.throw("a", two, m.HOOK, "R", -0.10, 0.02, load=0.16, after=0.5, rest=-0.02)
        x.lands(two, "a", "R", (replace(m.CAUGHT, bend=0, chin=-10), -0.88, 0.0))
        x.key("b", two + 0.5, SPENT, -1.10, 0, "settle")
        x.key("a", two + 1.2, m.GUARD, -0.18, 0.05)
        x.key("b", self.slows + 0.3, SPENT, -1.34)
        guard1, guard2 = self.blocks
        x.throw("a", guard1, m.JAB, "R", -0.42, 0.02, load=0.20, after=0.16, rest=-0.40)
        x.blocked(guard1, "a", "R", (replace(SPENT, bend=20), -1.36, 0.0), "glove.R")
        x.key("b", three - 0.1, replace(m.OPENED, bend=12), -1.40)
        x.throw("a", three, m.STRAIGHT, "L", -0.56, 0.04, load=0.20, after=0.16, rest=-0.54)
        x.lands(three, "a", "L", (replace(m.CAUGHT, hips=(-0.08, 0, 0.77)), -1.42, 0.0))
        x.throw("a", guard2, m.HOOK, "R", -0.72, 0.02, load=0.18, after=0.14, rest=-0.70)
        x.blocked(guard2, "a", "R", (replace(SPENT, bend=22), -1.56, 0.0), "glove.L")
        x.key("b", four - 0.1, replace(m.OPENED, bend=14, hips=(-0.02, 0, 0.75)), -1.58)
        x.throw("a", four, m.STRAIGHT, "L", -0.74, 0.04, load=0.20, after=0.5, rest=-0.62)
        x.lands(four, "a", "L", (replace(m.CAUGHT, hips=(-0.10, 0, 0.74), chin=-24), -1.60, 0.0))
        x.key("b", four + 0.3, replace(m.REELING, bend=-8), -1.80, 0.0, "settle")
        x.key("b", four + 1.1, replace(SPENT, bend=33, hips=(-0.08, 0, 0.70)), -1.98)
        x.key("b", self.end + 0.3, replace(SPENT, bend=30, chin=30, left=(0.26, 0.16, 0.92), right=(0.22, -0.16, 0.94)), -2.02)  # fmt: skip
        # Then there is a man in the way, and it is over.
        x.key("a", self.stops + 0.5, m.GUARD, -0.72, 0.0)
        x.key("a", self.stops + 1.2, m.GUARD, -0.58, 0.0)
        x.key("a", self.stops + 2.2, replace(m.LOST, chin=6), -0.20, -0.04)
        return x.ready()

    def referee(self, now: float) -> dict[str, Vector]:
        r = self.steps_in
        far = math.dist(r.start, r.end)
        man = self.world.team[2] if len(self.world.team) > 2 else self.world.men["other"]
        if now < r.there:
            pose = moves.walk(r.start, r.end, max(0.0, r.pace * (now - r.goes)))
            if now < r.goes:
                pose = replace(pose, facing=0)
            return man.apply(moves.alive(pose, now, 0.4, 2.0))
        k = go(now, r.there, r.there + 0.45)
        stop = moves.walk(r.start, r.end, far)
        # He turns to the winner, arms crossing over his head: that's all.
        wave = math.sin(5.5 * (now - r.there)) * go(now, r.there + 0.2, r.there + 0.6)
        over = replace(stop, facing=40, chin=-4, bend=2,
                       left=(0.24, 0.16 - 0.30 * wave, 1.86), left_elbow=(1, 0.4, 0), left_shoulder=(-4, 14),
                       right=(0.24, -0.16 + 0.30 * wave, 1.86), right_elbow=(1, -0.4, 0), right_shoulder=(-4, 14))  # fmt: skip
        return man.apply(moves.alive(moves.mix(stop, over, k), now, 0.4, 2.0))

    def frame(self, t: float) -> None:
        w = self.world
        now = self.fight.drawn(t, 12.0)  # an old film, a little slower than ours
        self.fight.play(now, "", HOME, calm=0.8, twos=False)
        for man in w.team[:2]:
            man.rig.location.z = -900
        self.referee(now)
        w.crowd.move(now, 0.2 + 0.7 * go(t, self.stops + 0.2, self.stops + 1.2))
        shot, gate = (
            self.path.at(t),
            round(t * 12),
        )  # the picture weaves a hair in the projector's gate
        shot.aim = (shot.aim[0] + 0.0022 * math.sin(gate * 2.3), shot.aim[1], shot.aim[2] + 0.0022 * math.sin(gate * 3.7))  # fmt: skip
        w.look(shot)

    def proof(self) -> dict:
        x, w = self.fight, self.world
        hands = ("R", "R", "L", "L")
        glove = x.spots("a", self.body)["glove.L"]
        x.spots("b", self.body)
        body = 100 * on_skin(w.men["other"], glove)[1]
        backs = [x.spots("b", t)["chest"].x for t in (self.start, self.slows, self.heads[3])]
        feet = x.spots("b", self.start)
        return {
            "to_chin_cm": [x.gap_cm(t, g) for t, g in zip(self.heads, hands, strict=True)],
            "to_ribs_cm": body,
            "goes_back_m": [backs[0] - backs[1], backs[1] - backs[2]],
            "referee_there_before_end": self.steps_in.there < self.end - 1,
            "other_left_foot_ahead_cm": 100 * (feet["foot.L"].x - feet["foot.R"].x),
        }


# --- Round nine ---------------------------------------------------------------------------------------


class RoundNine:
    """He waits, the left hand goes past, and he makes it pay. Then the bell, and the two stools from the first shot."""

    SEAT = 2.42

    def __init__(self, plan: dict, size: float):
        self.world = w = World(plan, size, ropes="NESW", crowd=True, men="a b")
        beat = w.beat("round_nine")
        self.start, self.end = beat.start, beat.end
        (self.miss,) = w.cues("punch_miss", beat.start, beat.end)
        (self.hit,) = w.cues("punch_head", beat.start, beat.end)
        (self.bell,) = w.cues("bell", beat.start, beat.end)
        self.sets = w.cues("stool", beat.start, beat.end)
        self.turned = self.bell + 0.65
        self.fight = self.pays()
        self.path = CameraPath(
            (self.start, view(-24, 4.4, 1.35, (0.0, 0, 1.12), 37)),
            (self.miss, view(-14, 3.4, 1.22, (0.02, 0, 1.22), 37)),
            (self.hit - 0.05, view(-4, 2.35, 1.12, (0.10, 0, 1.24), 37, 3)),
            (self.hit + 0.7, view(2, 2.55, 1.16, (0.14, 0, 1.23), 37, 1)),
            (self.hit + 1.7, view(6, 4.1, 1.40, (0.06, 0, 1.14), 36)),
            (self.bell - 0.3, view(9, 4.9, 1.80, (0.05, 0, 1.08), 36)),
            (self.bell + 1.2, view(8, 6.0, 3.00, (0.0, 0.1, 0.62), 34)),
            (self.end + 0.4, view(1, 8.9, 6.10, (0.0, 0.25, 0.15), 33)),
        )
        if not w.bare:
            stage.light((-3.4, -3.0, 5.6), 3.2, 0.26)
            before = set(bpy.data.objects)
            arena.stool(Vector((-self.SEAT, -self.SEAT, 0)) * 1.02, 135)
            arena.stool(Vector((self.SEAT, self.SEAT, 0)) * 1.02, -45)
            self.stools = [o for o in bpy.data.objects if o not in before]

    def pays(self) -> Exchange:
        m, x = moves, Exchange(self.world, self.start - 0.8, 0.86)
        x.key("a", self.start + 0.5, m.GUARD, 0.74, 0.03)
        x.key("b", self.start + 0.6, m.SHELL, -0.70)
        x.key("a", self.miss - 0.6, m.GUARD, 0.60, 0.03)
        x.key("b", self.miss - 0.4, m.SHELL, -0.62)
        x.throw("a", self.miss, m.STRAIGHT, "L", 0.36, 0.06, load=0.28, after=0.44, rest=0.58)
        x.key("b", self.miss, replace(m.SLIP, hips=(-0.17, -0.05, 0.775), bend=-21, tip=-9), -0.70, -0.05, "settle")  # fmt: skip
        x.key("b", self.hit - 0.8, m.SHELL, -0.62)
        x.key("a", self.hit - 0.55, m.GUARD, 0.52, 0.02)
        x.key("a", self.hit - 0.12, m.LOADED["back"], 0.46, 0.02)  # the shoulder that gives it away
        x.throw("b", self.hit, m.STRAIGHT, "R", -0.34, 0.0, load=0.24, after=0.55, rest=-0.60, back=m.SHELL)  # fmt: skip
        x.lands(self.hit, "b", "R", (m.CAUGHT, 0.46, 0.03))
        x.key("a", self.hit + 0.32, replace(m.REELING, bend=-14), 0.64, 0.05, "settle")
        x.key("a", self.hit + 1.2, m.COVER, 0.80, 0.05)
        x.key("a", self.hit + 2.2, m.GUARD, 0.72, 0.03)
        x.key("a", self.bell - 0.2, m.GUARD, 0.66, 0.03)
        x.key("b", self.bell - 0.2, m.SHELL, -0.66)
        self.walks = {}
        for who, x0, pace in (("a", 0.78, 0.86), ("b", -0.74, 0.74)):
            side = 1 if who == "a" else -1
            goes = SimpleNamespace(start=(x0, 0.04 * side), end=(side * (self.SEAT - 0.30),) * 2, pace=pace, tired=0.35 if who == "a" else 0.75)  # fmt: skip
            self.walks[who] = goes
            x.keys[who].append(Key(self.turned, moves.walk(goes.start, goes.end, 0.0, goes.tired)))
        return x.ready()

    def frame(self, t: float) -> None:
        w, now = self.world, self.fight.drawn(t)
        if now < self.turned:
            self.fight.play(now, "", HOME, calm=0.9, twos=False)
        else:
            for who, g in self.walks.items():
                pose = moves.walk(g.start, g.end, g.pace * (now - self.turned), g.tired)
                w.men[who].apply(moves.alive(pose, now, 0.3, 1.3 * (who == "b")))
        for stool, at, side in zip(self.stools, self.sets, (-1, 1), strict=True):
            out = 1.5 * (1 - go(t, at - 0.35, at))
            stool.location = (side * 0.71 * out, side * 0.71 * out, 0)
            stool.hide_render = out > 1.48
        w.crowd.move(now, 0.15 + 0.6 * go(t, self.hit, self.hit + 0.5) * (1 - 0.6 * go(t, self.bell, self.end)))  # fmt: skip
        shot = self.path.at(t)
        shot.aim = tuple(Vector(shot.aim) + shaken(t, [self.hit], 0.03))
        w.look(shot)

    def proof(self) -> dict:
        x = self.fight
        ends = {who: moves.walk(g.start, g.end, g.pace * (self.end - self.turned), g.tired).at for who, g in self.walks.items()}  # fmt: skip
        return {
            "left_misses_by_cm": x.gap_cm(self.miss, "L"),
            "right_to_chin_cm": x.gap_cm(self.hit, "R", "b"),
            "a_goes_to_his_corner": ends["a"][0] > 1.2 and ends["a"][1] > 1.0,
            "b_goes_to_his_corner": ends["b"][0] < -1.2 and ends["b"][1] < -1.0,
        }


SHOTS = {
    "closing_in": ClosingIn,
    "body_shots": TheMarks,
    "it_wore_him_down": WoreHimDown,
    "round_nine": RoundNine,
}
