"""Floor tile strips (variants), animated water, and flat fallback singles."""

import math

from draw import Img, hstrip, seeded, speckle
from palette import (
    DIRT_BASE,
    DIRT_DARK,
    DIRT_DARKER,
    DIRT_LIGHT,
    GRASS_BASE,
    GRASS_DARK,
    GRASS_LIGHT,
    MUD_BASE,
    MUD_DARK,
    MUD_DARKER,
    MUD_SHEEN,
    PEBBLE,
    PEBBLE_DARK,
    STEM_DARK,
    WATER_BASE,
    WATER_DEEP,
    WATER_FOAM,
    WATER_LIGHT,
)

CELL = 32


def _dirt_cell(variant):
    rng = seeded(f"floor_dirt_{variant}")
    img = Img(CELL, CELL, DIRT_BASE)
    speckle(img, rng, [DIRT_DARK, DIRT_LIGHT], 46)
    speckle(img, rng, [DIRT_DARKER], 10)
    if variant == 1:  # pebbles
        for _ in range(5):
            x, y = rng.randint(2, 28), rng.randint(2, 28)
            img.rect(x, y, 2, 2, PEBBLE)
            img.put(x + 1, y + 2, PEBBLE_DARK)
            img.put(x + 2, y + 1, PEBBLE_DARK)
    elif variant == 2:  # dry cracks
        for _ in range(2):
            x, y = rng.randint(4, 26), rng.randint(4, 26)
            for _ in range(rng.randint(6, 10)):
                img.put(x, y, DIRT_DARKER)
                x += rng.choice((-1, 0, 1, 1))
                y += rng.choice((-1, 0, 0, 1))
    elif variant == 3:  # sparse grass tufts
        for _ in range(4):
            x, y = rng.randint(3, 27), rng.randint(3, 27)
            img.vline(x, y, y + 2, GRASS_DARK)
            img.put(x + 1, y + 1, GRASS_BASE)
            img.put(x - 1, y + 1, GRASS_BASE)
    return img


def floor_dirt():
    return hstrip([_dirt_cell(v) for v in range(4)])


def _mud_cell(variant):
    rng = seeded(f"floor_mud_{variant}")
    img = Img(CELL, CELL, MUD_BASE)
    speckle(img, rng, [MUD_DARK], 30)
    for _ in range(4):  # wet blotches
        cx, cy = rng.randint(3, 28), rng.randint(3, 28)
        img.ellipse(cx, cy, rng.randint(2, 4), rng.randint(1, 2), MUD_DARK)
        img.ellipse(cx, cy, rng.randint(1, 2), 1, MUD_DARKER)
    for _ in range(6):  # wet sheen glints
        x, y = rng.randint(2, 28), rng.randint(2, 28)
        img.hline(x, x + rng.randint(1, 2), y, MUD_SHEEN)
    if variant == 3:  # boot prints
        for bx, by in ((8, 6), (18, 16)):
            img.rect(bx, by, 4, 6, MUD_DARKER)
            img.rect(bx + 1, by + 1, 2, 2, MUD_DARK)
            img.rect(bx + 1, by + 4, 2, 1, MUD_DARK)
    return img


def floor_mud():
    return hstrip([_mud_cell(v) for v in range(4)])


def _water_cell(frame, frames=4):
    rng = seeded("water_sparkles")
    sparkles = [(rng.randint(1, 30), rng.randint(1, 30), rng.randint(0, frames - 1))
                for _ in range(10)]
    img = Img(CELL, CELL, WATER_BASE)
    for y in range(CELL):
        for x in range(CELL):
            if (x * 7 + y * 13) % 11 == 0:
                img.put(x, y, WATER_DEEP)
    phase = frame * (CELL // frames)
    for band, base_y in enumerate((5, 15, 25)):
        for x in range(CELL):
            # wavelength 16 divides the 32px tile: loops over frames and tiles
            t = (x + phase + band * 5) * (2.0 * math.pi / 16.0)
            y = base_y + int(round(math.sin(t) * 1.8))
            img.put(x, y, WATER_LIGHT)
            if math.sin(t) > 0.92:
                img.put(x, y - 1, WATER_FOAM)
    for sx, sy, sframe in sparkles:
        if sframe == frame:
            img.put(sx, sy, WATER_FOAM)
    return img


def water_anim():
    return hstrip([_water_cell(f) for f in range(4)])


def grass_single():
    rng = seeded("grass_single")
    img = Img(CELL, CELL, GRASS_BASE)
    speckle(img, rng, [GRASS_DARK, GRASS_LIGHT], 50)
    for _ in range(6):
        x, y = rng.randint(2, 28), rng.randint(2, 28)
        img.put(x, y, STEM_DARK)
        img.put(x - 1, y + 1, GRASS_DARK)
        img.put(x + 1, y + 1, GRASS_DARK)
    return img


def dirt_single():
    return _dirt_cell(0)


def mud_single():
    return _mud_cell(0)


def water_single():
    return _water_cell(0)
