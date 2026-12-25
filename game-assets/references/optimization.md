# Optimization guide (3D)

Low-poly is the starting point, not the finish line. This guide covers how `gamekit3d`
keeps models light, how to choose budgets, LODs, materials and texture sizes, and what
`scripts/check_assets.py` verifies. The library already does the mechanical work
(clean-up, vertex dedupe, material sharing, 16-bit indices, LOD meshes, compressed Unity
import); your job is to pick the right settings for the target platform and to spend
triangles where the camera looks.

## 1. Triangle budgets

| Class | Triangles | Examples |
|---|---|---|
| `tiny` | 600 | pickups, small decor, simple props, single blocks, small tools |
| `small` | 1200 | furniture, weapons, torches, crates, small structures |
| `medium` | 3000 | houses, towers, devices, hero weapons, mechanisms |
| `large` | 5600 | town buildings, fountains, stage trusses, booths, dead trees |
| `hero` | 9000 | reserved for future signature pieces / custom centrepieces |

Every catalog prop has a class in `catalog.CATALOG[name]["budget"]` with the limit in
`budget_tris`; `make_3d.py` copies both into `manifest.json`. `check_assets.py` reports a
**WARN** when an instance uses more than its class limit. Custom `Kit` props and `scene`
merges have no class and are not budget-checked - use the class table as a guideline.

**Measured kit totals** (the shipped starter kits, `examples/genres/*.json`):

| Kit | Models | Base triangles | LOD1 total | LOD2 total | Notes |
|---|---|---|---|---|---|
| `cozy` | 20 | 14,850 | 5,995 | 2,628 | all 20 get LOD1, 19 get LOD2 |
| `fps` | 19 | 12,116 | 5,192 | 2,332 | weapons 268-792, drone 1,736 |
| `rpg` | 23 | 23,674 | 9,457 | 4,567 | market_stall 2,924, fountain 2,848 |
| `moba` | 21 | 24,028 | 10,545 | 4,482 | team variants are separate models |
| `horror` | 20 | 28,730 | 10,790 | 4,829 | dead_tree 3,442 (large) |
| `puzzle` | 28 | 29,888 | 13,395 | 5,752 | state variants share geometry cost |
| `rhythm` | 18 | 39,738 | 15,919 | 7,294 | stage/cake are dense hero props |
| `party` | 18 | 38,260 | 13,931 | 6,291 | meeting_table 5,360, photo_booth 4,268 |
| `showcase` | 27 | 16,738 | 6,805 (25/27) | 2,906 (23/27) | cozy village hero set |

A full genre starter kit (18-28 models with GLB + OBJ + LODs, 3 sprites, 3-5 texture
sets, 1 skybox, 3 art frames, Unity folder) builds in ~60-90 s on a laptop CPU and writes
285-417 files. The whole output folder is 24-40 MB; without `unity/` (which repeats the
models and textures for Unity) it is 15-23 MB, of which a single 1024 px texture set is
~3-6 MB - use 512 px sets on mobile.

**Planning rule of thumb:** a visible scene frame should stay under ~50-80k rendered
triangles on mobile and ~150-300k on desktop. Use LOD1/LOD2 for anything beyond a few
metres, and let Unity's LODGroup swap for you.

## 2. Where triangles come from (polygon diet)

- **Bevels** (`box(..., bevel=)`, `prism(..., bevel=)`) multiply faces fast. 0.02-0.05 m
  bevels on big shapes read well; on tiny parts use none or 0.01. In `Kit.box`, `bevel`
  is in metres; in `classic.block`, `bevel` is a fraction of size (default 0.12).
- **Segment counts**: `cyl` 8-12, `cone` 7-10, `sphere` subdiv 1 (80 tris; subdiv 2 =
  320), `ball` 10-12 segments / 6-8 rings, `torus` 12-16 major / 6-8 minor, `tube` 6-8.
  Raise only for hero silhouette curves (well rims, wheels, hoops).
- **`lathe` profiles**: each profile point adds a ring; 5-8 points are enough for barrels,
  pots, pawns and vases; 10-12 for bottles with necks.
- **Small details** (bolts, rivets, studs, pips, eyes): icospheres at subdiv 0-1, 6-8
  segment cylinders, or 5-point extrusions. If it is under 2 cm at game distance, model
  it once as a painted shape, not as 12 separate bolts.
- **Hidden faces** are rarely worth removing in low-poly (they are cheap and prevent
  holes in LODs); focus on the big counts: segment numbers, bevels, nested detail props.
- **Scenes** (`"prop": "scene"`) merge items into one mesh - great for shipping, but the
  scene's triangle count is the sum of its items; avoid duplicating dense props inside a
  scene when the engine could instance them.

## 3. Automatic optimization (on by default)

`make_3d.py` runs `export3d.clean_mesh` on every built model when `"optimize": true`
(default):

1. drops zero-area (degenerate) triangles;
2. welds duplicate vertices (within 1e-5 m) without changing the look;
3. removes unused material slots.

`export3d.write_glb` / `write_obj` then:

- split faces by material, drop unreferenced vertices, deduplicate identical
  vertices/normals/UVs (`_dedupe`), renormalise normals to unit length;
- use **16-bit indices** whenever a primitive has < 65,535 vertices (smaller files, faster
  upload), 32-bit only when required;
- write indices, normals and bounds compactly with `min`/`max` on POSITION (required by
  the glTF spec and used by engines for culling);
- keep shared material names project-wide: `unity._unique_materials` merges materials
  with the same name + same look, so 20 props that all use `wood` share one Unity
  material.

`check_assets.py` rejects: degenerate triangles, non-unit normals (>5 % of vertices),
duplicate-vertex bloat (>6 vertices per triangle + 400), missing manifest files, LODs that
are not lighter than the previous level, wrong stats, broken `.glb` chunks/accessors and
Unity materials that reference unknown slots.

## 4. LODs

Enable with `"lod": true` at top level or per model entry. `export3d.make_lods(mesh,
ratios=(0.5, 0.22), min_tris=180, min_lod_tris=48)` builds the chain:

- **Method:** vertex-cluster decimation - vertices are snapped to a grid, each cluster
  collapses to its centroid, collapsed triangles are dropped; material assignment, pivot
  and bounds are preserved. The `ratio` stored in the manifest is the *target* ratio, not
  the achieved one: real results are usually lighter (e.g. cozy `cottage` 1,320 ->
  338 -> 208; `bench` 672 -> 204 -> 120).
- **Skipped levels:** a model below 180 triangles gets no LODs at all (`block` 44,
  `gem` 32, `star` 76, `rock` 80, `pine_tree` 76, `platform` 60). Above that, a level is
  only written when it has at least 48 triangles and is at most 82 % of the previous
  level - that is why some props get only `LOD1` (`chest` 220 -> 112, `fence` 244 -> 122,
  `campfire` 354 -> 153) while `coin` 536 -> 252 -> 112 gets both.
- **Files:** `models/lod/<name>_LOD1.obj`, `..._LOD2.obj` (plus `.mtl`). In `manifest.json`
  each model lists `lods: [{file, ratio, triangles}, ...]`, and `stats.lods` counts them.
- **Unity:** the prefab root gets a `LODGroup` with children `LOD0`, `LOD1`, `LOD2`; screen
  thresholds are spread linearly from 55 % down to 4 % (`LOD0` 55 %, `LOD1` ~29.5 %,
  `LOD2` 4 % for a 3-level chain). Tune the `LODGroup` on the prefab variant if your
  camera is closer or further than usual.
- **Godot / Unreal / three.js:** import the LOD OBJs yourself or bake engine-side LODs from
  the base mesh; the OBJ LODs are drop-in replacements.

When to enable: hero/medium/large props and anything spawned in numbers (fences, bushes,
crates, towers, gravestones, pipes). Leave `lod` off for tiny pickups, for
`mode: "palette"` sets where the single draw call matters more, and for `--only` test
builds. `lod` adds ~30-40 % build time and doubles the model files - worth it for a real
kit.

## 5. Draw calls & materials

- **`mode: "materials"` (default):** one material per named part (e.g. `wall`, `roof`,
  `window_glass`, `flame_outer`). Materials are shared across models by name + look, so
  e.g. every `roof` uses one material. Typical props have 4-10 materials; 1-2 draw calls
  per material in engine. This is the right choice for PC/console, URP/HDRP, and whenever
  you want per-part flexibility.
- **`mode: "palette"`** (top-level spec key): collapses everything into ONE material plus
  a small horizontal palette PNG embedded in the GLB (`palette_texture()`: one 8 px
  colour cell per material); each face gets flat-shaded UVs into its colour cell. **One draw call per prop**, and you can recolour the whole set by editing one
  PNG. Use it for mobile, MOBA/puzzle piece spam, or very large prop counts. It is always
  flat-shaded and the single material is opaque, non-metal, no emission - so keep it off
  kits that rely on glass, glow or additive FX (palette mode is meant for solid-colour
  prop sets; OBJ export is unaffected).
- **FX materials** (`unlit`, `alpha < 1`) are always separate additive draw calls; they
  are what you see in flame/halo/portal parts. Keep them small: one glow per lamp, one
  halo per fire, one portal disc per gate.
- `check_assets.py` prints an **INFO** when a GLB has more than 8 primitives
  ("consider mode=palette") - not an error, just a hint for mobile targets.
- In Unity, identical material names + values are merged by the importer. Give custom Kit
  parts stable material names (`"wall"`, `"roof"`) instead of unique ones to benefit.

## 6. FX cost

- `add_flame` creates 3 nested cones (outer, mid, core), ~60-90 triangles per flame at
  `seg=7`, with 3 emissive materials. One to three flames per prop is plenty.
- `add_halo` creates 6 octagonal cards (3 concentric layers x 2 crossed cards) at 8
  segments = 48 triangles per halo. Set `vertical=False` for floors/decals where the
  camera is always above.
- Additive cards (`k.fx` with `disc`/`quad`) are cheap but cause **overdraw** in engine:
  keep alpha below ~0.6, avoid stacking large cards in front of the camera, and do not
  put additive FX on large ground planes (use a thin quad for rune circles/pads).
- Particle counts (dust/bokeh/confetti) only cost time in the cinematic renderer, not in
  exported files.

## 7. Textures

- **Sizes:** 512 for props/tiles on mobile, 1024 for ground/hero surfaces, 2048 for
  hero close-ups and PC. `check_assets.py` warns above 4096 px. Shipped kits use 512-1024
  to keep total size around 2-6 MB per texture set (5 maps each).
- **Maps:** `albedo` (sRGB), `normal` (OpenGL +Y), `roughness` (linear), `ao` (linear),
  `height` (linear); `metal_plate` and `rust` add `metallic` (linear). Unity's importer
  sets sRGB/linear flags and normal-map type automatically for anything under
  `GameKit/Textures/`.
- **Compression:** `.png` sources are lossless; let Unity compress (default) or run
  `oxipng`/`pngquant` for web builds. Keep `maxTextureSize` 2048 (Unity importer does
  this), 1024 for mobile.
- **Channels in Unity URP/HDRP:** the importer wires albedo -> Base Map, normal -> Normal
  Map, AO -> Occlusion Map. It does not pack metallic/smoothness into one mask; if you
  need that, pack `metallic` + `(1 - roughness)` in an image editor and edit
  `<name>_mat.mat`.
- **Skyboxes:** equirect 1024-2048 x 512-1024 is plenty (2:1); cube faces 512-1024 each.
  `skybox_equirect` is pure numpy noise - 1024 takes ~1-3 s, 2048 ~6-10 s. In Unity the
  skybox texture is imported with `maxTextureSize` 4096, no mipmaps.
- Font/UI textures belong to the 2D `gamekit` library, not here.

## 8. Unity import settings applied by the GameKit importer

`GameKitImporter.cs` configures every file under `GameKit/` automatically:

| Asset | Settings |
|---|---|
| Models (`Models/*.obj`) | metres (`globalScale` 1), normals imported, tangents calculated (MikkTSpace), no cameras/lights/animation, `generateSecondaryUV` (lightmap UVs), `optimizeMeshPolygons` + `optimizeMeshVertices`, `weldVertices`, `meshCompression` Medium, auto colliders off |
| `isReadable` | only when the kit has a `mesh` / `hull` collider (convex MeshColliders need readable meshes), and only for `Models/` (not LODs) |
| Textures | normal maps typed as Normal Map; `roughness/ao/height/metallic/mask/emission` linear; albedo sRGB; Repeat wrap; mipmaps on; aniso 4; max size 2048 |
| Sprites | Sprite type, `pixelsPerUnit` from the manifest, mipmaps off, Clamp; multi-frame sheets sliced (BottomCenter pivot) |
| Skybox | Default type, sRGB, Repeat U / Clamp V, no mipmaps, max size 4096, NPOT scale off |
| Materials | one per GameKit material: Built-in Standard / URP Lit / HDRP Lit, or unlit additive FX (`Legacy/Particles/Additive`, URP Unlit, HDRP Unlit), alpha-blended glass, HDR emission (`emissive * emissive_strength`) |
| Texture materials | `<name>_mat`: albedo + normal (+ AO) |
| Prefabs | root + `LOD0`/`LOD1`/`LOD2` in a `LODGroup`, collider, pickup trigger + `GameKitPickup`, child point light + `GameKitPulse` for light props |

## 9. Colliders

Colliders come from `catalog.CATALOG[name]["collider"]` and are listed per prop in
[prop-catalog.md](prop-catalog.md):

| Type | Used for | Unity component |
|---|---|---|
| `box` | crates, buildings, furniture, weapons, most structures | `BoxCollider` fitted to the renderer bounds |
| `cyl` / `capsule` | posts, trees, barrels, pots, towers, speakers | upright `CapsuleCollider` from the footprint radius and height |
| `hull` / `mesh` | rocks, pickups, crystal clusters, fountains, modular tiles | convex `MeshCollider` per base mesh part (slightly more CPU cost, better shape) |
| `none` | hanging signs, banners, FX, pinatas, decals | no collider |

Use `box`/`cyl` for anything that can be approximated and `hull` only where the shape
really matters for gameplay; `mesh` colliders make the importer mark models readable,
which costs a little memory. Pickups and `spin` props become trigger colliders with
`GameKitPickup`.

## 10. `check_assets.py` for 3D

```bash
python3 scripts/check_assets.py out/my_game            # full report
python3 scripts/check_assets.py out/my_game --quiet    # hide INFO, show WARN/ERROR
```

What it checks on a 3D output folder:

- **GLB:** header/chunks, accessor ranges, index bounds, POSITION min/max, NaN, undeclared
  extensions; degenerate triangles; non-unit normals; duplicate-vertex bloat; > 20,000
  triangles (WARN) or > 5,000 (INFO); size > 60 m or < 2 cm (unit mistakes); lowest point
  not on y = 0 (INFO, skipped for scenes); > 8 primitives (INFO, palette hint); total
  triangle/vertex/degenerate/extension summary.
- **PNG:** clipped art touching the edge in non-fullbleed images (WARN), empty images,
  un-bled transparent edges (INFO), odd sizes (INFO), files > 1.5 MB (INFO); texture maps
  under `textures/` with mismatched edges (seam WARN).
- **`manifest.json`:** duplicate model names, missing files for models/LODs/sprites/
  textures/skyboxes/art, triangle budget overruns (WARN), LOD order (ERROR if not lighter,
  WARN if < 8 triangles or ratios not decreasing), stats consistency, art rendered without
  a genre (INFO), optimized triangles exceeding raw count.
- **`gamekit_unity.json`:** unknown material kinds, FX not unlit, missing model/LOD/glb/
  sprite/skybox/script files, collider whitelist (`box, mesh, hull, cyl, capsule, none`),
  LOD ordering, unknown material references, demo ground texture/sky present in the kit,
  stats consistency.
- Exit code 1 on any ERROR; WARN and INFO do not fail the build.

Expected harmless INFO lines: "consider mode=palette" on 9+ material props, "> 5000
triangles" on large hero props, "lowest point at y=..." on hanging props (banners,
piñatas, disco balls, chandeliers - their pivot is the floor even though the mesh hangs).

## 11. Mobile / low-end checklist

1. One hero prop per screen; use `small`/`tiny` variants elsewhere.
2. Enable `"lod": true` for kits; in Unity tweak LODGroup thresholds if needed.
3. Use `"mode": "palette"` when material count is the bottleneck (many pieces on screen).
4. Textures 512 (props), 1024 (ground), skybox 1024 equirect; total kit textures < 5 MB.
5. Keep `emit`/FX cards small; 1-2 glow colours per screen.
6. Export `"glb": false` for Unity-only projects (smaller GameKit folder); keep GLB for
   Godot/Unreal/web.
7. Build at 1280 x 720 max for key art (or 960 x 540); avoid `ss: 3`.

## 12. Do / Don't

| Do | Don't |
|---|---|
| Spend triangles on the silhouette and the hero detail the camera sees | subdivide everything uniformly "to be safe" |
| Use the smallest segment count that still reads at game distance | give every cylinder 24 segments |
| Let `clean_mesh` + dedupe + material sharing do their job | hand-roll export paths that bypass them |
| Use semantic/palette material names repeatedly | give every part a unique material |
| Export LODs and wire the LODGroup | ship a single LOD for hero props that appear 20 times |
| Keep texture sets 512-1024 for kits | ship 4096 albedo on a pickup |
| Run `check_assets.py --quiet` before delivery | deliver with WARN/ERRORs unexplained |

See also: [3d-guide.md](3d-guide.md) · [unity-guide.md](unity-guide.md) ·
[prop-catalog.md](prop-catalog.md) · [cinematic.md](cinematic.md)
