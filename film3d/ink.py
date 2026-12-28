"""Turn Blender's raw picture (stage.py) into graphite, ink and watercolour on paper.

Runs in Blender's own Python, which can read EXR files. The hatching lives on the man, not on the screen, so it
moves with him. Paper stays still. Only the wobble of the outlines changes, a few times a second, like redrawn cels.
"""

from __future__ import annotations

import functools

import numpy as np

SKIN, HAIR, LEATHER_WHITE, PAINT = 0.0, 0.25, 0.5, 1.0

# paper: what we drew. record: what really happened, no colour. carbon: what the model says, chalk on black.
SURFACES = {
    "paper": {"bg": (242, 236, 225), "ink": (38, 35, 33), "skin": (247, 242, 233)},
    "record": {"bg": (242, 236, 225), "ink": (38, 35, 33), "skin": (247, 242, 233)},
    "carbon": {"bg": (17, 19, 21), "ink": (236, 231, 221), "skin": (44, 48, 54)},
}
# Colour by the tens of a part number: 2 is slot A, 6 is slot B, 9 is anyone else, 10 is anyone else who boxes southpaw.
# 11 is nobody: the gold of a thing both men want. 12 and 13 are the men in the corner, 14 and 15 a referee.
# 16 and 17 are the two paler blues of a count of slot B's hands: 6 is high, 16 in between, 17 low.
PIGMENT = {
    "paper": {
        2: (192, 84, 58),
        6: (78, 108, 134),
        9: (128, 124, 116),
        10: (62, 57, 52),
        11: (214, 170, 78),
        12: (150, 156, 158),
        13: (172, 164, 150),
        14: (96, 92, 86),
        15: (206, 212, 212),
        16: (140, 160, 176),
        17: (196, 206, 212),
    },
    "record": {
        2: (120, 112, 102),
        6: (92, 98, 106),
        9: (172, 167, 158),
        10: (62, 57, 52),
        11: (190, 180, 150),
        12: (158, 154, 146),
        13: (176, 171, 160),
        14: (92, 86, 78),
        15: (206, 209, 208),
        16: (178, 184, 190),
        17: (214, 215, 212),
    },
    "carbon": {
        2: (232, 107, 56),
        6: (92, 169, 204),
        9: (150, 146, 138),
        10: (214, 208, 196),
        11: (250, 230, 190),
        12: (96, 102, 108),
        13: (112, 108, 100),
        14: (90, 88, 84),
        15: (206, 202, 192),
        16: (74, 118, 140),
        17: (52, 78, 92),
    },
}
SCENERY = 4  # tens of the ring and the crowd (arena.py)
CROWD, PAD_A, PAD_B, LAMP = 40, 43, 44, 47
AIR = 5.0  # `kind` of anything that floats: drops, and the brush strokes a moving glove leaves
TRAIL = {1: 2, 2: 6, 3: 9, 4: 11}  # which stroke is whose colour. 0 is a drop
LAMPLIGHT = (
    np.array((250, 230, 190), np.float32) / 255
)  # warmer than chalk, so a light never looks like a line
HAZE = (
    25.0,
    62.0,
)  # metres away: where men on paper start to fade, and where they have almost gone
KEY = np.array(
    (-0.50, 0.60, 0.62), np.float32
)  # the artist's lamp: over the viewer's left shoulder, wherever they stand


# --- Small tools ------------------------------------------------------------------------------------


def step(a: float, b: float, x: np.ndarray) -> np.ndarray:
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def blur(x: np.ndarray, radius: float) -> np.ndarray:
    """Three box blurs: close to a Gaussian, and quick. Where there is nothing near, there is nothing to do."""
    r = max(1, round(radius))
    if x.ndim == 2 and x.size > 1e5:
        rows, cols = np.flatnonzero(x.any(axis=1)), np.flatnonzero(x.any(axis=0))
        if not len(rows):
            return np.zeros(x.shape, np.float32)
        near = 3 * r + 3
        box = tuple(slice(max(0, at[0] - near), at[-1] + near + 1) for at in (rows, cols))
        if x[box].size < 0.8 * x.size:
            out = np.zeros(x.shape, np.float32)
            out[box] = _boxes(x[box], r)
            return out
    return _boxes(x, r)


def _boxes(x: np.ndarray, r: int) -> np.ndarray:
    for axis in (0, 1):
        for _ in range(3):
            pad = [(0, 0)] * x.ndim
            pad[axis] = (r + 1, r)
            c = np.cumsum(
                np.pad(x, pad, mode="edge"),
                axis=axis,
                dtype=np.float32 if x.size < 1e5 else np.float64,
            )
            wide = 2 * r + 1
            x = (c[wide:] - c[:-wide] if axis == 0 else c[:, wide:] - c[:, :-wide]) / wide
    return x.astype(np.float32)


@functools.lru_cache(maxsize=20)
def noise(shape: tuple[int, int], cell: float, seed: int) -> np.ndarray:
    """Smooth value noise from -1 to 1; `cell` is the size of a blob in pixels."""
    rng = np.random.default_rng(seed)
    h, w = shape
    grid = rng.uniform(-1, 1, (int(h / cell) + 3, int(w / cell) + 3)).astype(np.float32)
    y, x = np.arange(h, dtype=np.float32) / cell, np.arange(w, dtype=np.float32) / cell
    iy, ix = y.astype(int), x.astype(int)
    fy, fx = (step(0, 1, y - iy)[:, None], step(0, 1, x - ix)[None])
    top = grid[iy][:, ix] * (1 - fx) + grid[iy][:, ix + 1] * fx
    low = grid[iy + 1][:, ix] * (1 - fx) + grid[iy + 1][:, ix + 1] * fx
    out = top * (1 - fy) + low * fy
    out.flags.writeable = False  # most frames ask for the same noise again, and share this one
    return out


def shift(x: np.ndarray, dx: np.ndarray, dy: np.ndarray) -> np.ndarray:
    """Read `x` from slightly elsewhere: what makes a line look drawn by hand."""
    h, w = x.shape[:2]
    rows, cols = np.mgrid[0:h, 0:w].astype(np.float32)
    y, x_ = np.clip(rows + dy, 0, h - 1.001), np.clip(cols + dx, 0, w - 1.001)
    iy, ix = y.astype(int), x_.astype(int)
    fy, fx = y - iy, x_ - ix
    top = x[iy, ix] * (1 - fx) + x[iy, ix + 1] * fx
    return top * (1 - fy) + (x[iy + 1, ix] * (1 - fx) + x[iy + 1, ix + 1] * fx) * fy


def hash1(n: np.ndarray) -> np.ndarray:
    v = np.sin(n * 127.1 + 11.7) * 43758.5453
    return (v - np.floor(v)).astype(np.float32)


# --- Paper ------------------------------------------------------------------------------------------


def paper(
    shape: tuple[int, int], surface: str = "paper", seed: int = 3
) -> tuple[np.ndarray, np.ndarray]:
    """The sheet, and its tooth: where graphite catches first."""
    rng = np.random.default_rng(seed)
    fine = blur(rng.normal(size=shape).astype(np.float32), 1)
    fine /= fine.std()
    fibre = noise(shape, 5, seed + 1) * 0.5 + noise(shape, 17, seed + 2) * 0.5
    tooth = 0.72 * fine / 3 + 0.5 * fibre
    h, w = shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    corner = np.hypot((x / w - 0.5) * 1.05, (y / h - 0.5) * 1.05)
    age = noise(shape, 260, seed + 3) * 0.008 - 0.075 * step(0.42, 0.78, corner)
    base = np.array(SURFACES[surface]["bg"], np.float32) / 255
    sheet = base[None, None] * (1 + 0.012 * tooth + age)[..., None]
    if surface != "carbon":
        sheet[..., 2] *= 1 + 0.6 * age  # old paper yellows at the edge
    return sheet, tooth


# --- Strokes ----------------------------------------------------------------------------------------


def strokes(
    rest: np.ndarray,
    slope: np.ndarray,
    normal: tuple,
    along: tuple,
    gap: float,
    seed: float,
    width: np.ndarray,
    on: np.ndarray | None = None,
) -> np.ndarray:
    """Pencil lines cut across the form by parallel planes, evenly spaced on screen whatever the distance.

    With `on`, only those pixels are drawn, and the rest stay 0.
    """
    if on is not None:
        out = np.zeros(rest.shape[:2], np.float32)
        wide = width[on] if np.ndim(width) else width
        out[on] = strokes(rest[on], slope[on], normal, along, gap, seed, wide)
        return out
    n, a = np.array(normal, np.float32), np.array(along, np.float32)
    n, a = n / np.linalg.norm(n), a / np.linalg.norm(a)
    where = rest @ n
    where = where + 0.0045 * np.sin(rest @ a * 23 + seed) + 0.002 * np.sin(rest @ a * 61 + 2 * seed)
    rate = np.sqrt(np.sum((slope @ n) ** 2, axis=-1)) + 1e-6
    level = np.log2(1 / (rate * gap))
    low = np.floor(level)
    part = level - low
    out = np.zeros_like(where)
    for k, share in ((0, 1 - step(0.35, 0.65, part)), (1, step(0.35, 0.65, part))):
        freq = np.exp2(low + k)
        u = where * freq
        line = np.floor(u)
        toss = hash1(line + seed * 13 + (low + k) * 7)
        run = (rest @ a) * freq * 0.085 + toss * 9  # each line stops and starts somewhere else
        cut = run - np.floor(run)
        ends = step(0.0, 0.16, cut) * (1 - step(0.80, 1.0, cut))
        middle = np.abs(u - line - 0.5 - 0.16 * (toss - 0.5))
        fat = width * (0.75 + 0.5 * toss)
        out += share * ends * (1 - step(fat * 0.55, fat * 1.25, middle)) * (0.72 + 0.28 * toss)
    return np.clip(out, 0, 1)


def slopes(rest: np.ndarray, part: np.ndarray, limit: np.ndarray | float = 0.03) -> np.ndarray:
    """How fast the resting position changes from pixel to pixel: an (h, w, 2, 3) array, calm at the borders.

    A change of more than `limit` is a border, not a slope.
    """
    gy = np.zeros_like(rest)
    gx = np.zeros_like(rest)
    gy[1:-1] = (rest[2:] - rest[:-2]) / 2
    gx[:, 1:-1] = (rest[:, 2:] - rest[:, :-2]) / 2
    out = np.stack([gx, gy], axis=2)
    wild = np.abs(out).max(axis=(2, 3)) > limit
    out[wild] = 0.0025
    return out


def _pairs():
    """Every pixel and its neighbour, across and then down."""
    yield (slice(0, -1), slice(None)), (slice(1, None), slice(None))
    yield (slice(None), slice(0, -1)), (slice(None), slice(1, None))


def outlines(
    depth: np.ndarray, facing: np.ndarray, part: np.ndarray, solid: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """(the outside of each man, the edges and folds inside him), both 0 to 1."""

    def jump(x: np.ndarray) -> np.ndarray:
        d = np.zeros(x.shape[:2], np.float32)
        for axis in (0, 1):
            diff = np.abs(np.diff(x, axis=axis))
            diff = diff if diff.ndim == 2 else np.sqrt((diff**2).sum(-1))
            sl = [slice(None)] * 2
            sl[axis] = slice(0, -1)
            d[tuple(sl)] = np.maximum(d[tuple(sl)], diff)
            sl[axis] = slice(1, None)
            d[tuple(sl)] = np.maximum(d[tuple(sl)], diff)
        return d

    man = np.where(solid > 0.5, np.floor(part / 10 + 0.001), 0)
    # The heavy line belongs to whoever is in front. A rope across a man's chest doesn't earn one.
    outer = np.zeros(man.shape, np.float32)
    for a, b in _pairs():
        edge = (man[a] != man[b]) & (np.where(depth[a] < depth[b], man[a], man[b]) > 0)
        outer[a] = np.maximum(outer[a], edge)
        outer[b] = np.maximum(outer[b], edge)
    near = np.where(solid > 0.5, depth, 50.0)
    step_ = jump(near) / near
    # Where one surface passes in front of another, however small the step: an ear, a glove on a chest. A slope isn't one.
    kink = np.zeros_like(near)
    kink[1:-1] = np.abs(near[2:] - 2 * near[1:-1] + near[:-2])
    kink[:, 1:-1] = np.maximum(
        kink[:, 1:-1], np.abs(near[:, 2:] - 2 * near[:, 1:-1] + near[:, :-2])
    )
    behind = (0.55 * step(0.0011, 0.0030, kink / near) + 0.45 * step(0.004, 0.020, kink / near)) * (
        solid > 0.5
    )
    piece = step(0.3, 0.8, jump(part)) * (solid > 0.5)
    crease = step(0.34, 0.75, jump(facing)) * (solid > 0.5)
    inside = blur((solid > 0.5).astype(np.float32), 1) > 0.98
    return np.maximum(outer, step(0.05, 0.12, step_) * inside), np.maximum(
        np.maximum(behind, piece * 0.75), crease * 0.7
    )


# --- The drawing ------------------------------------------------------------------------------------


def lift_air(raw: dict[str, np.ndarray]) -> tuple[dict[str, np.ndarray], np.ndarray, np.ndarray]:
    """Take what floats off the picture and fill in what it hid, so it can be painted over the top.

    Returns the picture without it, how much of each pixel it covers, and which thing it is.
    """
    amount = np.clip((raw["ink"][..., 0] - 1.02 * raw["solid"]) / (AIR - 1.02), 0, 1)
    if amount.max() < 0.02:
        return raw, np.zeros_like(amount), np.zeros_like(amount)
    which = np.where(amount > 0.12, raw["ink"][..., 1] / np.maximum(amount, 0.12) / 10, 0)
    h, w = amount.shape
    gone = amount > 0.004
    gone[1:] |= gone[:-1].copy()
    gone[:-1] |= gone[1:].copy()
    gone[:, 1:] |= gone[:, :-1].copy()
    gone[:, :-1] |= gone[:, 1:].copy()
    rows, cols = np.mgrid[0:h, 0:w]
    best, take_r, take_c = np.full((h, w), 1e9), rows.copy(), cols.copy()
    for axis, at in ((0, rows), (1, cols)):
        before = np.maximum.accumulate(np.where(gone, -(10**6), at), axis=axis)
        after = np.flip(
            np.minimum.accumulate(np.flip(np.where(gone, 10**6, at), axis), axis=axis), axis
        )
        for found in (before, after):
            far = np.abs(found - at)
            nearer = gone & (far < best) & (found >= 0) & (found < 10**6)
            best[nearer] = far[nearer]
            take_r[nearer] = found[nearer] if axis == 0 else rows[nearer]
            take_c[nearer] = found[nearer] if axis == 1 else cols[nearer]
    return {name: layer[take_r, take_c] for name, layer in raw.items()}, amount, np.round(which)


def settle(part: np.ndarray, depth: np.ndarray) -> np.ndarray:
    """Give every half-and-half pixel on an edge to one of the two things that meet there."""
    whole = np.abs(part - np.round(part)) < 0.02
    out, best = part.copy(), np.full(part.shape, np.inf, np.float32)
    for down, across in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        there, near, far = (np.roll(x, (down, across), (0, 1)) for x in (whole, part, depth))
        miss = np.where(~whole & there, np.abs(far - depth), np.inf)
        out, best = np.where(miss < best, near, out), np.minimum(best, miss)
    return np.where(np.abs(out - np.round(out)) < 0.3, np.round(out), out)


def scenery_lines(
    part: np.ndarray, depth: np.ndarray, there: np.ndarray, anyone: np.ndarray, weight: np.ndarray
) -> np.ndarray:
    """Every edge of the ring and the crowd, 0 to 1. Only where the scenery is the nearer thing."""
    out = np.zeros(part.shape, np.float32)
    far = np.where(anyone > 0.5, depth, 60.0)
    for a, b in _pairs():
        first = far[a] < far[b]
        mine = np.where(first, there[a] * weight[a], there[b] * weight[b])
        gap = np.abs(far[a] - far[b]) / np.minimum(far[a], far[b])
        edge = np.maximum(step(0.018, 0.045, gap), (np.abs(part[a] - part[b]) > 0.5) * 1.0) * mine
        out[a] = np.maximum(out[a], edge * first)
        out[b] = np.maximum(out[b], edge * ~first)
    return out


def draw(
    raw: dict[str, np.ndarray],
    *,
    surface: str = "paper",
    beat: int = 0,
    sheet=None,
    scale: float = 1.0,
) -> np.ndarray:
    """An RGB picture, 0 to 1. `beat` changes when the outlines should be redrawn."""
    pal = SURFACES[surface]
    black = surface == "carbon"
    raw, air, thing = lift_air(raw)
    solid_all = raw["solid"]
    shape = solid_all.shape
    cover = np.maximum(solid_all, 1e-4)
    lit = np.clip(raw["light"] / cover, 0, 1.4)
    rest = raw["rest"] / cover[..., None]
    kind, dark, band = (raw["ink"][..., i] / cover for i in range(3))
    depth = raw["depth"]
    part = settle(raw["part"] / cover, depth)
    page, tooth = sheet if sheet is not None else paper(shape, surface)
    out = page.astype(np.float32)
    line_colour = np.array(pal["ink"], np.float32) / 255  # graphite on paper, chalk on black

    floor = (kind < -0.5) & (solid_all > 0.5)
    ours = np.where(floor, 0, solid_all) * (part > 9.5)
    prop = np.abs(np.floor(part / 10 + 0.001) - SCENERY) < 0.5
    there = np.where(prop, ours, 0).astype(np.float32)
    solid = np.where(prop, 0, ours).astype(np.float32)
    lamps = there * (
        np.abs(part - LAMP) < 0.5
    )  # anything that shines: lamps, glass, a ring far off in the dark
    there = there - lamps
    # Far away, one pixel covers a lot of canvas.
    slope = slopes(rest, part, np.where(floor, 0.03 * (1 + 7 * step(14.0, 24.0, depth)), 0.03))
    # A crowd of men stretching into the distance pales into the paper, as hills do.
    far_off = np.zeros(shape, np.float32) if black else step(*HAZE, depth) * solid

    def rub(amount: np.ndarray, colour=line_colour) -> None:
        """Lay graphite or chalk down. It catches on the paper's tooth, so pale marks break up."""
        on = amount > 0
        amount = amount[on]
        a = np.clip(amount * (1 + 0.55 * tooth[on] * (1 - np.clip(amount, 0, 1))), 0, 0.97)
        a = a.astype(np.float32)[..., None]
        out[on] = out[on] * (1 - a) + colour * a

    def stained(number: int) -> np.ndarray:
        return np.array(PIGMENT[surface][number], np.float32) / 255

    def wobble(seed: int, reach: float) -> list[np.ndarray]:
        """The unsteadiness of a hand."""
        return [
            noise(shape, 34 * scale, seed + k) * reach * scale
            + noise(shape, 13 * scale, seed + k + 1) * 0.35 * scale
            for k in (0, 2)
        ]

    # Shadow, as an artist sees it: softened, and deeper where the form turns away.
    lamp = np.clip(raw["facing"] @ (KEY / np.linalg.norm(KEY)), 0, 1)
    shade = np.clip(
        0.36 * (1 - np.clip(lit / 0.80, 0, 1)) + 0.80 * (1 - np.clip(lamp / 0.62, 0, 1)), 0, 1
    )
    soft = blur(np.where(solid > 0.5, shade, 0), 2 * scale) / np.maximum(
        blur(solid, 2 * scale), 1e-3
    )
    turn = 1 - np.clip(np.abs(raw["facing"][..., 2]), 0, 1)
    tone = np.clip(0.90 * soft + 0.22 * turn**2.2, 0, 1)

    # --- The canvas they stand on ---
    if floor.any():
        cast = blur(np.where(floor, np.clip(1 - lit / 0.93, 0, 1), 0), 3 * scale)
        level = strokes(
            rest, slope, (0.12, 1, 0), (1, 0.1, 0), 6.5 * scale, 4.0, 0.16 + 0.22 * cast, floor
        )
        if black:
            # A pool of light on the canvas, chalked in, and shadows left black.
            pool = np.exp(-((np.hypot(rest[..., 0], rest[..., 1]) / 2.9) ** 2)) * floor
            rub(pool * (1 - step(0.10, 0.6, cast)) * (0.085 + 0.15 * level))
            # Seen from far above, the whole canvas shines like the other rings in the sky.
            far = step(9.0, 27.0, depth) * floor * (0.30 + 0.70 * pool)
            if far.max() > 0.01:
                out[:] = out + (LAMPLIGHT - out) * (0.80 * far)[..., None]
                _bloom(out, 0.80 * far, LAMPLIGHT, scale)
        else:
            rub(np.where(floor, step(0.16, 0.62, cast) * (0.12 + 0.40 * level), 0))
        # Marks painted on the canvas: whose colour, and how strongly.
        for number, colour in TRAIL.items():
            wash = np.where(floor & (np.abs(dark - number) < 0.3), band, 0)
            if wash.max() > 0.01:
                wet = np.clip(0.78 + 0.35 * tooth + 0.25 * noise(shape, 38 * scale, 55), 0.1, 1)
                a = (blur(wash, 1) * wet)[..., None]
                out[:] = (
                    out * (1 - a) + (0.75 * stained(colour) if black else out * stained(colour)) * a
                )
        # Print on a page. Its number is below 0, so that a thin line never blends into somebody's colour.
        type_ = np.where(floor & (dark < -0.02), band, 0)
        if type_.max() > 0.01:
            rub(np.clip(type_, 0, 0.95))

    # --- The ring and the crowd ---
    if there.any():
        people = there * (np.abs(part - CROWD) < 0.5)
        fade = 1 - 0.86 * step(5.5, 17.0, depth)  # further away, fainter, until they are only paper
        if black:
            fade = fade - 0.14 * step(17.0, 30.0, depth)
        flat = np.array(pal["bg"], np.float32) / 255 * (1.25 if black else 1.0)
        a = (there * 0.92)[..., None]
        out[:] = out * (1 - a) + flat * (1 + 0.012 * tooth[..., None]) * a
        dim = np.where(there > 0.5, shade, 0)
        if black:
            rub(people * fade * (0.05 + 0.10 * (1 - dim)))
            rub((there - people) * (0.10 + 0.34 * (1 - dim)))
        else:
            scrawl = strokes(
                rest,
                slope,
                (0.4, 0.3, 1.0),
                (1, 0.2, -0.4),
                6.4 * scale,
                6.0,
                np.float32(0.26),
                there > 0,
            )
            rub(people * fade * (0.05 + 0.20 * dark + 0.26 * dim * scrawl + 0.26 * dark * scrawl))
            rub((there - people) * (0.10 * dim + 0.24 * step(0.35, 0.8, dim) * scrawl))
        for number, colour in ((PAD_A, 2), (PAD_B, 6)):
            a = (blur(there * (np.abs(part - number) < 0.5), 1) * 0.8)[..., None]
            if a.max() > 0.01:
                out[:] = out * (1 - a) + stained(colour) * (0.55 if black else 1.0) * a
        dx, dy = wobble(701 + 1009 * beat, 1.0)
        press = fade * (0.62 - 0.22 * people) * (0.62 if black else 1.0)
        edge = blur(shift(scenery_lines(part, depth, there, solid_all, press), dx, dy), 1)
        rub(np.clip(edge * 1.3, 0, 0.9))
        # A breath of clean paper round the men, as a careful artist leaves.
        halo = (
            np.clip(blur(solid, 5 * scale) * 1.6, 0, 1)
            * (1 - solid)
            * step(5.0, 7.0, np.where(people > 0.5, depth, 0))
        )
        a = 0.75 * halo[..., None]
        out[:] = out * (1 - a) + page * a

    # --- What shines ---
    if lamps.max() > 0.01:
        for number, colour in ((0, None), *TRAIL.items()):
            mine = lamps * (np.abs(band - number) < 0.5)
            if mine.max() < 0.01:
                continue
            tint = LAMPLIGHT if colour is None else stained(colour)
            shine = mine * np.clip(dark, 0, 1) * np.exp(-np.minimum(depth, 900) / 125)
            a = (np.clip(shine * (1 + 0.35 * tooth), 0, 0.97))[..., None]
            out[:] = out * (1 - a) + tint * a
            if black:
                _bloom(out, shine, tint, scale)

    # --- The men ---
    form = np.where(solid > 0.5, 1 - shade, 0.7)
    hollow = np.clip((blur(form, 13 * scale) - blur(form, 3 * scale)) * 3.2, 0, 1) * solid
    # Dark where the surface folds inwards, a clean edge of light where it swells.
    nx, ny = (blur(np.where(solid > 0.5, raw["facing"][..., i], 0), 1.6 * scale) for i in (0, 1))
    bend = np.zeros(shape, np.float32)
    bend[:, 1:-1] += (nx[:, 2:] - nx[:, :-2]) / 2
    bend[1:-1] -= (ny[2:] - ny[:-2]) / 2
    fold = (
        np.clip(-bend * 24 / scale - 0.08, 0, 1) * step(0.35, 0.75, raw["facing"][..., 2]) * solid
    )

    bare = (np.abs(kind - SKIN) < 0.12) | (np.abs(kind - LEATHER_WHITE) < 0.12)
    skin = np.array(pal["skin"], np.float32) / 255
    lift = (solid if black else solid * bare * 0.75)[..., None]
    out[:] = out * (1 - lift) + skin * (1 + 0.010 * tooth[..., None]) * lift
    hair = (np.abs(kind - HAIR) < 0.1) & (dark > 0.5)  # not the soft edge between skin and boot
    flesh = np.where(hair, 0, solid)
    painted = np.clip((kind - 0.70) / 0.1, 0, 1) * solid
    tone2 = np.clip(tone + 0.42 * hollow, 0, 1)
    glow = 1 - tone2  # on black, the chalk goes where the light is

    if black:
        rub(solid * bare * (0.05 + 0.50 * glow**1.5))
        out[:] *= (1 - 0.72 * blur(fold, 1) * bare)[..., None]
    else:
        rub(solid * bare * (0.31 * step(0.16, 1.0, tone) + 0.24 * hollow))
        rub(blur(fold, 1) * bare * 0.62)
        _guides(rub, rest, kind, solid, scale)

    for number in PIGMENT[surface]:
        mine = painted * (np.abs(np.floor(part / 10 + 0.001) - number) < 0.5)
        if mine.max() < 0.5:
            continue
        a = blur(mine, 1)[..., None] * 0.97
        glint = step(0.93, 0.995, lamp) * (1 - dark)
        bloom = noise(shape, 46 * scale, 31) * 0.5 + noise(shape, 15 * scale, 37) * 0.3
        if black:
            strength = np.clip(0.20 + 0.80 * glow + 0.10 * bloom - 0.25 * dark, 0.08, 1.05)[
                ..., None
            ]
            out[:] = (
                out * (1 - a)
                + np.clip(stained(number) * strength + 0.22 * glint[..., None], 0, 1) * a
            )
        else:
            # Watercolour: thin where the light falls, pooled in the shade and along its own edge.
            pool = np.clip((1 - blur(mine, 5 * scale)) * 2.0, 0, 1) * mine
            thick = 0.52 + 0.62 * tone + 0.32 * pool + 0.24 * bloom + 0.06 * tooth + 0.45 * dark
            thick = np.clip(thick * (1 - 0.65 * glint), 0.12, 2.2)
            out[:] = out * (1 - a) + out * np.power(stained(number), thick[..., None]) * a

    # Hatching. On paper each layer waits for a deeper shade, and crosses the last. On black it follows the light.
    layers = (
        (0.26, (0.55, 0.25, 1.0), (1, 0.2, -0.5), 7.6, 1.0, 0.32),
        (0.54, (-0.75, 0.3, 0.8), (1, -0.2, 0.9), 7.2, 5.0, 0.32),
        (0.76, (0.15, 0.9, 0.55), (1, 0.4, -0.5), 6.2, 9.0, 0.38),
    )
    by = glow if black else tone2
    for need, normal, along, gap, seed, press in layers[:2] if black else layers:
        here = (
            step(need, need + 0.26, by)
            * press
            * (np.where(painted > 0.5, 0.40, 1.15) if black else 1.0)
        )
        here = flesh * here
        fat = 0.17 + 0.15 * step(need, 1, by)
        rub(here * strokes(rest, slope, normal, along, gap * scale, seed, fat, here > 0))
    if (band * solid > 0.3).any():  # the waistband is drawn with upright strokes
        around = np.stack(
            [np.arctan2(rest[..., 1], rest[..., 0]) * 0.16, 0 * band, rest[..., 2]], axis=-1
        )
        around = around.astype(np.float32)
        upright = strokes(
            around,
            slopes(around, part),
            (1, 0, 0),
            (0, 0, 1),
            5.0 * scale,
            3.0,
            np.float32(0.24),
            band > 0.3,
        )
        rub(flesh * step(0.3, 0.7, band) * (0.22 if black else 0.5) * upright)
    laces = flesh * (np.abs(kind - LEATHER_WHITE) < 0.12) * step(0.4, 0.95, dark)
    mop = np.where(hair, solid, 0)
    streak = strokes(
        rest, slope, (1, 0.35, 0.1), (0.1, 1, 0.2), 4.2 * scale, 2.0, np.float32(0.3), mop > 0
    )
    if black:
        out[:] *= (1 - 0.5 * laces - 0.8 * mop)[..., None]
        rub(mop * streak * (0.10 + 0.55 * step(0.35, 0.95, lamp)))
    else:
        rub(laces * 0.5)
        # Hair: a dark mass with paper showing through where it catches the light.
        rub(
            mop
            * np.clip(0.52 + 0.30 * tone + 0.30 * streak - 0.36 * step(0.72, 0.98, lamp), 0, 0.95)
        )

    if far_off.max() > 0.01:
        faded = 0.90 * far_off[..., None]
        out[:] = out * (1 - faded) + page * faded

    # Outlines, drawn twice with a slightly different hand. The outside is heavier than the inside.
    outer, inner = outlines(depth, raw["facing"], part, solid)
    # On black, the line is the edge of the light: bright on the lamp's side, almost lost on the other.
    catch = (
        0.30 + 0.70 * step(0.0, 0.5, blur(np.where(solid > 0.5, glow, 0), 4 * scale))
        if black
        else 1.0
    )
    for turn_, (reach, outside, inside) in enumerate(((1.0, 0.86, 0.60), (2.6, 0.30, 0.18))):
        seed = 101 + 17 * turn_ + 1009 * beat
        dx, dy = wobble(seed, reach)
        press = (0.74 + 0.40 * noise(shape, 46 * scale, seed + 4)) * catch
        if far_off.max() > 0.01:
            press = press * (1 - 0.92 * blur(far_off, 1))
        rub(np.clip(blur(shift(outer, dx, dy), 1) * 1.35, 0, 1) * outside * press)
        rub(
            np.clip(blur(shift(inner, dx, dy), 1) * 1.25, 0, 1)
            * inside
            * press
            * (0.65 + 0.5 * tone)
        )

    # --- What hangs in the air ---
    if air.any():
        drop = air * (thing < 0.5)
        a = 0.7 * drop[..., None]
        out[:] = out * (1 - a) + np.minimum(page * (3.0 if black else 1.05), 1) * a
        rub(np.clip(4 * drop * (1 - blur(drop, 1)), 0, 1) * 0.55)
        for number, colour in TRAIL.items():
            wet = np.clip(0.66 + 0.5 * tooth + 0.35 * noise(shape, 21 * scale, 55), 0.1, 0.95)
            a = (blur(air * (thing == number), 1) * wet)[..., None]
            out[:] = out * (1 - a) + (stained(colour) if black else out * stained(colour)) * a
    return np.clip(out, 0, 1)


def _bloom(out: np.ndarray, shine: np.ndarray, tint: np.ndarray, scale: float) -> None:
    """Light spilling into the dark round it."""
    halo = 0.55 * blur(shine, 5 * scale) + 0.60 * blur(shine, 20 * scale)
    out += (1 - np.clip(out, 0, 1)) * tint * np.clip(halo, 0, 1)[..., None]


def _guides(rub, rest: np.ndarray, kind: np.ndarray, solid: np.ndarray, scale: float) -> None:
    """The construction lines an artist leaves in: down the middle, across the brow, round the joints."""
    skin = solid * (np.abs(kind - SKIN) < 0.12)
    if not skin.any():
        return
    height, across = rest[..., 2], rest[..., 0]
    fade = 0.16 + 0.10 * noise(solid.shape, 40 * scale, 71)

    def guide(value: np.ndarray, at: float, where: np.ndarray) -> None:
        gy, gx = np.gradient(value)
        pixels = np.abs(value - at) / np.maximum(np.hypot(gx, gy), 2e-4)
        rub(np.clip(1.17 - pixels, 0, 1) * where * skin * fade)

    head = step(1.47, 1.49, height)
    guide(across, 0.0, np.maximum(head, step(1.0, 1.1, height)))
    for level in (1.592, 1.545, 1.505):
        guide(height + 0.35 * np.abs(across), level, head)
    for level, spread in ((1.335, 0.13), (1.12, 0.22)):
        guide(height + 0.12 * across, level, step(spread, spread + 0.03, np.abs(across)))
    guide(height, 0.475, np.float32(1.0))


# --- Files -----------------------------------------------------------------------------------------


def read(path: str) -> dict[str, np.ndarray]:
    import OpenImageIO as oiio

    image = oiio.ImageInput.open(path)
    layers: dict[str, np.ndarray] = {}
    index = 0
    while image.seek_subimage(index, 0):
        spec = image.spec()
        data = np.asarray(image.read_image(index, 0, 0, spec.nchannels, oiio.FLOAT), np.float32)
        data = data.reshape(spec.height, spec.width, spec.nchannels)
        for i, channel in enumerate(spec.channelnames):
            layers[channel.split(".", 1)[1]] = data[..., i]
        index += 1
    image.close()

    def stack(name: str, letters: str) -> np.ndarray:
        return np.stack([layers[f"{name}.{c}"] for c in letters], axis=-1)

    depth = next(v for k, v in layers.items() if k.startswith("Depth"))
    return {
        "light": layers["Combined.G"],
        "solid": np.clip(layers["Combined.A"], 0, 1),
        "rest": stack("rest", "RGB" if "rest.R" in layers else "XYZ"),
        "ink": stack("ink", "RGB" if "ink.R" in layers else "XYZ"),
        "part": next(v for k, v in layers.items() if k.startswith("part")),
        # Blender's camera looks along +z here. Turn it round, so +z comes out of the page towards the viewer.
        "facing": stack("facing", "RGB" if "facing.R" in layers else "XYZ")
        * np.array((1, 1, -1), np.float32),
        "depth": depth,
    }


def save(picture: np.ndarray, path: str) -> None:
    import OpenImageIO as oiio

    h, w = picture.shape[:2]
    out = oiio.ImageOutput.create(path)
    out.open(path, oiio.ImageSpec(w, h, 3, oiio.UINT8))
    out.write_image((picture * 255 + 0.5).astype(np.uint8))
    out.close()
