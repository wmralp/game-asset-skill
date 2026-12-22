# 3D assets (gamekit3d)

Low-poly, flat-shaded, palette-coloured props; seamless PBR textures;
skyboxes; and 3D models rendered to 2D sprites. Pure Python (numpy + Pillow).

## Conventions (keep them for every model)
- **Y up, 1 unit = 1 metre**, pivot at the **centre of the base** (y = 0).
  Godot, Unreal, Blender, three.js read glTF this way; Unity converts it.
- **Outward CCW triangles**, flat normals by default (crisp low-poly look).
  `shading: "smooth"` averages normals (use for organic shapes, coins).
- **Scale reference:** door 2 m, character 1.6-1.8 m, crate 1 m, coin 0.7 m.
- **Triangle budgets (mobile):** pickup 50-600, prop 100-1500, tree 80-800,
  small scene chunk < 5000. `check_assets.py` warns above 20k.
- **Materials:** one per palette colour (`mode: "materials"`), or a single
  material + palette texture (`mode: "palette"`) for one draw call per prop.
  Roughness: wood/stone 0.8-0.95, painted 0.4-0.6, gems 0.1-0.2; metallic 1
  only for bare metal.
- Same palette as the 2D UI so 3D world and HUD match.

## Python API
```python
import sys; sys.path.insert(0, "<skill_dir>/scripts")
from gamekit import Palette
from gamekit3d import props as P, mesh as M, export3d as X, render as R, textures as T

pal = Palette("candy")
crate = P.crate(palette=pal)
X.write_glb(crate, "out/crate.glb")                 # or mode="palette"
X.write_obj(crate, "out/obj/crate.obj")             # + crate.mtl
R.render(crate, 512).save("out/crate_preview.png")  # always look at it

# custom model from primitives
lamp = M.merge(
    P._m(M.cylinder(0.05, 1.6, 8), "lamp_pole", "#3A3F4B"),
    P._m(M.icosphere(0.18, 1).translate(0, 1.7, 0), "lamp_glow", "#FFE9A8", emissive="#FFD46B"),
    name="lamp")
X.write_glb(lamp, "out/lamp.glb")
```

Primitives (`gamekit3d.mesh`): `box(w,h,d,bevel)`, `cylinder`, `cone`,
`icosphere(r, subdiv)`, `lathe(profile, segments)` (revolve a (radius, y)
profile: barrels, bottles, pawns, mushrooms, gems), `extrude(outline,
depth, bevel)` (any 2D outline: stars, hearts, letters, signs), helpers
`star_outline`, `heart_outline`, `circle_outline`, `jitter` (organic
wobble), `merge`, and transforms `translate/scale/rotate/to_floor`.

Ready props (`gamekit3d.props.PROPS`): block, gem, coin, star, heart, crate,
barrel, chest, rock, pine_tree, round_tree, mushroom, fence, platform
(hex / square / round ground tile).

## Rendering to sprites (2.5D / isometric / icons)
- `R.render(mesh, size, yaw, pitch, ortho=False, outline="#000", toon=False)`
- `R.iso_sprite(mesh, size, direction)` - true isometric (yaw 45°, pitch 30°, orthographic).
  Use the same size and camera for every tile so they line up on the grid.
- `R.turntable(mesh, frames=8)` - 8-direction sprites; pack with `gamekit.export.grid_sheet`.
- Inventory icons: render at 256-512 with the outline on, then treat like 2D icons.

## Textures (`gamekit3d.textures`)
`grass, sand, dirt, cobblestone, bricks, planks, metal_plate, floor_tiles`,
each `fn(size, seed=..., colours...)` → albedo, normal, roughness, ao,
height (+ metallic for metal). All tile seamlessly (periodic noise).
- Normal maps are **OpenGL (+Y)**: Godot, Blender, Unity (default import).
  For Unreal / DirectX pass `flip_green=True`.
- Albedo is sRGB; roughness, ao, height, metallic are linear (untick sRGB in
  Unity, set "Normal Map"/"Linear" in Godot or Unreal).
- Unity URP/HDRP Lit wants metallic in R and smoothness (1 - roughness) in A of
  one map; combine with Pillow if needed. glTF wants ORM (R=ao, G=roughness,
  B=metallic).
- Check seams: `T.tile_preview(img, 2)`; `check_assets.py` flags non-tiling edges.

## Skyboxes
`T.skybox_equirect(2048, **T.SKY_PRESETS["day"|"sunset"|"night"|"candy"])`
gives a 2:1 panorama (Godot PanoramaSkyMaterial, Unity Skybox/Panoramic,
three.js `EquirectangularReflectionMapping`). `T.skybox_cube(1024)` gives
px/nx/py/ny/pz/nz faces (Unity Skybox/6 Sided: Right=px, Left=nx, Up=py,
Down=ny, Front=pz, Back=nz). Override any colour, `sun_dir`, `clouds`.

## JSON spec (make_3d.py)
```json
{
  "palette": "candy", "out": "out/world3d",
  "format": ["glb", "obj"], "mode": "materials", "shading": "flat",
  "models":  [{"prop": "crate", "name": "crate"},
              {"prop": "rock", "name": "rock_a", "seed": 3, "size": 0.8},
              {"prop": "scene", "name": "island", "items": [
                  {"prop": "platform", "size": 4},
                  {"prop": "pine_tree", "at": [-0.9, 0.6, -0.6], "rotate": 20, "scale": 1.2}]}],
  "sprites": [{"model": "crate", "iso": true, "size": 256},
              {"model": "crate", "directions": 8, "size": 128}],
  "textures":[{"type": "grass", "size": 1024, "seed": 1}],
  "skybox":  [{"preset": "day", "equirect": 2048, "cube": 1024}]
}
```
Model entries pass any extra key straight to the prop function (colours,
sizes, seed...). `at`, `rotate` (degrees around Y) and `scale` place items.

## Engine import notes
- **Godot 4:** drop `.glb` into the project; it imports as a scene with
  materials. Textures: set normal map import to "Normal Map".
- **Unity (recommended path):** add `"unity": {"pixels_per_unit": 100}` to the
  spec (or call `gamekit3d.unity.export_unity`). It writes `unity/GameKit/`:
  OBJ models with unique `gk_*` material names, textures, sprites, skybox,
  `gamekit_unity.json`, `Editor/GameKitImporter.cs` and `Runtime/GameKitPickup.cs`.
  The user drags `GameKit` into `Assets/`; the editor script then sets import
  options, creates materials for the active pipeline (Built-in Standard, URP
  Lit, HDRP Lit), remaps every model to them, builds prefabs with colliders
  (box; convex mesh for rocks/pickups; pickups are triggers with a spin/bob
  script), texture-set materials (`<name>_mat`) and `*_skybox` materials
  (Skybox/Panoramic). Menu: *Tools > GameKit > Setup Assets* and
  *Tools > GameKit > Create Demo Scene*. Works in Unity 2021.3+ (no packages
  needed). `"glb": true` also adds `.glb` copies for teams using glTFast.
- **Unreal 5:** Import `.glb` (Interchange) or `.obj`; use `flip_green=True` textures.
- **Blender:** File → Import → glTF 2.0. Good for further editing / FBX export.
- **three.js / Babylon:** `GLTFLoader` loads the files as is.
- **Roblox:** import `.obj` (or `.fbx` via Blender) with the 3D Importer.

## Originality
Generic props only (crates, barrels, trees, rocks, coins...). Do not model
recognisable characters, vehicles, logos or signature items from existing
games or brands.
