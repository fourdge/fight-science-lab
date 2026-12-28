"""The frames we stopped the tape on, as small pictures hung in the air. One card for every line in the log.

First they hang all over the place, then they are sorted by what was read on them, then by when in the fight they were.
"""

from __future__ import annotations

import math

import bmesh
import bpy
import moves
import numpy as np
from arena import PAINT, WHITE, _box, _object
from exchange import LEFT, put
from mathutils import Vector
from moves import clip, go
from pose import mix
from scales import stand
from sky import Miniature

KINDS = ("high", "middle", "low", "unclear")
COLOUR = {"high": 6, "middle": 16, "low": 17, "unclear": 15}  # tens of a part number (ink.py)
SIDE = 0.30  # a card's width and height
SHOWS = (0.88, 1.86)  # how much of a man is on one, in metres up from the floor
ACROSS = SIDE * 1.05
# Four cards side by side in a pile, and how much of each shows above the one in front.
PILES, STEP = 4, 0.060
ROWS, RISE = 10, 0.205  # the same, once they are sorted into two walls ten rows high
SHELF = 0.14


def log_of(tape: dict) -> list[tuple[int, str]]:
    """(round, what was read) for every frame, in the order of the fight."""
    return [(r["round"], kind) for r in tape["rounds"] for kind in KINDS for _ in range(r[kind])]


def walls(log: list[tuple[int, str]], split: int) -> tuple[list[int], list[int]]:
    """The frames that could be read, before and after that round. Hands high first, so they fill from the bottom."""
    could = [i for i, (_, kind) in enumerate(log) if kind != "unclear"]
    could.sort(key=lambda i: KINDS.index(log[i][1]))
    return [i for i in could if log[i][0] < split], [i for i in could if log[i][0] >= split]


class Cards:
    def __init__(self, man, tape: dict, split: int, seed: int = 8):
        self.log, self.rng = log_of(tape), np.random.default_rng(seed)
        order = self.rng.permutation(len(self.log))
        first = next(k for k, i in enumerate(order) if self.log[i][1] == "high")
        order[[0, first]] = order[[first, 0]]  # the one we start on
        self.order = order
        self.walls = walls(self.log, split)
        pictures = self._pictures(man)
        plate = self._plate()
        self.men, self.plates = [], []
        for i, (_, kind) in enumerate(self.log):
            choice = pictures[kind]
            self.men.append(stand(choice[int(self.rng.integers(len(choice)))], 6, Vector()))
            self.plates.append(stand(plate, 15, Vector()))
            self.men[-1].pass_index = 60 + i % 10
        bm = bmesh.new()
        _box(bm, (0, 0.10, SHELF - 0.012), (6.6, 0.34, 0.024))
        self.shelf = _object("shelf", bm, 98, WHITE, 0.3)
        self.cloud, self.tilt = self._cloud()
        self.piles, self.wall = self._piles(), self._walls()
        self.late = self.rng.uniform(0, 1, len(self.log))

    # --- What is on them ------------------------------------------------------------------------

    def _pictures(self, man) -> dict[str, list]:
        """A few drawings of each reading. When it can't be told, he has his back to us or his head down."""
        m, half = moves, mix(moves.SHELL, moves.GUARD, 0.5)
        turned = LEFT - 24  # a little towards us
        kinds = {
            "high": [(m.COVER, turned), (m.GUARD, turned), (m.PARRY, turned - 14)],
            "middle": [(half, turned), (m.OPENED, turned), (mix(m.SHELL, m.COVER, 0.45), turned + 14)],
            "low": [(m.SHELL, turned), (m.SLIP, turned), (m.ROLL, turned - 10)],
            "unclear": [(m.GUARD, 205), (m.SHELL, 168), (m.HOLDING, 232), (m.DUCK, 190)],
        }  # fmt: skip
        small = Miniature(man, put(m.GUARD, 0, 0, turned), 4200)
        return {
            kind: [self._cut(small.page(put(p, 0, 0, f)), man) for p, f in some]
            for kind, some in kinds.items()
        }

    @staticmethod
    def _cut(mesh: bpy.types.Mesh, man) -> bpy.types.Mesh:
        """Head, shoulders and gloves, pressed almost flat, the size of a card."""
        co = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        top = co[co[:, 2] > 1.50]
        middle = float(top[:, 0].mean()) + 0.06
        small = SIDE / (SHOWS[1] - SHOWS[0])
        half = 0.47 * (SHOWS[1] - SHOWS[0])
        out = (
            (np.abs(co[:, 0] - middle) > half)
            | (co[:, 2] < SHOWS[0] + 0.02)
            | (co[:, 2] > SHOWS[1])
        )
        away = np.percentile(co[~out, 1], 98)
        flat = np.stack([(co[:, 0] - middle) * small, (np.minimum(co[:, 1], away) - away) * small * 0.42 - 0.008,
                         (co[:, 2] - sum(SHOWS) / 2) * small], 1)  # fmt: skip
        mesh.vertices.foreach_set("co", flat.astype(np.float32).ravel())
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v, gone in zip(bm.verts, out, strict=True) if gone], context="VERTS")  # fmt: skip
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        return mesh

    @staticmethod
    def _plate() -> bpy.types.Mesh:
        bm = bmesh.new()
        _box(bm, (0, 0, 0), (SIDE, 0.008, SIDE))
        obj = _object("plate", bm, 150, PAINT)
        mesh = obj.data
        bpy.data.objects.remove(obj)
        for face in mesh.polygons:
            face.use_smooth = False
        return mesh

    # --- Where they hang ------------------------------------------------------------------------

    def _cloud(self) -> tuple[np.ndarray, np.ndarray]:
        """All round the way the camera comes, and never across it."""
        spots = []
        while len(spots) < len(self.log):
            x, y, z = (
                self.rng.uniform(-4.4, 4.4),
                self.rng.uniform(-6.4, 3.4),
                self.rng.uniform(-0.3, 3.4),
            )
            clear = 0.62 if y < 0.3 else 0.34
            if math.hypot(x, z - 1.45) < clear:
                continue
            if any(math.dist((x, y, z), s) < 0.42 for s in spots):
                continue
            spots.append((x, y, z))
        where = np.zeros((len(spots), 3))
        where[self.order] = spots
        where[self.order[0]] = (0, 0, 1.45)
        tilt = self.rng.normal(0, 0.22, (len(spots), 3)) * (0.5, 0.3, 1.2)
        tilt[self.order[0]] = 0
        return where, tilt

    def pile_at(self, k: int) -> float:
        return (k - 1.5) * 1.62

    def _piles(self) -> np.ndarray:
        where = np.zeros((len(self.log), 3))
        for k, kind in enumerate(KINDS):
            mine = [i for i in self.order if self.log[i][1] == kind]
            for n, i in enumerate(mine):
                row = n // PILES
                where[i] = (self.pile_at(k) + (n % PILES - (PILES - 1) / 2) * ACROSS, 0.012 * row, SHELF + SIDE / 2 + STEP * row)  # fmt: skip
        return where

    def height(self, k: int) -> float:
        """The top of a pile."""
        count = sum(kind == KINDS[k] for _, kind in self.log)
        return SHELF + SIDE + STEP * (math.ceil(count / PILES) - 1)

    def _walls(self) -> np.ndarray:
        """Each wall is ten rows high however many cards it has, so that the same share comes to the same height."""
        where = np.full((len(self.log), 3), -50.0)
        for middle, mine in zip(self.middles(), self.walls, strict=True):
            for row in range(ROWS):
                start, stop = len(mine) * row // ROWS, len(mine) * (row + 1) // ROWS
                for n, i in enumerate(mine[start:stop]):
                    where[i] = (middle + (n - (stop - start - 1) / 2) * ACROSS, 0.012 * row, SHELF + SIDE / 2 + RISE * row)  # fmt: skip
        return where

    @staticmethod
    def level(share: float) -> float:
        """How high up a wall that share of its cards comes. Only the lowest row shows whole cards."""
        return SHELF + SIDE + RISE * (ROWS * share - 1)

    def middles(self) -> tuple[float, float]:
        early, late = (len(w) / ROWS * ACROSS for w in self.walls)
        gap = 0.75
        return -(late + gap) / 2, (early + gap) / 2

    # --- Moving them ----------------------------------------------------------------------------

    def show(self, t: float, *, sort: float, drop: float, again: float, fall: float) -> None:
        """`sort` is when they start to pile up, `drop` when the unreadable ones go, `again` when the rest are
        dealt out by round, and `fall` when there is nothing left to hold them up."""
        self.shelf.hide_render = t < sort - 0.2 or t > fall + 0.9
        self.shelf.location = (0, 0, -4.9 * max(0.0, t - fall) ** 2)
        for i, (_, kind) in enumerate(self.log):
            late = float(self.late[i])
            k = go(t, sort + 0.8 * late, sort + 0.8 * late + 1.15)
            drift = 0.03 * (1 - k)
            spot = self.cloud[i] * (1 - k) + self.piles[i] * k
            spot = spot + (0, 0, drift * math.sin(1.1 * t + 6 * late))
            tilt = self.tilt[i] * (1 - k)
            gone = None
            if kind == "unclear":
                gone = drop + 0.45 * late
            else:
                q = go(t, again + 0.5 * late, again + 0.5 * late + 0.95)
                spot = spot * (1 - q) + self.wall[i] * q + (0, -0.9 * math.sin(math.pi * q), 0)
                gone = fall + 0.40 * late
            since = max(0.0, t - gone)
            if since:
                spot = spot + (0, -0.5 * since, -4.9 * since**2)
                tilt = tilt + since * np.array((2.6, 1.4 * (late - 0.5), 1.1 * (late - 0.5)))
            read = clip((t - sort - 0.8 * late) / 0.5) > 0.5
            for obj in (self.men[i], self.plates[i]):
                obj.location, obj.rotation_euler = spot, tilt
                obj.hide_render = since > 1.2
            self.plates[i].pass_index = 10 * (COLOUR[kind] if read else 15) + i % 10

    def hide(self, away: bool) -> None:
        for obj in (*self.men, *self.plates, self.shelf):
            obj.hide_render = away
