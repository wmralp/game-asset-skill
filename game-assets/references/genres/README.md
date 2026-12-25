# Genre playbooks

What to model, how it should look and how to stage it for each game genre this skill
covers. Read the playbook of your genre before writing a 3D spec; each one is a short
art-direction + modelling brief with the exact props, palette, lighting preset, budgets
and key-art recipe the libraries were tuned for.

| Genre key | Playbook | Default palette | Cinematic preset | Skybox | Starter spec |
|---|---|---|---|---|---|
| `classic` | [classic.md](classic.md) | `candy` | `studio` | `day` | `examples/world3d.json` |
| `cozy` | [cozy.md](cozy.md) | `cozy` | `golden_hour` | `sunset` | `examples/genres/cozy.json` |
| `fps` | [fps.md](fps.md) | `fps` | `noon_tactical` | `day` | `examples/genres/fps.json` |
| `rpg` | [rpg.md](rpg.md) | `rpg` | `epic` | `dusk` | `examples/genres/rpg.json` |
| `moba` | [moba.md](moba.md) | `moba` | `moba_arena` | `day` | `examples/genres/moba.json` |
| `horror` | [horror.md](horror.md) | `horror` | `horror` | `night` | `examples/genres/horror.json` |
| `puzzle` | [puzzle.md](puzzle.md) | `puzzle` | `puzzle_clean` | `day` | `examples/genres/puzzle.json` |
| `rhythm` | [rhythm.md](rhythm.md) | `rhythm` | `neon` | `night_city` | `examples/genres/rhythm.json` |
| `party` | [party.md](party.md) | `party` | `party_bright` | `day` | `examples/genres/party.json` |

Every spec can start with `"genre": "<key>"` - palette, art preset and skybox defaults
then follow the table above, and the genre's props work with any palette
(semantic colours fall back to natural values).

![Genre overview](../../../docs/genres-overview.png)

## How the playbooks are organised

1. **Defaults at a glance** - palette, preset, skybox, camera and starter kit.
2. **What the genre needs** - the player's camera, readability and pacing constraints that
   decide shapes and detail level.
3. **Prop vocabulary** - the genre's registered props grouped by gameplay role, with
   budgets and colliders (the full table is in [../prop-catalog.md](../prop-catalog.md)).
4. **What makes it read as the genre** - silhouettes, proportions, materials, emissive
   discipline and the mistakes that break the look.
5. **Building scenes and key art** - clustering rules, camera, preset choices, FX.
6. **Technical recipe** - budgets, colliders, texture sets, skybox and Unity settings.
7. **Brief checklist** - what a complete delivery for that genre contains.

## Mixing genres

- A game built around one genre can borrow **support props** from another on the same
  palette: e.g. FPS bases reuse `sci_fi_wall`, `sci_fi_door`, `sci_fi_floor` in a horror
  bunker; RPG towns borrow `cottage`, `cabin`, `well` from cozy.
- Do not mix two palettes in one set. Recolour the borrowed props through the target
  palette instead (`"palette": "horror"` + cozy props reads as a dilapidated village).
- Pick one cinematic preset per art series; changing presets between shots of the same
  set makes the gallery look like it came from different games.

## Shared rules (all genres)

- Y up, 1 unit = 1 metre, pivot at the centre of the base, front = +Z.
- Budgets: `tiny` 600, `small` 1200, `medium` 3000, `large` 5600, `hero` 9000 triangles.
  `check_assets.py` warns when a model exceeds its class budget.
- One hero prop per scene frame, three to six supporting props, one ground element.
- Emissive accents are earned: one or two glow colours per prop, additive FX only on
  flames, halos, beams, screens and portals.
- Original designs only - never copy a named game's character, logo, weapon or building.
