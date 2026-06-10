"""Player outfits (4-dir x 4-frame walk strips + idle singles) and face overlays.

Walk cycle: contact - pass - contact - pass. The head stays at a fixed
position across frames so the 32x32 face overlay always lines up; only the
arms and legs animate. Down-facing frames carry no baked eyes: the face
overlay supplies the expression. Side frames bake a profile eye.
"""

from draw import Img, hstrip
from palette import (
    BOOT_BLUE,
    BOOT_BLUE_DARK,
    BOOT_BLUE_LIGHT,
    CLEAR,
    HAIR_BASE,
    HAIR_DARK,
    OUTLINE,
    PANTS_BASE,
    PANTS_DARK,
    PETAL_PINK_LIGHT,
    SHIRT_BASE,
    SHIRT_DARK,
    SHIRT_LIGHT,
    SHOE_BASE,
    SHOE_DARK,
    SKIN_BASE,
    SKIN_DARK,
    SLICKER_DARK,
    SLICKER_YELLOW,
)

# foot row per frame: contact A, pass, contact B, pass
LEAD_FOOT = (30, 29, 28, 29)
TRAIL_FOOT = (28, 29, 30, 29)


def _outfit_colors(outfit):
    if outfit == "rain_boots":
        return {
            "shirt": SLICKER_YELLOW,
            "shirt_dark": SLICKER_DARK,
            "shirt_light": SLICKER_YELLOW,
            "boot": BOOT_BLUE,
            "boot_dark": BOOT_BLUE_DARK,
            "boot_light": BOOT_BLUE_LIGHT,
        }
    return {
        "shirt": SHIRT_BASE,
        "shirt_dark": SHIRT_DARK,
        "shirt_light": SHIRT_LIGHT,
        "boot": SHOE_BASE,
        "boot_dark": SHOE_DARK,
        "boot_light": SHOE_BASE,
    }


def _head_front(img):
    img.rect(10, 5, 12, 5, HAIR_BASE)  # hair cap
    img.put(10, 5, CLEAR)
    img.put(21, 5, CLEAR)
    img.hline(11, 20, 5, HAIR_DARK)
    img.rect(11, 9, 10, 8, SKIN_BASE)  # face left blank for the overlay
    img.put(11, 9, HAIR_BASE)
    img.put(20, 9, HAIR_BASE)
    img.hline(11, 20, 16, SKIN_DARK)


def _head_back(img):
    img.rect(10, 5, 12, 12, HAIR_BASE)
    img.put(10, 5, CLEAR)
    img.put(21, 5, CLEAR)
    img.hline(11, 20, 5, HAIR_DARK)
    for x in (13, 16, 19):  # hair strands
        img.vline(x, 7, 15, HAIR_DARK)
    img.hline(10, 21, 16, HAIR_DARK)


def _head_side(img):
    img.rect(10, 5, 11, 5, HAIR_BASE)
    img.put(10, 5, CLEAR)
    img.put(20, 5, CLEAR)
    img.rect(16, 9, 5, 8, HAIR_BASE)  # hair sweeps down the back (right side)
    img.rect(10, 9, 6, 8, SKIN_BASE)
    img.put(11, 12, HAIR_DARK)  # profile eye
    img.put(10, 14, SKIN_DARK)  # nose hint
    img.hline(10, 15, 16, SKIN_DARK)


def _legs_vertical(img, frame, c):
    """Down/up legs: alternating stride via foot extension."""
    for x0, foot in ((12, LEAD_FOOT[frame]), (17, TRAIL_FOOT[frame])):
        img.rect(x0, 25, 3, foot - 26, PANTS_BASE)
        img.vline(x0 + 2, 25, foot - 2, PANTS_DARK)
        img.rect(x0, foot - 1, 3, 2, c["boot"])
        img.hline(x0, x0 + 2, foot, c["boot_dark"])


def _body_front(img, frame, c):
    img.rect(11, 17, 10, 8, c["shirt"])
    img.vline(11, 17, 24, c["shirt_light"])
    img.vline(20, 17, 24, c["shirt_dark"])
    img.hline(11, 20, 24, c["shirt_dark"])
    # Arms swing opposite to legs
    arm_l = (24, 22, 21, 22)[frame]
    arm_r = (21, 22, 24, 22)[frame]
    img.rect(9, 18, 2, arm_l - 18, c["shirt"])
    img.put(9, arm_l, SKIN_BASE)
    img.put(10, arm_l, SKIN_BASE)
    img.rect(21, 18, 2, arm_r - 18, c["shirt"])
    img.put(21, arm_r, SKIN_BASE)
    img.put(22, arm_r, SKIN_BASE)


def _frame_down(frame, c):
    img = Img(32, 32)
    _legs_vertical(img, frame, c)
    _body_front(img, frame, c)
    _head_front(img)
    img.outline(OUTLINE)
    return img


def _frame_up(frame, c):
    img = Img(32, 32)
    _legs_vertical(img, frame, c)
    _body_front(img, frame, c)
    _head_back(img)
    img.outline(OUTLINE)
    return img


def _frame_left(frame, c):
    img = Img(32, 32)
    # Horizontal stride: front/back foot offsets per frame
    front_dx = (-3, 0, 2, 0)[frame]
    back_dx = (2, 0, -3, 0)[frame]
    for x0, dx in ((13, front_dx), (16, back_dx)):
        img.rect(x0, 25, 3, 4, PANTS_BASE)
        img.vline(x0 + 2, 25, 28, PANTS_DARK)
        img.rect(x0 + dx, 28, 3, 2, c["boot"])
        img.hline(x0 + dx, x0 + dx + 2, 29, c["boot_dark"])
    # Torso (narrower in profile)
    img.rect(12, 17, 8, 8, c["shirt"])
    img.vline(12, 17, 24, c["shirt_light"])
    img.vline(19, 17, 24, c["shirt_dark"])
    # Single visible arm swings with the back leg
    arm_dx = (2, 0, -2, 0)[frame]
    img.rect(14 + arm_dx, 18, 2, 6, c["shirt"])
    img.put(14 + arm_dx, 24, SKIN_BASE)
    img.put(15 + arm_dx, 24, SKIN_BASE)
    _head_side(img)
    img.outline(OUTLINE)
    return img


def outfit_strip(outfit, direction):
    c = _outfit_colors(outfit)
    if direction == "down":
        cells = [_frame_down(f, c) for f in range(4)]
    elif direction == "up":
        cells = [_frame_up(f, c) for f in range(4)]
    elif direction == "left":
        cells = [_frame_left(f, c) for f in range(4)]
    else:  # right = mirrored left
        cells = [_frame_left(f, c).hflip() for f in range(4)]
    return hstrip(cells)


def outfit_idle(outfit):
    return _frame_down(1, _outfit_colors(outfit))


def _face_base():
    return Img(32, 32)


def face_neutral():
    img = _face_base()
    for ex in (13, 17):
        img.rect(ex, 11, 2, 2, HAIR_DARK)
    img.hline(15, 16, 15, SKIN_DARK)
    return img


def face_happy():
    img = _face_base()
    for ex in (12, 17):  # ^ ^ eyes
        img.put(ex, 12, HAIR_DARK)
        img.put(ex + 1, 11, HAIR_DARK)
        img.put(ex + 2, 12, HAIR_DARK)
    img.put(14, 15, HAIR_DARK)  # smile
    img.hline(15, 16, 16, HAIR_DARK)
    img.put(17, 15, HAIR_DARK)
    img.put(11, 14, PETAL_PINK_LIGHT)  # blush
    img.put(20, 14, PETAL_PINK_LIGHT)
    return img


def face_surprised():
    img = _face_base()
    for ex in (12, 17):
        img.rect(ex, 10, 3, 3, HAIR_DARK)
        img.put(ex + 1, 11, SKIN_BASE)
    img.rect(15, 14, 2, 2, HAIR_DARK)  # o mouth
    return img


def face_thinking():
    img = _face_base()
    for ex in (12, 17):  # eyes glance up-left
        img.rect(ex, 10, 2, 2, HAIR_DARK)
    img.hline(14, 15, 15, SKIN_DARK)
    for dx, dy in ((22, 8), (24, 6), (26, 4)):  # thought dots
        img.put(dx, dy, HAIR_DARK)
    return img
