# Exporting for engines

All exports are straight-alpha PNG (RGBA8888) with edge-colour bleeding,
which every engine below accepts.

## Folder layout produced by make_assets.py
```
out/my_game/
  block_red.png  block_red@2x.png  block_red@3x.png   # scale_set
  atlas.png  atlas.json                               # TexturePacker JSON Hash (@1x frames)
  fx_burst_sheet.png  fx_burst_sheet@3x.png           # animation grids
  app_icon/  (playstore-512, android/mipmap-*, ios/icon-*)
  manifest.json  _preview.png
```

## Unity (3D models)
Use the `unity` option of `make_3d.py` (see `3d-guide.md`): it produces a
`GameKit` folder that sets itself up when dragged into `Assets/` (materials
for Built-in/URP/HDRP, prefabs with colliders, texture and skybox settings).

## Unity (2D)
- Import PNGs into `Assets/Sprites/`. Texture Type: *Sprite (2D and UI)*.
- Pixels Per Unit: use your @1x tile size (e.g. 64) so one tile = 1 unit.
- Filter Mode: *Bilinear* for smooth art, *Point (no filter)* for pixel art.
  Compression: *None* or high quality for UI.
- Animation sheet: Sprite Mode *Multiple* → Sprite Editor → Slice → *Grid By
  Cell Size* with the frame size from `manifest.json`.
- Atlas: use Unity's own Sprite Atlas (Create → 2D → Sprite Atlas) on the
  individual PNGs; you do not need `atlas.json`.
- UI buttons: set Image type *Sliced* only if you add 9-slice borders in the
  Sprite Editor; otherwise use *Simple* at native size.
- Use the @3x files on high-density targets, or import @2x and let the
  Canvas Scaler (Scale With Screen Size, reference 1080x1920) handle it.

## Godot 4
- Copy into `res://assets/`. In the Import dock: Filter *Linear* (smooth)
  or *Nearest* (pixel art; set Project Settings → Rendering → Textures →
  Default Texture Filter = Nearest).
- Animation: `Sprite2D` with `hframes`/`vframes` from manifest, or
  `AnimatedSprite2D` → SpriteFrames → *Add frames from sprite sheet*.
- For UI use `TextureButton` (normal/pressed/disabled textures map to the
  button_states files).

## Phaser 3 / PixiJS / Cocos / libGDX
- `atlas.json` is TexturePacker *JSON Hash*.
  - Phaser: `this.load.atlas('ui', 'atlas.png', 'atlas.json')`, then
    `this.add.image(x, y, 'ui', 'block_red')`.
  - Pixi: `await PIXI.Assets.load('atlas.json')`.
- Sheets: `this.load.spritesheet('burst', 'fx_burst_sheet.png', {frameWidth, frameHeight})`.
- For HiDPI web, load the @2x atlas (run `save_atlas` on @2x images) and
  set the game resolution/zoom accordingly.

## Flutter
Put files as Flutter expects resolution-aware assets:
```
assets/images/block_red.png
assets/images/2.0x/block_red.png
assets/images/3.0x/block_red.png
```
(rename `@2x`→`2.0x/` folder). Declare `assets/images/` in `pubspec.yaml`;
`Image.asset('assets/images/block_red.png')` picks the right density.
For Flame, an atlas can be read with `flame_texturepacker`.

## Android (native / Jetpack Compose)
- `export.android_set(img, "app/src/main/res", "block_red")` writes
  `drawable-mdpi ... drawable-xxxhdpi`. Draw the master at xxxhdpi (4x).
- Launcher icons: `export.app_icons(master_1024, "out/app_icon")` writes
  legacy `ic_launcher.png` and adaptive `ic_launcher_foreground.png` per
  density (art kept in the 66/108 safe zone). Add a background colour or
  layer in `mipmap-anydpi-v26/ic_launcher.xml`.
- Play Store: 512x512 icon (`playstore-512.png`), feature graphic
  1024x500 (make with `assets.background(1024, 500, ...)` + your logo art).

## iOS (SpriteKit / Xcode)
- Use `name.png`, `name@2x.png`, `name@3x.png` in an asset catalog image set.
- App icon: `ios/icon-1024.png` (opaque, no transparency, no rounded
  corners - iOS masks it). Xcode 14+ only needs the 1024 file.

## Optimising file size
- Lossless: `oxipng -o 4 *.png` or `pngcrush`. Lossy but great for UI:
  `pngquant --quality 70-90`. WebP is fine for web/Android.
- Keep textures <= 2048 px (4096 hard limit on many phones).
