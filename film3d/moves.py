"""How the men move: poses joined by timing, with feet that stay where they are planted until he steps.

Every stance is written for an orthodox man. `mirrored` (pose.py) turns it into a southpaw's.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass, replace

from pose import Pose, mirrored, mix

EASE = {
    "smooth": lambda k: k * k * (3 - 2 * k),
    "snap": lambda k: k**2.4,  # gathers speed and stops dead: a punch
    "settle": lambda k: 1 - (1 - k) ** 3,  # quick away, slow to rest: a recoil
    "even": lambda k: k,
}


def clip(x: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, x))


def go(t: float, start: float, end: float) -> float:
    """0 before `start`, 1 after `end`, eased between."""
    return EASE["smooth"](clip((t - start) / (end - start)))


@dataclass(frozen=True)
class Key:
    t: float
    pose: Pose
    ease: str = "smooth"


class Track:
    """One man's movement. `scale` is how much bigger he is than the model (rig.scale)."""

    def __init__(self, keys: list[Key], scale: float):
        self.keys = sorted(keys, key=lambda k: k.t)
        self.times = [k.t for k in self.keys]
        self.scale = scale

    def _world(self, pose: Pose, foot: tuple[float, float, float]) -> tuple[float, float]:
        c, s = math.cos(math.radians(pose.facing)), math.sin(math.radians(pose.facing))
        x, y = foot[1] * self.scale, -foot[0] * self.scale
        return (pose.at[0] + x * c - y * s, pose.at[1] + x * s + y * c)

    def _local(self, pose: Pose, spot: tuple[float, float]) -> tuple[float, float]:
        c, s = math.cos(math.radians(pose.facing)), math.sin(math.radians(pose.facing))
        x, y = spot[0] - pose.at[0], spot[1] - pose.at[1]
        return (-(-x * s + y * c) / self.scale, (x * c + y * s) / self.scale)

    def at(self, t: float) -> Pose:
        i = bisect_right(self.times, t) - 1
        if i < 0:
            return self.keys[0].pose
        if i >= len(self.keys) - 1:
            return self.keys[-1].pose
        a, b = self.keys[i], self.keys[i + 1]
        k = EASE[b.ease]((t - a.t) / (b.t - a.t))
        now = mix(a.pose, b.pose, k)
        along = (b.pose.at[0] - a.pose.at[0], b.pose.at[1] - a.pose.at[1])
        feet = {}
        for side in ("left", "right"):
            start = self._world(a.pose, getattr(a.pose, f"{side}_foot"))
            end = self._world(b.pose, getattr(b.pose, f"{side}_foot"))
            feet[side] = (
                start,
                end,
                math.dist(start, end),
                start[0] * along[0] + start[1] * along[1],
            )
        first = max(feet, key=lambda s: feet[s][3])  # the foot on the side he is going leads
        change = {}
        for side, (start, end, far, _) in feet.items():
            both = (
                min(feet["left"][2], feet["right"][2]) > 0.05
            )  # two steps take turns, one takes its time
            window = (0.0, 1.0) if not both else ((0.0, 0.62) if side == first else (0.38, 1.0))
            step = EASE["smooth"](clip((k - window[0]) / (window[1] - window[0])))
            spot = tuple(p + (q - p) * step for p, q in zip(start, end, strict=True))
            lift = min(0.075, 0.24 * far) * 4 * step * (1 - step) if far > 0.03 else 0.0
            forward, left = self._local(now, spot)
            change[f"{side}_foot"] = (forward, left, lift)
            turn = [k_.pose.facing + getattr(k_.pose, f"{side}_toes") for k_ in (a, b)]
            change[f"{side}_toes"] = turn[0] + (turn[1] - turn[0]) * step - now.facing
        return replace(now, **change)


def alive(pose: Pose, t: float, much: float = 1.0, phase: float = 0.0) -> Pose:
    """Nobody stands perfectly still: a bounce in the knees, breath in the chest, hands that never rest."""
    bounce = 0.011 * much * math.sin(7.4 * t + phase)
    sway = 0.012 * much * math.sin(2.9 * t + 1.7 * phase)
    hips = (pose.hips[0] + sway, pose.hips[1] + 0.5 * sway, pose.hips[2] + bounce)

    def hand(p, o):
        return (
            p[0] + sway + 0.012 * much * math.sin(5.3 * t + o + phase),
            p[1] + 0.008 * much * math.sin(4.1 * t + 2 * o),
            p[2] + bounce + 0.013 * much * math.sin(6.1 * t + 1.3 * o + phase),
        )

    return replace(
        pose,
        hips=hips,
        left=hand(pose.left, 0.0),
        right=hand(pose.right, 2.1),
        bend=pose.bend + 1.1 * much * math.sin(2.3 * t + phase),
    )


def walk(
    start: tuple[float, float], end: tuple[float, float], gone: float, tired: float = 0.0
) -> Pose:
    """Hands down, back to the corner. `gone` is how far he has walked, in metres; `tired` 0 to 1 is how it shows."""
    far = math.dist(start, end)
    k = clip(gone / far)
    gone = k * far
    at = tuple(p + (q - p) * k for p, q in zip(start, end, strict=True))
    facing = math.degrees(math.atan2(end[0] - start[0], -(end[1] - start[1])))
    moving = clip(gone / 0.3) * clip((far - gone) / 0.3)
    stride = 2 * math.pi * gone / 1.25
    reach = 0.27 * moving

    def foot(o: float) -> tuple[float, float]:
        return reach * math.cos(stride + o), 0.085 * moving * max(0.0, -math.sin(stride + o))

    (lf, lu), (rf, ru) = foot(0.0), foot(math.pi)
    roll = math.sin(stride)
    return Pose(
        at=at,
        facing=facing,
        hips=(0.0, 0.018 * roll, 0.875 - 0.022 * abs(math.cos(stride)) * moving - 0.035 * tired),
        hips_turn=5 * math.cos(stride) * moving,
        bend=4 + 13 * tired + 2 * tired * roll,
        twist=-9 * math.cos(stride) * moving,
        tip=3.5 * tired * roll,
        chin=5 + 20 * tired,
        left=(0.10 + 0.13 * math.cos(stride + math.pi) * moving, 0.33, 0.83 - 0.03 * tired),
        right=(0.10 + 0.13 * math.cos(stride) * moving, -0.33, 0.83 - 0.03 * tired),
        left_foot=(lf, 0.10, lu),
        right_foot=(rf, -0.10, ru),
        left_heel=32 * moving * max(0.0, -math.cos(stride - 0.6)),
        right_heel=32 * moving * max(0.0, math.cos(stride - 0.6)),
        left_toes=9,
        right_toes=-9,
    )


# --- Stances and blows, all orthodox ----------------------------------------------------------------
# A fist is turned so that the thumb goes where a boxer's does: up and back towards his own face in a guard, up when the
# front hand is low, and in towards the other hand, palm down, at the end of a straight blow.

GUARD = Pose(
    hips=(0.02, 0, 0.80), hips_turn=-36, bend=13, twist=-10, chin=10, look=40,
    left=(0.44, 0.12, 1.30), left_elbow=(-0.1, 0.5, -1), left_fist=0,
    right=(0.21, -0.10, 1.37), right_elbow=(-0.1, -0.6, -1), right_fist=-5,
    left_foot=(0.29, 0.13, 0), left_toes=-18, right_foot=(-0.29, -0.17, 0), right_toes=-55, right_heel=24,
)  # fmt: skip
JAB = replace(
    GUARD, hips=(0.09, 0, 0.785), hips_turn=-46, twist=-22, bend=14, look=62, chin=14,
    left=(0.92, 0.03, 1.42), left_elbow=(0, 0.8, -0.8), left_fist=35, left_shoulder=(20, 12),
    left_foot=(0.40, 0.13, 0),
)  # fmt: skip
COCKED = replace(
    GUARD, hips=(0.10, 0.02, 0.745), hips_turn=-46, twist=-18, bend=20, look=56, chin=15,
    left=(0.46, 0.17, 1.27), left_elbow=(-0.1, 0.9, -0.8), right=(0.06, -0.17, 1.30), right_elbow=(-0.6, -0.6, -0.7),
    left_fist=-15, right_fist=-40,
    left_foot=(0.36, 0.17, 0), right_heel=30,
)  # fmt: skip
STRAIGHT = Pose(  # the back hand, with everything behind it
    hips=(0.14, -0.02, 0.79), hips_turn=42, hips_tilt=6, bend=12, twist=36, chin=12, look=-64,
    right=(0.86, -0.115, 1.505), right_elbow=(-0.2, -0.7, -0.7), right_shoulder=(24, 14), right_fist=25,
    left=(0.20, 0.17, 1.40), left_elbow=(-0.8, 0.4, -0.6), left_fist=-20,
    right_foot=(-0.42, -0.17, 0), right_toes=48 - 90, right_heel=36, left_foot=(0.27, 0.19, 0), left_toes=-10,
)  # fmt: skip
SHELL = Pose(  # front hand low across the belt, back hand by the chin, weight behind
    hips=(-0.05, 0, 0.805), hips_turn=-48, bend=0, twist=-16, chin=15, look=58, cock=4,
    left=(0.27, -0.07, 1.00), left_elbow=(0.1, 0.8, -1), left_fist=-20, left_shoulder=(12, 13),
    right=(0.17, -0.07, 1.37), right_elbow=(-0.1, -0.5, -1), right_fist=-5,
    left_foot=(0.27, 0.10, 0), left_toes=-24, right_foot=(-0.30, -0.16, 0), right_toes=-62, right_heel=10,
)  # fmt: skip
SLIP = replace(
    SHELL, hips=(-0.13, 0, 0.775), bend=-17, twist=-22, tip=-5, chin=20, right=(0.10, -0.02, 1.34),
    left=(0.24, -0.02, 1.02),
)  # fmt: skip
FLICK = replace(
    SHELL, hips=(0.03, 0, 0.80), bend=5, twist=-26, look=70, left=(0.84, 0.03, 1.36), left_elbow=(0, 0.8, -0.8),
    left_fist=30, left_shoulder=(20, 6),
)  # fmt: skip
PARRY = replace(
    GUARD, hips=(-0.02, 0, 0.80), bend=9, left=(0.40, 0.03, 1.42), right=(0.24, -0.06, 1.42)
)
OPENED = replace(  # he starts to answer, and the hand leaves his chin
    SHELL, hips=(0.02, 0, 0.81), bend=3, look=54, right=(0.32, -0.20, 1.22), left=(0.36, 0.06, 1.06),
)  # fmt: skip
STRUCK = Pose(  # clean on the chin, at the moment time stops. Anywhere else his hands would look held out
    hips=(-0.05, 0, 0.82), hips_turn=-28, hips_tilt=-8, bend=-10, twist=-6, chin=-20, look=22, cock=-10,
    left=(0.44, 0.26, 0.96), left_elbow=(-0.3, 0.4, -1), left_fist=10,
    right=(0.26, -0.04, 1.15), right_elbow=(-0.2, -0.6, -1), right_fist=0,
    left_foot=(0.24, 0.10, 0), left_toes=-6, right_foot=(-0.36, -0.18, 0), right_toes=-46, right_heel=12,
)  # fmt: skip
# Hands are measured from the spot he stands on. When a man goes back his hands have to go back with him, or his arms
# are pulled out straight in front of him like a sleepwalker's.
CAUGHT = replace(  # the same, on the move: his hands are already coming down, with his elbows bent
    STRUCK, left=(0.27, 0.22, 1.09), left_elbow=(-0.4, 0.7, -0.9), right=(0.15, -0.12, 1.21), right_elbow=(-0.3, -0.7, -0.9),
)  # fmt: skip
REELING = replace(  # his head goes, his knees give, one hand drops and the other looks for his chin
    CAUGHT, hips=(-0.15, 0, 0.715), bend=-13, twist=-12, tip=6, chin=-28, look=8, cock=-18,
    left=(0.13, 0.31, 0.99), left_elbow=(-0.5, 0.7, -0.7), right=(-0.03, -0.19, 1.17), right_elbow=(-0.4, -0.8, -0.7),
    left_foot=(0.26, 0.10, 0), right_foot=(-0.42, -0.20, 0), right_heel=26, left_fist=-5, right_fist=-15,
)  # fmt: skip
SHAKEN = replace(  # caught clean, but not badly hurt: both hands are on their way back up
    REELING, hips=(-0.12, 0, 0.755), bend=-7, chin=-17, left=(0.20, 0.24, 1.14), right=(0.00, -0.14, 1.27),
)  # fmt: skip
BUCKLED = Pose(  # the legs have gone
    hips=(-0.10, 0, 0.655), hips_turn=-24, bend=17, twist=-4, tip=5, chin=16, look=18, cock=8,
    left=(0.30, 0.27, 0.86), left_elbow=(-0.3, 0.6, -1), right=(0.24, -0.25, 0.92), right_elbow=(-0.3, -0.6, -1),
    left_foot=(0.24, 0.20, 0), left_toes=6, right_foot=(-0.30, -0.24, 0), right_toes=-40, right_heel=24,
)  # fmt: skip
WOBBLE = replace(  # no idea where the floor is
    BUCKLED, hips=(-0.05, 0.09, 0.69), bend=7, tip=-14, twist=8, chin=12, cock=-12,
    left=(0.26, 0.38, 0.86), right=(0.20, -0.30, 0.84), left_foot=(0.20, 0.23, 0), right_foot=(-0.24, -0.20, 0),
)  # fmt: skip
HOLDING = Pose(  # both arms round the other man, gloves on his back, head over his shoulder
    hips=(-0.11, 0, 0.775), hips_turn=-8, bend=20, twist=4, tip=5, chin=10, look=4, cock=8,
    left=(0.49, 0.27, 1.24), left_elbow=(-0.1, 1, -0.3), left_fist=-60, left_shoulder=(26, 8),
    right=(0.50, -0.27, 1.13), right_elbow=(-0.2, -1, -0.35), right_fist=-55, right_shoulder=(26, 8),
    left_foot=(0.10, 0.17, 0), left_toes=0, right_foot=(-0.42, -0.18, 0), right_toes=-32, right_heel=28,
)  # fmt: skip
HELD = Pose(  # and the man inside them
    hips=(-0.10, 0, 0.82), hips_turn=-12, bend=16, twist=6, tip=-9, chin=8, look=12, cock=-8,
    left=(0.26, 0.24, 0.93), left_elbow=(-0.7, 0.5, -0.8), right=(0.28, -0.24, 0.97), right_elbow=(-0.7, -0.5, -0.8),
    left_foot=(0.16, 0.18, 0), left_toes=-6, right_foot=(-0.34, -0.18, 0), right_toes=-40, right_heel=14,
)  # fmt: skip
TIED_UP = replace(  # the same from close to: his near arm clamped over the other man's, and their heads side by side
    HOLDING, hips=(-0.04, 0, 0.785), bend=20, tip=-9, cock=-6, chin=16, look=-14,
    left=(0.46, 0.34, 1.20), left_elbow=(0.1, 1, -0.05), left_fist=-70,
    right=(0.50, -0.10, 1.22), right_elbow=(0.15, -1, -0.1), right_fist=-70,
)  # fmt: skip
TRAPPED = replace(  # and the man inside that
    HELD, left=(0.16, 0.26, 1.02), right=(0.14, -0.24, 0.98), bend=14, tip=9, cock=8, look=12,
)  # fmt: skip
HOOK = Pose(  # the front hand, round the side, with that shoulder driven through behind it
    hips=(0.06, -0.02, 0.775), hips_turn=-58, bend=10, twist=-24, chin=15, look=74,
    left=(0.60, -0.10, 1.47), left_elbow=(0.35, 1.0, 0.05), left_fist=-25, left_shoulder=(24, 14),
    right=(0.17, -0.10, 1.38), right_elbow=(-0.1, -0.6, -1), right_fist=-5,
    left_foot=(0.30, 0.14, 0), left_toes=-62, left_heel=30, right_foot=(-0.27, -0.18, 0), right_toes=-40, right_heel=8,
)  # fmt: skip
WOUND = replace(  # before a hook: the front shoulder goes back, so that it has somewhere to come from
    COCKED, hips_turn=-18, twist=14, tip=7, bend=17, look=8, cock=-4,
    left=(0.36, 0.20, 1.29), left_elbow=(0.1, 0.9, -0.6), left_shoulder=(-10, -4),
    right=(0.23, -0.12, 1.36), right_elbow=(-0.1, -0.6, -1), right_fist=-5,
)  # fmt: skip
BACK_HOOK = replace(  # the other hand, from close in: the same bent arm, and his weight behind it
    STRAIGHT, hips=(0.08, -0.02, 0.775), hips_turn=30, twist=26, bend=12, look=-44,
    right=(0.55, 0.0, 1.46), right_elbow=(0.3, -1.0, 0.0), right_shoulder=(20, 12), right_fist=30,
    right_foot=(-0.30, -0.17, 0),
)  # fmt: skip
COVER = replace(  # both gloves up, elbows in: let him hit those
    GUARD, hips=(-0.05, 0, 0.765), bend=17, chin=22, twist=-6,
    left=(0.27, 0.075, 1.40), left_elbow=(0.2, 0.25, -1), right=(0.25, -0.075, 1.42), right_elbow=(0.2, -0.25, -1),
    left_fist=15, right_fist=20,
)  # fmt: skip
ROLL = replace(  # he turns the front shoulder into it, and it slides off
    SHELL, hips=(-0.10, 0, 0.785), hips_turn=-60, twist=-26, bend=-8, tip=-3, chin=24, look=74,
    left_shoulder=(24, 24), left=(0.20, -0.04, 1.05),
)  # fmt: skip
DUCK = replace(
    SHELL,
    hips=(-0.04, -0.02, 0.60),
    bend=30,
    tip=-6,
    chin=4,
    left=(0.44, 0.10, 1.02),
    left_elbow=(0.2, 1.0, -0.3),
    left_fist=20,
    right=(0.34, -0.12, 1.20),
)
SEATED = Pose(  # on the stool, elbows on his knees, too tired to sit up
    hips=(-0.06, 0, 0.52), bend=27, chin=14,
    left=(0.38, 0.17, 0.60), left_elbow=(-0.1, 1, -0.3), right=(0.40, -0.18, 0.58), right_elbow=(-0.1, -1, -0.3),
    left_foot=(0.36, 0.22, 0), right_foot=(0.33, -0.23, 0), left_toes=16, right_toes=-18, left_fist=-15, right_fist=-15,
)  # fmt: skip
SEATED_BACK = replace(  # the same, but leaning on the corner pad
    SEATED, hips=(0.02, 0, 0.52), bend=-7, chin=2, left=(0.30, 0.25, 0.65), right=(0.28, -0.25, 0.66),
)  # fmt: skip
WON = Pose(  # one arm up
    hips=(0, 0, 0.86), bend=-5, chin=-10, tip=3,
    right=(0.16, -0.40, 1.95), right_elbow=(1, -0.4, 0), right_fist=-35, right_shoulder=(-4, 14),
    left=(0.10, 0.33, 0.86), left_fist=-20, left_foot=(0.04, 0.14, 0), right_foot=(-0.04, -0.15, 0),
)  # fmt: skip
LOST = Pose(  # and one head down
    hips=(-0.02, 0, 0.845), bend=11, chin=32, left=(0.12, 0.30, 0.80), right=(0.12, -0.30, 0.80),
    left_foot=(0.02, 0.13, 0), right_foot=(-0.02, -0.14, 0), left_fist=-20, right_fist=-20,
)  # fmt: skip
WAITING = replace(  # on their feet, waiting to be told
    LOST, chin=12, bend=8, hips=(-0.01, 0.015, 0.85), tip=1.5,
    left=(0.13, 0.235, 0.745), left_elbow=(-0.7, 0.25, -1), right=(0.10, -0.245, 0.735), right_elbow=(-0.7, -0.25, -1),
    left_foot=(0.07, 0.15, 0), right_foot=(-0.05, -0.15, 0), left_toes=16, right_toes=-20, left_fist=0, right_fist=0,
)  # fmt: skip


def panting(
    pose: Pose, t: float, much: float = 1.0, phase: float = 0.0, every: float = 1.35
) -> Pose:
    """A man on a stool. His hips stay put, and everything above them fights for air."""
    air = math.sin(2 * math.pi * t / every + phase)
    air = air + 0.25 * math.sin(4 * math.pi * t / every + phase)
    lift = 0.017 * much * air

    def hand(p, o):
        return (p[0], p[1], p[2] + 0.35 * lift + 0.003 * much * math.sin(1.7 * t + o))

    return replace(
        pose,
        bend=pose.bend - 3.4 * much * air,
        chin=pose.chin + 2.0 * much * air,
        look=pose.look + 2.5 * math.sin(0.7 * t + phase),
        left_shoulder=(pose.left_shoulder[0], pose.left_shoulder[1] + 5 * much * (0.5 + 0.5 * air)),
        right_shoulder=(
            pose.right_shoulder[0],
            pose.right_shoulder[1] + 5 * much * (0.5 + 0.5 * air),
        ),
        left=hand(pose.left, 0.0),
        right=hand(pose.right, 2.0),
    )


def southpaw(pose: Pose) -> Pose:
    return mirrored(pose)


# --- What a punch looks like before it is a punch ---------------------------------------------------
# The step and the gloves are the same in all three. Only the shoulders, and how low he sits, give it away.

_STEPPED = replace(
    COCKED, left=(0.47, 0.17, 1.24), right=(0.43, -0.18, 1.24), right_elbow=(-0.1, -1, -0.7),
    left_elbow=(-0.1, 0.5, -1), left_fist=-10, right_fist=-30, chin=-4,  # his eyes stay up, or from outside it could be the back of his head
)  # fmt: skip
LOADED = {
    "back": replace(  # the back shoulder drops away
        _STEPPED, hips=(0.05, 0.0, 0.755), hips_turn=-36, twist=-10, tip=-14, bend=14, look=44, cock=8,
        right_shoulder=(-16, -10), left_shoulder=(16, 10), left=(0.469, 0.178, 1.246), left_elbow=(0.0, 1.0, -0.8),
    ),
    "front": replace(  # the front shoulder does
        _STEPPED, hips=(0.08, 0.02, 0.750), hips_turn=-18, twist=24, tip=13, bend=17, look=-4, cock=-8,
        left_shoulder=(-16, -10), right_shoulder=(16, 8), left=(0.476, 0.189, 1.232), right=(0.430, -0.183, 1.244),
    ),
    "body": replace(  # both go down together
        _STEPPED, hips=(0.06, 0.0, 0.655), hips_turn=-36, twist=-8, tip=-2, bend=28, look=44, chin=-18,
        left=(0.481, 0.179, 1.224), right=(0.437, -0.190, 1.233),
    ),
}  # fmt: skip
BODY = replace(  # the back hand again, under the elbows
    STRAIGHT, hips=(0.16, -0.02, 0.655), bend=36, chin=-8, right=(0.80, -0.10, 1.02), right_shoulder=(24, 4),
    left=(0.52, 0.16, 1.22), left_foot=(0.34, 0.19, 0),
)  # fmt: skip
EYES_UP = replace(  # hands where he can see over them, for a camera behind his eyes
    SHELL, bend=6, twist=-6, hips_turn=-34, look=40, chin=6,
    left=(0.46, 0.17, 1.33), left_elbow=(0.0, 0.5, -1), right=(0.36, -0.19, 1.35), right_elbow=(0.0, -0.6, -1),
)  # fmt: skip

# --- Going down -------------------------------------------------------------------------------------

TOUCHING = Pose(  # off balance, one glove on the canvas
    hips=(-0.02, -0.05, 0.34), hips_turn=-30, bend=66, twist=12, tip=-20, chin=-30, look=14,
    right=(0.26, -0.20, -0.02), right_elbow=(-0.4, -0.8, -0.2), right_shoulder=(24, -8),
    left=(0.36, 0.22, 0.66), left_elbow=(-0.3, 0.8, -0.5),
    left_foot=(0.36, 0.14, 0), left_toes=-14, right_foot=(-0.40, -0.18, 0), right_toes=-40, right_heel=42,
)  # fmt: skip
SITTING = Pose(  # on the seat of his shorts, hands behind him
    hips=(-0.26, 0, 0.11), bend=-20, chin=14, look=6, tip=3,
    left=(-0.60, 0.36, 0.06), left_elbow=(-0.6, 0.8, 0.1), right=(-0.58, -0.38, 0.06), right_elbow=(-0.6, -0.8, 0.1),
    left_foot=(0.24, 0.24, 0), left_toes=22, right_foot=(0.40, -0.20, 0), right_toes=-20, right_heel=-20,
)  # fmt: skip
FACE_DOWN = Pose(  # out before he reached the floor
    hips=(-0.12, 0.0, 0.085), hips_turn=6, hips_tilt=80, bend=5, twist=4, tip=3, chin=-24, look=52,
    left=(0.60, 0.36, 0.05), left_elbow=(-0.2, 0.9, 0.2), right=(0.02, -0.40, 0.05), right_elbow=(0.2, -0.9, 0.2),
    left_foot=(-0.84, 0.15, 0.02), left_toes=14, left_heel=78, right_foot=(-0.80, -0.20, 0.02), right_toes=-24, right_heel=74,
)  # fmt: skip
FLAT_OUT = Pose(  # on his back, one knee still up
    hips=(-0.10, 0, 0.10), hips_tilt=-84, bend=-3, chin=4, look=34, cock=6,
    left=(-0.50, 0.52, 0.06), left_elbow=(-0.3, 0.9, 0.1), right=(-0.30, -0.46, 0.06), right_elbow=(-0.3, -0.9, 0.1),
    left_foot=(0.72, 0.22, 0.03), left_toes=34, left_heel=-60, right_foot=(0.52, -0.20, 0.0), right_toes=-14,
)  # fmt: skip
ALL_FOURS = Pose(  # both knees and both gloves, looking for where he is
    hips=(-0.20, 0, 0.38), hips_tilt=28, bend=70, chin=-2, look=10,
    left=(0.42, 0.19, 0.06), left_elbow=(-0.5, 0.7, 0.2), right=(0.36, -0.20, 0.06), right_elbow=(-0.5, -0.7, 0.2),
    left_foot=(-0.52, 0.14, 0.03), left_toes=4, left_heel=70, right_foot=(-0.55, -0.15, 0.03), right_toes=-6, right_heel=70,
)  # fmt: skip
