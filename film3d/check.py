"""Measure what each shot of a scene claims, without filming it. Runs inside Blender, started by the tests.

Blender -b -P check.py -- <plan.json> <answers.json>
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import exchange
import fighter
import highlights
import moves
import numpy as np
import shoot
import team
from mathutils import Vector
from pose import Pose


def _forearms(man) -> dict[str, np.ndarray]:
    """Every point of skin on his two forearms where it is now, bent with his arms."""
    bpy = fighter.bpy
    body = bpy.data.objects[next(p for p in man.rig["parts"] if p.endswith("_body"))]
    now = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    turn = np.array(now.matrix_world)
    skin, out = fighter._coords(now.data) @ turn[:3, :3].T + turn[:3, 3], {}
    for side in (
        "LR"
    ):  # picked out on the resting body, or his chest would count when his hands are close to it
        back = np.array(man.rig.data.bones[f"hand.{side}"].matrix_local.inverted())
        at = fighter._coords(body.data) @ back[:3, :3].T + back[:3, 3]
        out[side] = skin[(np.abs(at[:, 1] + 0.05) < 0.07) & (np.hypot(at[:, 0], at[:, 2]) < 0.09)]
    return out


def _through_cuff(man, side: str, skin: np.ndarray) -> float:
    """How far his forearm sticks out through the cuff of his glove, in millimetres. Below 0, it is all inside."""
    cuff = fighter.bpy.data.objects[next(p for p in man.rig["parts"] if p.endswith(f"_cuff.{side}"))]  # fmt: skip
    back = np.array((man.rig.matrix_world @ man.rig.pose.bones[f"hand.{side}"].matrix).inverted())
    at, tape = skin @ back[:3, :3].T + back[:3, 3], fighter._coords(cuff.data)
    worst = -99.0
    for along in np.arange(-0.070, -0.015, 0.01):
        ring = at[np.abs(at[:, 1] - along) < 0.006]
        # The cuff is a straight oval tube: slide between its two ends to find it here.
        ends = [tape[np.abs(tape[:, 1] - y) < 0.004][:, [0, 2]] for y in (-0.072, 0.008)]
        k = (along + 0.072) / 0.080
        low, high = ((1 - k) * f(ends[0]) + k * f(ends[1]) for f in (lambda e: e.min(0), lambda e: e.max(0)))  # fmt: skip
        round_ = np.linalg.norm((ring[:, [0, 2]] - (low + high) / 2) / ((high - low) / 2), axis=1)
        worst = max(worst, 1000 * (round_.max() - 1) * (high - low).mean() / 2)
    return float(worst)


def gloves(man) -> dict:
    """Is each glove on the right way round, and where do his thumbs point: forward, in towards the other hand, and up?

    team.py measured the palm on the bare hand of the body. The glove was built apart from that, so the two can disagree.
    """
    out: dict = {"palm_agrees": {}, "thumb_agrees": {}, "thumbs": {}, "skin_through_cuff_mm": {}}
    for side in "LR":
        glove = next(p for p in man.rig["parts"] if p.endswith(f"_glove.{side}"))
        co = fighter._coords(fighter.bpy.data.objects[glove].data)
        # Past the wrist there is a hollow on the palm's side, where the fingers fold back. The thumb is what sticks out most.
        wrist, front = co[(co[:, 1] > 0.02) & (co[:, 1] < 0.04)], co[co[:, 1] > 0.09]
        hollow = {s: (front[:, 0] * s).max() - (wrist[:, 0] * s).max() for s in (1, -1)}
        palm = np.array((max(hollow, key=hollow.get), 0, 0))
        reach = {(a, s): (co[:, a] * s).max() for a in (0, 2) for s in (1, -1)}
        axis, sign = max(reach, key=reach.get)
        thumb = np.eye(3)[axis] * sign
        bone = np.array(man.rig.data.bones[f"hand.{side}"].matrix_local.to_3x3())
        _, _, bare_palm, bare_thumb = team._hand(man, side)
        out["palm_agrees"][side] = float(palm @ (bone.T @ bare_palm))
        out["thumb_agrees"][side] = float(thumb @ (bone.T @ bare_thumb))
    for name in ("GUARD", "SHELL", "COVER", "SLIP", "JAB", "STRAIGHT", "HOOK", "HOLDING"):
        man.apply(getattr(moves, name))
        shoot.stage.bpy.context.view_layer.update()
        skin = _forearms(man)
        for side, inwards in (("L", -1), ("R", 1)):
            turn = man.rig.pose.bones[f"hand.{side}"].matrix.to_3x3()
            thumb = (turn @ Vector((0, 0, 1))).normalized()
            out["thumbs"][f"{name}.{side}"] = [-thumb.y, inwards * thumb.x, thumb.z]
            out["skin_through_cuff_mm"][f"{name}.{side}"] = _through_cuff(man, side, skin[side])
    return out


def shoulders(man) -> dict[str, float]:
    """How far the shoulder behind each blow is in front of the other one, in centimetres."""
    blows = {"JAB": "L", "HOOK": "L", "STRAIGHT": "R", "BACK_HOOK": "R", "BODY": "R"}
    ahead = {}
    for name, side in blows.items():
        spots = man.apply(getattr(moves, name))
        own, other = spots[f"shoulder.{side}"], spots[f"shoulder.{'LR'.replace(side, '')}"]
        ahead[name] = 100 * (other.y - own.y)
    return ahead


def arms(man) -> dict[str, dict[str, float]]:
    """For every pose in the film, does an arm go through his own body, a glove through his own face, or an elbow fold flat?"""
    poses = {f"LOADED.{k}": p for k, p in moves.LOADED.items()}
    for module in (
        moves,
        highlights,
    ):  # a name that starts with _ is only what other poses are made from
        poses |= {
            n: p for n, p in vars(module).items() if isinstance(p, Pose) and not n.startswith("_")
        }
    seen = {}
    for name, pose in poses.items():
        man.apply(pose)
        for side in "LR":
            socket, elbow, wrist = (
                man.placed[f"{b}.{side}"].translation for b in ("upper_arm", "forearm", "hand")
            )
            fist = wrist + (wrist - elbow).normalized() * 0.10
            along = [elbow.lerp(wrist, k / 4) for k in range(5)]
            seen[f"{name}.{side}"] = {
                "off_chest_cm": 100 * min(man._off_his_body(p, man.placed)[0] for p in along),
                "off_face_cm": 100 * man._off_his_head(fist, man.placed)[0],
                "bend": math.degrees((socket - elbow).angle(wrist - elbow)),
            }
    return seen


def main() -> None:
    plan_file, out = sys.argv[sys.argv.index("--") + 1 :]
    plan = json.loads(Path(plan_file).read_text())
    # Every shot gets the same men, built once.
    everyone = shoot.World(plan, 0.1, ropes="", crowd=False, men=" ".join(plan["men"]))
    everyone.bare = True
    everyone.men |= {f"{slot}2": joints for slot, joints in everyone.men.items()}
    shoot.World = lambda *_, **__: everyone
    hair = {
        slot: any("hair" in p for p in m.rig["parts"])
        for slot, m in everyone.men.items()
        if slot in plan["men"]
    }
    answers = {"hair": hair, "gloves": gloves(everyone.men["a"])}
    answers["shoulders"] = shoulders(everyone.men["a"])
    answers["arms"] = {s: arms(everyone.men[s]) for s in plan["men"]}
    answers["drawn_at"] = [exchange.drawn_at(k / 30, [1.013, 1.55]) for k in range(60)]
    done: dict = {}  # several shots can be one take
    for name, make in shoot.shots(plan["scene"]["scene_id"]).items():
        if make not in done:
            done[make] = make(plan, 0.1).proof()
        answers[name] = done[make]
    Path(out).write_text(json.dumps(answers))


if __name__ == "__main__":
    main()
