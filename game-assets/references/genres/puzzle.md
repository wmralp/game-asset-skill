# Puzzle / logic - `puzzle`

![Puzzle chamber hero](../../../docs/genres/puzzle.png)

*Gold mechanisms, glowing state colours and shape-language pieces.*

Sokoban-style 3D puzzlers, laser/mirror logic games, pipe rotation games and escape-room
boxes. The whole genre is about **state legibility**: a player must see at a glance what
is active, locked, movable, or solved - from a 3/4 top-down camera, on a 1 m grid.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `puzzle` | `puzzle_clean` (toybox for block close-ups) | `day` | 35° / 28° | `examples/genres/puzzle.json` |

Clean glossy puzzle-toy box: `gold` `#FFD23F`, `glow` `#7DF9FF`, `arcane` `#7C5CFF`, `ice`
`#A9E4FF`, `metal` `#AEB6C2`, `stone` `#8D939E`, `glass` `#C8F2FF`, `hazard` `#FF9A3C`,
`dark` `#1A1236`, plus the full candy primaries for pieces. Gold = mechanism, cyan glow =
active, violet = arcane/portal, green = solved, red = locked/blocked.

## What the genre needs

- **State pairs with identical footprints**: `pressure_plate` (`pressed=False`) and
  `pressure_plate_pressed` (`pressed=True`); `lever` (`pulled=False`) and `lever_on`
  (`pulled=True`); `puzzle_lock` lamps; `goal_pad` targets. Pivot and bounds must match so
  swapping states never jumps.
- **Logic beam kit**: `laser_emitter` (red beam core), `laser_receiver` (teal sensor),
  `mirror_pillar` (45° mirror), `magnet` (pull field). Their glow colours tell the role.
- **Movable pieces on a 1 m grid**: `weighted_cube` (0.72 m footprint), `ice_block`
  (0.9 m), `tetromino` (cell 0.34 m - four cells), `puzzle_key`, `puzzle_shape`.
- **Modular pipe tiles**: `pipe_tile(shape="straight"|"corner"|"elbow"|"tee"|"cross"|"end")`
  with a 1 m tile footprint, flanges and a gauge; rotate in-game by 90° steps.
- **Doors & goals**: `puzzle_door` (double stone door with glowing seam), `portal_ring`,
  `big_button`, `goal_pad`, `gear` (decorative mechanism).

## Prop vocabulary (18 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Triggers | `pressure_plate`, `big_button`, `lever` | tiny (600) / small (1200) / small; `box`, `cyl`, `box` |
| Logic beam | `laser_emitter`, `laser_receiver`, `mirror_pillar`, `magnet` | medium (3000) / medium / small / medium; `hull`, `hull`, `cyl`, `hull` |
| Movable pieces | `weighted_cube` (medium, `box`), `ice_block` (small, `box`), `tetromino` (small, `box`), `puzzle_shape` (tiny, `box`) | one per grid cell |
| Mechanisms | `gear` (medium, `box`), `puzzle_lock` (medium, `box`), `puzzle_door` (medium, `box`) | gold + steel + status lamps |
| Goals & pickups | `goal_pad` (medium, `cyl`), `portal_ring` (medium, `hull`), `puzzle_key` (small, `box`) | green/cyan glow |

Variant arguments: `tetromino(shape="I"|"O"|"T"|"S"|"Z"|"J"|"L", color, cell, thick,
emissive, studs)`, `puzzle_shape(shape="triangle"|"diamond"|"hexagon"|"pentagon"|"circle"|
"square"|"star"|"heart"|"gear"|"cross"|"leaf", color, size, depth, emissive)`,
`pipe_tile(shape, tile, pipe_r, liquid)`, `pressure_plate(size, pressed)`,
`lever(pulled, handle)`, `puzzle_lock(green, red)`, `laser_emitter(glow)`,
`laser_receiver(glow)`, `goal_pad(glow, rune)`.

## What makes it read as a puzzle game

- **Glow means active**: cyan/teal glow rings and inlays light up on triggers, goals and
  laser cores; inactive states use dim metal. Use `emissive` on the piece body for "lit"
  tetrominoes (0.35-ish) and `emissive=0.0` for inert pieces.
- **Colour pairs**: red lamp = locked, green lamp = unlocked (lever, lock, ballot-like
  status lamps); key gem colour = teal; portal = violet/cyan.
- **Chunky toy proportions**: thick bevels (0.03-0.05 m), big readable buttons, rounded
  cubes, gold trim; nothing thinner than 4 cm except laser prongs.
- **Shape language**: triangles/diamonds/hexagons/stars are distinct silhouettes; studs on
  tetrominoes show cell orientation; pieces are flat-topped so they read from above.
- **Grid discipline**: 1 m footprint for tiles/pipes, 1.2 m for plates (`size=1.2`), 0.62 m
  cube body; keep a margin so neighbouring pieces never z-fight.
- **Mistakes to avoid**: photoreal stone, muddy low-contrast pieces, emblems that are
  confused with UI icons, thin laser beams modelled as geometry instead of FX cards, more
  than two glow colours on a single mechanism.

## Building scenes and key art

- **Puzzle chamber** (`puzzle_chamber`, `puzzle_clean`): `puzzle_door` as the back wall
  focus, `pressure_plate` ×2 + `weighted_cube` on one, `big_button`, `lever`, `gear` on a
  plinth, `goal_pad` front-right. `yaw: 35`, `pitch: 26-28`, `fov: 26`.
- **Laser room** (`puzzle_lasers`): `laser_emitter` left, `mirror_pillar` ×2 diagonal,
  `laser_receiver` right, `portal_ring` behind, `ice_block` and `weighted_cube` as
  obstacles. Keep layout orthogonal like a real level.
- **Block close-up** (`puzzle_blocks`, `toybox`): five `tetromino` pieces in five colours
  arranged on a grid, `puzzle_shape` pieces in front, dice-like `weighted_cube`. The
  `toybox` preset is brighter and warmer for family-friendly store art.
- **Pipe board**: `pipe_tile` ×4 in straight/corner/tee/cross forming a connected path;
  snap to 1 m and keep all tops flush.
- `puzzle_clean` has blue slate floor + bright key, so gold and cyan glow stay readable.

## Technical recipe (`examples/genres/puzzle.json`)

- **Models**: 28 entries - 18 props with state/variant copies (`pressure_plate_pressed`,
  `lever_on`, 5 `tetromino`, 3 `pipe_tile`, 3 `puzzle_shape`).
- **Textures**: `floor_tiles` 1024, `metal_plate` 512, `concrete` 512.
- **Skybox**: `day` equirect 1024 (`sky_puzzle`).
- **Sprites**: iso `tetromino_t` 192, iso `puzzle_key` 192, iso `goal_pad` 256.
- **Art**: `puzzle_chamber`, `puzzle_lasers` (`puzzle_clean`), `puzzle_blocks` (`toybox`).
- **Unity**: `ground_texture: "floor_tiles"`, `sky: "sky_puzzle"`, `pixels_per_unit: 100`.
- **Budgets**: mechanisms and devices medium (3000); levers, mirrors, ice/key small
  (1200); pressure plate and shape pieces tiny (600).
- **Colliders**: `mesh` for pipe tiles (convex per part), `hull` for emitter, receiver,
  magnet and portal ring, `cyl` for `big_button` and `mirror_pillar`, `box` for most
  everything else; `puzzle_key` is a spinning pickup.
- **Optimisation**: if the game spawns hundreds of pieces, export with `mode: "palette"` to
  collapse materials into one draw call.

## Brief checklist

1. State pairs for your core mechanic (plate/lever/lock/button) with matching bounds.
2. Grid-aligned modular set: `pipe_tile` shapes or tetromino cells + one goal + one door.
3. `puzzle_clean` interior frame + one block close-up in `toybox`.
4. Textures `floor_tiles` + `metal_plate`; `day` skybox.
5. Verify glow logic: every active state uses the same cyan/green, every locked state red.

See also: [../prop-catalog.md](../prop-catalog.md) · [../cinematic.md](../cinematic.md) ·
[../optimization.md](../optimization.md)
