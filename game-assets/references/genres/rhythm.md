# Rhythm / music - `rhythm`

![Rhythm stage hero](../../../docs/genres/rhythm.png)

*Neon cyan and pink, stage trusses, instruments and glossy party lights.*

Rhythm games, dance stages, music-themed arcades and karaoke lounges. Everything plays
against a **dark stage**, so emissive neon rims, lens glow and bright instrument accents
bloom out of the darkness. The genre is the most FX-driven of the set.

## Defaults at a glance

| Palette | Cinematic preset | Skybox | Camera (yaw / pitch) | Starter kit |
|---|---|---|---|---|
| `rhythm` | `neon` (night_city for skyline scenes, party_bright for afterparty) | `night_city` | 35° / 14° | `examples/genres/rhythm.json` |

Neon night club / blacklight arcade: `neon_pink` `#FF3CF2`, `neon_cyan` `#2EF2E2`,
`neon_purple` `#B04CFF`, `glow` `#FFE45C`, `gold` `#FFD23F`, `stage` `#2A2140`, `dark`
`#0D0820`, `void` `#05030F`, `wood` `#3A2F52`, `steel` `#A7AFBA`, `glass` `#C8F2FF`.
Dark violet surfaces + two neon hues + warm gold for trophy/cake moments.

## What the genre needs

- **Stage rig**: `stage_truss` (goalpost truss with three hanging spotlights, large 5600),
  `spotlight` (tripod PAR can), `speaker_stack` (stacked PA with neon rims), `dj_turntable`.
- **Instruments**: `guitar` on stand, `drum` (floor tom), `keyboard` (synth on X-stand),
  `microphone` (round-base stand), `vinyl_disc`, `jukebox`, `boombox`.
- **Signage & neon**: `neon_note` (single quaver or beamed pair, colour per lane:
  pink/cyan/yellow), which doubles as lane markers for rhythm games.
- **Rewards & party**: `trophy`, `cake` (large 5600), `gift_box`, `balloon_cluster`,
  `disco_ball` (hangs from above; chain + ceiling stub).
- **Beat-readability**: instruments and speakers carry a glowing rim, grille ring or LED
  strip; these are the emissive anchors the eye tracks while playing.

## Prop vocabulary (17 props)

| Role | Props | Budget / collider hints |
|---|---|---|
| Stage rig | `stage_truss` (large 5600, `box`), `spotlight` (medium, `hull`), `speaker_stack` (medium, `box`) | truss 3.0 x 2.6 m, three lamps |
| Audio gear | `dj_turntable` (medium, `box`), `boombox` (medium, `box`), `jukebox` (medium, `box`), `vinyl_disc` (medium, `box`) | vinyl & EQ glows |
| Instruments | `guitar`, `drum`, `keyboard`, `microphone` | medium (3000); `box`, `cyl`, `box`, `cyl` |
| Neon signs | `neon_note` (`variant="single"|"beamed"`, small, no collider) | additive halo, stand mounted |
| Rewards & party | `trophy`, `cake` (large 5600), `gift_box` (small), `balloon_cluster` (medium, `cyl`), `disco_ball` (medium, no collider) | gold + neon glints |

Colour arguments do the lane coding: `neon_note(color, variant)`, `speaker_stack(glow,
accent)`, `spotlight(gel, lens)`, `drum(shell, glow_ring=True/False)`, `cake(icing, icing2,
candle)`, `balloon_cluster(colors, count)`, `disco_ball(chain, ceiling, radius)`,
`jukebox(body, glow, accent)`.

## What makes it read as rhythm game

- **Dark body, neon lines**: bodies are `dark`/`void`/`stage` violet; neon appears as thin
  rims, rings, tubes, grilles and lenses (`emissive_strength` 3-4), drawn additively in
  cinematic renders.
- **Two-colour rule**: a prop uses one main neon + one accent (pink + cyan, cyan + yellow,
  purple + pink). Gold is reserved for trophies, cake plates and trims.
- **Circular sound sources** are the icons of the genre: woofer cones with concentric
  rings, turntable platters, drum heads, disco facets, microphone grilles. Build them with
  `lathe`/torus/cylinders and give each a glowing ring.
- **Design for bloom**: `neon` and `night_city` presets have strong bloom (0.5), bokeh
  particles, glossy dark floor and letterbox. Pair small bright cores with dark bodies so
  bloom halos stay controlled.
- **Instruments need real anatomy**: headstock + tuning pegs + frets + strings (guitar),
  14 keys + knobs + screen strip (keyboard), stand legs and grille ring (microphone),
  drum lugs + hoops + sticks.
- **Mistakes to avoid**: fully emissive props (white blobs after bloom), daylight presets
  for stage art, copyrighted song titles or band logos, real artist likenesses.

## Building scenes and key art

- **Stage** (`rhythm_stage`, `neon`): `stage_truss` back-centre, `speaker_stack` ×2 on the
  sides, `spotlight` ×2 flanking, `dj_turntable` on a crate-height podium, `neon_note`
  signs at different heights, `disco_ball` floating above. `yaw: 35`, `pitch: 12-14`,
  `fov: 25`.
- **Booth** (`rhythm_booth`, `neon`): `jukebox` hero, `boombox`, `guitar`, `drum`,
  `keyboard`, `microphone`, `vinyl_disc` arranged as a club corner; magenta key + cyan fill.
- **Afterparty** (`rhythm_afterparty`, `party_bright`): `cake`, `gift_box`,
  `trophy`, `balloon_cluster`, `neon_note` yellow; bright preset celebrates a win screen.
- **Lane markers**: render `neon_note` (or `goal_pad` from puzzle) per lane colour as
  small sprites for HUD/UI use.
- Keep pitch low (10-15°) so the night sky and bokeh are visible above the stage.

## Technical recipe (`examples/genres/rhythm.json`)

- **Models**: 18 entries - 17 props, `neon_note` ×2 (cyan + pink).
- **Textures**: `hex_floor` 1024 (glowing seams), `bricks` 512, `fabric` 512.
- **Skybox**: `night_city` equirect 1024 (`sky_night_city`).
- **Sprites**: iso `boombox` 192, iso `neon_note_cyan` 192, iso `disco_ball` 192.
- **Art**: `rhythm_stage`, `rhythm_booth` (`neon`), `rhythm_afterparty` (`party_bright`).
- **Unity**: `ground_texture: "hex_floor"`, `sky: "sky_night_city"`, `pixels_per_unit: 100`.
- **Budgets**: `stage_truss` and `cake` large (5600); most gear medium (3000); `neon_note`
  and `gift_box` small (1200).
- **Colliders**: `hull` for tripod spotlight, `box` for speakers, decks and instruments,
  `cyl` for mic, drum and balloons; `neon_note` and `disco_ball` have none.
- **Unity FX**: emissive materials export with HDR intensity and additive FX planes render
  as unlit additive; `GameKitPulse` makes light children flicker on neon props.

## Brief checklist

1. Stage rig (truss + 2 speakers + 2 spotlights) and at least three instruments.
2. Neon notes in 2-3 lane colours.
3. One reward cluster (`trophy`/`cake`/`gift_box`/`balloon_cluster`).
4. `neon` stage frame + `party_bright` celebration frame; `hex_floor` + `night_city` sky.
5. Check the art at full resolution: neon cores visible, bloom not blown out, dark floor glossy.

See also: [../prop-catalog.md](../prop-catalog.md) · [../cinematic.md](../cinematic.md)
