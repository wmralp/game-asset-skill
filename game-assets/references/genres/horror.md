# Horror & survival - `horror`

![Horror graveyard hero](../../../docs/genres/horror.png)

*Bleached bone, rusted iron, sickly green light and long cold shadows.*

Survival horror, co-op horror and asymmetric hide-and-seek (graveyard, bunker, campsite,
asylum, ritual room). Fear comes from **darkness with a few readable light pools**, decayed
materials and silhouettes that feel slightly wrong - not from gore or gimmicks.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `horror` | `horror` (moonlight for bunkers/outdoors) | `night` | 34° / 12° | `examples/genres/horror.json` |

Desaturated, sickly, high contrast: `stone` `#77797A`, `stone_dark` `#44474A`, `iron`
`#3F444D`, `wood` `#5A4332`, `rust` `#8B4A2B`, `rust_dark` `#4E2A1C`, `bone` `#D6CFB8`,
`blood` `#7D1A25`, `concrete` `#7F8284`, `sick` `#9DB36A`, `fog` `#8FA29C`, `glow`
`#FFC56B`, `ember` `#FF6A2B`, `dark` `#14161A`, `void` `#07080B`. Mostly grey-green-brown;
two lights only: cold sickly green and a little warm candle orange.

## What the genre needs

- **Graveyard set**: `dead_tree` (hero, 5.6k tris), three `gravestone` variants (`round`,
  `cross`, `obelisk`), `mausoleum` with a sickly lamp, `iron_fence`, `candle_cluster`.
- **Camp / survivor set**: `tent`, `watchtower` (searchlight), `workbench`, `generator`
  (objective machine with glowing lamp), `wooden_spikes` trap, `flashlight` pickup.
- **Bunker / interior set**: `vault_door` (hero round door), `locker`, `hospital_bed`,
  `hanging_cage`, `horror_lamp` street lamps with caged glass.
- **Ritual set**: `ritual_altar` with skull, candles and glowing runes; `rune_circle`
  (flat additive FX decal on the floor); `candle_cluster`.
- **Gameplay readability**: generators, lockers, vault doors and med-style pickups must
  be recognisable from 10 m in near darkness - give each one a small light or a strong
  silhouette, never both everywhere.

## Prop vocabulary (18 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Hero environment | `dead_tree` (large 5600, `hull`), `mausoleum` (medium, `mesh`), `watchtower` (medium, `mesh`) | the big silhouette pieces |
| Graveyard | `gravestone` (`variant="round"|"cross"|"obelisk"`, small, `box`), `iron_fence` (medium, `box`), `hanging_cage` (medium, no collider) | lean and chip the stones |
| Survivor camp | `tent` (small, `hull`), `workbench` (medium, `box`), `wooden_spikes` (medium, `box`), `flashlight` (pickup, medium, `box`) | gear feels used |
| Bunker / interior | `vault_door` (medium, `box`), `locker` (small, `box`), `hospital_bed` (medium, `box`), `horror_lamp` (medium, `cyl`), `generator` (medium, `box`) | doors & machines are objectives |
| Ritual / light | `ritual_altar` (medium, `box`), `rune_circle` (medium, no collider, FX), `candle_cluster` (medium, `cyl`) | additive flames + runes |

Useful arguments: `gravestone(variant, stone, moss)`, `horror_lamp(glow="sick")`,
`vault_door(glow, red)`, `generator(body, tank, glow)`, `rune_circle(radius, glow)`,
`hospital_bed(blanket, blood)`, `dead_tree(seed)` for different branch shapes.

## What makes it read as horror

- **Lean and break symmetry**: gravestones tilted 4-10°, broken tower tops (see
  `rpg_pillar`), clawed roots, bent branches, a door hanging on one hinge, cables and
  chains. Nothing should look factory-new.
- **Decay palette**: every surface is darkened or desaturated; rust streaks sit under
  bolts and hinges; moss creeps on the north faces of stone.
- **Light pools, not floodlights**: lamp glow (`sick` yellow-green) and candle flames
  (`glow`/`ember` warm) are small (`emissive_strength` 2-3) plus a soft additive halo.
  Large emissive surfaces are reserved for the ritual and the generator status lamp.
- **Fog and vignette do the rest**: `horror` preset has dense fog, deep vignette,
  letterbox, stars and a green rim light; `moonlight` is cleaner blue for bunkers.
- **Mistakes to avoid**: bright saturated colours, cartoon proportions, jump-scare gore
  props (dismembered bodies, real-world cult symbols), over-lighting the scene, or making
  every prop glow.

## Building scenes and key art

- **Graveyard** (`horror_graveyard`, `horror`): `dead_tree` hero centre-left, `mausoleum`
  behind, gravestone trio staggered in front at different rotations, `iron_fence` and
  `candle_cluster` framing, `rune_circle` barely visible at the edge. Pitch 10-12°, the
  letterbox bars keep it cinematic.
- **Bunker** (`horror_bunker`, `moonlight`): `vault_door` as the focal point flanked by
  `locker` + `generator`, `horror_lamp` at the side, `hanging_cage` overhead, cables
  hinted with `fence`/pipes from other sets recoloured dark.
- **Ritual** (`horror_ritual`, `horror`): `ritual_altar` centre, `rune_circle` flat on the
  ground (`scale` it to 1.6-2.2), `candle_cluster` on both sides, `hanging_cage` on a
  pole behind. The violet/red runes are the only saturated colour allowed.
- **Camp at night**: `tent`, `watchtower`, `wooden_spikes`, `workbench`, `flashlight`
  pickup; `moonlight` preset with warm candle accents.
- Keep props grounded (y = 0) and rotate between 10° and 60° to avoid a grid look.

## Technical recipe (`examples/genres/horror.json`)

- **Models**: 20 entries - `gravestone` ×3 variants, 17 other props (18 genre props total).
- **Textures**: `moss_stone` 1024, `concrete` 1024, `rust` 512, `bark` 512.
- **Skybox**: `horror` equirect 1024 (`sky_horror`).
- **Sprites**: `gravestone_round` 4-direction 128, iso `flashlight` 192, iso `dead_tree` 256.
- **Art**: `horror_graveyard`, `horror_ritual` (`horror`), `horror_bunker` (`moonlight`).
- **Unity**: `ground_texture: "moss_stone"`, `sky: "sky_horror"`, `pixels_per_unit: 100`.
- **Budgets**: most set pieces are medium (3000); `dead_tree` large (5600); `locker`,
  `tent`, `iron_fence`? (`iron_fence` medium) - small only `locker` and `tent`.
- **Colliders**: `mesh` for mausoleum and watchtower, `box` for doors, beds, lockers,
  altar, fences and crates, `cyl` for lamps and candles, `hull` for dead tree, tent and
  spikes; `rune_circle` and `hanging_cage` have none; `flashlight` is a spinning pickup.
- **LODs**: `dead_tree`, `watchtower`, `mausoleum`, `vault_door` all get LOD1/LOD2 -
  useful when a dark foggy scene is full of copies.

## Brief checklist

1. Graveyard frame (`horror`) with dead tree, mausoleum, 3 gravestones, fence and candles.
2. One objective prop (generator or vault door) + one interior frame (`moonlight`).
3. Ritual frame with `ritual_altar` + `rune_circle`.
4. Textures: `moss_stone` + `concrete` + `rust`; `horror` night skybox.
5. Check every emissive part in the preview: it should be a small light, never a lamp wall.

See also: [../prop-catalog.md](../prop-catalog.md) · [../cinematic.md](../cinematic.md)
