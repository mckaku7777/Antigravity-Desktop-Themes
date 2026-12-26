#!/usr/bin/env python3
"""
Witch Hat Atelier — Ornate Calligraphic Casting Seal (Magic Circle) Generator
Inspired by Kamome Shirahama's manga & artbook magic system:
  - Enclosing Ring (leaves a gap in frame 0 — canon! Activates when closed in frame 1+)
  - Central Sigil (elemental core: Wind, Water, Earth, Fire, Light, Crystal, Weave, etc.)
  - Keystone Signs (radial & bilateral Column, Levitation, Convergence, Dispersion, Crush)

Outputs 11 distinct 4-frame 64x64 animated spell spritesheets (256x64 RGBA):
  0: draw      (unclosed ring, ink core drawing in)
  1: close     (ring completes, keystones snap & faintly glow)
  2: activate  (bright flash, ornate inner/outer filigree radiates)
  3: bloom     (full elemental manifestation with floating sparks/petals/drops/crystals)
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent.parent / "sprites" / "spells"
FW, FH = 64, 64
CX, CY = 31.5, 31.5
CLEAR = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)


def canvas():
    return Image.new("RGBA", (FW, FH), CLEAR)


def px(img, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < FW and 0 <= y < FH:
        # Simple alpha-over blend for glowing aura pixels
        if c[3] < 255:
            dst = img.getpixel((x, y))
            sa = c[3] / 255.0
            da = dst[3] / 255.0
            oa = sa + da * (1 - sa)
            if oa > 0:
                r = int((c[0] * sa + dst[0] * da * (1 - sa)) / oa)
                g = int((c[1] * sa + dst[1] * da * (1 - sa)) / oa)
                b = int((c[2] * sa + dst[2] * da * (1 - sa)) / oa)
                img.putpixel((x, y), (r, g, b, int(oa * 255)))
        else:
            img.putpixel((x, y), c)


def line(img, x0, y0, x1, y1, c):
    steps = max(int(abs(x1 - x0)), int(abs(y1 - y0)), 1)
    for i in range(steps + 1):
        t = i / steps
        px(img, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)


def ring(img, r, c, start_deg=0, end_deg=360, step_deg=1.5):
    a = start_deg
    while a <= end_deg:
        rad = math.radians(a)
        px(img, CX + math.cos(rad) * r, CY + math.sin(rad) * r, c)
        a += step_deg


def beaded_ring(img, r, count, c, offset_deg=0, size=1):
    for i in range(count):
        rad = math.radians(offset_deg + (360.0 * i) / count)
        bx, by = CX + math.cos(rad) * r, CY + math.sin(rad) * r
        px(img, bx, by, c)
        if size >= 2:
            px(img, bx - 1, by, c); px(img, bx + 1, by, c)
            px(img, bx, by - 1, c); px(img, bx, by + 1, c)


def diamond(img, cx, cy, r, c):
    line(img, cx, cy - r, cx + r, cy, c)
    line(img, cx + r, cy, cx, cy + r, c)
    line(img, cx, cy + r, cx - r, cy, c)
    line(img, cx - r, cy, cx, cy - r, c)


def polygon(img, r, sides, offset_deg, c):
    pts = [
        (CX + math.cos(math.radians(offset_deg + 360 * i / sides)) * r,
         CY + math.sin(math.radians(offset_deg + 360 * i / sides)) * r)
        for i in range(sides)
    ]
    for i in range(sides):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % sides]
        line(img, x0, y0, x1, y1, c)


def keystone_chevron(img, r, angle_deg, size, c, inward=True):
    """Draw a canon-inspired Witch Hat Atelier keystone sign pointing in/out along the ring."""
    rad = math.radians(angle_deg)
    perp = rad + math.pi / 2
    tip_r = r - size if inward else r + size
    base_r = r + 1 if inward else r - 1
    tx, ty = CX + math.cos(rad) * tip_r, CY + math.sin(rad) * tip_r
    bx1 = CX + math.cos(rad) * base_r + math.cos(perp) * (size * 0.72)
    by1 = CY + math.sin(rad) * base_r + math.sin(perp) * (size * 0.72)
    bx2 = CX + math.cos(rad) * base_r - math.cos(perp) * (size * 0.72)
    by2 = CY + math.sin(rad) * base_r - math.sin(perp) * (size * 0.72)
    line(img, bx1, by1, tx, ty, c)
    line(img, bx2, by2, tx, ty, c)


def keystone_crescent(img, r, angle_deg, c):
    """Levitation / Float arc keystone sign nestled inside the ring."""
    rad = math.radians(angle_deg)
    cx, cy = CX + math.cos(rad) * r, CY + math.sin(rad) * r
    for da in range(-55, 56, 10):
        rr = math.radians(angle_deg + 180 + da)
        px(img, cx + math.cos(rr) * 4.2, cy + math.sin(rr) * 4.2, c)


def sparkle_cross(img, x, y, c, sz=2):
    px(img, x, y, WHITE)
    for d in range(1, sz + 1):
        px(img, x - d, y, c); px(img, x + d, y, c)
        px(img, x, y - d, c); px(img, x, y + d, c)


def add_glow(img, rgb, strength=0.35):
    """Soft 1px outer pixel glow for activated/blooming seals."""
    src = img.load()
    out = img.copy()
    glow_c = (rgb[0], rgb[1], rgb[2], int(255 * strength))
    for y in range(FH):
        for x in range(FW):
            if src[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < FW and 0 <= ny < FH and src[nx, ny][3] > 180:
                        out.putpixel((x, y), glow_c)
                        break
    return out


# ── Central Elemental Sigils (Shirahama-inspired geometric glyphs) ──────────
def sigil_wind(img, c, hi):
    # Spiraling gust curl + feather chevron
    for a in range(0, 320, 4):
        rad = math.radians(a)
        r = 1.5 + (a / 320.0) * 6.5
        px(img, CX + math.cos(rad) * r, CY + math.sin(rad) * r, c)
    line(img, CX - 6, CY + 5, CX, CY - 8, hi)
    line(img, CX + 6, CY + 5, CX, CY - 8, hi)
    px(img, CX, CY, WHITE)


def sigil_water(img, c, hi):
    # Twin wave crest + teardrop core
    for x in range(-8, 9):
        px(img, CX + x, CY + 2 + math.sin(x * 0.65) * 2.5, c)
        px(img, CX + x, CY - 2 + math.cos(x * 0.65) * 2.0, hi)
    diamond(img, CX, CY - 1, 5, c)
    px(img, CX, CY - 1, WHITE)


def sigil_earth(img, c, hi):
    # Grounded diamond root + horizontal pillar bar
    diamond(img, CX, CY, 7, c)
    diamond(img, CX, CY, 4, hi)
    line(img, CX - 9, CY, CX + 9, CY, c)
    line(img, CX, CY - 9, CX, CY + 9, hi)


def sigil_fire(img, c, hi):
    # Ascending twin-tongue flame triangle
    line(img, CX - 6, CY + 6, CX, CY - 9, hi)
    line(img, CX + 6, CY + 6, CX, CY - 9, hi)
    line(img, CX - 6, CY + 6, CX + 6, CY + 6, c)
    diamond(img, CX, CY + 2, 3, hi)
    px(img, CX, CY - 3, WHITE)


def sigil_light(img, c, hi):
    # Radiant 8-point lantern sunburst
    for a in range(0, 360, 45):
        rad = math.radians(a)
        r_len = 9 if a % 90 == 0 else 6
        line(img, CX, CY, CX + math.cos(rad) * r_len, CY + math.sin(rad) * r_len, hi if a % 90 == 0 else c)
    diamond(img, CX, CY, 4, WHITE)


def sigil_crystal(img, c, hi):
    # Faceted 6-point frost crystal + weave loops
    polygon(img, 8, 6, 30, c)
    for a in range(0, 360, 60):
        rad = math.radians(a + 30)
        line(img, CX, CY, CX + math.cos(rad) * 10, CY + math.sin(rad) * 10, hi)
    px(img, CX, CY, WHITE)


def sigil_sand(img, c, hi):
    # Swirling nested dune spirals
    ring(img, 8, c)
    ring(img, 5, hi, 20, 340)
    ring(img, 2.5, WHITE, 0, 270)
    diamond(img, CX, CY, 6, c)


def sigil_ward(img, c, hi):
    # Concealing dual crescents + locked center eye/diamond
    ring(img, 8, c, 25, 155)
    ring(img, 8, c, 205, 335)
    diamond(img, CX, CY, 5, hi)
    line(img, CX, CY - 9, CX, CY + 9, c)


def sigil_craft(img, c, hi):
    # Compass-cross craftsman lockwax seal
    polygon(img, 7, 4, 45, c)
    polygon(img, 7, 4, 0, hi)
    ring(img, 4, WHITE)


def sigil_quill(img, c, hi):
    # Tiny cute atelier calligraphy spark & loop
    sparkle_cross(img, CX, CY, hi, 5)
    ring(img, 6, c, 45, 315)
    px(img, CX, CY, WHITE)


SIGIL_FNS = {
    "wind": sigil_wind,
    "water": sigil_water,
    "earth": sigil_earth,
    "fire": sigil_fire,
    "light": sigil_light,
    "crystal": sigil_crystal,
    "sand": sigil_sand,
    "ward": sigil_ward,
    "craft": sigil_craft,
    "quill": sigil_quill,
}


SPELLS = [
    {"id": "coco", "hasMagic": True, "spell": "Sylph Shoes Seal", "element": "Straight-line · Wind", "sigil": "wind", "keystones": 4, "mode": "chevron_in", "outer": "hex", "main": (110, 188, 218), "hi": (214, 248, 255), "accent": (214, 232, 118)},
    {"id": "qifrey", "hasMagic": True, "spell": "Rising Wave Seal", "element": "Water · Waves & Drops", "sigil": "water", "keystones": 6, "mode": "crescent", "outer": "circle", "main": (96, 178, 248), "hi": (214, 244, 255), "accent": (244, 214, 128)},
    {"id": "brushbuddy", "hasMagic": False, "spell": "No Magic (Pet)", "element": "Fudemushi · Ink Sniffer", "sigil": "quill", "keystones": 0, "mode": "none", "outer": "none", "main": (236, 224, 198), "hi": (255, 252, 242), "accent": (242, 206, 116)},
    {"id": "agott", "hasMagic": True, "spell": "Wall Breaker Seal", "element": "Earth · Crush & Precision", "sigil": "earth", "keystones": 4, "mode": "chevron_in", "outer": "square", "main": (152, 108, 248), "hi": (232, 214, 255), "accent": (112, 76, 198)},
    {"id": "tetia", "hasMagic": True, "spell": "Serpent's Bed of Sand", "element": "Sand · Spring Bloom", "sigil": "sand", "keystones": 6, "mode": "crescent", "outer": "hex", "main": (238, 152, 146), "hi": (255, 226, 222), "accent": (248, 196, 134)},
    {"id": "richeh", "hasMagic": True, "spell": "Mini Crystal Ribbon Seals", "element": "Crystal · Tiny Linked", "sigil": "crystal", "keystones": 6, "mode": "mini_linked", "outer": "hex", "main": (132, 194, 246), "hi": (228, 246, 255), "accent": (182, 218, 255)},
    {"id": "olruggio", "hasMagic": True, "spell": "Pyreball Seal", "element": "Fire · Heat & Comfort", "sigil": "fire", "keystones": 4, "mode": "chevron_out", "outer": "circle", "main": (248, 132, 52), "hi": (255, 232, 142), "accent": (72, 132, 212)},
    {"id": "tartah", "hasMagic": True, "spell": "Floatglow Lamp Seal", "element": "Light · Glowstones", "sigil": "light", "keystones": 8, "mode": "chevron_out", "outer": "dots", "main": (162, 192, 82), "hi": (244, 252, 192), "accent": (232, 198, 92)},
    {"id": "euini", "hasMagic": True, "spell": "Conceal Ward Seal", "element": "Aeriform · Protective", "sigil": "ward", "keystones": 4, "mode": "crescent", "outer": "square", "main": (74, 168, 114), "hi": (198, 242, 212), "accent": (218, 184, 88)},
    {"id": "nolnoa", "hasMagic": True, "spell": "Integration Seal", "element": "Craft · Lockwax", "sigil": "craft", "keystones": 8, "mode": "chevron_in", "outer": "hex", "main": (208, 172, 82), "hi": (254, 238, 184), "accent": (152, 172, 92)},
    {"id": "alaira", "hasMagic": True, "spell": "Wind Wall Seal", "element": "Gale · Protective Shield", "sigil": "light", "keystones": 6, "mode": "chevron_in", "outer": "circle", "main": (244, 186, 56), "hi": (255, 244, 188), "accent": (96, 176, 224)},
]


def render_spell_frame(sp, frame_idx):
    img = canvas()
    if not sp.get("hasMagic", True):
        return img  # Brushbuddy has NO magic circle!

    m = (*sp["main"], 255)
    h = (*sp["hi"], 255)
    a = (*sp["accent"], 255)
    sig_fn = SIGIL_FNS[sp["sigil"]]

    # Special canon layout for Richeh: miniature linked twin crystal seals!
    if sp["mode"] == "mini_linked":
        centers = [(20, 26), (43, 37)]
        for idx_c, (ccx, ccy) in enumerate(centers):
            r0 = 11
            if frame_idx == 0:
                for ang in range(30, 320, 4):
                    rad = math.radians(ang)
                    px(img, ccx + math.cos(rad) * r0, ccy + math.sin(rad) * r0, m)
                diamond(img, ccx, ccy, 4, h)
            elif frame_idx == 1:
                for ang in range(0, 360, 3):
                    rad = math.radians(ang)
                    px(img, ccx + math.cos(rad) * r0, ccy + math.sin(rad) * r0, m)
                    px(img, ccx + math.cos(rad) * (r0 - 3), ccy + math.sin(rad) * (r0 - 3), a)
                diamond(img, ccx, ccy, 5, h)
            elif frame_idx == 2:
                for ang in range(0, 360, 3):
                    rad = math.radians(ang)
                    px(img, ccx + math.cos(rad) * (r0 + 2), ccy + math.sin(rad) * (r0 + 2), h)
                    px(img, ccx + math.cos(rad) * r0, ccy + math.sin(rad) * r0, m)
                diamond(img, ccx, ccy, 6, WHITE)
                line(img, 28, 30, 35, 33, WHITE)  # linking stroke!
            else:
                for ang in range(0, 360, 3):
                    rad = math.radians(ang)
                    px(img, ccx + math.cos(rad) * (r0 + 3), ccy + math.sin(rad) * (r0 + 3), a)
                    px(img, ccx + math.cos(rad) * r0, ccy + math.sin(rad) * r0, h)
                diamond(img, ccx, ccy, 6, WHITE)
                line(img, 28, 30, 35, 33, WHITE)
                sparkle_cross(img, ccx + (14 if idx_c == 1 else -14), ccy, h, 2)
        return add_glow(img, sp["main"], 0.15 * frame_idx)

    # Frame 0: Unclosed ring being drawn in ink (canon Witch Hat Atelier rule!)
    if frame_idx == 0:
        ring(img, 23, m, start_deg=28, end_deg=318, step_deg=1.5)
        sig_fn(img, m, h)
        # Quill tip spark where the ring is still open!
        sparkle_cross(img, CX + 22, CY + 10, WHITE, 2)
        return img

    # Frame 1: Ring closes! Keystones snap into place
    if frame_idx == 1:
        ring(img, 23, m)
        ring(img, 20, a, step_deg=2.0)
        for i in range(sp["keystones"]):
            ang = i * (360.0 / sp["keystones"])
            if sp["mode"] == "chevron_in":
                keystone_chevron(img, 19, ang, 4, h, inward=True)
            elif sp["mode"] == "chevron_out":
                keystone_chevron(img, 21, ang, 4, h, inward=False)
            else:
                keystone_crescent(img, 17, ang, h)
        sig_fn(img, m, h)
        return add_glow(img, sp["main"], 0.25)

    # Frame 2: Activation flash! Inner geometry + filigree locks on
    if frame_idx == 2:
        ring(img, 25, h)
        ring(img, 22, m)
        ring(img, 18, a, step_deg=2.0)
        if sp["outer"] == "hex":
            polygon(img, 22, 6, 30, a)
        elif sp["outer"] == "square":
            polygon(img, 21, 4, 45, a)
            polygon(img, 21, 4, 0, m)
        else:
            beaded_ring(img, 25, 12, h, size=1)
        for i in range(sp["keystones"]):
            ang = i * (360.0 / sp["keystones"])
            if sp["mode"] == "chevron_in":
                keystone_chevron(img, 19, ang, 5, WHITE, inward=True)
            elif sp["mode"] == "chevron_out":
                keystone_chevron(img, 21, ang, 5, WHITE, inward=False)
            else:
                keystone_crescent(img, 17, ang, WHITE)
        sig_fn(img, h, WHITE)
        return add_glow(img, sp["hi"], 0.42)

    # Frame 3: Full radiant bloom with floating outer runes & sparkles!
    ring(img, 26, a)
    ring(img, 23, h)
    ring(img, 19, m)
    if sp["outer"] == "hex":
        polygon(img, 23, 6, 30, h)
    elif sp["outer"] == "square":
        polygon(img, 22, 4, 45, h)
        polygon(img, 22, 4, 0, a)
    beaded_ring(img, 28, 8, WHITE, offset_deg=22.5, size=1)
    for i in range(sp["keystones"]):
        ang = i * (360.0 / sp["keystones"])
        rad = math.radians(ang)
        if sp["mode"] == "chevron_in":
            keystone_chevron(img, 19, ang, 5, WHITE, inward=True)
        elif sp["mode"] == "chevron_out":
            keystone_chevron(img, 21, ang, 5, WHITE, inward=False)
        else:
            keystone_crescent(img, 16, ang, WHITE)
        # Floating elemental spark outside ring
        sx, sy = CX + math.cos(rad) * 29, CY + math.sin(rad) * 29
        sparkle_cross(img, sx, sy, h if i % 2 == 0 else a, 2)
    sig_fn(img, h, WHITE)
    return add_glow(img, sp["main"], 0.55)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    master = Image.new("RGBA", (FW * 4, FH * len(SPELLS)), CLEAR)
    meta = {"frameWidth": FW, "frameHeight": FH, "frames": ["draw", "close", "activate", "bloom"], "spells": []}

    for row, sp in enumerate(SPELLS):
        sheet = Image.new("RGBA", (FW * 4, FH), CLEAR)
        for col in range(4):
            fr = render_spell_frame(sp, col)
            sheet.paste(fr, (col * FW, 0))
            master.paste(fr, (col * FW, row * FH))
        sheet.save(OUT_DIR / f"{sp['id']}.png")
        meta["spells"].append({
            "id": sp["id"],
            "hasMagic": sp.get("hasMagic", True),
            "spell": sp["spell"],
            "element": sp["element"],
            "sigil": sp["sigil"],
            "row": row,
            "sheet": f"sprites/spells/{sp['id']}.png",
            "color": "#%02X%02X%02X" % sp["main"],
        })

    master.save(OUT_DIR / "master_spells.png")
    with open(OUT_DIR / "spells.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    # Gorgeous labeled grimoire-style showcase (2x scale)
    scale = 2
    pad = 14
    label_w = 220
    pw = label_w + master.width * scale + pad * 2
    ph = master.height * scale + pad * 2 + 30
    show = Image.new("RGBA", (pw, ph), (20, 17, 29, 255))
    d = ImageDraw.Draw(show)
    headers = ["0 · draw (open)", "1 · ring closes", "2 · activate", "3 · bloom"]
    for i, htxt in enumerate(headers):
        d.text((label_w + pad + i * FW * scale + 18, 10), htxt, fill=(217, 174, 84, 255))
    for row, sp in enumerate(SPELLS):
        y = 30 + pad + row * FH * scale
        bg = (28, 24, 40, 255) if row % 2 == 0 else (34, 30, 48, 255)
        d.rectangle([pad, y, pw - pad, y + FH * scale - 4], fill=bg)
        d.text((pad + 12, y + 40), sp["id"].capitalize(), fill=(246, 240, 226, 255))
        d.text((pad + 12, y + 58), sp["spell"], fill=(*sp["hi"], 255))
        d.text((pad + 12, y + 76), sp["element"], fill=(172, 162, 146, 255))
        if not sp.get("hasMagic", True):
            d.text((label_w + pad + 110, y + 56), "NO MAGIC CIRCLE  -  Magical pet (sniffs ink, wiggles, naps & follows Richeh/Coco)", fill=(224, 214, 194, 255))
    show.alpha_composite(master.resize((master.width * scale, master.height * scale), Image.Resampling.NEAREST), (label_w + pad, 30 + pad))
    show.save(OUT_DIR / "showcase_spells.png")
    print(f"Generated {sum(1 for s in SPELLS if s.get('hasMagic', True))} casting seals (Brushbuddy set to non-magical pet) in {OUT_DIR}")


if __name__ == "__main__":
    main()
