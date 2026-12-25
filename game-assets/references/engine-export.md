# Exporting for engines (2D assets)

All 2D exports are straight-alpha PNG (RGBA8888) with edge-colour bleeding,
which every engine below accepts. 3D models, textures, skyboxes and the Unity
`GameKit` folder are covered in [3D export guide](#3d-export-guide-models-textures-skyboxes)
at the end of this page.

## Folder layout produced by make_assets.py
```
out/my_game/
  block_red.png  block_red@2x.png  block_red@3x.png   # scale_set
  atlas.png  atlas.json                               # TexturePacker JSON Hash (@1x frames)
  fx_burst_sheet.png  fx_burst_sheet@3x.png           # animation grids
  app_icon/  (playstore-512, android/mipmap-*, ios/icon-*)
  manifest.json  _preview.png
```

## Unity (2D)
- Import PNGs into `Assets/Sprites/`. Texture Type: *Sprite (2D and UI)*.
- Pixels Per Unit: use your @1x tile size (e.g. 64) so one tile = 1 unit.
- Filter Mode: *Bilinear* for smooth art, *Point (no filter)* for pixel art.
  Compression: *None* or high quality for UI.
- Animation sheet: Sprite Mode *Multiple* → Sprite Editor → Slice → *Grid By
  Cell Size* with the frame size from `manifest.json`.
- Atlas: use Unity's own Sprite Atlas (Create → 2D → Sprite Atlas) on the
  individual PNGs; you do not need `atlas.json`.
- UI buttons: set Image type *Sliced* only if you add 9-slice borders in the
  Sprite Editor; otherwise use *Simple* at native size.
- Use the @3x files on high-density targets, or import @2x and let the
  Canvas Scaler (Scale With Screen Size, reference 1080x1920) handle it.

## Godot 4
- Copy into `res://assets/`. In the Import dock: Filter *Linear* (smooth)
  or *Nearest* (pixel art; set Project Settings → Rendering → Textures →
  Default Texture Filter = Nearest).
- Animation: `Sprite2D` with `hframes`/`vframes` from manifest, or
  `AnimatedSprite2D` → SpriteFrames → *Add frames from sprite sheet*.
- For UI use `TextureButton` (normal/pressed/disabled textures map to the
  button_states files).

## Phaser 3 / PixiJS / Cocos / libGDX
- `atlas.json` is TexturePacker *JSON Hash*.
  - Phaser: `this.load.atlas('ui', 'atlas.png', 'atlas.json')`, then
    `this.add.image(x, y, 'ui', 'block_red')`.
  - Pixi: `await PIXI.Assets.load('atlas.json')`.
- Sheets: `this.load.spritesheet('burst', 'fx_burst_sheet.png', {frameWidth, frameHeight})`.
- For HiDPI web, load the @2x atlas (run `save_atlas` on @2x images) and
  set the game resolution/zoom accordingly.

## Flutter
Put files as Flutter expects resolution-aware assets:
```
assets/images/block_red.png
assets/images/2.0x/block_red.png
assets/images/3.0x/block_red.png
```
(rename `@2x`→`2.0x/` folder). Declare `assets/images/` in `pubspec.yaml`;
`Image.asset('assets/images/block_red.png')` picks the right density.
For Flame, an atlas can be read with `flame_texturepacker`.

## Android (native / Jetpack Compose)
- `export.android_set(img, "app/src/main/res", "block_red")` writes
  `drawable-mdpi ... drawable-xxxhdpi`. Draw the master at xxxhdpi (4x).
- Launcher icons: `export.app_icons(master_1024, "out/app_icon")` writes
  legacy `ic_launcher.png` and adaptive `ic_launcher_foreground.png` per
  density (art kept in the 66/108 safe zone). Add a background colour or
  layer in `mipmap-anydpi-v26/ic_launcher.xml`.
- Play Store: 512x512 icon (`playstore-512.png`), feature graphic
  1024x500 (make with `assets.background(1024, 500, ...)` + your logo art).

## iOS (SpriteKit / Xcode)
- Use `name.png`, `name@2x.png`, `name@3x.png` in an asset catalog image set.
- App icon: `ios/icon-1024.png` (opaque, no transparency, no rounded
  corners - iOS masks it). Xcode 14+ only needs the 1024 file.

## Optimising file size
- Lossless: `oxipng -o 4 *.png` or `pngcrush`. Lossy but great for UI:
  `pngquant --quality 70-90`. WebP is fine for web/Android.
- Keep textures <= 2048 px (4096 hard limit on many phones).

---

# 3D export guide (models, textures, skyboxes)

Everything `make_3d.py` writes (details of each spec key in [spec-format.md](spec-format.md)):

```
out/my_game/
  models/<name>.glb                               glTF 2.0 binary (format includes "glb")
  models/obj/<name>.obj + <name>.mtl              Wavefront OBJ        (format includes "obj")
  models/lod/<name>_LOD1.obj + .mtl, ..._LOD2...  decimated LOD meshes (lod: true)
  sprites/<name>.png | <name>_sheet.png           rendered icons / iso / turntable strips
  textures/<set>/<set>_{albedo,normal,roughness,ao,height[,metallic]}.png + _tiled_preview.png
  skybox/<sky>/<sky>_equirect.png  (+ <sky>_px.png ..._nz.png when cube is set)
  art/<name>.png                                  cinematic key art (not an engine asset)
  unity/GameKit/...                               drop-in Unity folder (unity block)
  manifest.json   _preview.png
```

All model formats share the same conventions: **Y up, 1 unit = 1 metre, pivot at the
centre of the base, front = +Z**, triangles with outward CCW winding, flat normals unless
`"shading": "smooth"`. Every shipped example GLB passes the Khronos glTF Validator with 0
errors/warnings; run `check_assets.py` after any custom build.

## GLB (glTF 2.0 binary) - Godot, Unreal, Blender, web, Unity glTFast

- One mesh node and one mesh per model; **one primitive per material** in
  `mode: "materials"`, or **one primitive** in `mode: "palette"` (single material with an
  embedded palette PNG, nearest-filtered).
- Vertices are split by face normals then deduplicated; 16-bit indices when a primitive
  has ≤ 65,535 vertices (32-bit otherwise); `POSITION` accessors carry `min`/`max`.
- PBR factors: `baseColorFactor` (linear), `metallicFactor`, `roughnessFactor`;
  `doubleSided` where requested; `alphaMode: "BLEND"` for glass and FX.
- Extensions: `KHR_materials_emissive_strength` for emissive materials with strength
  > 1.0; `KHR_materials_unlit` for FX materials. glTF has no additive blend mode, so FX
  (flames, halos, portals, beams) are written as unlit, double-sided, alpha-blended
  (`alphaMode: "BLEND"`) geometry: they read as soft translucent glow in standard glTF
  viewers, and can be switched to true additive in the engine material (Unity's GameKit
  importer does this automatically).

| Extension | Supported by | If the importer ignores it |
|---|---|---|
| `KHR_materials_emissive_strength` | Blender 3.0+, Godot 4+, three.js, Babylon, glTFast, Khronos samples | emission falls back to `emissiveFactor` (max 1.0) → dimmer glow; raise the emissive multiplier in the engine material |
| `KHR_materials_unlit` | Blender, Godot 4, three.js, Babylon, glTFast | FX render as lit, alpha-blended cards (dimmer and flat) → set the material to Unlit + Additive (blend mode Add) in the engine |
| `alphaMode: "BLEND"` + `doubleSided` | every glTF 2.0 loader | transparent surfaces show up opaque |
| Embedded palette texture (palette mode) | every glTF 2.0 loader | - |

## OBJ + MTL - Unity GameKit, Blender, Unreal, Roblox

- Text-based, one `usemtl` group per material with shared vertices per group; `Kd` is
  written as sRGB 0-1 (what most importers expect), plus `Ks`/`Ns` (specular),
  `Ke` (emissive), `Pm`/`Pr` (metallic / roughness), `d`/`Tr` (alpha) and `illum`. FX
  materials are tagged with a `# gamekit:` comment (`fx`, `double_sided`,
  `emissive_strength=…`) so the Unity importer and humans can tell them apart.
- No UVs are written (props are flat-coloured); use the GLB or Unity materials for the
  palette-texture mode.
- LOD files are plain OBJs (`models/lod/*.obj`) - drop-in replacements for the base mesh.

## Unity (3D)

Use the `"unity"` block in the spec. It writes `unity/GameKit/` with OBJ models, LODs,
textures, sprites, skybox, manifest, and two runtime + one editor script. Drag `GameKit`
into `Assets/`; Unity builds Built-in/URP/HDRP materials, prefabs (LODGroup, collider,
light child, pickup trigger, `GameKitPulse` flicker) and a demo scene
(*Tools > GameKit*). Set `"glb": true` to also get `Models/glTF/*.glb` for **glTFast**.
Full guide: [unity-guide.md](unity-guide.md).

## Godot 4

- Copy `models/*.glb` into the project; each imports as a scene with a `MeshInstance3D`
  using `StandardMaterial3D` (or `ORMMaterial3D`): base colour, metallic, roughness,
  emission (energy = emissive strength), alpha blend for glass, and unshaded + alpha
  blend for FX. On FX materials switch *Blend Mode* to **Add** for true additive glow.
- 1 unit = 1 m matches Godot; no rotation fix needed (glTF is Y-up like Godot).
- **LODs:** enable *Generate LODs* on the mesh import, or add the `models/lod/*.obj`
  files as manual LODs (`GeometryInstance3D` visibility ranges are easiest).
- **Textures:** albedo → Albedo (sRGB), `*_normal.png` → Normal Map (already OpenGL /
  +Y, Godot's default - do not flip), `*_roughness.png` → Roughness, `*_ao.png` →
  AO. Set the mask textures' import *Compress Mode* to Lossless/VRAM uncompressed if
  Godot auto-detects them as colour maps. Ground material: `StandardMaterial3D` with
  albedo + normal + roughness, UV1 scale 1 tile = 1-2 m.
- **Skybox:** `WorldEnvironment → Environment → Sky → PanoramaSkyMaterial` with
  `skybox/<name>/<name>_equirect.png`.
- **Sprites:** `Sprite2D` with `hframes = directions` for `_sheet.png` strips, or import
  a single PNG as Texture2D.
- **Collision:** build `StaticBody3D` + `BoxShape3D` / `CapsuleShape3D` /
  `ConvexPolygonShape3D` from the `collider` hint in `manifest.json`; pickups become
  `Area3D` (monitoring on) with an animation player for spin/bob.

## Unreal Engine 5

- Import `.glb` with the glTF/Interchange importer (or drag into the Content Browser);
  metres convert to centimetres automatically - check the scale on an import and keep
  1 : 100. OBJ also imports for simple static meshes.
- **Normals:** the texture generator writes OpenGL (+Y) normal maps. Generate DirectX
  maps with `"flip_green": true` in the texture entry (or enable *Flip Green Channel* on
  the normal texture in UE).
- **Materials:** the importer creates material instances with base colour, roughness and
  metallic. If emission looks weak, multiply the Emissive Color by the material's
  `emissive_strength` (1.5-3.0) in the instance. FX materials (`fx_*`, flame layers) need
  an unlit Translucent material with Blend Mode = Additive and Emissive = base colour ×
  strength; assign it to those slots once and save as a material preset.
- **Textures:** albedo sRGB on; roughness/AO/height/metallic sRGB off.
- **Skybox:** the equirect panorama works as a SkySphere material or inside an
  HDRIBackdrop; cube faces (`cube` option) can be packed into a TextureCube in the
  editor.
- **LODs:** UE auto-generates LODs on import, or import `models/lod/*.obj` and assign
  them in the static mesh editor. Lightmap UVs are generated on import.
- **Collision:** add simple Box/Capsule/Convex collision matching the manifest hint.
- **Worn metal:** the `metal_plate` and `rust` texture sets include a `_metallic.png`
  mask for metallic/roughness material blends (rust's mask separates bare metal from
  rust).

## Blender (editing, FBX conversion)

- *File > Import > glTF 2.0* for `.glb` (materials, emission strength, alpha blend,
  double-sided and unlit FX come through). OBJ + MTL also imports.
- Use Blender to kitbash variants, add UVs for custom texturing, or export FBX for
  engines/tools that require it (Unreal, Roblox, older Unity pipelines). After editing,
  keep the pivot at the base and export Y-up, -Z forward.
- Skybox: *World → Color → Environment Texture* with the equirect PNG.
- Palette mode: the embedded palette texture imports with nearest filtering - keep it
  that way so colour cells stay crisp.

## three.js / Babylon.js / PlayCanvas (web)

- **three.js:** `GLTFLoader` serves all materials; `KHR_materials_emissive_strength` and
  `KHR_materials_unlit` are supported by the loader. Set
  `renderer.toneMapping = THREE.ACESFilmicToneMapping` and
  `renderer.outputColorSpace = THREE.SRGBColorSpace`; add an environment map
  (`RoomEnvironment` + `PMREMGenerator`) so metal and glass have something to reflect.
  Skybox: `scene.background = equirectTexture; equirectTexture.mapping =
  THREE.EquirectangularReflectionMapping; equirectTexture.colorSpace =
  THREE.SRGBColorSpace`. LODs: `THREE.LOD` with the LOD OBJs, or `GLTFLoader` + manual
  switching.
- **Babylon.js:** `SceneLoader.ImportMeshAsync("", "models/", "cottage.glb")`; PBR
  materials pick up emissive strength and unlit; `scene.environmentTexture` from the
  equirect PNG (`.equirectangular`).
- **PlayCanvas:** drag the GLB into the Assets panel; glTF materials become PBR
  materials; FX need an additive blend material (`blendType: ADDITIVE`).
- **Performance:** GLBs are small (a whole starter kit's model folder - GLB + OBJ +
  LODs - is 4-13 MB); load per-prop or bundle on demand.

## Roblox Studio

- Import OBJ through the **3D Importer** (or FBX via Blender). Roblox units are studs:
  1 m ≈ 3.57 studs - use `Model:ScaleTo()` or the importer's scale to convert.
- MTL colours are not reliably applied by the importer: import single-material
  meshes, or assign colours/SurfaceAppearance in Studio. For textured ground, upload
  the texture set PNGs and use `SurfaceAppearance` (albedo, normal, roughness) on a
  `MeshPart`/`Part`.
- Roblox generates its own LODs; skip the `lod` files there. Pickups work as anchored
  parts with a scripted spin (same idea as `GameKitPickup`).

## Sprites instead of models (2D engines)

`sprites/` holds ready RGBA icons (transparent, outline + soft shadow) and horizontal
turntable/iso strips: use them in GameMaker, Phaser, Pixi, Flutter/Flame, Unity 2D,
Godot 2D or as inventory icons. Slice sheets by equal cell size from the manifest
(`frame_w`, `frame_h`, `count`); for true isometric tiles keep the same `size`, `iso` and
camera across the tile set so pieces line up.

## Texture sets: colour space and packing

| Map | Colour space | Use |
|---|---|---|
| `<set>_albedo.png` | sRGB | base colour (lighting is not baked in) |
| `<set>_normal.png` | linear | tangent-space normal, OpenGL (+Y) convention; `flip_green` for DirectX/Unreal |
| `<set>_roughness.png` | linear | white = rough |
| `<set>_ao.png` | linear | white = open (multiply into ambient/occlusion) |
| `<set>_height.png` | linear | parallax / displacement / extra normal detail (optional) |
| `<set>_metallic.png` | linear | only `metal_plate` and `rust` (rust's mask marks bare metal vs rust) |

Unity's importer wires albedo/normal/AO automatically. If a deferred/URP/HDRP material
needs a packed mask, build it once per set: URP Lit `_MetallicGlossMap` uses R = metallic,
A = smoothness (`1 - roughness`); HDRP Mask Map uses R = metallic, G = AO, B = detail
mask, A = smoothness. Every texture generator accepts `flip_green` and normal `strength`
as extra spec keys.

See also: [3d-guide.md](3d-guide.md) · [unity-guide.md](unity-guide.md) ·
[optimization.md](optimization.md) · [3d-guide textures](3d-guide.md#textures-gamekit3dtextures)
