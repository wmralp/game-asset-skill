# MOBA / Battle Royale - `moba`

![MOBA clash hero](../../../docs/genres/moba.png)

*Top-down readability first: team blue/red, gold trim, shrubs, lanes and loot rarity.*

MOBAs, auto-battlers, hero brawlers and Battle Royale. The camera sits high above the
play field (about 40° pitch), so **value contrast, team colour blocking and footprint**
decide whether a player understands a fight in half a second.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `moba` | `moba_arena` (dusk for jungle) | `day` | 40° / 34° | `examples/genres/moba.json` |

Saturated, instantly readable: `team_blue` `#3F8CFF`, `team_red` `#E0473E`, `gold`
`#FFC94D`, `glow` `#7DF9FF`, `arcane` `#B388FF`, `lane` `#CDB98A`, `river` `#3BA7D8`,
`grass` `#6DBE5A`, `leaf` `#4F9F5A`, `stone` `#A6ADB8`, `stone_dark` `#5F6775`,
`dark` `#1A2233`. Team identity is blue vs red; gold = neutral value; cyan/teal = magic
and pickups.

## What the genre needs

- **Team-tinted objectives**: `nexus_crystal`, `moba_tower` and `moba_inhibitor` take
  `team="blue"` or `"red"`; produce both variants from one prop entry each.
- **Top-down footprints**: towers and inhibitors are round and vertical (they read as
  circles from above); walls and brush have distinct edge silhouettes.
- **Stealth brush**: `moba_bush` and `moba_brush` (seeded clumps) mark concealment with
  dense, rounded leaf masses in saturated green - never confusable with lane tiles.
- **Readable ground**: `moba_lane_tile` (3 m) and `moba_river_tile` (3 m) sit on a 3 m grid
  and contrast with each other (warm stone vs blue water).
- **BR loot language**: `loot_crate_br(rarity="common"|"rare"|"epic"|"legendary")`,
  `airdrop_crate` with parachute canopy, `loot_spawn_pad` with beams, `med_pack_br`,
  `energy_orb` pickup, `spawn_beacon` (team), `buff_shrine`, `moba_ward`.

## Prop vocabulary (17 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Objectives (hero) | `nexus_crystal`, `moba_tower` (4 m), `moba_inhibitor` | medium (3000); `hull`, `cyl`, `cyl` |
| Terrain & kit | `moba_wall`, `moba_bush`, `moba_brush`, `moba_lane_tile`, `moba_river_tile` | medium (3000); `box`, `hull`, `hull`, `mesh`, `mesh` |
| BR loot & devices | `loot_crate_br`, `airdrop_crate`, `loot_spawn_pad`, `spawn_beacon`, `pickaxe` | small (1200); `box` / `cyl` |
| Pickups & buffs | `energy_orb`, `med_pack_br`, `buff_shrine`, `moba_ward` | small / tiny / medium / medium |
| Shared | `rpg_torch`, `horror_lamp` (recoloured), `fps` crates | use the `moba` palette |

Key arguments: `nexus_crystal(team, gold)`, `moba_tower(team, stone, gold)`,
`moba_inhibitor(team)`, `spawn_beacon(glow)`, `loot_crate_br(rarity, wood, metal)`,
`moba_brush(seed, blades)`, `energy_orb(color, ring)`.

## What makes it read from 40° above

- **Strong top silhouette**: wide circular base, stepped plinth, tall crystal crown. A
  tower should look different at LOD2 (top-down it is 2-3 big shapes).
- **Team colour at the top**, pale stone body: the crystal at the crown is the bright team
  colour; the plinth carries a glowing team ring so the ownership reads even when the
  crystal is occluded.
- **Gold trim** separates neutral structures from team structures.
- **Foliage** is clumped: 6-10 overlapping leaf blobs at 2-3 radii for bushes, 12-16
  tapered blades for brush, with a couple of berry dots for scale.
- **Ground tiles** must tile: 3 m square footprint, flat top, bevelled edges, a border
  pattern that lines up with neighbours (stone road with gold inlays; water disc with
  mossy rim and lily pads).
- **Glow** is telegraphed: cyan rings on pads, amber/orange on rare+ crates, team colours
  on beacons. Avoid emissive on terrain so effects stay legible.
- **Mistakes to avoid**: thin antennae that vanish at LOD1, muted pastel team colours, real
  game hero / item names, spiky shrubs that read as walls, terrain that hides units.

## Building scenes and key art

- **Lane clash** (`moba_clash`, `moba_arena`): blue tower + `nexus_crystal` left, red
  versions right, `moba_lane_tile` row across the middle, two bushes flanking, ward +
  energy orb between. High camera (`yaw: 40`, `pitch: 30-34`) so silhouettes show.
- **Lane push** (`moba_lane`): lane tiles + walls + a tower, low props for depth.
- **Jungle** (`moba_jungle`, `dusk`): river tile, brush clumps, `buff_shrine`,
  `moba_ward`, `moba_bush`; dusk preset makes the shrine orb glow.
- **BR drop**: `airdrop_crate` + `loot_spawn_pad` + three `loot_crate_br` of different
  rarities + `med_pack_br` + `pickaxe` on a neutral ground; high angle.
- Keep the camera steep; low pitches hide the ground tiles the genre depends on.

## Technical recipe (`examples/genres/moba.json`)

- **Models**: 21 entries - team variants via separate entries (`nexus_crystal`,
  `nexus_crystal_red`, ...), `lod: true`, flat shading.
- **Textures**: `moss_stone` 1024, `grass` 512, `dirt` 512 (keep maps light for mobile).
- **Skybox**: `day` equirect 1024 (`sky_moba`).
- **Sprites**: iso `nexus_crystal` 256, iso `moba_tower_red` 256, iso `airdrop_crate` 192.
- **Art**: `moba_lane`, `moba_clash` (moba_arena), `moba_jungle` (dusk).
- **Unity**: `ground_texture: "grass"`, `sky: "sky_moba"`, `pixels_per_unit: 100`.
- **Budgets**: all objectives and terrain medium (3000) - they are the LOD-critical set;
  loot and devices small (1200); `med_pack_br` tiny (600).
- **Colliders**: `hull` for crystal, bushes and shrine (convex per part), `cyl` for towers,
  inhibitors, beacons and pads, `mesh` for lane/river tiles, `box` for crates and walls.
- **Mobile tip**: bake `mode: "palette"` if you need one draw call per prop, and keep
  texture sizes at 512 except `moss_stone`.

## Brief checklist

1. Blue and red variants of tower + nexus + inhibitor (identical geometry, recoloured).
2. Lane tile + river tile at 3 m, plus wall, bush and brush.
3. Loot set: three rarities of `loot_crate_br` + airdrop + spawn pad + energy orb.
4. One top-down hero frame (`moba_arena`, pitch 30-34) and one dusk jungle frame.
5. Textures `moss_stone` + `grass`; `day` skybox.

See also: [../prop-catalog.md](../prop-catalog.md) · [../optimization.md](../optimization.md)
