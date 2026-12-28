"""Body shots, and what a blow does: where a glove meets skin, how a man folds round it, how the camera shakes."""

from __future__ import annotations

import math
from dataclasses import replace

import bpy
import moves
from exchange import Exchange
from mathutils import Vector
from moves import Key
from pose import land

BELT = (
    1.045  # how high the waistband comes on the model, in metres. A body shot has to land above it
)
FOLDED = replace(  # the wind goes out of him, and his elbow comes down too late
    moves.COVER, hips=(-0.10, 0, 0.735), bend=31, tip=-7, chin=4, left=(0.33, 0.13, 1.16), right=(0.22, -0.18, 0.98),
)  # fmt: skip
HURT = replace(  # the same, from close up: he folds over the place it hit
    FOLDED, hips=(-0.15, 0, 0.70), bend=40, tip=-9, chin=20, left=(0.33, 0.12, 1.02), right=(0.20, -0.20, 0.86),
)  # fmt: skip
OPEN_RIBS = replace(  # both hands up by his eyes, which leaves everything under them
    moves.COVER, hips=(-0.03, 0, 0.79), bend=10, chin=14, left=(0.30, 0.09, 1.44), right=(0.24, -0.10, 1.47),
    left_elbow=(0.3, 0.7, -0.7), right_elbow=(0.3, -0.9, -0.5),
)  # fmt: skip
SPENT = replace(  # still there, but slower every time
    moves.COVER, hips=(-0.06, 0, 0.735), bend=25, chin=20, tip=4, left=(0.31, 0.10, 1.22), right=(0.26, -0.10, 1.26),
)  # fmt: skip


def body_of(man) -> bpy.types.Object:
    return bpy.data.objects[next(p for p in man.rig["parts"] if p.endswith("_body"))]


def on_skin(man, spot: Vector) -> tuple[Vector, float]:
    """The nearest point of his skin to that spot, and how far off it is."""
    bpy.context.view_layer.update()
    skin = body_of(man).evaluated_get(bpy.context.evaluated_depsgraph_get())
    into = skin.matrix_world.inverted()
    _, at, _, _ = skin.closest_point_on_mesh(into @ spot)
    at = skin.matrix_world @ at
    return at, (at - spot).length


def digs(
    x: Exchange,
    t: float,
    a_at: float,
    b_at: float,
    sinks: float = 0.0,
    y: float = 0.03,
    load: float = 0.30,
    glove: str = "L",
) -> Vector:
    """The back hand, under his elbow and into his ribs. Returns where. `sinks` is how long it stays in there.

    A southpaw's back hand is his left, and it goes to the other man's right side.
    """
    him, other = x.w.men[x.men["a"]], x.w.men[x.men["b"]]
    x.key("b", t - 0.12, OPEN_RIBS, b_at)
    x.key("b", t, OPEN_RIBS, b_at)
    spots = other.apply(x.keys["b"][-1].pose)
    turn = x.w.scale(x.men["b"])
    c, s = math.cos(math.radians(x.turn)), math.sin(math.radians(x.turn))
    side = 0.20 if glove == "L" else -0.20
    in_front = Vector((0.20 * c + side * s, 0.20 * s - side * c, -0.22))
    guess = spots["chest"] + turn * in_front
    ribs, _ = on_skin(other, guess)
    x.key("a", t - load, moves.LOADED["body"], a_at + 0.10, y)
    blow = land(him, x._place("a", moves.BODY, a_at, y), "left" if glove == "L" else "right", ribs)
    held = replace(blow, bend=blow.bend + 2)  # he leans on it
    x.keys["a"].append(Key(t, blow, "snap"))
    x.blows.append((t, "a", glove))
    if not sinks:
        x.key("b", t + 0.13, FOLDED, b_at - 0.07, 0.0, "settle")
        x.keys["a"].append(Key(t + 0.18, held))
        return ribs
    # He bends round the glove before he can do anything about it.
    x.key("b", t + 0.6 * sinks, moves.mix(OPEN_RIBS, HURT, 0.35), b_at - 0.03)
    x.keys["a"].append(Key(t + sinks, held))
    x.key("b", t + sinks + 0.22, HURT, b_at - 0.16, 0.0, "settle")
    x.key("b", t + sinks + 0.75, HURT, b_at - 0.20)
    x.key("a", t + sinks + 0.30, moves.GUARD, a_at + 0.16, y, "settle")
    return ribs


def shaken(t: float, hits: list[float], much: float) -> Vector:
    """The camera feels it too, and settles."""
    out = Vector()
    for hit in hits:
        age = t - hit
        if 0 <= age < 0.9:
            k = much * math.exp(-6.5 * age)
            out += Vector((k * math.cos(43 * age), 0, 0.7 * k * math.sin(52 * age)))
    return out
