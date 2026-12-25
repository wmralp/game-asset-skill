# Hand-painted stylized 3D

The second 3D look next to flat low-poly. Use it when the user asks for
"hand-painted", "stylized", "painterly", "el boyaması", or a cosy RPG / mobile
adventure / MOBA look. It works with every catalog prop and every genre.

Turn it on for a whole spec with `"style": "painted"`, for one run with
`python3 scripts/make_3d.py spec.json --style painted`, or per model with
`{"prop": "crate", "style": "painted"}`. `"style": "flat"` on a model opts out.
`examples/painted_world.json` is a complete set (16 models, LODs, painted
textures, skybox, sprites, two key-art frames, Unity folder).

## What makes it read as hand-painted
1. **Light lives in the texture.** A soft key light from above (slightly
   left/front) is painted into the colour atlas, and the engine shows it
   **unlit**, so the paint looks as painted. Every bake uses the same light, so a
   set matches.
2. **Warm light, cool shadow.** Lit areas shift toward yellow-orange and lose a
   little saturation; shadows shift toward blue-purple and gain saturation.
   Never darken with black or grey (`painted.paint_ramp` does this).
3. **Grouped values.** 3 soft bands (light / mid / shadow) read from far away.
   `bands: 2` is bolder and more cartoony, `4` is softer.
4. **Painted edge highlights.** Convex edges get a thin, slightly broken bright
   stroke (edge wear); concave corners get dark, saturated cavity lines. They
   carry the form on low-poly meshes. Tune with `edge_scale`.
5. **Ground gradient.** Objects darken and cool toward their base (painted
   ambient occlusion), which anchors them to the ground (`ground_dark`).
6. **Brush strokes, not detail.** Big colour blotches plus directional strokes
   (vertical grain on walls, along X on tops). No photo noise, no specks.
7. **Chunky, slightly wonky shapes.** Nothing perfectly straight
   (`wonky`, default 1.2% of the size, capped at a 3 m prop). Pickups
   (coins, gems, potions, keys: anything that spins or is category `pickup`)
   stay crisp and symmetric.
8. **Glow stays real.** Flames, halos, portals, glass and emissive parts are not
   painted: they keep their own FX / glass / emissive materials, so they still
   glow, blend and flicker in the engine.

## Surface styles (picked from the material name)
| style | keywords | look |
|---|---|---|
| wood | wood, plank, crate, fence, trunk, stem, lid | long grain strokes, strong edge wear |
| stone | rock, stone, brick, cobble | blotchy, wide soft edge light |
| foliage | leaves, grass, top, moss, bush | high colour variation, soft edges |
| metal | metal, coin, band, iron, gold | crisp, strong highlights |
| gem | gem, crystal | glow toward the top, crisp facets |
| paint | anything else | balanced defaults |

Name materials with these words when you build custom models (`door_wood`,
`door_iron`) so they paint correctly.

## JSON spec
```json
{"genre": "cozy", "style": "painted",
 "painted": {"bands": 3, "wonky": 0.012, "unlit": true, "edge_scale": 1.0,
             "saturation": 1.0, "ground_dark": 0.35},
 "lod": true,
 "models": [{"prop": "cottage"}, {"prop": "coin"}, {"prop": "crate", "atlas": 1024}],
 "textures": [{"type": "cobblestone", "size": 512}],
 "art": [{"items": [{"prop": "cottage"}, {"prop": "well", "at": [4, 0, 2]}]}],
 "unity": {"pixels_per_unit": 100}}
```
- `painted` options: `atlas`, `bands`, `edge_scale`, `unlit`, `wonky`,
  `saturation`, `ground_dark`. Per model: `atlas`, `wonky`, `seed_paint`, `style`.
- Atlas size is automatic from the triangle count (512 up to 900 tris, 1024 up
  to 4000, else 2048); set `atlas` to force one.
- LODs are decimated from the unpainted mesh and each LOD gets its own atlas at
  half size.
- Textures in a painted spec are painted too (`"style": "pbr"` on a texture keeps
  the PBR look); they stay seamless.
- Sprites and previews render without outlines; key-art scenes are painted as a
  whole (2048 atlas) and lit by the paint, so presets only tint, shadow and fog them.

## API
```python
from gamekit import Palette
from gamekit3d import catalog as CAT, painted as PT, export3d as X, render as R, textures as T

m = X.clean_mesh(CAT.PROPS["barrel"](palette=Palette("cozy")))
PT.wonky(m, 0.012)                                # hand-made irregularity
pm = PT.bake(m, atlas=512, bands=3, unlit=True)   # -> .uv, .texture, .tex_unlit
X.write_glb(pm, "out/barrel.glb")                 # embedded texture + KHR_materials_unlit
X.write_obj(pm, "out/obj/barrel.obj")             # + barrel_painted.png, .mtl with map_Kd
R.render(pm, 512, outline=None).save("out/barrel_preview.png")
tiles = PT.paint_texture(T.cobblestone(512))       # painted, still seamless
```
`bake()` options: `atlas` (256-2048), `bands`, `edge_scale`, `ground_dark`
(0-0.6), `saturation`, `light`, `seed`, `unlit`.

## Build time
Painting runs on the CPU: about 1-3 s per prop at 512, up to ~15 s for a 2048 scene.
A 20-prop genre kit with LODs takes a few minutes. Use `--only name1,name2` and
`--no-art` while iterating.

## Texel density and budgets
- Props 300-1500 triangles at 512, hero props and scenes 1024-2048. Keep similar
  props at similar density so they sit together.
- Every triangle owns its atlas patch (no mirrored or overlapping UVs), so light
  can differ per face; patches are padded and edge-dilated for mipmaps.
- A painted model is one textured material plus its glow parts, so usually one
  or two draw calls.

## Engines
- **Unity:** the `unity` export writes `Models/<name>_painted.png` and the
  importer makes an Unlit material (URP Unlit / HDRP Unlit / Unlit/Texture) with
  the atlas, clamped and mipmapped. FX parts keep their additive materials and
  `GameKitPulse`. For real-time shadows, bake with `"unlit": false` (Lit material).
- **Godot:** `.glb` with the unlit extension imports as Unshaded.
- **three.js / Babylon:** `KHR_materials_unlit` becomes a basic (unlit) material.
- **Unreal:** set Shading Model to Unlit and plug the texture into Emissive.
- Keep strong tonemapping and bloom low, or the paint shifts.

## Review checklist
- Silhouette readable as a black shape? Value groups clear at thumbnail size?
- Same light direction across the set? Shadows cool, lights warm?
- Edge highlights visible but broken, not a uniform white wire?
- No blurry big faces (raise `atlas`) and no stretched strokes?
- Flames and lamps still glow? Pickups crisp?
- Look at the contact sheet, a turntable and at least one key-art frame before delivering.
