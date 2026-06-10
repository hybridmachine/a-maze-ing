"""Late-90s console palette ramps: saturated, warm, chunky outlines."""

CLEAR = (0, 0, 0, 0)


def rgb(r, g, b):
    return (r, g, b, 255)


# Hedge / foliage (walls, tree canopy)
HEDGE_OUTLINE = rgb(22, 58, 30)
HEDGE_DARK = rgb(40, 96, 46)
HEDGE_MID = rgb(70, 142, 60)
HEDGE_LIGHT = rgb(108, 182, 74)
HEDGE_BRIGHT = rgb(154, 214, 98)
HEDGE_FACE_DARK = rgb(30, 74, 38)
HEDGE_FACE_MID = rgb(48, 110, 50)
HEDGE_FACE_LIGHT = rgb(86, 152, 64)

# Lawn grass (flat fallback tile)
GRASS_BASE = rgb(96, 168, 70)
GRASS_DARK = rgb(74, 142, 58)
GRASS_LIGHT = rgb(130, 196, 88)

# Dirt path
DIRT_BASE = rgb(178, 142, 96)
DIRT_DARK = rgb(150, 116, 76)
DIRT_DARKER = rgb(122, 92, 60)
DIRT_LIGHT = rgb(202, 168, 120)
PEBBLE = rgb(196, 186, 168)
PEBBLE_DARK = rgb(140, 130, 114)

# Mud
MUD_BASE = rgb(118, 84, 54)
MUD_DARK = rgb(92, 62, 40)
MUD_DARKER = rgb(70, 46, 30)
MUD_SHEEN = rgb(158, 120, 82)

# Water
WATER_DEEP = rgb(30, 90, 152)
WATER_BASE = rgb(46, 120, 188)
WATER_LIGHT = rgb(92, 168, 224)
WATER_FOAM = rgb(198, 232, 248)

# Wood
WOOD_DARK = rgb(86, 56, 30)
WOOD_BASE = rgb(128, 88, 48)
WOOD_LIGHT = rgb(168, 122, 70)
WOOD_PALE = rgb(206, 168, 112)

# Stone
STONE_DARK = rgb(112, 110, 104)
STONE_BASE = rgb(152, 150, 142)
STONE_LIGHT = rgb(192, 190, 180)

# Metal / brass
METAL_DARK = rgb(70, 72, 82)
METAL_BASE = rgb(110, 114, 126)
GOLD_DARK = rgb(168, 122, 32)
GOLD_BASE = rgb(220, 172, 56)
GOLD_LIGHT = rgb(248, 214, 110)

# Character
SKIN_BASE = rgb(238, 196, 158)
SKIN_DARK = rgb(206, 158, 118)
HAIR_BASE = rgb(110, 72, 42)
HAIR_DARK = rgb(82, 52, 30)
SHIRT_BASE = rgb(226, 110, 64)
SHIRT_DARK = rgb(186, 80, 46)
SHIRT_LIGHT = rgb(244, 142, 92)
PANTS_BASE = rgb(64, 84, 122)
PANTS_DARK = rgb(46, 62, 94)
SHOE_BASE = rgb(96, 66, 40)
SHOE_DARK = rgb(66, 44, 26)
BOOT_BLUE = rgb(58, 110, 200)
BOOT_BLUE_DARK = rgb(38, 78, 156)
BOOT_BLUE_LIGHT = rgb(108, 156, 230)
SLICKER_YELLOW = rgb(240, 200, 60)
SLICKER_DARK = rgb(200, 158, 40)
OUTLINE = rgb(34, 28, 26)

# Flowers
PETAL_PINK = rgb(238, 110, 150)
PETAL_PINK_LIGHT = rgb(250, 160, 188)
PETAL_VIOLET = rgb(164, 110, 220)
PETAL_YELLOW = rgb(246, 204, 78)
FLOWER_CORE = rgb(252, 232, 140)
STEM_GREEN = rgb(58, 124, 52)
STEM_DARK = rgb(40, 92, 38)

# Withered plant
WITHER_BASE = rgb(150, 118, 64)
WITHER_DARK = rgb(112, 86, 46)
WITHER_LEAF = rgb(166, 146, 76)

SPARKLE = rgb(255, 248, 196)
