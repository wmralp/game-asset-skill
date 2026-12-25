# Cinematic key art & effect models

`gamekit3d.cinematic` turns any `Mesh` - a single prop or a merged scene - into a finished
key-art frame with **no GPU, no Blender and no external tools** (numpy + Pillow only).
It is what makes 3D output look like a rendered game, not a screenshot of a mesh viewer.

![Cinematic presets on one campfire](../../docs/cinematic-presets.png)

## What the renderer does

Perspective camera with automatic framing -> soft shadow-mapped key light -> GGX
specular + metallic -> hemisphere ambient -> rim light -> exponential fog -> a procedural
studio floor that catches shadows and reflections -> MRT pass for **additive FX**
(emissive materials, flames, halos, portals, runes) -> floating particles (dust, embers,
fireflies, confetti, bokeh) -> bloom -> ACES filmic tonemap -> depth of field ->
chromatic aberration -> colour grade (exposure, contrast, saturation) -> vignette ->
film grain -> letterbox.

It renders at 2x supersampling by default (automatic step-down when width x height x ss^2
would exceed ~5.2 megapixels) and returns a PIL RGB image.

## Quick start

**From a spec** (recommended - art is rendered after the models, in the same palette):

```json
"art": [
  {"name": "cozy_village", "preset": "golden_hour", "width": 1280, "height": 720,
   "items": [
     {"prop": "cottage", "at": [0, 0, 0]},
     {"prop": "well", "at": [3.9, 0, 1.7], "rotate": 22},
     {"prop": "bench", "at": [2.6, 0, -1.75], "rotate": -18},
     {"prop": "pine_tree", "at": [-3.4, 0, 0.9], "scale": 1.45}
   ],
   "pitch": 14, "fov": 24, "margin": 0.05},
  {"name": "armory_shot", "model": "rpg_sword", "preset": "studio",
   "width": 960, "height": 540, "yaw": 40}
]
```

Art entries take `name`, `model` | `prop` | `items`, `preset`, `width`, `height`, and then
**any per-shot override** from the table below as extra keys.

**From Python:**

```python
from gamekit3d import cinematic
img = cinematic.render_cinematic(mesh, 1280, 720, "golden_hour", pitch=14, margin=0.05)
img.save("art/village.png")
cinematic.key_art(mesh, "art/village.jpg", 1280, 720, "golden_hour")   # PNG or JPEG by extension
cinematic.presets()                                                     # sorted list of 14 names
```

**Test at low resolution while iterating:** 480 x 270 renders in ~1-4 s; 1280 x 720 in
~10-25 s depending on the mesh. Use `--no-art` to skip art for quick model builds and
`--only a,b` to rebuild only selected models (art entries still render unless you also
pass `--no-art`).

## Presets (14 + aliases)

Every preset bundles sky gradient, key/fill/rim lights, ambient, fog, floor, bloom,
colour grade, camera, particles, stars and DOF. Genre defaults are listed in
`catalog.GENRES[genre]["preset"]`.

| Preset | Look | Use it for | Camera (yaw / pitch / fov) | Signature elements |
|---|---|---|---|---|
| `studio` | neutral product shot | gear line-ups, catalogue/README art, blockouts | 34 / 20 / 26 | dark slate sky, soft warm key, blue fill, glossy dark checker floor, dust |
| `golden_hour` | warm low sun, long shadows | cozy exteriors, farms, villages, hero shots | 38 / 12 / 26 | peach fog, warm key at 20 deg, amber dust |
| `cozy` | honey morning light | gentle interiors, café scenes, soft character shots | 38 / 20 / 27 | blue-to-peach sky, soft warm key, lifted contrast |
| `puzzle_clean` | bright, crisp daylight | puzzle rooms, "clean" product shots, UI art | 35 / 26 / 26 | white key at 52 deg, blue slate floor, minimal grain |
| `party_bright` | saturated candy gradient | party, social deduction, quiz, celebration | 36 / 17 / 27 | purple-to-pink-to-orange sky, confetti particles, pink fog |
| `toybox` | playful tabletop studio | tabletop props, blocks, dice, cards, family-friendly shots | 35 / 18 / 26 | bright blue-pink sky, pastel fog, soft key |
| `epic` | sunset + violet kicker | RPG town, bosses, portals, loot chests | 36 / 15 / 26 | orange horizon, violet rim, embers, letterbox |
| `moonlight` | blue hour, full moon | night bunkers, magic items, RPG portals | 36 / 16 / 26 | deep blue sky, crisp cool key, high stars, DOF |
| `dusk` | violet twilight, fireflies | campfires, jungle, mystery shots | 36 / 10 / 26 | indigo sky, coral horizon, fireflies, letterbox |
| `noon_tactical` | harsh midday, gritty | FPS outposts, weapons, cover, BR fields | 32 / 16 / 26 | high sun, desaturated grade, film grain |
| `moba_arena` | high sun, top-down | MOBA lanes, towers, battle-royale drops | 40 / 34 / 26 | sun at 58 deg, bright even light, low fog |
| `horror` | cold moon, green fog | graveyards, ritual rooms, dark bunkers | 34 / 10 / 26 | blue-black sky, green rim/fill, dense fog, heavy vignette + grain + letterbox |
| `neon` | magenta + cyan stage neon | rhythm stages, booths, night arcades | 33 / 13 / 25 | magenta key + cyan fill, bloom 0.50, bokeh, DOF, stars, letterbox |
| `night_city` | neon skyline, bokeh | rhythm afterparties, city roofs, night scenes | 35 / 13 / 25 | cyan key + magenta fill, violet rim, bloom 0.52, 40 bokeh, DOF |

**Aliases:** `daylight` -> `puzzle_clean`, `party` -> `party_bright`, `moba` ->
`moba_arena`, `night` -> `moonlight`, `sunset` -> `golden_hour`, `tactical` ->
`noon_tactical` (`cozy` maps to itself).

## Per-shot overrides

Pass any of these keys to `render_cinematic(..., **overrides)`, `key_art(...,
**overrides)` or as extra keys in an art entry. Unknown keys and `None` values are
ignored. Full preset dicts can also be edited through `cinematic.get_preset(name,
**overrides)`.

| Key | Type | Effect |
|---|---|---|
| `yaw`, `pitch` | degrees | orbit the camera around the model (pitch 0 = eye level, 90 = top-down) |
| `fov` | degrees | camera field of view (smaller = longer lens, more "product shot") |
| `margin` | 0-0.3 | extra breathing room around the auto-framed subject |
| `exposure` | multiplier | overall brightness (1.0 = preset) |
| `contrast` | multiplier | tonal contrast around mid-grey |
| `saturation` | multiplier | colour saturation (0.94 horror, 1.2 night_city) |
| `vignette` | 0-1 | darkening toward the corners |
| `grain` | 0-0.1 | film grain amount |
| `chroma` | ~0.001-0.003 | chromatic aberration on the edges |
| `letterbox` | 0-0.15 | cinematic bars (fraction of height per bar) |
| `bloom` | float / dict / false | number sets `strength`; dict merges `{threshold, strength, radius}`; `false` turns bloom off |
| `floor` | dict / false | `false` removes the floor; dict merges `{a, b, checker, rough, metal, gain}` (hex colours) |
| `shadows` | bool | enable/disable the shadow map |
| `dof` | 0-1 | depth-of-field strength (blur far from the focus plane) |
| `focus` | float | shift the focus plane (+ = farther, - = closer, relative to the subject) |
| `ss` | int | supersampling factor (set by `quality`; 1 = fast draft, 3-4 = print) |
| `seed` | int | particle / grain seed |
| `shadow_res` | int | shadow-map resolution (default 1024 at >=1024 px, else 768) |
| `fx` | dict | `ambient`: multiplier on additive FX brightness; `env`: multiplier on environment reflections |
| `quality` | draft/standard/high/ultra | see [Quality levels](#quality-levels-v22) |
| `rays`, `flare`, `streaks`, `mist`, `ao`, `look` | see below | [Cinematic effects](#cinematic-effects-v22) |
| `time_of_day`, `sun_az`, `sun_el`, `clouds`, `soft_shadows` | see below | [Sun and shadows](#sun-time-of-day-and-realistic-shadows-v22) |

Examples: `"bloom": {"strength": 0.4, "threshold": 1.0}`, `"floor": {"a": "#2b3350", "b":
"#232a44", "checker": 1.0, "rough": 0.4, "metal": 0.2}`, `"floor": false` for floating
islands and UI art, `"letterbox": 0.0` to remove bars from `epic`/`neon`.

## Quality levels (v2.2)

Every frame can be rendered at four quality levels: `"quality": "draft" | "standard" |
"high" | "ultra"` on an art entry, `"quality"` at the top of a spec, or
`make_3d.py --quality high`. Standard is the default and matches v2.1.

| Level | Supersampling | Shadow map | Shadow edge | Ambient occlusion | Light-ray steps | Use for |
|---|---|---|---|---|---|---|
| `draft` | 1x | 768 | hard (PCF 3x3) | off | 24 | quick looks while iterating |
| `standard` | 2x | 1024 | hard (PCF 3x3), soft with a sun | off | 40 | everyday key art |
| `high` | 3x | 2048 | soft, contact-hardening | 12 samples | 64 | store pages, trailers, portraits |
| `ultra` | 4x | 3072 | soft, contact-hardening | 20 samples | 96 | print, hero shots (slow) |

Budgets stop a huge frame from running out of memory: supersampling drops a step when
`width x height x ss²` is over the level's pixel budget. `ss`, `shadow_res` and `ao`
still override a single setting.

## Cinematic effects (v2.2)

All effects are off unless asked for. A number sets `strength`; a dict sets the options.

| Key | Options | What it does |
|---|---|---|
| `rays` | `strength` 0.6, `decay` 0.965, `steps` | god rays / light shafts from the sun or the brightest sky area, blocked by the subject |
| `flare` | `strength` 0.5 | lens flare ghosts along the line from the sun through the frame centre (only when the sun is in view) |
| `streaks` | `strength` 0.35, `threshold` 1.6, `color` | anamorphic horizontal streaks on bright lights (neon, lamps, flames) |
| `mist` | `strength` 0.5, `height` 0.35, `color` | low ground mist that lies in hollows and thins with height |
| `ao` | samples (int) | screen-space ambient occlusion; `ao_strength` 0.5 |
| `look` | `teal_orange`, `bleach`, `noir`, `vintage`, `cold`, `warm`, `dreamy` | film look (split toning + contrast + saturation); `look_strength` 0-1 |

```json
{"model": "castle_tower", "preset": "epic", "quality": "high",
 "rays": 0.8, "mist": {"strength": 0.5, "height": 0.25}, "look": "teal_orange"}
```

## Sun, time of day and realistic shadows (v2.2)

Give a shot a clock time and the renderer places a physical sun: `"time_of_day": 17.5`
(hours, 6 = sunrise, 12 = noon, 18 = sunset). It sets, from the sun's height:

- **direction:** the sun rises on the camera's left, peaks at about 62 degrees and sets on the
  right, so morning and evening shadows are long and noon shadows are short;
- **colour:** colour temperature from about 1900 K at the horizon (orange) to 5800 K
  (white) when high, the sky fill on the opposite side stays blue;
- **strength:** a low sun is dimmer, the ambient sky light warms and cools with it;
- **shadow edges:** contact-hardening soft shadows (PCSS). The penumbra grows with the
  distance between the caster and the ground, like a real sun: sharp where a post meets
  the floor, soft at the tip of a long evening shadow;
- **shadow reach:** the shadow map widens for a low sun so long shadows are not cut off;
- **sun disc:** when the sun is behind the subject it appears in the sky and feeds
  `rays` and `flare`.

| Key | Meaning |
|---|---|
| `time_of_day` | hour 0-24 (sets azimuth and elevation) |
| `sun_az`, `sun_el` | set the sun direction directly (degrees, azimuth relative to the camera like `key.az`); override `time_of_day` |
| `clouds` | 0 clear … 1 overcast: dimmer sun, wider softer shadows, greyer sky, more sky light |
| `soft_shadows` | force soft contact-hardening shadows on (`true`) or off (`false`) |

`cinematic.sun_position(hour)` and `cinematic.sun_light(az, el, clouds)` return the same
values for your own code. Unity's `GameKitSun` uses the same sun path, so a frame and the
game agree.

## Camera moves and clips (v2.2)

`cinematic.clip(mesh, "art/hero.webp", 640, 360, preset, move="orbit", frames=36, fps=18)`
renders a short animated WebP (or GIF by extension). Moves: `orbit` (full turn, set
`degrees`), `dolly` (side slide), `crane` (rise and tilt down), `push_in` (slow zoom),
`reveal` (start low and close, pull back and up) and `timelapse` (camera still, the sun
crosses the sky from `start` to `end` hours, default 7 to 18.5, so the shadows sweep).
`frames_dir=` also saves the PNG frames for a video editor. In a spec:

```json
{"model": "cottage", "preset": "golden_hour",
 "clip": {"move": "timelapse", "frames": 24, "start": 7, "end": 18.5, "width": 640, "height": 360}}
```

Clips render at `standard` quality (`"quality"` inside `clip` changes it). Use 24-36
frames at 480-640 px for store previews; GIF is larger and limited to 256 colours.

## Composing key art

Auto-framing fits the **whole mesh** in view, with the camera orbiting its centre. Good
key art is therefore 80 % staging:

1. **One hero, three to six supporting props, one ground element** (a floor area, tiles,
   a platform). More than ~12 items in one frame becomes noise.
2. **Stage in depth**: hero slightly off-centre, supporting props in front-left and
   front-right at 0.6-1.2 m, tall silhouettes behind (trees, towers, banners). Rotate
   props 5-30 degrees off-axis so nothing looks grid-aligned.
3. **Keep everything grounded at y = 0**; use `at: [x, 0, z]` only. Lift props only for
   real reasons (a bird on a roof).
4. **Use the preset's camera defaults** (table above) and adjust one or two values. For
   wide establishing shots reduce `pitch` to 10-14 so the horizon and sky gradient show;
   for tabletop/gameplay shots raise `pitch` to 24-34.
5. **Frame tight**: `margin` 0.04-0.08 for hero shots, 0.1-0.14 for product shots.
   Reduce `fov` to 24-26 for a longer lens (less distortion, more "rendered").
6. **Aspect ratios**: 16:9 (1280 x 720) for hero/README, 960 x 540 for kit galleries,
   4:5 or 1:1 (e.g. 1080 x 1350, 1024 x 1024) for posters and store capsules. The camera
   auto-fits any aspect; `letterbox` works in any ratio.
7. **One look per set**: use one preset (plus one mood variant, like `golden_hour` +
   `dusk`) for every image in a delivery so the gallery reads as one game.

`examples/genres/*.json` and `examples/showcase.json` contain complete `art` lists with
staged `items` - copy their layouts as a starting point.

## FX & emissive models

Emissive and additive parts are what make a frame feel alive. They are modelled geometry
with real materials, so the same model glows in the cinematic renderer, becomes HDR
emissive + additive unlit materials in Unity, and stays emissive (with unlit translucent
FX) in glTF viewers:

| Technique | Code | Notes |
|---|---|---|
| Emissive solid | `emissive=k.col("glow"), emissive_strength=2.2` on `k.box/cyl/sphere/...` | windows, lamp glass, screens, gems, neon tubes, eyes. Strength 1.5-3 for lit surfaces |
| Flame | `add_flame(k, at, height=0.5, width=0.17, lean=0.0)` | 3 nested emissive cones (outer -> mid -> core) with rising strength; add a halo at the base |
| Halo / glow orb | `add_halo(k, at, radius=0.5, color="glow", alpha=0.32, vertical=True)` | additive octagonal cards stacked 3x for falloff, crossed for all angles |
| Additive card | `k.fx(M.disc(0.6, 24), "fx_portal", "arcane", at=(0, 1.2, 0), rot=("x", 90), alpha=0.45, strength=3.0)` | portals, rune circles, pads, beams, light cones, screens in the air |
| Light cone | `k.fx(M.cone(0.8, 2.0, 12), "fx_beam", "glow", at=..., alpha=0.12, strength=2.0)` | spotlights, searchlights, jump pads |

Discipline: **one or two glow colours per prop** (warm `glow`/`ember` for fire and
windows; `arcane` for magic; `neon_pink`/`neon_cyan` for rhythm; `team colour` for MOBA).
Give flames a dark-orange outer lobe and a cream core so bloom has a bright centre and a
controlled falloff. If a frame blooms out, lower `bloom` (float) or the material's
`emissive_strength` - never add a grey overlay.

What the renderer does with FX materials (`Material(unlit=True, alpha<1, double_sided)`):
they are rasterised in a separate **additive pass** with `emissive_strength` and `alpha`
scaling brightness, ignoring shadows and fog, then bloom picks them up. Lit emissive parts
are shaded normally and add `emissive * strength` on top - that is why lamp glass and
windows still show shape.

## Genre recipes

| Genre | Hero preset | Alternate | Staging tips | Playbook |
|---|---|---|---|---|
| Cozy | `golden_hour` | `dusk` for campfires, `cozy` for interiors | cottage front-left, cabin back-right, well between, trees dark behind, fence in foreground; pitch 12-14 | [genres/cozy.md](genres/cozy.md) |
| FPS | `noon_tactical` | `dusk` for moody camps | loadout line-up low pitch; outpost = walls + door + cover + one hazard glow | [genres/fps.md](genres/fps.md) |
| RPG | `epic` | `studio` for gear, `moonlight` for portals | fountain centre-back, market left, board right, pillar pair framing, torches | [genres/rpg.md](genres/rpg.md) |
| MOBA / BR | `moba_arena` | `dusk` for jungle | steep pitch 30-34, team colours mirrored left/right, lane tiles across the middle | [genres/moba.md](genres/moba.md) |
| Horror | `horror` | `moonlight` for bunkers | dead tree hero, mausoleum behind, tilted gravestones, candles; keep pitch 10-12 | [genres/horror.md](genres/horror.md) |
| Puzzle | `puzzle_clean` | `toybox` for block close-ups | orthogonal layout on the 1 m grid, gold mechanisms, cyan/green glow accents | [genres/puzzle.md](genres/puzzle.md) |
| Rhythm | `neon` | `party_bright` for afterparty, `night_city` for skyline | truss back-centre, speakers both sides, low pitch 12-14 to show bokeh | [genres/rhythm.md](genres/rhythm.md) |
| Party | `party_bright` | `toybox` for tabletop, `dusk` for stealth | table centre + podium behind + booths flanking + meeples foreground | [genres/party.md](genres/party.md) |
| Classic | `studio` | `golden_hour` / `dusk` | island platform + trees + pickups; clean catalogue line-up | [genres/classic.md](genres/classic.md) |

## Troubleshooting

| Symptom | Fix |
|---|---|
| Subject too small / too much empty frame | lower `margin` (0.04), raise `fov` slightly, or remove an outlier prop that stretches the bounds |
| Frame cut off | raise `margin` (0.1-0.15) or lower `fov` |
| Too dark / muddy | raise `exposure` 1.05-1.2, use a brighter preset (`cozy`, `puzzle_clean`), check the palette is not `horror`/`dark` at night |
| Neon or windows blown to white blobs | lower `bloom` to 0.2-0.3, lower `emissive_strength` on large surfaces, keep glow on small parts |
| Horizon line in a "product" shot | use `studio`, `puzzle_clean`, `toybox`, or raise `pitch` above 18 |
| Flat, toy-like lighting | add `yaw`/`pitch` change so the key light rakes across faces, add a rim-friendly preset (`epic`, `dusk`, `neon`) |
| Background too busy | `"floor": false` for floating art, or use `studio` with a lower `checker` value |
| Scene looks empty on the floor | add ground props: tiles/platforms, bushes, crates, small props at the hero's feet |
| Render feels slow | drop resolution to 480 x 270 & `ss` 1 while iterating; keep hero art at 1280 x 720 with default `ss` 2 |

## API reference

```python
cinematic.PRESETS           # {name: preset dict (sky, key, fill, rim, amb, fog, floor, bloom, grade, fx, cam, ...)}
cinematic.ALIASES           # {"sunset": "golden_hour", ...}
cinematic.presets()         # sorted preset names
cinematic.get_preset(name="studio", **overrides)   # copy of a preset with overrides applied
cinematic.render_cinematic(mesh, width=1280, height=720, preset="studio", **overrides)  # -> PIL RGB image
cinematic.key_art(mesh, path, width=1280, height=720, preset="studio", **kw)            # -> path (.png/.jpg)
```

See also: [genres/README.md](genres/README.md) · [3d-guide.md](3d-guide.md) ·
[optimization.md](optimization.md)
