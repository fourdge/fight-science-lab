"""Light, camera and the raw picture Blender hands to the pencil (ink.py).

Blender doesn't draw the film's look. For every pixel it says how lit it is, what it is made of, which part it
belongs to, which way it faces, and where it sits on the man at rest. ink.py turns that into a drawing.
"""

from __future__ import annotations

import math
from itertools import pairwise

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

FLOOR_KIND = -1.0
AIR_KIND = 5.0


def material() -> bpy.types.Material:
    found = bpy.data.materials.get("ink")
    if found:
        return found
    mat = bpy.data.materials.new("ink")
    mat.use_nodes = True
    mat.use_backface_culling = False
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    white = tree.nodes.new("ShaderNodeBsdfDiffuse")
    white.inputs["Color"].default_value = (0.8, 0.8, 0.8, 1)
    tree.links.new(white.outputs[0], out.inputs["Surface"])
    for name in ("rest", "ink"):
        read = tree.nodes.new("ShaderNodeAttribute")
        read.attribute_name = name
        write = tree.nodes.new("ShaderNodeOutputAOV")
        write.aov_name = name
        tree.links.new(read.outputs["Vector"], write.inputs["Color"])
    # Which way the surface faces, seen from the camera.
    shape = tree.nodes.new("ShaderNodeNewGeometry")
    turn = tree.nodes.new("ShaderNodeVectorTransform")
    turn.vector_type, turn.convert_from, turn.convert_to = "NORMAL", "WORLD", "CAMERA"
    write = tree.nodes.new("ShaderNodeOutputAOV")
    write.aov_name = "facing"
    tree.links.new(shape.outputs["Normal"], turn.inputs["Vector"])
    tree.links.new(turn.outputs["Vector"], write.inputs["Color"])
    info = tree.nodes.new("ShaderNodeObjectInfo")
    write = tree.nodes.new("ShaderNodeOutputAOV")
    write.aov_name = "part"
    tree.links.new(info.outputs["Object Index"], write.inputs["Value"])
    return mat


def dress(objects, start: int) -> None:
    """Give every part the shared material and a number: tens are the man, ones are the part.

    A line is drawn wherever two numbers meet, so parts that should look like one piece share a number.
    """
    same = {"head": "body", "hair_cap": "hair", "laces.L": "boot.L", "laces.R": "boot.R"}
    order: list[str] = []
    for obj in objects:
        obj.data.materials.clear()
        obj.data.materials.append(material())
        piece = obj.name.split("_", 1)[-1]
        piece = same.get(piece, piece)
        if piece not in order:
            order.append(piece)
        obj.pass_index = start + order.index(piece)


def floor(size: float = 14.0) -> bpy.types.Object:
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=size)
    ground = bpy.context.active_object
    ground.name = "floor"
    n = len(ground.data.vertices)
    ink = ground.data.attributes.new("ink", "FLOAT_VECTOR", "POINT")
    ink.data.foreach_set("vector", [FLOOR_KIND, 0.0, 0.0] * n)
    rest = ground.data.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    rest.data.foreach_set("vector", [c for v in ground.data.vertices for c in v.co])
    dress([ground], 1)
    return ground


def light(
    from_: tuple[float, float, float] = (-2.6, -3.2, 5.2), strength: float = 3.3, fill: float = 0.42
) -> None:
    sun = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    bpy.context.scene.collection.objects.link(sun)
    sun.data.energy, sun.data.angle = strength, math.radians(7)
    sun.rotation_euler = (-Vector(from_)).to_track_quat("-Z", "Y").to_euler()
    world = bpy.data.worlds.new("fill")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = fill


def camera() -> bpy.types.Object:
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.sensor_width = 36
    cam.data.clip_start, cam.data.clip_end = 0.05, 1200
    return cam


def look_at(cam: bpy.types.Object, where, target, lens: float = 50, roll: float = 0.0) -> None:
    cam.location = where
    aim = (Vector(target) - Vector(where)).to_track_quat("-Z", "Y")
    cam.rotation_euler = aim.to_euler()
    cam.rotation_euler.rotate_axis("Z", math.radians(roll))
    cam.data.lens = lens


def setup(width: int = 1920, height: int = 1080, samples: int = 8) -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_shadows = True
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = (
        width,
        height,
        100,
    )
    scene.render.film_transparent = True
    scene.render.filter_size = 1.0
    scene.view_settings.view_transform = "Raw"
    scene.render.use_persistent_data = True
    layer = bpy.context.view_layer
    layer.use_pass_z = True
    for name, kind in (("rest", "COLOR"), ("ink", "COLOR"), ("facing", "COLOR"), ("part", "VALUE")):
        aov = layer.aovs.add()
        aov.name, aov.type = name, kind
    settings = scene.render.image_settings
    if hasattr(settings, "media_type"):
        settings.media_type = "MULTI_LAYER_IMAGE"
    settings.file_format = "OPEN_EXR_MULTILAYER"
    settings.color_depth, settings.exr_codec = "16", "ZIPS"


def _air(name: str, bm: bmesh.types.BMesh, thing: int) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    ink = mesh.attributes.new("ink", "FLOAT_VECTOR", "POINT")
    ink.data.foreach_set("vector", [AIR_KIND, 10.0 * thing, 0.0] * len(mesh.vertices))
    mesh.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    dress([obj], 80)
    obj.visible_shadow = False
    return obj


def sweat(at: Vector, away: Vector, age: float, count: int = 54, seed: int = 4) -> bpy.types.Object:
    """Drops knocked off `at`, flying roughly `away`. `age` is seconds since the blow."""
    rng, bm = np.random.default_rng(seed), bmesh.new()
    for _ in range(count):
        path = (away.normalized() + Vector(rng.normal(0, 0.42, 3))).normalized()
        speed, size, long = (
            2.2 + abs(rng.normal(0, 2.6)),
            rng.uniform(0.002, 0.0062),
            rng.uniform(1.2, 2.8),
        )
        spot = at + path * (0.10 + speed * age / (1 + 1.4 * age)) + Vector((0, 0, -4.9 * age * age))
        if spot.z < 0.02:
            continue
        turn = path.to_track_quat("Z", "Y").to_matrix().to_4x4()
        shape = Matrix.Translation(spot) @ turn @ Matrix.Diagonal((1, 1, long, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=size, matrix=shape)
    return _air("sweat", bm, 0)


def burst(
    at: Vector, along: Vector, reach: float, count: int = 22, seed: int = 9, colour: int = 1
) -> bpy.types.Object:
    """Ink strokes flung out from a blow, mostly sideways to it. `reach` grows from 0 to 1. 1 red, 3 grey."""
    rng, bm = np.random.default_rng(seed), bmesh.new()
    along = along.normalized()
    side = along.cross(Vector((0, 0, 1))).normalized()
    for k in range(count):
        a = 2 * math.pi * (k + rng.uniform(-0.35, 0.35)) / count
        way = (
            side * math.cos(a) + side.cross(along) * math.sin(a) + along * rng.uniform(-0.25, 0.55)
        ).normalized()
        start, long = rng.uniform(0.11, 0.16), rng.uniform(0.07, 0.25) * reach
        turn = way.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(
            bm, segments=6, radius1=rng.uniform(0.0035, 0.0075), radius2=0.0004, depth=long,
            matrix=Matrix.Translation(at + way * (start + long / 2)) @ turn,
        )  # fmt: skip
    return _air("burst", bm, colour)


def wash(points: list[Vector], width: float, colour: int, lead: float = 1.0) -> bpy.types.Object:
    """A brush stroke hanging in the air, level with the ground: 1 red, 2 blue, 3 grey. `lead` thins its start."""
    bm = bmesh.new()
    sides = []
    for i, here in enumerate(points):
        along = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        k = i / (len(points) - 1)
        wide = (
            width
            * (lead + (1 - lead) * k)
            * min(1.0, 0.35 + 5 * (1 - k))
            * (1 + 0.10 * math.sin(9 * k + 1))
        )
        out = Vector((-along.y, along.x, 0)).normalized() * wide / 2
        sides.append((bm.verts.new(here - out), bm.verts.new(here + out)))
    for (a, b), (c, d) in pairwise(sides):
        bm.faces.new((a, b, d, c))
    return _air("wash", bm, colour)


def mark(
    points: list[Vector], width: float, colour: int, strength: float = 0.8, lift: float = 0.004
) -> bpy.types.Object:
    """The same stroke painted on the canvas, under their feet. `lift` puts one stroke over another."""
    obj = wash([Vector((p.x, p.y, lift)) for p in points], width, colour)
    obj.name = "mark"
    ink = obj.data.attributes["ink"]
    ink.data.foreach_set("vector", [FLOOR_KIND, float(colour), strength] * len(obj.data.vertices))
    obj.pass_index = 1
    return obj


def circle(
    middle: Vector,
    radius: float,
    width: float,
    colour: int,
    strength: float = 0.9,
    drawn: float = 1.0,
    lift: float = 0.004,
) -> None:
    """A ring painted on the canvas, or a filled spot if `width` is twice `radius`. `drawn` is how much of it is there."""
    if drawn > 0.03 and strength > 0.02:
        turn = [2 * math.pi * k / 48 * min(1.0, drawn) for k in range(49)]
        out = [middle + Vector((radius * math.cos(q), radius * math.sin(q), 0)) for q in turn]
        mark(out, width, colour, strength, lift)


def wipe(*only: str) -> None:
    """Clear away the last frame's drops and strokes, or only the kinds named."""
    for obj in [
        o
        for o in bpy.data.objects
        if o.name.split(".")[0] in (only or ("sweat", "trail", "burst", "wash", "mark"))
    ]:
        mesh = obj.data
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)


def trail(
    path: list[Vector], colour: int = 1, lines: int = 7, spread: float = 0.05, seed: int = 2
) -> bpy.types.Object:
    """Brush strokes left along the way a glove came: 1 red, 2 blue, 3 grey. They start thin and never quite reach it."""
    rng, bm = np.random.default_rng(seed), bmesh.new()
    points = np.array([tuple(p) for p in path])
    along = np.linspace(0, 1, len(points))
    for _ in range(lines):
        begin, end = rng.uniform(0.0, 0.45), rng.uniform(0.78, 0.96)
        off, fat = rng.normal(0, spread, 3), rng.uniform(0.0018, 0.0042)
        rings = []
        for k in np.linspace(0, 1, 26):
            s = begin + (end - begin) * k
            here = Vector([np.interp(s, along, points[:, i]) for i in range(3)]) + Vector(
                off * (1 - 0.35 * s)
            )
            ahead = Vector(
                [
                    np.interp(min(1, s + 0.02), along, points[:, i])
                    - np.interp(max(0, s - 0.02), along, points[:, i])
                    for i in range(3)
                ]
            )
            turn = ahead.to_track_quat("Z", "Y").to_matrix()
            r = fat * math.sin(math.pi * min(1, 0.04 + 0.92 * k)) ** 0.7
            rings.append(
                [
                    bm.verts.new(here + turn @ Vector((r * math.cos(t), r * math.sin(t), 0)))
                    for t in np.linspace(0, 2 * math.pi, 7)[:-1]
                ]
            )
        for a, b in pairwise(rings):
            for i in range(6):
                bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]))
    return _air("trail", bm, colour)


def shoot(path: str) -> None:
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def shoot_frame(folder: str, frame: int) -> None:
    """Write one raw frame, then a marker so develop.py knows the file is whole."""
    shoot(f"{folder}/{frame:05d}.exr")
    open(f"{folder}/{frame:05d}.done", "w").close()
