#!/usr/bin/env python3
"""
Witch Hat Atelier — Pixel Art Sprite Sheet Generator (Polished Edition)
Generates crisp 32x32 pixel-art spritesheets (9 frames each) for:
  Coco, Agott, Tetia, Richeh, Qifrey, Olruggio, and Brushbuddy.

Frames per sheet (horizontal strip, 288x32 RGBA):
  0: idle_0   1: idle_1
  2: walk_0   3: walk_1   4: walk_2   5: walk_3
  6: magic_0  7: magic_1
  8: sleep_0

Also outputs:
  - sprites/<id>.png           (288x32 spritesheet)
  - sprites/<id>_idle.png      (32x32 single frame)
  - sprites/master_sheet.png   (288x224 all 7 characters stacked)
  - sprites/preview_4x.png     (labeled 4x showcase for visual inspection)
  - sprites/atlas.json         (frame coordinates & character metadata)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent.parent / "sprites"
FRAME_W = 32
FRAME_H = 32
FRAMES = [
    "idle_0", "idle_1",
    "walk_0", "walk_1", "walk_2", "walk_3",
    "magic_0", "magic_1",
    "sleep_0",
]

# Warm storybook ink outline (Witch Hat Atelier aesthetic)
INK = (31, 25, 38, 255)
CLEAR = (0, 0, 0, 0)

# Shared skin & neutral tones
SKIN_LIGHT = (255, 234, 218, 255)
SKIN_BASE = (249, 214, 189, 255)
SKIN_SHAD = (224, 178, 152, 255)
BLUSH = (244, 152, 160, 255)
BOOT_DARK = (74, 48, 38, 255)
BOOT_BASE = (108, 70, 52, 255)
BOOT_LIGHT = (146, 98, 70, 255)

# Apprentice uniform tones (Qifrey's Atelier: ivory-cream & teal-green with brass gold)
UNI_LIGHT = (252, 248, 238, 255)
UNI_BASE = (232, 224, 206, 255)
UNI_SHAD = (194, 184, 164, 255)
TEAL_LIGHT = (76, 158, 154, 255)
TEAL_BASE = (48, 120, 120, 255)
TEAL_DARK = (30, 82, 86, 255)
GOLD_LIGHT = (252, 224, 128, 255)
GOLD_BASE = (218, 172, 72, 255)
GOLD_DARK = (164, 118, 42, 255)


def make_canvas():
    return Image.new("RGBA", (FRAME_W, FRAME_H), CLEAR)


def px(img, x, y, color):
    if 0 <= x < FRAME_W and 0 <= y < FRAME_H:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def add_outline(img, outline_color=INK):
    """Apply crisp 4-neighbor pixel outline around all opaque pixels."""
    w, h = img.size
    src = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                        dst[x, y] = outline_color
                        break
    return out


def draw_magic_sparkle(img, cx, cy, col_main, col_hi, big=False):
    px(img, cx, cy, col_hi)
    px(img, cx - 1, cy, col_main)
    px(img, cx + 1, cy, col_main)
    px(img, cx, cy - 1, col_main)
    px(img, cx, cy + 1, col_main)
    if big:
        px(img, cx - 2, cy, col_hi)
        px(img, cx + 2, cy, col_hi)
        px(img, cx, cy - 2, col_hi)
        px(img, cx, cy + 2, col_hi)
        px(img, cx - 1, cy - 1, col_hi)
        px(img, cx + 1, cy - 1, col_hi)
        px(img, cx - 1, cy + 1, col_hi)
        px(img, cx + 1, cy + 1, col_hi)


def draw_zzz(img, x, y, color=(216, 224, 248, 255)):
    for dx in (0, 1, 2):
        px(img, x + dx, y, color)
        px(img, x + dx, y + 2, color)
    px(img, x + 1, y + 1, color)


def draw_pointed_hat(
    img, y_off, crown_l, crown_b, crown_s, brim_c, brim_d, band_c, tip_c,
    ribbon_c=None, pompom_c=None, lean=0, wide=False,
):
    """Draw the iconic Witch Hat Atelier flared pointed cone hat (hennin-style)."""
    y = y_off
    rows = [
        (0, 15 + lean, 16 + lean),
        (1, 15 + lean, 16 + lean),
        (2, 14 + lean, 17 + lean),
        (3, 14 + lean, 17 + lean),
        (4, 13, 18),
        (5, 12, 19),
        (6, 12, 19),
        (7, 11, 20),
        (8, 10, 21),
        (9, 9, 22),
    ]
    for dy, x0, x1 in rows:
        yy = y + dy
        if dy <= 1:
            for x in range(x0, x1 + 1):
                px(img, x, yy, tip_c)
        elif dy == 9:
            for x in range(x0, x1 + 1):
                px(img, x, yy, band_c)
        else:
            for x in range(x0, x1 + 1):
                if x <= x0 + 1:
                    c = crown_l
                elif x >= x1 - 1:
                    c = crown_s
                else:
                    c = crown_b
                px(img, x, yy, c)

    # Flared sculpted brim
    bx0, bx1 = (5, 26) if wide else (6, 25)
    hline(img, bx0, bx1, y + 10, brim_c)
    hline(img, bx0 + 1, bx1 - 1, y + 11, brim_d)
    # Center highlight notch on brim
    hline(img, 12, 16, y + 10, crown_l if wide else TEAL_LIGHT)

    if pompom_c:
        px(img, 15 + lean, y - 1, pompom_c)
        px(img, 16 + lean, y - 1, pompom_c)
        px(img, 14 + lean, y, pompom_c)
        px(img, 15 + lean, y, pompom_c)
        px(img, 16 + lean, y, pompom_c)
    if ribbon_c:
        # Flowing ribbon trailing down right side
        for dy in range(10, 18):
            rx = 22 if dy < 14 else 23
            px(img, rx, y + dy, ribbon_c)
            if dy >= 15:
                px(img, rx + 1, y + dy, ribbon_c)


def build_apprentice_frame(cfg, frame_name):
    """Build one 32x32 frame for Coco, Agott, Tetia, or Richeh."""
    img = make_canvas()
    bob = 0
    leg_l = 0
    leg_r = 0
    arm_l = 0
    arm_r = 0
    blink = False
    magic = 0
    sleep = False

    if frame_name == "idle_1":
        bob = 1
    elif frame_name == "walk_0":
        leg_l = -1
        leg_r = 1
        arm_l = 1
        arm_r = -1
    elif frame_name == "walk_1":
        bob = -1
    elif frame_name == "walk_2":
        leg_l = 1
        leg_r = -1
        arm_l = -1
        arm_r = 1
    elif frame_name == "walk_3":
        bob = -1
    elif frame_name == "magic_0":
        arm_r = -2
        magic = 1
    elif frame_name == "magic_1":
        bob = -1
        arm_l = -1
        arm_r = -3
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        bob = 3
        blink = True

    y0 = 2 + bob
    hair_l, hair_b, hair_s = cfg["hair"]
    accent = cfg["accent"]
    accent_d = cfg["accent_dark"]
    eye_c = cfg["eye"]

    # Hair behind body
    if cfg["id"] == "richeh":
        rect(img, 9, y0 + 13, 11, y0 + 24, hair_b)
        rect(img, 20, y0 + 13, 22, y0 + 24, hair_s)
        rect(img, 10, y0 + 13, 10, y0 + 23, hair_l)
        px(img, 9, y0 + 25, hair_s)
        px(img, 22, y0 + 25, hair_s)
    elif cfg["id"] == "tetia":
        # Fluffy bouncy curly pink pigtails
        rect(img, 6, y0 + 13, 9, y0 + 17, hair_b)
        px(img, 5, y0 + 14, hair_l)
        px(img, 6, y0 + 13, hair_l)
        px(img, 7, y0 + 18, hair_s)
        rect(img, 22, y0 + 13, 25, y0 + 17, hair_b)
        px(img, 26, y0 + 14, hair_s)
        px(img, 25, y0 + 13, hair_l)
        px(img, 24, y0 + 18, hair_s)
        # Hair ribbons
        px(img, 9, y0 + 13, accent_d)
        px(img, 22, y0 + 13, accent_d)

    # Legs / boots
    if not sleep:
        rect(img, 12, 27 + leg_l, 14, 29 + min(0, leg_l), BOOT_BASE)
        px(img, 12, 29 + min(0, leg_l), BOOT_LIGHT)
        px(img, 14, 29 + min(0, leg_l), BOOT_DARK)

        rect(img, 17, 27 + leg_r, 19, 29 + min(0, leg_r), BOOT_BASE)
        px(img, 17, 29 + min(0, leg_r), BOOT_LIGHT)
        px(img, 19, 29 + min(0, leg_r), BOOT_DARK)
    else:
        hline(img, 11, 14, 29, BOOT_DARK)
        hline(img, 17, 20, 29, BOOT_DARK)

    # Flared A-line tunic skirt
    skirt_bot = 26 if not sleep else 28
    hline(img, 12, 19, y0 + 21, UNI_BASE)
    hline(img, 11, 20, y0 + 22, UNI_BASE)
    hline(img, 10, 21, y0 + 23, UNI_BASE)
    hline(img, 10, 21, y0 + 24, TEAL_BASE)
    # Shading on left/right of skirt
    for yy in range(y0 + 21, min(skirt_bot + 1, y0 + 24)):
        px(img, 11 if yy < y0 + 23 else 10, yy, UNI_LIGHT)
        px(img, 20 if yy < y0 + 23 else 21, yy, UNI_SHAD)
    px(img, 10, y0 + 24, TEAL_LIGHT)
    px(img, 21, y0 + 24, TEAL_DARK)
    if sleep:
        hline(img, 10, 21, 27, TEAL_BASE)
        hline(img, 10, 21, 28, TEAL_DARK)

    # Accent belt / waist sash with tiny gold buckle
    hline(img, 12, 19, y0 + 20, accent)
    px(img, 15, y0 + 20, GOLD_LIGHT)
    px(img, 16, y0 + 20, GOLD_BASE)

    # Flared shoulder capelet (iconic apprentice silhouette)
    hline(img, 12, 19, y0 + 16, TEAL_LIGHT)
    hline(img, 10, 21, y0 + 17, UNI_BASE)
    hline(img, 9, 22, y0 + 18, UNI_BASE)
    hline(img, 8, 23, y0 + 19, TEAL_BASE)
    # Capelet highlights & shadows
    px(img, 10, y0 + 17, UNI_LIGHT)
    px(img, 9, y0 + 18, UNI_LIGHT)
    px(img, 8, y0 + 19, TEAL_LIGHT)
    px(img, 21, y0 + 17, UNI_SHAD)
    px(img, 22, y0 + 18, UNI_SHAD)
    px(img, 23, y0 + 19, TEAL_DARK)
    # Gold diamond clasp at chest & accent ribbon
    px(img, 15, y0 + 17, GOLD_LIGHT)
    px(img, 16, y0 + 17, GOLD_BASE)
    px(img, 15, y0 + 18, accent)
    px(img, 16, y0 + 18, accent_d)

    # Hands peeking out from cape
    px(img, 8, y0 + 20 + arm_l, SKIN_BASE)
    px(img, 23, y0 + 20 + arm_r, SKIN_BASE)

    # Head & face
    rect(img, 12, y0 + 12, 19, y0 + 15, SKIN_BASE)
    rect(img, 12, y0 + 12, 13, y0 + 14, SKIN_LIGHT)
    hline(img, 13, 18, y0 + 15, SKIN_SHAD)

    # Character-specific bangs & side hair
    if cfg["id"] == "coco":
        rect(img, 10, y0 + 12, 11, y0 + 16, hair_b)
        rect(img, 20, y0 + 12, 21, y0 + 16, hair_s)
        hline(img, 11, 20, y0 + 11, hair_b)
        px(img, 12, y0 + 12, hair_l)
        px(img, 15, y0 + 12, hair_b)
        px(img, 19, y0 + 12, hair_s)
        px(img, 9, y0 + 16, hair_l)
        px(img, 22, y0 + 16, hair_s)
    elif cfg["id"] == "agott":
        rect(img, 10, y0 + 12, 11, y0 + 16, hair_b)
        rect(img, 20, y0 + 12, 21, y0 + 16, hair_s)
        hline(img, 11, 20, y0 + 11, hair_b)
        px(img, 12, y0 + 12, hair_l)
        px(img, 14, y0 + 12, hair_b)
        px(img, 17, y0 + 12, hair_b)
        px(img, 19, y0 + 12, hair_s)
    elif cfg["id"] == "tetia":
        rect(img, 10, y0 + 12, 11, y0 + 15, hair_b)
        rect(img, 20, y0 + 12, 21, y0 + 15, hair_s)
        hline(img, 11, 20, y0 + 11, hair_b)
        px(img, 13, y0 + 12, hair_l)
        px(img, 16, y0 + 12, hair_b)
        px(img, 18, y0 + 12, hair_l)
    elif cfg["id"] == "richeh":
        rect(img, 10, y0 + 12, 11, y0 + 15, hair_b)
        rect(img, 20, y0 + 12, 21, y0 + 15, hair_s)
        hline(img, 11, 20, y0 + 11, hair_l)
        hline(img, 12, 19, y0 + 12, hair_b)

    # Eyes & rosy cheeks
    if blink:
        hline(img, 13, 14, y0 + 14, INK)
        hline(img, 17, 18, y0 + 14, INK)
    else:
        px(img, 13, y0 + 13, eye_c)
        px(img, 13, y0 + 14, INK)
        px(img, 14, y0 + 13, (255, 255, 255, 255))
        px(img, 14, y0 + 14, eye_c)

        px(img, 17, y0 + 13, eye_c)
        px(img, 17, y0 + 14, INK)
        px(img, 18, y0 + 13, (255, 255, 255, 255))
        px(img, 18, y0 + 14, eye_c)
    px(img, 12, y0 + 14, BLUSH)
    px(img, 19, y0 + 14, BLUSH)

    # Flared pointed witch hat
    draw_pointed_hat(
        img,
        y_off=y0,
        crown_l=UNI_LIGHT,
        crown_b=UNI_BASE,
        crown_s=UNI_SHAD,
        brim_c=TEAL_BASE,
        brim_d=TEAL_DARK,
        band_c=accent,
        tip_c=GOLD_LIGHT,
        ribbon_c=accent_d if cfg["id"] in ("agott", "richeh") else None,
        lean=0 if bob >= 0 else -1,
    )

    img = add_outline(img, INK)

    mc_main, mc_hi = cfg["magic"]
    if magic == 1:
        draw_magic_sparkle(img, 26, y0 + 17, mc_main, mc_hi, big=False)
    elif magic == 2:
        draw_magic_sparkle(img, 26, y0 + 15, mc_main, mc_hi, big=True)
        draw_magic_sparkle(img, 6, y0 + 16, mc_main, mc_hi, big=False)
        px(img, 28, y0 + 21, mc_hi)
        px(img, 24, y0 + 22, mc_main)
    if sleep:
        draw_zzz(img, 23, y0 + 4, mc_hi)

    return img


def build_qifrey_frame(frame_name):
    """Build one 32x32 frame for Master Qifrey (tall A-line white cloak, asymmetric glasses)."""
    img = make_canvas()
    bob = 0
    leg_l = 0
    leg_r = 0
    arm_r = 0
    magic = 0
    sleep = False

    if frame_name == "idle_1":
        bob = 1
    elif frame_name == "walk_0":
        leg_l = -1
        leg_r = 1
    elif frame_name == "walk_1":
        bob = -1
    elif frame_name == "walk_2":
        leg_l = 1
        leg_r = -1
    elif frame_name == "walk_3":
        bob = -1
    elif frame_name == "magic_0":
        arm_r = -2
        magic = 1
    elif frame_name == "magic_1":
        bob = -1
        arm_r = -3
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        bob = 3

    y0 = 1 + bob

    ROBE_L = (252, 252, 255, 255)
    ROBE_B = (224, 229, 238, 255)
    ROBE_S = (176, 184, 202, 255)
    HAIR_L = (255, 255, 255, 255)
    HAIR_B = (232, 238, 248, 255)
    HAIR_S = (190, 200, 218, 255)
    EYE_BLUE = (88, 176, 236, 255)
    BLACK_RIB = (38, 42, 56, 255)

    # Dark boots
    if not sleep:
        rect(img, 12, 28 + leg_l, 14, 30 + min(0, leg_l), BLACK_RIB)
        rect(img, 17, 28 + leg_r, 19, 30 + min(0, leg_r), BLACK_RIB)
    else:
        hline(img, 11, 20, 29, BLACK_RIB)

    # Graceful A-line flowing white witch robes
    robe_bot = 28 if not sleep else 29
    for yy in range(y0 + 16, robe_bot + 1):
        frac = yy - (y0 + 16)
        x0 = max(7, 11 - frac // 3)
        x1 = min(24, 20 + frac // 3)
        hline(img, x0, x1, yy, ROBE_B)
        hline(img, x0, x0 + 1, yy, ROBE_L)
        hline(img, x1 - 1, x1, yy, ROBE_S)

    # Tall standing white collar with dark turtleneck & subtle brass clasp
    hline(img, 13, 18, y0 + 16, BLACK_RIB)
    px(img, 15, y0 + 17, GOLD_LIGHT)
    px(img, 16, y0 + 17, GOLD_BASE)
    px(img, 15, y0 + 19, GOLD_BASE)
    px(img, 15, y0 + 21, GOLD_BASE)
    # Shoulder cape edge
    hline(img, 9, 22, y0 + 19, ROBE_S)
    hline(img, 10, 14, y0 + 19, ROBE_L)
    # Tiny golden star/moon emblem on cloak
    px(img, 13, y0 + 24, GOLD_LIGHT)
    px(img, 19, y0 + 25, GOLD_BASE)
    # Hand peeking out
    px(img, 23, y0 + 20 + arm_r, SKIN_LIGHT)

    # Head & face
    rect(img, 12, y0 + 12, 19, y0 + 15, SKIN_LIGHT)
    hline(img, 13, 18, y0 + 15, SKIN_SHAD)

    # Wispy soft white hair framing face
    rect(img, 10, y0 + 12, 11, y0 + 16, HAIR_B)
    rect(img, 20, y0 + 12, 21, y0 + 16, HAIR_S)
    hline(img, 11, 20, y0 + 11, HAIR_L)
    px(img, 12, y0 + 12, HAIR_B)
    px(img, 15, y0 + 12, HAIR_B)
    px(img, 19, y0 + 12, HAIR_S)

    # Iconic asymmetric glasses: right lens dark, left lens clear blue
    if sleep:
        hline(img, 13, 14, y0 + 14, INK)
        hline(img, 17, 18, y0 + 14, INK)
    else:
        # Dark right lens (hides missing eye)
        rect(img, 13, y0 + 13, 14, y0 + 14, (36, 40, 52, 255))
        px(img, 14, y0 + 13, (74, 82, 102, 255))
        # Gold bridge
        px(img, 15, y0 + 13, GOLD_BASE)
        px(img, 16, y0 + 13, GOLD_BASE)
        # Clear left lens + bright blue eye
        px(img, 17, y0 + 13, (216, 242, 255, 255))
        px(img, 18, y0 + 13, (255, 255, 255, 255))
        px(img, 17, y0 + 14, EYE_BLUE)
        px(img, 18, y0 + 14, INK)

    # Wide flared white pointed hat with long black ribbon & brass tip
    draw_pointed_hat(
        img,
        y_off=y0,
        crown_l=ROBE_L,
        crown_b=ROBE_B,
        crown_s=ROBE_S,
        brim_c=ROBE_B,
        brim_d=ROBE_S,
        band_c=BLACK_RIB,
        tip_c=GOLD_LIGHT,
        ribbon_c=BLACK_RIB,
        lean=0 if bob >= 0 else -1,
        wide=True,
    )

    img = add_outline(img, INK)

    W_MAIN = (96, 186, 248, 255)
    W_HI = (204, 240, 255, 255)
    if magic == 1:
        draw_magic_sparkle(img, 26, y0 + 16, W_MAIN, W_HI, big=False)
    elif magic == 2:
        draw_magic_sparkle(img, 26, y0 + 14, W_MAIN, W_HI, big=True)
        draw_magic_sparkle(img, 6, y0 + 15, W_MAIN, W_HI, big=False)
    if sleep:
        draw_zzz(img, 23, y0 + 4, W_HI)
    return img


def build_olruggio_frame(frame_name):
    """Build one 32x32 frame for Olruggio (dark A-line velvet cloak, light pompom hat, fire magic)."""
    img = make_canvas()
    bob = 0
    leg_l = 0
    leg_r = 0
    arm_r = 0
    magic = 0
    sleep = False

    if frame_name == "idle_1":
        bob = 1
    elif frame_name == "walk_0":
        leg_l = -1
        leg_r = 1
    elif frame_name == "walk_1":
        bob = -1
    elif frame_name == "walk_2":
        leg_l = 1
        leg_r = -1
    elif frame_name == "walk_3":
        bob = -1
    elif frame_name == "magic_0":
        arm_r = -2
        magic = 1
    elif frame_name == "magic_1":
        bob = -1
        arm_r = -3
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        bob = 3

    y0 = 1 + bob

    CLOAK_L = (76, 92, 128, 255)
    CLOAK_B = (48, 56, 80, 255)
    CLOAK_S = (28, 32, 46, 255)
    BLUE_TRIM = (82, 134, 202, 255)
    HAIR_L = (66, 72, 86, 255)
    HAIR_B = (36, 40, 50, 255)
    WHITE_SLEEVE = (238, 240, 246, 255)
    POMPOM = (246, 244, 234, 255)
    EYE_BLUE = (112, 174, 232, 255)

    # Dark boots
    if not sleep:
        rect(img, 12, 28 + leg_l, 14, 30 + min(0, leg_l), CLOAK_S)
        rect(img, 17, 28 + leg_r, 19, 30 + min(0, leg_r), CLOAK_S)
    else:
        hline(img, 11, 20, 29, CLOAK_S)

    # Heavy A-line dark velvet cloak with blue & gold trim
    cloak_bot = 28 if not sleep else 29
    for yy in range(y0 + 16, cloak_bot + 1):
        frac = yy - (y0 + 16)
        x0 = max(7, 11 - frac // 3)
        x1 = min(24, 20 + frac // 3)
        hline(img, x0, x1, yy, CLOAK_B)
        hline(img, x0, x0 + 1, yy, CLOAK_L)
        hline(img, x1 - 1, x1, yy, CLOAK_S)
    # Blue hem trim
    hline(img, 7 if not sleep else 8, 24 if not sleep else 23, cloak_bot - 1, BLUE_TRIM)
    # Golden belt & brass collar clasp
    hline(img, 10, 21, y0 + 21, GOLD_BASE)
    px(img, 15, y0 + 21, GOLD_LIGHT)
    px(img, 16, y0 + 21, GOLD_LIGHT)
    px(img, 15, y0 + 17, GOLD_LIGHT)
    px(img, 16, y0 + 17, GOLD_BASE)
    # White shirt sleeve cuff & hand peeking out
    px(img, 22, y0 + 19 + arm_r, WHITE_SLEEVE)
    px(img, 23, y0 + 20 + arm_r, SKIN_BASE)

    # Head & face
    rect(img, 12, y0 + 12, 19, y0 + 15, SKIN_BASE)
    # Thin beard/stubble
    hline(img, 13, 18, y0 + 15, (112, 94, 86, 255))
    # Dark tousled hair
    rect(img, 10, y0 + 12, 11, y0 + 15, HAIR_B)
    rect(img, 20, y0 + 12, 21, y0 + 15, HAIR_B)
    hline(img, 11, 20, y0 + 11, HAIR_B)
    px(img, 12, y0 + 12, HAIR_L)
    px(img, 14, y0 + 12, HAIR_B)
    px(img, 18, y0 + 12, HAIR_L)

    # Blue eyes (gruff/kind)
    if sleep:
        hline(img, 13, 14, y0 + 14, INK)
        hline(img, 17, 18, y0 + 14, INK)
    else:
        px(img, 13, y0 + 13, EYE_BLUE)
        px(img, 14, y0 + 13, (255, 255, 255, 255))
        px(img, 13, y0 + 14, INK)
        px(img, 17, y0 + 13, EYE_BLUE)
        px(img, 18, y0 + 13, (255, 255, 255, 255))
        px(img, 17, y0 + 14, INK)

    # Wide flared dark velvet hat with Qifrey's swapped light pompom!
    draw_pointed_hat(
        img,
        y_off=y0,
        crown_l=CLOAK_L,
        crown_b=CLOAK_B,
        crown_s=CLOAK_S,
        brim_c=CLOAK_B,
        brim_d=CLOAK_S,
        band_c=BLUE_TRIM,
        tip_c=GOLD_BASE,
        pompom_c=POMPOM,
        lean=0 if bob >= 0 else -1,
        wide=True,
    )
    # Diamond accent on hat band
    px(img, 13, y0 + 9, GOLD_LIGHT)
    px(img, 18, y0 + 9, GOLD_LIGHT)

    img = add_outline(img, INK)

    F_MAIN = (249, 115, 22, 255)
    F_HI = (254, 240, 138, 255)
    if magic == 1:
        draw_magic_sparkle(img, 26, y0 + 16, F_MAIN, F_HI, big=False)
    elif magic == 2:
        draw_magic_sparkle(img, 26, y0 + 14, F_MAIN, F_HI, big=True)
        draw_magic_sparkle(img, 6, y0 + 15, F_MAIN, F_HI, big=False)
    if sleep:
        draw_zzz(img, 23, y0 + 4, F_HI)
    return img


def build_brushbuddy_frame(frame_name):
    """Build one 32x32 frame for Brushbuddy (fluffy white brush-tailed creature with blue ink tip)."""
    img = make_canvas()
    FUR_L = (255, 255, 255, 255)
    FUR_B = (238, 242, 248, 255)
    FUR_S = (202, 212, 228, 255)
    INK_TIP = (56, 86, 158, 255)
    INK_HI = (96, 138, 218, 255)

    stretch = 0
    hop = 0
    tail_wag = 0
    magic = 0
    sleep = False

    if frame_name == "idle_1":
        hop = 1
        tail_wag = -1
    elif frame_name == "walk_0":
        stretch = 1
    elif frame_name == "walk_1":
        hop = -2
        tail_wag = -1
    elif frame_name == "walk_2":
        stretch = -1
    elif frame_name == "walk_3":
        hop = -1
        tail_wag = 1
    elif frame_name == "magic_0":
        hop = -1
        tail_wag = -2
        magic = 1
    elif frame_name == "magic_1":
        hop = -2
        tail_wag = -2
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        hop = 2

    by = 23 + hop

    if sleep:
        rect(img, 10, 22, 21, 28, FUR_B)
        rect(img, 11, 21, 20, 27, FUR_L)
        hline(img, 11, 20, 28, FUR_S)
        px(img, 20, 25, INK_TIP)
        px(img, 21, 26, INK_TIP)
        px(img, 20, 26, INK_HI)
        px(img, 13, 25, INK)
        px(img, 16, 25, INK)
        px(img, 12, 26, BLUSH)
        px(img, 17, 26, BLUSH)
    else:
        tx = 21 + stretch
        ty = by - 5 + tail_wag
        rect(img, tx - 1, ty + 2, tx + 2, by + 1, FUR_B)
        px(img, tx - 1, ty + 1, FUR_L)
        rect(img, tx, ty, tx + 2, ty + 2, INK_TIP)
        px(img, tx, ty, INK_HI)
        px(img, tx + 1, ty - 1, INK_TIP)

        x_head = 9 - stretch
        rect(img, x_head + 4, by, 21 + stretch, by + 5, FUR_B)
        hline(img, x_head + 5, 20 + stretch, by - 1, FUR_L)
        hline(img, x_head + 5, 20 + stretch, by + 5, FUR_S)

        rect(img, x_head, by - 3, x_head + 7, by + 4, FUR_L)
        rect(img, x_head + 1, by - 4, x_head + 6, by + 3, FUR_L)
        hline(img, x_head + 1, x_head + 6, by + 4, FUR_B)
        px(img, x_head + 1, by - 5, FUR_L)
        px(img, x_head + 5, by - 5, FUR_L)
        px(img, x_head + 2, by, INK)
        px(img, x_head + 5, by, INK)
        px(img, x_head + 1, by + 1, BLUSH)
        px(img, x_head + 6, by + 1, BLUSH)
        px(img, x_head + 3, by + 1, (228, 128, 138, 255))

        px(img, x_head + 3, by + 6, FUR_S)
        px(img, x_head + 7, by + 6, FUR_S)
        px(img, 18, by + 6, FUR_S)

    img = add_outline(img, INK)

    M_MAIN = (96, 138, 218, 255)
    M_HI = (202, 232, 255, 255)
    if magic == 1:
        draw_magic_sparkle(img, 24, by - 6, M_MAIN, M_HI, big=False)
    elif magic == 2:
        draw_magic_sparkle(img, 24, by - 8, M_MAIN, M_HI, big=True)
        draw_magic_sparkle(img, 7, by - 5, M_MAIN, M_HI, big=False)
    if sleep:
        draw_zzz(img, 23, 16, M_HI)
    return img


APPRENTICES = [
    {
        "id": "coco",
        "name": "Coco",
        "role": "Apprentice · Wind Magic",
        "season": "Summer",
        "color": "#C8D856",
        "hair": ((236, 238, 128, 255), (198, 212, 82, 255), (146, 164, 52, 255)),
        "accent": (198, 212, 82, 255),
        "accent_dark": (132, 152, 46, 255),
        "eye": (152, 174, 48, 255),
        "magic": ((196, 224, 92, 255), (248, 255, 198, 255)),
        "quote": "Magic exists to bring wonder!",
    },
    {
        "id": "agott",
        "name": "Agott Arklaum",
        "role": "Apprentice · Bestial Magic",
        "season": "Autumn",
        "color": "#8B5CF6",
        "hair": ((76, 58, 108, 255), (44, 34, 64, 255), (28, 22, 42, 255)),
        "accent": (139, 92, 246, 255),
        "accent_dark": (92, 54, 176, 255),
        "eye": (148, 96, 240, 255),
        "magic": ((156, 108, 248, 255), (232, 214, 255, 255)),
        "quote": "Draw the circle with precision.",
    },
    {
        "id": "tetia",
        "name": "Tetia",
        "role": "Apprentice · Sand Magic",
        "season": "Spring",
        "color": "#F472B6",
        "hair": ((255, 184, 218, 255), (244, 114, 182, 255), (204, 68, 134, 255)),
        "accent": (244, 114, 182, 255),
        "accent_dark": (196, 68, 132, 255),
        "eye": (228, 86, 152, 255),
        "magic": ((248, 128, 188, 255), (255, 222, 240, 255)),
        "quote": "Let's make everyone smile today!",
    },
    {
        "id": "richeh",
        "name": "Richeh",
        "role": "Apprentice · Crystal Magic",
        "season": "Winter",
        "color": "#60A5FA",
        "hair": ((222, 238, 255, 255), (147, 197, 253, 255), (96, 165, 250, 255)),
        "accent": (96, 165, 250, 255),
        "accent_dark": (56, 118, 204, 255),
        "eye": (76, 148, 232, 255),
        "magic": ((116, 192, 255, 255), (228, 246, 255, 255)),
        "quote": "...I'll do it my own way.",
    },
]

CHARACTER_META = APPRENTICES + [
    {
        "id": "qifrey",
        "name": "Qifrey",
        "role": "Master · Water Magic",
        "season": "Moon",
        "color": "#CBD5E1",
        "quote": "Never stop questioning your art.",
    },
    {
        "id": "olruggio",
        "name": "Olruggio",
        "role": "Watchful Eye · Fire Magic",
        "season": "Sun",
        "color": "#F97316",
        "quote": "Finish your work, then get some sleep.",
    },
    {
        "id": "brushbuddy",
        "name": "Brushbuddy",
        "role": "Atelier Mascot · Fudemushi",
        "season": "Ink",
        "color": "#608AD9",
        "quote": "Squeak! (Follows the magic ink)",
    },
]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    master = Image.new("RGBA", (FRAME_W * len(FRAMES), FRAME_H * len(CHARACTER_META)), CLEAR)
    atlas = {
        "frameWidth": FRAME_W,
        "frameHeight": FRAME_H,
        "frames": FRAMES,
        "characters": [],
    }

    for row_idx, meta in enumerate(CHARACTER_META):
        cid = meta["id"]
        sheet = Image.new("RGBA", (FRAME_W * len(FRAMES), FRAME_H), CLEAR)
        for col_idx, fname in enumerate(FRAMES):
            if cid in ("coco", "agott", "tetia", "richeh"):
                frame = build_apprentice_frame(meta, fname)
            elif cid == "qifrey":
                frame = build_qifrey_frame(fname)
            elif cid == "olruggio":
                frame = build_olruggio_frame(fname)
            else:
                frame = build_brushbuddy_frame(fname)
            sheet.paste(frame, (col_idx * FRAME_W, 0))
            master.paste(frame, (col_idx * FRAME_W, row_idx * FRAME_H))
            if fname == "idle_0":
                frame.save(OUT_DIR / f"{cid}_idle.png")

        sheet.save(OUT_DIR / f"{cid}.png")
        atlas["characters"].append({
            "id": cid,
            "name": meta["name"],
            "role": meta["role"],
            "season": meta["season"],
            "color": meta["color"],
            "quote": meta["quote"],
            "sheet": f"sprites/{cid}.png",
            "idle": f"sprites/{cid}_idle.png",
            "row": row_idx,
        })

    master.save(OUT_DIR / "master_sheet.png")
    with open(OUT_DIR / "atlas.json", "w", encoding="utf-8") as f:
        json.dump(atlas, f, indent=2)

    scale = 4
    pad = 12
    label_w = 140
    pw = label_w + master.width * scale + pad * 2
    ph = master.height * scale + pad * 2 + 28
    preview = Image.new("RGBA", (pw, ph), (26, 23, 34, 255))
    draw = ImageDraw.Draw(preview)

    col_labels = ["idle 0", "idle 1", "walk 0", "walk 1", "walk 2", "walk 3", "magic 0", "magic 1", "sleep"]
    for i, lbl in enumerate(col_labels):
        draw.text((label_w + pad + i * FRAME_W * scale + 24, 10), lbl, fill=(212, 200, 176, 255))

    for row_idx, meta in enumerate(CHARACTER_META):
        y = 28 + pad + row_idx * FRAME_H * scale
        bg = (34, 30, 44, 255) if row_idx % 2 == 0 else (42, 37, 54, 255)
        draw.rectangle([pad, y, pw - pad, y + FRAME_H * scale - 2], fill=bg)
        draw.text((pad + 10, y + 48), meta["name"], fill=(248, 242, 228, 255))
        draw.text((pad + 10, y + 66), meta["season"], fill=(176, 166, 148, 255))

    scaled = master.resize((master.width * scale, master.height * scale), Image.Resampling.NEAREST)
    preview.alpha_composite(scaled, (label_w + pad, 28 + pad))
    preview.save(OUT_DIR / "preview_4x.png")
    print(f"Polished spritesheets generated in {OUT_DIR}")


if __name__ == "__main__":
    main()
