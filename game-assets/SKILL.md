---
name: game-assets
description: Creates polished, original game assets for 2D and 3D games. 2D - puzzle blocks and tiles, collectible icons (coins, gems, stars, hearts), UI kits (buttons with pressed/disabled states, panels, progress bars, toggles, glyph icons), backgrounds, particle/FX sprite sheets, pixel art, app/store icons as PNG/SVG at @1x/@2x/@3x or Android densities with atlases. 3D - low-poly props as glTF (.glb) and OBJ (blocks, coins, gems, crates, barrels, chests, rocks, trees, tiles and custom models from primitives), seamless PBR texture sets (albedo, normal, roughness, AO, height), skyboxes, and 3D models rendered to isometric or 8-direction sprites. One consistent palette and style, ready for Unity, Godot, Unreal, Phaser, three.js, Flutter. Use whenever the user asks for game art, sprites, tiles, icons, UI, 3D models, low-poly props, textures, skyboxes, "oyun asseti", "sprite", "oyun görseli", "3D model", "doku/texture", or art for a mobile, web or 3D game, even if they don't say "asset".
---

# Game Assets

Make game art that looks like it came from one artist: one palette, one light
direction, one outline rule, sizes that fit the engine. Two bundled
libraries, Pillow + numpy only:
- `gamekit` (2D) draws everything supersampled and anti-aliased.
- `gamekit3d` (3D) builds low-poly meshes, writes .glb/.obj, generates
  seamless PBR textures and skyboxes, and renders models to previews/sprites.
For any 3D request read `references/3d-guide.md` first.

## Ground rules

1. **Original work only.** Never recreate or imitate a specific existing
   game's characters, logos, mascots, art, UI layout or brand look, even
   renamed or "inspired by". Generic genre elements (a glossy block, a coin,
   a heart, a play button) are fine. If the user asks for a copy, offer an
   original design in the same genre instead.
2. **One set, one style.** Pick a palette and a style once and use them for
   every asset in the request (see `references/art-direction.md`).
3. **Look before you deliver.** Always render a preview and look at it on a
   dark and a light background, and when possible in a mock scene.
4. **Run the checker** (`scripts/check_assets.py`) and fix every warning.

## Workflow

### 1. Pin down the brief (ask only what you can't infer)
- Game genre and target platform (mobile portrait? desktop? pixel art?)
- 2D or 3D? For 3D: real-time models, textures/skybox, or 3D rendered to sprites?
- Engine (Unity, Godot, Unreal, Phaser, three.js, Flutter, Android native, web) → export format
- Mood → palette. Defaults: casual puzzle = `candy`, kids/cozy = `pastel`,
  arcade = `neon`, RPG/farm = `forest`, retro = `retro8`, water/sky = `ocean`.
- Base size: logical @1x size of each asset (a 64 px tile, a 220x76 button).
If the user gave none of this, choose sensible defaults, say which, and go.

### 2. Plan the set
Write a short list: asset name, type, colour, size. Use `snake_case` names
with a prefix per category: `block_`, `icon_`, `btn_`, `panel_`, `bar_`,
`fx_`, `bg_`, `glyph_`. Read `references/art-direction.md` for sizing,
contrast and consistency rules.

### 3. Generate
**Fast path - JSON spec** (best for kits). Copy `examples/puzzle_kit.json`,
edit it, run:

```bash
python3 scripts/make_assets.py my_spec.json --out out/my_game
```

It writes every asset at each scale (`name.png`, `name@2x.png`, `name@3x.png`),
an `atlas.png` + `atlas.json`, a `manifest.json` and `_preview.png`. All
spec options: `references/spec-format.md`.

**Flexible path - Python** (custom shapes, compositions, new asset kinds):

```python
import sys; sys.path.insert(0, "<skill_dir>/scripts")
from gamekit import Palette, assets as A, export as E, draw as D, shapes as S

pal = Palette("candy")
E.save(A.block(192, "red", "glossy", palette=pal), "out/block_red@3x.png")

# custom icon in the house style: build a mask, then styled()
cv = D.Canvas(192)
m = D.m_or(S.circle(cv, (30, 40, 120, 130)), S.star(cv, (80, 20, 170, 110)))
D.styled(cv, m, pal["purple"], "glossy")
E.save(cv.finish(), "out/icon_custom.png")
```

Key building blocks:
| Need | Use |
|---|---|
| Tile / block | `A.block(size, color, style, shape)` shapes: square, circle, hex, diamond; `A.gem_block` faceted; `glow_color=` for neon |
| Board / grid | `A.board(cols, rows, cell, gap)`, `A.empty_cell` |
| Icons | `A.icon(name, ...)` star, heart, gem, bolt, shield, crown, drop, gear, hex, circle; `A.coin` |
| UI glyphs | `A.glyph(name)` play, pause, check, cross, plus, arrow, home, sound, gear |
| Buttons | `A.button`, `A.button_states` (normal/pressed/disabled), `A.round_button` |
| Panels & HUD | `A.panel`, `A.progress_bar`, `A.toggle` |
| Backgrounds | `A.background(w, h, pal, pattern)` none, dots, stripes, grid, bokeh, confetti, rays |
| FX | `A.sparkle`, `A.orb`, `A.ring`, `A.confetti_piece`, `A.burst_frames` (animation) |
| Pixel art | `gamekit.pixel.sprite(grid, colors, scale_by, outline)` |
| App icon | `A.app_icon_master` then `E.app_icons` |
| Any shape | masks from `Canvas.rrect/ellipse/polygon/stroke_path` + `shapes.*`, combine with `m_or/m_and/m_sub`, render with `draw.styled` |

Styles for `styled`/`block`: `glossy` (default, candy shine), `jelly`
(rounder, stronger shine), `flat` (outline + bevel, no shine), `toon`
(hard two-tone shadow), `soft` (no outline, soft shadow; modern/minimal).

**Vector path - SVG.** When the user needs SVG (scalable UI, web games),
write the SVG by hand following `references/svg-guide.md` and rasterise with
`python3 scripts/svg_to_png.py file.svg --sizes 64 128 192`.

**3D path** (models, textures, skyboxes, pre-rendered sprites). Copy
`examples/world3d.json`, edit it, run:

```bash
python3 scripts/make_3d.py my_world.json --out out/my_world
```

It writes `models/*.glb` (+ `models/obj/*.obj/.mtl`), `sprites/`,
`textures/<name>/<name>_{albedo,normal,roughness,ao,height}.png`,
`skybox/`, `manifest.json` and `_preview.png`. For custom models compose
primitives (`box`, `cylinder`, `cone`, `icosphere`, `lathe`, `extrude`) in
Python - see `references/3d-guide.md`. Keep Y up, metres, pivot at the base,
and render every model with `gamekit3d.render.render()` to look at it.

**Unity users:** always add `"unity": {"pixels_per_unit": 100}` to the 3D spec.
It writes `unity/GameKit/` - a folder the user drags into `Assets/`, where an
editor script creates pipeline-correct materials (Built-in/URP/HDRP), prefabs
with colliders, texture/sprite/skybox import settings and a demo scene
(*Tools > GameKit*). Tell the user exactly that, in one or two steps.

### 4. Review
1. Open `_preview.png` (dark top half, light bottom half) and look at it.
2. For gameplay sets, compose a mock screen (`examples/demo_scene.py` shows
   how) and check the pieces read first, the background stays behind, and
   colours of different pieces are easy to tell apart.
3. `python3 scripts/check_assets.py out/my_game` - fix clipping, size
   mismatches, broken or heavy .glb files, non-tiling textures and other
   warnings, then regenerate.
4. For 3D: look at the turntable/iso previews from several angles; check
   scale against a 1 m crate, the pivot on the ground, and the triangle count.
5. Iterate on anything that looks off: wrong weight of outline, muddy
   colours, details that vanish at @1x. Small sizes need simpler shapes.

### 5. Export for the engine
See `references/engine-export.md` for folder layouts and import settings
(Unity, Godot, Phaser/Pixi, Flutter, Android, iOS). Highlights:
- `E.scale_set` → @1x/@2x/@3x; `E.android_set` → `drawable-<density>/`
- `E.save_atlas` → TexturePacker JSON Hash (Phaser, Pixi, Cocos, libGDX)
- `E.grid_sheet` → equal-cell animation sheets (Unity grid slicing, Godot hframes)
- `E.app_icons` → Play Store 512, launcher mipmaps, adaptive foreground, iOS sizes
- `E.save` bleeds edge colours into transparent pixels so filtering shows no dark halos.

### 6. Deliver
Give the user: the folder (or a zip), the preview image, a one-line list of
what's inside, the palette name and the style used, and how to import it in
their engine. Mention anything you approximated.

## Files
- `scripts/gamekit/` - drawing library (`palette`, `draw`, `shapes`, `assets`, `pixel`, `export`)
- `scripts/make_assets.py` - build a set from a JSON spec
- `scripts/check_assets.py` - quality checks for a folder of PNGs
- `scripts/svg_to_png.py` - rasterise SVGs
- `scripts/gamekit3d/` - 3D library (`mesh`, `props`, `export3d`, `render`, `textures`)
- `scripts/make_3d.py` - build 3D models, sprites, textures, skyboxes from a JSON spec
- `scripts/gamekit3d/unity.py` + `assets/unity/*.cs` - Unity drop-in folder and auto-setup editor script
- `references/art-direction.md` - style, colour, size and readability rules
- `references/engine-export.md` - per-engine export and import guide
- `references/spec-format.md` - every JSON spec option
- `references/svg-guide.md` - how to hand-write good SVG game assets
- `references/3d-guide.md` - 3D conventions, API, textures, skyboxes, engine import
- `references/palettes.json` - curated palettes (add your own here)
- `examples/` - `puzzle_kit.json`, `neon_arcade.json`, `demo_scene.py`, `world3d.json`
