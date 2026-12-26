# Characters (v2.2)

`gamekit3d.characters` builds original, rigged and animated humanoids for 3D games:
a smooth organic body (signed-distance modelling + surface nets), a face built on real
head proportions, layered outfits, a 22-bone humanoid skeleton named like Unity's
Humanoid / Mixamo rigs, skin weights and `idle`, `walk` and `run` animations. Everything
is invented from shapes and numbers: never model a known character, actor or mascot.

```python
from gamekit import Palette
from gamekit3d import characters as CH, export3d as X, cinematic as C

hero = CH.character("knight", held="rpg_sword", quality="standard", palette=Palette("rpg"))
X.write_glb(hero, "out/knight.glb")            # skinned GLB: skeleton + 3 animation clips
X.write_obj(hero, "out/knight.obj")            # static A-pose mesh
C.key_art(hero, "out/knight.png", 1280, 720, "studio", quality="high", look="teal_orange")
frames = CH.walk_sheet(hero, "walk", frames=8, size=128)   # sprite frames for 2D games
posed = CH.pose(hero, "run", 0.25)             # a new Mesh in the run pose at t = 0.25 of the clip
```

In a spec, use the `characters` list ([spec-format.md](spec-format.md#characters-entries-v22)).

## Options

| Option | Values |
|---|---|
| `archetype` | `villager`, `adventurer`, `knight`, `mage`, `ranger`, `rogue`, `soldier`, `athlete` (sets the outfit and default colours) |
| `body` | `masc`, `fem` (shoulders, hips, chest, jaw, brow) |
| `build` | `slim`, `average`, `athletic`, `heavy` |
| `style` | `realistic` 7.5 heads tall, `heroic` 8, `stylized` 6, `chibi` 3.5 |
| `height` | metres (1.75) |
| `skin` | `porcelain, fair, light, medium, tan, brown, dark, deep` or hex |
| `hair` / `hair_color` | `short, long, ponytail, bun, buzz, bald, curly` / name or hex |
| `beard` | `none, stubble, short, full` |
| `helmet`, `cape`, `hood` | outfit pieces (archetype defaults: knights and mages wear capes, rogues hoods) |
| `held` | a catalog prop placed in the right hand and weighted to it |
| `colors` | `cloth, cloth2, leather, metal, accent` overrides |
| `quality` | `draft` (~25k triangles, ~8 s), `standard` (~40-55k, ~20 s), `high` (finer face and hands, ~60 s) |

## How the realism is built

- **Anatomy first:** ribcage, back, abdomen, pelvis, glutes, lats, chest, traps, neck,
  deltoids, biceps, forearms, hands with fingers and feet are blended with smooth unions,
  so muscle masses read under clothes and the silhouette is not a stack of tubes.
- **Face proportions:** eyes on the head's half line, nose base and mouth on the classic
  thirds, ears between brow and nose, jaw, cheekbones, brow ridge, lips and eyelids;
  eye sockets and nostrils are carved, eyes are separate spheres with iris and pupil.
- **Finer grids where it matters:** the head is meshed at half and the hands at a third of
  the body cell size, so faces and fingers stay crisp without a heavy body.
- **Clothes as layers:** shirt, trousers, boots, belt, gloves, robe/skirt/tabard, armour
  plates, pauldrons, greaves, cape, hood and helmet sit on the body with a real thickness;
  hidden body surface under the cloth is removed, so the mesh stays light and there is no
  z-fighting.
- **Clean deformation:** the left and right limbs never melt into each other, feet stand
  slightly apart, and skirts, robes and tabards hang from the hips and follow both legs, so
  walking and running do not stretch webs between the legs.
- **Smooth shading:** organic materials are smooth-shaded (per-vertex normals) in previews,
  key art, GLB and OBJ.

## Rig and animation

Bones: `Hips, Spine, Chest, UpperChest, Neck, Head, Left/RightShoulder, Left/RightUpperArm,
Left/RightLowerArm, Left/RightHand, Left/RightUpperLeg, Left/RightLowerLeg, Left/RightFoot,
Left/RightToes`. Bind pose: A-pose (arms 42° down). Clips: `idle` (2.4 s breathing loop),
`walk` (1.0 s), `run` (0.66 s), all seamless loops.

- **Unity:** the Unity kit holds the static OBJ prefab and, with `"unity": {"glb": true}`,
  the skinned GLB in `Models/glTF/`. Import the GLB with glTFast (Package Manager:
  `com.unity.cloud.gltfast`) to get the Animator clips; set the rig to Humanoid if you
  want to retarget other humanoid animations onto it.
- **Unity without any package:** `"unity": {"playable": "<name>"}` (or `"animated": true`)
  also writes idle/walk/run frame meshes of a ~10k-triangle version and a ready
  `<name>_Animated` prefab that plays them (`GameKitMeshFlipbook`); **Tools > GameKit > Create
  Playable Demo** puts it on a controller. `characters.animation_frames(mesh)` gives the same
  frames in Python.
- **Godot 4, Blender, three.js, Babylon:** open the GLB directly, the clips are listed by
  name.

## Tips

- Use `draft` while picking outfits and colours, `standard` for the game, `high` only
  for close-ups and portraits.
- Keep one `style` per game; mixing `realistic` and `chibi` reads as two games.
- Portraits: `"yaw": 20-30, "pitch": 4-8`, `"quality": "high"`, `"look": "teal_orange"`
  or `"warm"`, a little `streaks` on metal.
- Faces are neutral by design (no expressions or lip-sync shapes yet), and hair is a solid
  sculpted shell rather than strands: say so if the brief needs more.
