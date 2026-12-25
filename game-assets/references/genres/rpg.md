# Fantasy RPG / MMORPG - `rpg`

![RPG fountain plaza hero](../../../docs/genres/rpg.png)

*Forged steel, arcane glow, timber-framed market stalls and castle stone.*

High-fantasy RPGs, MMORPG hubs and loot-driven adventures. Players inspect gear close up
and read towns from a 3/4 camera, so **readable archetypes + glow-coded rarity and magic**
matter more than micro detail.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `rpg` | `epic` (studio for gear line-ups, moonlight for portals) | `dusk` | 36° / 20° | `examples/genres/rpg.json` |

Painterly high fantasy: `steel` `#B4BAC4`, `iron` `#4E5560`, `gold` `#F2C14E`, `wood`
`#9A6B43`, `wood_dark` `#6A4630`, `stone` `#9A9791`, `stone_dark` `#66635F`, `moss`
`#6E8C4A`, `leather` `#7A4B2E`, `parchment` `#EAD9B0`, `blood` `#8E1B2A`, arcane `#8C5BFF`,
glow `#FFD873`, ember `#FF7A2E`. Steel + warm wood + gold with **violet arcane** magic.

## What the genre needs

- **Hero gear silhouettes**: sword, axe, staff, bow, shield and helmet must be recognisable
  at inventory-icon size (render them at 256 px with outlines for icons).
- **Glow-coded magic**: arcane violet = crystals, portal gates, enchanted gems; ember
  orange = torches, fires, hot metal; warm gold = windows, lanterns, treasure.
- **Town kit**: market stall, quest board, fountain, stall/awning colours, castle tower
  and wall sections (4 m and 8 m) for assembling plazas and ramparts.
- **Dungeon vocabulary**: pillar, portcullis (`dungeon_gate`), `rpg_torch`, `anvil`,
  `rpg_chest`, `spell_book` - dark stone with one warm light source.
- **Loot hierarchy**: treasure chest with gold trim usually outclasses a plain crate;
  potions and keys carry a glow gem so they read as pickups.

## Prop vocabulary (21 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Hero weapons & armour | `rpg_sword`, `rpg_axe`, `rpg_staff`, `rpg_bow`, `rpg_shield`, `rpg_helmet` | small (1200); `box` / `hull` |
| Pickups & loot | `potion`, `rpg_key`, `rpg_chest`, `spell_book` | small/tiny; `cyl`, `box` |
| Magic & glow props | `crystal_cluster`, `portal_gate`, `rpg_torch`, `dungeon_gate` | medium (3000); arcane/ember emissive + additive FX |
| Town structures | `market_stall` (large 5600), `quest_board` (medium), `rpg_fountain` (large 5600), `anvil` (tiny) | `box` / `mesh` |
| Castle kit | `castle_tower` (medium, 8 m, `mesh`), `castle_wall` (medium, 4 m, `box`), `rpg_pillar` (small, `cyl`) | stone `#9A9791` + dark `#66635F`, flag colour per faction |

Variant keys: `potion(color="red"|"blue"|"green", size)`, `crystal_cluster(color)`,
`castle_tower(flag, roof)`, `castle_wall(flag)`, `rpg_sword(steel, gold, grip, gem)`,
`rpg_shield(color, team)`, `market_stall(awning_a, awning_b, produce=...)`.

## What makes it read as RPG fantasy

- **Big readable silhouettes with one exaggeration**: wide winged crossguard, double-bit
  axe head, gnarled staff with a floating crystal, recurve bow with gold tips, heater
  shield with boss. Thin realistic proportions look like toys at game distance.
- **Gold is structural**: collars, rims, pommels, buckles, emblems; use `gold` sparingly so
  the glow parts still stand out.
- **Wrapped grips** (alternating leather bands), **fullers** (dark inset strips on
  blades), **bolts and seams** on steel; wood is warm and dark, never pale pine.
- **Stone** is cool grey with moss on horizontal faces; castle pieces use course bands,
  buttresses and arrow slits so walls do not read as plain boxes.
- **Arcane FX** are additive: `portal_gate` disc, crystal glow halos, floating shards,
  torch flames. Emissive materials carry `KHR_materials_emissive_strength`, and the
  cinematic renderer draws them with bloom.
- **Mistakes to avoid**: real-world heraldry/brand marks, neon cyber colours, candy
  rainbow highlights, swords thinner than 8 cm at the guard, everything equally glowing.

## Building scenes and key art

- **Plaza hero** (`rpg_fountain_plaza`, `epic`): fountain centre-back, market stall left,
  quest board right, two pillars framing, `rpg_torch` on the pillars, `rpg_chest` + potion
  pickups in front, `castle_tower` silhouette behind. `yaw: 36`, `pitch: 14-16`.
- **Armoury line-up** (`rpg_armory`, `studio`): sword, axe, staff, bow, shield, helmet on
  a clean dark floor - the "product shot" for gear; studio preset keeps colours true.
- **Portal night** (`rpg_portal`, `moonlight`): `portal_gate` + `crystal_cluster` +
  `rpg_pillar`; the arcane disc is the brightest object, moonlight is the cool key.
- **Dungeon entrance**: `dungeon_gate` between two `castle_wall` pieces with torches;
  `horror` or `epic` preset at low pitch for a dramatic frame.
- Assemble castle kits on a 4 m grid; keep flags the same colour within one faction set.

## Technical recipe (`examples/genres/rpg.json`)

- **Models**: 23 entries (21 props, three potion colours), `lod: true`, flat shading.
- **Textures**: `cobblestone` 1024, `moss_stone` 512, `bricks` 512, `roof_tiles` 512.
- **Skybox**: `dusk` equirect 1024 (`sky_dusk`).
- **Sprites**: `rpg_sword` iso 256, `potion_red` 4-direction 128, `rpg_chest` iso 192.
- **Art**: `rpg_fountain_plaza` (epic), `rpg_armory` (studio), `rpg_portal` (moonlight).
- **Unity**: `ground_texture: "cobblestone"`, `sky: "sky_dusk"`, `pixels_per_unit: 100`.
- **Budgets**: `market_stall` and `rpg_fountain` large (5600); town kit medium (3000);
  gear small (1200); `crystal_cluster`, `anvil`, `rpg_key` tiny (600).
- **Colliders**: `mesh` for tower and fountain, `box` for stalls, chests, gates and
  weapons, `cyl` for pillars and torches, `hull` for shield, helmet and crystals; `potion`,
  `rpg_key` are pickups (trigger + spin/bob).

## Brief checklist

1. Six hero gear pieces on one palette, rendered as iso sprites + one studio line-up.
2. One town frame in `epic` + one magic frame (`portal_gate` or `crystal_cluster`) in
   `moonlight`.
3. Castle kit: tower + 2 wall sections + pillar, one faction colour.
4. Textures: `cobblestone` + `bricks`; `dusk` skybox.
5. Potions recoloured per rarity/effect with the `color` argument.

See also: [../prop-catalog.md](../prop-catalog.md) · [../cinematic.md](../cinematic.md)
