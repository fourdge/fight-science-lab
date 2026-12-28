"""The men in the corner: the same body as the boxers, in a jacket, trousers and a cap, with bare hands.

Their heads are blank, like the boxers'. Nobody in particular is meant, and nobody hears what they say.
"""

from __future__ import annotations

import itertools
import math

import arena
import bmesh
import bpy
import fighter
import numpy as np
import stage
from fighter import (
    LEATHER_WHITE,
    PAINT,
    SKIN,
    _coords,
    _normals,
    _set_coords,
    _smoothstep,
)
from mathutils import Matrix, Vector
from pose import Joints, Pose

# Their part numbers: 120 to 129 is one man, 130 to 139 the next, 140 to 159 a referee.
FIRST_NUMBER = 120
HEIGHT_CM, REACH_CM = 174, 176  # nobody's measurements: an ordinary man


def _folds(co: np.ndarray, normal: np.ndarray, deep: float) -> np.ndarray:
    """Cloth that hangs and bunches: long creases, crossed by short ones."""
    turn = np.arctan2(co[:, 1], co[:, 0])
    fold = np.sin(5 * turn + 9 * co[:, 2] + 1.4 * np.sin(13 * co[:, 2] + 2 * turn))
    crease = np.sin(41 * co[:, 2] + 3 * turn + 2 * np.sin(4 * turn))
    return co + normal * (deep * fold + 0.45 * deep * crease)[:, None]


def _hang(mesh: bpy.types.Mesh, high: float, low: float = 0.0) -> None:
    """Cloth goes straight across a dip in the body under it."""
    z = _coords(mesh)[:, 2]
    weight = _smoothstep(high, high - 0.12, z) * (
        _smoothstep(low - 0.08, low + 0.04, z) if low else 1.0
    )
    fighter._smooth(mesh, weight, 160)


def cornerman(slot: str, number: int, referee: bool = False) -> Joints:
    rig = fighter._skeleton(slot)
    body = fighter._body(slot, rig, 1)
    head = fighter._blank_head(slot, body, rig)
    co = _coords(body.data)
    side = np.abs(co[:, 0])
    # The jacket: trunk and arms, from the hips to the neck and out to the wrists.
    wrist = 0.915
    arm = side > 0.235
    # A referee's shirt is tucked in, and a jacket hangs loose to the hips.
    hem = 0.985 if referee else 0.86
    keep = (co[:, 2] < 1.455) & np.where(arm, co[:, 2] > wrist, co[:, 2] > hem)
    loose = 0.0 if referee else 0.026
    grow = 0.018 + loose * (1 - _smoothstep(hem, 1.12, co[:, 2])) * ~arm
    jacket = fighter._part(body, f"{slot}_jacket", keep, grow, 0.008, 10)
    _hang(jacket.data, 1.34 if referee else 1.16)
    _set_coords(jacket.data, _folds(_coords(jacket.data), _normals(jacket.data), 0.0042))
    fighter._ink(jacket.data, PAINT, 0.10)
    fighter._wear(jacket, body, rig)
    keep = (co[:, 2] < 1.035) & (co[:, 2] > 0.075) & ~arm
    trousers = fighter._part(body, f"{slot}_trousers", keep, np.full(len(co), 0.024 if referee else 0.016), 0.008, 10, legs_apart=True)  # fmt: skip
    _hang(trousers.data, 1.10, 0.84)
    _set_coords(trousers.data, _folds(_coords(trousers.data), _normals(trousers.data), 0.0050))
    fighter._ink(trousers.data, PAINT, 0.55)
    fighter._wear(trousers, body, rig)
    # A knitted cap down to the ears, so that hair still means one man.
    capped = []
    if not referee:
        keep = (co[:, 2] > 1.575 + 0.02 * _smoothstep(0.02, -0.06, co[:, 1])) & (side < 0.12)
        wool = fighter._part(body, f"{slot}_cap", keep, np.full(len(co), 0.012), 0.005, 8)
        fighter._ink(wool.data, PAINT, 0.80)
        fighter._wear(wool, body, rig)
        capped = [wool]
    shoes = fighter._boots(slot, body, rig)
    for shoe in shoes:
        fighter._ink(shoe.data, PAINT, 0.9)
    # Only the hands of the body itself are left to see.
    hands = (side > 0.24) & (co[:, 2] < wrist + 0.02) & (co[:, 2] > 0.6)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v, stay in zip(bm.verts, hands, strict=True) if not stay], context="VERTS")  # fmt: skip
    bm.to_mesh(body.data)
    bm.free()
    fighter._ink(body.data, SKIN)
    body.data.shade_smooth()
    parts = [body, head, jacket, trousers, *capped, *shoes]
    rig["parts"] = [p.name for p in parts]
    scale = HEIGHT_CM / 100 / fighter.BODY_HEIGHT
    rig.scale = (scale,) * 3
    rig["arm_stretch"] = (REACH_CM / 100 / scale - 0.376) / 1.432
    stage.dress([bpy.data.objects[n] for n in rig["parts"]], number)
    # A referee's shirt is pale. Everybody's trousers are dark.
    jacket.pass_index = 150 if referee else number + 9
    trousers.pass_index = 140 + number // 10 % 10
    return Joints(rig)


# --- What they are doing ----------------------------------------------------------------------------

KNEELING = Pose(  # one knee down in front of the stool, face to face with him
    hips=(-0.10, 0, 0.47), bend=14, chin=-4,
    left=(0.44, 0.20, 0.78), left_elbow=(-0.3, 0.7, -1), right=(0.50, -0.10, 1.10), right_elbow=(-0.3, -0.8, -0.8),
    left_foot=(0.26, 0.16, 0), left_toes=10, right_foot=(-0.42, -0.15, 0.02), right_toes=-6, right_heel=62,
)  # fmt: skip
BENDING = Pose(  # standing beside him, leaning in, one hand on the back of his neck
    hips=(-0.10, 0, 0.80), bend=30, chin=6,
    left=(0.50, 0.10, 1.02), left_elbow=(-0.2, 0.7, -0.8), right=(0.44, -0.16, 0.86), right_elbow=(-0.3, -0.6, -1),
    left_foot=(0.10, 0.15, 0), left_toes=12, right_foot=(-0.16, -0.16, 0), right_toes=-20, right_heel=10,
)  # fmt: skip


# --- What they are holding --------------------------------------------------------------------------

PALM = 0.088  # how far along the hand the fingers start, from the wrist
CURL = 0.050  # how tightly they close, as the radius of the turn


def _hand(man: Joints, side: str) -> tuple[np.ndarray, ...]:
    """The wrist, and which way the fingers, the palm and the thumb point, on the model at rest."""
    bone = man.rig.data.bones[f"hand.{side}"]
    wrist, along = np.array(bone.head_local), np.array(bone.tail_local - bone.head_local)
    along /= np.linalg.norm(along)
    palm = np.array((0.89 if side == "R" else -0.89, 0.45, 0.04))  # measured from the mesh
    palm -= along * (palm @ along)
    palm /= np.linalg.norm(palm)
    thumb = np.cross(along, palm) * (1 if side == "R" else -1)
    return wrist, along, palm, thumb if thumb[1] < 0 else -thumb


def grips(man: Joints, side: str) -> None:
    """Close that hand round something. The fingers bend towards the palm. The thumb stays where it is."""
    body = bpy.data.objects[next(p for p in man.rig["parts"] if p.endswith("_body"))]
    wrist, along, palm, _ = _hand(man, side)
    co = _coords(body.data)
    mine = (co[:, 0] < 0) == (side == "R")
    off = co - wrist
    far, out = off @ along - PALM, off @ palm
    turn = np.clip(far / CURL, 0, 2.5)
    bent = (mine & (far > 0))[:, None]
    middle = co - along * (far[:, None]) - palm * (out[:, None])
    closed = (
        middle
        + along * ((CURL - out) * np.sin(turn))[:, None]
        + palm * (CURL - (CURL - out) * np.cos(turn))[:, None]
    )
    _set_coords(body.data, np.where(bent, closed, co))


def held_at(man: Joints, side: str, tip: float = 0.0) -> Matrix:
    """Where something long is, when that hand is closed round it. It points out past the thumb. `tip` leans it over."""
    bpy.context.view_layer.update()
    wrist, along, palm, thumb = _hand(man, side)
    middle = wrist + along * (PALM - 0.004) + palm * CURL
    lean = math.radians(tip)
    up = Vector(thumb * math.cos(lean) + along * math.sin(lean))
    across = Vector(palm)
    rest = Matrix((up.cross(across), across, up)).transposed().to_4x4()
    rest.translation = Vector(middle)
    bone = man.rig.pose.bones[f"hand.{side}"]
    return man.rig.matrix_world @ bone.matrix @ bone.bone.matrix_local.inverted() @ rest


class Thing:
    """Something in a hand. It has its own number, so a line is drawn round it."""

    def __init__(self, name: str, bm: bmesh.types.BMesh, number: int, kind: float, dark: float):
        self.obj = arena._object(name, bm, number, kind, dark)

    def put(self, at: Vector, turn: Matrix | None = None) -> None:
        self.obj.matrix_world = Matrix.Translation(at) @ (turn or Matrix.Identity(3)).to_4x4()
        self.obj.hide_render = False

    def hold(self, where: Matrix) -> None:
        self.obj.matrix_world = where
        self.obj.hide_render = False

    def away(self) -> None:
        self.obj.hide_render = True


def bottle() -> Thing:
    """A squeezy bottle with a long spout, its middle at the origin, standing up."""
    bm = bmesh.new()
    for low, high, r1, r2 in ((-0.10, 0.06, 0.034, 0.034), (0.06, 0.085, 0.034, 0.012), (0.085, 0.15, 0.006, 0.004)):  # fmt: skip
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=24, radius1=r1, radius2=r2, depth=high - low,
            matrix=Matrix.Translation((0, 0, (low + high) / 2)),
        )  # fmt: skip
    return Thing("bottle", bm, 118, LEATHER_WHITE, 0.15)


def ice() -> Thing:
    """A knotted bag of ice."""
    bm, rng = bmesh.new(), np.random.default_rng(6)
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.068)
    for v in bm.verts:
        lump = sum(math.sin(Vector(k).dot(v.co) * 70 + p) for k, p in zip(rng.normal(0, 1, (5, 3)), rng.uniform(0, 6, 5), strict=True))  # fmt: skip
        v.co *= 1 + 0.022 * lump
        v.co.z *= 0.72
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.014, radius2=0.030, depth=0.05, matrix=Matrix.Translation((0, 0, 0.068)))  # fmt: skip
    return Thing("ice", bm, 119, LEATHER_WHITE, 0.0)


def towel(wide: float = 0.24, long: float = 0.62) -> Thing:
    """Folded over a shoulder: half hangs in front, half behind."""
    bm = bmesh.new()
    rows = []
    for i in range(29):
        s = (i / 28 - 0.5) * long
        y = math.copysign(min(abs(s), 0.075), s) + 0.02 * (s / long)
        z = -max(0.0, abs(s) - 0.075) + 0.018 * math.cos(min(1.0, abs(s) / 0.075) * math.pi / 2)
        rows.append([bm.verts.new((x * wide / 12 + 0.004 * math.sin(9 * s + x), y + 0.006 * math.sin(1.7 * x + 11 * s), z)) for x in range(-6, 7)])  # fmt: skip
    for a, b in itertools.pairwise(rows):
        for k in range(12):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    return Thing("towel", bm, 117, LEATHER_WHITE, 0.0)
