---
name: game-assets
description: Creates polished, original game assets for 2D and 3D games. 2D - puzzle blocks, tiles, icons, UI kits, backgrounds, FX sheets, pixel art, app icons as PNG/SVG at @1x/@2x/@3x or Android sizes. 3D - 161 low-poly props in 9 genres plus a Kit builder, rigged and animated realistic characters, flat, hand-painted stylized or realistic PBR looks (wood grain, stone, tiles, metal, edge wear, dirt), emissive FX, GLB/OBJ with LODs, PBR textures, skyboxes, sprites, cinematic key art and camera clips (quality draft to ultra, god rays, lens flare, mist, film looks, time-of-day sun with soft realistic shadows), and a drop-in Unity GameKit folder (prefabs, time-of-day sun, grass that bends where the player walks). Use for game art, sprites, tiles, icons, UI, 3D models, characters, props, textures, key art, "oyun asseti", "sprite", "oyun görseli", "3D model", "karakter", "doku", "hand-painted", "el boyaması", "gerçekçi", "realistic", "PBR", "sinematik", or art for any 2D or 3D game, even if they don't say "asset".
---

# Game Assets

Make game art that looks like it came from one artist: one palette, one light direction,
one outline rule, sizes that fit the engine, and a look that reads as its genre at a
glance. Two bundled libraries, Pillow + numpy only:

- `gamekit` (2D) draws everything supersampled and anti-aliased.
- `gamekit3d` (3D) builds low-poly meshes, writes optimized `.glb` / `.obj` with LODs,
  generates seamless PBR textures and skyboxes, bakes a **hand-painted stylized** look
  into texture atlases (`painted`), bakes **realistic PBR** atlases (`realistic`: albedo,
  normal, roughness/metallic/AO) with material-aware wood, stone, tile, metal and fabric
  plus edge wear and grime, renders previews/sprites, renders
  **cinematic key art**, and writes a self-configuring **Unity `GameKit`** folder.

**Read before working:**

| Task | Read |
|---|---|
| Any 3D work | `references/3d-guide.md` + the genre playbook `references/genres/<genre>.md` |
| 3D project from brief to delivery | `references/design-process.md` |
| Hand-painted / stylized / painterly 3D | `references/hand-painted.md` |
| Realistic / PBR / "gerçekçi" 3D props | `references/realistic.md` |
| Lighting, key art, FX/emissive models, quality levels, effects, sun and shadows, clips | `references/cinematic.md` |
| Game characters (rigged, animated, realistic or stylized) | `references/characters.md` |
| LODs, budgets, draw calls, textures | `references/optimization.md` |
| Unity output and the importer | `references/unity-guide.md` |
| What props exist (names, budgets, colliders) | `references/prop-catalog.md`, `python3 scripts/make_3d.py --list [genre]` |
| 2D style rules / engine import / JSON specs | `references/art-direction.md`, `references/engine-export.md`, `references/spec-format.md` |

## Ground rules

1. **Original work only.** Never recreate or imitate a specific existing game's
   characters, logos, mascots, art, UI layout, buildings, weapons or brand look, even
   renamed or "inspired by". Generic genre elements (a glossy block, a coin, a heart, a
   cottage, a tower, a gravestone) are fine. If the user asks for a copy, offer an
   original design in the same genre instead.
2. **One set, one style.** Pick a palette, a shading style and a light preset once and
   use them for every asset in the request (`references/art-direction.md`).
3. **Look before you deliver.** Always render a preview and look at it - 2D on a dark and
   light background, 3D from several angles plus every key-art frame.
4. **Run the checker** (`scripts/check_assets.py`) and fix every error and warning.
5. **Optimize by default.** 3D: LODs on, triangle budgets respected, sensible texture
   sizes, texture sets that tile. 2D: even sizes, clean @1x/@2x/@3x, power-of-two atlases.
6. **Genre first (3D).** Start every 3D spec from a genre (`"genre": "cozy"`): it sets the
   palette and lighting defaults, and the genre playbook tells you which props, camera,
   effects and budgets fit.
7. **Pick the look (3D).** Flat low-poly is the default. For "hand-painted", "stylized",
   "painterly" or a cosy RPG / mobile adventure / MOBA feel, add `"style": "painted"`
   (or `--style painted`) and follow `references/hand-painted.md`. For "realistic",
   "gerçekçi", "PBR", survival, shooter, horror or a grounded look, add
   `"style": "realistic"` (or `--style realistic`) and follow `references/realistic.md`.

## Workflow

### 1. Pin down the brief (ask only what you can't infer)

- 2D or 3D? Game genre and target platform (mobile portrait? desktop? pixel art? VR?).
- For 3D: real-time low-poly models, a full starter kit, textures/skybox, key art, or
  3D rendered to sprites? Which camera does the game use (top-down, first-person,
  third-person, isometric)?
- Engine (Unity, Godot, Unreal, Blender, three.js, Roblox, Phaser, Flutter, Android
  native, web) → export format and whether the Unity `GameKit` folder is wanted.
- Mood → palette. 2D defaults: casual puzzle = `candy`, kids/cozy = `pastel`, arcade =
  `neon`, RPG/farm = `forest`, retro = `retro8`, water/sky = `ocean`. 3D defaults: the
  genre palette (table below).
- Scope: one prop or a kit (15-25 models is the sweet spot for one run).

If the user gave none of this, choose sensible defaults, say which ones, and go.

### 2. Plan the set

- **2D:** write a short list: asset name, type, colour, size. `snake_case` names with a
  category prefix: `block_`, `icon_`, `btn_`, `panel_`, `bar_`, `fx_`, `bg_`, `glyph_`.
- **3D:** cover the genre's roles, then stop: 1-2 landmarks, 2-4 modular pieces, 3-5
  interactables, 1-4 pickups, 2-4 obstacles/cover, 2-3 light/FX props, 3-6 small
  dressing props, a ground texture. Budget triangles, textures (2-5 sets, 512/1024),
  one skybox, 2-3 art frames. The role table, decision tables and anti-patterns are in
  `references/design-process.md`; each playbook has a ready brief.

| Genre key | Playbook | Default palette | Cinematic preset | Skybox | Starter spec |
|---|---|---|---|---|---|
| `classic` | `references/genres/classic.md` | `candy` | `studio` | `day` | `examples/world3d.json` |
| `cozy` | `references/genres/cozy.md` | `cozy` | `golden_hour` | `sunset` | `examples/genres/cozy.json` |
| `fps` | `references/genres/fps.md` | `fps` | `noon_tactical` | `day` | `examples/genres/fps.json` |
| `rpg` | `references/genres/rpg.md` | `rpg` | `epic` | `dusk` | `examples/genres/rpg.json` |
| `moba` | `references/genres/moba.md` | `moba` | `moba_arena` | `day` | `examples/genres/moba.json` |
| `horror` | `references/genres/horror.md` | `horror` | `horror` | `night` | `examples/genres/horror.json` |
| `puzzle` | `references/genres/puzzle.md` | `puzzle` | `puzzle_clean` | `day` | `examples/genres/puzzle.json` |
| `rhythm` | `references/genres/rhythm.md` | `rhythm` | `neon` | `night_city` | `examples/genres/rhythm.json` |
| `party` | `references/genres/party.md` | `party` | `party_bright` | `day` | `examples/genres/party.json` |

### 3. Generate

**2D fast path - JSON spec** (best for kits). Copy `examples/puzzle_kit.json`, edit it:

```bash
python3 scripts/make_assets.py my_spec.json --out out/my_game
```

It writes every asset at each scale (`name.png`, `name@2x.png`, `name@3x.png`), an
`atlas.png` + `atlas.json`, a `manifest.json` and `_preview.png`. All options:
`references/spec-format.md`.

**2D flexible path - Python** (custom shapes, compositions, new asset kinds):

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

Styles for `styled`/`block`: `glossy` (default, candy shine), `jelly` (rounder, stronger
shine), `flat` (outline + bevel, no shine), `toon` (hard two-tone shadow), `soft` (no
outline, soft shadow).

**2D vector path - SVG.** For scalable UI or web games, hand-write the SVG following
`references/svg-guide.md` and rasterise with
`python3 scripts/svg_to_png.py file.svg --sizes 64 128 192`.

**3D path - JSON spec** (models, textures, skyboxes, sprites, key art, Unity):

```bash
python3 scripts/make_3d.py examples/genres/cozy.json            # complete cozy starter kit
python3 scripts/make_3d.py my_world.json --out out/my_world      # your spec
python3 scripts/make_3d.py --list fps                            # props of one genre (no arg = all 161)
python3 scripts/make_3d.py --presets                             # 14 cinematic presets + aliases
python3 scripts/make_3d.py examples/painted_world.json           # hand-painted stylized set
python3 scripts/make_3d.py examples/genres/rpg.json --style painted   # any spec, painted
python3 scripts/make_3d.py examples/realistic_village.json        # realistic PBR set
python3 scripts/make_3d.py examples/genres/horror.json --style realistic  # any spec, realistic
python3 scripts/make_3d.py examples/cinematic_village.json            # characters, sun, effects, clips
python3 scripts/make_3d.py my_world.json --quality high                # sharper key art (draft|standard|high|ultra)
```

Outputs: `models/*.glb`, `models/obj/*.obj/.mtl`, `models/lod/*_LOD1/2.obj` (with
`"lod": true`), `sprites/`, `textures/<set>/<set>_{albedo,normal,roughness,ao,height
[,metallic]}.png`, `skybox/<sky>/`, `art/<name>.png` (cinematic key art), `unity/GameKit/`
(when `"unity"` is present), `manifest.json` and `_preview.png`. Every key is documented in
`references/spec-format.md` (3D section); starter specs live in `examples/genres/`,
`examples/world3d.json` and `examples/showcase.json`.

- **161 catalog props in 9 genres** (`gamekit3d.catalog`): buildings, furniture, weapons,
  devices, tiles, pickups, nature, decor, emitters. Use them in a spec by name
  (`{"prop": "well", "at": [3.9, 0, 1.7], "rotate": 22}`) and vary them with keyword
  arguments (`gravestone(variant="cross")`, `moba_tower(team="red")`,
  `tetromino(shape="I", color="blue")`, `dead_tree(seed=3)`).
- **Custom models:** compose primitives (`box`, `cylinder`, `cone`, `lathe`, `extrude`,
  `icosphere`, `uv_sphere`, `capsule`, `torus`, `tube`, `wedge`, `stairs`, outline helpers)
  or use `Kit` (`k.box`, `k.cyl`, `k.sphere`, `k.prism`, `k.fx`, `k.merge("name")`).
  Keep Y up, metres, pivot at the base centre, front +Z; render every model with
  `gamekit3d.render.render()` and look at it. API and conventions:
  `references/3d-guide.md`.
- **FX / cinematic models:** emissive materials (`emissive=`, `emissive_strength`),
  `add_flame`, `add_halo`, `k.fx` cards for portals/runes/beams/neon. One or two glow
  colours per prop; see `references/cinematic.md`.
- **Characters:** a `characters` list builds rigged humanoids (8 archetypes, 4 body
  styles from realistic to chibi, hair, beard, skin, outfit layers, held props) with a
  Unity/Mixamo-named skeleton and `idle`/`walk`/`run` clips in the GLB, a static OBJ and
  optional sprite sheets. Make only original characters, never a known one. See
  `references/characters.md`.
- **Image quality and cinematic effects:** `"quality": "draft|standard|high|ultra"`
  (supersampling, soft shadows, ambient occlusion), `rays`, `flare`, `streaks`, `mist`,
  `look` (7 film looks), and `"time_of_day": 17.5` / `clouds` for a physical sun with
  realistic, contact-hardening soft shadows. `"clip": {"move": "orbit|dolly|crane|
  push_in|reveal|timelapse"}` turns an art entry into an animated WebP/GIF. Render drafts
  first; `high`/`ultra` are slow. See `references/cinematic.md`.
- **Interactive grass:** the `grass_patch` prop + Unity `GameKitGrassBender` on the player
  = grass that bends where they walk and springs back; `bend=[(x, z, r)]` flattens a path
  in renders.
- **Scenes:** `{"prop": "scene", "name": "farm_corner", "items": [...]}` merges items into
  one mesh; the same `items` syntax stages `art` entries.
- **Optimize:** `"lod": true` for kits, `"mode": "palette"` for mobile/spam prop sets
  (GLB), 512-1024 px textures, budgets in `references/optimization.md`.

**Unity users:** always add `"unity": {"pixels_per_unit": 100, "ground_texture": "...",
"sky": "..."}` to a 3D spec (an empty `"unity": {}` works too). It writes
`unity/GameKit/` - a folder the user drags into `Assets/`; an editor script then creates
Built-in/URP/HDRP materials (lit, HDR emissive, glass, additive FX), prefabs with
LODGroups, colliders, pickup triggers and flicker lights, texture-set materials, a skybox
material and a demo scene (with a time-of-day `GameKitSun` and, for grass, a walker that
bends it). Tell the user exactly this in two steps: *drag `GameKit` into
`Assets/` → prefabs appear in `GameKit/Prefabs`; **Tools > GameKit > Create Demo Scene***
(re-run with **Tools > GameKit > Setup Assets**). With a character and `"unity":
{"playable": "<name>"}` (see `examples/playable_demo.json`) the kit also gets a walkable
demo: **Tools > GameKit > Create Playable Demo**, then Play (WASD, Shift, Space; T changes
the time of day). Details: `references/unity-guide.md`.

### 4. Review

1. Open `_preview.png` and look at it (2D: dark top half, light bottom half; 3D: prop
   renders plus texture, skybox and art thumbnails).
2. For gameplay sets, compose a mock screen (`examples/demo_scene.py` shows how) and
   check the pieces read first, the background stays behind, and colours of different
   pieces are easy to tell apart.
3. Run `python3 scripts/check_assets.py out/my_game` and fix clipping, size mismatches,
   broken or heavy `.glb` files, non-tiling textures, budget overruns and other warnings,
   then regenerate. Use `--quiet` for a short report.
4. **3D look checks:** view the contact sheet and every art frame; compare scale against
   a 1 m crate and a 2 m door; check pivots on the ground, silhouette readability,
   triangle counts, LOD levels, glow hierarchy and composition (`references/
   design-process.md` has the full art-director checklist and common fixes).
5. For 2D, check the @1x version: details that vanish at small sizes should be removed.
6. Iterate on anything that looks off - wrong outline weight, muddy colours, flat
   lighting, unreadable silhouettes. Render at low cost (3D: `--only`, `--no-art`,
   480 x 270 drafts) until it looks right.

### 5. Export for the engine

`references/engine-export.md` has folder layouts and import settings. Highlights:

- 2D: `E.scale_set` → @1x/@2x/@3x; `E.android_set` → `drawable-<density>/`;
  `E.save_atlas` → TexturePacker JSON Hash (Phaser, Pixi, Cocos, libGDX);
  `E.grid_sheet` → equal-cell animation sheets; `E.app_icons` → Play Store 512, launcher
  mipmaps, adaptive foreground, iOS sizes; `E.save` bleeds edge colours so transparent
  pixels do not halo.
- 3D Unity: `unity/GameKit/` drop-in (see above).
- 3D other engines: `.glb` opens directly in Godot 4, Unreal 5, Blender, three.js,
  Babylon; OBJ for Roblox/legacy tools. Normal maps are OpenGL (+Y) - generate with
  `"flip_green": true` for Unreal/DirectX. FX are unlit + alpha-blended in GLB and
  additive in Unity. `references/engine-export.md` explains LODs, skyboxes and
  materials per engine.

### 6. Deliver

Give the user: the folder (or a zip), the preview image and key-art frames, a one-line
list of what is inside (2D: asset count, sizes, atlas; 3D: model count, triangles, LODs,
texture sets, skybox, sprites, art), the palette name and style/preset used, the exact
import steps for their engine, and anything you approximated. Mention assumptions
(e.g. "512 px textures for mobile", "flat-shaded low-poly", "characters in standard quality").

## Files

- `scripts/gamekit/` - 2D library (`palette`, `draw`, `shapes`, `assets`, `pixel`, `export`)
- `scripts/make_assets.py` - build a 2D set from a JSON spec
- `scripts/check_assets.py` - quality checks for 2D and 3D output folders
- `scripts/svg_to_png.py` - rasterise SVGs
- `scripts/gamekit3d/` - 3D library: `mesh` (primitives, materials, outlines), `props` +
  `props_<genre>` (161 props, `Kit`, FX helpers), `catalog` (genres, budgets, colliders),
  `export3d` (GLB/OBJ, LODs, palette mode), `render` (previews, sprites), `textures`
  (16 PBR sets, 9 skybox presets), `cinematic` (key-art renderer, 14 presets), `painted`
  (hand-painted bake, painted textures), `realistic` (PBR bake: albedo, normal, ORM, Unity
  mask), `audio` (procedural footsteps and ambience loops as WAV), `characters` (rigged, animated humanoids),
  `sdf` (signed-distance modelling + surface nets), `unity` (`GameKit` exporter)
- `scripts/make_3d.py` - build 3D models, sprites, textures, skyboxes, key art and Unity
  folder from a JSON spec (`--list`, `--presets`, `--only`, `--no-art`, `--no-preview`,
  `--no-unity`, `--style flat|painted|realistic`, `--quality draft|standard|high|ultra`)
- `tests/smoke_test.py` - quick self-test of the 2D and 3D pipelines (run after edits)
- `assets/unity/*.cs` - Unity importer (`GameKitImporter`), runtime helpers
  (`GameKitPickup`, `GameKitPulse`, `GameKitSun`, `GameKitGrassBender`, `GameKitMeshFlipbook`,
  `GameKitPlayerController`, `GameKitFollowCamera`, `GameKitDemoHUD`) and
  `assets/unity/shaders/` (GameKit/Grass for URP and Built-in); copied into every kit
- `references/3d-guide.md` - 3D conventions, primitives, `Kit`, API, textures, skyboxes
- `references/hand-painted.md` - hand-painted stylized look: rules, options, engines
- `references/realistic.md` - realistic PBR look: material families, maps, options, engines
- `references/characters.md` - characters: options, realism, rig, animation, engines
- `references/cinematic.md` - key-art renderer, presets, overrides, FX/emissive recipes
- `references/optimization.md` - budgets, LODs, palette mode, textures, Unity import
  settings, `check_assets.py` rules
- `references/unity-guide.md` - drop-in Unity folder, importer behaviour, prefabs,
  scripts, demo scene, troubleshooting
- `references/design-process.md` - brief → plan → model → stage → review → deliver loop
- `references/genres/` - playbooks for the 9 genres + `README.md`
- `references/prop-catalog.md` - all 161 props with category, budget, collider, tags
- `references/art-direction.md` - 2D + 3D style, colour, palette, material rules
- `references/engine-export.md` - per-engine export/import guide (2D + 3D)
- `references/spec-format.md` - every JSON spec option (`make_assets.py` and `make_3d.py`)
- `references/svg-guide.md` - how to hand-write good SVG game assets
- `references/palettes.json` - 16 curated palettes (add your own here)
- `examples/` - `puzzle_kit.json`, `neon_arcade.json`, `demo_scene.py`, `world3d.json`,
  `showcase.json`, `painted_world.json`, `realistic_village.json`, `cinematic_village.json`, `playable_demo.json`, `genres/{cozy,fps,rpg,moba,horror,puzzle,rhythm,party}.json`
