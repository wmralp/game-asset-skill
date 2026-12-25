# FPS / tactical shooter - `fps`

![FPS outpost hero](../../../docs/genres/fps.png)

*Gunmetal, hazard yellow, sandbags and hard-surface sci-fi modules.*

First-person shooters with modern or near-future settings. The player sees weapons at
arm's length and cover at knee height, so **silhouettes, hard-surface panel lines and
hazard accents** carry the whole genre.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `fps` | `noon_tactical` (dusk for moody outposts) | `day` | 32° / 16° | `examples/genres/fps.json` |

Tactical modern / sci-fi shooter: `gunmetal` `#3A404B`, `steel` `#A7AFBA`, `iron`
`#4A505C`, `olive` `#5B6B44`, `hazard` `#F2C230`, `concrete` `#9C9C98`, `sand` `#C2A878`,
`rust` `#8B4A2B`, glow accent `#FF5A3C` (red-orange). One hot signal colour (hazard yellow
or glow orange), everything else desaturated.

## What the genre needs

- **Weapon silhouettes** readable in first person: distinct stock, magazine, barrel and
  optic shapes; rails, vents, muzzle brakes and glowing sight dots at a 0.95 m length.
- **Modular 2 m kit pieces**: `sci_fi_wall`, `sci_fi_door` and `sci_fi_floor` snap on a
  2 m grid with 2.6 m wall height, so a corridor can be assembled from copies.
- **Cover language**: jersey barriers, sandbags, crates, tyre stacks - readable at a
  glance and low enough to crouch behind (~1 m).
- **Readable pickups**: ammo, medkits, supply crates, grenades must pop against tan
  concrete; use colour blocking (cream + red cross, olive + hazard band) rather than glow.

## Prop vocabulary (19 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Weapons | `fps_rifle`, `fps_pistol`, `fps_shotgun`, `grenade` | small / tiny; `box` (`grenade` capsule) |
| Modular sci-fi kit | `sci_fi_wall`, `sci_fi_door`, `sci_fi_floor` | small / small / tiny; `box`, `box`, `mesh` |
| Cover | `barricade`, `sandbags`, `tire_stack` | tiny / tiny / medium; `box`, `box`, `cyl` |
| Pickups & loot | `ammo_crate`, `ammo_box`, `medkit`, `supply_crate`, `explosive_barrel` | small / tiny / tiny / small / small |
| Devices | `turret`, `drone`, `jump_pad`, `fps_target` | small / medium / tiny / small |
| Good neighbours to borrow (other genres, recoloured) | `watchtower`, `generator`, `locker`, `workbench`, `tent` from `horror`; `moba_wall` as a stone barricade | run them with `"genre": "fps"` so they pick up the `fps` palette |

Recolour by args: `fps_rifle(body, accent, grip, glow)`, `sci_fi_wall(body, panel, accent,
glow, width, height)`, `sci_fi_door(team=...)`, `turret(team=...)`, `medkit(cross=...)`,
`explosive_barrel(color, accent)`.

## What makes it read as FPS

- **Hard-surface shapes**: bevelled boxes (0.015-0.025 m), layered plates, inset panels,
  bolts, rails, handles, vents, hazard chevrons, small light strips. Every large face gets
  a secondary plate or trim line so it never looks like a plain cube.
- **Weapon anatomy**: a gun is receiver + barrel (thin rod) + thicker muzzle + magazine +
  grip angled back ~16° + stock, with an optic on a rail. Keep parts visually distinct in
  colour (dark body, steel accents, one glow).
- **Materials**: metals `metallic` 0.5-0.9 and roughness 0.3-0.5; polymers/wood 0.8-0.9;
  rubber `dark`; hazard bands are `roughness` 0.5 and emissive only when active.
- **Emissive**: tiny and purposeful - sight dots, muzzle core, door seam, turret sensor,
  status LEDs, jump-pad chevrons. `emissive_strength` 2-3; no large glowing surfaces.
- **Dirt without noise**: use `concrete`, `asphalt`, `metal_plate`, `hex_floor` textures
  for the ground; props stay flat-shaded with `rust` or `olive` accents.
- **Mistakes to avoid**: bright candy colours, rounded fairy-tale roofs, overly detailed
  1000-triangle rifles, hazard stripes everywhere, real gun replicas or brand logos.

## Building scenes and key art

- **Loadout line-up** (`fps_loadout`): rifle, pistol, shotgun on a low prop beside an ammo
  crate and medkit, `noon_tactical`, `yaw: 32`, low `pitch: 12-16`, `fov: 24`.
- **Outpost slice** (`fps_outpost`): 3 wall panels + door + floor tiles in a row, jersey
  barriers and sandbags in front, supply crate, explosive barrel, turret at the corner,
  hazard glow strips as the accent. `noon_tactical` keeps shadows hard and readable.
- **Field camp** (`fps_field`): dusk preset, sandbags arc, tent/watchtower (horror props
  recoloured to `fps`), spotlight-ish glow from `jump_pad` or drone LEDs.
- Put the camera on the front (+Z) side of weapons; the muzzle points +Z and the glow
  dot faces the camera.
- Keep the ground texture-appropriate: `concrete`, `asphalt`, `hex_floor` for interiors.

## Technical recipe (`examples/genres/fps.json`)

- **Models**: 19 genre props, `lod: true`, flat shading, GLB + OBJ.
- **Textures**: `concrete` 1024, `metal_plate` 1024, `hex_floor` 512, `asphalt` 512.
- **Skybox**: `day` equirect 1024 + cube 512 (`sky_tactical`).
- **Sprites**: isometric `fps_rifle` 256, `drone` 4-direction 160, `supply_crate` iso 192.
- **Art**: `fps_loadout`, `fps_outpost` (noon_tactical), `fps_field` (dusk).
- **Unity**: `ground_texture: "concrete"`, `sky: "sky_tactical"`, `pixels_per_unit: 100`.
- **Budgets**: `drone`, `tire_stack`, `sci_fi_*` medium/small; weapons small (1200) or
  tiny (600); cover tiny/small.
- **Colliders**: `box` for crates, weapons and barriers; `hull` for turret, drone,
  explosive barrel (`cyl`), `mesh` for `sci_fi_floor`; pickups (`ammo_box`, `medkit`) get
  trigger colliders + spin/bob.
- **LODs**: every prop above 180 triangles gets LOD1 (~50 %) and LOD2 (~22 %).

## Brief checklist

1. Weapons: one long gun (hero) + sidearm + throwable, each a distinct silhouette.
2. A corridor slice: wall + door + floor + two cover pieces.
3. Pickup trio (ammo / medkit / supply crate) with colour-coded readability.
4. One hero key-art frame per environment family in `noon_tactical`; dusk for mood shots.
5. Textures `concrete` + `metal_plate`; day skybox.

See also: [../prop-catalog.md](../prop-catalog.md) · [../optimization.md](../optimization.md) ·
[../cinematic.md](../cinematic.md)
