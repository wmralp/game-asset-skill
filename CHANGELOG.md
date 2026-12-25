# Changelog

Sürümler / versions follow [Semantic Versioning](https://semver.org/).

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
