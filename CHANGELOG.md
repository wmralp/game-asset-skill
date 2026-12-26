# Changelog

Sürümler / versions follow [Semantic Versioning](https://semver.org/).

## 2.3.0 - 2026-12-26

### Yeni / Added
- **Realistic PBR style** (`"style": "realistic"`, `make_3d.py --style realistic`,
  `gamekit3d/realistic.py`, guide `references/realistic.md`): every model gets a baked
  atlas with material-aware detail - wood grain with rings and knots along each piece,
  cut stone and natural rock, brick, roof tile rows with moss, brushed and rusted metal,
  woven cloth, leaves, soil and plaster - plus edge wear, grime in corners, ground dirt,
  colour variation and baked ambient occlusion. Writes albedo, normal, ORM and a Unity
  mask map; LODs get their own half-size maps. Sci-fi and machine props get painted
  metal panels.
- GLB export of PBR maps (normal, metallic-roughness, occlusion) with **tangents**; OBJ
  `.mtl` with the maps beside it.
- Unity importer: `pbr` materials (albedo, normal map, mask map) for Built-in, URP and
  HDRP, with correct texture import settings.
- Key art and previews show realistic models with their normal and ORM maps.
- `gamekit3d/audio.py`: procedural footstep (grass, stone, wood, gravel), landing, wind,
  bird and cricket sounds as WAV.
- Example `examples/realistic_village.json`; smoke test covers a realistic model.

### Düzeltmeler / Fixed
- `check_assets.py` no longer warns that PBR maps touch the image edge.

## 2.2.0 - 2026-12-26

### Yeni / Added
- **Characters** (`gamekit3d/characters.py`, `"characters"` spec list): rigged, animated
  humanoids in 8 archetypes and 4 body styles (realistic, heroic, stylized, chibi), built
  from signed-distance anatomy (new `gamekit3d/sdf.py`, surface nets) with a face on real
  head proportions, layered outfits, hair, beards and held props. 22-bone skeleton with
  Unity Humanoid / Mixamo names, skin weights, `idle`, `walk` and `run` clips. Skinned GLB
  export (`JOINTS_0`/`WEIGHTS_0`, inverse bind matrices, animations), static OBJ, sprite
  sheets (`walk_sheet`), `pose()`. Guide `references/characters.md`.
- **Quality levels** `draft | standard | high | ultra` for key art and characters
  (`"quality"` in a spec or art entry, `make_3d.py --quality`): supersampling, shadow-map
  size, soft shadows, ambient occlusion, light-ray steps.
- **Cinematic effects:** `rays` (god rays), `flare`, `streaks` (anamorphic), `mist`
  (ground mist), `ao` (SSAO), `look` (7 film looks); smooth shading for organic meshes.
- **Camera clips:** `cinematic.clip()` and `"clip"` art entries write animated WebP/GIF
  with `orbit`, `dolly`, `crane`, `push_in`, `reveal` and `timelapse` moves.
- **Physical sun:** `time_of_day`, `sun_az`, `sun_el`, `clouds` set the sun direction,
  colour temperature, strength, sky and ambient; contact-hardening soft shadows (PCSS)
  and a wider shadow map for low suns (`soft_shadows` to force on/off).
- **Interactive grass:** `grass_patch` prop (tileable, `bend=` for trodden paths in
  renders); Unity `GameKitGrassBender` (bends grass around the player with a fading trail)
  and the `GameKit/Grass` shader for URP and Built-in, installed by the importer for the
  active pipeline, with wind sway.
- **Unity `GameKitSun`:** directional light that follows the time of day (angle, colour
  temperature, intensity, soft shadows, ambient), used by the demo scene; the demo also
  adds a grass-bending walker when the kit has grass.
- **Playable Unity demo:** `"unity": {"playable": "<character>"}` writes idle/walk/run flipbook
  frames (`Models/Anim/`, ~10k triangles each, `anim_cell`), the importer builds
  `<name>_Animated` prefabs (`GameKitMeshFlipbook`, no package needed) and
  **Tools > GameKit > Create Playable Demo** builds a walkable scene: `GameKitPlayerController`
  (WASD, Shift run, Space jump, old and new Input System), `GameKitFollowCamera`,
  `GameKitDemoHUD` (time-of-day keys), a grass field that bends under the player and a
  4-minute day. Example `examples/playable_demo.json`.
- Example `examples/cinematic_village.json`.

### Düzeltmeler / Fixed
- Roof gaps: gable roofs are two slabs that share the ridge exactly, plus a gable fill
  under the roof (cottage, cabin, well, quest board, mausoleum); the cottage and cabin
  roofs now cover the full wall depth; the cabin porch roof meets the wall.
- New `Kit.gable()` helper for gap-free roofs in custom props.

## 2.1.0 - 2026-12-25

### Yeni / Added
- **Hand-painted stylized 3D** (`"style": "painted"` or `--style painted`): every model is
  baked into a painterly colour atlas (warm light / cool shadow, soft value bands, broken
  edge highlights, cavity lines, ground gradient, brush strokes, slightly wonky shapes).
  Works with all 160 catalog props and every genre. New module `gamekit3d/painted.py`,
  guide `references/hand-painted.md`, example `examples/painted_world.json`.
- Painted models keep their FX, glass and emissive parts as real materials, so flames and
  lamps still glow in the engine and in key art.
- Painted textures (`PT.paint_texture`), still seamless.
- Painted LODs: each LOD is decimated from the unpainted mesh and gets its own half-size atlas.
- GLB: embedded atlas + `KHR_materials_unlit`; OBJ: `<name>_painted.png` + `map_Kd`.
- Preview renderer and cinematic key art sample the painted atlas.
- Unity: new material kind `painted` (URP Unlit / HDRP Unlit / `Unlit/Texture`, or Lit with
  `"unlit": false`), import settings for painted atlases, painted LOD materials.
- `tests/smoke_test.py`: one-minute self-test of the 2D and 3D pipelines.
- `VERSION` and this changelog.

### Düzeltmeler / Fixed
- `make_3d.py --only` no longer stops when a sprite points at a model that was left out.
- `Mesh.weld` keeps UV seams (only merges corners that share a UV too); `Mesh.copy` keeps
  baked textures.
- OBJ UVs are written with the OBJ origin (bottom-left).
- `check_assets.py`: the seam check also accepts textures with strong but legitimate inner
  edges (bricks, planks); painted atlases are not flagged as clipped art; Unity manifests
  with painted materials are checked for their texture.

## 2.0.0

Alp's update: 160 low-poly props in 9 genres (cozy, FPS, RPG, MOBA / battle royale, horror &
survival, puzzle, rhythm, party / social deduction, classic), `Kit` builder, emissive FX
(flames, halos, portals, neon), automatic LODs, 16 PBR texture sets, 9 skyboxes, cinematic
key-art renderer with 14 presets, genre playbooks and starter specs, `GameKitPulse`, a much
larger Unity importer (LODGroups, lights, pipelines, demo scene) and a bigger Unity sample.

## 1.0.0 - 2026-12-22

First public version: 2D asset kit (blocks, icons, UI, backgrounds, FX, pixel art, app
icons), 3D low-poly props, PBR textures, skyboxes, sprites and the Unity `GameKit` folder.
