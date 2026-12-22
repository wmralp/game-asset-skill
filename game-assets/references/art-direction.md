# Art direction rules

These rules are what make a set look professional instead of random.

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
