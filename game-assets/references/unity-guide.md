# Unity guide (drop-in GameKit folder)

The 3D exporter can write a self-configuring **`GameKit`** folder. Drag it into
`Assets/` and Unity builds the pipeline-correct materials, import settings and ready
prefabs (with LODGroups, colliders, point lights and flicker/pickup scripts) by itself.
No Unity packages, no glTF importer and no manual material setup are required.

## 1. Quick start

1. **Generate the folder.** Add `"unity": {...}` to a 3D spec (all starter specs already
   have it) and run `python3 scripts/make_3d.py my_spec.json`. Output:
   `<out>/unity/GameKit/`.
   Or use the ready-made sample in this repo: `unity-sample/GameKit/` (copy it straight
   into `Assets/`).
2. **Drag `GameKit` into your Unity project's `Assets/` folder** (any sub-folder works,
   e.g. `Assets/ThirdParty/GameKit`; keep the folder intact).
3. **Wait for the import.** `Editor/GameKitImporter.cs` detects `gamekit_unity.json` and
   runs the setup: materials, texture-set materials, skybox material, model material
   remaps and prefabs land in `GameKit/Materials/` and `GameKit/Prefabs/`.
4. **Use it.**
   - Drag prefabs from `GameKit/Prefabs/` into your scenes.
   - See everything at once: **Tools > GameKit > Create Demo Scene** (saved as
     `GameKit/GameKit_Demo.unity`).
   - Re-run setup any time (new pipeline, edited manifest, deleted materials):
     **Tools > GameKit > Setup Assets**.
   - Skybox: *Window > Rendering > Lighting > Environment > Skybox Material* =
     `GameKit/Materials/<sky>_skybox`.
   - Ground / large surfaces: assign `GameKit/Materials/<texture>_mat`.

The same steps are inside `GameKit/README_UNITY.txt` (Turkish + English) so the user can
follow them without the skill.

**Requirements:** Unity 2021.3 LTS or newer (Built-in Render Pipeline, URP or HDRP).
The importer reads the active pipeline from `GraphicsSettings.currentRenderPipeline`.

> **Verification note:** Unity is not installed in the skill's build environment. The
> exporter output is checked by `check_assets.py` (manifest, files, materials, LODs,
> colliders) and the C# scripts compile with 0 errors / 0 warnings against Unity API
> stubs (`assets/unity/UnityStubs.cs` is only for that compile check and is not shipped
> in the GameKit folder). Anything Unity-version specific is set through reflection or
> `HasProperty` checks so the scripts compile and degrade gracefully on older versions.

## 2. Folder layout

```
GameKit/
  gamekit_unity.json          manifest read by the editor script (materials, models, LODs, lights, demo)
  README_UNITY.txt            TR + EN instructions for the user
  Editor/GameKitImporter.cs   import settings + materials + prefabs + demo scene (editor only)
  Runtime/GameKitPickup.cs    spin/bob helper on pickup prefabs
  Runtime/GameKitPulse.cs     emission flicker + light pulse on glowing prefabs
  Runtime/GameKitSun.cs       time-of-day sun for the directional light (v2.2)
  Runtime/GameKitGrassBender.cs  grass bends where the player walks (v2.2)
  Runtime/GameKitMeshFlipbook.cs  plays idle/walk/run frame meshes (v2.2)
  Runtime/GameKitPlayerController.cs, GameKitFollowCamera.cs, GameKitDemoHUD.cs  playable demo (v2.2)
  Models/Anim/<character>/    flipbook frames (with "playable" / "animated")
  Editor/ShaderTemplates/     GameKit/Grass shader for URP and Built-in (v2.2)
  Shaders/GameKitGrass.shader written by the importer for your pipeline (v2.2)
  Models/<name>.obj + .mtl    one OBJ per model (LOD0), metres, pivot at base
  Models/<name>_painted.png   baked colour atlas of a hand-painted model (LODs: Models/LODs/<name>_LODn_painted.png)
  Models/<name>_albedo.png, _normal.png, _unitymask.png, _orm.png   realistic PBR maps (LODs in Models/LODs/)
  Models/LODs/<name>_LOD1.obj + .mtl, _LOD2.obj + .mtl   (only when the model has LODs)
  Models/glTF/<name>.glb      only when "glb": true in the unity spec (for glTFast users)
  Textures/<set>/<set>_albedo|normal|roughness|ao|height[_metallic].png
  Sprites/*.png               icons / iso sprites; multi-direction ones are horizontal sheets
  Skybox/<sky>_equirect.png   equirectangular 2:1 skybox
```

After setup Unity adds `GameKit/Materials/` and `GameKit/Prefabs/` (inside `Assets/` the
`Editor/` and `Runtime/` scripts compile automatically; no assembly definitions needed).

## 3. What the importer does

`GameKitImporter.cs` is an `AssetPostprocessor`:

| Trigger | Action |
|---|---|
| `OnPreprocessTexture` — files under `GameKit/Textures/` | `*_normal` → Normal Map; `*_roughness`, `*_ao`, `*_height`, `*_metallic`, `*_smoothness`, `*_mask`, `*_emission` → linear (sRGB off); everything else (albedo) sRGB; Repeat wrap; mipmaps on; aniso 4; max size at least 2048 |
| `OnPreprocessTexture` — `GameKit/Models/**/*_albedo, _normal, _unitymask, _orm.png` | realistic PBR maps: albedo sRGB, normal as Normal Map, mask/ORM linear; Clamp, trilinear, mipmaps, aniso 4, max size at least 2048 |
| `OnPreprocessTexture` — `GameKit/Models/**/*_painted.png` | hand-painted atlas: sRGB, Clamp wrap (every triangle owns its patch), bilinear, mipmaps, aniso 2, high-quality compression, max size at least 2048 |
| `OnPreprocessTexture` — `GameKit/Sprites/` | Sprite type, pixels-per-unit from the manifest (`pixels_per_unit`, default 100), alpha is transparency, no mipmaps, Clamp wrap. Multi-frame sheets are sliced horizontally into `<name>_0 ... _n` (Bottom-Center pivot); single sprites stay Single |
| `OnPreprocessTexture` — `GameKit/Skybox/` | Default texture, sRGB, wrapU Repeat / wrapV Clamp, no mipmaps, max size 4096, aniso 0, NPOT scale off |
| `OnPreprocessModel` — `GameKit/Models/**` | scale 1 (metres), no cameras/lights/animation, normals imported, tangents calculated (MikkTSpace), **lightmap UVs generated** (`generateSecondaryUV`), polygon + vertex optimisation, vertex welding, mesh compression Medium, automatic colliders off. `isReadable` is enabled only when the kit contains a `mesh`/`hull` collider (convex MeshColliders need it) and only for `Models/` (not the LOD files) |
| `OnPostprocessAllAssets` | when `GameKit/gamekit_unity.json` finishes importing, `Tools > GameKit > Setup Assets` logic runs once (`SetupAll`, one `Setup` per manifest found) |

`Setup(root)` then, in order:

1. **Prop materials** — one `.mat` per entry in `manifest.materials`, named `gk_<part>`
   (the exporter already prefixed names and merged identical name+look pairs across all
   models, so 24 props share e.g. one `gk_wall`). Four kinds:
   - `lit` — opaque PBR (`metallic`, `roughness` → smoothness = 1 − roughness)
   - `emissive` — lit + HDR emission: `emissive * max(1, emissive_strength)`
   - `glass` — alpha-blended transparent (`alpha < 1`, e.g. window glass, ice), ZWrite off
   - `fx` — unlit **additive** HDR material for flames, halos, portals, runes, beams
     (built from `unlit=True` materials; colour boosted by `emissive_strength`)
   - `pbr` — realistic model (`"style": "realistic"`): Lit material with the albedo, the
     normal map and the mask map (R metallic, G occlusion, A smoothness), used as
     metallic-smoothness + occlusion in Built-in and URP and as `_MaskMap` in HDRP. One per
     model and one per LOD, named `gk_<model>_pbr`.
   - `painted` — hand-painted model (`"style": "painted"`): the baked atlas on an **Unlit**
     material (`paint_unlit: true`, the light is in the paint) or a Lit one (`"unlit": false`
     in the spec's `painted` block). One per model and one per LOD, named `gk_<model>_painted`.
     Glow, glass and FX parts of a painted model keep their own `emissive` / `glass` / `fx`
     materials.
2. **Texture materials** — `<set>_mat` per texture set: albedo → Base Map, normal → Normal
   Map, AO → Occlusion Map; opaque, roughness 0.8.
3. **Skybox materials** — `<sky>_skybox.mat` using `Skybox/Panoramic` (lat-long mapping,
   exposure 1.15).
4. **Model remaps** — every OBJ (base + LODs) has its embedded MTL materials remapped to
   the generated `.mat` assets, then re-imports.
5. **Prefabs** — `GameKit/Prefabs/<name>.prefab` for every model (see below).

Because setup is driven by the manifest, **re-running Tools > GameKit > Setup Assets after
switching Built-in ↔ URP ↔ HDRP** re-creates materials with the right shaders for the new
pipeline. Prefabs keep working because material assets are updated in place.

### Shaders per pipeline

| Material kind | Built-in | URP | HDRP |
|---|---|---|---|
| `lit`, `emissive`, `glass` | `Standard` | `Universal Render Pipeline/Lit` | `HDRP/Lit` |
| `pbr` (realistic atlas) | `Standard` (Albedo, Normal Map, Metallic + Occlusion = mask) | `Universal Render Pipeline/Lit` (Base Map, Normal Map, Metallic Map + Occlusion = mask) | `HDRP/Lit` (Base Map, Normal Map, Mask Map) |
| `painted` (unlit atlas) | `Unlit/Texture` | `Universal Render Pipeline/Unlit` (Base Map = atlas) | `HDRP/Unlit` (Color Map = atlas) |
| `fx` (additive, unlit) | `Legacy Shaders/Particles/Additive` (fallback `Sprites/Default`, `Unlit/Transparent`) | `Universal Render Pipeline/Unlit` (Surface Transparent, Blend Additive, SrcAlpha One, ZWrite off, double-sided) | `HDRP/Unlit` (Surface Transparent, Blend Additive, HDR `_EmissiveColor`, ZWrite off, double-sided) |

Emission uses `_EmissionColor` + `_EMISSION` keyword (Built-in/URP) and `_EmissiveColor`
(HDRP); every property write is guarded with `HasProperty`, so a shader that lacks a
property is simply skipped.

## 4. Prefabs

Each prefab is built from the base OBJ and its LOD files:

```
campfire                    (root: Box/Capsule/MeshCollider or none, GameKitPulse)
  LOD0                      the Models/campfire.obj instance (MeshRenderer + MeshFilter)
  LOD1                      Models/LODs/campfire_LOD1.obj instance   (if present)
  LOD2                      ...                                      (if present)
  Light                     Point light for light-emitting props only
```

- **LODGroup** — added to the root only when the model has LODs. Screen-relative
  transition heights are spread linearly from **0.55** (LOD0) to **0.04** (last LOD and
  cull below it): with LOD1+LOD2 → LOD0 0.55, LOD1 ≈ 0.295, LOD2 0.04. Tune on the prefab
  variant if your camera is unusually close/far.
- **Colliders** — driven by the prop's catalog metadata (`collider` in the manifest):

  | `collider` | Component on the prefab |
  |---|---|
  | `box` (default) | `BoxCollider` on the root fitted to the LOD0 renderer bounds |
  | `cyl` / `capsule` | upright `CapsuleCollider` on the root (radius = half the larger footprint side, height = bounds height, centre = bounds centre) |
  | `mesh` / `hull` | convex `MeshCollider` on every base `MeshFilter` of LOD0 (isTrigger when the prop is a trigger) |
  | `none` | no collider (banners, piñatas, decals, FX) |

  **Triggers:** pickups and spinning props (`spin: true`, category `pickup`, or classic
  `coin/gem/star/heart`) get `isTrigger = true` plus the `GameKitPickup` component on the
  root.
- **Lights** — the exporter writes a `light` record for props tagged `light` or `fire`, or
  in category `fx`: colour = the strongest non-unlit emissive material (else `#ffb060`),
  intensity = clamp(0.9 … 3.0, `emissive_strength * 0.55`), range = 3.5 … 9 m from prop
  size, `flicker` = true for fire/`fx` props. On the prefab the light is a child point
  light at the bounds centre lifted by 15 % of half-height, intensity × 1.6, no shadows.
- **`GameKitPulse`** — added to the root of every prefab that has a `light` record: it
  flickers `_EmissionColor` / `_EmissiveColor` on all child renderers and pulses child
  `Light` intensities, so flames and their lights breathe together. Non-fire lamps
  (lanterns, neon signs) get a gentle emission pulse (`emissionAmount` 0.12).

### Runtime scripts (namespace `GameKit`)

`GameKitPickup` (pickups, spinning props):

| Field | Default | Meaning |
|---|---|---|
| `spinDegreesPerSecond` | 90 | rotation speed around `spinAxis` |
| `bobHeight` | 0.1 | vertical bob amplitude (m) |
| `bobSpeed` | 2 | bob frequency |
| `spinAxis` | `Vector3.up` | world-space spin axis |
| `useUnscaledTime` | false | keep spinning while paused |

`GameKitPulse` (flames, lanterns, neon):

| Field | Default | Meaning |
|---|---|---|
| `speed` | 5 | flicker speed (fire 5-9, neon 1.5-3, magic 0.8-2) |
| `emissionAmount` | 0.35 | emission flicker depth (0 steady … 1 fully off) |
| `lightAmount` | 0.45 | child light intensity flicker depth |
| `crackle` | 0.25 | high-frequency noise mixed over the slow flicker |
| `useUnscaledTime` | false | ignore `Time.timeScale` (menus) |

`GameKitSun` (v2.2, on the Directional Light): the sun follows the clock.

| Field | Default | Meaning |
|---|---|---|
| `timeOfDay` | 16.5 | hour 0-24 (6 sunrise, 12 noon, 18 sunset); drag it to move the shadows |
| `dayLengthMinutes` | 0 | real minutes for 24 h in Play mode (0 = the clock stands still) |
| `northDegrees` | 0 | turns the whole sun path around Y |
| `noonElevation` | 62 | sun height at noon (≈62 summer, ≈30 winter) |
| `clouds` | 0 | 0 clear, crisp shadows … 1 overcast, faint soft shadows |
| `maxIntensity` | 1.35 | light intensity at a clear noon |
| `driveAmbient`, `driveFog` | true, false | also tint the trilight ambient (and fog) with the time of day |

It sets the light angle, colour temperature (warm at sunrise and sunset, white at noon),
intensity, soft shadows and shadow strength, and `RenderSettings.sun`. For the best
shadows also raise *Shadow Distance* and *Cascades* in the Quality settings (Built-in) or
the URP asset. The path matches `cinematic.sun_position()` in Python.

`GameKitGrassBender` (v2.2, on the player, NPCs, anything that walks): grass bends
where it walks.

| Field | Default | Meaning |
|---|---|---|
| `radius` | 0.6 | bend radius around the object (m) |
| `strength` | 1 | how far blades are pushed down and away |
| `recoverTime` | 1.6 | seconds the trodden trail takes to spring back (0 = no trail) |
| `trailSpacing` | 0.35 | metres walked between trail points |
| `footOffset` | 0 | height of the contact point relative to the transform (use it if the pivot is not at the feet) |
| `demoCircleRadius`, `demoSpeed` | 0, 1.2 | walk in a circle in Play mode (demo scene) |

Up to 32 contact points (live positions first, then the fading trails) go to the
`GameKit/Grass` shader as global arrays every frame. The shader also sways the blades in
the wind (`_WindStrength`, `_WindSpeed`, `_WindScale` on the material) and colours them
from root to tip (`_BaseColor`, `_TipColor`). Grass models are the `grass_patch` prop (2 x
2 m, tileable): scatter or tile them, they have no collider.

The importer installs `GameKit/Grass` for the active pipeline: it copies
`Editor/ShaderTemplates/GameKitGrass_URP.shader.txt` or `GameKitGrass_BuiltIn.shader.txt`
to `Shaders/GameKitGrass.shader` (the other one never compiles). HDRP gets plain lit grass
without bending. Switch pipelines → run **Tools > GameKit > Setup Assets** again.

All scripts are small, dependency-free (`UnityEngine` only) and safe to delete if you
replace them with your own gameplay code. `GameKitPulse.Capture()` can be called again at
runtime after changing materials.

## 5. Demo scene

**Tools > GameKit > Create Demo Scene** builds `GameKit/GameKit_Demo.unity`:

- a new scene with default lighting replaced by a warm directional key
  (rotation 46, −28, intensity 1.15) and trilight ambient (soft blue sky, neutral equator,
  warm ground);
- every prefab of the kit placed on a grid, **tallest first**, 3.2 m cell, 4 m row gap;
- a ground plane (with the demo `ground_texture` material, else a neutral green-grey
  `gk_ground` material) marked static for GI;
- the demo skybox material (`demo.sky`, else the first skybox) assigned to
  `RenderSettings.skybox`;
- the main camera positioned and aimed to frame the whole grid (near 0.2, far ≥ 200);
- (v2.2) a `GameKitSun` on the directional light at 16:30 - change *Time Of Day* to see
  the shadows move;
- (v2.2) when the kit has a `grass_patch`, a small capsule named *Grass Bender Demo* that
  walks in a circle over it in Play mode, so you can see the grass bend and spring back.

If your kit has no textures/skybox the scene still builds with the neutral ground and
your previous skybox.

## 6. Spec options (`"unity"` block)

```json
"unity": {
  "pixels_per_unit": 100,
  "glb": false,
  "ground_texture": "grass",
  "sky": "sky_sunset"
}
```

- The block only needs to exist: `"unity": {}` uses the defaults. Any truthy value enables
  the export.
- `pixels_per_unit` (100) — PPU for imported sprites.
- `glb` (false) — also write `Models/glTF/<name>.glb` (optimised, `mode: materials`) for
  projects using **glTFast** or another runtime glTF loader. Prefabs are still built from
  the OBJ files; the GLBs are informational/for glTFast users. Leave it off for
  Unity-only projects (smaller folder).
- `ground_texture` — name of a texture set in the same spec used by the demo scene
  ground; `sky` — name of a skybox in the same spec used by the demo scene.
- The top-level spec `title` (plus `genre` and the palette name) is copied into
  `gamekit_unity.json`.
- `--no-unity` on the command line skips the folder for a quick model iteration.
- The Unity folder is a snapshot of the models actually built in that run (`--only`
  produces a folder containing only those models).

## 7. The sample kit (`unity-sample/GameKit`)

The repository ships a finished, self-contained sample built from the cozy starter kit:

| | |
|---|---|
| Models | 24: `cottage, cabin, well, campfire, lantern_post, bench, tea_table, flower_pot, picket_fence, mailbox, garden_plot, bookshelf, fireplace, pine_tree, round_tree, crate, barrel, chest, rock, mushroom, coin, gem, star, heart` |
| Geometry | 13,368 triangles, 38 LOD meshes (LOD1/LOD2), 161 materials (147 lit, 12 emissive, 2 fx) |
| Lights | `campfire` (flicker), `fireplace` (flicker), `lantern_post` (steady emission pulse) |
| Textures | `grass`, `planks`, `roof_tiles`, `moss_stone` (512 px, 5 maps each) |
| Skybox | `sky_sunset` (equirect 1024 × 512) |
| Sprites | `cottage_4dir_sheet` (4 × 160 px), `campfire_iso` (192 px), `chest_8dir_sheet` (8 × 128 px) |
| Size | 153 files, ~7.6 MB |
| Checker | `python3 scripts/check_assets.py unity-sample --quiet` → 0 errors, 0 warnings |

Use it to test your Unity setup in under a minute: copy `unity-sample/GameKit` into
`Assets/`, wait for the prefabs to appear, then run **Tools > GameKit > Create Demo Scene**.

## 8. Advanced

### Writing your own kit from Python

```python
from gamekit3d import unity, textures as T, export3d as X
maps = T.grass(512)
unity.export_unity("out/unity", models={"crate": crate_mesh}, textures={"grass": maps},
                   sprites=[], skyboxes={}, meta={"crate": {"collider": "box", "category": "prop", "tags": []}},
                   pixels_per_unit=100, demo={"ground_texture": "grass", "sky": None})
```

Signature: `export_unity(out_dir, models=None, textures=None, sprites=None, skyboxes=None,
kinds=None, pixels_per_unit=100, palette_name="", glb=False, meta=None, lods=None,
demo=None, genre="", shading="flat", title="")`. `make_3d.py` fills all of these from the
spec. Model names become file names: use lowercase `snake_case`.

### Multiple kits in one project

Each `GameKit` folder has its own `gamekit_unity.json` and writes its materials and
prefabs into its own `Materials/` and `Prefabs/` folders, so two kits with different
palettes can coexist. **Tools > GameKit > Setup Assets** processes every manifest under
`Assets/`; inside one kit, materials that share a name but differ in colour get `_2`,
`_3` suffixes. The `Editor/` and `Runtime/` scripts are identical in every kit: keep only
one copy of each in the project (e.g. from the first kit) so Unity does not report
duplicate class names.

### Editing the importer output

`GameKit/Materials/` and `GameKit/Prefabs/` are generated assets: safe to edit for tuning
(LOD thresholds, collider size, light intensity) as long as you accept that
**Tools > GameKit > Setup Assets** overwrites material properties and rebuilds prefabs.
For permanent changes, tweak the source prop (collider category, emissive strength,
`tags`) and regenerate.

### Playable demo (v2.2)

Add a character and `"unity": {"playable": "<character name>"}` (or `true` for the first
character) to the spec - `examples/playable_demo.json` is a complete one. The kit then
holds `Models/Anim/<name>/` (idle 6, walk 12 and run 10 posed frames of a ~10k-triangle
version of the character) and the importer builds `Prefabs/<name>_Animated.prefab`, a
`GameKitMeshFlipbook` that swaps the frame meshes. It needs no package and works in Built-in,
URP and HDRP. **Tools > GameKit > Create Playable Demo** writes `GameKit_Playable.unity`:

- the character on a `CharacterController` with `GameKitPlayerController` (WASD / arrows,
  Shift run, Space jump; camera-relative; walk/run speeds taken from the clips so the feet
  do not slide) and `GameKitGrassBender`;
- a 14 x 14 m field of `grass_patch` tiles (if the kit has grass), the kit's other props in
  a ring around it, the demo ground texture and skybox;
- `GameKitSun` on the directional light running a 4-minute day from 09:30;
- the main camera with `GameKitFollowCamera` (right mouse to look, wheel to zoom, it pulls
  in when a wall is behind it) and `GameKitDemoHUD` (help text; T / Shift+T one hour on /
  back, C clouds, P pause the day, H hide).

The scripts read the old Input Manager or, when the project uses only the new Input System
package, `Keyboard.current` / `Mouse.current`. They are a starting point for your own game:
keep the prefab and swap the controller, or keep the controller and replace the flipbook
with an Animator once you import the skinned GLB.

Spec keys in `"unity"`: `playable` (name or `true`), `animated` (`true` or a list of
character names: flipbook frames for more characters), `anim_cell` (0.036 m; smaller =
more detail and bigger files, about 0.7 MB per frame at the default).

### Characters (v2.2)

Characters from the `characters` spec list become prefabs from their static OBJ (A-pose,
capsule collider). For animation, export with `"unity": {"glb": true}` and import
`Models/glTF/<name>.glb` with glTFast: it brings the skeleton (Unity Humanoid / Mixamo bone
names) and the `idle`, `walk` and `run` clips. Set the rig to Humanoid to retarget your own
animations. See [characters.md](characters.md).

### glTFast / runtime GLB

Set `"glb": true` in the unity block. Load `Models/glTF/<name>.glb` with glTFast at
runtime or from Addressables; the GLBs keep per-material PBR factors, HDR emissive
strength and additive unlit FX, so they look like the prefabs. Do not use both the OBJ
prefab and the GLB for the same object.

## 9. Limitations & troubleshooting

| Symptom | Cause / fix |
|---|---|
| No `Prefabs/` folder after import | The scripts compiled after the manifest imported. Run **Tools > GameKit > Setup Assets**. Check the Console for compile errors (another class named `GameKitImporter` in the project?) |
| Materials are pink | The active pipeline changed after setup, or a shader is missing. Run **Tools > GameKit > Setup Assets** again. HDRP projects need HDRP Lit / Unlit shaders installed |
| Prefab has flat white/grey parts | Materials were not remapped (model imported before materials existed) → run **Setup Assets** |
| Additive FX look wrong in Built-in | Built-in uses the legacy `Legacy Shaders/Particles/Additive` shader (`_TintColor` is set by Setup). If your Unity version renders it unexpectedly, switch the FX material to `Particles/Standard Unlit` with Rendering Mode = Additive |
| FX cards look opaque in URP | URP Unlit needs Surface = Transparent + Additive; Setup sets `_Surface`, `_Blend`, blend factors and keyword. Re-run Setup; check for a material variant override |
| Lights are too strong / weak | Point light intensity is manifest intensity × 1.6. Edit the `Light` child or reduce `emissive_strength` in the prop and regenerate |
| LOD pops visibly | Adjust the `LODGroup` thresholds on the prefab variant, or disable LODs for tiny props with `"lod": false` |
| `MeshCollider` error "not readable" | Run **Setup Assets** in a kit that uses `mesh`/`hull` colliders: it sets `isReadable` on `Models/` and re-imports |
| Sprites not sliced | The importer slices sheets via the `spritesheet` property; if your Unity version dropped it, slice in the Sprite Editor: Grid By Cell Size, frame size from `gamekit_unity.json` |
| Demo scene only shows one kit | Create Demo Scene uses the first `gamekit_unity.json` found. Drag prefabs from the other kit's `Prefabs/` folder manually |
| Skybox looks stretched | The texture must be the 2:1 equirect `<sky>_equirect.png`; the `Skybox/Panoramic` material is set to lat-long mapping (do not switch mapping) |
| Characters / custom animation | GameKit is static props + scripted spin/bob/flicker. Add rigs and Animators in Unity after import |

**Not included:** FBX, animation clips, rigs, terrain tools, navmesh, baked lightmaps,
URP/HDRP render-pipeline assets (the project must already use URP/HDRP). The importer
generates lightmap UVs and sets meshes static-friendly, but baking is left to Unity.

## 10. Delivery checklist

1. `check_assets.py <out> --quiet` reports 0 errors, 0 warnings (INFO is fine).
2. `unity/GameKit/` contains `gamekit_unity.json`, `README_UNITY.txt`, `Editor/`,
   `Runtime/`, `Models/`, `Textures/`, `Skybox/`, `Sprites/` (if any) and `Models/LODs/`
   (if any LODs).
3. Demo `ground_texture` and `sky` names exist in the same kit if the spec sets them.
4. Tell the user in one or two steps: *drag `GameKit` into `Assets/` → prefabs appear in
   `GameKit/Prefabs` → Tools > GameKit > Create Demo Scene*.

See also: [3d-guide.md](3d-guide.md) · [optimization.md](optimization.md) (Unity import
settings summary) · [engine-export.md](engine-export.md)
