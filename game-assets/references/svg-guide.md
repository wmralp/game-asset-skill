# Hand-written SVG game assets

Use SVG when the user wants vector files (web games, scalable UI, editing in
Figma/Inkscape). Follow the same art direction as the raster kit.

## Template
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <defs>
    <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FF8A95"/>   <!-- ramp light -->
      <stop offset="0.55" stop-color="#FF4D5E"/><!-- base -->
      <stop offset="1" stop-color="#D6283A"/>   <!-- dark -->
    </linearGradient>
    <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0.6"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <!-- shadow -->
  <rect x="10" y="14" width="108" height="104" rx="20" fill="#000" opacity="0.28"/>
  <!-- outline + body: stroke drawn by a slightly larger shape keeps width exact -->
  <rect x="8" y="8" width="112" height="104" rx="22" fill="#7A0F1C"/>
  <rect x="12" y="12" width="104" height="96" rx="18" fill="url(#body)"/>
  <!-- bottom bevel -->
  <path d="M12 92 h104 v-2 a18 18 0 0 1 -18 18 h-68 a18 18 0 0 1 -18 -18z" fill="#B81E30" opacity="0.6"/>
  <!-- gloss + specular -->
  <path d="M18 22 q46 -10 92 0 v22 q-46 18 -92 6z" fill="url(#gloss)"/>
  <ellipse cx="32" cy="28" rx="6" ry="4.5" fill="#fff" opacity="0.9"/>
</svg>
```

## Rules
- Always set `viewBox`; design on a 128 or 256 grid; snap to whole units.
- Get colours from `palettes.json` and shades from `gamekit.palette.ramp`
  (`python3 -c "import sys;sys.path.insert(0,'scripts');from gamekit import ramp;print(ramp('#FF4D5E'))"`).
- Use filled shapes for outlines (outer shape in ink colour, inner shape on
  top) rather than `stroke` when the outline must stay constant after
  scaling in engines that scale strokes oddly.
- No `<text>` in final assets (fonts differ per machine) - convert text to
  paths in an editor, or render text with gamekit into PNG.
- No external images, no scripts, no filters for core art (blur filters
  render differently and slowly in many engines). Fake soft shadows with
  semi-transparent shapes.
- Keep IDs unique per file (prefix with the asset name) so SVGs can be
  inlined together on a web page.
- Rasterise with `scripts/svg_to_png.py` and review the PNG like any other asset.
