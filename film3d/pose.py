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
    root: Vector, target: Vector, upper: float, lower: float, pole: Vector, tightest: float = 0
) -> tuple[Vector, Vector]:
    """Where the elbow or knee goes, and where the wrist or ankle really ends up.

    It never folds tighter than `tightest` degrees, or a forearm would go inside its own upper arm.
    """
    line = target - root
    least = math.sqrt(upper**2 + lower**2 - 2 * upper * lower * math.cos(math.radians(tightest)))
    far = min(max(line.length, least + 1e-4), (upper + lower) * 0.9995)
    line = line.normalized()
    along = (upper**2 - lower**2 + far**2) / (2 * far)
    out = (pole - line * pole.dot(line)).normalized()
    return root + line * along + out * math.sqrt(max(upper**2 - along**2, 0.0)), root + line * far


# His trunk at rest, from the waist to the collarbones: height, half its width, how far its front and its back are from
# the middle. Measured from the body (fighter.py).
TRUNK = (
    (0.98, 1.06, 1.10, 1.14, 1.18, 1.22, 1.26, 1.30, 1.34, 1.38, 1.42),
    (0.155, 0.150, 0.153, 0.165, 0.175, 0.181, 0.177, 0.171, 0.150, 0.130, 0.100),
    (0.139, 0.143, 0.152, 0.153, 0.136, 0.138, 0.135, 0.119, 0.097, 0.072, 0.050),
    (0.066, 0.076, 0.089, 0.096, 0.106, 0.117, 0.123, 0.116, 0.110, 0.095, 0.077),
)
# How far the middle of an arm has to stay off the skin: so much of the way along it, so many metres.
ELBOW_ROOM = ((-0.25, 0.006), (0.0, 0.030), (0.35, 0.030), (0.70, 0.028), (1.0, 0.024))
KNUCKLES = 0.108  # from the wrist to the middle of the fist, in line with the forearm
FOLDED = 34  # degrees between the two halves of an arm bent as far as a real one goes
# A glove: so far from the wrist, and how thick it is there. Then how far the middle of it has to stay off his chest, his
# face, his other upper arm, his other forearm and his other glove.
GLOVE = ((0.05, 0.65), (0.10, 1.0), (0.15, 0.95))
GLOVE_ROOM = {"chest": 0.050, "head": 0.046, "upper": 0.080, "fore": 0.072, "glove": 0.088}
HEAD = (Vector((0, -0.052, 1.565)), (0.082, 0.108, 0.125))  # its middle and half its size, at rest


def _clear_of_trunk(q: Vector) -> tuple[float, Vector]:
    """How far a point is from the skin of the resting trunk (below 0, inside it), and which way is out."""
    z = max(TRUNK[0][0], min(TRUNK[0][-1], q.z))
    i = max(0, min(len(TRUNK[0]) - 2, sum(h <= z for h in TRUNK[0]) - 1))
    k = (z - TRUNK[0][i]) / (TRUNK[0][i + 1] - TRUNK[0][i])
    wide, front, back = (row[i] + k * (row[i + 1] - row[i]) for row in TRUNK[1:])
    middle, deep = (back - front) / 2, (back + front) / 2
    x, y = q.x / wide, (q.y - middle) / deep
    size = (abs(x) ** 3 + abs(y) ** 3) ** (1 / 3)
    if size < 1e-3:
        return -min(wide, deep), Vector((0, -1, 0))
    out = Vector((x * abs(x) / wide, y * abs(y) / deep, 0)).normalized()
    return math.hypot(q.x, q.y - middle) * (1 - 1 / size), out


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

    def _off_his_body(self, point: Vector, placed: dict[str, Matrix]) -> tuple[float, Vector]:
        """How far a point is from the skin of his own trunk as it is bent now, and which way is out."""
        nearest = (1.0, Vector((0, -1, 0)))
        for name in ("belly", "chest", "upper_chest"):
            q = self.rest[name] @ placed[name].inverted() @ point
            above = q.z - self.tail[name].z
            if self.head[name].z - 0.03 <= q.z and above <= (0.10 if name == "upper_chest" else 0.01):  # fmt: skip
                gap, out = _clear_of_trunk(q)
                if name == "upper_chest" and above > gap:  # over his collarbones, the way out is up
                    side = max(gap, 0.0)
                    gap = math.hypot(side, above) if above > 0 else above
                    out = (out * side + Vector((0, 0, 1)) * max(above, 0.001)).normalized()
                if gap < nearest[0]:
                    turn = placed[name].to_3x3() @ self.rest[name].to_3x3().inverted()
                    nearest = (gap, (turn @ out).normalized())
        return nearest

    def _off_his_head(self, point: Vector, placed: dict[str, Matrix]) -> tuple[float, Vector]:
        """The same for his head. The way out leans towards his face, so a glove never comes out behind his ear."""
        middle, half = HEAD
        q = self.rest["head"] @ placed["head"].inverted() @ point - middle
        size = math.sqrt(sum((a / b) ** 2 for a, b in zip(q, half, strict=True)))
        out = Vector([a / b**2 for a, b in zip(q, half, strict=True)])
        out = out.normalized() if size > 1e-3 else Vector((0, 0, 0))
        out = (out + Vector((0, -1, 0)) * 0.6 * max(0.0, 1.2 - size)).normalized()
        turn = placed["head"].to_3x3() @ self.rest["head"].to_3x3().inverted()
        return q.length * (1 - 1 / max(size, 0.2)), (turn @ out).normalized()

    def _push(self, wrist: Vector, line: Vector, placed: dict, other: tuple | None) -> Vector:
        """How far a glove has to move so that it isn't inside his chest, his head or his other arm."""
        worst: dict[str, Vector] = {}
        for along, thick in GLOVE:
            spot = wrist + line * along
            near = [("chest", *self._off_his_body(spot, placed)), ("head", *self._off_his_head(spot, placed))]  # fmt: skip
            if other:
                socket, joint, end, way = other
                for part, a, b in (("upper", socket, joint), ("fore", joint, end), ("glove", end + way * GLOVE[0][0], end + way * GLOVE[-1][0])):  # fmt: skip
                    run = b - a
                    off = spot - a - run * max(0, min(1, (spot - a).dot(run) / run.length_squared))
                    near.append((part, off.length, off.normalized()))
            for part, gap, out in near:
                short = GLOVE_ROOM[part] * thick - gap
                if short > worst.get(part, Vector((0, 0, 0))).length:
                    worst[part] = out * short
        return sum(worst.values(), Vector((0, 0, 0)))

    def _arm(
        self,
        socket: Vector,
        target: Vector,
        reach: list,
        asked: Vector,
        wide: Vector,
        placed: dict,
        other: tuple | None,
    ) -> tuple[Vector, Vector, Vector]:
        """His elbow, his wrist and the way his elbow points, for a glove that should be at `target`."""
        upper, fore = reach
        for _ in range(8):
            pole = self._tuck(socket, target, reach, asked, wide, placed)
            joint, fist = _two_bones(socket, target, upper, fore + KNUCKLES, pole, FOLDED)
            line = (fist - joint).normalized()
            wrist = joint + line * fore
            push = self._push(wrist, line, placed, other)
            if push.length < 0.001:
                break
            target = target + push * 0.6
        return joint, wrist, pole

    def _tuck(
        self, socket: Vector, target: Vector, reach: list, pole: Vector, wide: Vector, placed: dict
    ) -> Vector:
        """Which way his elbow hangs, so that no part of his arm goes through his own body.

        A tightly folded arm can put the elbow inside his chest. Then it swings out to the side, only as far as it has to.
        """
        line = (target - socket).normalized()
        flat = [(p - line * p.dot(line)).normalized() for p in (pole, wide)]
        out = math.degrees(math.atan2(line.dot(flat[0].cross(flat[1])), flat[0].dot(flat[1])))

        def inside(degrees: float) -> float:
            way = Matrix.Rotation(math.radians(degrees), 3, line) @ flat[0]
            elbow, fist = _two_bones(socket, target, reach[0], reach[1] + KNUCKLES, way, FOLDED)
            wrist = elbow + (fist - elbow).normalized() * reach[1]
            worst = 0.0
            for along, room in ELBOW_ROOM:
                spot = elbow.lerp(wrist if along > 0 else socket, abs(along))
                worst = max(worst, room - self._off_his_body(spot, placed)[0])
            return worst

        if inside(0) <= 0:
            return pole

        def cost(degrees: float) -> float:
            """A centimetre inside him is as bad as a turn of 30 degrees."""
            return (100 * inside(degrees)) ** 2 + (degrees / 30) ** 2

        # Only from the way he was asked to hold it towards his side, and no further than the first place that will do, or it
        # would flip from one side of him to the other.
        step, best, least = math.copysign(5.0, out), 0.0, cost(0)
        for n in range(1, int(abs(out) / 5) + 1):
            now = cost(step * n)
            if now < least:
                best, least = step * n, now
            elif abs(step * n - best) > 16:
                break
        low, high = max(0.0, abs(best) - 5), min(abs(out), abs(best) + 5)
        for _ in range(7):
            a, b = low + (high - low) / 3, high - (high - low) / 3
            nearer = cost(math.copysign(a, out)) <= cost(math.copysign(b, out))
            low, high = (low, b) if nearer else (a, high)
        degrees = math.copysign((low + high) / 2, out)
        return Matrix.Rotation(math.radians(degrees), 3, line) @ flat[0]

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
        arms: dict[str, tuple] = {}
        asked = {
            "L": (1, pose.left, pose.left_elbow, pose.left_fist, pose.left_shoulder),
            "R": (-1, pose.right, pose.right_elbow, pose.right_fist, pose.right_shoulder),
        }
        for side, (sign, *_, shoulder) in asked.items():
            swing = (
                chest
                @ Matrix.Rotation(math.radians(-sign * shoulder[0]), 3, "Z")
                @ Matrix.Rotation(math.radians(-sign * shoulder[1]), 3, "Y")
            )
            arms[side] = (place(f"collar.{side}", root @ head[f"collar.{side}"], swing),)
        for side in "LRLR":  # twice, because each arm has to stay out of the other
            sign, glove, elbow = asked[side][:3]
            socket, across = arms[side][0], arms["R" if side == "L" else "L"]
            reach = [(tail[f"{b}.{side}"] - head[f"{b}.{side}"]).length * self.stretch for b in ("upper_arm", "forearm")]  # fmt: skip
            other = (*across[:3], (across[2] - across[1]).normalized()) if len(across) > 1 else None
            wide = chest @ Vector((0.75 * sign, -0.35, -0.55))
            arms[side] = (socket, *self._arm(socket, _v(glove), reach, _v(elbow), wide, placed, other))  # fmt: skip
        for side, (sign, _, _, fist, _) in asked.items():
            upper, fore, hand = (f"{b}.{side}" for b in ("upper_arm", "forearm", "hand"))
            socket, joint, wrist_at, pole = arms[side]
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

        self.placed = placed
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
