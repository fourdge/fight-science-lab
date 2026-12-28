"""A pair of scales big enough to stand boxers on, and rows of small boxers to pick them from."""

from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np
from arena import WHITE, _object, _tube
from mathutils import Matrix, Vector
from stage import material

HIGH, ARM, HANG, PAN = 8.6, 5.9, 5.9, 3.9  # the pivot, half the beam, how far a pan hangs, its size
METAL = 70  # part numbers of their own, so that they are drawn as firmly as the men
HEAVIEST = 45.0  # how far it would lean, in degrees, with all of them on one side


class Scales:
    def __init__(self) -> None:
        bm = bmesh.new()
        _tube(bm, [Vector((0, 0, 0)), Vector((0, 0, HIGH + 0.5))], 0.24, 24)
        for low, wide, deep in ((0.0, 2.1, 0.22), (0.22, 1.5, 0.22), (0.44, 0.9, 0.22)):
            self._disc(bm, wide, deep, low)
        bmesh.ops.create_uvsphere(
            bm, u_segments=20, v_segments=12, radius=0.44, matrix=Matrix.Translation((0, 0, HIGH + 0.6))
        )  # fmt: skip
        self.post = _object("scales_post", bm, METAL, WHITE)
        bm = bmesh.new()
        bend = [Vector((ARM * k / 12, 0, -0.34 * (k / 12) ** 2 + 0.1)) for k in range(-12, 13)]
        _tube(bm, bend, 0.20, 16)
        for end in (bend[0], bend[-1]):
            bmesh.ops.create_uvsphere(
                bm, u_segments=16, v_segments=10, radius=0.30, matrix=Matrix.Translation(end)
            )
        self.beam = _object("scales_beam", bm, METAL + 1, WHITE)
        self.beam.location = (0, 0, HIGH)
        self.end = bend[-1]
        self.pans = [self._pan(), self._pan()]
        self.lean(0)

    @staticmethod
    def _disc(bm: bmesh.types.BMesh, wide: float, deep: float, low: float) -> None:
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=56, radius1=wide, radius2=wide * 0.97, depth=deep,
            matrix=Matrix.Translation((0, 0, low + deep / 2)),
        )  # fmt: skip

    def _pan(self) -> bpy.types.Object:
        bm = bmesh.new()
        self._disc(bm, PAN, 0.16, -HANG - 0.16)
        rim = [2 * math.pi * k / 56 for k in range(57)]
        _tube(bm, [Vector((PAN * math.cos(a), PAN * math.sin(a), -HANG)) for a in rim], 0.09, 8)
        for k in range(4):  # none of the chains hangs in front of the men
            a = math.radians((20, 160, 200, 340)[k])
            _tube(bm, [Vector((0, 0, 0)), Vector((PAN * math.cos(a), PAN * math.sin(a), -HANG))], 0.035, 6)  # fmt: skip
        return _object("scales_pan", bm, METAL + 2, WHITE)

    def lean(self, more_on_the_right: float) -> list[Vector]:
        """How far it leans, for how many more of a hundred are on the right. Returns the middle of each pan."""
        angle = math.radians(HEAVIEST * more_on_the_right / 100)
        self.beam.rotation_euler = (0, angle, 0)
        turn = Matrix.Rotation(angle, 3, "Y")
        out = []
        for side, pan in zip((-1, 1), self.pans, strict=True):
            pan.location = Vector((0, 0, HIGH)) + turn @ Vector((side * self.end.x, 0, self.end.z))
            out.append(pan.location + Vector((0, 0, -HANG)))
        return out


def places(count: int, apart: float = 0.98, seed: int = 3) -> list[Vector]:
    """Where `count` men stand on a pan, from the middle outwards, none of them quite in line."""
    rng = np.random.default_rng(seed)
    grid = [
        (x * apart + 0.5 * apart * (y % 2), 0.9 * y * apart)
        for x in range(-5, 6)
        for y in range(-5, 6)
    ]
    grid = sorted(grid, key=lambda p: math.hypot(*p))[:count]
    return [Vector((x + rng.normal(0, 0.04), y + rng.normal(0, 0.04), 0)) for x, y in grid]


def stand(mesh: bpy.types.Mesh, tens: int, at: Vector) -> bpy.types.Object:
    """One small man, who can be moved."""
    obj = bpy.data.objects.new("standing", mesh)
    obj.location, obj.pass_index, obj.visible_shadow = at, 10 * tens, False
    bpy.context.scene.collection.objects.link(obj)
    return obj


def rows(meshes: list[bpy.types.Mesh], near: list[float], spots: np.ndarray, away: np.ndarray, tens: int) -> int:  # fmt: skip
    """A man at every spot. `meshes` run from most to least detailed, and `near` says how close each one is used.

    Returns how many were put there. Neighbours get different part numbers, so that a line is drawn between them.
    """
    level = np.digitize(away, near)
    made = 0
    for detail, mesh in enumerate(meshes):
        co = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", co)
        ink = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.attributes["ink"].data.foreach_get("vector", ink)
        mesh.calc_loop_triangles()
        tri = np.empty(len(mesh.loop_triangles) * 3, np.int32)
        mesh.loop_triangles.foreach_get("vertices", tri)
        co, ink, tri = co.reshape(-1, 3), ink.reshape(-1, 3), tri.reshape(-1, 3)
        for ones in range(10):
            mine = spots[(level == detail) & (np.arange(len(spots)) % 10 == ones)]
            n, v = len(mine), len(co)
            if not n:
                continue
            made += n
            all_co = (co[None] + mine[:, None]).reshape(-1, 3)
            all_tri = (tri[None] + (np.arange(n, dtype=np.int32) * v)[:, None, None]).reshape(-1)
            many = bpy.data.meshes.new("rows")
            many.vertices.add(len(all_co))
            many.vertices.foreach_set("co", all_co.ravel())
            many.loops.add(len(all_tri))
            many.loops.foreach_set("vertex_index", all_tri)
            many.polygons.add(len(all_tri) // 3)
            many.polygons.foreach_set("loop_start", np.arange(0, len(all_tri), 3, dtype=np.int32))
            many.update(calc_edges=True)
            for name, values in (("ink", np.tile(ink, (n, 1))), ("rest", np.tile(co, (n, 1)))):
                layer = many.attributes.new(name, "FLOAT_VECTOR", "POINT")
                layer.data.foreach_set("vector", values.ravel())
            many.materials.append(material())
            many.shade_smooth()
            obj = bpy.data.objects.new("rows", many)
            obj.pass_index = 10 * tens + ones
            bpy.context.scene.collection.objects.link(obj)
    return made
