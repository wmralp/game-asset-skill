# Art direction rules (2D)

These rules are what make a set look professional instead of random. The 3D rules follow
in [3D art direction](#3d-art-direction-gamekit3d).

## Consistency (the most important part)
- **One palette per game.** Take every colour from `palettes.json` (or a new
  palette you add there). Do not invent extra hexes per asset.
- **One light direction:** top, slightly left. Highlights on top edges,
  bevels/shadows on the bottom. `draw.styled` already does this.
- **One outline rule:** same outline style and relative weight on every
  gameplay object (~4-5% of the object size). UI glyphs use their own,
  heavier rule (white fill + dark ink outline). Pixel art uses 1 px.
- **One corner radius family:** tiles ~18% of size, buttons ~40% of height
  (pill), panels ~8% of the short side.
- **One style keyword per set** (`glossy`, `jelly`, `flat`, `toon`, `soft`).
  Mixing glossy blocks with flat icons is fine only if it is deliberate
  (e.g. flat UI glyphs over glossy gameplay pieces).

## Colour
- Shades come from `palette.ramp(color)`: highlight, light, base, dark,
  outline. Shadows shift hue slightly cool and keep saturation; highlights
  shift slightly warm. Never darken by mixing with pure black (looks muddy).
- Gameplay pieces must be distinguishable by **hue and value**, not hue
  alone (colour-blind players). Give each piece a different lightness
  where possible, or add a symbol per colour.
- Backgrounds: lower saturation and contrast than gameplay pieces. The
  player's eye must land on the pieces first. Use the palette's `bg` pair.
- Text on buttons: white with a dark ink outline works on every colour.
  Check contrast with `palette.contrast(a, b)`; aim for >= 4.5 for body
  text, >= 3 for big bold labels.

## Size and readability
- Design at the **largest** scale you ship (@3x for mobile), downsample for
  the rest. `make_assets.py` does this when `scales` is set.
- Check the @1x version: if a detail disappears, remove it. At 32 px and
  below use simpler silhouettes, thicker outlines, no gloss dots.
- Typical @1x sizes for a portrait phone game (360x640 logical):
  - grid tile 40-64, collectible icon 32-64, HUD icon 24-40
  - button 200-260 x 64-84, round button 56-72
  - panel 300-360 wide, progress bar 200-280 x 20-32
  - background 1080x1920 (or 1242x2688 for tall iPhones) as a full image
- Touch targets: at least 48 dp (Android) / 44 pt (iOS).
- Leave padding: outlines and drop shadows must not touch the image edge.
  `check_assets.py` flags this.
- Prefer even sizes so @1x/@2x halves are exact.

## Silhouette first
Every icon should be recognisable as a solid black silhouette. If it is
not, simplify the shape before adding shading.

## States and variants
- Buttons: normal, pressed (face pushed down), disabled (grey, 85% alpha).
- Toggles: on/off. Tiles: normal, plus optionally highlighted (glow) and
  "ghost" preview (same tile at ~40% alpha, done in-engine).
- Keep every state the **same canvas size** so they swap without jumping.

## Animation / FX
- Effects use few colours: white + one palette colour.
- Particles (`orb`, `sparkle`) are meant for additive blending in-engine.
- Sprite sheets: equal frame size, frames left-to-right, 8-12 frames for a
  short burst at 24-30 fps.

## Pixel art
- Choose a canvas (16x16, 24x24, 32x32), one limited palette (`retro8`
  or 4-8 colours), 1 px dark outline, light from top-left.
- Scale only by whole numbers with nearest-neighbour. Never smooth-scale.
- Avoid single stray pixels ("pillow shading" and noise).

## Originality
Generic genre vocabulary is fine: coloured blocks, coins, gems, hearts,
stars, chests, swords, slimes, arrows. Do not reproduce named characters,
mascots, logos, title art, distinctive icon designs or exact UI layouts of
existing games or brands, and do not give assets their names.

---

# 3D art direction (gamekit3d)

The same consistency rules apply in 3D: one palette, one light direction, one style. The
3D library adds genre-tuned defaults so a set looks like the genre before you touch a
single colour. Per-genre briefs are in [genres/](genres/README.md); the renderer and
presets are in [cinematic.md](cinematic.md).

## Conventions

- **Y up, 1 unit = 1 metre, pivot at the centre of the base (y = 0), front = +Z.** Every
  catalog prop and `Kit` helper follows this; keep custom meshes on the floor too.
- **Scale reference:** character 1.6-1.8 m, door 2 m, fence 0.8-1 m, crate 1 m, barrel
  0.9 m, lantern post 2.5 m, cottage 4 x 4 x 3 m, tree 2-3 m, coin 0.7 m (pickups are
  deliberately oversized to read at distance).
- **Flat shading** is the house style (`"shading": "flat"`): crisp facets, readable
  silhouettes. Use `"smooth"` only for kits dominated by rounded organic forms.
- **Material names are roles** (`wall`, `roof`, `wood`, `metal`, `glow`, `fx_halo`), not
  part names - shared names become shared materials in Unity.
- **Emissive is hierarchy:** one or two glow colours per prop; glow marks the focal or
  interactive element. Flames: `ember` outer, `glow` mid, `cream` core (`add_flame`).
  Additive FX (`k.fx`, `add_halo`) only for fire, halos, portals, runes, beams, screens.

## Palettes

3D colours resolve in this order: **palette `colors`/`ui` → semantic 3D table → the
given palette** (the 2D `candy` palette when no palette is passed); an unknown name
raises `KeyError` (full details in [3d-guide.md](3d-guide.md#colour-keys)). Pick the
genre palette first; the 8 hue keys `red, orange, yellow, green, teal, blue, purple,
pink` exist in every palette, so recolouring props through them always works.

| Genre | Palette | Signature colours | Mood |
|---|---|---|---|
| Cozy | `cozy` | cream `#F6EBD8`, wood `#B9825A` / `#7A5338`, terracotta `#D97757`, leaf `#6FAE68`, glow `#FFD27A` | warm, hand-made, golden hour |
| FPS | `fps` | gunmetal `#3A404B`, steel `#A7AFBA`, olive `#5B6B44`, hazard `#F2C230`, rust `#8B4A2B` | gritty, tactical, utilitarian |
| RPG | `rpg` | steel `#B4BAC4`, gold `#F2C14E`, stone `#9A9791`, leather `#7A4B2E`, arcane `#8C5BFF`, ember `#FF7A2E` | heroic, ornate, magical |
| MOBA / BR | `moba` / `br` | `moba`: team_blue `#3F8CFF`, team_red `#E0473E`, gold `#FFC94D`, glow `#7DF9FF`, grass `#6DBE5A`; `br`: blue_team, grass `#7FA35E`, sand, hazard | readable top-down, saturated team colours |
| Horror | `horror` | stone `#77797A`, iron `#3F444D`, bone `#D6CFB8`, blood `#7D1A25`, sick `#9DB36A`, glow `#FFC56B` | cold, desaturated, small warm lights |
| Survival | `survival` | canvas, rope, wood, iron, moss, ember | scavenged, earthy |
| Puzzle | `puzzle` | gold `#FFD23F`, glow `#7DF9FF`, arcane `#7C5CFF`, ice `#A9E4FF`, hazard `#FF9A3C` | clean, bright, logical |
| Rhythm | `rhythm` | neon_pink `#FF3CF2`, neon_cyan `#2EF2E2`, neon_purple `#B04CFF`, stage `#2A2140`, glow `#FFE45C` | night stage, high contrast |
| Party | `party` | red `#FF5A6E`, orange `#FF9F43`, yellow `#FFD93D`, green `#4CD97B`, teal `#2ED3C6`, blue `#4D9BFF`, purple `#A66BFF`, pink `#FF6FCF` | toy-like, cheerful, saturated |
| Classic / general 2D palettes | `candy`, `pastel`, `neon`, `forest`, `retro8`, `ocean` | - | also valid for 3D via the same palette keys |

`"white"` and `"black"` are not keys: use `cream`, `stone_light`, `glass`, `dark`,
`void`, or a hex value. Keep hex colours to accents that the palette does not cover.

## Materials: roughness & metallic

| Family | roughness | metallic | Notes |
|---|---|---|---|
| Wood, bark, rope, canvas, leather, fabric | 0.85-0.95 | 0 | never shiny except varnished furniture (0.6-0.7) |
| Stone, brick, concrete, dirt, grass, moss | 0.85-0.95 | 0 | mossy stone slightly higher roughness |
| Painted / plastic / ceramics / toys | 0.4-0.65 | 0 | party/puzzle props read as lacquered toy plastic |
| Metal (steel, iron, gold, gunmetal) | 0.3-0.5 | 0.8-1.0 | gold 0.3-0.4; worn/rusty metal metallic 0.4-0.7 |
| Glass, ice, crystal, gems | 0.08-0.25 | 0 | `alpha < 1` for glass; gems use emissive 1.5-2.5 |
| Emissive solids (lamps, screens, neon tubes) | 0.2-0.4 | 0 | `emissive` + `emissive_strength` 1.5-3.0 |
| Additive FX (`k.fx`, halo) | - | - | `unlit=True`, `alpha` 0.15-0.55, `strength` 2-3.5 |

Emission strength guide: small windows / eyes 1.2-1.8; lamps and neon tubes 2-2.6; flames
and cores 2.6-3.2; portal/beam cards 2.5-3.5 * alpha 0.3-0.5. If a scene blooms out, lower
the strength before lowering the preset's bloom.

## Modelling principles

- **Silhouette first.** A prop must read as a solid black shape: one dominant mass, 2-4
  medium shapes, a few accents. Add a tilt, a lean or one asymmetrical detail.
- **Chunky proportions.** Exaggerate what the player interacts with; thick posts, big
  locks, oversized signs. Thin geometry shimmers and disappears in LODs.
- **Bevel the big edges** (0.02-0.05 m) so light catches corners; leave small parts sharp.
- **Ground everything.** Bases on y = 0, foundations wider than the body above them, feet
  and skids on furniture and machines.
- **3-5 colours per prop**, one accent. Tint large surfaces with the palette's base
  colours; reserve saturated hues for focal elements (team colour, glow, warning stripes).
- **Genre tells:** cozy = rounded roofs, flowers, warm windows; FPS = flat armour plates,
  hazard stripes, sandbags and cables; RPG = stone + gold trim + banners + torches; MOBA =
  chunky plinths, team-coloured crystals, lanes; horror = broken silhouettes, moss,
  rust, shackles, a single warm lamp; puzzle = 1 m modules, gold mechanisms, coloured
  state glows; rhythm = trusses, speaker stacks, neon tubes, dark stage; party = fat
  rounded props, confetti colours, tabletop centres.

## Lighting & presentation

- Use the genre's **cinematic preset** (table in [cinematic.md](cinematic.md)) for every
  image in a delivery, optionally one alternate preset for a deliberate second mood.
- Warm key + cool fill for cozy/RPG; cold key + green rim for horror; magenta key + cyan
  fill for rhythm; high desaturated sun for FPS; even bright sun for MOBA.
- The art image is part of the art direction: compose it like the game camera would see
  it (see [design-process.md](design-process.md#6-stage-and-light)).

## 3D review checklist

- [ ] Silhouette reads at 128 px; prop type and function are obvious.
- [ ] Same palette as the 2D UI; no stray hue; 3-5 colours per prop.
- [ ] One glow family per scene; additive cards small and subtle.
- [ ] Roughness/metallic within the family bands above; metal actually reads as metal.
- [ ] Pivot on the floor, front +Z, real-world scale against the reference objects.
- [ ] Flat shading (unless organic/smooth kit), consistent bevel sizes.
- [ ] LODs generated, triangle counts inside budget classes ([optimization.md](optimization.md)).
- [ ] Art frames use one preset, clear focal point, grounded props, nothing cut off.
- [ ] No recognisable existing game's character, logo, building or item.
