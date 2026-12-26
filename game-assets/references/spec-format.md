# JSON spec format (2D: make_assets.py)

```json
{
  "palette": "candy",              // name in palettes.json
  "palette_data": { ... },          // optional: inline palette instead (same shape as palettes.json entries)
  "out": "out/my_game",            // overridden by --out
  "scales": [1, 2, 3],              // drawn at max scale, downsampled; omit for single size
  "atlas": true,                    // pack @1x assets (not backgrounds) into atlas.png/json
  "preview": true,                  // write _preview.png
  "assets": [ { "type": "...", "name": "...", ... } ]
}
```

Sizes are **@1x logical pixels**. Colours are palette keys (`red`,
`primary`, `panel`...) or hex (`"#FFAA00"`). `"colors": [..]` on any entry
repeats it per colour; use `{color}` in `name`.

| type | options (defaults) |
|---|---|
| block | size 64, color, style glossy, shape square/circle/hex/diamond, glow (colour or true) |
| gem_block | size 64, color |
| empty_cell | size 64, color (ink) |
| board | cols 8, rows 8, cell 40, gap 3, frame, cell_color |
| icon | shape star/heart/gem/bolt/shield/crown/drop/gear/hex/circle, size 64, color, style |
| coin | size 64, color yellow, mark star (or any icon shape) |
| glyph | glyph play/pause/check/cross/plus/arrow/home/sound/gear, size 48, fill #FFF, ink, direction (arrow), on (sound) |
| button | w 220, h 76, label, color primary, glyph, font (path) |
| button_states | same as button; writes _normal, _pressed, _disabled |
| round_button | size 72, glyph pause, color secondary |
| panel | w 360, h 260, color panel, header (text), header_color secondary, ink, font |
| progress | w 260, h 30, value 0.6, color primary |
| toggle | w 90, h 46, on true, color primary |
| background | w 1080, h 1920, pattern none/dots/stripes/grid/bokeh/confetti/rays, seed 7, intensity 1 (not scaled) |
| sparkle / orb / ring | size, color |
| confetti | size 16, color |
| burst | size 96, color, frames 8 → `<name>_sheet[@Nx].png` |
| pixel | grid [rows], map {char: hex}, scale 8, outline hex, shade true |
| app_icon | motif blocks or icon shape, color, size 1024 → `app_icon/` folder |

Text uses the first font found from: `font` option, `$GAMEKIT_FONT`, Inter
ExtraBold, DejaVu Sans Bold, Liberation Sans Bold, Arial Bold. Pick a font
that has every glyph you need (e.g. Turkish ç ğ ı İ ö ş ü) and whose licence
allows bundling in a game (Inter, Nunito, Baloo 2, Fredoka are OFL).

---

# JSON spec format (3D: make_3d.py)

**Fast check:** `python3 scripts/make_3d.py examples/genres/cozy.json`. The genre starters
in `examples/genres/` are complete, current examples of every key below; `examples/
world3d.json` is the minimal legacy-compatible classic kit.

```json
{
  "genre": "cozy",                        // genre defaults (palette + art preset + labels)
  "title": "Cozy Village",                // copied to manifest + Unity manifest
  "palette": "cozy",                      // optional; default: genre palette, else "candy"
  "palette_data": { "colors": {}, ... },  // optional inline palette (same shape as palettes.json entry)
  "out": "out/cozy",                      // overridden by --out
  "format": ["glb", "obj"],               // any of "glb", "obj"
  "mode": "materials",                    // "materials" | "palette" (GLB only)
  "shading": "flat",                      // "flat" | "smooth"
  "style": "flat",                        // "flat" low-poly | "painted" hand-painted | "realistic" PBR (also --style)
  "painted": { "bands": 3, "wonky": 0.012, "unlit": true },  // painted options, see hand-painted.md
  "realistic": { "atlas": 1024, "wear": 1.0, "dirt": 1.0, "normal_strength": 3.0, "ao_strength": 1.0 },  // see realistic.md
  "optimize": true,                       // clean_mesh (drop degenerate, weld, drop unused materials)
  "lod": true,                            // build LOD1/LOD2 OBJs for every model (per-model override below)
  "preview": true,                        // write _preview.png contact sheet
  "art_preset": "golden_hour",            // default preset for art entries (default: genre preset, else "studio")
  "models": [ { "prop": "cottage" }, { "prop": "well", "at": [3.9, 0, 1.7], "rotate": 22 } ],
  "sprites": [ { "model": "cottage", "directions": 4, "size": 160, "name": "cottage_4dir" } ],
  "textures": [ { "type": "grass", "size": 1024, "seed": 1 } ],
  "skybox": [ { "preset": "sunset", "name": "sky_sunset", "equirect": 1024 } ],
  "art": [ { "name": "cozy_village", "preset": "golden_hour", "width": 1280, "height": 720,
             "items": [ { "prop": "cottage" }, { "prop": "well", "at": [3.9, 0, 1.7] } ] } ],
  "unity": { "pixels_per_unit": 100, "glb": false, "ground_texture": "grass", "sky": "sky_sunset" }
}
```

Per model you can also set `"style"` (`"flat"` / `"painted"` / `"realistic"`, and `"wear"` / `"dirt"` for realistic), `"atlas"` (painted atlas
size), `"wonky"` and `"seed_paint"`; per texture `"style": "pbr"` keeps a texture unpainted
in a painted spec. See `references/hand-painted.md`.

Only one spec file per run. Unknown prop names, texture types, skybox presets or genres
stop the build with the list of valid names (prop errors also suggest close matches).

## Top-level keys

| Key | Default | Meaning |
|---|---|---|
| `genre` | `""` | one of `classic, cozy, fps, rpg, moba, horror, puzzle, rhythm, party` - sets the default palette and art preset, and tags the manifest (see [genres/](genres/README.md)) |
| `title` | `""` | manifest + Unity manifest title |
| `palette` | genre palette, else `candy` | palette name from [palettes.json](palettes.json) (16 palettes) |
| `palette_data` | - | inline palette object (`colors`, `ui`, `bg`, `ink`) used instead of the named palette |
| `out` | `out/3d` | output folder (`--out` wins) |
| `format` | `["glb", "obj"]` | export formats: `glb` → `models/<name>.glb`, `obj` → `models/obj/<name>.obj` + `.mtl` |
| `mode` | `"materials"` | GLB material mode: `materials` (one material per named part) or `palette` (one material + palette texture, flat shaded) |
| `shading` | `"flat"` | `flat` or `smooth` normals for GLB/OBJ export |
| `optimize` | `true` | run `export3d.clean_mesh` on every model (drops degenerate triangles, welds vertices) |
| `lod` | `false` | build LOD1/LOD2 for all models; per-model `lod` overrides it |
| `preview` | `true` | write `_preview.png` (5-column contact sheet of previews, textures, skyboxes, art) |
| `art_preset` | genre preset, else `studio` | default cinematic preset for art entries |
| `models` | `[]` | model entries (below) |
| `sprites` | `[]` | sprite entries (below) |
| `textures` | `[]` | texture-set entries (below) |
| `skybox` | `[]` | skybox entries (below) |
| `art` | `[]` | cinematic key-art entries (below) |
| `unity` | - | presence (truthy) writes `unity/GameKit/`; see below |

## `models` entries

| Key | Meaning |
|---|---|
| `prop` | **required** - a catalog prop name (161 props, `--list`) or `"scene"` |
| `name` | model name and file name; defaults to the prop name. Must be unique; use lowercase `snake_case` |
| `at` | `[x, y, z]` translation in metres, applied last |
| `rotate` | `22` (degrees around Y), `["y", 22]`, or a list of pairs like `[["x", 10], ["y", 22]]` applied in order |
| `scale` | number or `[sx, sy, sz]`, applied first |
| `items` | `prop: "scene"` only: list of model entries (any prop, scene or variant) merged into one mesh; the scene itself may also have `at`, `rotate`, `scale`, `name` |
| `lod` | `true` / `false` - overrides the top-level `lod` for this model |
| `preview` | `false` - skip this model's thumbnail in `_preview.png` |
| any other key | passed to the prop function as a keyword argument (colour and proportion options, e.g. `"variant": "cross"`, `"team": "red"`, `"seed": 3`, `"wall": "cream"`). Unknown keyword → `TypeError` |

Order of operations: build (or merge `items`) → `scale` → `rotate` → `at`.

## `sprites` entries

| Key | Default | Meaning |
|---|---|---|
| `model` | **required** | name of a model built in this run (must be listed in `models` and matched by `--only`) |
| `name` | `<model>_iso` / `<model>_sprite` | output name |
| `iso` | `false` | `true` = orthographic isometric views; `false` = perspective turntable at `yaw`/`pitch` |
| `directions` | `1` | frame count (4 or 8 for direction sheets) |
| `size` | `256` | frame size in px |
| `yaw`, `pitch` | `35`, `22` | camera for non-iso sprites |
| `outline` | `"#000000"` | outline colour |
| `shadow` | `true` | soft contact shadow |
| `toon` | `false` | harder toon shading for the sprite |

One frame → `sprites/<name>.png`; several directions → one horizontal strip
`sprites/<name>_sheet.png` (`directions` equal cells, bottom-centre pivots in Unity).

## `textures` entries

`type` (required) is one of the 16 texture sets: `grass, sand, dirt, cobblestone, bricks,
planks, metal_plate, floor_tiles, roof_tiles, bark, moss_stone, concrete, rust, fabric,
hex_floor, asphalt`. Other keys: `name` (default: the type), `size` (default `1024`),
`seed`, the per-set colour/layout options from [3d-guide.md](3d-guide.md#textures-gamekit3dtextures)
(`colors`, `cells`, `rows`, `cols`, `brick`, `mortar`, `boards`, `wood`, `panels`,
`color`, `tiles`, `grout`, `stone`, `moss`, `moss2`, `threads`, `glow`, `glow_w`),
and the shared normal/height options `flip_green` (DirectX normals) and `strength`.
Writes `textures/<name>/<name>_{albedo,normal,roughness,ao,height[,metallic]}.png` and
`_tiled_preview.png`.

## `skybox` entries

| Key | Default | Meaning |
|---|---|---|
| `preset` | `"day"` | one of `day, sunset, night, candy, dusk, horror, night_city, neon, cozy` |
| `name` | `sky_<preset>` | output folder / file prefix |
| `equirect` | `2048` | equirect width in px (2:1); `0` or `false` skips the panorama |
| `cube` | off | face size in px (e.g. `1024`) to also write six cube faces `px nx py ny pz nz` |
| overrides | - | `zenith, horizon, ground, sun, sun_dir, clouds, cloud_color, night, glow, glow_amount, seed` |

Writes `skybox/<name>/<name>_equirect.png` and `<name>_<face>.png`.

## `characters` entries (v2.2)

Rigged, animated humanoids (see [characters.md](characters.md)). Each entry writes
`characters/<name>.glb` (skinned, with `idle`, `walk`, `run` animations),
`characters/obj/<name>.obj` (static A-pose) and, with `sheet`, a sprite sheet.

| Key | Default | Meaning |
|---|---|---|
| `name` | archetype | output name (also usable as `art` `model`) |
| `archetype` | `adventurer` | `villager, adventurer, knight, mage, ranger, rogue, soldier, athlete` |
| `body` | `masc` | `masc` or `fem` proportions |
| `build` | `average` | body build (see `characters.BUILDS`) |
| `style` | `realistic` | proportions: `realistic` (7.5 heads), `heroic` (8), `stylized` (6), `chibi` (3.5) |
| `height` | `1.75` | metres |
| `skin`, `hair_color`, `eye_color` | archetype defaults | skin tone name (`porcelain … deep`) or hex; hair/eye hex |
| `hair`, `beard` | `short`, `none` | `short, long, ponytail, bun, buzz, bald, curly`; `none, stubble, short, full` |
| `helmet`, `cape`, `hood` | archetype | booleans for the outfit pieces |
| `held` | - | a catalog prop in the right hand (`rpg_sword`, `staff`, `bow` …) |
| `colors` | - | outfit colour overrides `{"cloth": "#...", "cloth2": "#...", "leather": "#...", "metal": "#...", "accent": "#..."}` |
| `quality` | spec `quality` | `draft` (fast, ~25k tris), `standard`, `high` (finer face and hands); `ultra` is built as `high` |
| `anims` | `["idle","walk","run"]` | animation clips to include |
| `sheet` | - | `{"anim": "walk", "frames": 8, "directions": 1, "size": 128}` writes `<name>_<anim>_sheet.png` |
| `seed` | 1 | variation seed |

## `art` entries

| Key | Default | Meaning |
|---|---|---|
| `name` | `<model/prop>_<preset>` (`items`: `scene_<preset>`) | output file `art/<name>.png` |
| `model` | - | a model name built in this run, or a catalog prop name (then it is built on the fly) |
| `prop` | - | catalog prop built for this shot (`at`, `rotate`, `scale`, prop kwargs allowed) |
| `items` | - | build a one-off scene from a list of model entries (same syntax as `models`) |
| `preset` | `art_preset` | cinematic preset or alias ([cinematic.md](cinematic.md)) |
| `width`, `height` | `1280`, `720` | output size in px |
| `at`, `rotate`, `scale` | - | transform for `items` / `prop` / catalog-prop `model` shots |
| `quality` | spec `quality` | `draft`, `standard`, `high`, `ultra` ([quality levels](cinematic.md#quality-levels-v22)) |
| `clip` | - | render an animated WebP/GIF instead of a still: `{"move": "orbit|dolly|crane|push_in|reveal|timelapse", "frames": 36, "fps": 18, "width", "height", "degrees", "start", "end", "format": "webp|gif", "quality"}` |
| overrides | - | any [cinematic override](cinematic.md#per-shot-overrides): `yaw, pitch, fov, margin, exposure, contrast, saturation, vignette, grain, chroma, letterbox, bloom, floor, shadows, dof, focus, ss, seed, shadow_res, fx`, effects `rays, flare, streaks, mist, ao, look, look_strength`, sun `time_of_day, sun_az, sun_el, clouds, soft_shadows` |

Exactly one of `model`, `prop` or `items` is required. If `model` names a model built in
this run, its already-placed geometry is rendered as is (shot-level `at/rotate/scale` are
ignored in that case - use `prop` or `items` to restage).

## `quality` (top level, v2.2)

`"quality": "draft" | "standard" | "high" | "ultra"` (default `standard`) sets the default
for every art entry and character. `make_3d.py --quality` overrides it for one run.

## `unity` block

```json
"unity": { "pixels_per_unit": 100, "glb": false, "ground_texture": "grass", "sky": "sky_sunset" }
```

`pixels_per_unit` (100) for imported sprites; `glb` (false) also writes
`Models/glTF/<name>.glb`; `ground_texture` and `sky` pick the demo-scene ground texture and
skybox by name (default: the first texture / first skybox). An empty object `{}` is
enough to write the folder. The kit title comes from the top-level `"title"`; a `"title"`
key inside `"unity"` is ignored. v2.2: `playable` (a character name or `true`) adds
walkable flipbook frames for that character and **Tools > GameKit > Create Playable Demo**;
`animated` (`true` or a list of character names) adds frames for more characters;
`anim_cell` (0.036) sets their detail. Full details: [unity-guide.md](unity-guide.md).

## Output folder

```
out/cozy/
  models/<name>.glb                 (format includes "glb")
  models/obj/<name>.obj + .mtl      (format includes "obj")
  models/lod/<name>_LOD1.obj + .mtl, ..._LOD2...   (lod true)
  sprites/<name>.png | <name>_sheet.png
  textures/<name>/<name>_{albedo,normal,roughness,ao,height[,metallic]}.png, _tiled_preview.png
  skybox/<name>/<name>_equirect.png  (+ <name>_px.png ... when cube is set)
  art/<name>.png
  unity/GameKit/...                 (unity block)
  manifest.json
  _preview.png
```

`manifest.json`: `generator`, `title`, `genre`, `palette`, `models` (each: `name, prop,
genre, category, triangles, triangles_raw, materials, budget, budget_tris, collider,
spin, size_m, bounds_min, bounds_max, lods [{file, ratio, triangles}], files`), `sprites`,
`textures`, `skyboxes`, `art`, `unity`, `stats` (`models, triangles, triangles_raw, lods,
art, sprites, textures, skyboxes, seconds`).

## Command line

```bash
python3 scripts/make_3d.py my_spec.json                 # full build
python3 scripts/make_3d.py my_spec.json --out out/x     # override output folder
python3 scripts/make_3d.py --list                       # all 161 props by genre
python3 scripts/make_3d.py --list horror                # one genre's props
python3 scripts/make_3d.py --presets                    # 14 cinematic presets + aliases
python3 scripts/make_3d.py my_spec.json --only cottage,well --no-art --no-preview
python3 scripts/make_3d.py my_spec.json --no-unity      # skip GameKit even if spec asks
```

| Flag | Effect |
|---|---|
| `--out DIR` | output folder (overrides spec `out`) |
| `--list [GENRE]` | print props (category, budget, description) and exit |
| `--presets` | print the cinematic presets and aliases and exit |
| `--only A,B` | build only the named models. Sprite entries need their model built, so pair `--only` with `--no-art` or keep sprite models in the list; art still renders unless `--no-art` |
| `--no-art` | skip art rendering (biggest time saver) |
| `--no-preview` | skip `_preview.png` / contact-sheet rendering |
| `--no-unity` | skip `unity/GameKit/` |

On Windows use `python` instead of `python3` if that is how Python is installed.
