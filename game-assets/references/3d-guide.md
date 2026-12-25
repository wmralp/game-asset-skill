# 3D assets (gamekit3d 2.0)

Low-poly, palette-coloured game assets built entirely in Python (numpy + Pillow, no GPU, no
Blender): **160 ready-made props in 9 genres**, custom models composed from primitives,
optimized `.glb` / `.obj` export with automatic LODs, 16 seamless PBR texture sets, 9
procedural skyboxes, sprite renders, **cinematic key art** and a **drop-in Unity `GameKit`
folder**.

Use this guide for the library/API. For everything else:

| Topic | Read |
|---|---|
| Which genre, which props, which look | [genres/](genres/README.md) and [prop-catalog.md](prop-catalog.md) |
| Lighting, composition, key art | [cinematic.md](cinematic.md) |
| LODs, budgets, draw calls, textures | [optimization.md](optimization.md) |
| Unity drop-in folder | [unity-guide.md](unity-guide.md) |
| Full workflow from brief to delivery | [design-process.md](design-process.md) |
| JSON spec keys | [spec-format.md](spec-format.md) (3D section) |
| Other engines (Godot, Unreal, Blender, three.js) | [engine-export.md](engine-export.md) (3D section) |

![Prop catalog overview](../../docs/prop-catalog-overview.png)

## Conventions (keep them for every model)

- **Y up, 1 unit = 1 metre**, pivot at the **centre of the base** (y = 0), **front = +Z**.
  Godot, Unreal, Blender and three.js read glTF this way; Unity converts it on import.
- **Outward CCW triangles**, flat normals by default (crisp low-poly look). Use
  `shading: "smooth"` only for organic rounded shapes (spheres, coins, crystals); most
  props look best flat.
- **Scale reference:** character 1.6-1.8 m, door 2 m, crate 1 m, coin 0.7 m, fence 0.8-1 m,
  lantern post 2.5 m, cottage 4 x 4 x 3 m, tree 2-3 m.
- **Budget classes** (`catalog.BUDGETS`): `tiny` 600, `small` 1200, `medium` 3000,
  `large` 5600, `hero` 9000 triangles. Every catalog prop has a class; `check_assets.py`
  warns when an instance exceeds its budget. Details in [optimization.md](optimization.md).
- **Materials:** one per named colour part (`mode: "materials"`, default) or one material +
  a palette texture (`mode: "palette"`) for one draw call per prop. Roughness: wood/stone
  0.8-0.95, painted 0.4-0.6, metal 0.3-0.5, gems 0.1-0.2. `metallic` 1 only for bare metal
  (0.5-0.9 for worn metal).
- **FX are real materials:** emissive parts carry `emissive`, `emissive_strength` (2-4);
  flames, halos, beams, runes and portals use unlit, transparent, double-sided materials
  (`k.fx`) so they glow in the cinematic renderer and become additive FX materials in
  Unity. In GLB they are unlit + alpha-blended (glTF has no additive mode), so plain
  glTF viewers show them as soft translucent glow - see [engine-export.md](engine-export.md).
- **Same palette as the 2D UI** so the 3D world and the HUD match. Palettes live in
  [palettes.json](palettes.json): 16 in total - `candy, pastel, neon, forest, retro8,
  ocean, cozy, fps, rpg, moba, br, horror, survival, puzzle, rhythm, party`.

## Colour keys

Colours are accepted as hex (`"#FFAA00"`) or as palette keys. Resolution order in
`gamekit3d.props._c(color, palette)`:

1. the palette's `colors` and `ui` keys (e.g. `red`, `teal`, `primary`, `wood` on `cozy`);
2. the **semantic 3D table** (45 natural colours that work with any palette):
   `wood, wood_dark, bark, leaf, leaf_dark, grass, dirt, soil, moss, stone, stone_dark,
   stone_light, metal, steel, iron, gold, glow, ember, arcane, water, ice, sand, cream,
   canvas, leather, parchment, rust, bone, blood, hazard, olive, concrete, gunmetal,
   neon_pink, neon_cyan, neon_purple, glass, rope, wax, terracotta, navy, rust_dark, dark,
   void, smoke`;
3. when no palette is passed (raw library calls), the 2D colour names fall back to `candy`.

`"white"` and `"black"` are **not** keys - use `cream`, `stone_light`, `glass`, `dark`,
`void` or a hex value. Check a name with `Palette("cozy")["teal"]` or just try
`build_model` - unknown colour keys raise `KeyError`.

## Primitives (`gamekit3d.mesh`)

All return a `Mesh` with no material (wrap with `_m(mesh, mat_name, color)` or use `Kit`).

| Function | Geometry | Position / axis |
|---|---|---|
| `box(w=1, h=1, d=1, bevel=0)` | chamfered box | base at y = 0, centred in X/Z |
| `cylinder(radius=0.5, height=1.0, segments=16, bevel=0)` | capped cylinder | base at y = 0, axis +Y |
| `cone(radius=0.5, height=1.0, segments=12)` | cone | base at y = 0, tip +Y |
| `lathe(profile, segments=16, phase=0)` | revolve `[(radius, y), ...]` | as given by the profile (barrels, pots, pawns, gems) |
| `extrude(outline, depth=0.2, bevel=0)` | 2D outline extruded | along Z, centred on z = 0, front cap +Z; outline CCW |
| `icosphere(radius=0.5, subdiv=1)` | faceted sphere | centred at origin |
| `uv_sphere(radius=0.5, segments=12, rings=8)` | smooth sphere | base at y = 0 (centred in X/Z) |
| `capsule(radius=0.3, height=1.0, segments=12, cap_rings=3)` | pill: cylinder of `height` + two hemispherical caps | base at y = 0, axis +Y, total height = `height` + 2 × `radius` |
| `torus(R=0.5, r=0.15, seg_major=16, seg_minor=8)` | ring | centred at origin, hole along Y |
| `tube(path, radius=0.1, segments=8, caps=True)` | swept pipe along 3D points | path as given |
| `catmull(points, samples=6, closed=False)` | smooth path helper for `tube` | - |
| `wedge(w=1, h=1, d=1)` | right wedge (ramp) | centred in X/Z, base at y = 0, rises from −X to +X |
| `stairs(width=1.2, height=1.0, depth=1.4, steps=5)` | staircase | centred in X/Z, base at y = 0, rises toward +Z |
| `plane(w=1, d=1)` | flat quad | faces +Y, centred |
| `disc(radius=0.5, segments=24)` | flat n-gon | faces +Y, centred |
| `quad(p0, p1, p2, p3)` | single quad from 4 points | CCW = front |
| `merge(*meshes, name="mesh")` | combine meshes, keeping materials | - |
| `place(mesh, at=(0,0,0), rot=None, scale=None)` | copy placed scale -> rotate -> translate | - |
| `jitter(mesh, amount=0.05, seed=1, keep_floor=True)` | organic wobble | keeps the base on the floor |

Outline helpers for `extrude` (all closed, CCW, centred on (0, 0) except `leaf_outline`):
`star_outline(r=0.5, points=5, inner=0.45)`, `heart_outline(r=0.5, n=40)`,
`circle_outline(r=0.5, n=24)`, `gear_outline(r=0.5, teeth=10, inner=0.74)`,
`rounded_rect_outline(w=1.0, h=1.0, r=0.12, n=4)`, `ngon_outline(r=0.5, n=6, rot=0.0)`,
`leaf_outline(length=1.0, width=0.4, n=10)` (along +Y from the origin).

`Mesh` methods: `translate(x, y, z)`, `scale(sx, sy=None, sz=None)` (scalar or per-axis),
`rotate(axis="y", degrees=0)` (`"x" | "y" | "z"`), `mirror(axis="x")`, `flip()`,
`transform(matrix)`, `weld(eps=1e-5)`, `drop_degenerate()`, `decimate(ratio=0.5,
min_tris=12)`, `to_floor()`, `bounds()`, `triangle_count()`, `copy()`, `set_material(i)`.
Attributes: `.v` (vertices), `.f` (triangles), `.fm` (material per face), `.uv`,
`.materials`, `.name`.

`Material(name, color, roughness=0.8, metallic=0.0, emissive=None, emissive_strength=1.0,
alpha=1.0, unlit=False, double_sided=False, texture=None)`.

## Kit builder (`gamekit3d.props.Kit`)

The genre prop libraries are written with `Kit` - a parts list that turns into one merged,
material-named mesh. Use it for custom props and variations:

```python
import sys; sys.path.insert(0, "<skill_dir>/scripts")
from gamekit import Palette
from gamekit3d import mesh as M
from gamekit3d.props import Kit, add_flame

pal = Palette("cozy")
k = Kit(pal)
k.box("wall", "cream", 1.4, 1.1, 1.2, at=(0, 0.15, 0), bevel=0.03)      # base at y = 0.15
k.cyl("post", "wood_dark", 0.07, 1.3, at=(0.55, 0, 0.55), seg=8)
k.sphere("canopy", "leaf", 0.32, at=(-0.2, 1.55, 0), subdiv=1, scale=(1, 0.7, 1))
k.prism("sign", "gold", M.star_outline(0.16), 0.04, at=(0, 1.25, 0.62))
add_flame(k, at=(0.55, 1.32, 0.55), height=0.22, width=0.08)
mesh = k.merge("tiny_shop")
```

`Kit(palette=None)` methods (every method returns `k`, chainable; `_place` order is scale ->
rotate -> translate):

| Method | Notes |
|---|---|
| `col(key)` / `shade(key, k)` | resolved hex colour / darker (`k>0`) or lighter (`k<0`) shade |
| `box(mat, color, w, h, d, at, rot=None, bevel=0.0, center=False, **mkw)` | base at `at`; `center=True` centres it on `at` before rotating |
| `cyl(mat, color, r, h, at, rot=None, seg=12, bevel=0.0, center=False, **mkw)` | base at `at`, axis +Y |
| `cone(mat, color, r, h, at, rot=None, seg=10, center=False, **mkw)` | base at `at`, tip +Y |
| `rod(mat, color, r, length, at, axis="y", seg=8, bevel=0.0, rot=None, **mkw)` | centred rod along `"x" | "y" | "z"`, midpoint at `at` |
| `sphere(mat, color, r, at, subdiv=1, scale=None, rot=None, **mkw)` | icosphere centred on `at` |
| `ball(mat, color, r, at, seg=12, rings=8, scale=None, **mkw)` | smooth uv sphere, base at `at` |
| `lathe(mat, color, profile, at, rot=None, seg=12, phase=0.0, scale=None, **mkw)` | revolve profile |
| `prism(mat, color, outline, depth, at, rot=None, bevel=0.0, scale=None, **mkw)` | extruded outline |
| `tube(mat, color, path, r=0.05, seg=6, smooth=0, caps=True, at, **mkw)` | swept pipe (`smooth>0` runs `catmull`) |
| `torus(mat, color, R, r, at, rot=None, seg_major=14, seg_minor=6, scale=None, **mkw)` | ring |
| `wedge(mat, color, w, h, d, at, rot=None, **mkw)` / `quad(mat, color, pts, **mkw)` / `stairs(...)` | wedge / flat quad / stairs |
| `add(mesh, mat, color, at, rot=None, scale=None, **mkw)` | raw primitive with a material |
| `fx(mesh, mat, color, at, rot=None, scale=None, alpha=0.5, strength=3.0)` | additive FX part |
| `raw(mesh)` | append an already-materialed mesh |
| `merge(name)` | final `Mesh` |

`**mkw` are `Material` keyword arguments: `roughness`, `metallic`, `emissive` (hex/RGB, e.g.
`emissive=k.col("glow")`), `emissive_strength`, `alpha`, `unlit`, `double_sided`.

`rot` is `("x", degrees)`, `("y", deg)`, `("z", deg)` or a list of such pairs applied in order.

Shared FX helpers (`gamekit3d.props`):

- `add_flame(k, at, height=0.5, width=0.17, lean=0.0, outer="ember", mid="glow",
  core="cream", strength=2.6, seg=7)` - stylised 3-lobe emissive flame (solid geometry, reads
  the same in every engine and blooms in cinematic renders).
- `add_halo(k, at, radius=0.5, color="glow", alpha=0.32, vertical=True, strength=2.2)` -
  texture-free additive glow built from 3 concentric octagonal cards (crossed when
  `vertical=True`).
- `k.fx(...)` with a `disc` or `quad` for portals, rune circles, beams and pads.

## Props (160 in 9 genres)

`gamekit3d.catalog`:

```python
from gamekit3d import catalog as C
C.GENRES            # {genre: {title, palette, preset, sky, camera, tagline, focus}}
C.CATALOG           # {name: {name, fn, genre, category, collider, spin, budget, budget_tris, tags, desc}}
C.PROPS             # {name: callable}  (classic PROPS + all catalog props)
C.genre_defaults(g) # presentation defaults for a genre
C.names(genre=None) # list prop names
```

| Genre | Props | Default palette | Default preset | Skybox | Playbook |
|---|---|---|---|---|---|
| `cozy` | 20 | `cozy` | `golden_hour` | `sunset` | [genres/cozy.md](genres/cozy.md) |
| `fps` | 19 | `fps` | `noon_tactical` | `day` | [genres/fps.md](genres/fps.md) |
| `rpg` | 21 | `rpg` | `epic` | `dusk` | [genres/rpg.md](genres/rpg.md) |
| `moba` | 17 | `moba` | `moba_arena` | `day` | [genres/moba.md](genres/moba.md) |
| `horror` | 18 | `horror` | `horror` | `night` | [genres/horror.md](genres/horror.md) |
| `puzzle` | 18 | `puzzle` | `puzzle_clean` | `day` | [genres/puzzle.md](genres/puzzle.md) |
| `rhythm` | 17 | `rhythm` | `neon` | `night_city` | [genres/rhythm.md](genres/rhythm.md) |
| `party` | 16 | `party` | `party_bright` | `day` | [genres/party.md](genres/party.md) |
| `classic` | 14 | `candy` | `studio` | `day` | [genres/classic.md](genres/classic.md) |

The full table with every prop's category, budget, collider, tags and description is in
[prop-catalog.md](prop-catalog.md); `python scripts/make_3d.py --list [genre]` prints it
from the code. Props accept `palette=` plus keyword arguments for colours and proportions
(`cottage(wall, roof, wood, stone, glow)`, `moba_tower(team="blue"|"red")`,
`gravestone(variant="round"|"cross"|"obelisk")`, `pipe_tile(shape="straight"|"corner"|
"tee")`, `tetromino(shape="I"|"O"|"T"|"S"|"Z"|"J"|"L")`, `loot_crate_br(rarity=...)`, ...).
The classic 14 (`block, gem, coin, star, heart, crate, barrel, rock, pine_tree, round_tree,
mushroom, platform, fence, chest`) are also exported from `gamekit3d.props.PROPS`.

## Python API examples

```python
import sys; sys.path.insert(0, "<skill_dir>/scripts")
from gamekit import Palette
from gamekit3d import catalog as C, export3d as X, render as R, textures as T, cinematic, unity

pal = Palette("cozy")
cottage = C.PROPS["cottage"](palette=pal)              # one library prop
X.write_glb(cottage, "out/cottage.glb")                # optimized GLB (flat, materials mode)
X.write_obj(cottage, "out/obj/cottage.obj")            # + cottage.mtl
lods = X.make_lods(cottage)                            # [(0.5, Mesh), (0.22, Mesh)]
R.render(cottage, 512).save("out/cottage_preview.png") # always look at it
cinematic.key_art(cottage, "out/cottage_art.png", 1280, 720, "golden_hour")
```

- `export3d.clean_mesh(mesh, weld=True)` - drop degenerate triangles, weld duplicate
  vertices, drop unused materials (triangle count and look unchanged).
- `export3d.make_lods(mesh, ratios=(0.5, 0.22), min_tris=180, min_lod_tris=48)` - LOD1 /
  LOD2 by vertex clustering; empty for tiny meshes or when decimation cannot beat the
  previous level. Exported as `models/lod/<name>_LOD1.obj` and `_LOD2.obj`.
- `export3d.write_glb(mesh, path, shading="flat", mode="materials", name=None,
  extras=None)` - glTF 2.0 binary: vertex-deduplicated, 16-bit indices when possible, PBR
  factors, `KHR_materials_emissive_strength` for HDR emission, alpha BLEND, doubleSided,
  `KHR_materials_unlit` for FX; `mode="palette"` writes one material + palette PNG (UVs
  point into colour cells) = one draw call per prop.
- `export3d.write_obj(mesh, path, shading="flat", extras=None)` - OBJ + MTL (`Kd`, `Ks`,
  `Ns`, `Ke`, `Pm`, `Pr`, `d`, `Tr`, `illum`, plus `# gamekit:` FX tags).
- `export3d.read_glb_summary(path)` - header/chunk/accessor/bounds/extension summary used
  by `check_assets.py`.

## Rendering to sprites (isometric / icons / 8-direction)

- `R.render(mesh, size=512, yaw=35, pitch=22, fov=28, ortho=False, ss=2,
  outline="#000000", outline_px=None, shadow=True, light=(-0.5, 0.85, 0.55), bg=None,
  toon=False, margin=0.12, fx=True)` - transparent RGBA unless `bg` is given; the outline
  and soft shadow are on by default for game sprites/icons.
- `R.iso_sprite(mesh, size=256, direction=0, **kw)` - true isometric (yaw 45°, pitch 30°,
  orthographic). Keep size and camera identical across a tile set so pieces line up.
- `R.turntable(mesh, frames=8, size=256, **kw)` - 8 directions in one call; pack with
  `gamekit.export.grid_sheet` (the spec builder does this automatically).
- Inventory icons: render 256-512 px with the outline on, then use them like 2D icons.
- Pickup sprites are rendered at the anchor; the spec's `outline`, `shadow`, `toon`,
  `yaw`, `pitch` keys pass through.

## Textures (`gamekit3d.textures`)

16 tileable PBR sets, each `fn(size=512, seed=..., **colours)` returning a dict
`{albedo, normal, roughness, ao, height}` (`metal_plate` and `rust` add `metallic`):

| Set | Look / use for | Main options |
|---|---|---|
| `grass` | lawn, fields, islands | `colors` 4 greens |
| `sand` | beaches, desert, arena sand | `colors` |
| `dirt` | paths, farm soil, jungle floor | `colors` |
| `cobblestone` | village streets, RPG plazas | `cells`, `stone`, `mortar` |
| `bricks` | walls, chimneys, dungeon | `rows`, `cols`, `brick`, `mortar`, `mortar_w` |
| `planks` | floors, decks, crates, barns | `boards`, `wood` |
| `metal_plate` | sci-fi walls/floors, FPS bunkers | `panels`, `color` (+ metallic mask) |
| `floor_tiles` | puzzle rooms, kitchens, party halls | `tiles`, `colors`, `grout` |
| `roof_tiles` | terracotta roofs (cozy/RPG) | `rows`, `cols`, `colors` |
| `bark` | tree trunks, rustic posts | `colors` |
| `moss_stone` | ruins, graveyards, MOBA bases, wells | `cells`, `stone`, `moss`, `moss2` |
| `concrete` | bunkers, FPS floors, modern walls | `color`, `panels` |
| `rust` | wrecked metal, horror/FPS accents | `colors` (+ metallic mask: rust is non-metal) |
| `fabric` | awnings, sofas, banners, tents | `color`, `threads` |
| `hex_floor` | neon/rhythm floors, sci-fi pads | `cols` (even to tile), `colors`, `grout`, `glow`, `glow_w` |
| `asphalt` | roads, FPS compounds | `color` |

- Normal maps are **OpenGL (+Y)**: Godot, Blender, Unity default, glTF. For Unreal /
  DirectX pass `flip_green=True` (or flip the green channel in the importer).
- Albedo is sRGB; roughness, ao, height, metallic are linear.
- `T.save_set(maps, out_dir, name)` writes `<name>_<map>.png`; `T.tile_preview(img, n=2)`
  repeats a texture to check seams (also written as `_tiled_preview.png` by the spec
  builder); `check_assets.py` flags non-tiling edges automatically.
- Where to use textures: ground planes, large surfaces, backdrops. Low-poly props keep
  flat palette colours; combine `ground_texture` / `sky` in the Unity demo scene.

## Skyboxes (`gamekit3d.textures`)

`T.skybox_equirect(width=2048, **kw)` -> 2:1 panorama (Godot `PanoramaSkyMaterial`, Unity
`Skybox/Panoramic`, three.js `EquirectangularReflectionMapping`).
`T.skybox_cube(size=1024, **kw)` -> `{px, nx, py, ny, pz, nz}` faces (Unity Skybox/6 Sided:
Right=px, Left=nx, Up=py, Down=ny, Front=pz, Back=nz).

`T.SKY_PRESETS` (9): `day` (default blue sky, soft clouds), `sunset` (violet zenith, warm
orange horizon, low sun), `night` (deep blue, moon, stars), `candy` (purple-pink toy sky),
`dusk` (indigo sky, coral horizon), `horror` (near-black teal night, cold moon),
`night_city` (violet city glow with magenta horizon glow), `neon` (black-violet sky with
cyan horizon glow), `cozy` (soft blue-to-peach morning). Override any preset key in the
skybox entry: `zenith`, `horizon`, `ground`, `sun`, `sun_dir`, `clouds`, `cloud_color`,
`night`, `glow`, `glow_amount`, plus `seed`.

## JSON spec (`scripts/make_3d.py`)

```json
{
  "genre": "cozy", "title": "Cozy Village", "out": "out/cozy",
  "format": ["glb", "obj"], "mode": "materials", "shading": "flat", "lod": true,
  "models": [
    {"prop": "cottage"},
    {"prop": "well", "at": [3.9, 0, 1.7], "rotate": 22},
    {"prop": "scene", "name": "farm_corner", "items": [
      {"prop": "garden_plot", "at": [0, 0, 0]},
      {"prop": "scarecrow", "at": [0.2, 0, 1.0], "rotate": ["y", -10]}]}
  ],
  "sprites": [{"model": "cottage", "directions": 4, "size": 160, "name": "cottage_4dir"},
              {"model": "campfire", "iso": true, "size": 192}],
  "textures": [{"type": "grass", "size": 1024, "seed": 1}],
  "skybox": [{"preset": "sunset", "name": "sky_sunset", "equirect": 1024}],
  "art": [{"name": "cozy_village", "preset": "golden_hour", "width": 1280, "height": 720,
           "items": [{"prop": "cottage"}, {"prop": "well", "at": [3.9, 0, 1.7]}]}],
  "unity": {"pixels_per_unit": 100, "glb": false, "ground_texture": "grass", "sky": "sky_sunset"}
}
```

```bash
python3 scripts/make_3d.py examples/genres/cozy.json        # full starter kit
python3 scripts/make_3d.py --list                           # all 160 props by genre
python3 scripts/make_3d.py --presets                        # 14 cinematic presets + aliases
python3 scripts/make_3d.py spec.json --only cottage,well --no-art --no-preview
```

`"genre": "cozy"` sets the default palette (`cozy`), art preset (`golden_hour`) and skips
nothing else - everything can be overridden. Every key is documented in
[spec-format.md](spec-format.md). Each run writes `manifest.json` (models with triangle
counts, budgets, colliders, bounds, LODs; sprites; textures; skyboxes; art; Unity path;
stats) and `_preview.png` (contact sheet on dark + light backgrounds).

Starter specs shipped in `examples/`: `genres/{cozy,fps,rpg,moba,horror,puzzle,rhythm,
party}.json` (complete kits with art + Unity), `showcase.json` (hero cozy village, 27
models, 3 large key-art frames), `world3d.json` (classic kit, legacy-compatible).

## Engine import (summary)

- **Unity (recommended):** add `"unity": {...}` to the spec -> `unity/GameKit/` folder
  dropped into `Assets/`; the editor script sets import settings, builds pipeline-correct
  materials (Built-in / URP / HDRP), prefabs with LODGroups, colliders, lights, pickup
  scripts and a demo scene (*Tools > GameKit*). Full guide: [unity-guide.md](unity-guide.md).
- **Godot 4:** drop `.glb` into the project - it imports as a scene with materials; LODs
  are separate OBJ files (build an importer script or add `-lod` via Godot's automatic
  mesh LODs); normal maps are already OpenGL. Textures: albedo sRGB, masks linear.
- **Unreal 5:** import `.glb` (Interchange) or `.obj`; flip green in normal maps
  (`flip_green=True` when generating); 1 m = 1 uu x 100.
- **Blender:** File > Import > glTF 2.0 for editing and FBX export.
- **three.js / Babylon / PlayCanvas:** load `.glb` with GLTFLoader / SceneLoader; KHR
  emissive strength + unlit are standard extensions.
- **Roblox:** import `.obj` (or `.fbx` via Blender) with the 3D Importer; scale to studs.
- More details and the 2D export guide: [engine-export.md](engine-export.md).

## Originality

Generic genre vocabulary only - no characters, logos, weapons, vehicles, buildings or
signature items copied from existing games or brands. Do not name props after games or
brands; if a user asks for a copy, offer an original design in the same genre instead.
