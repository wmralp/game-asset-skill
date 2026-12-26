# Realistic PBR look (`"style": "realistic"`)

Use for "realistic", "gerçekçi", "PBR", survival, shooter, horror, simulation or any
grounded look. Every model gets its own baked texture atlas with real material detail;
the low-poly shapes stay light enough for mobile and the web.

```bash
python3 scripts/make_3d.py examples/realistic_village.json
python3 scripts/make_3d.py examples/genres/horror.json --style realistic
```

Per model: `{"prop": "barrel", "style": "realistic"}`. Spec-wide: `"style": "realistic"`.

## What the bake does

`gamekit3d/realistic.py` (`RL.bake(mesh, atlas=1024, ...)`) picks a **material family**
for every part from its material name and metallic value, then paints it in world space
so patterns flow across faces without seams:

| Family | Parts it matches | Detail |
|---|---|---|
| wood | plank, beam, post, door, barrel, crate, table, log, handle... | rings, fibres and knots per piece, grain along the piece's long axis |
| stone | stone, cobble, foundation, chimney, pillar, step, grave, rim... | cut blocks with cracks and mottling |
| rock | rock, boulder, cliff, pebble | larger, softer natural fractures |
| brick | brick, masonry | courses with recessed mortar |
| roof | roof, shingle, tile, thatch | tile rows down the slope, overlaps, moss and gaps |
| metal | metallic > 0.5, iron, steel, blade, nail, hinge... | brushed direction, scratches, rust on iron |
| cloth | cloth, fabric, canvas, rug, cushion, banner, tent... | woven threads, folds of wear |
| foliage | leaf, bush, grass, moss, hedge... | leaf cells with colour variation |
| soil | soil, dirt, mud, sand, sandbag... | clods and grain |
| plaster | wall, plaster, stucco, gable | rough render with stains |
| painted surface | everything else | painted base with chips showing the layer below |

On top of every family: **edge wear** (convex edges chip and lighten), **grime** in
concave corners, **ground dirt** and drips near the base, colour variation per piece,
and **baked ambient occlusion** traced against the whole model. Glass, glow and FX parts
keep their own materials (flames still glow).

Sci-fi and machine models (genre `scifi`/`space`/`cyber`, or names such as `sci_fi_door`,
`turret`, `console`, `generator`, `locker`, `ammo`) get painted-metal panels where a
fantasy prop would get timber.

## Maps written

| File | Contents |
|---|---|
| `<name>_albedo.png` | base colour, sRGB |
| `<name>_normal.png` | tangent-space normal, OpenGL (green up) |
| `<name>_orm.png` | R occlusion, G roughness, B metallic (glTF / Unreal / Godot) |
| `<name>_unitymask.png` | R metallic, G occlusion, A smoothness (Unity Built-in, URP, HDRP mask) |

GLB files embed albedo, normal and ORM with **tangents**, so Godot, Unreal, Blender,
three.js and Unity glTFast show them as-is. OBJ gets an `.mtl` with `map_Kd`, `map_Bump`
and the extra maps beside it.

## Options

Spec block (all optional):

```json
"realistic": {"atlas": 1024, "wear": 1.0, "dirt": 1.0, "normal_strength": 3.0, "ao_strength": 1.0}
```

- `atlas` - texture size; default by triangle count (512 up to 300 tris, 1024 up to 2500,
  else 2048). Per model: `"atlas": 2048`. LODs get half-size maps of their own.
- `wear` / `dirt` - 0 (factory new) to 2 (old and battered). Per model too.
- `normal_strength` - bump depth; 3 is game-ready, 1 is physically subtle.
- `ao_strength` - how dark baked occlusion gets.

A bake takes about 10-15 s per prop on one CPU core; a 10-prop kit with LODs and key art
takes a few minutes.

## Engines

- **Unity:** the GameKit importer sets Lit materials for the active pipeline: albedo,
  normal map (`_NORMALMAP`), the mask map as metallic-smoothness + occlusion (Built-in
  and URP) or `_MaskMap` (HDRP). Maps are imported with the right colour space and clamp.
- **Godot / Unreal / Blender:** import the GLB; nothing else to set.
- Key art (`cinematic.py`) reads the normal and ORM maps, so renders show the bumps,
  shine and rust.

## Rules

1. Name parts by what they are made of (`crate_plank`, `door_iron_band`); that picks the
   family. Use `metallic` for metal you didn't name.
2. Keep wear high for survival/horror, low for clean sci-fi.
3. Don't mix `realistic` and `painted` props in one scene unless the contrast is the point.
4. Look at the preview and one key-art frame before you deliver.
