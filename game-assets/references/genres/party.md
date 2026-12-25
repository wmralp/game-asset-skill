# Party & social deduction - `party`

![Party photo booth hero](../../../docs/genres/party.png)

*Party colours, chunky readable stations and clear task / vote iconography.*

Party games (board-game nights, quiz shows, mini-game collections) and social deduction
games (meeting rooms, voting, stealth tasks). Players read the room from a **high
three-quarter camera** and make fast social decisions, so every station must announce its
job in one look: gather here, vote here, do a task here, sound the alarm here.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `party` | `party_bright` (toybox for tabletop close-ups, dusk for stealth rooms) | `day` | 36° / 26° | `examples/genres/party.json` |

Playful party and social deduction: candy brights `red` `#FF5A6E`, `orange` `#FF9F43`,
`yellow` `#FFD93D`, `green` `#4CD97B`, `teal` `#2ED3C6`, `blue` `#4D9BFF`, `purple`
`#A66BFF`, `pink` `#FF6FCF`, plus `balloon_red` / `balloon_blue` / `balloon_yellow` /
`confetti`, cream `#FFF3E0`, gold `#FFD93D`, wood `#C08A5A`, stage violet `#3B2A66`,
dark `#241A3D`. Saturated blocks of colour on cream/wood neutrals; no dusty or military
tones.

## What the genre needs

- **One silhouette per station**: round `meeting_table` with six colour-coded stools,
  `podium` with star crest and lectern, `voting_booth` with curtain bundles and a star
  header, `ballot_box` with a gold lid and red/green status lamps.
- **Colour-coded players**: `meeple_token(color=...)` in red / blue / yellow / green /
  purple / pink - the same body with a glowing base ring, so colour does the team work.
- **Stealth / task layer**: `vent_grate` (asymmetric "task here" prop with two glowing
  eyes in the duct), `task_console` (sci-fi terminal with screen, key grid and hologram
  rings), `security_camera` (CCTV with IR LEDs and status light), `emergency_bell`
  (red dome, striker hammer, warning lamp) - the sabotage / alarm vocabulary.
- **Celebration layer**: `party_banner` (bunting between poles), `pinata` (layered star
  with fringe and tassels on a timber frame), `confetti_cannon` (striped cone, burst
  of confetti and glow rim), `photo_booth`, `balloon_cluster` and `gift_box` / `cake` /
  `trophy` borrowed from `rhythm` (recoloured with the party palette).
- **Tabletop scale**: `dice` (oversized rounded d6 with pips on three faces), `playing_cards`
  (three fanned cards with heart/diamond/star emblems), `trivia_buzzer` (glossy red dome
  with gold band and LED). These are the props for zoomed-in tabletop shots.

## Prop vocabulary (16 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Meeting & voting (hero) | `meeting_table` (large 5600, `mesh`), `podium` (medium, `box`), `voting_booth` (medium, `mesh`), `ballot_box` (medium, `box`) | the four structures of a social-deduction room |
| Stealth & tasks | `task_console` (medium, `hull`), `vent_grate` (small, `mesh`), `security_camera` (medium, `box`), `emergency_bell` (medium, `hull`), `trivia_buzzer` (medium, `cyl`) | sabotage, alarm and quiz props |
| Players & tabletop | `meeple_token` (medium, `hull`, glowing base ring), `dice` (medium, `box`), `playing_cards` (medium, `box`) | `meeple_token` takes `color`, `dice` takes `seed` and `size`, `playing_cards` takes `count` |
| Decor & celebration | `party_banner` (medium, no collider), `pinata` (medium, no collider), `confetti_cannon` (large 5600, `hull`), `photo_booth` (large 5600, `mesh`) | hang banner/pinata; cannons & booths are solid |

Recolour arguments: `meeple_token(color, accent, base_ring=True/False)`,
`ballot_box(wood, gold, glow, accent)`, `voting_booth(curtain, accent, glow)`,
`meeting_table(accent, glow, floor, seats)`, `task_console(body, glow, accent)`,
`photo_booth(curtain, glow, accent)`, `party_banner(flags, span)`,
`pinata(star, mid, back, accent)`, `confetti_cannon(body, stripe, accent)`,
`emergency_bell(bell, glow)`, `vent_grate(glow, accent)`, `security_camera(body, accent)`.

## What makes it read as party / social deduction

- **Big toy proportions, thick bevels**: round shapes, domes, scalloped curtains, bulb
  headers, bunting, fringe. Nothing sharp or photoreal; 0.02-0.05 m bevels.
- **Colour blocking over detail**: each station gets one dominant colour plus cream/gold
  trim, so a player can name the station from across the screen. Reserve red for
  emergency / vote-lock and green for "open / unlocked".
- **Glow is signal, not decoration**: ballot-box lamps (red = sealed, green = open),
  meeple base rings, console screens, bell warning lamp, IR LEDs, vent eyes. Two glow
  colours per prop at most (`emissive_strength` 2-3.5); the rest is painted colour.
- **Gold + cream trim** tie the set together (lids, bands, star crests, card frames,
  banner finials) and stop the saturated primaries from looking like loose plastic toys.
- **Readable tokens**: meeple pawn silhouette (round head, arms out, flared robe), dice
  pips and card emblems are modelled geometry, not textures, so they survive at LOD1/2.
- **Mistakes to avoid**: real board-game or TV-show names/logos, real playing-card
  suits in brand style (generic heart/diamond/star only), thin hanging wires that vanish
  at LOD1, pastel washes that kill the colour coding, every prop glowing at once,
  gore or weapons in the social-deduction layer.

## Building scenes and key art

- **Council meeting** (`party_council`, `party_bright`): `meeting_table` centre, `podium`
  behind it, `voting_booth` left, `ballot_box` right, `party_banner` diagonal behind,
  three `meeple_token`s in the foreground calling the vote. `yaw: 36`, `pitch: 24-28`,
  `fov: 26`, `margin: 0.06`.
- **Photo booth** (`party_photobooth`, `party_bright`): `photo_booth` back-centre,
  `confetti_cannon` both sides angled inward, `pinata` to the right, `balloon_cluster`
  left, two meeples at the front. High saturation and bright key make it read as a
  celebration.
- **Tabletop close-up** (`party_tabletop`, `toybox`): `dice` centre, `playing_cards`,
  `trivia_buzzer`, three `meeple_token`s, `ballot_box` and `emergency_bell` framing.
  Scale around 1.1; toybox gives the warm tabletop studio look.
- **Stealth room** (optional, `dusk`): `vent_grate` in a wall line, `task_console`,
  `security_camera` on a tripod-height stand, `emergency_bell` at the exit - the dark
  preset makes the glow signals pop.
- Keep the camera steep enough that table tops and the ballot-box lid are visible;
  social-deduction props are read from above.

## Technical recipe (`examples/genres/party.json`)

- **Models**: 18 entries - 16 genre props, `meeple_token` ×3 colours, `lod: true`, flat
  shading, GLB + OBJ.
- **Textures**: `floor_tiles` 1024, `planks` 512, `fabric` 512.
- **Skybox**: `day` equirect 1024 (`sky_party`).
- **Sprites**: iso `meeple_red` 192, iso `dice` 192, iso `ballot_box` 256.
- **Art**: `party_council`, `party_photobooth` (`party_bright`), `party_tabletop` (`toybox`).
- **Unity**: `ground_texture: "floor_tiles"`, `sky: "sky_party"`, `pixels_per_unit: 100`.
- **Budgets**: `meeting_table`, `photo_booth`, `confetti_cannon` large (5600); most
  stations medium (3000); `vent_grate` small (1200).
- **Colliders**: `mesh` for table, booth, photo booth and vent; `box` for podium, ballot
  box, dice, cards and camera; `hull` for console, meeple, bell and confetti cannon;
  `cyl` for buzzer; banner and pinata hang free (no collider).

## Brief checklist

1. The four social-deduction stations (table, podium, booth, ballot box) with matching
   colour coding.
2. Three to six `meeple_token` colours on the same body.
3. One stealth / task prop and one celebration prop (cannon, pinata or booth).
4. Tabletop trio: `dice`, `playing_cards`, `trivia_buzzer`.
5. `party_bright` hero frame + `toybox` tabletop frame; `floor_tiles` texture, `day` sky.

See also: [../prop-catalog.md](../prop-catalog.md) · [../cinematic.md](../cinematic.md) ·
[../optimization.md](../optimization.md)
