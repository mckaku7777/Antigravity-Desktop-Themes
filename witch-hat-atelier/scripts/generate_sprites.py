#!/usr/bin/env python3
"""
Witch Hat Atelier — Reference-Accurate 64x80 Pixel Art Sprite Generator
Faithfully models all 11 characters from Kamome Shirahama's official sheets:
  1. Coco        (blue cone hat, white panel, yellow-green bob, blue split cloak, yellow shoes)
  2. Qifrey      (tall slender man, spiky silver-white hair, gold monocle, white robe & gold flaps)
  3. Brushbuddy  (tiny ALL cream-white curled fluffy caterpillar, dot eyes, NO blue tail tip)
  4. Agott       (short curly black cloud hair, serious face, cream pleated dress, black tights)
  5. Tetia       (curly dusty peach-pink high pigtails, beaming smile, hands clasped, tan boots)
  6. Richeh      (long straight pale ice-blue hair, quiet face, cream dress, grey cuffed boots)
  7. Olruggio    (tall man, black gold-trimmed hat, stubble/beard, black/royal-blue cape, spiral belt)
  8. Tartah      (olive-green hat, messy copper-orange hair, green jagged cloak, cream tunic)
  9. Euini       (deep green gold-halo hat, black bangs hiding eyes, dark emerald-lined cape, red sash)
 10. Nolnoa      (older master, round glasses, white beard, brown mantle, olive cloak, grey apron)
 11. Alaira      (tall brown-skinned woman, winged auburn hair, grey feather hat, gold cape, blue boots)

Frames per sheet (horizontal strip, 576x80 RGBA):
  0: idle_0   1: idle_1
  2: walk_0   3: walk_1   4: walk_2   5: walk_3
  6: magic_0  7: magic_1
  8: sleep_0
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent.parent / "sprites"
FRAME_W = 64
FRAME_H = 80
FRAMES = [
    "idle_0", "idle_1",
    "walk_0", "walk_1", "walk_2", "walk_3",
    "magic_0", "magic_1",
    "sleep_0",
]

INK = (28, 22, 32, 255)
INK_SOFT = (68, 56, 74, 255)
CLEAR = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)

# Skin palettes
SKIN_L = (255, 240, 226, 255)
SKIN_B = (248, 222, 200, 255)
SKIN_S = (224, 186, 160, 255)

BROWN_SKIN_L = (182, 136, 98, 255)
BROWN_SKIN_B = (158, 114, 80, 255)
BROWN_SKIN_S = (122, 82, 56, 255)

# Apprentice cream dress palette
CREAM_L = (248, 242, 228, 255)
CREAM_B = (232, 224, 206, 255)
CREAM_S = (196, 186, 168, 255)
CREAM_D = (154, 144, 128, 255)

# Shared metals
GOLD_L = (250, 224, 122, 255)
GOLD_B = (218, 174, 68, 255)
GOLD_S = (158, 118, 42, 255)

BLUSH = (238, 158, 160, 255)
MOUTH = (162, 92, 94, 255)


def canvas():
    return Image.new("RGBA", (FRAME_W, FRAME_H), CLEAR)


def px(img, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < FRAME_W and 0 <= y < FRAME_H:
        img.putpixel((x, y), c)


def hline(img, x0, x1, y, c):
    y = int(round(y))
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(int(round(x0)), int(round(x1)) + 1):
        px(img, x, y, c)


def vline(img, x, y0, y1, c):
    x = int(round(x))
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(int(round(y0)), int(round(y1)) + 1):
        px(img, x, y, c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(int(round(y0)), int(round(y1)) + 1):
        hline(img, x0, x1, y, c)


def ellipse(img, cx, cy, rx, ry, c):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0 and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(img, x, y, c)


def line(img, x0, y0, x1, y1, c):
    steps = max(abs(int(x1 - x0)), abs(int(y1 - y0)), 1)
    for i in range(steps + 1):
        t = i / steps
        px(img, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)


def outline(img, color=INK):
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
                        dst[x, y] = color
                        break
    return out


def sparkle(img, cx, cy, col_m, col_h, size=3):
    px(img, cx, cy, WHITE)
    for d in range(1, size + 1):
        c = col_h if d == 1 else col_m
        px(img, cx - d, cy, c)
        px(img, cx + d, cy, c)
        px(img, cx, cy - d, c)
        px(img, cx, cy + d, c)


def draw_zzz(img, x, y, c=(224, 232, 255, 255)):
    hline(img, x, x + 4, y, c)
    px(img, x + 3, y + 1, c)
    px(img, x + 2, y + 2, c)
    px(img, x + 1, y + 3, c)
    hline(img, x, x + 4, y + 4, c)
    hline(img, x - 4, x - 2, y + 6, c)
    px(img, x - 3, y + 7, c)
    hline(img, x - 4, x - 2, y + 8, c)


def anim_params(frame_name):
    bob = leg_l = leg_r = arm_l = arm_r = magic = 0
    sleep = False
    if frame_name == "idle_1":
        bob = 1
    elif frame_name == "walk_0":
        leg_l, leg_r = -2, 2
        arm_l, arm_r = 2, -2
    elif frame_name == "walk_1":
        bob = -1
    elif frame_name == "walk_2":
        leg_l, leg_r = 2, -2
        arm_l, arm_r = -2, 2
    elif frame_name == "walk_3":
        bob = -1
    elif frame_name == "magic_0":
        arm_r = -3
        magic = 1
    elif frame_name == "magic_1":
        bob = -1
        arm_l = -1
        arm_r = -5
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        bob = 2
    return bob, leg_l, leg_r, arm_l, arm_r, magic, sleep


def draw_pleated_cross_panel(img, cx, y0, y1):
    """Distinctive ribbed/cross-hatched bodice panel worn by Agott, Tetia & Richeh."""
    rect(img, cx - 3, y0, cx + 3, y1, CREAM_L)
    for yy in range(y0, y1 + 1):
        px(img, cx, yy, CREAM_D)
        if yy % 2 == 0:
            line(img, cx - 3, yy, cx, yy + 2, CREAM_S)
            line(img, cx + 3, yy, cx, yy + 2, CREAM_S)


def draw_small_eye(img, x, y, iris_c, sleep=False, happy=False):
    if sleep or happy:
        hline(img, x, x + 2, y + 1, INK)
        return
    hline(img, x, x + 2, y, INK)
    px(img, x, y + 1, WHITE)
    px(img, x + 1, y + 1, iris_c)
    px(img, x + 2, y + 1, INK)
    px(img, x + 1, y + 2, iris_c)
    px(img, x + 2, y + 2, INK)


# ─────────────────────────────────────────────────────────────────────────────
# 1. COCO (blue cone hat w/ white triangle front, yellow-green bob, blue split cloak, yellow shoes)
# ─────────────────────────────────────────────────────────────────────────────
def draw_coco(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 28 + bob
    BL_L, BL_B, BL_S = (108, 168, 196, 255), (72, 134, 164, 255), (46, 94, 120, 255)
    GR_L, GR_B, GR_S = (202, 224, 122, 255), (164, 194, 92, 255), (120, 148, 62, 255)
    TIGHT = (38, 36, 46, 255)
    SHOE = (206, 172, 62, 255)
    SHOE_S = (148, 118, 36, 255)

    # Legs & yellow shoes
    if not sleep:
        rect(img, 26, 68 + ll, 28, 74 + ll, TIGHT)
        rect(img, 35, 68 + lr, 37, 74 + lr, TIGHT)
        rect(img, 25, 74 + ll, 29, 76 + ll, SHOE)
        hline(img, 25, 29, 76 + ll, SHOE_S)
        rect(img, 34, 74 + lr, 38, 76 + lr, SHOE)
        hline(img, 34, 38, 76 + lr, SHOE_S)
    else:
        rect(img, 25, 74, 30, 77, SHOE_S)
        rect(img, 33, 74, 38, 77, SHOE_S)

    # Cream pleated skirt underneath
    for yy in range(y + 23, min(69, y + 40)):
        hw = 7 + (yy - (y + 23)) // 3
        hline(img, 31 - hw, 32 + hw, yy, CREAM_B)
        hline(img, 31 - hw, 31 - hw + 2, yy, CREAM_L)
        hline(img, 32 + hw - 2, 32 + hw, yy, CREAM_S)
        if yy % 4 == 0:
            px(img, 28, yy, CREAM_S)
            px(img, 35, yy, CREAM_S)

    # Iconic split BLUE cape-cloak (two long front panels + flared side wings)
    for yy in range(y + 16, min(65, y + 36)):
        t = (yy - (y + 16)) / 20.0
        # Back wing flare
        wx = 9 + int(t * 7)
        hline(img, 31 - wx, 32 - 6, yy, BL_S)
        hline(img, 31 + 6, 32 + wx, yy, BL_S)
        # Front blue rectangular panels with small black buttons
        hline(img, 25, 30, yy, BL_B)
        hline(img, 33, 38, yy, BL_B)
        px(img, 25, yy, BL_L)
        px(img, 38, yy, BL_S)
    # Small black buttons & pocket slits
    for by in (y + 20, y + 23):
        px(img, 27, by, INK)
        px(img, 36, by, INK)
    vline(img, 26, y + 29, y + 32, INK_SOFT)
    vline(img, 37, y + 29, y + 32, INK_SOFT)
    # Black pointed collar bow tie
    px(img, 31, y + 16, INK); px(img, 32, y + 16, INK)
    px(img, 30, y + 17, INK); px(img, 33, y + 17, INK)
    px(img, 31, y + 18, INK); px(img, 32, y + 18, INK)
    # Arms peeking out (outstretched cute sleeves)
    line(img, 21, y + 20, 15, y + 24 + al, CREAM_L)
    line(img, 21, y + 21, 15, y + 25 + al, CREAM_S)
    ellipse(img, 14, y + 25 + al, 1.8, 1.8, SKIN_B)
    line(img, 42, y + 20, 48, y + 24 + ar, CREAM_L)
    line(img, 42, y + 21, 48, y + 25 + ar, CREAM_S)
    ellipse(img, 49, y + 25 + ar, 1.8, 1.8, SKIN_B)

    # Head & yellow-green bob
    ellipse(img, 31.5, y + 9.5, 6.2, 6.0, SKIN_B)
    ellipse(img, 29.5, y + 8.5, 3.2, 3.2, SKIN_L)
    # Bob hair framing face
    rect(img, 24, y + 6, 26, y + 14, GR_B)
    vline(img, 24, y + 8, y + 13, GR_L)
    rect(img, 37, y + 6, 39, y + 14, GR_S)
    vline(img, 38, y + 7, y + 13, GR_B)
    hline(img, 25, 38, y + 4, GR_B)
    hline(img, 26, 34, y + 4, GR_L)
    px(img, 29, y + 5, GR_B); px(img, 33, y + 5, GR_B)
    # Round warm eyes & gentle smile
    draw_small_eye(img, 27, y + 9, (92, 128, 52, 255), sleep=sleep, happy=(magic == 2))
    draw_small_eye(img, 34, y + 9, (92, 128, 52, 255), sleep=sleep, happy=(magic == 2))
    px(img, 26, y + 11, BLUSH); px(img, 37, y + 11, BLUSH)
    hline(img, 30, 33, y + 13, MOUTH)

    # Iconic BLUE cone hat with WHITE triangle forehead panel & YELLOW tassel!
    for dy in range(0, 16):
        yy = y - 12 + dy
        hw = 1 + int((dy / 15.0) * 6.5)
        for x in range(31 - hw, 32 + hw + 1):
            if dy >= 9 and abs(x - 31.5) <= (dy - 8) * 0.9:
                px(img, x, yy, CREAM_L if x < 32 else CREAM_B)
            else:
                px(img, x, yy, BL_L if x < 30 else (BL_B if x < 34 else BL_S))
    # Yellow tassel at tip
    rect(img, 31, y - 14, 33, y - 12, GOLD_B)
    px(img, 31, y - 14, GOLD_L)

    img = outline(img)
    if magic == 1:
        sparkle(img, 53, y + 20, GR_B, GR_L, 3)
    elif magic == 2:
        sparkle(img, 54, y + 16, GR_B, GR_L, 4)
        sparkle(img, 10, y + 18, GR_B, GR_L, 3)
    if sleep:
        draw_zzz(img, 48, y - 4, GR_L)
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 2. QIFREY (TALL slender man, spiky silver-white hair, gold monocle, broad white cape w/ gold flaps)
# ─────────────────────────────────────────────────────────────────────────────
def draw_qifrey(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 14 + bob
    RH, RB, RS = (250, 248, 242, 255), (228, 224, 214, 255), (182, 176, 166, 255)
    WH, WB, WS = (244, 244, 246, 255), (212, 214, 220, 255), (168, 172, 182, 255)
    BLK = (34, 32, 38, 255)
    BOOT = (62, 42, 34, 255)

    # Tall chunky dark brown boots
    if not sleep:
        rect(img, 24, 67 + ll, 29, 76 + ll, BOOT)
        rect(img, 34, 67 + lr, 39, 76 + lr, BOOT)
        hline(img, 24, 29, 68 + ll, (96, 68, 52, 255))
        hline(img, 34, 39, 68 + lr, (96, 68, 52, 255))
    else:
        rect(img, 24, 73, 39, 77, BOOT)

    # Long flowing ivory pleated inner robe
    for yy in range(y + 19, min(69, y + 54)):
        t = (yy - (y + 19)) / 35.0
        hw = 7 + int(t * 7)
        hline(img, 31 - hw, 32 + hw, yy, RB)
        if yy % 2 == 0 or True:
            for fx in (28, 31, 35):
                px(img, fx, yy, RS)
    # Brown belt at waist
    hline(img, 24, 39, y + 32, (82, 58, 42, 255))
    hline(img, 24, 39, y + 33, (62, 42, 30, 255))

    # Broad sweeping outer cape (dramatic wide silhouette!)
    for yy in range(y + 17, min(67, y + 51)):
        t = (yy - (y + 17)) / 34.0
        wx = 11 + int(t * 9)
        hline(img, 31 - wx, 25 - int(t * 2), yy, RB)
        hline(img, 31 - wx, 31 - wx + 2, yy, RH)
        hline(img, 38 + int(t * 2), 32 + wx, yy, RB)
        hline(img, 32 + wx - 2, 32 + wx, yy, RS)

    # Iconic diagonal gold-embroidered shoulder flaps!
    for i in range(0, 10):
        lx, ly = 22 - i // 2, y + 18 + i
        rx, ry = 41 + i // 2, y + 18 + i
        rect(img, lx - 3, ly, lx + 2, ly + 1, RH)
        rect(img, rx - 2, ry, rx + 3, ry + 1, RH)
        if i % 2 == 0:
            px(img, lx, ly, GOLD_B)
            px(img, rx, ry, GOLD_B)
    # Black turtleneck collar + gold sun/crescent clasp & tassel
    rect(img, 27, y + 16, 36, y + 23, BLK)
    hline(img, 25, 38, y + 19, GOLD_B)
    hline(img, 27, 36, y + 19, GOLD_L)
    vline(img, 31, y + 20, y + 26, GOLD_B)
    px(img, 32, y + 26, GOLD_L)
    # Black inner sleeves
    rect(img, 18, y + 24 + al, 20, y + 36 + al, BLK)
    rect(img, 43, y + 24 + ar, 45, y + 36 + ar, BLK)
    ellipse(img, 18, y + 38 + al, 1.8, 1.8, SKIN_L)
    ellipse(img, 45, y + 38 + ar, 1.8, 1.8, SKIN_L)

    # Masculine angular face (NOT round/girlish!)
    rect(img, 27, y + 7, 36, y + 13, SKIN_L)
    hline(img, 28, 35, y + 14, SKIN_B)
    hline(img, 29, 34, y + 15, SKIN_S)
    # Spiky silver-white hair fanning out under hat
    hline(img, 24, 39, y + 6, WB)
    for sx, sy in ((22, y + 7), (23, y + 9), (24, y + 10), (41, y + 7), (40, y + 9), (39, y + 10)):
        rect(img, sx, sy, sx + 1, sy + 1, WH if sx < 32 else WS)
    px(img, 28, y + 7, WH); px(img, 33, y + 7, WB)
    # Asymmetric gold glasses/monocle (right eye dark/tinted, left eye clear calm!)
    if sleep:
        hline(img, 28, 30, y + 10, INK)
        hline(img, 33, 35, y + 10, INK)
    else:
        rect(img, 28, y + 9, 30, y + 11, (48, 52, 62, 255))
        px(img, 28, y + 9, GOLD_L)
        px(img, 31, y + 10, GOLD_B)
        px(img, 32, y + 10, GOLD_B)
        px(img, 33, y + 9, INK); px(img, 34, y + 9, INK)
        px(img, 33, y + 10, (112, 168, 224, 255)); px(img, 34, y + 10, INK)
    # Confident calm smile
    hline(img, 30, 33, y + 13, MOUTH)

    # Tall sharp WHITE cone hat + long curved BLACK ribbon trailing right!
    for dy in range(0, 18):
        yy = y - 12 + dy
        hw = 1 + int((dy / 17.0) * 7.5)
        for x in range(31 - hw, 32 + hw + 1):
            px(img, x, yy, RH if x < 31 else (RB if x < 35 else RS))
    hline(img, 23, 40, y + 5, RS)
    # Curved black ribbon trailing down right side
    for dy in range(0, 26):
        rx = 33 + int(dy * 0.52)
        if rx < 50:
            px(img, rx, y - 11 + dy, BLK)

    img = outline(img)
    if magic == 1:
        sparkle(img, 54, y + 26, (96, 186, 248, 255), (208, 242, 255, 255), 3)
    elif magic == 2:
        sparkle(img, 54, y + 22, (96, 186, 248, 255), (208, 242, 255, 255), 4)
        sparkle(img, 9, y + 26, (96, 186, 248, 255), (208, 242, 255, 255), 3)
    if sleep:
        draw_zzz(img, 48, y - 2, (208, 242, 255, 255))
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 3. BRUSHBUDDY (Tiny ALL cream-white curled fluffy caterpillar — NO blue tail!)
# ─────────────────────────────────────────────────────────────────────────────
def draw_brushbuddy(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    FL, FB, FS = (252, 248, 238, 255), (236, 228, 214, 255), (202, 194, 178, 255)
    hop = -2 if fname in ("walk_1", "magic_1") else (-1 if fname == "walk_3" else 0)
    by = 66 + hop

    if sleep:
        # Curled up cream snowball
        ellipse(img, 32, 70, 9.5, 6.2, FB)
        ellipse(img, 30, 68, 7.0, 4.5, FL)
        px(img, 27, 69, INK); px(img, 31, 69, INK)
        ellipse(img, 41, 71, 3.0, 3.0, FL)
    else:
        # Iconic cute U/S-curled cream-white fudemushi body + round pompom tail!
        st = 1 if fname == "walk_0" else (-1 if fname == "walk_2" else 0)
        # Body bottom curve
        ellipse(img, 30, by + 5, 10 + st, 4.2, FB)
        ellipse(img, 30, by + 4, 8 + st, 2.8, FL)
        hline(img, 22, 38, by + 8, FS)
        # Rising rounded head on the left
        ellipse(img, 23 - st, by - 2, 4.8, 5.8, FB)
        ellipse(img, 22 - st, by - 3, 3.8, 4.4, FL)
        # Cute tiny dot eyes looking forward!
        px(img, 21 - st, by - 3, INK)
        px(img, 24 - st, by - 3, INK)
        # Tiny fluffy cream tail pompom on the right (ALL CREAM, NO BLUE!)
        ellipse(img, 40 + st, by + 5, 3.4, 3.2, FL)
        px(img, 42 + st, by + 6, FB)

    img = outline(img)
    if magic == 1:
        sparkle(img, 44, by - 8, (218, 174, 68, 255), (254, 240, 172, 255), 2)
    elif magic == 2:
        sparkle(img, 44, by - 10, (218, 174, 68, 255), (254, 240, 172, 255), 3)
        sparkle(img, 14, by - 8, (218, 174, 68, 255), (254, 240, 172, 255), 2)
    if sleep:
        draw_zzz(img, 42, 54, (240, 234, 222, 255))
    return img


def draw_atelier_outfit(img, y, ll, lr, al, ar, sleep, cream_l, cream_b, cream_s, bl_l, bl_b, bl_s):
    """Shared Qifrey's Atelier apprentice uniform (exact match to Coco's outfit)."""
    TIGHT = (38, 36, 46, 255)
    SHOE = (206, 172, 62, 255)
    SHOE_S = (148, 118, 36, 255)

    # Legs & mustard-yellow shoes
    if not sleep:
        rect(img, 26, 68 + ll, 28, 74 + ll, TIGHT)
        rect(img, 35, 68 + lr, 37, 74 + lr, TIGHT)
        rect(img, 25, 74 + ll, 29, 76 + ll, SHOE)
        hline(img, 25, 29, 76 + ll, SHOE_S)
        rect(img, 34, 74 + lr, 38, 76 + lr, SHOE)
        hline(img, 34, 38, 76 + lr, SHOE_S)
    else:
        rect(img, 25, 74, 30, 77, SHOE_S)
        rect(img, 33, 74, 38, 77, SHOE_S)

    # Cream pleated skirt underneath
    for yy in range(y + 23, min(70, y + 44)):
        hw = 7 + min(5, (yy - (y + 23)) // 3)
        hline(img, 31 - hw, 32 + hw, yy, cream_b)
        hline(img, 31 - hw, 31 - hw + 2, yy, cream_l)
        hline(img, 32 + hw - 2, 32 + hw, yy, cream_s)
        if yy % 4 == 0:
            px(img, 28, yy, cream_s)
            px(img, 35, yy, cream_s)

    # Iconic split BLUE cape-cloak (two front panels + flared side wings)
    for yy in range(y + 16, min(65, y + 36)):
        t = (yy - (y + 16)) / 20.0
        wx = 9 + int(t * 7)
        hline(img, 31 - wx, 32 - 6, yy, bl_s)
        hline(img, 31 + 6, 32 + wx, yy, bl_s)
        hline(img, 25, 30, yy, bl_b)
        hline(img, 33, 38, yy, bl_b)
        px(img, 25, yy, bl_l)
        px(img, 38, yy, bl_s)

    # Small black buttons & pocket slits
    for by in (y + 20, y + 23):
        px(img, 27, by, INK)
        px(img, 36, by, INK)
    vline(img, 26, y + 29, y + 32, INK_SOFT)
    vline(img, 37, y + 29, y + 32, INK_SOFT)

    # Black pointed collar bow tie
    px(img, 31, y + 16, INK); px(img, 32, y + 16, INK)
    px(img, 30, y + 17, INK); px(img, 33, y + 17, INK)
    px(img, 31, y + 18, INK); px(img, 32, y + 18, INK)

    # Outstretched cream sleeves & hands
    line(img, 21, y + 20, 15, y + 24 + al, cream_l)
    line(img, 21, y + 21, 15, y + 25 + al, cream_s)
    ellipse(img, 14, y + 25 + al, 1.8, 1.8, SKIN_B)
    line(img, 42, y + 20, 48, y + 24 + ar, cream_l)
    line(img, 42, y + 21, 48, y + 25 + ar, cream_s)
    ellipse(img, 49, y + 25 + ar, 1.8, 1.8, SKIN_B)


def draw_atelier_hat(img, y, cream_l, cream_b, bl_l, bl_b, bl_s):
    """Shared Qifrey's Atelier blue cone hat with white triangle panel & gold tassel."""
    for dy in range(0, 16):
        yy = y - 12 + dy
        hw = 1 + int((dy / 15.0) * 6.5)
        for x in range(31 - hw, 32 + hw + 1):
            if dy >= 9 and abs(x - 31.5) <= (dy - 8) * 0.9:
                px(img, x, yy, cream_l if x < 32 else cream_b)
            else:
                px(img, x, yy, bl_l if x < 30 else (bl_b if x < 34 else bl_s))
    rect(img, 31, y - 14, 33, y - 12, GOLD_B)
    px(img, 31, y - 14, GOLD_L)


# ─────────────────────────────────────────────────────────────────────────────
# 4. AGOTT ARKLAUM (short curly jet-black hair + Coco's Atelier uniform & hat)
# ─────────────────────────────────────────────────────────────────────────────
def draw_agott(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 26 + bob
    HR_L, HR_B, HR_S = (66, 56, 84, 255), (34, 28, 46, 255), (20, 16, 28, 255)
    BL_L, BL_B, BL_S = (108, 168, 196, 255), (72, 134, 164, 255), (46, 94, 120, 255)

    # Coco's Qifrey's Atelier uniform
    draw_atelier_outfit(img, y, ll, lr, al, ar, sleep, CREAM_L, CREAM_B, CREAM_S, BL_L, BL_B, BL_S)

    # Short curly jet-black cloud hair peeking fluffily around her face & hat!
    ellipse(img, 31.5, y + 6.5, 9.8, 6.2, HR_B)
    ellipse(img, 26.5, y + 6.0, 4.0, 3.6, HR_L)
    ellipse(img, 37.5, y + 7.2, 4.0, 3.6, HR_S)
    for cx, cy in ((22, y + 7), (22, y + 11), (41, y + 7), (41, y + 11), (25, y + 13), (38, y + 13)):
        ellipse(img, cx, cy, 2.3, 2.0, HR_B if cx < 35 else HR_S)

    # Serious composed face
    ellipse(img, 31.5, y + 9.8, 5.8, 5.2, SKIN_B)
    ellipse(img, 29.8, y + 9.0, 3.0, 2.8, SKIN_L)
    hline(img, 26, 37, y + 6, HR_B)
    px(img, 28, y + 7, HR_B); px(img, 31, y + 7, HR_B); px(img, 35, y + 7, HR_S)
    draw_small_eye(img, 27, y + 9, (98, 74, 146, 255), sleep=sleep)
    draw_small_eye(img, 34, y + 9, (98, 74, 146, 255), sleep=sleep)
    hline(img, 30, 32, y + 13, MOUTH)

    # Coco's blue/white cone hat with gold tassel
    draw_atelier_hat(img, y, CREAM_L, CREAM_B, BL_L, BL_B, BL_S)

    img = outline(img)
    if magic == 1:
        sparkle(img, 53, y + 20, (139, 92, 246, 255), (222, 200, 255, 255), 3)
    elif magic == 2:
        sparkle(img, 54, y + 16, (139, 92, 246, 255), (222, 200, 255, 255), 4)
        sparkle(img, 10, y + 18, (139, 92, 246, 255), (222, 200, 255, 255), 3)
    if sleep:
        draw_zzz(img, 48, y - 4, (222, 200, 255, 255))
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 5. TETIA (curly dusty peach-pink high pigtails + Coco's Atelier uniform & hat)
# ─────────────────────────────────────────────────────────────────────────────
def draw_tetia(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 25 + bob
    PK_L, PK_B, PK_S = (234, 182, 168, 255), (206, 144, 132, 255), (168, 108, 98, 255)
    BL_L, BL_B, BL_S = (108, 168, 196, 255), (72, 134, 164, 255), (46, 94, 120, 255)

    # Coco's Qifrey's Atelier uniform
    draw_atelier_outfit(img, y, ll, lr, al, ar, sleep, CREAM_L, CREAM_B, CREAM_S, BL_L, BL_B, BL_S)

    # High curly dusty peach-pink pigtails bouncing on both sides beneath the hat!
    ellipse(img, 20, y + 7, 3.8, 3.6, PK_B)
    ellipse(img, 19, y + 13, 3.5, 4.8, PK_S)
    ellipse(img, 43, y + 7, 3.8, 3.6, PK_B)
    ellipse(img, 44, y + 13, 3.5, 4.8, PK_S)

    # Hair framing face & beaming cheerful smile
    ellipse(img, 31.5, y + 8.5, 6.2, 5.4, PK_B)
    ellipse(img, 29.5, y + 6.5, 4.0, 2.8, PK_L)
    ellipse(img, 31.5, y + 10.0, 5.8, 5.2, SKIN_B)
    ellipse(img, 29.8, y + 9.2, 3.0, 2.8, SKIN_L)
    hline(img, 26, 37, y + 6, PK_L)
    px(img, 28, y + 7, PK_B); px(img, 32, y + 7, PK_B); px(img, 35, y + 7, PK_S)
    draw_small_eye(img, 27, y + 9, (192, 108, 106, 255), sleep=sleep, happy=(magic == 2 or fname == "idle_1"))
    draw_small_eye(img, 34, y + 9, (192, 108, 106, 255), sleep=sleep, happy=(magic == 2 or fname == "idle_1"))
    px(img, 26, y + 11, BLUSH); px(img, 37, y + 11, BLUSH)
    hline(img, 29, 34, y + 13, MOUTH)
    px(img, 31, y + 14, (224, 128, 134, 255))

    # Coco's blue/white cone hat with gold tassel
    draw_atelier_hat(img, y, CREAM_L, CREAM_B, BL_L, BL_B, BL_S)

    img = outline(img)
    if magic == 1:
        sparkle(img, 53, y + 20, (244, 114, 182, 255), (255, 218, 238, 255), 3)
    elif magic == 2:
        sparkle(img, 54, y + 16, (244, 114, 182, 255), (255, 218, 238, 255), 4)
        sparkle(img, 10, y + 18, (244, 114, 182, 255), (255, 218, 238, 255), 3)
    if sleep:
        draw_zzz(img, 48, y - 4, (255, 218, 238, 255))
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 6. RICHEH (long silky pale ice-blue hair + Coco's Atelier uniform & hat)
# ─────────────────────────────────────────────────────────────────────────────
def draw_richeh(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 30 + bob
    HR_L, HR_B, HR_S = (212, 228, 238, 255), (168, 198, 218, 255), (122, 156, 180, 255)
    BL_L, BL_B, BL_S = (108, 168, 196, 255), (72, 134, 164, 255), (46, 94, 120, 255)

    # Coco's Qifrey's Atelier uniform
    draw_atelier_outfit(img, y, ll, lr, al, ar, sleep, CREAM_L, CREAM_B, CREAM_S, BL_L, BL_B, BL_S)

    # Long silky pale ice-blue hair cascading down BOTH sides of her cloak!
    for yy in range(y + 5, min(62, y + 31)):
        w_l = 8 + (yy - (y + 5)) // 12
        hline(img, 31 - w_l, 25, yy, HR_B)
        px(img, 31 - w_l, yy, HR_L)
        hline(img, 38, 32 + w_l, yy, HR_B)
        px(img, 32 + w_l, yy, HR_S)
    ellipse(img, 31.5, y + 7.0, 6.8, 4.8, HR_B)
    ellipse(img, 29.5, y + 5.5, 4.0, 2.5, HR_L)

    # Quiet calm round face
    ellipse(img, 31.5, y + 9.8, 5.6, 5.0, SKIN_B)
    ellipse(img, 29.8, y + 9.0, 2.8, 2.6, SKIN_L)
    px(img, 28, y + 6, HR_B); px(img, 35, y + 6, HR_B)
    draw_small_eye(img, 27, y + 9, (74, 134, 186, 255), sleep=sleep)
    draw_small_eye(img, 34, y + 9, (74, 134, 186, 255), sleep=sleep)
    px(img, 31, y + 13, MOUTH); px(img, 32, y + 13, MOUTH)

    # Coco's blue/white cone hat with gold tassel
    draw_atelier_hat(img, y, CREAM_L, CREAM_B, BL_L, BL_B, BL_S)

    img = outline(img)
    if magic == 1:
        sparkle(img, 53, y + 20, (96, 165, 250, 255), (218, 240, 255, 255), 3)
    elif magic == 2:
        sparkle(img, 54, y + 16, (96, 165, 250, 255), (218, 240, 255, 255), 4)
        sparkle(img, 10, y + 18, (96, 165, 250, 255), (218, 240, 255, 255), 3)
    if sleep:
        draw_zzz(img, 48, y - 4, (218, 240, 255, 255))
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 7. OLRUGGIO (TALL man, black gold-trimmed hat, beard/stubble, black/royal-blue cape, spiral belt)
# ─────────────────────────────────────────────────────────────────────────────
def draw_olruggio(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 16 + bob
    BLK_L, BLK_B, BLK_S = (58, 60, 74, 255), (34, 34, 44, 255), (20, 20, 28, 255)
    RY_L, RY_B, RY_S = (76, 138, 212, 255), (44, 102, 178, 255), (28, 66, 122, 255)
    BRZ_L, BRZ_B = (158, 122, 86, 255), (108, 78, 52, 255)

    # White trousers & black strapped shoes
    if not sleep:
        rect(img, 26, 68 + ll, 28, 74 + ll, CREAM_B)
        rect(img, 35, 68 + lr, 37, 74 + lr, CREAM_B)
        rect(img, 25, 74 + ll, 29, 76 + ll, BLK_S)
        rect(img, 34, 74 + lr, 38, 76 + lr, BLK_S)
    else:
        rect(img, 25, 73, 38, 77, BLK_S)

    # Long black robe + dramatic royal-blue lined cape
    for yy in range(y + 17, min(69, y + 52)):
        t = (yy - (y + 17)) / 35.0
        wx = 10 + int(t * 9)
        hw = 7 + int(t * 4)
        # Outer black cape
        hline(img, 31 - wx, 32 + wx, yy, BLK_B)
        hline(img, 31 - wx, 31 - wx + 2, yy, BLK_L)
        # Vibrant royal-blue cape lining flanking torso!
        if yy < y + 40:
            hline(img, 31 - wx + 4, 26, yy, RY_B)
            hline(img, 37, 32 + wx - 4, yy, RY_B)
            if yy % 4 == 0:
                px(img, 24 - int(t * 2), yy, GOLD_B)
                px(img, 39 + int(t * 2), yy, GOLD_B)
        else:
            # Blue inner lining peeking bottom right
            hline(img, 32 + hw + 1, 32 + wx - 2, yy, RY_S)
        # Inner black skirt
        if yy >= y + 32:
            hline(img, 31 - hw, 32 + hw, yy, BLK_S)

    # White shirt peeking at upper chest + gold clasp & tassels
    rect(img, 27, y + 18, 36, y + 29, CREAM_L)
    vline(img, 31, y + 17, y + 25, GOLD_B)
    px(img, 32, y + 25, GOLD_L)
    # Ornate bronze DOUBLE-SPIRAL belt buckle!
    hline(img, 23, 40, y + 30, BRZ_B)
    ellipse(img, 29, y + 30, 2.2, 2.2, BRZ_L)
    ellipse(img, 34, y + 30, 2.2, 2.2, BRZ_L)
    px(img, 29, y + 30, BRZ_B); px(img, 34, y + 30, BRZ_B)

    # Hands
    ellipse(img, 18, y + 38 + al, 1.8, 1.8, SKIN_B)
    ellipse(img, 45, y + 38 + ar, 1.8, 1.8, SKIN_B)

    # Mature masculine face w/ messy dark bangs & distinct short beard/stubble!
    rect(img, 27, y + 7, 36, y + 14, SKIN_B)
    hline(img, 28, 35, y + 15, SKIN_S)
    # Dark messy bangs covering forehead
    rect(img, 25, y + 5, 38, y + 8, BLK_B)
    px(img, 28, y + 9, BLK_B); px(img, 31, y + 9, BLK_B); px(img, 35, y + 9, BLK_S)
    # Calm tired eyes
    if sleep:
        hline(img, 28, 30, y + 10, INK)
        hline(img, 33, 35, y + 10, INK)
    else:
        hline(img, 28, 30, y + 10, INK); px(img, 29, y + 11, (96, 148, 206, 255))
        hline(img, 33, 35, y + 10, INK); px(img, 34, y + 11, (96, 148, 206, 255))
    # Distinct short black/charcoal beard & mustache framing jaw
    for bx in (27, 29, 31, 32, 34, 36):
        px(img, bx, y + 14, BLK_L)
    hline(img, 29, 34, y + 13, INK_SOFT)
    px(img, 31, y + 15, BLK_L); px(img, 32, y + 15, BLK_L)

    # Tall BLACK cone hat with GOLD diamond band & gold tip
    for dy in range(0, 17):
        yy = y - 12 + dy
        hw = 1 + int((dy / 16.0) * 6.8)
        for x in range(31 - hw, 32 + hw + 1):
            if dy <= 2:
                px(img, x, yy, GOLD_L if x < 32 else GOLD_B)
            elif dy == 15:
                px(img, x, yy, GOLD_B)
            else:
                px(img, x, yy, BLK_L if x < 30 else (BLK_B if x < 34 else BLK_S))
    px(img, 31, y - 5, GOLD_B); px(img, 31, y - 3, GOLD_L)

    img = outline(img)
    if magic == 1:
        sparkle(img, 54, y + 26, (249, 115, 22, 255), (254, 236, 138, 255), 3)
    elif magic == 2:
        sparkle(img, 54, y + 22, (249, 115, 22, 255), (254, 236, 138, 255), 4)
        sparkle(img, 9, y + 26, (249, 115, 22, 255), (254, 236, 138, 255), 3)
    if sleep:
        draw_zzz(img, 48, y - 2, (254, 236, 138, 255))
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 8. TARTAH (NEW — olive-green hat, copper-orange hair, green jagged cloak, cream tunic)
# ─────────────────────────────────────────────────────────────────────────────
def draw_tartah(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 28 + bob
    OL_L, OL_B, OL_S = (162, 182, 92, 255), (132, 152, 68, 255), (92, 110, 44, 255)
    OR_L, OR_B, OR_S = (212, 128, 78, 255), (178, 98, 56, 255), (134, 68, 38, 255)
    BRN = (92, 64, 42, 255)
    TIGHT = (38, 34, 38, 255)

    # Dark trousers & brown shin boots
    if not sleep:
        rect(img, 26, 62 + ll, 28, 70 + ll, TIGHT)
        rect(img, 35, 62 + lr, 37, 70 + lr, TIGHT)
        rect(img, 25, 68 + ll, 29, 76 + ll, BRN)
        rect(img, 34, 68 + lr, 38, 76 + lr, BRN)
    else:
        rect(img, 25, 74, 38, 77, BRN)

    # Cream tunic shirt & dark belt
    rect(img, 25, y + 15, 38, y + 34, CREAM_B)
    hline(img, 25, 38, y + 25, BRN)
    vline(img, 31, y + 16, y + 24, CREAM_S)
    # Open olive-green jagged-hem cloak flanking tunic!
    for yy in range(y + 15, min(68, y + 38)):
        t = (yy - (y + 15)) / 23.0
        wx = 9 + int(t * 6)
        hline(img, 31 - wx, 25, yy, OL_B)
        hline(img, 38, 32 + wx, yy, OL_B)
        px(img, 31 - wx, yy, OL_L)
        px(img, 32 + wx, yy, OL_S)
    # Dark brown shoulder collar
    hline(img, 24, 39, y + 15, BRN)
    hline(img, 23, 40, y + 16, (72, 48, 32, 255))
    # Arms
    ellipse(img, 18, y + 29 + al, 1.8, 1.8, SKIN_B)
    ellipse(img, 45, y + 29 + ar, 1.8, 1.8, SKIN_B)

    # Face & short messy copper-orange curls
    ellipse(img, 31.5, y + 9.5, 5.8, 5.4, SKIN_B)
    ellipse(img, 29.8, y + 8.5, 3.0, 2.8, SKIN_L)
    hline(img, 25, 38, y + 5, OR_B)
    for hx in (24, 25, 38, 39):
        rect(img, hx, y + 6, hx + 1, y + 9, OR_L if hx < 30 else OR_S)
    draw_small_eye(img, 27, y + 9, (112, 134, 72, 255), sleep=sleep)
    draw_small_eye(img, 34, y + 9, (112, 134, 72, 255), sleep=sleep)
    hline(img, 30, 33, y + 13, MOUTH)

    # Olive-green cone hat w/ white forehead band & tiny dark tuft!
    for dy in range(0, 14):
        yy = y - 10 + dy
        hw = 1 + int((dy / 13.0) * 6.0)
        for x in range(31 - hw, 32 + hw + 1):
            if dy >= 10:
                px(img, x, yy, CREAM_L if x < 33 else CREAM_B)
            else:
                px(img, x, yy, OL_L if x < 31 else OL_B)
    px(img, 31, y - 11, OL_S); px(img, 32, y - 12, OL_S)

    img = outline(img)
    if magic == 1:
        sparkle(img, 51, y + 18, OL_B, OL_L, 3)
    elif magic == 2:
        sparkle(img, 52, y + 14, OL_B, OL_L, 4)
        sparkle(img, 12, y + 16, OL_B, OL_L, 3)
    if sleep:
        draw_zzz(img, 46, y - 2, OL_L)
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 9. EUINI (NEW — forest-green gold-halo hat, black bangs hiding eyes, emerald-lined cape, red sash)
# ─────────────────────────────────────────────────────────────────────────────
def draw_euini(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 26 + bob
    GR_L, GR_B, GR_S = (76, 142, 102, 255), (46, 106, 72, 255), (28, 68, 46, 255)
    DK_L, DK_B, DK_S = (58, 62, 72, 255), (36, 38, 46, 255), (22, 24, 30, 255)
    GRY = (148, 144, 138, 255)
    RED = (184, 68, 48, 255)

    # Shoes & red ankle ties
    if not sleep:
        rect(img, 26, 71 + ll, 28, 76 + ll, DK_S)
        rect(img, 35, 71 + lr, 37, 76 + lr, DK_S)
        px(img, 25, 70 + ll, RED); px(img, 38, 70 + lr, RED)
    else:
        rect(img, 25, 74, 38, 77, DK_S)

    # Grey buttoned inner robe + red waist sash
    for yy in range(y + 15, min(70, y + 44)):
        hw = 5 + (yy - (y + 15)) // 6
        hline(img, 31 - hw, 32 + hw, yy, GRY)
        if yy >= y + 26:
            px(img, 31, yy, DK_L)
    hline(img, 26, 37, y + 24, RED)
    hline(img, 26, 37, y + 25, (142, 46, 32, 255))

    # Dramatic dark cape lined with EMERALD GREEN & gold tassels
    for yy in range(y + 15, min(69, y + 42)):
        t = (yy - (y + 15)) / 27.0
        wx = 8 + int(t * 9)
        hline(img, 31 - wx, 26, yy, DK_B)
        hline(img, 37, 32 + wx, yy, DK_B)
        if yy > y + 32:
            hline(img, 31 - wx + 2, 27, yy, GR_B)
            hline(img, 36, 32 + wx - 2, yy, GR_B)
        if yy % 6 == 0:
            px(img, 31 - wx + 3, yy, GOLD_B)
            px(img, 32 + wx - 3, yy, GOLD_B)
    # Clasped white ruffled cuffs & hands
    rect(img, 28, y + 27, 35, y + 29, WHITE)
    ellipse(img, 31.5, y + 30, 2.5, 1.8, SKIN_L)

    # Head with THICK JET-BLACK BOWL-CUT BANGS completely covering eyes!
    ellipse(img, 31.5, y + 10.0, 5.8, 5.2, SKIN_L)
    rect(img, 24, y + 3, 39, y + 9, DK_S)
    hline(img, 25, 38, y + 4, DK_L)
    hline(img, 26, 37, y + 9, DK_B)
    # Tiny quiet mouth below bangs
    hline(img, 31, 32, y + 13, MOUTH)

    # Deep forest-green cone hat with curved GOLD HALO at top & gold crown base!
    for dy in range(0, 14):
        yy = y - 11 + dy
        hw = 1 + int((dy / 13.0) * 6.0)
        for x in range(31 - hw, 32 + hw + 1):
            px(img, x, yy, GR_L if x < 31 else (GR_B if x < 34 else GR_S))
    hline(img, 25, 38, y + 2, GOLD_B)
    px(img, 31, y + 1, GOLD_L)
    # Gold halo arch at tip
    hline(img, 29, 34, y - 12, GOLD_L)
    px(img, 28, y - 11, GOLD_B); px(img, 35, y - 11, GOLD_B)

    img = outline(img)
    if magic == 1:
        sparkle(img, 51, y + 18, GR_L, GOLD_L, 3)
    elif magic == 2:
        sparkle(img, 52, y + 14, GR_L, GOLD_L, 4)
        sparkle(img, 12, y + 16, GR_L, GOLD_L, 3)
    if sleep:
        draw_zzz(img, 46, y - 2, GR_L)
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 10. NOLNOA (NEW — older craftsman master, glasses, white beard, brown mantle, olive cloak, grey apron)
# ─────────────────────────────────────────────────────────────────────────────
def draw_nolnoa(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 16 + bob
    OL_L, OL_B, OL_S = (162, 182, 92, 255), (132, 152, 68, 255), (92, 110, 44, 255)
    BR_L, BR_B, BR_S = (158, 118, 76, 255), (124, 88, 54, 255), (86, 58, 36, 255)
    APR = (186, 180, 168, 255)
    WHT_B = (228, 224, 218, 255)

    # Striped socks & cream cuffed boots
    if not sleep:
        rect(img, 25, 62 + ll, 29, 69 + ll, BR_S)
        rect(img, 34, 62 + lr, 38, 69 + lr, BR_S)
        rect(img, 25, 69 + ll, 29, 72 + ll, GOLD_B)
        rect(img, 34, 69 + lr, 38, 72 + lr, GOLD_B)
        rect(img, 24, 72 + ll, 30, 76 + ll, APR)
        rect(img, 33, 72 + lr, 39, 76 + lr, APR)
    else:
        rect(img, 24, 73, 39, 77, APR)

    # Grey craftsman apron & olive jagged-hem cloak
    for yy in range(y + 18, min(65, y + 48)):
        t = (yy - (y + 18)) / 30.0
        wx = 10 + int(t * 7)
        hline(img, 31 - wx, 32 + wx, yy, OL_B)
        px(img, 31 - wx, yy, OL_L)
        px(img, 32 + wx, yy, OL_S)
        if yy >= y + 25:
            hline(img, 25, 38, yy, APR)
    # Warm brown leather shoulder mantle + twin gold triangle clasps
    for yy in range(y + 17, y + 26):
        hw = 7 + (yy - (y + 17))
        hline(img, 31 - hw, 32 + hw, yy, BR_B)
        px(img, 31 - hw, yy, BR_L)
    rect(img, 28, y + 20, 30, y + 22, GOLD_B)
    rect(img, 33, y + 20, 35, y + 22, GOLD_B)
    # Hands folded at waist
    ellipse(img, 29, y + 36, 2.0, 1.8, SKIN_B)
    ellipse(img, 34, y + 36, 2.0, 1.8, SKIN_B)

    # Kindly older face, round glasses & WHITE BEARD!
    rect(img, 27, y + 6, 36, y + 14, SKIN_B)
    hline(img, 27, 36, y + 14, WHT_B)
    ellipse(img, 31.5, y + 15.2, 5.2, 3.0, WHT_B)
    ellipse(img, 31.5, y + 14.5, 4.0, 2.0, WHITE)
    # Glasses
    hline(img, 28, 30, y + 9, INK_SOFT); px(img, 29, y + 10, INK)
    hline(img, 33, 35, y + 9, INK_SOFT); px(img, 34, y + 10, INK)
    px(img, 31, y + 10, INK_SOFT); px(img, 32, y + 10, INK_SOFT)

    # Olive-green cone hat w/ cream band & tuft
    for dy in range(0, 16):
        yy = y - 10 + dy
        hw = 1 + int((dy / 15.0) * 6.2)
        for x in range(31 - hw, 32 + hw + 1):
            if dy >= 11:
                px(img, x, yy, CREAM_L if x < 33 else CREAM_B)
            else:
                px(img, x, yy, OL_L if x < 31 else OL_B)
    px(img, 31, y - 11, OL_S); px(img, 32, y - 12, OL_S)

    img = outline(img)
    if magic == 1:
        sparkle(img, 53, y + 26, GOLD_B, GOLD_L, 3)
    elif magic == 2:
        sparkle(img, 54, y + 22, GOLD_B, GOLD_L, 4)
        sparkle(img, 10, y + 26, GOLD_B, GOLD_L, 3)
    if sleep:
        draw_zzz(img, 48, y - 2, GOLD_L)
    return img


# ─────────────────────────────────────────────────────────────────────────────
# 11. ALAIRA (NEW — tall brown-skinned woman, winged auburn hair, feather hat, gold cape, blue boots)
# ─────────────────────────────────────────────────────────────────────────────
def draw_alaira(fname):
    img = canvas()
    bob, ll, lr, al, ar, magic, sleep = anim_params(fname)
    y = 14 + bob
    AUB_L, AUB_B, AUB_S = (212, 108, 72, 255), (176, 72, 46, 255), (128, 48, 30, 255)
    GLD_L, GLD_B = (248, 212, 92, 255), (218, 152, 48, 255)
    BLU_L, BLU_B, BLU_S = (108, 178, 218, 255), (68, 136, 182, 255), (42, 94, 136, 255)
    GRY = (162, 152, 140, 255)
    BLK = (32, 30, 38, 255)

    # Tall black leggings & cerulean BLUE cuffed boots w/ red tassels!
    if not sleep:
        rect(img, 26, 52, 28, 66 + ll, BLK)
        rect(img, 35, 52, 37, 66 + lr, BLK)
        rect(img, 24, 65 + ll, 29, 76 + ll, BLU_B)
        vline(img, 24, 65 + ll, 75 + ll, BLU_L)
        px(img, 26, 70 + ll, (196, 68, 52, 255))
        rect(img, 34, 65 + lr, 39, 76 + lr, BLU_B)
        vline(img, 39, 65 + lr, 75 + lr, BLU_S)
        px(img, 37, 70 + lr, (196, 68, 52, 255))
    else:
        rect(img, 24, 73, 39, 77, BLU_B)

    # Long sweeping ivory cloak lined inside with vibrant GOLDEN-YELLOW gradient!
    for yy in range(y + 19, min(64, y + 49)):
        t = (yy - (y + 19)) / 30.0
        wx = 10 + int(t * 9)
        hline(img, 31 - wx, 26, yy, CREAM_B if yy < y + 36 else GLD_B)
        hline(img, 37, 32 + wx, yy, GLD_L if yy > y + 34 else CREAM_B)
        px(img, 31 - wx, yy, CREAM_L)
        px(img, 32 + wx, yy, GLD_B)

    # Cross-wrapped cream vest tunic w/ gold stripes & black shoulder capelet
    rect(img, 26, y + 20, 37, y + 33, CREAM_L)
    hline(img, 27, 36, y + 23, GOLD_B)
    hline(img, 27, 36, y + 26, GOLD_L)
    hline(img, 22, 41, y + 19, BLK)
    hline(img, 21, 42, y + 20, BLK)
    hline(img, 21, 42, y + 21, GOLD_B)
    # Cross-sash hanging front tails
    rect(img, 26, y + 32, 29, y + 44, CREAM_L)
    rect(img, 34, y + 32, 37, y + 44, CREAM_L)
    # Outstretched warm brown hands
    ellipse(img, 18, y + 36 + al, 1.8, 1.8, BROWN_SKIN_B)
    ellipse(img, 45, y + 36 + ar, 1.8, 1.8, BROWN_SKIN_B)

    # Neck & warm brown face w/ confident bright smile & gold earrings
    rect(img, 30, y + 15, 33, y + 19, BROWN_SKIN_S)
    ellipse(img, 31.5, y + 10.5, 5.8, 5.2, BROWN_SKIN_B)
    ellipse(img, 29.8, y + 9.5, 2.8, 2.6, BROWN_SKIN_L)
    px(img, 25, y + 12, GOLD_L); px(img, 38, y + 12, GOLD_L)
    # Winged auburn hair flaring like sharp ears on BOTH sides!
    line(img, 26, y + 8, 20, y + 4, AUB_B)
    ellipse(img, 23, y + 6, 3.6, 2.6, AUB_B)
    px(img, 21, y + 4, AUB_L)
    line(img, 37, y + 8, 43, y + 4, AUB_B)
    ellipse(img, 40, y + 6, 3.6, 2.6, AUB_B)
    px(img, 42, y + 4, AUB_L)
    # Eyes & bright smile
    draw_small_eye(img, 27, y + 9, INK, sleep=sleep)
    draw_small_eye(img, 34, y + 9, INK, sleep=sleep)
    hline(img, 30, 33, y + 13, WHITE)

    # Grey-brown cone hat w/ pale BLUE feather plume on right side!
    for dy in range(0, 15):
        yy = y - 10 + dy
        hw = 1 + int((dy / 14.0) * 6.0)
        for x in range(31 - hw, 32 + hw + 1):
            px(img, x, yy, GRY if x < 33 else (128, 118, 108, 255))
    hline(img, 25, 38, y + 4, BLK)
    # Pale blue feather
    line(img, 35, y + 1, 38, y - 6, BLU_L)
    px(img, 37, y - 4, WHITE)

    img = outline(img)
    if magic == 1:
        sparkle(img, 54, y + 26, GLD_B, GLD_L, 3)
    elif magic == 2:
        sparkle(img, 54, y + 22, GLD_B, GLD_L, 4)
        sparkle(img, 9, y + 26, GLD_B, GLD_L, 3)
    if sleep:
        draw_zzz(img, 48, y - 2, GLD_L)
    return img


CHARACTER_META = [
    {"id": "coco", "name": "Coco", "season": "Summer · Wind", "color": "#6EA8C4", "speed": 58, "quote": "Magic exists to bring wonder!", "fn": draw_coco},
    {"id": "qifrey", "name": "Qifrey", "season": "Moon · Water", "color": "#CBD5E1", "speed": 42, "quote": "Never stop questioning your art.", "fn": draw_qifrey},
    {"id": "brushbuddy", "name": "Brushbuddy", "season": "Mascot · Fudemushi", "color": "#E6DEC8", "speed": 72, "quote": "Squeak! ~", "fn": draw_brushbuddy},
    {"id": "agott", "name": "Agott", "season": "Autumn · Bestial", "color": "#8B5CF6", "speed": 52, "quote": "Draw the circle with precision.", "fn": draw_agott},
    {"id": "tetia", "name": "Tetia", "season": "Spring · Sand", "color": "#E49A8E", "speed": 64, "quote": "Let's make everyone smile today!", "fn": draw_tetia},
    {"id": "richeh", "name": "Richeh", "season": "Winter · Crystal", "color": "#9CC0D8", "speed": 46, "quote": "...I'll do it my own way.", "fn": draw_richeh},
    {"id": "olruggio", "name": "Olruggio", "season": "Sun · Fire", "color": "#3C78C4", "speed": 40, "quote": "Finish your work, then sleep.", "fn": draw_olruggio},
    {"id": "tartah", "name": "Tartah", "season": "Shop · Apprentice", "color": "#8EA648", "speed": 54, "quote": "Let's find the right ink for it!", "fn": draw_tartah},
    {"id": "euini", "name": "Euini", "season": "Apprentice · Quiet", "color": "#3A7E56", "speed": 44, "quote": "...I'll try my best.", "fn": draw_euini},
    {"id": "nolnoa", "name": "Nolnoa", "season": "Master · Craftsman", "color": "#A48E4C", "speed": 36, "quote": "Take care of your tools.", "fn": draw_nolnoa},
    {"id": "alaira", "name": "Alaira", "season": "Witch · Sunlit Cape", "color": "#E6B238", "speed": 50, "quote": "Leave it to me!", "fn": draw_alaira},
]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Clean old idle files
    for old in OUT_DIR.glob("*.png"):
        old.unlink()

    master = Image.new("RGBA", (FRAME_W * len(FRAMES), FRAME_H * len(CHARACTER_META)), CLEAR)
    atlas = {"frameWidth": FRAME_W, "frameHeight": FRAME_H, "frames": FRAMES, "characters": []}

    for row_idx, meta in enumerate(CHARACTER_META):
        cid = meta["id"]
        sheet = Image.new("RGBA", (FRAME_W * len(FRAMES), FRAME_H), CLEAR)
        for col_idx, fname in enumerate(FRAMES):
            frame = meta["fn"](fname)
            sheet.paste(frame, (col_idx * FRAME_W, 0))
            master.paste(frame, (col_idx * FRAME_W, row_idx * FRAME_H))
            if fname == "idle_0":
                frame.save(OUT_DIR / f"{cid}_idle.png")
        sheet.save(OUT_DIR / f"{cid}.png")
        atlas["characters"].append({
            "id": cid,
            "name": meta["name"],
            "season": meta["season"],
            "color": meta["color"],
            "speed": meta["speed"],
            "quote": meta["quote"],
            "sheet": f"sprites/{cid}.png",
            "idle": f"sprites/{cid}_idle.png",
            "row": row_idx,
        })

    master.save(OUT_DIR / "master_sheet.png")
    with open(OUT_DIR / "atlas.json", "w", encoding="utf-8") as f:
        json.dump(atlas, f, indent=2)

    # Full 2x showcase sheet
    scale = 2
    pad = 12
    label_w = 136
    pw = label_w + master.width * scale + pad * 2
    ph = master.height * scale + pad * 2 + 28
    preview = Image.new("RGBA", (pw, ph), (26, 23, 34, 255))
    draw = ImageDraw.Draw(preview)
    col_labels = ["idle 0", "idle 1", "walk 0", "walk 1", "walk 2", "walk 3", "magic 0", "magic 1", "sleep"]
    for i, lbl in enumerate(col_labels):
        draw.text((label_w + pad + i * FRAME_W * scale + 38, 10), lbl, fill=(212, 200, 176, 255))
    for row_idx, meta in enumerate(CHARACTER_META):
        y = 28 + pad + row_idx * FRAME_H * scale
        bg = (34, 30, 44, 255) if row_idx % 2 == 0 else (42, 37, 54, 255)
        draw.rectangle([pad, y, pw - pad, y + FRAME_H * scale - 2], fill=bg)
        draw.text((pad + 10, y + 60), meta["name"], fill=(248, 242, 228, 255))
        draw.text((pad + 10, y + 78), meta["season"], fill=(176, 166, 148, 255))
    scaled = master.resize((master.width * scale, master.height * scale), Image.Resampling.NEAREST)
    preview.alpha_composite(scaled, (label_w + pad, 28 + pad))
    preview.save(OUT_DIR / "preview_4x.png")

    # Crisp 3x side-by-side lineup matching the exact order of the reference sheet!
    lineup = Image.new("RGBA", (FRAME_W * 3 * len(CHARACTER_META) + 32, FRAME_H * 3 + 52), (248, 244, 236, 255))
    ld = ImageDraw.Draw(lineup)
    for i, meta in enumerate(CHARACTER_META):
        f = master.crop((0, i * FRAME_H, FRAME_W, (i + 1) * FRAME_H)).resize((FRAME_W * 3, FRAME_H * 3), Image.Resampling.NEAREST)
        x = 16 + i * FRAME_W * 3
        lineup.alpha_composite(f, (x, 12))
        ld.text((x + 68, FRAME_H * 3 + 22), meta["name"], fill=(38, 32, 44, 255))
    lineup.save(OUT_DIR / "lineup_closeup.png")
    print(f"Generated ALL {len(CHARACTER_META)} reference-accurate 64x80 spritesheets in {OUT_DIR}")


if __name__ == "__main__":
    main()
