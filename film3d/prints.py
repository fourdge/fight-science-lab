"""A fingerprint of what the camera is about to see, so that a changed shot only films the pictures that changed.

It covers where every visible thing is, how every joint is bent, the shape and paint of every mesh and how it follows the
bones, the lights and the camera. Two frames with the same fingerprint come out as the same picture. One changed blow shifts the footwork round it by a
hair, so where the men are is written down in pixels, and a move nobody could see doesn't count.
"""

from __future__ import annotations

import hashlib

import bpy
import numpy as np
from mathutils import Vector


def _numbers(items, name: str, wide: int, kind=np.float32) -> bytes:
    out = np.empty(len(items) * wide, kind)
    items.foreach_get(name, out)
    return out.tobytes()


def _mesh(mesh: bpy.types.Mesh) -> bytes:
    said = hashlib.blake2b(digest_size=12)
    said.update(_numbers(mesh.vertices, "co", 3))
    paint = mesh.attributes.get("ink")
    if paint and len(paint.data) == len(mesh.vertices):
        said.update(_numbers(paint.data, "vector", 3))
    if mesh.shape_keys:
        said.update(_numbers(mesh.shape_keys.key_blocks, "value", 1))
    follows = [x for v in mesh.vertices for g in v.groups for x in (v.index, g.group, g.weight)]
    said.update(np.array(follows, np.float32).tobytes())
    return said.digest()


def _spots(cam: bpy.types.Object, points: np.ndarray) -> list[int]:
    """Where these points fall in a picture 1920 wide, in tenths of a pixel, and how big a head would be there."""
    seen = np.array(cam.matrix_world.inverted(), np.float64)
    at = points @ seen[:3, :3].T + seen[:3, 3]
    deep = np.maximum(-at[:, 2], 0.05)
    long = 1920 * cam.data.lens / cam.data.sensor_width
    out = np.stack([long * at[:, 0] / deep, long * at[:, 1] / deep, long * 0.24 / deep], 1)
    return np.rint(10 * np.clip(out, -1400, 1400)).astype(int).ravel().tolist()


# Corners of the ring and a few things in it, so that a camera that moved is noticed whoever is in the picture.
FIXED = np.array([(x, y, z) for x in (-3, 0, 3) for y in (-3, 0, 3) for z in (0.0, 1.5)], float)


def fingerprint() -> dict:
    """`rest` has to be the same for the picture to be the same. `men` may differ by less than anyone can see."""
    bpy.context.view_layer.update()
    said, seen, points = hashlib.blake2b(digest_size=12), {}, [FIXED]
    shown = {o.parent for o in bpy.data.objects if o.type == "MESH" and not o.hide_render}
    # Strokes and drops are made afresh for every picture, so their names count up and say nothing.
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        if obj.hide_render or obj.type == "CAMERA":
            continue
        said.update(obj.name.split(".")[0].encode() + bytes([obj.pass_index % 251]))
        said.update("".join(m.type for m in obj.modifiers).encode())
        if obj.type == "ARMATURE":
            if obj in shown:
                for bone in obj.pose.bones:
                    at, side = obj.matrix_world @ bone.matrix, (0.06, 0, 0)
                    points.append(np.array([at.translation, obj.matrix_world @ bone.tail, at @ Vector(side)]))  # fmt: skip
            continue
        if obj.parent is None or obj.parent.type != "ARMATURE":
            said.update(np.array(obj.matrix_world, np.float32).tobytes())
        if obj.type == "MESH":
            if obj.data.name not in seen:
                seen[obj.data.name] = _mesh(obj.data)
            said.update(seen[obj.data.name])
        elif obj.type == "LIGHT":
            said.update(np.array([obj.data.energy], np.float32).tobytes())
    return {
        "rest": said.hexdigest(),
        "men": _spots(bpy.context.scene.camera, np.concatenate(points)),
    }
