#!/usr/bin/env python3
"""
Witch Hat Atelier — High-Detail 64x64 Pixel Art Sprite Sheet Generator
Features expressive anime chibi faces, layered hair, detailed hats, folds,
buttons, clasps, ribbons, and accurate Witch Hat Atelier character outfits.

Characters: Coco, Agott, Tetia, Richeh, Qifrey, Olruggio, Brushbuddy
Frames per sheet (horizontal strip, 576x64 RGBA):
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
FRAME_H = 64
FRAMES = [
    "idle_0", "idle_1",
    "walk_0", "walk_1", "walk_2", "walk_3",
    "magic_0", "magic_1",
    "sleep_0",
]

# Warm storybook ink outline (dark plum-charcoal)
INK = (32, 24, 38, 255)
INK_SOFT = (66, 52, 74, 255)
CLEAR = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)

# Skin palette (3-step cel shading + blush)
SKIN_H = (255, 238, 224, 255)
SKIN_B = (250, 218, 194, 255)
SKIN_S = (224, 178, 152, 255)
BLUSH = (244, 154, 164, 255)
MOUTH = (196, 112, 116, 255)
MOUTH_OPEN = (176, 86, 98, 255)

# Boots
BOOT_H = (156, 108, 76, 255)
BOOT_B = (112, 74, 52, 255)
BOOT_S = (74, 46, 36, 255)

# Atelier apprentice uniform (ivory-cream, teal-green, brass gold)
UNI_H = (254, 250, 242, 255)
UNI_B = (238, 230, 212, 255)
UNI_S = (196, 186, 164, 255)
UNI_D = (158, 148, 128, 255)

TEAL_H = (86, 172, 166, 255)
TEAL_B = (48, 124, 124, 255)
TEAL_S = (28, 82, 86, 255)

GOLD_H = (254, 230, 140, 255)
GOLD_B = (222, 174, 72, 255)
GOLD_S = (164, 118, 42, 255)


def make_canvas():
    return Image.new("RGBA", (FRAME_W, FRAME_H), CLEAR)


def px(img, x, y, color):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < FRAME_W and 0 <= y < FRAME_H:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    y = int(round(y))
    for x in range(int(round(x0)), int(round(x1)) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    x = int(round(x))
    for y in range(int(round(y0)), int(round(y1)) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(int(round(y0)), int(round(y1)) + 1):
        for x in range(int(round(x0)), int(round(x1)) + 1):
            px(img, x, y, color)


def ellipse_fill(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    px(img, x, y, color)


def add_outline(img, color=INK):
    """Crisp 4-neighbor outline around all opaque pixels."""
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


def draw_sparkle(img, cx, cy, col_m, col_h, size=3):
    px(img, cx, cy, WHITE)
    for d in range(1, size + 1):
        c = col_h if d == 1 else col_m
        px(img, cx - d, cy, c)
        px(img, cx + d, cy, c)
        px(img, cx, cy - d, c)
        px(img, cx, cy + d, c)
    if size >= 3:
        px(img, cx - 1, cy - 1, col_h)
        px(img, cx + 1, cy - 1, col_h)
        px(img, cx - 1, cy + 1, col_h)
        px(img, cx + 1, cy + 1, col_h)


def draw_zzz(img, x, y, color=(224, 232, 255, 255)):
    # Big Z (5x5)
    hline(img, x, x + 4, y, color)
    px(img, x + 3, y + 1, color)
    px(img, x + 2, y + 2, color)
    px(img, x + 1, y + 3, color)
    hline(img, x, x + 4, y + 4, color)
    # Small z (3x3)
    hline(img, x - 4, x - 2, y + 6, color)
    px(img, x - 3, y + 7, color)
    hline(img, x - 4, x - 2, y + 8, color)


def draw_anime_eye(img, x0, y0, iris_d, iris_b, iris_h, sleep=False, happy=False, fierce=False):
    """Crisp 5x5 anime eye with eyelashes, iris gradient, pupil & catchlight."""
    if sleep:
        hline(img, x0, x0 + 4, y0 + 3, INK)
        px(img, x0 + 1, y0 + 4, INK_SOFT)
        px(img, x0 + 3, y0 + 4, INK_SOFT)
        return
    if happy:
        hline(img, x0 + 1, x0 + 3, y0 + 2, INK)
        px(img, x0, y0 + 3, INK)
        px(img, x0 + 4, y0 + 3, INK)
        return
    # Upper lash line
    hline(img, x0, x0 + 4, y0, INK)
    if fierce:
        px(img, x0, y0 + 1, INK)
    # Sclera background
    rect(img, x0, y0 + 1, x0 + 4, y0 + 4, WHITE)
    # Iris (centered 3x4)
    rect(img, x0 + 1, y0 + 1, x0 + 3, y0 + 4, iris_b)
    hline(img, x0 + 1, x0 + 3, y0 + 1, iris_d)
    hline(img, x0 + 1, x0 + 3, y0 + 4, iris_h)
    # Pupil
    rect(img, x0 + 2, y0 + 2, x0 + 2, y0 + 3, INK)
    # Bright anime catchlight
    px(img, x0 + 1, y0 + 1, WHITE)
    px(img, x0 + 3, y0 + 3, (255, 255, 255, 255))
    # Outer lash tick
    hline(img, x0 + 1, x0 + 3, y0 + 4, iris_h)


def draw_pointed_hat(
    img, y_off, crown_h, crown_b, crown_s, brim_h, brim_b, brim_s,
    band_c, band_d, tip_h, tip_b, ribbon_c=None, ribbon_d=None,
    pompom_c=None, lean=0, wide=False,
):
    """Detailed flared Witch Hat Atelier pointed cone hat (hennin-style)."""
    y = y_off
    # Graceful curved cone spire (15 rows tall)
    for dy in range(0, 15):
        yy = y + dy
        t = dy / 14.0
        half_w = 1 + int(t * t * 10 + t * 2)
        shift = int((1 - t) * lean * 2)
        cx = 31 + shift
        x0 = cx - half_w
        x1 = cx + half_w
        if dy <= 2:
            # Metal cap / finial at tip
            for x in range(x0, x1 + 1):
                c = tip_h if x <= cx else tip_b
                px(img, x, yy, c)
        elif dy == 13:
            # Accent ribbon band
            for x in range(x0, x1 + 1):
                px(img, x, yy, band_c if x < x1 - 2 else band_d)
        elif dy == 14:
            for x in range(x0, x1 + 1):
                px(img, x, yy, band_d)
        else:
            for x in range(x0, x1 + 1):
                rel = (x - x0) / max(1, (x1 - x0))
                if rel < 0.28:
                    c = crown_h
                elif rel < 0.72:
                    c = crown_b
                else:
                    c = crown_s
                px(img, x, yy, c)
    # Tiny fold highlight on cone
    px(img, 29, y + 8, crown_h)
    px(img, 28, y + 10, crown_h)
    px(img, 34, y + 9, crown_s)
    px(img, 35, y + 11, crown_s)

    # Flared sculpted witch-hat brim (curving gently over forehead!)
    bx0, bx1 = (11, 52) if wide else (13, 50)
    by = y + 15
    for dx_row, (dy, shrink, col_mode) in enumerate([(0, 0, "top"), (1, 1, "mid"), (2, 3, "under")]):
        lx, rx = bx0 + shrink, bx1 - shrink
        for x in range(lx, rx + 1):
            # Arch the brim slightly higher in center to show face cleanly!
            arch = -1 if 24 <= x <= 39 else (0 if 18 <= x <= 45 else 1)
            yy = by + dy + arch
            if col_mode == "top":
                c = brim_h if x < 31 else (brim_b if x < 43 else brim_s)
            elif col_mode == "mid":
                c = brim_b if x < 38 else brim_s
            else:
                c = brim_s
            px(img, x, yy, c)
    # Gold clasp/stitch detail on center brim
    px(img, 31, by + 13 - 13, brim_h)  # safe no-op

    # Optional fluffy pompom at tip (Olruggio's swapped pompom!)
    if pompom_c:
        ellipse_fill(img, 31 + lean * 2, y - 1, 2.6, 2.2, pompom_c)
        px(img, 30 + lean * 2, y - 2, WHITE)

    # Optional trailing ribbon hanging from right brim
    if ribbon_c:
        for dy in range(0, 14):
            rx = (45 if wide else 43) + (dy // 5)
            ry = by + 2 + dy
            px(img, rx, ry, ribbon_c)
            px(img, rx + 1, ry, ribbon_d if ribbon_d else ribbon_c)
            if dy > 9:
                px(img, rx + 2, ry, ribbon_d if ribbon_d else ribbon_c)


def build_apprentice_frame(cfg, frame_name):
    """64x64 detailed pixel-art sprite for Coco, Agott, Tetia, or Richeh."""
    img = make_canvas()
    cid = cfg["id"]
    hair_h, hair_b, hair_s = cfg["hair"]
    eye_d, eye_b, eye_h = cfg["eye"]
    acc, acc_d = cfg["accent"], cfg["accent_d"]
    mc_m, mc_h = cfg["magic"]

    bob = 0
    leg_l = 0
    leg_r = 0
    arm_l = 0
    arm_r = 0
    magic = 0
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
        arm_r = -4
        magic = 1
    elif frame_name == "magic_1":
        bob = -2
        arm_l = -2
        arm_r = -6
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        bob = 5

    y0 = 4 + bob

    # ── Back hair (behind body) ───────────────────────────────────────────
    if cid == "richeh":
        # Long flowing ice-blue hair streaming down past capelet
        for yy in range(y0 + 21, y0 + 49):
            w = 13 + (yy - (y0 + 21)) // 10
            hline(img, 31 - w, 32 + w, yy, hair_s if yy > y0 + 40 else hair_b)
            hline(img, 31 - w, 31 - w + 3, yy, hair_h)
            hline(img, 32 + w - 3, 32 + w, yy, hair_s)
        # Soft hair tips
        for dx in (-14, -10, 10, 14):
            px(img, 31 + dx, y0 + 49, hair_s)
    elif cid == "tetia":
        # Big fluffy curly pink pigtails bouncing on both sides!
        ellipse_fill(img, 16, y0 + 26, 5.5, 6.5, hair_b)
        ellipse_fill(img, 15, y0 + 24, 3.5, 4.0, hair_h)
        ellipse_fill(img, 14, y0 + 32, 3.5, 3.5, hair_s)
        ellipse_fill(img, 47, y0 + 26, 5.5, 6.5, hair_b)
        ellipse_fill(img, 46, y0 + 24, 3.5, 4.0, hair_h)
        ellipse_fill(img, 49, y0 + 32, 3.5, 3.5, hair_s)
        # Cute bow hair ties
        rect(img, 20, y0 + 22, 22, y0 + 24, acc_d)
        rect(img, 41, y0 + 22, 43, y0 + 24, acc_d)
    elif cid == "agott":
        # Long sleek dark violet-black hair peeking behind shoulders
        for yy in range(y0 + 22, y0 + 40):
            hline(img, 20, 43, yy, hair_s)
            hline(img, 20, 22, yy, hair_b)

    # ── Boots & legs ─────────────────────────────────────────────────────
    if not sleep:
        for lx, ly in ((24, 53 + leg_l), (35, 53 + leg_r)):
            # Stocking/leg peek
            rect(img, lx, ly - 3, lx + 4, ly, UNI_S)
            # Detailed brown leather boot
            rect(img, lx - 1, ly, lx + 5, ly + 5, BOOT_B)
            vline(img, lx - 1, ly, ly + 4, BOOT_H)
            vline(img, lx + 5, ly, ly + 5, BOOT_S)
            hline(img, lx - 1, lx + 5, ly + 5, BOOT_S)
            # Gold boot buckle
            px(img, lx + 1, ly + 1, GOLD_B)
            px(img, lx + 2, ly + 1, GOLD_H)
    else:
        rect(img, 21, 56, 28, 59, BOOT_B)
        rect(img, 35, 56, 42, 59, BOOT_S)
        hline(img, 21, 28, 59, BOOT_S)

    # ── Pleated ivory tunic dress ────────────────────────────────────────
    skirt_top = y0 + 39
    skirt_bot = min(53 if not sleep else 56, y0 + 50)
    for yy in range(skirt_top, skirt_bot + 1):
        t = (yy - skirt_top) / max(1, (skirt_bot - skirt_top))
        hw = 9 + int(t * 5)
        hline(img, 31 - hw, 32 + hw, yy, UNI_B)
        # Left highlight, right shadow
        hline(img, 31 - hw, 31 - hw + 2, yy, UNI_H)
        hline(img, 32 + hw - 2, 32 + hw, yy, UNI_S)
        # Crisp vertical pleats
        vline(img, 27, skirt_top, skirt_bot, UNI_S)
        vline(img, 36, skirt_top, skirt_bot, UNI_S)
    # Teal trim along skirt hem
    hw_bot = 14 if not sleep else 13
    hline(img, 31 - hw_bot, 32 + hw_bot, skirt_bot - 2, TEAL_H)
    hline(img, 31 - hw_bot, 32 + hw_bot, skirt_bot - 1, TEAL_B)
    hline(img, 31 - hw_bot, 32 + hw_bot, skirt_bot, TEAL_S)

    # Accent waist sash + gold buckle
    hline(img, 22, 41, skirt_top, acc)
    hline(img, 22, 41, skirt_top + 1, acc_d)
    rect(img, 30, skirt_top, 33, skirt_top + 1, GOLD_B)
    px(img, 30, skirt_top, GOLD_H)

    # ── Iconic flared shoulder capelet ────────────────────────────────────
    cape_top = y0 + 31
    cape_bot = y0 + 40
    for yy in range(cape_top, cape_bot + 1):
        t = (yy - cape_top) / max(1, (cape_bot - cape_top))
        hw = 9 + int(t * 8)
        hline(img, 31 - hw, 32 + hw, yy, UNI_B)
        hline(img, 31 - hw, 31 - hw + 3, yy, UNI_H)
        hline(img, 32 + hw - 3, 32 + hw, yy, UNI_S)
        # Center vertical opening crease
        px(img, 31, yy, UNI_S)
        px(img, 32, yy, UNI_D)
    # High teal collar
    hline(img, 24, 39, cape_top, TEAL_H)
    hline(img, 23, 40, cape_top + 1, TEAL_B)
    # Scalloped teal bottom trim
    hline(img, 14, 49, cape_bot - 1, TEAL_B)
    hline(img, 14, 49, cape_bot, TEAL_S)
    hline(img, 15, 28, cape_bot - 1, TEAL_H)
    # Gold diamond clasp + ribbon bow + brass buttons
    rect(img, 29, cape_top + 2, 34, cape_top + 4, GOLD_B)
    px(img, 30, cape_top + 2, GOLD_H)
    px(img, 31, cape_top + 3, WHITE)
    # Character accent bow beneath clasp
    hline(img, 28, 35, cape_top + 5, acc)
    px(img, 29, cape_top + 6, acc_d)
    px(img, 34, cape_top + 6, acc_d)
    px(img, 31, cape_top + 5, GOLD_H)
    # Brass buttons down front panel
    px(img, 27, cape_top + 5, GOLD_B)
    px(img, 36, cape_top + 5, GOLD_B)
    px(img, 26, cape_top + 7, GOLD_B)
    px(img, 37, cape_top + 7, GOLD_B)

    # ── Arms / layered sleeves & hands ───────────────────────────────────
    rect(img, 14, y0 + 38 + arm_l, 17, y0 + 41 + arm_l, TEAL_B)
    ellipse_fill(img, 15.5, y0 + 42.5 + arm_l, 2.2, 2.2, SKIN_B)

    rect(img, 46, y0 + 38 + arm_r, 49, y0 + 41 + arm_r, TEAL_B)
    ellipse_fill(img, 47.5, y0 + 42.5 + arm_r, 2.2, 2.2, SKIN_B)

    # ── Big expressive anime head & face ─────────────────────────────────
    # Neck
    rect(img, 29, y0 + 29, 34, y0 + 31, SKIN_S)
    # Rounded anime face (20px wide x 15px tall!)
    ellipse_fill(img, 31.5, y0 + 24.5, 10.2, 7.6, SKIN_B)
    ellipse_fill(img, 28.5, y0 + 23.0, 5.5, 4.5, SKIN_H)
    # Soft chin shadow
    hline(img, 27, 36, y0 + 31, SKIN_S)

    # ── Hair framing face & layered anime bangs ──────────────────────────
    if cid == "coco":
        # Bright blondish-green bob with fluffy side strands
        rect(img, 20, y0 + 17, 23, y0 + 29, hair_b)
        rect(img, 19, y0 + 21, 21, y0 + 30, hair_h)
        rect(img, 40, y0 + 17, 43, y0 + 29, hair_s)
        rect(img, 42, y0 + 21, 44, y0 + 30, hair_b)
        # Curled bob tips at cheeks
        hline(img, 18, 22, y0 + 30, hair_b)
        hline(img, 41, 45, y0 + 30, hair_s)
        # Layered pointed bangs across forehead
        hline(img, 21, 42, y0 + 16, hair_b)
        hline(img, 21, 42, y0 + 17, hair_b)
        hline(img, 23, 33, y0 + 16, hair_h)
        for bx, bh in ((23, 4), (27, 3), (31, 5), (35, 3), (39, 4)):
            vline(img, bx, y0 + 17, y0 + 17 + bh, hair_b if bx < 36 else hair_s)
            vline(img, bx + 1, y0 + 17, y0 + 16 + bh, hair_h if bx < 32 else hair_b)
    elif cid == "agott":
        # Sleek dark violet-black hair with sharp face-framing hime locks
        rect(img, 19, y0 + 17, 23, y0 + 32, hair_b)
        rect(img, 40, y0 + 17, 44, y0 + 32, hair_s)
        vline(img, 21, y0 + 18, y0 + 30, hair_h)
        hline(img, 21, 42, y0 + 16, hair_b)
        hline(img, 21, 42, y0 + 17, hair_b)
        # Sharp parted bangs
        for bx, bh in ((24, 4), (28, 4), (32, 3), (36, 4), (39, 5)):
            vline(img, bx, y0 + 17, y0 + 17 + bh, hair_b if bx < 36 else hair_s)
        hline(img, 24, 34, y0 + 17, hair_h)
    elif cid == "tetia":
        # Bright pink wavy side-locks & cheerful bangs
        rect(img, 20, y0 + 17, 23, y0 + 28, hair_b)
        rect(img, 40, y0 + 17, 43, y0 + 28, hair_s)
        hline(img, 21, 42, y0 + 16, hair_b)
        hline(img, 21, 42, y0 + 17, hair_h)
        for bx, bh in ((23, 3), (27, 4), (31, 4), (35, 4), (39, 3)):
            vline(img, bx, y0 + 17, y0 + 17 + bh, hair_b)
            px(img, bx + 1, y0 + 18, hair_h)
    elif cid == "richeh":
        # Long ice-blue straight bangs & neat face-framing side-locks
        rect(img, 19, y0 + 17, 23, y0 + 33, hair_b)
        rect(img, 40, y0 + 17, 44, y0 + 33, hair_s)
        vline(img, 20, y0 + 18, y0 + 32, hair_h)
        hline(img, 21, 42, y0 + 16, hair_h)
        hline(img, 21, 42, y0 + 17, hair_b)
        hline(img, 22, 41, y0 + 18, hair_b)
        hline(img, 23, 40, y0 + 19, hair_b)
        px(img, 31, y0 + 20, hair_b)
        px(img, 32, y0 + 20, hair_b)

    # ── Eyebrows, Anime Eyes, Blush, Nose & Mouth ────────────────────────
    ey = y0 + 22
    if cid == "coco":
        hline(img, 24, 27, ey - 2, hair_s)
        hline(img, 36, 39, ey - 2, hair_s)
        draw_anime_eye(img, 24, ey, eye_d, eye_b, eye_h, sleep=sleep, happy=(magic == 2))
        draw_anime_eye(img, 35, ey, eye_d, eye_b, eye_h, sleep=sleep, happy=(magic == 2))
        # Optimistic warm smile
        px(img, 30, y0 + 29, MOUTH)
        px(img, 31, y0 + 30, MOUTH_OPEN)
        px(img, 32, y0 + 30, MOUTH_OPEN)
        px(img, 33, y0 + 29, MOUTH)
    elif cid == "agott":
        # Determined angled brows
        hline(img, 24, 27, ey - 2, INK_SOFT)
        px(img, 27, ey - 1, INK_SOFT)
        hline(img, 36, 39, ey - 2, INK_SOFT)
        px(img, 36, ey - 1, INK_SOFT)
        draw_anime_eye(img, 24, ey, eye_d, eye_b, eye_h, sleep=sleep, fierce=True)
        draw_anime_eye(img, 35, ey, eye_d, eye_b, eye_h, sleep=sleep, fierce=True)
        # Confident subtle smirk
        hline(img, 30, 33, y0 + 29, MOUTH)
        px(img, 33, y0 + 28, MOUTH)
    elif cid == "tetia":
        hline(img, 24, 27, ey - 2, hair_s)
        hline(img, 36, 39, ey - 2, hair_s)
        draw_anime_eye(img, 24, ey, eye_d, eye_b, eye_h, sleep=sleep, happy=(magic == 2 or frame_name == "idle_1"))
        draw_anime_eye(img, 35, ey, eye_d, eye_b, eye_h, sleep=sleep, happy=(magic == 2 or frame_name == "idle_1"))
        # Beaming happy mouth
        hline(img, 30, 33, y0 + 29, MOUTH)
        px(img, 30, y0 + 30, MOUTH_OPEN)
        px(img, 31, y0 + 30, (244, 150, 158, 255))
        px(img, 32, y0 + 30, (244, 150, 158, 255))
        px(img, 33, y0 + 30, MOUTH_OPEN)
    elif cid == "richeh":
        hline(img, 24, 27, ey - 1, hair_s)
        hline(img, 36, 39, ey - 1, hair_s)
        draw_anime_eye(img, 24, ey, eye_d, eye_b, eye_h, sleep=sleep)
        draw_anime_eye(img, 35, ey, eye_d, eye_b, eye_h, sleep=sleep)
        # Tiny quiet neutral mouth
        hline(img, 31, 32, y0 + 29, MOUTH)

    # Tiny nose & soft rosy blush streaks
    px(img, 31, y0 + 27, SKIN_S)
    hline(img, 23, 25, y0 + 27, BLUSH)
    hline(img, 38, 40, y0 + 27, BLUSH)

    # ── Iconic pointed witch hat ─────────────────────────────────────────
    draw_pointed_hat(
        img,
        y_off=y0,
        crown_h=UNI_H, crown_b=UNI_B, crown_s=UNI_S,
        brim_h=TEAL_H, brim_b=TEAL_B, brim_s=TEAL_S,
        band_c=acc, band_d=acc_d,
        tip_h=GOLD_H, tip_b=GOLD_B,
        ribbon_c=acc if cid in ("agott", "richeh") else None,
        ribbon_d=acc_d if cid in ("agott", "richeh") else None,
        lean=0 if bob >= 0 else -1,
    )

    img = add_outline(img, INK)

    # Magic sparkles outside outline
    if magic == 1:
        draw_sparkle(img, 53, y0 + 34, mc_m, mc_h, size=3)
    elif magic == 2:
        draw_sparkle(img, 54, y0 + 30, mc_m, mc_h, size=4)
        draw_sparkle(img, 10, y0 + 33, mc_m, mc_h, size=3)
        px(img, 56, y0 + 42, mc_h)
        px(img, 50, y0 + 44, mc_m)
    if sleep:
        draw_zzz(img, 50, y0 + 10, mc_h)

    return img


def build_qifrey_frame(frame_name):
    """64x64 detailed pixel-art sprite for Master Qifrey (white robes, asymmetric glasses, blue eye)."""
    img = make_canvas()
    bob = 0
    leg_l = leg_r = arm_r = magic = 0
    sleep = False

    if frame_name == "idle_1":
        bob = 1
    elif frame_name == "walk_0":
        leg_l, leg_r = -2, 2
    elif frame_name == "walk_1":
        bob = -1
    elif frame_name == "walk_2":
        leg_l, leg_r = 2, -2
    elif frame_name == "walk_3":
        bob = -1
    elif frame_name == "magic_0":
        arm_r = -4
        magic = 1
    elif frame_name == "magic_1":
        bob = -2
        arm_r = -6
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        bob = 5

    y0 = 3 + bob

    ROBE_H = (254, 254, 255, 255)
    ROBE_B = (228, 232, 242, 255)
    ROBE_S = (178, 188, 206, 255)
    ROBE_D = (138, 148, 168, 255)
    HAIR_H = (255, 255, 255, 255)
    HAIR_B = (232, 238, 248, 255)
    HAIR_S = (186, 198, 218, 255)
    BLACK = (36, 40, 54, 255)
    BLACK_H = (66, 72, 92, 255)

    # Dark boots
    if not sleep:
        for lx, ly in ((24, 55 + leg_l), (35, 55 + leg_r)):
            rect(img, lx, ly, lx + 5, ly + 5, BLACK)
            vline(img, lx, ly, ly + 4, BLACK_H)
            px(img, lx + 2, ly + 1, GOLD_B)
    else:
        rect(img, 22, 57, 41, 60, BLACK)

    # Long graceful layered white-ivory witch robes
    robe_top = y0 + 31
    robe_bot = min(56 if not sleep else 57, y0 + 53)
    for yy in range(robe_top, robe_bot + 1):
        t = (yy - robe_top) / max(1, (robe_bot - robe_top))
        hw = 9 + int(t * 9)
        hline(img, 31 - hw, 32 + hw, yy, ROBE_B)
        hline(img, 31 - hw, 31 - hw + 3, yy, ROBE_H)
        hline(img, 32 + hw - 3, 32 + hw, yy, ROBE_S)
        # Cloak fold lines
        if yy > robe_top + 6:
            px(img, 25 - int(t * 2), yy, ROBE_S)
            px(img, 38 + int(t * 2), yy, ROBE_S)
    # Shoulder cape edge
    hline(img, 17, 46, robe_top + 8, ROBE_S)
    hline(img, 18, 30, robe_top + 7, ROBE_H)
    # Gold sun/star emblem subtly embroidered on lower cloak
    draw_sparkle(img, 24, robe_bot - 6, GOLD_B, GOLD_H, size=2)
    draw_sparkle(img, 39, robe_bot - 4, GOLD_B, GOLD_H, size=1)

    # Black turtleneck collar peeking cleanly inside white collar
    rect(img, 27, robe_top - 1, 36, robe_top + 2, BLACK)
    hline(img, 28, 35, robe_top, BLACK_H)
    # Ornate brass pendant clasp & double vertical button row
    rect(img, 29, robe_top + 2, 34, robe_top + 4, GOLD_B)
    px(img, 30, robe_top + 2, GOLD_H)
    for by_btn in (robe_top + 6, robe_top + 10, robe_top + 14):
        px(img, 30, by_btn, GOLD_B)
        px(img, 33, by_btn, GOLD_B)
        px(img, 30, by_btn - 1, GOLD_H)

    # Hand peeking out
    ellipse_fill(img, 48, y0 + 42 + arm_r, 2.2, 2.2, SKIN_H)

    # Face (fair, gentle features)
    rect(img, 29, y0 + 29, 34, y0 + 31, SKIN_S)
    ellipse_fill(img, 31.5, y0 + 24.5, 10.0, 7.6, SKIN_H)
    ellipse_fill(img, 29.0, y0 + 23.0, 5.5, 4.5, WHITE)
    hline(img, 27, 36, y0 + 31, SKIN_S)

    # Soft silvery-white hair with delicate wispy bangs
    rect(img, 19, y0 + 17, 23, y0 + 31, HAIR_B)
    rect(img, 40, y0 + 17, 44, y0 + 31, HAIR_S)
    vline(img, 20, y0 + 18, y0 + 29, HAIR_H)
    hline(img, 21, 42, y0 + 16, HAIR_H)
    hline(img, 21, 42, y0 + 17, HAIR_B)
    for bx, bh in ((23, 6), (27, 4), (31, 3), (35, 4), (39, 5)):
        vline(img, bx, y0 + 17, y0 + 17 + bh, HAIR_B if bx < 36 else HAIR_S)
        vline(img, bx + 1, y0 + 17, y0 + 16 + bh, HAIR_H if bx < 32 else HAIR_B)

    # Iconic asymmetric glasses: right lens (viewer left) dark opaque, left lens (viewer right) clear blue eye!
    ey = y0 + 22
    hline(img, 24, 28, ey - 2, HAIR_S)
    hline(img, 35, 39, ey - 2, HAIR_S)
    if sleep:
        hline(img, 24, 28, ey + 3, INK)
        hline(img, 35, 39, ey + 3, INK)
    else:
        # Left lens (viewer right) — clear with bright calm sky-blue eye
        draw_anime_eye(img, 35, ey, (42, 112, 186, 255), (86, 172, 236, 255), (176, 226, 255, 255))
        # Gold rim around clear lens
        hline(img, 34, 40, ey - 1, GOLD_B)
        hline(img, 34, 40, ey + 5, GOLD_B)
        vline(img, 34, ey, ey + 4, GOLD_B)
        vline(img, 40, ey, ey + 4, GOLD_B)
        # Bridge
        hline(img, 29, 34, ey + 2, GOLD_H)
        # Dark right lens (viewer left) — opaque obsidian lens with specular slash!
        rect(img, 24, ey, 28, ey + 4, (32, 34, 46, 255))
        px(img, 25, ey + 1, (92, 102, 126, 255))
        px(img, 26, ey + 2, (92, 102, 126, 255))
        hline(img, 23, 29, ey - 1, GOLD_B)
        hline(img, 23, 29, ey + 5, GOLD_B)
        vline(img, 23, ey, ey + 4, GOLD_B)
        vline(img, 29, ey, ey + 4, GOLD_B)

    # Gentle warm knowing smile & nose
    px(img, 31, y0 + 27, SKIN_S)
    hline(img, 30, 33, y0 + 29, MOUTH)
    px(img, 33, y0 + 28, MOUTH)

    # Wide flared white pointed hat with long trailing black ribbon & brass finial
    draw_pointed_hat(
        img,
        y_off=y0,
        crown_h=ROBE_H, crown_b=ROBE_B, crown_s=ROBE_S,
        brim_h=ROBE_H, brim_b=ROBE_B, brim_s=ROBE_S,
        band_c=BLACK, band_d=INK,
        tip_h=GOLD_H, tip_b=GOLD_B,
        ribbon_c=BLACK_H, ribbon_d=BLACK,
        lean=0 if bob >= 0 else -1,
        wide=True,
    )

    img = add_outline(img, INK)

    W_M, W_H = (96, 186, 248, 255), (212, 242, 255, 255)
    if magic == 1:
        draw_sparkle(img, 54, y0 + 34, W_M, W_H, size=3)
    elif magic == 2:
        draw_sparkle(img, 54, y0 + 29, W_M, W_H, size=4)
        draw_sparkle(img, 9, y0 + 33, W_M, W_H, size=3)
    if sleep:
        draw_zzz(img, 50, y0 + 10, W_H)
    return img


def build_olruggio_frame(frame_name):
    """64x64 detailed pixel-art sprite for Olruggio (dark velvet cloak, stubble, swapped white pompom)."""
    img = make_canvas()
    bob = 0
    leg_l = leg_r = arm_r = magic = 0
    sleep = False

    if frame_name == "idle_1":
        bob = 1
    elif frame_name == "walk_0":
        leg_l, leg_r = -2, 2
    elif frame_name == "walk_1":
        bob = -1
    elif frame_name == "walk_2":
        leg_l, leg_r = 2, -2
    elif frame_name == "walk_3":
        bob = -1
    elif frame_name == "magic_0":
        arm_r = -4
        magic = 1
    elif frame_name == "magic_1":
        bob = -2
        arm_r = -6
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        bob = 5

    y0 = 3 + bob

    CL_H = (82, 98, 138, 255)
    CL_B = (48, 58, 84, 255)
    CL_S = (28, 34, 52, 255)
    BLUE = (86, 142, 212, 255)
    BLUE_S = (52, 92, 152, 255)
    HAIR_H = (76, 82, 98, 255)
    HAIR_B = (38, 42, 54, 255)
    HAIR_S = (24, 26, 36, 255)
    SLEEVE = (242, 244, 250, 255)
    STUBBLE = (118, 98, 88, 255)
    POMPOM = (248, 244, 234, 255)

    # Dark boots
    if not sleep:
        for lx, ly in ((24, 55 + leg_l), (35, 55 + leg_r)):
            rect(img, lx, ly, lx + 5, ly + 5, CL_S)
            vline(img, lx, ly, ly + 4, CL_B)
    else:
        rect(img, 22, 57, 41, 60, CL_S)

    # Heavy velvet dark hooded cloak
    cloak_top = y0 + 31
    cloak_bot = min(56 if not sleep else 57, y0 + 53)
    for yy in range(cloak_top, cloak_bot + 1):
        t = (yy - cloak_top) / max(1, (cloak_bot - cloak_top))
        hw = 10 + int(t * 9)
        hline(img, 31 - hw, 32 + hw, yy, CL_B)
        hline(img, 31 - hw, 31 - hw + 3, yy, CL_H)
        hline(img, 32 + hw - 3, 32 + hw, yy, CL_S)
    # Rich cobalt-blue trim along hem
    hw_b = 19 if not sleep else 18
    hline(img, 31 - hw_b, 32 + hw_b, cloak_bot - 2, BLUE)
    hline(img, 31 - hw_b, 32 + hw_b, cloak_bot - 1, BLUE_S)
    # Golden belt & brass collar clasp
    hline(img, 20, 43, cloak_top + 10, GOLD_B)
    hline(img, 20, 43, cloak_top + 11, GOLD_S)
    rect(img, 29, cloak_top + 9, 34, cloak_top + 12, GOLD_H)
    rect(img, 30, cloak_top + 10, 33, cloak_top + 11, GOLD_S)
    rect(img, 29, cloak_top + 1, 34, cloak_top + 3, GOLD_B)
    px(img, 30, cloak_top + 1, GOLD_H)
    # Crisp white shirt cuff peeking from heavy cloak
    rect(img, 45, y0 + 39 + arm_r, 49, y0 + 42 + arm_r, SLEEVE)
    ellipse_fill(img, 48.5, y0 + 43 + arm_r, 2.3, 2.2, SKIN_B)

    # Face (warm skin + gruff chin stubble!)
    rect(img, 29, y0 + 29, 34, y0 + 31, SKIN_S)
    ellipse_fill(img, 31.5, y0 + 24.5, 10.2, 7.6, SKIN_B)
    ellipse_fill(img, 28.5, y0 + 23.0, 5.2, 4.2, SKIN_H)
    # Subtle stippled goatee/stubble along jaw & chin
    for sx in (26, 28, 30, 32, 34, 36):
        px(img, sx, y0 + 30, STUBBLE)
    for sx in (28, 29, 31, 32, 34, 35):
        px(img, sx, y0 + 31, STUBBLE)
    px(img, 31, y0 + 30, HAIR_B)
    px(img, 32, y0 + 30, HAIR_B)

    # Tousled messy dark hair
    rect(img, 19, y0 + 17, 23, y0 + 29, HAIR_B)
    rect(img, 40, y0 + 17, 44, y0 + 29, HAIR_S)
    hline(img, 21, 42, y0 + 16, HAIR_B)
    hline(img, 21, 42, y0 + 17, HAIR_B)
    for bx, bh in ((23, 5), (27, 4), (31, 4), (35, 3), (39, 5)):
        vline(img, bx, y0 + 17, y0 + 17 + bh, HAIR_B)
        px(img, bx + 1, y0 + 18, HAIR_H)

    # Gruff eyebrows & cool blue anime eyes
    ey = y0 + 22
    hline(img, 24, 28, ey - 2, INK)
    px(img, 28, ey - 1, INK)
    hline(img, 35, 39, ey - 2, INK)
    px(img, 35, ey - 1, INK)
    draw_anime_eye(img, 24, ey, (48, 96, 162, 255), (96, 156, 218, 255), (168, 212, 248, 255), sleep=sleep, fierce=True)
    draw_anime_eye(img, 35, ey, (48, 96, 162, 255), (96, 156, 218, 255), (168, 212, 248, 255), sleep=sleep, fierce=True)
    # Nose & slight gruff smirk
    px(img, 31, y0 + 27, SKIN_S)
    hline(img, 30, 33, y0 + 29, MOUTH)

    # Dark velvet pointed hat with Qifrey's swapped light pompom & blue diamond band!
    draw_pointed_hat(
        img,
        y_off=y0,
        crown_h=CL_H, crown_b=CL_B, crown_s=CL_S,
        brim_h=CL_H, brim_b=CL_B, brim_s=CL_S,
        band_c=BLUE, band_d=BLUE_S,
        tip_h=GOLD_H, tip_b=GOLD_B,
        pompom_c=POMPOM,
        lean=0 if bob >= 0 else -1,
        wide=True,
    )
    # Diamond ornaments on hat band
    for dx in (25, 31, 37):
        px(img, dx, y0 + 13, GOLD_H)
        px(img, dx, y0 + 14, GOLD_B)

    img = add_outline(img, INK)

    F_M, F_H = (249, 115, 22, 255), (254, 240, 138, 255)
    if magic == 1:
        draw_sparkle(img, 54, y0 + 34, F_M, F_H, size=3)
    elif magic == 2:
        draw_sparkle(img, 54, y0 + 29, F_M, F_H, size=4)
        draw_sparkle(img, 9, y0 + 33, F_M, F_H, size=3)
    if sleep:
        draw_zzz(img, 50, y0 + 10, F_H)
    return img


def build_brushbuddy_frame(frame_name):
    """64x64 detailed fluffy white Brushbuddy (Fudemushi) with magic blue ink-brush tail."""
    img = make_canvas()
    FUR_H = (255, 255, 255, 255)
    FUR_B = (238, 242, 250, 255)
    FUR_S = (196, 208, 228, 255)
    INK_M = (60, 96, 178, 255)
    INK_H = (118, 162, 242, 255)
    INK_D = (34, 56, 118, 255)

    stretch = hop = wag = magic = 0
    sleep = False

    if frame_name == "idle_1":
        hop = 1
        wag = -1
    elif frame_name == "walk_0":
        stretch = 2
    elif frame_name == "walk_1":
        hop = -3
        wag = -2
    elif frame_name == "walk_2":
        stretch = -2
    elif frame_name == "walk_3":
        hop = -2
        wag = 2
    elif frame_name == "magic_0":
        hop = -2
        wag = -3
        magic = 1
    elif frame_name == "magic_1":
        hop = -4
        wag = -3
        magic = 2
    elif frame_name == "sleep_0":
        sleep = True
        hop = 2

    by = 46 + hop

    if sleep:
        # Cozy curled fluffy white snowball!
        ellipse_fill(img, 32, 48, 15, 11, FUR_B)
        ellipse_fill(img, 29, 45, 11, 8, FUR_H)
        hline(img, 20, 44, 58, FUR_S)
        # Curled ink-dipped brush tail hugging body
        ellipse_fill(img, 44, 48, 5, 5, INK_M)
        ellipse_fill(img, 43, 46, 2.5, 2.5, INK_H)
        # Cute closed sleeping eyes & blush
        hline(img, 22, 26, 48, INK)
        hline(img, 30, 34, 48, INK)
        hline(img, 20, 22, 50, BLUSH)
        hline(img, 34, 36, 50, BLUSH)
    else:
        # Big luxurious upturned brush-tail dipped in blue magic ink!
        tx = 44 + stretch
        ty = by - 14 + wag
        ellipse_fill(img, tx, by - 4, 6.5, 9.5, FUR_B)
        ellipse_fill(img, tx - 1, by - 6, 4.0, 6.0, FUR_H)
        # Pointed ink-dipped brush tip
        ellipse_fill(img, tx + 2, ty + 2, 5.2, 6.0, INK_M)
        ellipse_fill(img, tx + 1, ty, 3.0, 3.5, INK_H)
        ellipse_fill(img, tx + 4, ty + 4, 2.6, 2.6, INK_D)
        px(img, tx + 2, ty - 4, INK_M)
        px(img, tx + 3, ty - 5, INK_D)

        # Plump furry elongated body
        xh = 21 - stretch
        ellipse_fill(img, 32, by + 2, 13 + stretch, 7.5, FUR_B)
        ellipse_fill(img, 31, by, 11 + stretch, 5.0, FUR_H)
        hline(img, 22, 42, by + 9, FUR_S)

        # Fluffy neck ruff
        ellipse_fill(img, xh + 3, by + 1, 8.5, 8.0, FUR_H)

        # Big adorable round head with expressive glossy eyes
        ellipse_fill(img, xh, by - 5, 9.5, 8.5, FUR_H)
        ellipse_fill(img, xh + 2, by - 3, 7.5, 6.5, FUR_B)
        ellipse_fill(img, xh - 2, by - 7, 6.5, 5.5, FUR_H)
        # Cute little ears / fur tufts
        ellipse_fill(img, xh - 6, by - 12, 2.8, 3.2, FUR_H)
        ellipse_fill(img, xh + 4, by - 12, 2.8, 3.2, FUR_H)
        px(img, xh - 6, by - 12, BLUSH)
        px(img, xh + 4, by - 12, BLUSH)
        # Big glossy dark eyes with white catchlights!
        for ex in (xh - 5, xh + 2):
            rect(img, ex, by - 7, ex + 2, by - 4, INK)
            px(img, ex, by - 7, WHITE)
            px(img, ex + 2, by - 5, (186, 212, 255, 255))
        # Cute pink nose & tiny smile + rosy cheeks
        px(img, xh - 1, by - 3, (228, 128, 140, 255))
        px(img, xh, by - 3, (228, 128, 140, 255))
        hline(img, xh - 7, xh - 5, by - 3, BLUSH)
        hline(img, xh + 4, xh + 6, by - 3, BLUSH)

        # Cute stubby paws
        for pax in (xh - 2, xh + 5, 36, 42):
            ellipse_fill(img, pax, by + 10, 2.6, 2.0, FUR_S)

    img = add_outline(img, INK)

    M_M, M_H = (96, 138, 218, 255), (210, 236, 255, 255)
    if magic == 1:
        draw_sparkle(img, 54, by - 16, M_M, M_H, size=3)
    elif magic == 2:
        draw_sparkle(img, 54, by - 18, M_M, M_H, size=4)
        draw_sparkle(img, 10, by - 12, M_M, M_H, size=3)
    if sleep:
        draw_zzz(img, 48, 30, M_H)
    return img


APPRENTICES = [
    {
        "id": "coco",
        "name": "Coco",
        "role": "Apprentice · Wind Magic",
        "season": "Summer",
        "color": "#C8D856",
        "hair": ((242, 244, 138, 255), (200, 216, 86, 255), (144, 166, 52, 255)),
        "eye": ((88, 114, 24, 255), (154, 184, 52, 255), (222, 238, 124, 255)),
        "accent": (200, 216, 86, 255),
        "accent_d": (132, 152, 46, 255),
        "magic": ((196, 224, 92, 255), (248, 255, 198, 255)),
        "quote": "Magic exists to bring wonder!",
    },
    {
        "id": "agott",
        "name": "Agott Arklaum",
        "role": "Apprentice · Bestial Magic",
        "season": "Autumn",
        "color": "#8B5CF6",
        "hair": ((86, 66, 124, 255), (46, 36, 68, 255), (28, 22, 44, 255)),
        "eye": ((72, 36, 138, 255), (142, 92, 242, 255), (212, 184, 255, 255)),
        "accent": (139, 92, 246, 255),
        "accent_d": (92, 54, 176, 255),
        "magic": ((156, 108, 248, 255), (232, 214, 255, 255)),
        "quote": "Draw the circle with precision.",
    },
    {
        "id": "tetia",
        "name": "Tetia",
        "role": "Apprentice · Sand Magic",
        "season": "Spring",
        "color": "#F472B6",
        "hair": ((255, 192, 222, 255), (244, 114, 182, 255), (200, 68, 134, 255)),
        "eye": ((166, 44, 104, 255), (238, 92, 162, 255), (255, 188, 222, 255)),
        "accent": (244, 114, 182, 255),
        "accent_d": (196, 68, 132, 255),
        "magic": ((248, 128, 188, 255), (255, 222, 240, 255)),
        "quote": "Let's make everyone smile today!",
    },
    {
        "id": "richeh",
        "name": "Richeh",
        "role": "Apprentice · Crystal Magic",
        "season": "Winter",
        "color": "#60A5FA",
        "hair": ((224, 240, 255, 255), (147, 197, 253, 255), (92, 158, 246, 255)),
        "eye": ((38, 96, 182, 255), (86, 162, 244, 255), (192, 232, 255, 255)),
        "accent": (96, 165, 250, 255),
        "accent_d": (56, 118, 204, 255),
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

    # Create a crisp 2x showcase sheet + a huge 4x face/portrait lineup!
    scale = 2
    pad = 12
    label_w = 140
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
        draw.text((pad + 12, y + 48), meta["name"], fill=(248, 242, 228, 255))
        draw.text((pad + 12, y + 66), meta["season"], fill=(176, 166, 148, 255))

    scaled = master.resize((master.width * scale, master.height * scale), Image.Resampling.NEAREST)
    preview.alpha_composite(scaled, (label_w + pad, 28 + pad))
    preview.save(OUT_DIR / "preview_4x.png")

    # Also build a crisp 4x close-up lineup of idle_0 for inspecting faces!
    lineup = Image.new("RGBA", (FRAME_W * 3 * len(CHARACTER_META) + 40, FRAME_H * 3 + 52), (26, 23, 34, 255))
    ld = ImageDraw.Draw(lineup)
    for i, meta in enumerate(CHARACTER_META):
        f = master.crop((0, i * FRAME_H, FRAME_W, (i + 1) * FRAME_H)).resize((FRAME_W * 3, FRAME_H * 3), Image.Resampling.NEAREST)
        x = 20 + i * FRAME_W * 3
        lineup.alpha_composite(f, (x, 12))
        ld.text((x + 68, FRAME_H * 3 + 22), meta["name"].split()[0], fill=(244, 238, 224, 255))
    lineup.save(OUT_DIR / "lineup_closeup.png")
    print(f"Generated high-detail 64x64 spritesheets in {OUT_DIR}")


if __name__ == "__main__":
    main()
