"""Pose a boxer from a few plain numbers: where his gloves and feet are, and how his trunk leans and turns.

A pose is written from the man's own point of view, in metres for a man of the model's own height (1.684 m):
(forward, left, up). Elbows and knees are solved. Angles are in degrees. Nothing here is keyframed: the film
sets every joint afresh for every picture, so a shot always looks the same.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, fields, replace

import bpy
from mathutils import Matrix, Vector

Point = tuple[float, float, float]


@dataclass(frozen=True)
class Pose:
    # Where he is in the ring and which way he faces. 0 looks along -Y, positive turns to his left.
    at: tuple[float, float] = (0.0, 0.0)
    facing: float = 0.0
    # The hips, measured from the spot he stands on.
    hips: Point = (0.0, 0.0, 0.86)
    hips_turn: float = 0.0
    hips_tilt: float = 0.0
    # The trunk on top of the hips: forward bend, turn to his left, tip to his left.
    bend: float = 0.0
    twist: float = 0.0
    tip: float = 0.0
    # The head on top of the trunk: chin down, turn to his left, tip to his left.
    chin: float = 0.0
    look: float = 0.0
    cock: float = 0.0
    # Middle of the knuckles, and which way each elbow hangs.
    left: Point = (0.10, 0.36, 0.80)
    right: Point = (0.10, -0.36, 0.80)
    left_elbow: Point = (-0.2, 0.5, -1.0)
    right_elbow: Point = (-0.2, -0.5, -1.0)
    # Turn of each fist about the forearm. 0 is thumb forward with the arm hanging.
    left_fist: float = 0.0
    right_fist: float = 0.0
    # How far each shoulder is thrown forward and up.
    left_shoulder: tuple[float, float] = (0.0, 0.0)
    right_shoulder: tuple[float, float] = (0.0, 0.0)
    # Ankles: position of the sole, which way the toes point, and how far the heel is up.
    left_foot: Point = (0.0, 0.17, 0.0)
    right_foot: Point = (0.0, -0.17, 0.0)
    left_toes: float = 8.0
    right_toes: float = -8.0
    left_heel: float = 0.0
    right_heel: float = 0.0
    extra: dict = field(default_factory=dict, compare=False)


def mix(a: Pose, b: Pose, k: float) -> Pose:
    def blend(x, y):
        if isinstance(x, tuple):
            return tuple(p + (q - p) * k for p, q in zip(x, y, strict=True))
        return x + (y - x) * k

    names = [f.name for f in fields(Pose) if f.name != "extra"]
    return replace(a, **{n: blend(getattr(a, n), getattr(b, n)) for n in names})


def mirrored(pose: Pose) -> Pose:
    """The same pose with left and right swapped: an orthodox man becomes a southpaw."""

    def flip(p: Point) -> Point:
        return (p[0], -p[1], p[2])

    return replace(
        pose,
        hips=flip(pose.hips),
        hips_turn=-pose.hips_turn,
        twist=-pose.twist,
        tip=-pose.tip,
        look=-pose.look,
        cock=-pose.cock,
        left=flip(pose.right),
        right=flip(pose.left),
        left_elbow=flip(pose.right_elbow),
        right_elbow=flip(pose.left_elbow),
        left_fist=pose.right_fist,
        right_fist=pose.left_fist,
        left_shoulder=pose.right_shoulder,
        right_shoulder=pose.left_shoulder,
        left_foot=flip(pose.right_foot),
        right_foot=flip(pose.left_foot),
        left_toes=-pose.right_toes,
        right_toes=-pose.left_toes,
        left_heel=pose.right_heel,
        right_heel=pose.left_heel,
    )


def _v(p: Point) -> Vector:
    """(forward, left, up) to Blender's axes, for a man who faces -Y."""
    return Vector((p[1], -p[0], p[2]))


def _turn(bend: float, twist: float, tip: float) -> Matrix:
    """Forward bend, then turn to his left, then tip to his left."""
    # He faces -Y, so his left is +X. Turning left is a turn about +Z.
    return (
        Matrix.Rotation(math.radians(twist), 3, "Z")
        @ Matrix.Rotation(math.radians(bend), 3, "X")
        @ Matrix.Rotation(math.radians(tip), 3, "Y")
    )


def _frame(along: Vector, side: Vector) -> Matrix:
    y = along.normalized()
    x = (side - y * side.dot(y)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


def _two_bones(
    root: Vector, target: Vector, upper: float, lower: float, pole: Vector
) -> tuple[Vector, Vector]:
    """Where the elbow or knee goes, and where the wrist or ankle really ends up."""
    line = target - root
    far = min(max(line.length, abs(upper - lower) + 1e-4), (upper + lower) * 0.9995)
    line = line.normalized()
    along = (upper**2 - lower**2 + far**2) / (2 * far)
    out = (pole - line * pole.dot(line)).normalized()
    return root + line * along + out * math.sqrt(max(upper**2 - along**2, 0.0)), root + line * far


class Joints:
    """The solver for one skeleton."""

    def __init__(self, rig: bpy.types.Object):
        self.rig = rig
        self.ring = Vector((0, 0, 0))  # the middle of the ring he is in
        self.rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
        self.head = {b.name: b.head_local.copy() for b in rig.data.bones}
        self.tail = {b.name: b.tail_local.copy() for b in rig.data.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        self.stretch = float(rig.get("arm_stretch", 1.0))
        for bone in rig.pose.bones:
            bone.rotation_mode = "QUATERNION"

    def apply(self, pose: Pose) -> dict[str, Vector]:
        """Set the skeleton. Returns the points the film cares about, in world space."""
        rest, head, tail = self.rest, self.head, self.tail
        placed: dict[str, Matrix] = {}
        spots: dict[str, Vector] = {}

        def place(name: str, start: Vector, turn: Matrix, length: float = 1.0) -> Vector:
            shape = (turn @ rest[name].to_3x3()).to_4x4() @ Matrix.Diagonal((1, length, 1, 1))
            placed[name] = Matrix.Translation(start) @ shape
            return start + turn @ (tail[name] - head[name]) * length

        hips = _v(pose.hips) + Vector((0, 0.012, 0.04))
        base = _turn(pose.hips_tilt, pose.hips_turn, 0)
        point = place("pelvis", hips, base)
        for share, name in ((0.30, "belly"), (0.68, "chest"), (1.0, "upper_chest")):
            chest = base @ _turn(pose.bend * share, pose.twist * share, pose.tip * share)
            point = place(name, point, chest)
        neck_from = point
        point = place(
            "neck", neck_from, chest @ _turn(pose.chin * 0.45, pose.look * 0.4, pose.cock * 0.4)
        )
        face = chest @ _turn(pose.chin, pose.look, pose.cock)
        crown = place("head", point, face)
        spots["chin"] = point + face @ Vector((0, -0.095, -0.03))
        spots["head"] = point.lerp(crown, 0.55)
        spots["chest"] = neck_from

        root = placed["upper_chest"] @ rest["upper_chest"].inverted()
        for side, sign, glove, elbow, fist, shoulder in (
            ("L", 1, pose.left, pose.left_elbow, pose.left_fist, pose.left_shoulder),
            ("R", -1, pose.right, pose.right_elbow, pose.right_fist, pose.right_shoulder),
        ):
            collar, upper, fore, hand = (
                f"{b}.{side}" for b in ("collar", "upper_arm", "forearm", "hand")
            )
            start = root @ head[collar]
            swing = (
                chest
                @ Matrix.Rotation(math.radians(-sign * shoulder[0]), 3, "Z")
                @ Matrix.Rotation(math.radians(-sign * shoulder[1]), 3, "Y")
            )
            socket = place(collar, start, swing)
            reach = [(tail[b] - head[b]).length * self.stretch for b in (upper, fore)]
            knuckles, target, pole = 0.108, _v(glove), _v(elbow)
            wrist = target
            for _ in range(
                5
            ):  # the wrist sits behind the knuckles, along a forearm that depends on the wrist
                joint, wrist_at = _two_bones(socket, wrist, *reach, pole)
                wrist = target - (wrist_at - joint).normalized() * knuckles
            joint, wrist_at = _two_bones(socket, wrist, *reach, pole)
            normal_rest = (tail[upper] - head[upper]).cross(tail[fore] - head[fore])
            bent = (joint - socket).cross(wrist_at - joint)
            guide = (joint - socket).cross(pole)  # a nearly straight arm has no bend to read
            normal = bent.normalized() * min(1.0, bent.length / 0.004) - guide.normalized() * 0.05
            for name, a, b in ((upper, socket, joint), (fore, joint, wrist_at)):
                aim = (
                    _frame(b - a, normal) @ _frame(tail[name] - head[name], normal_rest).inverted()
                )
                if name == fore:
                    aim = (
                        Matrix.Rotation(math.radians(sign * fist * 0.5), 3, (b - a).normalized())
                        @ aim
                    )
                place(name, a, aim, self.stretch)
            line = (wrist_at - joint).normalized()
            straight = (
                _frame(line, normal) @ _frame(tail[fore] - head[fore], normal_rest).inverted()
            )
            to_line = (
                (tail[hand] - head[hand])
                .normalized()
                .rotation_difference((tail[fore] - head[fore]).normalized())
                .to_matrix()
            )
            place(
                hand,
                wrist_at,
                Matrix.Rotation(math.radians(sign * fist), 3, line) @ straight @ to_line,
            )
            spots[f"glove.{side}"] = wrist_at + line * 0.150
            spots[f"elbow.{side}"] = joint
            spots[f"shoulder.{side}"] = socket

        root = placed["pelvis"] @ rest["pelvis"].inverted()
        for side, foot, toes, heel in (
            ("L", pose.left_foot, pose.left_toes, pose.left_heel),
            ("R", pose.right_foot, pose.right_toes, pose.right_heel),
        ):
            thigh, shin, ankle, toe = (f"{b}.{side}" for b in ("thigh", "shin", "foot", "toe"))
            sole = Matrix.Rotation(math.radians(toes), 3, "Z")
            roll = sole @ Matrix.Rotation(math.radians(heel), 3, "X")
            ball = _v(foot) + sole @ Vector((0, -0.10, 0.0))
            spot = ball + roll @ Vector((0, 0.10, 0.09))
            socket = root @ head[thigh]
            reach = [(tail[b] - head[b]).length for b in (thigh, shin)]
            pole = sole @ Vector((0, -1, 0)) + _v((0.35, 0, 0))
            knee, ankle_at = _two_bones(socket, spot, *reach, pole)
            side_axis = pole.cross(
                ankle_at - socket
            )  # points to his left, as the knee's hinge does
            for name, a, b in ((thigh, socket, knee), (shin, knee, ankle_at)):
                place(
                    name,
                    a,
                    _frame(b - a, side_axis)
                    @ _frame(tail[name] - head[name], Vector((1, 0, 0))).inverted(),
                )
            lean_out = Matrix.Rotation(
                math.radians(-14 if side == "L" else 14), 3, "Z"
            )  # the model's feet turn out
            tip = place(ankle, ankle_at, roll @ lean_out)
            place(toe, tip, sole @ lean_out)
            spots[f"foot.{side}"] = ball
            spots[f"knee.{side}"] = knee

        for bone in self.rig.pose.bones:
            up = self.parent[bone.name]
            if up:
                local = (placed[up] @ rest[up].inverted() @ rest[bone.name]).inverted() @ placed[
                    bone.name
                ]
            else:
                local = rest[bone.name].inverted() @ placed[bone.name]
            bone.matrix_basis = local

        spot = Vector((*pose.at, 0)) + self.ring
        self.rig.location = spot
        self.rig.rotation_euler = (0, 0, math.radians(pose.facing))
        world = (
            Matrix.Translation(spot)
            @ Matrix.Rotation(math.radians(pose.facing), 4, "Z")
            @ Matrix.Scale(self.rig.scale[0], 4)
        )
        return {name: world @ spot for name, spot in spots.items()}


def land(joints: Joints, pose: Pose, glove: str, target: Vector, tries: int = 6) -> Pose:
    """Move the man and lift his fist until the front of that glove is on the target. `glove` is "left" or "right"."""
    for _ in range(tries):
        gap = target - joints.apply(pose)[f"glove.{'L' if glove == 'left' else 'R'}"]
        if gap.length < 0.002:
            break
        hand = getattr(pose, glove)
        lifted = (hand[0], hand[1], hand[2] + gap.z / joints.rig.scale[0])
        pose = replace(pose, at=(pose.at[0] + gap.x, pose.at[1] + gap.y), **{glove: lifted})
    return pose
