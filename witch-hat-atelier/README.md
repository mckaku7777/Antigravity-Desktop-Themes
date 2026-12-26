# Witch Hat Atelier — Pixel Desktop Theme

An animated pixel-art **Antigravity Desktop Theme** inspired by Kamome Shirahama's *Witch Hat Atelier* (*Tongari Boushi no Atelier*). Seven characters from Qifrey's Atelier wander across your screen, cast glowing magic circles, nap when tired, react when clicked, and can be dragged anywhere on the desktop.

## Preview

![Witch Hat Atelier Pixel Sprite Showcase](sprites/preview_4x.png)

## Character Roster (9-Frame 64×64 Spritesheets)

Each character includes `idle` (2 frames), `walk` (4 frames), `magic` (2 frames), and `sleep` (1 frame), rendered with warm storybook ink outlines (`#201826`), expressive anime chibi faces, and layered *Witch Hat Atelier* outfits:

| Character | Motif | Magic Specialty | Key Design Details |
| :--- | :--- | :--- | :--- |
| **Coco** | Summer | Wind Magic | Blondish-green bob, cream & teal apprentice capelet, pointed cap with lime-gold band |
| **Agott Arklaum** | Autumn | Bestial Magic | Dark violet-black hair, violet eyes, apprentice uniform with deep purple ribbon |
| **Tetia** | Spring | Sand Magic | Fluffy curly pink pigtails, rose-pink trim & bow, energetic stride |
| **Richeh** | Winter | Crystal Magic | Long flowing ice-blue hair, sky-blue accents & ribbon |
| **Qifrey** | Moon | Water Magic | Tall A-line white robes, asymmetric glasses (dark right lens, clear blue left), black hat ribbon |
| **Olruggio** | Sun | Fire Magic | Dark heavy velvet cloak with blue & gold trim, stubble, swapped light pompom tassel |
| **Brushbuddy** | Ink | Fudemushi Mascot | Fluffy white elongated creature with brush-tip tail dipped in magic blue ink |

## Files

- `theme.json` — Theme manifest (`Midnight Ink` & `Atelier Parchment` color tokens + sprite/behavior config)
- `styles/theme.css` — CSS custom properties for reuse across Antigravity desktop UI
- `sprites/` — Individual 288×32 spritesheets, single-frame idle PNGs, `master_sheet.png`, `preview_4x.png`, and `atlas.json`
- `scripts/generate_sprites.py` — Reproducible Pillow script used to generate all pixel sprites
- `index.html` — Live animated desktop companion stage (open in any browser to see all 7 characters moving around, casting spells, sleeping, and interacting!)

## Regenerating Sprites

```bash
python3 witch-hat-atelier/scripts/generate_sprites.py
```

## Interactive Controls

- **Click** any character to make them cast a spell and show a dialogue line.
- **Drag & drop** characters anywhere on the desktop floor.
- **Cast All** triggers a synchronized Atelier magic circle flourish.
- **Nap Time** puts the whole Atelier to sleep with floating `Z` animations.
- **Day / Night** toggles between **Atelier Parchment** (warm sunlit parchment) and **Midnight Ink** (cozy starry atelier night).
