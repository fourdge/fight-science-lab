"""The ring and the crowd round it. Everything here is scenery: part numbers 40 to 49, always drawn lighter than the men."""

from __future__ import annotations

import math
from itertools import pairwise

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from stage import FLOOR_KIND, dress

ROPES = 3.05  # from the middle of the ring to the ropes
EDGE = 3.75  # to the edge of the canvas
GROUND = -1.05
WHITE, PAINT = 0.5, 1.0
CROWD, ROPE, POST, PAD_A, PAD_B, SKIRT, STOOL, LAMP = 40, 41, 42, 43, 44, 45, 46, 47
TRUSS, ROOF = 5.7, 11.0  # how high the lights hang, and the roof above them


def _object(
    name: str, bm: bmesh.types.BMesh, part: int, kind: float, dark: float = 0.0
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    _paint(mesh, np.tile((kind, dark, 0.0), (len(mesh.vertices), 1)))
    dress([obj], part)
    mesh.shade_smooth()
    return obj


def _paint(mesh: bpy.types.Mesh, ink: np.ndarray) -> None:
    co = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    for name, values in (("ink", ink), ("rest", co)):
        layer = mesh.attributes.get(name) or mesh.attributes.new(name, "FLOAT_VECTOR", "POINT")
        layer.data.foreach_set("vector", np.asarray(values, np.float32).ravel())


def _tube(bm: bmesh.types.BMesh, points: list[Vector], radius: float, sides: int = 8) -> None:
    rings = []
    for i, here in enumerate(points):
        along = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        turn = along.to_track_quat("Z", "Y").to_matrix()
        angles = [2 * math.pi * k / sides for k in range(sides)]
        rings.append(
            [
                bm.verts.new(here + turn @ Vector((radius * math.cos(a), radius * math.sin(a), 0)))
                for a in angles
            ]
        )
    for a, b in pairwise(rings):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))


def _box(bm: bmesh.types.BMesh, middle, size, turn: float = 0.0) -> None:
    place = Matrix.Translation(middle) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((*size, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=place)


class Ring:
    """Canvas, corner posts, pads and ropes. `sides` lists which runs of rope to hang, so a camera can look past one."""

    def __init__(self, sides: str = "NESW", at: Vector | None = None):
        self.at = at or Vector((0, 0, 0))
        self.up = True
        before = set(bpy.data.objects)
        _ring(sides)
        self.parts = [o for o in bpy.data.objects if o not in before]
        self.ropes = {o.name.split("_")[1][0]: o for o in self.parts if o.name.startswith("ropes")}
        for obj in self.parts:
            obj.location = Vector(obj.location) + self.at

    def show(self, up: bool) -> None:
        self.up = up
        for obj in self.parts:
            obj.hide_render = not up

    def clear(self, where: Vector) -> None:
        """Take down any ropes between the camera and the ring, as a film crew would. From far away they can stay."""
        spot = where - self.at
        near = max(abs(spot.x), abs(spot.y)) < ROPES + 4.5 and abs(spot.z) < 6
        out = {"N": spot.y, "S": -spot.y, "E": spot.x, "W": -spot.x}
        for side, rope in self.ropes.items():
            rope.hide_render = not self.up or (near and out[side] > ROPES - 0.15)


def _ring(sides: str) -> None:
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=80, size=2 * EDGE)
    canvas = bpy.context.active_object
    canvas.name = "canvas"
    _paint(canvas.data, np.tile((FLOOR_KIND, 0.0, 0.0), (len(canvas.data.vertices), 1)))
    dress([canvas], 1)

    corners = {"NE": (1, 1), "SE": (1, -1), "SW": (-1, -1), "NW": (-1, 1)}
    at = ROPES + 0.10
    bm = bmesh.new()
    for x, y in corners.values():
        _tube(bm, [Vector((x * (at + 0.12), y * (at + 0.12), z)) for z in (-0.02, 1.48)], 0.05, 12)
    _object("posts", bm, POST, WHITE)
    # The two men's corners are opposite each other. The other two are neutral, and stay white.
    for name, (x, y), part, kind in (
        ("pad_a", corners["NE"], PAD_A, PAINT),
        ("pad_b", corners["SW"], PAD_B, PAINT),
        ("pad_c", corners["NW"], POST, WHITE),
        ("pad_d", corners["SE"], POST, WHITE),
    ):
        bm = bmesh.new()
        _box(bm, (x * at, y * at, 0.92), (0.20, 0.09, 1.05), math.radians(-45 if x == y else 45))
        _object(name, bm, part, kind)

    runs = {"N": ("NW", "NE"), "E": ("NE", "SE"), "S": ("SE", "SW"), "W": ("SW", "NW")}
    for side in sides:
        bm = bmesh.new()
        a, b = (Vector((*(c * ROPES for c in corners[k]), 0)) for k in runs[side])
        for height in (0.45, 0.75, 1.05, 1.35):
            sag = [
                a.lerp(b, k / 14) + Vector((0, 0, height - 0.035 * math.sin(math.pi * k / 14)))
                for k in range(15)
            ]
            _tube(bm, sag, 0.019)
        _object(f"ropes_{side}", bm, ROPE, WHITE)

    bm = bmesh.new()
    for x, y, w, d in (
        (0, EDGE, 2 * EDGE, 0.04),
        (0, -EDGE, 2 * EDGE, 0.04),
        (EDGE, 0, 0.04, 2 * EDGE),
        (-EDGE, 0, 0.04, 2 * EDGE),
    ):
        _box(bm, (x, y, GROUND / 2 - 0.01), (w, d, -GROUND))
    _object("skirt", bm, SKIRT, WHITE)


def stool(at: Vector, facing: float, bucket: float = -0.50) -> None:
    """A corner stool, a bucket that far to his left (or his right, below 0), and a bottle."""
    bm = bmesh.new()
    turn = Matrix.Rotation(math.radians(facing), 4, "Z")
    place = Matrix.Translation(at) @ turn
    bmesh.ops.create_cone(
        bm, cap_ends=True, segments=28, radius1=0.175, radius2=0.185, depth=0.05,
        matrix=place @ Matrix.Translation((0, 0, 0.385)),
    )  # fmt: skip
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        top, foot = (
            Vector((0.11 * math.cos(a), 0.11 * math.sin(a), 0.37)),
            Vector((0.19 * math.cos(a), 0.19 * math.sin(a), 0.0)),
        )
        _tube(bm, [place @ top, place @ foot], 0.012)
    side = place @ Vector((bucket, 0.12, 0))
    bmesh.ops.create_cone(
        bm, cap_ends=False, segments=24, radius1=0.115, radius2=0.15, depth=0.27,
        matrix=Matrix.Translation(side + Vector((0, 0, 0.135))),
    )  # fmt: skip
    bmesh.ops.create_cone(
        bm, cap_ends=True, segments=16, radius1=0.036, radius2=0.030, depth=0.20,
        matrix=Matrix.Translation(place @ Vector((-0.42, -0.16, 0.10))),
    )  # fmt: skip
    _object("stool", bm, STOOL, WHITE, 0.35)


def lights(span: float = 3.3) -> None:
    """The square of lamps over the ring, and the roof beams above it: what the camera climbs through."""
    bm, glow = bmesh.new(), bmesh.new()
    corner = [Vector((x * span, y * span, TRUSS)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(corner, corner[1:] + corner[:1], strict=True):
        out = Vector((a + b).to_tuple()[:2] + (0,)).normalized() * 0.32
        rails = [Vector((0, 0, 0)), out, out / 2 + Vector((0, 0, 0.30))]
        for rail in rails:
            _tube(bm, [a + rail, b + rail], 0.022)
        for k in range(12):  # the zigzag between the rails
            here, there = a.lerp(b, k / 12), a.lerp(b, (k + 1) / 12)
            _tube(bm, [here + rails[k % 2], there + rails[2]], 0.012, 6)
        for k in range(5):
            spot = a.lerp(b, (k + 0.5) / 5) + out / 2 - Vector((0, 0, 0.22))
            bmesh.ops.create_cone(
                bm, cap_ends=True, segments=20, radius1=0.17, radius2=0.10, depth=0.34,
                matrix=Matrix.Translation(spot),
            )  # fmt: skip
            bmesh.ops.create_circle(
                glow, cap_ends=True, segments=20, radius=0.15,
                matrix=Matrix.Translation(spot - Vector((0, 0, 0.18))),
            )  # fmt: skip
    for k in range(-6, 7):  # long beams one way, short ones the other
        x = 3.1 * k
        for up in (0.0, 0.8):
            _tube(bm, [Vector((x, -22, ROOF + up)), Vector((x, 22, ROOF + up))], 0.05, 6)
        for j in range(-11, 11):
            y = 2.0 * j
            _tube(
                bm,
                [Vector((x, y, ROOF)), Vector((x, y + 1, ROOF + 0.8)), Vector((x, y + 2, ROOF))],
                0.028,
                5,
            )
    for k in range(-5, 6):
        y = 4.0 * k
        _tube(bm, [Vector((-19, y, ROOF + 0.9)), Vector((19, y, ROOF + 0.9))], 0.035, 5)
    frame = _object("truss", bm, POST, WHITE)
    lamp = _object("lamps", glow, LAMP, WHITE, 1.0)
    frame.visible_shadow = lamp.visible_shadow = False


def glass(high: float = 3.4, deep: float = EDGE) -> list[bpy.types.Object]:
    """A sheet of glass across the middle of the ring: its edges and a few glints, because the rest is clear.

    The upright nearest the usual camera is left out, because it would stand in front of the men.
    """
    bm = bmesh.new()
    _tube(bm, [Vector((0, deep, 0.0)), Vector((0, deep, high))], 0.018 if deep == EDGE else 0.006)
    for z in (0.012, high):
        _tube(bm, [Vector((0, -deep, z)), Vector((0, deep, z))], 0.018)
    pane = _object("glass", bm, LAMP, WHITE, 0.75)
    pane.visible_shadow = False
    bm = bmesh.new()
    rng = np.random.default_rng(5)
    for _ in range(9):  # short slanting strokes, as an artist shows glass
        y, z, long = (
            rng.uniform(-0.77, 0.67) * deep,
            rng.uniform(0.2, 0.76) * high,
            rng.uniform(0.1, 0.26) * high,
        )
        _tube(
            bm,
            [Vector((0, y, z)), Vector((0, y + 0.55 * long * deep / EDGE, z + long))],
            0.004 if deep == EDGE else 0.002,
            5,
        )
    shine = _object("glints", bm, LAMP, WHITE, 0.45)
    shine.visible_shadow = False
    return [pane, shine]


class Crowd:
    """Rows of people, only as detailed as a sketch: a head and shoulders. They sit, sway, and get to their feet."""

    def __init__(self, rows: int = 13, seed: int = 11):
        rng = np.random.default_rng(seed)
        head, body = self._ball(2, (0.080, 0.092, 0.116)), self._bust()
        arm = self._ball(1, (0.05, 0.05, 0.24))
        verts, faces, ink, who = [], [], [], []
        spots, base = [], 0
        for row in range(rows):
            out = EDGE + 1.15 + row * 0.92
            up = GROUND + 0.88 + max(0, row - 2) * 0.27
            for side in range(4):
                for along in np.arange(-out, out, 0.60):
                    if rng.random() < 0.05:
                        continue
                    flat = np.array((along + rng.normal(0, 0.05), out + rng.normal(0, 0.06)))
                    turn = side * math.pi / 2
                    x = flat[0] * math.cos(turn) - flat[1] * math.sin(turn)
                    y = flat[0] * math.sin(turn) + flat[1] * math.cos(turn)
                    spots.append((x, y, up + rng.normal(0, 0.035)))
        for i, (x, y, z) in enumerate(spots):
            face = math.atan2(-x, y) + rng.normal(0, 0.18)  # towards the ring
            size = rng.uniform(0.93, 1.07)
            tilt = rng.normal(0, 0.05)
            hair, coat = float(rng.random() < 0.72), rng.uniform(0, 0.75)
            pieces = [(head, (tilt, -0.02, 0.505), hair), (body, (0, 0, 0), coat)]
            if rng.random() < 0.16:  # fists in the air
                pieces += [(arm, (s * 0.21, -0.05, 0.52), coat) for s in (-1, 1)]
            c, s = math.cos(face), math.sin(face)
            for (v, f), at, dark in pieces:
                p = (v + at) * size
                verts.append(
                    np.stack(
                        [p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c + y, p[:, 2] + z],
                        1,
                    )
                )
                faces.append(f + base)
                ink.append(np.tile((WHITE, dark, 0.0), (len(v), 1)))
                who.append(np.full(len(v), i))
                base += len(v)
        self.rest = np.concatenate(verts).astype(np.float32)
        self.who = np.concatenate(who)
        self.phase, self.pace = (
            rng.uniform(0, 2 * math.pi, len(spots)),
            rng.uniform(0.7, 1.4, len(spots)),
        )
        self.keen, self.late = rng.uniform(0.15, 1.0, len(spots)), rng.uniform(0, 0.45, len(spots))
        mesh = bpy.data.meshes.new("crowd")
        mesh.from_pydata(self.rest.tolist(), [], [p for f in faces for p in f.tolist()])
        self.obj = bpy.data.objects.new("crowd", mesh)
        bpy.context.scene.collection.objects.link(self.obj)
        _paint(mesh, np.concatenate(ink))
        dress([self.obj], CROWD)
        mesh.shade_smooth()
        self.obj.visible_shadow = False

    @staticmethod
    def _bust(sides: int = 12) -> tuple[np.ndarray, np.ndarray]:
        """Neck, shoulders and coat, down to well below what any camera sees."""
        profile = (
            (-1.25, 0.215, 0.150), (-0.45, 0.200, 0.140), (-0.10, 0.205, 0.138), (0.12, 0.228, 0.128),
            (0.225, 0.226, 0.108), (0.285, 0.185, 0.090), (0.325, 0.105, 0.072), (0.350, 0.058, 0.058), (0.43, 0.050, 0.052),
        )  # fmt: skip
        turn = [2 * math.pi * k / sides for k in range(sides)]
        v = [(w * math.cos(a), d * math.sin(a), z) for z, w, d in profile for a in turn]
        f = [
            (
                r * sides + k,
                r * sides + (k + 1) % sides,
                (r + 1) * sides + (k + 1) % sides,
                (r + 1) * sides + k,
            )
            for r in range(len(profile) - 1)
            for k in range(sides)
        ]
        return np.array(v), np.array(f)

    @staticmethod
    def _ball(detail: int, size) -> tuple[np.ndarray, np.ndarray]:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(
            bm, subdivisions=detail, radius=1.0, matrix=Matrix.Diagonal((*size, 1))
        )
        v = np.array([p.co[:] for p in bm.verts])
        f = np.array([[p.index for p in face.verts] for face in bm.faces])
        bm.free()
        return v, f

    def move(self, t: float, rise: float = 0.0) -> None:
        """`rise` from 0, sitting, to 1, on their feet. Some are quicker up than others."""
        up = np.clip((rise * 1.45 - self.late) / 0.55, 0, 1)
        lift = 0.42 * up * self.keen + (0.008 + 0.05 * up) * np.abs(
            np.sin(self.pace * (3 + 5 * up) * t + self.phase)
        )
        lean = 0.018 * np.sin(0.9 * self.pace * t + self.phase * 2)
        now = self.rest.copy()
        now[:, 2] += lift[self.who]
        now[:, 0] += lean[self.who]
        self.obj.data.vertices.foreach_set("co", now.ravel())
        self.obj.data.update()
