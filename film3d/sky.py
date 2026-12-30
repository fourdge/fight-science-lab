"""The night sky full of rings: every one of them is a fight we ran.

Rings the camera passes close to have ropes and two small men in them. The rest are only a lit canvas.
"""

from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np
from arena import EDGE, LAMP, ROPE, ROPES, WHITE, _object, _tube
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from stage import material

CHALK, SLOT_A, SLOT_B, GREY, OUT = (
    0,
    1,
    2,
    3,
    4,
)  # whose fight it is, by the colour of its light. OUT is unlit


def _place(name: str, mesh: bpy.types.Mesh, part: int, at: Vector, turn: float) -> bpy.types.Object:
    obj = bpy.data.objects.new(name, mesh)
    obj.location, obj.rotation_euler = at, (0, 0, turn)
    obj.pass_index = part
    obj.visible_shadow = False
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _canvas(colour: int) -> bpy.types.Mesh:
    """A small lit canvas, brightest in the middle, with a dim skirt."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=14, y_segments=14, size=EDGE)
    for k in range(4):
        turn = Matrix.Rotation(k * math.pi / 2, 4, "Z")
        side = [
            turn @ Vector(p)
            for p in ((-EDGE, -EDGE, 0), (EDGE, -EDGE, 0), (EDGE, -EDGE, -1), (-EDGE, -EDGE, -1))
        ]
        bm.faces.new([bm.verts.new(p) for p in side])
    obj = _object(f"small_canvas_{colour}", bm, LAMP, WHITE)
    mesh = obj.data
    co = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    light = 0.34 + 0.66 * np.exp(-((np.hypot(co[:, 0], co[:, 1]) / 2.7) ** 2))
    light[14 * 14 + 28 + 1 :] = 0.07  # the skirt was made last
    if colour == OUT:
        colour, light = CHALK, 0.05 * light
    ink = np.stack([np.full(len(co), WHITE), light, np.full(len(co), float(colour))], 1)
    mesh.attributes["ink"].data.foreach_set("vector", ink.astype(np.float32).ravel())
    bpy.data.objects.remove(obj)
    return mesh


def _small_ropes() -> bpy.types.Mesh:
    bm = bmesh.new()
    corner = [Vector((x * ROPES, y * ROPES, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(corner, corner[1:] + corner[:1], strict=True):
        _tube(bm, [a, a + Vector((0, 0, 1.45))], 0.06, 5)
        for up in (0.45, 0.75, 1.05, 1.35):
            _tube(bm, [a + Vector((0, 0, up)), b + Vector((0, 0, up))], 0.022, 4)
    obj = _object("small_ropes", bm, ROPE, WHITE)
    mesh = obj.data
    bpy.data.objects.remove(obj)
    return mesh


def _whole(joints) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Every point, triangle and shade of the man as he stands now, and which of his parts each point belongs to."""
    hide = [
        m
        for name in joints.rig["parts"]
        for m in bpy.data.objects[name].modifiers
        if m.type == "MASK"
    ]
    for mod in hide:  # leave out the skin under his shorts, or it shows through at the waist
        mod.show_viewport = True
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    verts, tris, inks, owners, base = [], [], [], [], 0
    for name in joints.rig["parts"]:
        obj = bpy.data.objects[name].evaluated_get(graph)
        mesh = obj.to_mesh()
        co = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", co)
        world = np.array(obj.matrix_world)
        co = co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]
        mesh.calc_loop_triangles()
        tri = np.empty(len(mesh.loop_triangles) * 3, np.int64)
        mesh.loop_triangles.foreach_get("vertices", tri)
        ink = np.empty(len(co) * 3)
        mesh.attributes["ink"].data.foreach_get("vector", ink)
        verts.append(co)
        tris.append(tri.reshape(-1, 3) + base)
        inks.append(ink.reshape(-1, 3))
        owners.append(np.full(len(co), len(owners)))
        base += len(co)
        obj.to_mesh_clear()
    for mod in hide:
        mod.show_viewport = False
    return tuple(np.concatenate(x) for x in (verts, tris, inks, owners))


def _where(small: bpy.types.Mesh, co: np.ndarray, tri: np.ndarray, owner: np.ndarray):
    """For every point of the simple man: the three points of the real one round it, and how near it is to each."""
    mine = np.zeros(len(small.vertices), np.int32)
    small.attributes["piece"].data.foreach_get("value", mine)
    corner, weight = np.zeros((len(mine), 3), int), np.zeros((len(mine), 3))
    for part in np.unique(mine):
        here = tri[owner[tri[:, 0]] == part]
        tree = BVHTree.FromPolygons(co.tolist(), here.tolist())
        for i in np.flatnonzero(mine == part).tolist():
            spot, _, face, _ = tree.find_nearest(small.vertices[i].co)
            corner[i] = here[face]
            a, b, c = co[here[face]]
            solve = np.linalg.lstsq(np.stack([b - a, c - a], 1), np.array(spot) - a, rcond=None)[0]
            weight[i] = (1 - solve.sum(), *solve)
    return corner, weight.clip(0, 1)


def small_man(joints, faces: int = 1500) -> bpy.types.Mesh:
    """The man as he stands now, in far fewer faces."""
    co, tri, ink, owner = _whole(joints)
    mesh = bpy.data.meshes.new("small_man")
    mesh.vertices.add(len(co))
    mesh.vertices.foreach_set("co", co.ravel())
    mesh.loops.add(3 * len(tri))
    mesh.loops.foreach_set("vertex_index", tri.ravel())
    mesh.polygons.add(len(tri))
    mesh.polygons.foreach_set("loop_start", np.arange(0, 3 * len(tri), 3))
    # Each part keeps a number of its own while it is simplified, so skin never borrows its colour from the shorts.
    for _ in range(owner.max() + 1):
        mesh.materials.append(None)
    mesh.polygons.foreach_set("material_index", owner[tri[:, 0]].astype(np.int32))
    mesh.update(calc_edges=True)
    obj = bpy.data.objects.new("small_man", mesh)
    bpy.context.scene.collection.objects.link(obj)
    fewer = obj.modifiers.new("fewer", "DECIMATE")
    fewer.ratio = faces / len(tri)
    bpy.context.view_layer.update()
    small = bpy.data.meshes.new_from_object(
        obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    )
    piece = np.zeros(len(small.vertices), np.int32)
    for face in small.polygons:
        piece[list(face.vertices)] = face.material_index
    small.attributes.new("piece", "INT", "POINT").data.foreach_set("value", piece)
    corner, weight = _where(small, co, tri, owner)
    first = corner[np.arange(len(corner)), weight.argmax(1)]
    kept = ink[first].astype(np.float32)
    spots = np.array([v.co[:] for v in small.vertices], np.float32)
    for name, values in (("ink", kept), ("rest", spots)):
        layer = small.attributes.get(name) or small.attributes.new(name, "FLOAT_VECTOR", "POINT")
        layer.data.foreach_set("vector", values.ravel())
    small.materials.clear()
    small.materials.append(material())
    small.shade_smooth()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return small


class Miniature:
    """A small copy of one man who can be posed again and again. He is only simplified once."""

    def __init__(self, joints, pose, faces: int = 5200):
        self.joints = joints
        joints.apply(pose)
        self.base = small_man(joints, faces)
        co, tri, _, owner = _whole(joints)
        self.corner, self.weight = _where(self.base, co, tri, owner)

    def page(self, pose) -> bpy.types.Mesh:
        self.joints.apply(pose)
        mesh = self.base.copy()
        spots = (_whole(self.joints)[0][self.corner] * self.weight[..., None]).sum(1)
        mesh.vertices.foreach_set("co", spots.astype(np.float32).ravel())
        mesh.update()
        return mesh


class SmallRings:
    """The pieces every small ring is made from. `moments` are pairs of poses: what the two men are doing."""

    def __init__(self, a, b, moments: list[tuple]):
        self.canvas = {c: _canvas(c) for c in (CHALK, SLOT_A, SLOT_B, GREY, OUT)}
        self.level = {c: self._ink(m) for c, m in self.canvas.items()}
        self.ropes = _small_ropes()
        self.men = []
        for pose_a, pose_b in moments:
            a.apply(pose_a)
            b.apply(pose_b)
            self.men.append((small_man(a), small_man(b)))
        self.all: list[bpy.types.Object] = []

    @staticmethod
    def _ink(mesh: bpy.types.Mesh) -> np.ndarray:
        out = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.attributes["ink"].data.foreach_get("vector", out)
        return out.reshape(-1, 3)

    def pair(self, at: Vector, moment: int) -> list[bpy.types.Object]:
        """Two small men and nothing else, for a full-size ring that is still too far away to need real ones."""
        a, b = self.men[moment]
        return [_place("small_a", a, 20, at, 0.0), _place("small_b", b, 60, at, 0.0)]

    def add(self, at: Vector, turn: float, moment: int, colour: int = CHALK) -> bpy.types.Object:
        """One small ring. Returns its canvas, whose colour can be changed later with `colour`."""
        a, b = self.men[moment % len(self.men)]
        canvas = _place("small_canvas", self.canvas[colour], LAMP, at, turn)
        self.all += [
            canvas,
            _place("small_ropes", self.ropes, ROPE, at, turn),
            _place("small_a", a, 20, at, turn),
            _place("small_b", b, 60, at, turn),
        ]
        return canvas

    def colour(self, canvas: bpy.types.Object, colour: int) -> None:
        canvas.data = self.canvas[colour]

    def light(self, amount: float) -> None:
        """0 is out, 1 is full."""
        for obj in self.all:
            obj.hide_render = amount < 0.02
        for colour, mesh in self.canvas.items():
            ink = self.level[colour].copy()
            ink[:, 1] *= amount
            mesh.attributes["ink"].data.foreach_set("vector", ink.ravel())
            mesh.update()


class Field:
    """A hundred small rings, filled one column at a time from the left, so that a count reads like a bar."""

    def __init__(self, small: SmallRings, step: float, scale: float, at: Vector | None = None):
        self.small, at = small, at or Vector((0, 0, 0))
        before = len(small.all)
        self.rings = [
            small.add(
                at + Vector(((n // 10 - 4.5) * step, (n % 10 - 4.5) * step, 0)),
                0.0,
                (7 * n) % 4,
                OUT,
            )
            for n in range(100)
        ]
        for obj in small.all[before:]:
            obj.scale = (scale,) * 3
        self.shown = [OUT] * 100

    def show(self, owners: list[int]) -> None:
        for n, (ring, now) in enumerate(zip(self.rings, owners, strict=True)):
            if now != self.shown[n]:
                self.small.colour(ring, now)
                self.shown[n] = now

    def count(self, *colours: int) -> list[int]:
        """How many of each there are now, for the words beside them. Counted off the rings, not worked out again."""
        return [self.shown.count(c) for c in colours]


class Sky:
    """Rings in every direction. `path` is where the camera goes: it never flies through one."""

    def __init__(
        self,
        small: SmallRings,
        path: list[Vector],
        taken: list[Vector],
        *,
        seed: int = 8,
        near: float = 46.0,
    ):
        rng = np.random.default_rng(seed)
        flight = np.array([tuple(p) for p in path])
        others = np.array([tuple(p) for p in taken])
        middle = flight.mean(axis=0)
        spots = []
        gap = np.array((29.0, 29.0, 21.0))
        for i in range(-11, 12):
            for j in range(-11, 12):
                for k in range(-5, 6):
                    spot = (
                        middle
                        + gap * (i + 0.5 * (j % 2), j, k + 0.5 * (i % 2))
                        + rng.uniform(-0.47, 0.47, 3) * gap
                    )
                    away = np.linalg.norm(flight - spot, axis=1).min()
                    if away < 8.5 or np.linalg.norm(others - spot, axis=1).min() < 13:
                        continue
                    if max(abs(spot[0]), abs(spot[1])) < 23 and spot[2] < 14:
                        continue  # nothing inside the building or under it, or it would show between the seats
                    if rng.random() < 0.30:  # gaps, so that it never looks like a grid
                        continue
                    spots.append((away, *spot))
        self.small = small
        far = []
        for away, x, y, z in spots:
            if away < near:
                small.add(Vector((x, y, z)), rng.uniform(0, 2 * math.pi), int(rng.integers(100)))
            else:
                far.append((x, y, z, rng.uniform(0, 2 * math.pi)))
        self.count = len(spots)
        self._far(np.array(far))

    def _far(self, spots: np.ndarray) -> None:
        box = np.array(
            [
                (x * EDGE, y * EDGE, z)
                for z in (0.0, 0.0, -1.0)
                for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
        c, s = np.cos(spots[:, 3])[:, None], np.sin(spots[:, 3])[:, None]
        x = box[None, :, 0] * c - box[None, :, 1] * s + spots[:, :1]
        y = box[None, :, 0] * s + box[None, :, 1] * c + spots[:, 1:2]
        z = box[None, :, 2] + spots[:, 2:3]
        co = np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32)
        face = [(0, 1, 2, 3)] + [(4 + k, 8 + k, 8 + (k + 1) % 4, 4 + (k + 1) % 4) for k in range(4)]
        faces = [tuple(12 * n + v for v in f) for n in range(len(spots)) for f in face]
        mesh = bpy.data.meshes.new("far_rings")
        mesh.from_pydata(co.tolist(), [], faces)
        mesh.materials.append(material())
        self.full = np.tile(
            np.array([(WHITE, 1.0, 0.0)] * 4 + [(WHITE, 0.05, 0.0)] * 8, np.float32),
            (len(spots), 1),
        )
        for name, values in (("ink", self.full), ("rest", co)):
            layer = mesh.attributes.new(name, "FLOAT_VECTOR", "POINT")
            layer.data.foreach_set("vector", values.ravel())
        self.far = _place("far_rings", mesh, LAMP, Vector((0, 0, 0)), 0.0)

    def light(self, amount: float) -> None:
        self.small.light(amount)
        self.far.hide_render = amount < 0.02
        ink = self.full.copy()
        ink[:, 1] *= amount
        self.far.data.attributes["ink"].data.foreach_set("vector", ink.ravel())
        self.far.data.update()
