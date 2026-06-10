"""Entity sprites: tree, NPC, gate, sign, sundial, plants, pickups.

All keep their existing canvas sizes and manifest origins:
tree_oak 32x64 (anchor bottom-center), npc_gardener / locked_gate 32x32
(anchor bottom-center), everything else 32x32 (anchor center).
"""

from draw import Img, seeded
from palette import (
    DIRT_DARK,
    DIRT_DARKER,
    GOLD_BASE,
    GOLD_DARK,
    GOLD_LIGHT,
    HAIR_DARK,
    HEDGE_BRIGHT,
    HEDGE_DARK,
    HEDGE_LIGHT,
    HEDGE_MID,
    HEDGE_OUTLINE,
    METAL_BASE,
    METAL_DARK,
    OUTLINE,
    PANTS_BASE,
    PANTS_DARK,
    PETAL_PINK,
    PETAL_PINK_LIGHT,
    PETAL_VIOLET,
    PETAL_YELLOW,
    FLOWER_CORE,
    SKIN_BASE,
    SKIN_DARK,
    SPARKLE,
    STEM_DARK,
    STEM_GREEN,
    STONE_BASE,
    STONE_DARK,
    STONE_LIGHT,
    BOOT_BLUE,
    BOOT_BLUE_DARK,
    BOOT_BLUE_LIGHT,
    SLICKER_YELLOW,
    WITHER_BASE,
    WITHER_DARK,
    WITHER_LEAF,
    WOOD_BASE,
    WOOD_DARK,
    WOOD_LIGHT,
    WOOD_PALE,
)


def tree_oak():
    img = Img(32, 64)
    # Trunk with root flare; visual base at the bottom (origin 16,64).
    img.rect(13, 38, 6, 24, WOOD_BASE)
    img.vline(13, 38, 61, WOOD_DARK)
    img.vline(18, 38, 61, WOOD_DARK)
    img.vline(15, 42, 58, WOOD_LIGHT)
    img.rect(11, 60, 10, 3, WOOD_BASE)
    img.hline(11, 20, 62, WOOD_DARK)
    # Canopy: layered clumps, lit from the top-left.
    rng = seeded("tree_oak")
    for cx, cy, r in ((16, 20, 13), (8, 26, 8), (24, 26, 8), (16, 30, 10)):
        img.disc(cx, cy, r, HEDGE_DARK)
    for cx, cy, r in ((16, 20, 11), (9, 26, 6), (23, 26, 6), (16, 30, 8)):
        img.disc(cx, cy, r, HEDGE_MID)
    for cx, cy, r in ((11, 16, 5), (19, 14, 4), (7, 24, 3)):
        img.disc(cx, cy, r, HEDGE_LIGHT)
    for _ in range(14):
        img.put(rng.randint(4, 22), rng.randint(8, 24), HEDGE_BRIGHT)
    for _ in range(12):
        img.put(rng.randint(10, 28), rng.randint(24, 36), HEDGE_DARK)
    img.outline(HEDGE_OUTLINE)
    return img


def npc_gardener():
    img = Img(32, 32)
    # Boots
    img.rect(12, 28, 3, 3, WOOD_DARK)
    img.rect(17, 28, 3, 3, WOOD_DARK)
    # Trousers
    img.rect(12, 24, 3, 4, PANTS_DARK)
    img.rect(17, 24, 3, 4, PANTS_DARK)
    # Torso: blue work shirt with a green apron
    img.rect(11, 17, 10, 8, PANTS_BASE)
    img.rect(13, 18, 6, 8, STEM_GREEN)
    img.hline(13, 18, 22, STEM_DARK)  # apron pocket
    # Arms with skin hands
    img.rect(9, 18, 2, 5, PANTS_BASE)
    img.rect(21, 18, 2, 5, PANTS_BASE)
    img.put(9, 23, SKIN_BASE)
    img.put(22, 23, SKIN_BASE)
    # Head
    img.rect(12, 10, 8, 7, SKIN_BASE)
    img.put(13, 14, HAIR_DARK)  # eyes
    img.put(18, 14, HAIR_DARK)
    img.hline(12, 12, 16, SKIN_DARK)
    # Straw hat
    img.rect(8, 8, 16, 2, WOOD_PALE)
    img.rect(11, 4, 10, 4, WOOD_PALE)
    img.hline(11, 20, 7, GOLD_DARK)  # hat band
    img.hline(12, 19, 4, GOLD_LIGHT)
    img.outline(OUTLINE)
    return img


def locked_gate():
    img = Img(32, 32)
    # Posts
    for px in (3, 25):
        img.rect(px, 7, 4, 24, WOOD_BASE)
        img.vline(px, 7, 30, WOOD_LIGHT)
        img.vline(px + 3, 7, 30, WOOD_DARK)
        img.rect(px - 1, 5, 6, 2, WOOD_DARK)
    # Horizontal rails
    for ry in (11, 20):
        img.rect(7, ry, 18, 3, WOOD_LIGHT)
        img.hline(7, 24, ry, WOOD_PALE)
        img.hline(7, 24, ry + 2, WOOD_DARK)
    # Vertical slats
    for sx in (9, 15, 21):
        img.rect(sx, 9, 2, 18, WOOD_BASE)
        img.vline(sx + 1, 9, 26, WOOD_DARK)
    # Padlock
    img.rect(13, 14, 6, 6, GOLD_BASE)
    img.hline(13, 18, 14, GOLD_LIGHT)
    img.hline(13, 18, 19, GOLD_DARK)
    img.put(15, 16, METAL_DARK)  # keyhole
    img.put(15, 17, METAL_DARK)
    img.hline(14, 17, 11, METAL_BASE)  # shackle
    img.vline(14, 11, 13, METAL_BASE)
    img.vline(17, 11, 13, METAL_BASE)
    img.outline(OUTLINE)
    return img


def sign():
    img = Img(32, 32)
    # Post
    img.rect(14, 14, 4, 16, WOOD_BASE)
    img.vline(14, 14, 29, WOOD_LIGHT)
    img.vline(17, 14, 29, WOOD_DARK)
    # Board
    img.rect(5, 5, 22, 11, WOOD_PALE)
    img.rect(5, 5, 22, 1, WOOD_LIGHT)
    img.hline(5, 26, 15, WOOD_DARK)
    img.vline(5, 5, 15, WOOD_LIGHT)
    img.vline(26, 5, 15, WOOD_DARK)
    # Text dashes
    rng = seeded("sign_text")
    for row in (8, 11):
        x = 8
        while x < 23:
            dash = rng.randint(2, 4)
            img.hline(x, min(23, x + dash - 1), row, WOOD_DARK)
            x += dash + 2
    img.outline(OUTLINE)
    return img.anchor_bottom()


def sundial():
    img = Img(32, 32)
    # Plinth
    img.rect(11, 20, 10, 7, STONE_BASE)
    img.vline(11, 20, 26, STONE_LIGHT)
    img.vline(20, 20, 26, STONE_DARK)
    img.rect(9, 26, 14, 3, STONE_BASE)
    img.hline(9, 22, 28, STONE_DARK)
    # Dial face
    img.ellipse(16, 15, 11, 6, STONE_DARK)
    img.ellipse(16, 14, 10, 5, STONE_LIGHT)
    for tx, ty in ((16, 10), (16, 18), (7, 14), (25, 14), (10, 11), (22, 11), (10, 17), (22, 17)):
        img.put(tx, ty, STONE_DARK)
    # Gnomon and its cast sliver
    img.hline(16, 19, 14, STONE_DARK)
    img.vline(16, 9, 14, GOLD_DARK)
    img.vline(17, 10, 14, GOLD_BASE)
    img.put(17, 9, GOLD_LIGHT)
    img.outline(OUTLINE)
    return img.anchor_bottom()


def flower():
    img = Img(32, 32)
    # Stems and leaves
    img.vline(11, 16, 24, STEM_GREEN)
    img.vline(21, 14, 24, STEM_GREEN)
    img.vline(16, 20, 26, STEM_DARK)
    img.put(13, 20, STEM_GREEN)
    img.put(14, 19, STEM_GREEN)
    img.put(19, 21, STEM_GREEN)
    img.put(18, 22, STEM_GREEN)
    # Blossoms: pink, yellow, violet
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        img.rect(11 + dx - 1, 13 + dy - 1, 3, 3, PETAL_PINK)
    img.disc(11, 13, 2, PETAL_PINK_LIGHT)
    img.rect(10, 12, 2, 2, FLOWER_CORE)
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        img.rect(21 + dx, 10 + dy, 2, 2, PETAL_YELLOW)
    img.put(21, 10, GOLD_DARK)
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        img.rect(16 + dx, 18 + dy, 2, 2, PETAL_VIOLET)
    img.put(16, 18, FLOWER_CORE)
    return img.anchor_bottom()


def withered_plant():
    img = Img(32, 32)
    # Dry soil mound with cracks
    img.ellipse(16, 25, 9, 3, DIRT_DARK)
    img.ellipse(16, 24, 7, 2, DIRT_DARKER)
    img.hline(12, 15, 25, WITHER_DARK)
    img.hline(18, 20, 26, WITHER_DARK)
    # Drooping dry stems
    img.vline(15, 14, 23, WITHER_BASE)
    img.put(14, 13, WITHER_BASE)
    img.put(13, 13, WITHER_DARK)
    img.put(13, 14, WITHER_DARK)
    img.vline(18, 16, 23, WITHER_BASE)
    img.put(19, 15, WITHER_DARK)
    img.put(20, 16, WITHER_DARK)
    # A last sad leaf
    img.put(12, 15, WITHER_LEAF)
    img.put(11, 16, WITHER_LEAF)
    img.put(21, 17, WITHER_LEAF)
    img.outline(OUTLINE)
    return img.anchor_bottom()


def seed_pickup():
    img = Img(32, 32)
    # Burlap pouch
    img.rect(11, 15, 10, 11, WOOD_LIGHT)
    img.rect(12, 14, 8, 1, WOOD_LIGHT)
    img.vline(11, 15, 25, WOOD_PALE)
    img.vline(20, 15, 25, WOOD_DARK)
    img.hline(11, 20, 25, WOOD_DARK)
    # Cinched neck and tie
    img.rect(13, 11, 6, 3, WOOD_LIGHT)
    img.hline(12, 19, 13, GOLD_DARK)
    img.put(11, 12, GOLD_BASE)
    img.put(20, 12, GOLD_BASE)
    # Stitches
    for y in (18, 21):
        for x in (13, 16, 19):
            img.put(x, y, WOOD_DARK)
    # Spilled seeds
    img.rect(23, 24, 2, 1, GOLD_BASE)
    img.rect(8, 25, 2, 1, GOLD_DARK)
    img.outline(OUTLINE)
    # Pickup sparkles
    for sx, sy in ((7, 9), (25, 7), (26, 19)):
        img.put(sx, sy, SPARKLE)
        img.put(sx - 1, sy, SPARKLE)
        img.put(sx + 1, sy, SPARKLE)
        img.put(sx, sy - 1, SPARKLE)
        img.put(sx, sy + 1, SPARKLE)
    return img.anchor_bottom()


def rain_boots_pickup():
    img = Img(32, 32)
    for shaft_x, foot_dir in ((9, -1), (18, 1)):
        # Shaft
        img.rect(shaft_x, 11, 5, 11, BOOT_BLUE)
        img.vline(shaft_x, 11, 21, BOOT_BLUE_LIGHT)
        img.vline(shaft_x + 4, 11, 21, BOOT_BLUE_DARK)
        # Yellow trim
        img.rect(shaft_x, 11, 5, 2, SLICKER_YELLOW)
        # Foot
        foot_x = shaft_x + (foot_dir * 3 if foot_dir < 0 else 0)
        img.rect(foot_x, 21, 8, 5, BOOT_BLUE)
        img.hline(foot_x, foot_x + 7, 25, BOOT_BLUE_DARK)
        img.hline(foot_x, foot_x + 7, 21, BOOT_BLUE_LIGHT)
    img.outline(OUTLINE)
    for sx, sy in ((6, 8), (26, 10), (24, 27)):
        img.put(sx, sy, SPARKLE)
        img.put(sx - 1, sy, SPARKLE)
        img.put(sx + 1, sy, SPARKLE)
        img.put(sx, sy - 1, SPARKLE)
        img.put(sx, sy + 1, SPARKLE)
    return img.anchor_bottom()
