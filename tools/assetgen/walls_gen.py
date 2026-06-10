"""Hedge wall sheets: autotiled top surface + vertical front face."""

from draw import Img, hstrip, seeded
from palette import (
    CLEAR,
    HEDGE_BRIGHT,
    HEDGE_DARK,
    HEDGE_FACE_DARK,
    HEDGE_FACE_LIGHT,
    HEDGE_FACE_MID,
    HEDGE_LIGHT,
    HEDGE_MID,
    HEDGE_OUTLINE,
)

CELL = 32
FACE_H = 16


def _foliage_base():
    """Shared 32x32 leafy clump pattern so all autotile cells read as one hedge."""
    rng = seeded("hedge_top_base")
    img = Img(CELL, CELL, HEDGE_MID)
    for _ in range(16):
        img.disc(rng.randint(0, 31), rng.randint(0, 31), rng.randint(1, 2), HEDGE_DARK)
    for _ in range(14):
        img.disc(rng.randint(0, 31), rng.randint(0, 31), rng.randint(1, 2), HEDGE_LIGHT)
    # Sun from the top-left: bright leaf tips cluster there.
    for _ in range(12):
        img.put(rng.randint(0, 22), rng.randint(0, 22), HEDGE_BRIGHT)
    for _ in range(8):
        img.put(rng.randint(8, 31), rng.randint(10, 31), HEDGE_DARK)
    return img


def _top_cell(base, mask):
    """One autotile cell; mask bits (1=N,2=E,4=S,8=W) mean 'wall continues there'."""
    img = Img(CELL, CELL)
    img.blit(base, 0, 0)
    n, e, s, w = mask & 1, mask & 2, mask & 4, mask & 8

    if not n:  # sun-lit north rim
        img.hline(0, 31, 0, HEDGE_OUTLINE)
        img.hline(0, 31, 1, HEDGE_BRIGHT)
        img.hline(0, 31, 2, HEDGE_LIGHT)
    if not w:
        img.vline(0, 0, 31, HEDGE_OUTLINE)
        img.vline(1, 0, 31, HEDGE_LIGHT)
    if not e:
        img.vline(31, 0, 31, HEDGE_OUTLINE)
        img.vline(30, 0, 31, HEDGE_DARK)
    if not s:  # surface curls down toward the face below
        img.hline(0, 31, 31, HEDGE_OUTLINE)
        img.hline(0, 31, 30, HEDGE_DARK)
        img.hline(0, 31, 29, HEDGE_DARK)

    # Rounded corners. North corners may be transparent (floor of the tile
    # above shows through); south corners stay opaque because nothing is
    # rendered beneath a wall cell.
    if not n and not w:
        for x, y in ((0, 0), (1, 0), (0, 1)):
            img.put(x, y, CLEAR)
        img.put(1, 1, HEDGE_OUTLINE)
        img.put(2, 1, HEDGE_BRIGHT)
        img.put(1, 2, HEDGE_LIGHT)
    if not n and not e:
        for x, y in ((31, 0), (30, 0), (31, 1)):
            img.put(x, y, CLEAR)
        img.put(30, 1, HEDGE_OUTLINE)
        img.put(29, 1, HEDGE_BRIGHT)
        img.put(30, 2, HEDGE_DARK)
    if not s and not w:
        img.put(0, 31, HEDGE_OUTLINE)
        img.put(1, 31, HEDGE_OUTLINE)
        img.put(0, 30, HEDGE_OUTLINE)
        img.put(1, 30, HEDGE_DARK)
    if not s and not e:
        img.put(31, 31, HEDGE_OUTLINE)
        img.put(30, 31, HEDGE_OUTLINE)
        img.put(31, 30, HEDGE_OUTLINE)
        img.put(30, 30, HEDGE_DARK)
    return img


def hedge_top():
    base = _foliage_base()
    return hstrip([_top_cell(base, m) for m in range(16)])


def _face_base():
    """Shared 32x16 vertical leaf-streak pattern."""
    rng = seeded("hedge_face_base")
    img = Img(CELL, FACE_H, HEDGE_FACE_MID)
    for x in range(CELL):
        r = rng.random()
        if r < 0.3:
            y0 = rng.randint(2, 6)
            img.vline(x, y0, min(15, y0 + rng.randint(3, 8)), HEDGE_FACE_DARK)
        elif r < 0.5:
            y0 = rng.randint(1, 4)
            img.vline(x, y0, min(12, y0 + rng.randint(2, 5)), HEDGE_FACE_LIGHT)
    for _ in range(18):
        img.put(rng.randint(0, 31), rng.randint(2, 12), HEDGE_FACE_DARK)
    return img


def _face_cell(base, idx):
    """idx = (W_wall<<1)|E_wall; exposed ends get a darker rounded edge."""
    img = Img(CELL, FACE_H)
    img.blit(base, 0, 0)
    e_wall = idx & 1
    w_wall = idx & 2

    img.hline(0, 31, 0, HEDGE_LIGHT)  # lit lip where face meets the top
    img.hline(0, 31, 1, HEDGE_FACE_LIGHT)
    img.hline(0, 31, 14, HEDGE_FACE_DARK)  # ground-contact ambient occlusion
    img.hline(0, 31, 15, HEDGE_OUTLINE)

    if not e_wall:
        img.vline(31, 0, 15, HEDGE_OUTLINE)
        img.vline(30, 1, 14, HEDGE_FACE_DARK)
    if not w_wall:
        img.vline(0, 0, 15, HEDGE_OUTLINE)
        img.vline(1, 1, 14, HEDGE_FACE_DARK)
    return img


def hedge_face():
    base = _face_base()
    return hstrip([_face_cell(base, i) for i in range(4)])
