# Classic toy-box - `classic`

![Classic 3D preview](../../../docs/3d-preview.png)

*Bright rounded basics: blocks, pickups, crates, chests, nature and ground tiles.*

The original `gamekit3d` prop set, re-tuned as the **universal base kit**. It covers
first prototypes, hyper-casual games, kids' games, game jams and tutorial projects - and
its nature/container props (`crate`, `barrel`, `chest`, `rock`, `pine_tree`, `round_tree`,
`mushroom`, `fence`, `platform`) are the "borrow" vocabulary that every other genre
reuses on its own palette.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `candy` | `studio` (golden_hour / sunset for cosy shots) | `day` | 35° / 22° | `examples/world3d.json` |

Candy brights: `red` `#FF4D5E`, `orange` `#FF9A3C`, `yellow` `#FFD23F`, `green` `#3DD68C`,
`teal` `#2EC4D6`, `blue` `#3D8BFF`, `purple` `#9B5CFF`, `pink` `#FF6FB5`, wood `#B9824A`,
leaf `#4FA868`, stone `#8D939E`, gold `#FFD23F`, glow `#FFE27A`. Same palette as the 2D
`gamekit` default, so 2D UI and 3D world match out of the box.

## What the genre needs

- **Readable pickups**: `gem` (faceted, hull collider, spins), `coin` (gold with embossed
  star, spins), `star`, `heart` - the collectible vocabulary used by every genre.
- **Universal containers**: `crate` (plank crate with braces), `barrel` (staved with iron
  hoops), `chest` (gold lock, `chest_8dir` sprite sheet in the starter spec) - cover,
  loot and decoration in one.
- **Nature kit**: `rock` (faceted boulder, `seed` varies shape), `pine_tree` (tiered),
  `round_tree` (lumpy canopy), `mushroom` (spotted toadstool), `fence`.
- **Ground tiles**: `platform(shape="hex"|"square"|"round", size, height, top, side, palette)` -
  floating platforms with a grass top and earth sides.
- **Toy-box primaries**: `block(color, size, bevel)` - the simplest model in the library,
  the reference for scale and bevel (1 m cube, 0.12 m bevel).

## Prop vocabulary (14 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Pickups | `gem`, `coin`, `star`, `heart` | tiny (600) / small (1200) / tiny / tiny; `hull` or `box`; all spin |
| Containers | `crate`, `barrel`, `chest` | small (1200) / small / tiny; `box`, `cyl`, `box` |
| Nature | `rock`, `pine_tree`, `round_tree`, `mushroom` | tiny (600); `hull` for rock, `cyl` for trunks |
| Structures | `fence`, `platform` | tiny (600); `box` / `mesh` |
| Toy | `block` | tiny (600); `box` |

Arguments: `block(color, size, bevel, name)`, `gem(color, size, facets)`,
`coin(color, radius, thickness, mark)`, `star(color, size, depth)`, `heart(color, size,
depth)`, `crate(size, wood, frame)`, `barrel(height, radius, wood, metal, segments)`,
`rock(size, color, seed, detail)`, `pine_tree(height, leaves, trunk, tiers, seed)`,
`round_tree(height, leaves, trunk, seed)`, `mushroom(height, cap, stem, dots)`,
`platform(shape, size, height, top, side)`, `fence(length, height, wood, posts)`,
`chest(size, wood, metal)`.

## What makes it read as classic toy-box

- **Chunky, rounded, friendly**: thick bevels, big facets, rounded corners; the gem has
  bold flat facets, the trees are stacked blobs/cones, mushrooms have fat caps.
- **Saturated palette colours on natural wood/stone**: the candy primaries are reserved
  for pickups, blocks and accents; natural surfaces stay within the palette's wood/leaf/stone.
- **Pickup glow discipline**: gems and coins can glow softly (`emissive` from the palette)
  but must stay readable as shapes with the glow off. One accent per pickup.
- **One-metre scale reference**: block and crate are 1 m cubes, barrel 1 m tall, coin
  0.7 m, trees 2 m. Everything else in the library scales against these.
- **Mistakes to avoid**: photoreal textures, dark/grimy colours, real game characters or
  logos (a "crate" is a crate, not a branded crate), tiny detail that vanishes at 600 tris.

## Building scenes and key art

- **Island demo** (`island_demo` in `examples/world3d.json`): `platform(hex, size=4,
  height=0.6)` as the ground, `pine_tree`, `round_tree`, `rock`, `chest`, `mushroom` and
  a floating `coin` on top - the canonical "scene" model (`prop: "scene"` merges items
  into one mesh and one set of files).
- **Studio line-up** (all models, `studio`): clean dark floor, neutral key; use it for
  the classic `_preview.png` and for README/store art.
- **Sunset island** (`golden_hour` or `sunset` sky): the same island lit low and warm.
- Use `iso: true` sprites for inventory icons; `directions: 8` turntables for grid
  movement games.

## Technical recipe (`examples/world3d.json`)

- **Models**: 18 entries - 14 props, `block` in red + blue, two `rock` seeds, and the
  `island_demo` scene; `lod` is off by default in this legacy spec - add `"lod": true`
  to get LOD1/LOD2 on every model above ~180 triangles.
- **Textures**: `grass` 1024, `cobblestone` 1024, `planks` 1024, `bricks` 1024,
  `metal_plate` 1024.
- **Skybox**: `day` equirect 2048 + cube 1024, `sunset` equirect 2048.
- **Sprites**: iso `crate` 256, `chest_8dir` 8-direction 128, iso `island_demo` 512.
- **Unity**: `pixels_per_unit: 100`, `glb: false` (OBJ + materials).
- **Budgets**: everything in this kit is tiny (600) except `coin`, `crate` and `barrel`
  (small 1200).
- **Colliders**: `box` for blocks, crates, chests, fences, coins; `hull` for gem, star,
  heart, rock; `cyl` for barrel and trees; `mesh` for platform.

## Brief checklist

1. At least one pickup of each type you use, with matching spin and glow.
2. One container + one nature prop + one platform to make a playable island.
3. One `scene` entry (merged island) plus its iso sprite.
4. `day` skybox + `grass` and `planks` textures minimum.
5. `unity` block enabled so the `GameKit` drop-in works.

See also: [../prop-catalog.md](../prop-catalog.md) · [../3d-guide.md](../3d-guide.md) ·
[../cinematic.md](../cinematic.md)
