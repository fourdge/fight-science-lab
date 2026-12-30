"""Build one faceless boxer in Blender: body, skeleton, gloves, boots, shorts and, if asked, hair.

Runs inside Blender. The body is Blender Studio's CC0 "Body Male - Realistic", outside the repo (see TOOLS).
Metres, facing -Y, standing on z = 0. "L" is the man's own left, at +X.
"""

from __future__ import annotations

import itertools
import math
import os
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

REPO = Path(__file__).resolve().parents[1]
TOOLS = Path(os.environ.get("FILM3D_TOOLS", REPO.parent / "film3d-tools"))
BODY_FILE = TOOLS / "meshes" / "human-base-meshes-bundle-v1.4.1" / "human_base_meshes_bundle.blend"
BODY_HEIGHT = 1.684

# Joint centres on the man's left, read off the model. The right side is the mirror image.
SPINE = [
    (0, 0.012, 0.90),
    (0, 0.0, 1.03),
    (0, 0.0, 1.17),
    (0, 0.018, 1.30),
    (0, 0.022, 1.42),
    (0, -0.012, 1.50),
    (0, -0.03, 1.684),
]
SPINE_BONES = ["pelvis", "belly", "chest", "upper_chest", "neck", "head"]
ARM = [
    (0.035, -0.01, 1.385),
    (0.188, 0.013, 1.352),
    (0.280, 0.006, 1.112),
    (0.376, -0.070, 0.872),
    (0.397, -0.118, 0.790),
]
ARM_BONES = ["collar", "upper_arm", "forearm", "hand"]
LEG = [
    (0.092, 0.0, 0.885),
    (0.130, 0.006, 0.475),
    (0.173, 0.052, 0.090),
    (0.200, -0.045, 0.022),
    (0.210, -0.115, 0.018),
]
LEG_BONES = ["thigh", "shin", "foot", "toe"]

MUSCLE = (
    0.95,
    0.55,
)  # how far the sculpted muscle is exaggerated: whole muscles, then the cuts between them
CAP = (-0.09, 0.09)  # the shoulder bends from this far above its joint to this far down the arm
NECK_CUT = 1.475  # above this, the head is a part of its own

# What the pencil needs to know about a surface: attribute "ink" is (paint, dark, stripe).
SKIN, HAIR, LEATHER_WHITE, PAINT = 0.0, 0.25, 0.5, 1.0


def _activate(*objects: bpy.types.Object) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]


def _link(name: str, data) -> bpy.types.Object:
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _coords(mesh: bpy.types.Mesh) -> np.ndarray:
    out = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", out)
    return out.reshape(-1, 3)


def _set_coords(mesh: bpy.types.Mesh, co: np.ndarray) -> None:
    mesh.vertices.foreach_set("co", co.ravel())
    mesh.update()


def _normals(mesh: bpy.types.Mesh) -> np.ndarray:
    out = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("normal", out)
    return out.reshape(-1, 3)


def _edges(mesh: bpy.types.Mesh) -> np.ndarray:
    out = np.empty(len(mesh.edges) * 2, dtype=np.int64)
    mesh.edges.foreach_get("vertices", out)
    return out.reshape(-1, 2)


def _smooth(mesh: bpy.types.Mesh, weight: np.ndarray, rounds: int) -> None:
    """Even a surface out where `weight` is above 0."""
    co, edges = _coords(mesh), _edges(mesh)
    degree = np.bincount(edges.ravel(), minlength=len(co))[:, None].clip(1)
    for _ in range(rounds):
        total = np.zeros_like(co)
        np.add.at(total, edges[:, 0], co[edges[:, 1]])
        np.add.at(total, edges[:, 1], co[edges[:, 0]])
        co += weight[:, None] * 0.6 * (total / degree - co)
    _set_coords(mesh, co)


def _attribute(mesh: bpy.types.Mesh, name: str, values: np.ndarray) -> None:
    layer = mesh.attributes.get(name) or mesh.attributes.new(name, "FLOAT_VECTOR", "POINT")
    layer.data.foreach_set("vector", np.asarray(values, dtype=np.float32).ravel())


def _ink(mesh: bpy.types.Mesh, kind, dark=0.0, stripe=0.0) -> None:
    n = len(mesh.vertices)
    _attribute(mesh, "ink", np.stack([np.broadcast_to(v, n) for v in (kind, dark, stripe)], axis=1))
    # Where every point sat before the man moved. The hatching is drawn there, so it sticks to him.
    _attribute(mesh, "rest", _coords(mesh))


def _smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    k = np.clip((x - edge0) / (edge1 - edge0), 0, 1)
    return k * k * (3 - 2 * k)


# --- Skeleton --------------------------------------------------------------------------------------


def _skeleton(name: str) -> bpy.types.Object:
    rig = _link(f"{name}_rig", bpy.data.armatures.new(f"{name}_rig"))
    _activate(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = rig.data.edit_bones

    def chain(names, joints, parent, connect_first=False):
        for i, bone_name in enumerate(names):
            bone = bones.new(bone_name)
            bone.head, bone.tail = joints[i], joints[i + 1]
            bone.parent, bone.use_connect = parent, bool(i or connect_first)
            parent = bone

    chain(SPINE_BONES, SPINE, None)
    for side, sign in (("L", 1), ("R", -1)):
        flip = [(x * sign, y, z) for x, y, z in ARM]
        chain([f"{b}.{side}" for b in ARM_BONES], flip, bones["upper_chest"])
        flip = [(x * sign, y, z) for x, y, z in LEG]
        chain([f"{b}.{side}" for b in LEG_BONES], flip, bones["pelvis"])
    # Every bone's Z points the way the man faces, so a turn means the same thing on both sides.
    for bone in bones:
        bone.align_roll(
            Vector((0, -1, 0)) if abs(bone.vector.normalized().y) < 0.8 else Vector((0, 0, 1))
        )
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


# --- Body -----------------------------------------------------------------------------------------


def _body(name: str, rig: bpy.types.Object, detail: int) -> bpy.types.Object:
    with bpy.data.libraries.load(str(BODY_FILE)) as (_, wanted):
        wanted.objects = ["GEO-body_male_realistic"]
    body = wanted.objects[0]
    bpy.context.scene.collection.objects.link(body)
    body.name, body.location = f"{name}_body", (0, 0, 0)
    body.asset_clear()
    _activate(body, rig)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    sculpt = next(m for m in body.modifiers if m.type == "MULTIRES")
    sculpt.levels = sculpt.render_levels = detail
    _activate(body)
    while body.modifiers[0] != sculpt:
        bpy.ops.object.modifier_move_up(modifier=sculpt.name)
    bpy.ops.object.modifier_apply(modifier=sculpt.name)

    # In fight shape: push every hollow in and every muscle out.
    co = _coords(body.data)
    _smooth(body.data, np.ones(len(co)), 26 if detail > 1 else 7)
    fine = _coords(body.data)
    _smooth(body.data, np.ones(len(co)), 80 if detail > 1 else 20)
    broad = _coords(body.data)
    trunk = (1 - _smoothstep(1.40, 1.46, co[:, 2])) * _smoothstep(0.10, 0.25, co[:, 2])
    out = np.abs(co[:, 0])
    # Less on the arms, where it turns an elbow into a step.
    trunk *= 1 - 0.65 * _smoothstep(0.20, 0.24, out)
    # A flat, square chest, a spine that is a dent and not a ditch, and a stomach in condition.
    front, height = _smoothstep(-0.02, -0.06, co[:, 1]), co[:, 2]
    chest = front * _smoothstep(1.13, 1.18, height) * _smoothstep(1.38, 1.32, height)
    spine = _smoothstep(0.00, 0.03, co[:, 1]) * _smoothstep(0.050, 0.015, out)
    stomach = front * _smoothstep(1.16, 1.12, height) * _smoothstep(0.96, 1.00, height)
    trunk *= (1 - 1.9 * chest) * (1 - 0.9 * spine) * (1 + 0.6 * stomach)
    # The pencil fills any small hollow in black, so the ones that aren't muscle are ironed out: above and below the
    # collarbone, on top of the chest, at the throat, and inside the elbow.
    yoke = np.maximum(front, _smoothstep(0.045, 0.015, co[:, 1]) * _smoothstep(1.35, 1.38, height))
    yoke *= _smoothstep(1.27, 1.31, height) * _smoothstep(1.45, 1.42, height)
    yoke *= 0.5 + 0.5 * _smoothstep(0.018, 0.04, out)
    bend = np.stack([out, co[:, 1], height], 1) - ARM[2]
    elbow = _smoothstep(0.085, 0.045, np.linalg.norm(bend, axis=1))
    # And his flanks, which would bunch into lumps when he bends.
    flank = _smoothstep(0.085, 0.115, out) * _smoothstep(0.215, 0.19, out)
    flank *= _smoothstep(1.00, 1.04, height) * _smoothstep(1.24, 1.18, height)
    trunk *= (1 - yoke) * (1 - elbow) * (1 - 0.8 * flank)
    _set_coords(
        body.data, co + trunk[:, None] * (MUSCLE[0] * (fine - broad) + MUSCLE[1] * (co - fine))
    )
    _smooth(body.data, spine, 30 if detail > 1 else 8)
    for where, rounds in ((yoke, 45), (elbow, 40), (flank, 40)):
        _smooth(body.data, where, rounds if detail > 1 else rounds // 4)
    # A round shoulder, not a square one.
    corner = _smoothstep(0.12, 0.16, out) * _smoothstep(1.31, 1.35, co[:, 2])
    _smooth(body.data, corner, 60 if detail > 1 else 15)
    _ink(body.data, SKIN)
    _follow(body)
    _bend_with(body, rig)
    # Skin slides over a joint. Bones alone would crease it where the shoulder swings across.
    for where, rounds, kind in (("", 12, "LENGTH_WEIGHTED"), ("shoulders", 130, "SIMPLE")):
        ease = body.modifiers.new(where or "ease", "CORRECTIVE_SMOOTH")
        ease.factor, ease.iterations, ease.use_pin_boundary = 0.5, rounds, True
        ease.smooth_type, ease.rest_source, ease.vertex_group = kind, "ORCO", where
    return body


def _follow(body: bpy.types.Object) -> None:
    """How much each point of skin follows each bone. Blender guesses this from distance, and guesses badly in three places:
    the waist, the ribs beside a hanging arm, and the shoulder."""
    mesh, names = body.data, [g.name for g in body.vertex_groups]
    co, edges, row = _coords(mesh), _edges(mesh), {n: i for i, n in enumerate(names)}
    follow = np.zeros((len(co), len(names)))
    for v in mesh.vertices:
        for g in v.groups:
            follow[v.index, g.group] = g.weight
    follow /= follow.sum(1, keepdims=True).clip(1e-6)
    degree = np.bincount(edges.ravel(), minlength=len(co)).clip(1)[:, None]

    def soften(values: np.ndarray, rounds: int, where: np.ndarray | float = 1.0) -> np.ndarray:
        for _ in range(rounds):
            total = np.zeros_like(values)
            np.add.at(total, edges[:, 0], values[edges[:, 1]])
            np.add.at(total, edges[:, 1], values[edges[:, 0]])
            values = values + where * (total / degree - values) / 2
        return values

    def hand_over(giving: list[int], keep: np.ndarray, taking: dict[str, np.ndarray]) -> None:
        moved = follow[:, giving].sum(1) * (1 - keep)
        follow[:, giving] *= keep[:, None]
        for name, share in taking.items():
            follow[:, row[name]] += moved * share

    x, z = np.abs(co[:, 0]), co[:, 2]
    # The waistband rides on the hips. If a thigh pulls at it too, a long step drags the skin out over the shorts.
    legs = [row[f"{b}.{side}"] for b in LEG_BONES for side in ("L", "R")]
    hand_over(legs, _smoothstep(0.965, 0.90, z), {"pelvis": np.ones(len(co))})

    # Skin on the ribs belongs to the trunk, or a raised arm pulls his side out like a sail. His armpit is at x 0.184,
    # z 1.24. Below it the arm hangs clear; above it the line runs up over the shoulder.
    outward = _normals(mesh)[:, 0] * np.sign(co[:, 0])
    line = np.interp(z, [1.10, 1.18, 1.24, 1.42], [0.225, 0.200, 0.184, 0.150])
    trunk = (x < line) & ((outward > -0.15) | (x < 0.165) | (z > 1.24))
    arm = soften(1.0 - trunk[:, None], 30)[:, 0]
    # The cap of the shoulder stays with the collarbone, and the arm swings under it.
    top, elbow = np.array(ARM[1]), np.array(ARM[2])
    down = (elbow - top) / np.linalg.norm(elbow - top)
    along = (np.stack([x, co[:, 1], z], 1) - top) @ down
    arm *= _smoothstep(CAP[0], CAP[1], along)
    cap = _smoothstep(0.08, 0.15, x) * _smoothstep(1.24, 1.32, z)
    high = _smoothstep(1.17, 1.30, z)
    for side, mine in (("L", co[:, 0] >= 0), ("R", co[:, 0] < 0)):
        bones = [row[f"{b}.{side}"] for b in ("upper_arm", "forearm", "hand")]
        have = follow[:, bones].sum(1)
        keep = np.where(mine & (z > 0.95), np.minimum(1, arm / have.clip(1e-6)), 1.0)
        hand_over(bones, keep, {f"collar.{side}": cap, "upper_chest": (1 - cap) * high, "chest": (1 - cap) * (1 - high)})  # fmt: skip
    near = _smoothstep(1.18, 1.26, z) * _smoothstep(1.50, 1.44, z) * _smoothstep(0.03, 0.08, x)
    follow = soften(follow, 16, near[:, None])

    body.vertex_groups.clear()
    for n, name in enumerate(names):
        group = body.vertex_groups.new(name=name)
        for i in np.flatnonzero(follow[:, n] > 0.002).tolist():
            group.add([i], float(follow[i, n]), "REPLACE")
    # Where the skin is eased over a whole muscle, and not only at a crease.
    loose = (
        _smoothstep(1.20, 1.27, z)
        * _smoothstep(1.47, 1.43, z)
        * _smoothstep(0.06, 0.11, x)
        * _smoothstep(0.31, 0.27, x)
    )
    group = body.vertex_groups.new(name="shoulders")
    for i in np.flatnonzero(loose > 0.01).tolist():
        group.add([i], float(loose[i]), "REPLACE")


def _face_front(co: np.ndarray) -> np.ndarray:
    """1 on the face, 0 on the ears, crown, neck and back of the head."""
    return (
        _smoothstep(1.44, 1.48, co[:, 2])
        * _smoothstep(-0.02, -0.06, co[:, 1])
        * (1 - _smoothstep(1.62, 1.66, co[:, 2]))
    )


def _blank_head(name: str, body: bpy.types.Object, rig: bpy.types.Object) -> bpy.types.Object:
    """No face. Swelling the head closes its eyes and mouth, shrinking it back leaves a brow, a nose and a jaw."""
    co = _coords(body.data)
    swell = 0.011
    head = _part(
        body,
        f"{name}_head",
        (co[:, 2] > NECK_CUT - 0.03) & (np.abs(co[:, 0]) < 0.12),
        swell * _face_front(co),
        0.0032,
        3,
    )
    co = _coords(head.data)
    front = _face_front(co)
    _set_coords(head.data, co - _normals(head.data) * (swell * front)[:, None])
    _smooth(head.data, front, 26)
    _ink(head.data, SKIN)
    _wear(head, body, rig)
    return head


def _wear(obj: bpy.types.Object, body: bpy.types.Object, rig: bpy.types.Object) -> None:
    """Make clothing move with the body underneath it."""
    for group in body.vertex_groups:
        obj.vertex_groups.new(name=group.name)
    move = obj.modifiers.new("weights", "DATA_TRANSFER")
    move.object, move.use_vert_data = body, True
    move.data_types_verts, move.vert_mapping = {"VGROUP_WEIGHTS"}, "POLYINTERP_NEAREST"
    _activate(obj)
    bpy.ops.object.datalayout_transfer(modifier=move.name)
    bpy.ops.object.modifier_apply(modifier=move.name)
    obj.parent = rig
    _bend_with(obj, rig)


def _bend_with(obj: bpy.types.Object, rig: bpy.types.Object) -> None:
    mod = next((m for m in obj.modifiers if m.type == "ARMATURE"), None) or obj.modifiers.new(
        "rig", "ARMATURE"
    )
    mod.object, mod.use_deform_preserve_volume = rig, True  # a bent elbow keeps its thickness


def _part(
    body: bpy.types.Object,
    name: str,
    keep: np.ndarray,
    grow: np.ndarray,
    voxel: float,
    soften: int,
    legs_apart: bool = False,
) -> bpy.types.Object:
    """Cut a piece off the body, swell it, and turn it into one smooth closed shape."""
    mesh = body.data.copy()
    co = _coords(mesh) + _normals(mesh) * grow[:, None]
    if legs_apart:  # daylight between the thighs, wider towards the hem
        gap = 0.017 * _smoothstep(0.815, 0.62, co[:, 2]) + 0.004 * (co[:, 2] < 0.815)
        side = np.where(_coords(mesh)[:, 0] >= 0, 1, -1)
        co[:, 0] = side * np.maximum(co[:, 0] * side, gap)
    _set_coords(mesh, co)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(
        bm, geom=[v for v, stay in zip(bm.verts, keep, strict=True) if not stay], context="VERTS"
    )
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(name, mesh)
    obj.vertex_groups.clear()
    _remesh(obj, voxel, soften)
    return obj


def _remesh(obj: bpy.types.Object, voxel: float, soften: int) -> None:
    _activate(obj)
    mod = obj.modifiers.new("remesh", "REMESH")
    mod.mode, mod.voxel_size = "VOXEL", voxel
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for attribute in [a.name for a in obj.data.attributes if a.name in ("ink", "rest")]:
        obj.data.attributes.remove(obj.data.attributes[attribute])
    _smooth(obj.data, np.ones(len(obj.data.vertices)), soften)
    obj.data.shade_smooth()


# --- Clothes ---------------------------------------------------------------------------------------


def _thigh_cut(co: np.ndarray) -> np.ndarray:
    """How far up inside the shorts his legs go on, or a low camera sees where they end. Less near the seam between them."""
    return 0.77 - 0.12 * _smoothstep(0.095, 0.055, np.abs(co[:, 0]))


def _shorts(name: str, body: bpy.types.Object, rig: bpy.types.Object) -> list[bpy.types.Object]:
    waist, hem = 1.015, 0.585
    co = _coords(body.data)
    arms = np.abs(co[:, 0]) > 0.235
    keep = (co[:, 2] < waist) & (co[:, 2] > hem - 0.085) & ~arms
    grow = 0.010 + 0.015 * np.clip((0.95 - co[:, 2]) / 0.36, 0, 1)
    outer = _smoothstep(0.12, 0.19, np.abs(co[:, 0])) * _smoothstep(0.70, 0.80, co[:, 2])
    grow *= 1 - 0.6 * outer  # it lies flat on the hip, and only stands away lower down
    shorts = _part(body, f"{name}_shorts", keep, grow, 0.0055, 9, legs_apart=True)

    mesh = shorts.data
    _hang(mesh, waist, hem)
    co, normal = _coords(mesh), _normals(mesh)
    # Folds: long, mostly downward, deeper towards the hem and at the crease of the hip.
    turn = np.arctan2(co[:, 1], np.abs(co[:, 0]) - 0.11)
    side = np.sign(co[:, 0])
    loose = _smoothstep(0.97, 0.70, co[:, 2])
    drift = 1.7 * np.sin(3.1 * turn + side) + 1.1 * np.sin(11 * co[:, 2] + 2 * turn)
    # A fold in satin is a sharp ridge with a wide, soft valley beside it.
    fold = 1.6 * (1 - np.abs(np.sin(turn * 2.5 + 3 * co[:, 2] + 0.6 * drift))) ** 2 - 0.5
    fold += 0.35 * np.sin(turn * 9 - 13 * co[:, 2] + 1.6 * drift + side)
    crease = (
        np.sin(46 * (co[:, 2] - 0.62 * np.abs(co[:, 0])) + 3 * turn)
        * _smoothstep(0.80, 0.88, co[:, 2])
        * _smoothstep(0.98, 0.93, co[:, 2])
    )
    _set_coords(
        mesh, co + normal * (0.0090 * loose * fold + 0.0035 * crease * (co[:, 1] < 0.02))[:, None]
    )

    stripe = (
        _smoothstep(0.031, 0.012, np.abs(co[:, 1]))  # the same width all the way down
        * _smoothstep(0.1, 0.3, normal[:, 0] * side)
        * _smoothstep(0.952, 0.946, co[:, 2])
    )
    band = co[:, 2] > 0.952
    _ink(
        mesh,
        PAINT + (LEATHER_WHITE - PAINT) * stripe,
        np.where(
            band, 0.35, 0.55 * _smoothstep(hem + 0.024, hem + 0.020, co[:, 2])
        ),  # a stitched hem
        np.where(band, 1.0, 0.0),
    )
    # Cut straight across at the hem, so the cloth is open and hangs away from the leg.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.bisect_plane(
        bm,
        geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
        plane_co=(0, 0, hem),
        plane_no=(0, 0, -1),
        clear_outer=True,
    )
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_smooth()
    _wear(shorts, body, rig)
    _own_leg(shorts)
    ease = shorts.modifiers.new("ease", "CORRECTIVE_SMOOTH")
    ease.factor, ease.iterations, ease.smooth_type = 0.5, 20, "LENGTH_WEIGHTED"
    ease.rest_source = "ORCO"
    # Skin that the shorts cover is left out, so no pose can push it through the cloth.
    # It carries on a little way up inside, slimmer, or a camera down by the floor looks up his shorts at a torn edge.
    co = _coords(body.data)
    thigh = np.abs(co[:, 0]) < 0.235
    hip, knee = np.array(LEG[0]), np.array(LEG[1])
    middle = knee + (hip - knee) * ((co[:, 2] - knee[2]) / (hip[2] - knee[2]))[:, None]
    middle[:, 0] *= np.sign(co[:, 0])
    slim = 0.22 * thigh * _smoothstep(hem + 0.008, hem + 0.035, co[:, 2]) * _smoothstep(0.92, 0.82, co[:, 2])  # fmt: skip
    co[:, :2] += slim[:, None] * (middle - co)[:, :2]
    _set_coords(body.data, co)
    under = (co[:, 2] < waist - 0.025) & (co[:, 2] > _thigh_cut(co)) & thigh
    group = body.vertex_groups.new(name="under_shorts")
    group.add(np.flatnonzero(under).tolist(), 1.0, "REPLACE")
    hide = body.modifiers.new("under_shorts", "MASK")
    hide.vertex_group, hide.invert_vertex_group = group.name, True
    hide.show_viewport = False  # only in the picture: check.py still measures the whole of him
    return [shorts]


def _hang(mesh: bpy.types.Mesh, waist: float, hem: float) -> None:
    """Satin hangs. It falls from the widest part of him to the hem, and goes straight across every hollow on the way."""
    co, step = _coords(mesh), 0.01
    xs, zs = np.arange(-0.27, 0.275, step), np.arange(waist, hem - 0.10, -step)
    col = np.rint((co[:, 0] - xs[0]) / step).astype(int).clip(0, len(xs) - 1)
    row = np.rint((waist - co[:, 2]) / step).astype(int).clip(0, len(zs) - 1)
    normal = _normals(mesh)
    for way in (1, -1):  # behind him, then in front
        deep = np.full((len(zs), len(xs)), -np.inf)
        np.maximum.at(deep, (row, col), way * co[:, 1])
        if way == -1:  # in front it spans from thigh to thigh
            deep[(zs < 0.95)[:, None] & (np.abs(xs) < 0.06)[None, :]] = -np.inf
        for r in range(len(zs)):
            seen = np.flatnonzero(np.isfinite(deep[r]))
            hull: list[int] = []
            for c in seen.tolist():
                while len(hull) > 1 and (deep[r, hull[-1]] - deep[r, hull[-2]]) * (
                    c - hull[-2]
                ) <= (deep[r, c] - deep[r, hull[-2]]) * (hull[-1] - hull[-2]):
                    hull.pop()
                hull.append(c)
            deep[r] = np.interp(np.arange(len(xs)), hull, deep[r, hull])
            if r:
                deep[r] = np.maximum(deep[r], deep[r - 1] - 0.0012)
        for _ in range(3):
            soft = np.pad(deep, 1, mode="edge")
            deep = (
                soft[:-2, 1:-1] + soft[2:, 1:-1] + soft[1:-1, :-2] + soft[1:-1, 2:] + 4 * deep
            ) / 8
        x, z = (co[:, 0] - xs[0]) / step, (waist - co[:, 2]) / step
        c, r = (
            np.floor(x).astype(int).clip(0, len(xs) - 2),
            np.floor(z).astype(int).clip(0, len(zs) - 2),
        )
        u, v = (x - c).clip(0, 1), (z - r).clip(0, 1)
        cloth = (deep[r, c] * (1 - u) + deep[r, c + 1] * u) * (1 - v) + (
            deep[r + 1, c] * (1 - u) + deep[r + 1, c + 1] * u
        ) * v
        much = _smoothstep(0.10, 0.60, way * normal[:, 1]) * _smoothstep(
            waist - 0.01, waist - 0.05, co[:, 2]
        )
        if way == -1:  # and between his legs it turns back underneath him
            between = _smoothstep(0.085, 0.035, np.abs(co[:, 0]))
            much *= 1 - 0.85 * between * _smoothstep(0.89, 0.80, co[:, 2])
        co[:, 1] += much * (way * cloth - co[:, 1])
    _set_coords(mesh, co)
    _smooth(mesh, np.ones(len(co)), 14)
    # The seam between the legs is where the two sides meet, and the cloth bunches.
    seam = _smoothstep(0.075, 0.03, np.abs(co[:, 0])) * _smoothstep(0.68, 0.74, co[:, 2]) * _smoothstep(0.93, 0.86, co[:, 2])  # fmt: skip
    _smooth(mesh, seam, 160)


def _own_leg(shorts: bpy.types.Object) -> None:
    """Each leg of the shorts follows its own thigh. Copied from the nearest skin, some of it follows the other one and tears."""
    groups = {g.name: g for g in shorts.vertex_groups}
    legs = {side: [groups[f"{b}.{side}"].index for b in LEG_BONES] for side in ("L", "R")}
    for v in shorts.data.vertices:
        leg = sum(g.weight for g in v.groups if g.group in legs["L"] or g.group in legs["R"])
        if leg == 0:
            continue
        soft = 0.014 + 0.10 * float(
            _smoothstep(0.74, 0.90, np.float64(v.co.z))
        )  # one piece of cloth at the waist
        left = float(_smoothstep(-soft, soft, np.float64(v.co.x)))
        for side, share in (("L", left), ("R", 1 - left)):
            for index in legs[side]:
                shorts.vertex_groups[index].add([v.index], 0.0, "REPLACE")
            groups[f"thigh.{side}"].add([v.index], leg * share, "REPLACE")


def _boots(name: str, body: bpy.types.Object, rig: bpy.types.Object) -> list[bpy.types.Object]:
    out = []
    for side, sign in (("L", 1), ("R", -1)):
        co = _coords(body.data)
        keep = (co[:, 2] < 0.215) & (co[:, 0] * sign > 0)
        grow = (
            0.009
            + 0.006 * _smoothstep(0.05, 0.0, co[:, 2])
            + 0.006 * _smoothstep(0.195, 0.215, co[:, 2])
        )
        boot = _part(body, f"{name}_boot.{side}", keep, grow, 0.0045, 22)
        co = _coords(boot.data)
        toe_box = _smoothstep(0.02, -0.07, co[:, 1]) * _smoothstep(0.0, 0.03, co[:, 2])
        co[:, 2] = np.maximum(co[:, 2], 0.0) + 0.017 * toe_box  # a flat sole, and room for the toes
        sole = co[:, 2] < 0.016
        out_from_middle = co[:, :2] - co[sole][:, :2].mean(axis=0)
        co[:, :2] += sole[:, None] * out_from_middle * 0.045
        _set_coords(boot.data, co)
        _ink(boot.data, LEATHER_WHITE, np.where(sole, 0.85, 0.0), 0.0)
        _wear(boot, body, rig)
        out += [boot, _laces(f"{name}_laces.{side}", boot, sign, body, rig)]
    return out


def _laces(
    name: str, boot: bpy.types.Object, sign: int, body: bpy.types.Object, rig: bpy.types.Object
) -> bpy.types.Object:
    """Crossed laces up the front, laid on the boot by casting rays at it."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0021, 1
    # The front line of the boot runs from above the toes to the top.
    path = [
        Vector((sign * x, y, z))
        for x, y, z in ((0.203, -0.30, 0.20), (0.196, -0.30, 0.26), (0.188, -0.30, 0.17))
    ]
    low, high = Vector((sign * 0.203, -0.032, 0.066)), Vector((sign * 0.178, 0.02, 0.198))
    del path
    count = 6
    rows = []
    for i in range(count + 1):
        middle = low.lerp(high, i / count)
        ends = []
        for across in (-0.019, 0.019):
            start = middle + Vector((across, -0.12, 0.10))
            hit, spot, normal, _ = boot.ray_cast(
                start, (middle + Vector((across, 0.03, -0.02)) - start).normalized()
            )
            ends.append(spot + normal * 0.0015 if hit else middle + Vector((across, 0, 0)))
        rows.append(ends)

    def stroke(a: Vector, b: Vector) -> None:
        spline = curve.splines.new("POLY")
        spline.points.add(6)
        for k, point in enumerate(spline.points):
            spot = a.lerp(b, k / 6)
            hit, close, normal, _ = boot.closest_point_on_mesh(spot)
            point.co = (*(close + normal * 0.0018 if hit else spot), 1)

    for i in range(count):
        stroke(rows[i][0], rows[i + 1][1])
        stroke(rows[i][1], rows[i + 1][0])
    stroke(rows[0][0], rows[0][1])
    laces = _link(name, curve)
    _activate(laces)
    bpy.ops.object.convert(target="MESH")
    _ink(laces.data, LEATHER_WHITE, 0.9, 0.0)
    _wear(laces, body, rig)
    return laces


def _ball(bm: bmesh.types.BMesh, centre, size, turn=(0, 0, 0)) -> None:
    from mathutils import Euler

    where = (
        Matrix.Translation(centre) @ Euler(turn).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
    )
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0, matrix=where)


def _loft(bm: bmesh.types.BMesh, rings, around: int = 40) -> None:
    """Skin over a row of rings. Each is its middle, two directions with a half-width along each, and how square it is."""
    rows = []
    for middle, u, v, wide, thick, square in rings:
        row = []
        for k in range(around):
            c, s = math.cos(2 * math.pi * k / around), math.sin(2 * math.pi * k / around)
            a = math.copysign(abs(c) ** (2 / square), c) * wide
            b = math.copysign(abs(s) ** (2 / square), s) * thick
            row.append(bm.verts.new(Vector(middle) + Vector(u) * a + Vector(v) * b))
        rows.append(row)
    for low, high in itertools.pairwise(rows):
        for k in range(around):
            n = (k + 1) % around
            bm.faces.new((low[k], low[n], high[n], high[k]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])


def _along(points, count: int) -> np.ndarray:
    """Even out a short table of numbers into a smooth run of `count` rows."""
    points = np.asarray(points, float)
    for _ in range(4):  # cut the corners off until none are left
        cut = np.empty((2 * len(points) - 2, points.shape[1]))
        cut[0::2] = 0.75 * points[:-1] + 0.25 * points[1:]
        cut[1::2] = 0.25 * points[:-1] + 0.75 * points[1:]
        points = np.concatenate([points[:1], cut, points[-1:]])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points[:, :3], axis=0), axis=1))])
    at = np.linspace(0, far[-1], count)
    return np.stack([np.interp(at, far, column) for column in points.T], axis=1)


# A glove, written from the hand inside it, in metres: how far towards the thumb, along to the knuckles, and towards the
# palm, then its half-width and half-thickness there. The padding goes over the knuckles and folds back under, as the
# fingers do. The thumb lies along the first finger, a little to the palm's side, and its tip turns in.
MITT = ((0, -0.004, 0.001, 0.036, 0.033), (0, 0.032, 0.000, 0.045, 0.041), (0, 0.078, -0.007, 0.057, 0.041),
        (0, 0.118, -0.007, 0.060, 0.039), (0, 0.134, 0.012, 0.056, 0.032), (0, 0.114, 0.031, 0.054, 0.026),
        (0, 0.070, 0.031, 0.049, 0.023))  # fmt: skip
THUMB = ((0.022, 0.026, 0.014, 0.018, 0.022), (0.035, 0.044, 0.023, 0.0215, 0.025), (0.042, 0.066, 0.031, 0.0205, 0.0235),
         (0.043, 0.092, 0.037, 0.0185, 0.0205), (0.036, 0.113, 0.041, 0.016, 0.017))  # fmt: skip


def _padding(table, square: float, flat: bool) -> list:
    """The rings of one part of a glove, with both ends rounded off. `flat` keeps every ring straight across the hand."""
    run = _along(table, 34)
    spine = run[:, :3]
    way = np.gradient(spine, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    rings = []
    for middle, line, (wide, thick) in zip(spine, way, run[:, 3:], strict=True):
        u = np.array((1.0, 0, 0)) if flat else np.cross(line, (0, 0, 1.0))
        u = (u - line * (u @ line)) / np.linalg.norm(u - line * (u @ line))
        rings.append((middle, u, np.cross(line, u), wide, thick, square))
    last, line = rings[-1], way[-1]
    for k in (0.35, 0.62, 0.82, 0.95, 0.995):  # the tip
        small = math.sqrt(1 - k * k)
        rings.append((last[0] + line * last[4] * 0.9 * k, last[1], last[2], last[3] * (0.25 + 0.75 * small), last[4] * small, square))  # fmt: skip
    return rings


def _gloves(name: str, rig: bpy.types.Object) -> list[bpy.types.Object]:
    """Built round the hand that is inside: +Y runs from the wrist to the knuckles, and the thumb is at +Z on both hands.

    The palm is at +X on the left hand and -X on the right, so one is the mirror of the other. test_film3d.py checks that
    against the bare hands of the body, because a glove the wrong way round looks nearly right.
    """
    out = []
    for side, sign in (("L", 1), ("R", -1)):
        shells = []
        for table, square, flat in ((MITT, 2.35, True), (THUMB, 2.1, False)):
            bm = bmesh.new()
            _loft(bm, _padding(table, square, flat))
            for v in bm.verts:
                thumb, along, palm = v.co
                v.co = (sign * palm, along, thumb)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mesh = bpy.data.meshes.new(f"{name}_shell")
            bm.to_mesh(mesh)
            bm.free()
            shell = _link(mesh.name, mesh)
            _remesh(shell, 0.0032, 6)
            shells.append(shell)
        # The thumb is its own piece, pressed against the rest, so that a line is drawn where they meet.
        _activate(*shells)
        bpy.ops.object.join()
        glove = bpy.context.view_layer.objects.active
        glove.name = glove.data.name = f"{name}_glove.{side}"
        _ink(glove.data, PAINT, 0.12)

        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            segments=48,
            radius1=0.0440,
            radius2=0.0425,
            depth=0.098,
            matrix=Matrix.Translation((0, -0.032, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"),
        )
        bmesh.ops.bevel(
            bm,
            geom=[e for e in bm.edges if len({round(v.co.y, 3) for v in e.verts}) == 1],
            offset=0.006,
            segments=3,
            affect="EDGES",
        )
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.03], cuts=8)
        # Flat like a wrist, and taped tight. With his hands up, the forearm sits off the hand's own line, away from the
        # thumb. (At rest it is the other way, so measure it in a guard.)
        for v in bm.verts:
            up = min(1, max(0, -v.co.y / 0.08))
            if (
                v.co.y < -0.070
            ):  # a thicker rim, so that his arm goes into the end of it and not through its corner
                v.co.x, v.co.z = 1.08 * v.co.x, 1.08 * v.co.z
            v.co.x = v.co.x * 0.93 - sign * 0.0050 * up
            v.co.z -= 0.0102 * up
        mesh = bpy.data.meshes.new(f"{name}_cuff.{side}")
        bm.to_mesh(mesh)
        bm.free()
        cuff = _link(mesh.name, mesh)
        cuff.data.shade_smooth()
        along = _coords(cuff.data)[:, 1]
        edge = along < -0.068
        _ink(cuff.data, np.where(edge, PAINT, LEATHER_WHITE), np.where(edge, 0.12, 0.0), 0.0)

        bone = rig.data.bones[f"hand.{side}"]
        for obj in (glove, cuff):
            # A bone-parented object hangs from the bone's tail, so step back to its head.
            obj.parent, obj.parent_type, obj.parent_bone = rig, "BONE", bone.name
            obj.matrix_parent_inverse = Matrix.Translation((0, -bone.length, 0))
            out.append(obj)
    return out


def _hair(
    name: str, body: bpy.types.Object, rig: bpy.types.Object, length: float, seed: int = 7
) -> list[bpy.types.Object]:
    """Short dark hair as loose flat strokes over a thin dark cap. `length` is the top, in metres."""
    rng = np.random.default_rng(seed)
    co, normal = _coords(body.data), _normals(body.data)
    crown = np.array([0.0, 0.035, 1.62])
    # The hairline: across the forehead, round the ears, down to the nape.
    line = 1.605 - 0.10 * _smoothstep(-0.07, 0.055, co[:, 1])
    line += 0.012 * _smoothstep(0.03, 0.06, np.abs(co[:, 0])) * (co[:, 1] < -0.05)
    scalp = (co[:, 2] > line) & (co[:, 2] > 1.49) & (np.abs(co[:, 0]) < 0.093)
    up = _smoothstep(1.55, 1.66, co[:, 2])

    keep = scalp.copy()
    cap = _part(body, f"{name}_hair_cap", keep, np.full(len(co), 0.005), 0.004, 5)
    _ink(cap.data, HAIR, 0.8)

    roots = rng.choice(np.flatnonzero(scalp), size=3400, replace=False)
    verts, faces = [], []
    tuft = rng.normal(0, 1, (90, 3))  # strands lean together in locks
    skull = BVHTree.FromPolygons(
        [tuple(v) for v in co], [tuple(p.vertices) for p in body.data.polygons]
    )
    centre = co[rng.choice(np.flatnonzero(scalp), size=90, replace=False)]
    for root in roots:
        spot, out = co[root], normal[root]
        lock = int(np.argmin(((centre - spot) ** 2).sum(1)))
        away = spot - crown
        front = _smoothstep(
            -0.03, -0.08, spot[1]
        )  # the fringe sweeps up and across, it doesn't fall in his eyes
        comb = np.array(
            [
                0.02 + 0.035 * front + away[0] * 0.55,
                -0.045 * (1 - 0.75 * front) + away[1] * 0.25,
                -0.02 - 0.9 * max(0.0, 1.63 - spot[2]),
            ]
        )
        comb -= out * comb.dot(out)
        comb /= np.linalg.norm(comb) + 1e-9
        size = (
            (0.35 + 0.65 * up[root]) * length * rng.uniform(0.7, 1.15) * (1 + 0.22 * tuft[lock, 2])
        )
        lift = (
            (0.42 + 0.25 * front) * up[root] * np.clip(1 + 0.75 * tuft[lock, 0], 0.15, 2.4)
            + 0.06
            + rng.normal(0, 0.04)
        )
        comb = comb + 0.30 * tuft[lock] + rng.normal(0, 0.08, 3)
        across = np.cross(out, comb)
        across /= np.linalg.norm(across) + 1e-9
        base = len(verts)
        for k in range(6):
            s = k / 5
            # It follows the skull round, and only the tips stand away.
            on, away_, _, _ = skull.find_nearest(Vector(spot + comb * size * s))
            point = np.array(on) + np.array(away_) * (
                0.004 + max(0.0, size * lift * (s - 0.35 * s * s))
            )
            wide = 0.0018 * (1 - 0.85 * s)
            verts += [point - across * wide, point + across * wide]
        faces += [
            (base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2) for k in range(5)
        ]
    mesh = bpy.data.meshes.new(f"{name}_hair")
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    strands = _link(mesh.name, mesh)
    _ink(mesh, HAIR, 1.0)
    for obj in (cap, strands):
        obj.parent = rig
        group = obj.vertex_groups.new(name="head")
        group.add(range(len(obj.data.vertices)), 1.0, "REPLACE")
        obj.modifiers.new("rig", "ARMATURE").object = rig
    return [cap, strands]


def build(
    name: str, *, height_cm: float, reach_cm: float, hair: float | None = None, detail: int = 2
) -> bpy.types.Object:
    """One dressed boxer on his skeleton. Returns the skeleton; everything else hangs from it."""
    rig = _skeleton(name)
    body = _body(name, rig, detail)
    parts = (
        [_blank_head(name, body, rig)]
        + _shorts(name, body, rig)
        + _boots(name, body, rig)
        + _gloves(name, rig)
    )
    if hair:
        parts += _hair(name, body, rig, hair)

    # What the gloves and boots cover would poke through when he bends.
    co = _coords(body.data)
    hidden = (np.abs(co[:, 0]) > 0.24) & (co[:, 2] < 0.862) & (co[:, 2] > 0.6)
    hidden |= co[:, 2] > np.where(co[:, 1] < -0.05, NECK_CUT - 0.025, NECK_CUT)
    hidden |= co[:, 2] < 0.175
    hidden |= (co[:, 2] < 0.985) & (co[:, 2] > _thigh_cut(co)) & (np.abs(co[:, 0]) < 0.235)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(
        bm, geom=[v for v, gone in zip(bm.verts, hidden, strict=True) if gone], context="VERTS"
    )
    bm.to_mesh(body.data)
    bm.free()
    body.data.shade_smooth()

    rig["parts"] = [body.name] + [p.name for p in parts]
    scale = height_cm / 100 / BODY_HEIGHT
    rig.scale = (scale,) * 3
    # Reach is fingertip to fingertip: across the shoulders, then two arms and hands.
    rig["arm_stretch"] = (reach_cm / 100 / scale - 0.376) / 1.432
    return rig
