# Design process (3D): from brief to delivery

A professional 3D artist does not start with a cube; they start with the player's camera,
the genre contract and one hero image, then build the smallest set of props that sells
that image and plays well. This playbook is the loop behind every example kit in
`examples/` - follow it for any 3D request, from one prop to a full starter kit with
key art and a Unity folder.

| Step | Output | Main tools |
|---|---|---|
| 1. Read the brief | genre, camera, platform, engine, deliverables, mood | this page |
| 2. Pick the genre playbook | perspective, vocabulary, look | [genres/](genres/README.md) |
| 3. Plan the set | role list, budgets, texture/skybox/art list | [prop-catalog.md](prop-catalog.md) |
| 4. Lock the look | palette, emissive rule, material language | [art-direction.md](art-direction.md) |
| 5. Model | spec models / custom `Kit` prop | [3d-guide.md](3d-guide.md) |
| 6. Stage & light | art entries / key art | [cinematic.md](cinematic.md) |
| 7. Review | critique fixed | checklist below |
| 8. Check & deliver | clean folder + Unity steps + message | [optimization.md](optimization.md), [unity-guide.md](unity-guide.md) |

---

## 1. Read the brief

Extract (or decide) these seven facts before writing anything:

| Fact | Why it matters | If the user didn't say |
|---|---|---|
| **Genre** | decides camera, proportions, glow, preset | infer from the game description; if truly unknown use `classic` |
| **Camera** | top-down MOBA vs first-person FPS vs third-person cozy changes what detail is visible | from the genre playbook |
| **Platform** | mobile → fewer triangles, 512 px textures, LODs on; PC → 1024 px, richer hero props | assume mobile-friendly (it also looks fine on PC) |
| **Engine** | Unity → `"unity"` block; Godot/Unreal/web → GLB; Roblox → OBJ | if Unity (or "Unity-compatible") add the unity block |
| **Deliverables** | props only, starter kit, scene, key art, sprites/icons, textures, skybox, Unity folder | a starter kit: 12-20 props + 2-3 textures + skybox + 1-3 key art + Unity folder |
| **Mood / references** | adjectives and mechanics, never a copy | the genre's default palette and preset |
| **Scope** | 1 prop or 60? | 15-25 models is the sweet spot for one run |

**References are translated, not copied.** "Like *that* game's art" means "warm low sun,
chunky silhouettes, saturated accents, readable at 200 m" - then design originally. See
[Originality](#originality).

Write the assumptions in a single line at the start of the delivery message ("Cozy
village kit, golden-hour light, 20 props, mobile-friendly, Unity folder included").

## 2. Pick the genre playbook

Read the matching playbook from [genres/README.md](genres/README.md) - each one lists the
perspective, the prop vocabulary, what makes the genre read, staging recipes and budgets:

| Genre | Playbook | One-line design contract |
|---|---|---|
| Cozy | [genres/cozy.md](genres/cozy.md) | warm, rounded, hand-sized details, golden-hour calm |
| FPS | [genres/fps.md](genres/fps.md) | functional silhouettes, cover readability, military palette, hazard accents |
| RPG | [genres/rpg.md](genres/rpg.md) | vertical landmark architecture, ornate gold/stone, magic glow |
| MOBA / BR | [genres/moba.md](genres/moba.md) | top-down readable team colours, chunky bases, lane/jungle rhythm |
| Horror & Survival | [genres/horror.md](genres/horror.md) | wrong silhouettes, decay, cold fog, tiny warm lights, restraint |
| Puzzle | [genres/puzzle.md](genres/puzzle.md) | 1 m grid discipline, clean colour-coded states, crisp glowing logic |
| Rhythm | [genres/rhythm.md](genres/rhythm.md) | stage spectacle, neon pink/cyan, bloom discipline, truss/speaker scale |
| Party / Social Deduction | [genres/party.md](genres/party.md) | toy-like proportions, bright saturated colours, tabletop centres |
| Classic | [genres/classic.md](genres/classic.md) | friendly low-poly primitives, candy palette, studio lighting |

Borrowing support props from another genre is normal (a cozy `well` in an RPG plaza, an
FPS `sci_fi_wall` in a horror bunker); never mix two palettes - see
[genres/README.md](genres/README.md#mixing-genres).

## 3. Plan the set

**A kit is a vocabulary, not a pile of props.** Cover these roles, then stop:

| Role | Count | Examples (catalog) |
|---|---|---|
| Landmark / hero | 1-2 | `cottage`, `castle_tower`, `rpg_fountain`, `moba_tower`, `nexus_crystal`, `mausoleum`, `dead_tree`, `stage_truss`, `photo_booth`, `meeting_table` |
| Modular / repeated | 2-4 | `pipe_tile`, `tetromino`, `sci_fi_wall` + `sci_fi_floor`, `moba_lane_tile` + `moba_river_tile`, `moba_wall`, `picket_fence` |
| Gameplay interactables | 3-5 | `chest`, `rpg_chest`, `lever`, `pressure_plate`, `goal_pad`, `loot_crate_br`, `airdrop_crate`, `ballot_box`, `trivia_buzzer` |
| Pickups (trigger + spin) | 1-4 | `coin`, `gem`, `star`, `heart`, `potion`, `rpg_key`, `energy_orb`, `med_pack_br`, `ammo_box` |
| Obstacles / cover | 2-4 | `barricade`, `sandbags`, `tire_stack`, `wooden_spikes`, `ice_block`, `moba_bush`, `rock`, `vent_grate` |
| Light & FX architecture | 2-3 | `campfire`, `lantern_post`, `fireplace`, `rpg_torch`, `horror_lamp`, `portal_gate`, `portal_ring`, `rune_circle`, `jump_pad`, `spawn_beacon`, `spotlight`, `disco_ball` |
| Set dressing (small) | 3-6 | `mushroom`, `bush`, `flower_pot`, `crate`, `barrel`, `bench`, `candle_cluster`, `hanging_cage`, `dice`, `meeple_token`, `guitar` |
| Ground | 1 texture set + optional tile props | textures `grass`, `floor_tiles`, `hex_floor`, `cobblestone`; tiles `moba_lane_tile`, `pipe_tile` |

The shipped starter kits follow this (see `examples/genres/*.json`): cozy 20 models /
14,850 tris, fps 19 / 12,116, rpg 23 / 23,674, moba 21 / 24,028, horror 20 / 28,730,
puzzle 28 / 29,888 (including state variants), rhythm 18 / 39,738, party 18 / 38,260.

**Budget the run before modelling:**

- **Triangles:** sum the budget classes ([optimization.md](optimization.md)). A kit of
  20 props typically sits around 15-30k base triangles (stage and party kits with large
  rigs can reach ~40k). Do not design five `large` landmarks at once; one hero + mediums
  + smalls reads better and runs faster.
- **Materials:** keep material names role-based (`wall`, `roof`, `wood`, `glow`) so
  they merge across props in Unity.
- **Textures:** 2-5 sets per kit, 512 px for mobile, 1024 px for the ground set.
  One 1024 set is ~4-6 MB, so a kit's `textures/` folder stays 2-11 MB.
- **Skybox:** exactly one per kit from `T.SKY_PRESETS` matching the art preset.
- **Art:** 1 hero scene (1280 x 720) + 1-2 detail/shot variants (960 x 540) is enough
  for a delivery; a gallery should not need more than 3-5 images.
- **Sprites:** only if the engine needs icons/2D fallbacks (3 is typical: one 4-direction
  sheet, one iso sprite, one 8-direction sheet).
- **LODs:** on for any kit (auto-skips tiny props).

Write the plan as the spec itself - the `models` list *is* the plan. Keep the spec file
next to the output; it is the source of truth for regeneration and revisions.

## 4. Lock the look

- **Palette:** start from the genre default (`"genre"` does it for you). Recolour props
  through palette keys (`wall`, `roof`, `wood`, `glow`), never by editing hexes in the
  model. If the game has a brand palette, pass `palette_data` with the same shape as a
  `palettes.json` entry (`colors`, `ui`, `bg`, `ink`) and reuse semantic keys; missing
  colours fall back to the semantic table.
- **Emissive discipline:** one or two glow colours per prop and per scene (fire = warm
  `glow`/`ember`; magic = `arcane`; rhythm = pink/cyan; MOBA = team colour). Glow marks
  the interactive or focal thing - if everything glows, nothing does.
- **Material language:** one roughness band per material family so the whole kit feels
  made of the same stuff: wood/stone/bark 0.82-0.95, painted/plastic 0.4-0.6, cloth 0.9,
  metal 0.3-0.5 with `metallic` 0.8-1.0, glass 0.08-0.2, gems 0.1-0.2.
- **Shading:** `flat` (default) for the crisp low-poly look; `smooth` only when the kit
  is dominated by organic curved shapes (spheres, capsules, tubes). Do not mix within
  one spec unless the contrast is intentional (e.g. smooth gem in a flat-shaded chest).
- **Detail hierarchy:** every prop should have one big shape, 2-4 medium shapes and
  optional small accents. If a small accent is under ~2 cm at game distance, drop it.

## 5. Model

### Fast path: catalog props + variants

1. List the props with `python3 scripts/make_3d.py --list <genre>` (or read
   [prop-catalog.md](prop-catalog.md)).
2. Place them in `models` with `at`, `rotate`, `scale`; group multi-prop pieces into
   `"prop": "scene"` entries with a `name`.
3. Use kwargs for variation instead of new geometry: `gravestone(variant="cross")`,
   `moba_tower(team="red")`, `loot_crate_br(rarity="legendary")`,
   `pipe_tile(shape="corner")`, `tetromino(shape="I", color="blue")`,
   `dead_tree(seed=3)`, `puzzle_shape(shape="hexagon", color="purple")`,
   `meeple_token(color="green")`, `dice(size=0.6)`.

### Custom path: build with `Kit`

Use a custom prop when the catalog misses a gameplay-critical shape or when a prop must
be reusable with different sizes/colours. Write a small Python function (or proto-spec
first, then promote) in this order:

1. **Blockout** - boxes/cylinders at final dimensions, base at y = 0, front +Z. Check
   the silhouette at 320 px before adding anything.
2. **Silhouette pass** - taper, overhang, lean, asymmetrical elements (a crooked chimney,
   a torn awning, one missing plank). Symmetry is for man-made containers; asymmetry
   makes props feel designed.
3. **Secondary shapes** - bevels on the big edges (0.02-0.05 m), trims, legs, handles,
   straps, a base/foundation. Fold any shape that repeats (boards, studs, rungs) into a
   loop over `Kit`.
4. **Identity details** - the one or two features that tell the story: sign, window,
   latch, emblem, crack, moss patch, candle. Put them where the genre camera looks
   (front + top for third-person, top for MOBA, eye level for FPS).
5. **FX** - emissive material on small parts, `add_flame` for fire, `add_halo` for glow,
   `k.fx` cards for portals/runes/beams. Check the total glow is 1-2 colour families.
6. **Finish** - name materials by role, `k.merge("prop_name")`, render with
   `render.render(mesh, 512)` and look at it from two angles.

```python
from gamekit import Palette
from gamekit3d import mesh as M, props as P

def shrine(palette=None, roof="terracotta", glow="glow"):
    k = P.Kit(palette)
    k.box("plinth", "stone", 1.1, 0.18, 1.1, at=(0, 0, 0), bevel=0.03)
    k.box("plinth_top", "stone_dark", 0.9, 0.08, 0.9, at=(0, 0.18, 0), bevel=0.02)
    k.box("body", "cream", 0.62, 0.9, 0.62, at=(0, 0.26, 0), bevel=0.03)
    k.box("lintel", "wood_dark", 0.74, 0.07, 0.74, at=(0, 1.12, 0), bevel=0.015)
    k.wedge("roof", roof, 0.74, 0.3, 0.78, at=(0, 1.19, 0), roughness=0.75)   # lean-to roof
    k.prism("emblem", "gold", M.star_outline(0.13), 0.04, at=(0, 0.8, 0.31),
            roughness=0.35, metallic=0.9)
    k.fx(M.disc(0.24, 20), "fx_glow", glow, at=(0, 0.8, 0.365), rot=("x", 90),
         alpha=0.45, strength=2.8)
    return k.merge("shrine")

mesh = shrine(Palette("cozy"))          # 240 triangles, 1.49 m tall, pivot on the floor
```

Note how every part is placed by its real dimensions: plinth 1.1 m wide at y = 0, body on
top of it at y = 0.26 (0.18 + 0.08), roof at y = 1.19. `wedge` shapes are centred in X/Z
and rise toward +X, and the `fx` disc is turned upright with `rot=("x", 90)` so it faces
the front.

**Scale cheats that make models read better:** exaggerate the hero features (slightly
oversized doors, windows, padlocks, coins); keep human-scale anchors (door 2 m, fence
0.9 m, crate 1 m, character 1.7 m); make pickups bigger than real (coin 0.7 m diameter)
because they are read at distance; thicken thin parts (posts ≥ 6-8 cm) so they survive
LODs and rasterisation.

**Geometry hygiene:** everything sits on y = 0 (use `at` with y = 0 for the base part),
no coplanar overlapping faces (offset decals by 1-2 cm), outward CCW winding (the
primitives and Kit handle this - only custom `quad`/`tube` paths need care), no
zero-area triangles.

## 6. Stage and light

Model quality is half the result; staging and light are the other half. For each art
entry:

1. **Choose the preset** from the genre playbook (usually the genre default) and keep it
   for the whole series; use one *alternate* preset only for a deliberate second mood
   (e.g. cozy `golden_hour` village + `dusk` campfire).
2. **Place the hero** near the centre, slightly off-axis, and build depth: tall
   silhouettes behind, medium props flanking at 0.6-1.5 m, small props in the foreground
   at the hero's feet. Rotate props 5-30° off-axis.
3. **Ground the scene** - either the renderer's studio floor works (default), or add a
   floor/tile prop. Floating props look like a bug; lift something only for a reason.
4. **Choose the camera**: establishing shots `pitch` 10-14 (horizon and sky visible);
   product/tabletop shots `pitch` 18-34. `margin` 0.04-0.08 for hero frames, 0.1-0.14
   for line-ups.
5. **Iterate cheap:** 480 x 270, `ss` 1, `--only`/`--no-art` for models. Render the final
   at 1280 x 720 (`ss` 2) or 960 x 540 for gallery frames.
6. **Look at it.** If the frame does not have a clear focal point, remove props rather
   than add them.

Mini brief - horror chapel key art:

```json
{"name": "horror_chapel", "preset": "horror", "width": 960, "height": 540,
 "pitch": 11, "margin": 0.035,
 "items": [
   {"prop": "mausoleum", "at": [0, 0, -1.6], "rotate": 8},
   {"prop": "dead_tree", "at": [-2.7, 0, -0.5], "rotate": 35, "seed": 4},
   {"prop": "gravestone", "at": [-1.15, 0, 1.5], "rotate": -14, "variant": "cross"},
   {"prop": "gravestone", "at": [0.95, 0, 1.75], "rotate": 18, "variant": "round"},
   {"prop": "candle_cluster", "at": [0.15, 0, 1.05]},
   {"prop": "iron_fence", "at": [2.2, 0, 0.85], "rotate": -28, "scale": 0.85}
 ]}
```

All six names are real horror props (`make_3d.py --list horror`): hero architecture behind,
a framing tree, two tilted gravestones, one tiny warm light, one foreground element. Check
the same layout at 480 x 270 first; if the mausoleum gets lost behind the tree, move the
tree 0.5 m outward rather than changing the preset.

## 7. Review like an art director

Before running the checker, look at the render, the contact sheet and every art frame
and ask:

| Check | Pass condition | If it fails |
|---|---|---|
| **Silhouette** | each prop is recognisable as a solid black shape | simplify, exaggerate the main shape |
| **Read at distance** | the prop type and its function are clear at 128-256 px | remove micro-detail, enlarge the identity feature |
| **Scale** | against door 2 m / crate 1 m / fence 0.9 m | fix dimensions in code, not by scaling scenes |
| **Palette unity** | all pieces share the palette; no stray saturated hue | recolour via palette keys |
| **Emissive hierarchy** | one focal glow per frame; bulbs read as bulbs | reduce strengths/colours |
| **Value contrast** | hero separates from background by value | change palette slot or lighting preset |
| **Grounding** | bases sit on y = 0, contact shadows visible | raise/lower props, add floor |
| **Composition** | clear focal point, depth layers, nothing cut off | restage, change margin/pitch |
| **Consistency** | same shading, roughness family, outline/bevel size across props | unify material parameters |
| **Originality** | no recognisable character/logo/building from an existing game | redesign the distinctive feature |

Common critiques and fixes:

| Critique | Fix |
|---|---|
| "Looks like plain primitives" | add the 4-6 secondary shapes and one asymmetry per prop; bevel the biggest edges |
| "Too noisy / busy" | fewer props in frame, fewer glow colours, remove sub-2 cm details |
| "Flat lighting, toy-like" | pick a preset with raking light (`epic`, `dusk`, `golden_hour`), add a rim-friendly silhouette, add a ground prop |
| "Too dark" | brighter preset (`puzzle_clean`, `cozy`), raise `exposure` 1.05-1.2, add emissive accent |
| "Neon blown out" | lower `bloom` to 0.25-0.35, lower emissive strength on large faces |
| "Props float / sink" | check `at` y values = 0; `mesh.to_floor()` for raw custom meshes |
| "Scene looks like a catalogue" | rotate props 5-30°, cluster in depth, overlap silhouettes, vary scale 0.9-1.15 |

## 8. Check, optimize, deliver

1. **Run the checker:** `python3 scripts/check_assets.py <out> --quiet`. Fix every ERROR
   and WARN. INFO lines are hints: `> 5000 triangles` on hero props, `> 8 materials` on
   complex props, "lowest point at y=…" on hanging props (chandeliers, banners) are
   expected. Details of every rule: [optimization.md](optimization.md).
2. **Optimize to the platform:** LODs on, palette mode for spammy mobile pieces, 512 px
   textures for mobile, `"glb": false` in Unity when GLBs aren't needed.
3. **Verify the Unity folder** if the spec has `"unity"`: manifest + scripts + prefabs
   inputs are checked by `check_assets.py`; the folder can be dropped into `Assets/`
   as is.
4. **Deliver with a short, concrete message** (Turkish or the user's language):

   > **Cozy Village Starter Kit** hazır - `out/cozy/` (ve `unity/GameKit/`).
   > 20 model (14.850 üçgen, otomatik LOD'lu), 5 PBR doku seti, gün batımı skybox'ı,
   > 3 sprite, 3 sinematik görsel (`art/`), Unity için hazır `GameKit` klasörü.
   > Palet: `cozy` · Işık: `golden_hour` · Unity: `GameKit` klasörünü `Assets/` içine
   > sürükle → prefab'lar `GameKit/Prefabs` içinde → **Tools > GameKit > Create Demo
   > Scene**. Kontrol: `check_assets.py` 0 hata / 0 uyarı.
   > Varsayımlar: mobil dostu doku boyutları, flatshaded low-poly stil.

   Then mention anything you approximated or left out (e.g. "no character models - this
   is a props/environment kit", "textures are 512 px for mobile").
5. **Keep the spec.** The user can re-run `make_3d.py my_spec.json` after edits; keep
   custom prop code in a `.py` next to the spec if you wrote any.

## Decision tables

| Question | Choose |
|---|---|
| Catalog prop or custom? | catalog first; custom when the shape is gameplay-critical or must be parameterised |
| `mode: "materials"` or `"palette"`? | materials by default; palette for mobile/spam sets of solid-colour props (no FX/glass) |
| `flat` or `smooth` shading? | flat for 90 % of low-poly; smooth for organic/rounded kits |
| Which preset? | genre default; alternate only for a deliberate second mood |
| 16:9 or other aspect? | 1280x720 hero; 960x540 gallery; 1080x1350 / 1024x1024 posters |
| Textures: how many? | 2-3 sets for a focused kit, up to 5 for a full starter kit; ground set 1024, others 512 |
| LODs? | on for kits and anything spawned in numbers; off only for test builds |
| Sprites? | when the game needs icons / 2D fallbacks / sprite-based mode; 160-256 px |
| Unity GLB too? | only if the project uses glTFast or another runtime glTF loader |

## Anti-patterns

- **Designing from the model instead of the camera.** Top-down MOBA props need bold
  top-down colour blocks, not side-view ornament; FPS props need eye-level silhouettes.
- **Sprinkling every colour of the palette.** 3-5 colours per prop, 1-2 accents.
- **Glow everywhere.** Emissive is a hierarchy tool, not decoration.
- **Uniform density.** Big shapes, medium shapes, small accents - not the same detail
  everywhere.
- **Duplicating a prop with 5° rotation as "variation".** Vary colour, scale, seed or
  a variant kwarg instead.
- **Delivering without looking at the render.** Always render and view before shipping.
- **Delivering the output folder without telling the user the Unity steps.**
- **Copying a named game's look.** See below.

## Originality

Use generic genre vocabulary: cottages, wells, crates, swords, towers, stages, dice,
gravestones, portals. Never reproduce a specific game's characters, creatures, logos,
icons, distinctive buildings, weapons or UI, and never name props after games or brands
(no "portal-style companion cube", no "battle bus", no named mascots). If the user asks
for "a character from X" or "exactly like Y", explain that you can design an original
piece in the same genre with similar *mechanics* and *mood*, and do that.

See also: [genres/README.md](genres/README.md) · [prop-catalog.md](prop-catalog.md) ·
[cinematic.md](cinematic.md) · [optimization.md](optimization.md) ·
[unity-guide.md](unity-guide.md) · [3d-guide.md](3d-guide.md)
