# Cozy / life-sim - `cozy`

![Cozy village hero](../../../docs/genres/cozy.png)

*Warm timber, terracotta roofs, glowing windows and hand-made clutter.*

Farming sims, village builders, decorating games and café games. The player looks at the
world from a fixed three-quarter top-down camera and spends minutes staring at each
corner, so **clusters of small stories** beat single big landmarks.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `cozy` | `golden_hour` (dusk preset for fire scenes) | `sunset` | 38° / 24° | `examples/genres/cozy.json` |

Warm, soft "hand-painted cottagecore": cream `#F6EBD8`, wood `#B9825A` / `#7A5338`,
terracotta `#D97757`, leaf `#6FAE68`, grass `#8CC56E`, water `#6FB7D6`, lamp glow
`#FFD27A`, gold `#E9B44C`, fabric `#E8A87C`. Low contrast, lifted blacks, nothing
pure white or pure black except tiny outlines.

## What the genre needs

- **Roofs and fronts both readable** from a 38° yaw / 24° pitch camera: build the front
  (+Z) as the detailed side, give the roof an overhang so it casts a shadow line on walls.
- **Warm pools of light**: windows, lanterns, campfires and fireplaces turn on at dusk in
  the game; the models carry emissive parts so they glow without extra game lights.
- **Human scale clutter**: a crate next to a door, cups on a table, books on a shelf, a
  bucket in the well. One or two clutter props per structure is enough.
- **Soft shapes**: bevel everything (0.02-0.05 m), rounded canopy blobs, clay pots, fabric
  cushions. Avoid razor corners and hard sci-fi panels.

## Prop vocabulary (20 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Buildings (hero) | `cottage`, `cabin` | medium (3000), `mesh` convex collider |
| Structures | `well`, `picket_fence`, `fireplace` | `well`: small `hull`, fence small `box`, fireplace small `box` |
| Furniture | `bench`, `tea_table`, `bookshelf`, `bed`, `sofa` | small (1200), `box` (tea_table also `box`) |
| Decor | `lantern_post`, `mailbox`, `flower_pot`, `scarecrow`, `hanging_sign` | mostly small; `mailbox` tiny; `hanging_sign` has no collider (hangs from a wall) |
| Garden & farm | `garden_plot`, `wheelbarrow` | medium / small; `wheelbarrow` hull |
| Nature | `bush`, `tree_stump`, `grass_patch` (interactive in Unity) | tiny `hull` / small `cyl` |
| Emissive FX | `campfire` | tiny `cyl`, additive flame + soft halo |
| Borrow from `classic` | `pine_tree`, `round_tree`, `rock`, `mushroom`, `crate`, `barrel`, `chest`, `fence` | mix freely on the `cozy` palette |

Copy variation comes from spec keys, not code. `cottage(wall, roof, wood, stone, glow)`,
`cabin(log, roof, stone, glow)`, `bed(blanket, pillow, sheet)`, `sofa(fabric, cushion, accent)`,
`bush(leaf, berries, size, seed)`, `picket_fence(length, pickets, height)` and the other
cozy props expose their main colours and proportions as keyword arguments - pass them in
the model entry, e.g. `{"prop": "bed", "blanket": "pink"}`.

## What makes it read as cozy

- **Gable roofs with generous overhang**, a chimney and a visible door on the front.
  Roof angle ~40-45°, ridge along Z for the cottage, saddle roof for the cabin.
- **Windows are the focal point**: a frame, a mullion cross and warm emissive glass
  (`emissive_strength` 2.2-ish) with a flower box under the front ones.
- **Timber framing**: darker posts and beams on cream plaster; on the cabin, stacked log
  courses with rounded ends and a stone chimney.
- **Terracotta / warm shingles**, never grey slate or metal for the default village.
- **Plants are chunky**: 4-7 flattened icospheres per bush, a handful of petals per flower,
  thick stems; leaf greens sit close to the grass green so nothing screams.
- **Water** is glossy light blue with a lighter rim; add a bucket or lily pads so it reads
  as a well, not a hole.
- **Emissive discipline**: warm yellow-orange only. No neon pink/cyan, no white glare.
- **Mistakes to avoid**: one giant building with no surrounding life, photoreal grunge,
  thin fences with 2 cm pickets, cold blue shadows, text/logos on signs.

## Building scenes and key art

- **Village vignette** (hero, 1280x720): cottage front-left, cabin back-right rotated
  -12°, well between them, lantern posts at the corners, bench + tea table in front, picket
  fence sections framing the foreground, bushes hugging the walls, `pine_tree` /
  `round_tree` behind as a dark-green backdrop. Use `preset: "golden_hour"`,
  `yaw: 38`, `pitch: 12-14`, `fov: 24`, `margin: 0.05`.
- **Campfire story** (dusk): `campfire` + two `bench` + `lantern_post` on dark grass with
  `preset: "dusk"` or `golden_hour` with a low sun; the flame and halo carry the frame.
- **Farm plot**: 2x2 `garden_plot` aligned to a 1.5 m grid, `scarecrow`, `wheelbarrow`,
  `picket_fence` border, `mailbox` at the path. Keep rows parallel to the fence.
- **Interior corner**: `fireplace` against the back wall, `sofa` facing it, `bookshelf`
  either side, `tea_table` + `flower_pot` in front, `bed` at an angle. Works with
  `golden_hour` or `cozy`.
- Lighting: `golden_hour` for exteriors, `cozy`/`dusk` for fire-lit moments. Keep the
  horizon visible (pitch <= 15°) when you want the sunset sky in frame; higher pitch
  fills the background with the floor gradient.
- The scene builder auto-frames the whole cluster; use `items` with `at`, `rotate`,
  `scale` and check that nothing floats (every prop sits at y = 0).

## Technical recipe (starter kit `examples/genres/cozy.json`)

- **Models**: 20 genre props, `lod: true` (LOD1 ~50 %, LOD2 ~22 % of triangles), flat
  shading, GLB + OBJ.
- **Textures**: `grass` 1024, `planks` 512, `roof_tiles` 512, `moss_stone` 512,
  `fabric` 512 - all five maps (albedo, normal, roughness, AO, height).
- **Skybox**: `sunset` equirect 1024 (name `sky_sunset`).
- **Sprites**: `cottage` 4-direction sheet 160 px, isometric `campfire` and `bench` 192 px.
- **Art**: `cozy_village` (golden_hour), `cozy_campfire` (dusk), `cozy_farm` (golden_hour).
- **Unity**: `pixels_per_unit` 100, `glb: false`, `ground_texture: "grass"`, `sky: "sky_sunset"`.
- **Budgets**: buildings and `garden_plot` medium (3000); furniture/decor small (1200);
  `campfire`, `mailbox`, `bush` tiny (600).
- **Colliders**: `mesh` for cottage/cabin (convex per part), `box` for furniture and
  fences, `cyl` for posts, trees and pots, `hull` for well, wheelbarrow, bush.

## Brief checklist

1. One village hero shot in `golden_hour` with cottage + 4-6 supporting props and trees.
2. One warm fire moment (`campfire` or `fireplace`) in `dusk` or `cozy`.
3. `grass` + `planks` + `roof_tiles` textures at minimum; `sunset` skybox.
4. A `unity` block so the drop-in `GameKit` folder has ground + sky wired in the demo scene.
5. Every bullet in "Mistakes to avoid" checked on the final `_preview.png` and art.

See also: [../prop-catalog.md](../prop-catalog.md) · [../cinematic.md](../cinematic.md) ·
[../optimization.md](../optimization.md)
