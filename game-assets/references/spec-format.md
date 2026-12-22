# JSON spec format (make_assets.py)

```json
{
  "palette": "candy",              // name in palettes.json
  "palette_data": { ... },          // optional: inline palette instead (same shape as palettes.json entries)
  "out": "out/my_game",            // overridden by --out
  "scales": [1, 2, 3],              // drawn at max scale, downsampled; omit for single size
  "atlas": true,                    // pack @1x assets (not backgrounds) into atlas.png/json
  "preview": true,                  // write _preview.png
  "assets": [ { "type": "...", "name": "...", ... } ]
}
```

Sizes are **@1x logical pixels**. Colours are palette keys (`red`,
`primary`, `panel`...) or hex (`"#FFAA00"`). `"colors": [..]` on any entry
repeats it per colour; use `{color}` in `name`.

| type | options (defaults) |
|---|---|
| block | size 64, color, style glossy, shape square/circle/hex/diamond, glow (colour or true) |
| gem_block | size 64, color |
| empty_cell | size 64, color (ink) |
| board | cols 8, rows 8, cell 40, gap 3, frame, cell_color |
| icon | shape star/heart/gem/bolt/shield/crown/drop/gear/hex/circle, size 64, color, style |
| coin | size 64, color yellow, mark star (or any icon shape) |
| glyph | glyph play/pause/check/cross/plus/arrow/home/sound/gear, size 48, fill #FFF, ink, direction (arrow), on (sound) |
| button | w 220, h 76, label, color primary, glyph, font (path) |
| button_states | same as button; writes _normal, _pressed, _disabled |
| round_button | size 72, glyph pause, color secondary |
| panel | w 360, h 260, color panel, header (text), header_color secondary, ink, font |
| progress | w 260, h 30, value 0.6, color primary |
| toggle | w 90, h 46, on true, color primary |
| background | w 1080, h 1920, pattern none/dots/stripes/grid/bokeh/confetti/rays, seed 7, intensity 1 (not scaled) |
| sparkle / orb / ring | size, color |
| confetti | size 16, color |
| burst | size 96, color, frames 8 → `<name>_sheet[@Nx].png` |
| pixel | grid [rows], map {char: hex}, scale 8, outline hex, shade true |
| app_icon | motif blocks or icon shape, color, size 1024 → `app_icon/` folder |

Text uses the first font found from: `font` option, `$GAMEKIT_FONT`, Inter
ExtraBold, DejaVu Sans Bold, Liberation Sans Bold, Arial Bold. Pick a font
that has every glyph you need (e.g. Turkish ç ğ ı İ ö ş ü) and whose licence
allows bundling in a game (Inter, Nunito, Baloo 2, Fredoka are OFL).
