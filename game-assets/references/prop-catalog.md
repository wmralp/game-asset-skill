# Prop catalogue (160 ready-made models)

Every prop below is registered in `scripts/gamekit3d/catalog.py` and can be used by name in a 3D spec:

```json
{"models": [{"prop": "campfire"}, {"prop": "rpg_sword", "scale": 1.1}]}
```

Columns: **Category** groups props for planning a set; **Budget** is the triangle target class that
`check_assets.py` enforces (tiny 600, small 1200, medium 3000, large 5600, hero 9000); **Collider** is
the collider the Unity importer adds (`box` = BoxCollider fitted to the bounds, `cyl` = upright CapsuleCollider
from the footprint radius, `hull` / `mesh` = convex MeshCollider per mesh part, `none` = no collider);
**Tags** list the gameplay / FX roles the model uses. Pickups become trigger colliders with the spin-and-bob
`GameKitPickup` script; props with a light get a point light child + `GameKitPulse`.

## Genre overview

| Genre | Title | Palette | Default render preset | Default skybox | Props | Tri target sum |
|---|---|---|---|---|---|---|
| `classic` | Classic toy-box | `candy` | `studio` | `day` | 14 | 10200 |
| `cozy` | Cozy / life-sim | `cozy` | `golden_hour` | `sunset` | 20 | 27600 |
| `fps` | FPS / tactical shooter | `fps` | `noon_tactical` | `day` | 19 | 21600 |
| `rpg` | RPG / MMORPG | `rpg` | `epic` | `dusk` | 21 | 41200 |
| `moba` | MOBA / Battle Royale | `moba` | `moba_arena` | `day` | 17 | 37800 |
| `horror` | Horror & survival | `horror` | `horror` | `night` | 18 | 51200 |
| `puzzle` | Puzzle / logic | `puzzle` | `puzzle_clean` | `day` | 18 | 38400 |
| `rhythm` | Rhythm / music | `rhythm` | `neon` | `night_city` | 17 | 52600 |
| `party` | Party / social deduction | `party` | `party_bright` | `day` | 16 | 54000 |

## Classic toy-box - `classic`

*Bright rounded basics that match the original 2D gamekit sprites.* First prototypes, hyper-casual, kids and game-jam projects. Chunky readable shapes, candy palette.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `block` | prop | tiny (600) | box | toy, cube | Bevelled cube block. |
| `gem` | pickup | tiny (600) | hull | pickup, crystal | Faceted gem pickup. |
| `coin` | pickup | small (1200) | box | pickup, money | Gold coin with embossed star. |
| `star` | pickup | tiny (600) | hull | pickup | Five-point star pickup. |
| `heart` | pickup | tiny (600) | hull | pickup, health | Heart pickup. |
| `crate` | prop | small (1200) | box | wood, container | Plank crate with corner braces. |
| `barrel` | prop | small (1200) | cyl | wood, container | Staved barrel with iron hoops. |
| `rock` | nature | tiny (600) | hull | rock | Faceted low-poly boulder. |
| `pine_tree` | nature | tiny (600) | cyl | tree | Tiered low-poly pine. |
| `round_tree` | nature | tiny (600) | cyl | tree | Lumpy low-poly broadleaf tree. |
| `mushroom` | nature | tiny (600) | cyl | plant | Spotted toadstool. |
| `platform` | tile | tiny (600) | mesh | platform | Hex or round floating platform with grass top. |
| `fence` | structure | tiny (600) | box | barrier | Simple post-and-rail fence section. |
| `chest` | prop | tiny (600) | box | loot | Little treasure chest with gold lock. |

## Cozy / life-sim - `cozy`

*Warm timber, terracotta roofs, glowing windows and hand-made clutter.* Farming sims, village builders, decorating games. Readable silhouettes at 3/4 top-down, warm bounce light, clustering props into vignettes.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `cottage` | building | medium (3000) | mesh | house, hero | Cream plaster cottage with terracotta gable roof, chimney, glowing windows, flower boxes and timber door. |
| `cabin` | building | medium (3000) | mesh | house, logs | Log cabin with saddle roof, stone chimney, porch light and stacked firewood. |
| `well` | structure | small (1200) | hull | water | Circular stone well with timber frame, little shingle roof, bucket and rope. |
| `campfire` | fx | tiny (600) | cyl | fire, light | Ring of stones with crossed logs and an animated-style additive flame. |
| `lantern_post` | decor | small (1200) | cyl | light, town | Iron street lantern on a stone plinth with warm glowing glass and halo. |
| `bench` | furniture | small (1200) | box | village | Slatted wooden park bench with scrolled iron armrests. |
| `picket_fence` | structure | small (1200) | box | barrier, garden | White picket fence section with posts, rails and pointed pickets. |
| `mailbox` | decor | tiny (600) | box | village | Red barn-style mailbox on a timber post with brass flag and letters. |
| `garden_plot` | prop | medium (3000) | box | farming, garden | Raised timber planter bed with tilled soil rows and sprouting crops. |
| `bookshelf` | furniture | small (1200) | box | interior | Three-shelf wooden bookcase packed with multicolour books and a potted plant. |
| `bed` | furniture | small (1200) | box | interior | Wooden bed with pillow, folded sheet, quilted blanket and footboard. |
| `sofa` | furniture | small (1200) | box | interior | Plump two-seat fabric sofa with cushions and throw pillows. |
| `fireplace` | structure | small (1200) | box | interior, fire | Stone hearth with timber mantel, arched firebox, logs, flames and soft halo. |
| `flower_pot` | decor | small (1200) | cyl | garden | Terracotta pot with leafy stems and colourful blooms. |
| `scarecrow` | decor | small (1200) | hull | farm | Straw-stuffed scarecrow on a timber post with patched shirt and floppy hat. |
| `wheelbarrow` | decor | small (1200) | hull | farm | Wooden wheelbarrow with steel wheel, loaded with soil and pumpkins. |
| `tree_stump` | nature | small (1200) | cyl | tree, forest | Chopped tree stump with rings, bark ribs, roots and a little sprout. |
| `tea_table` | furniture | small (1200) | box | interior | Round café table under a striped parasol with teapot, cups and cake. |
| `hanging_sign` | decor | small (1200) | none | shop, sign | Wrought-iron bracket with swinging wooden shop sign, emblem and chains. |
| `bush` | nature | tiny (600) | hull | plant | Clustered leafy shrub dotted with berries. |

## FPS / tactical shooter - `fps`

*Gunmetal, hazard yellow, sandbags and hard-surface sci-fi modules.* First-person shooters: weapon silhouettes, cover kits, pickups, modular 2 m wall/door/floor tiles with clean trim sheets and team-readable hazard accents.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `fps_rifle` | weapon | small (1200) | box | weapon, hero | Assault rifle with receiver, rail, optic, curved magazine, stock and muzzle brake. |
| `fps_pistol` | weapon | tiny (600) | box | weapon | Compact sidearm with slide, sights and textured grip. |
| `fps_shotgun` | weapon | small (1200) | box | weapon | Pump shotgun with twin tubes, pump fore-end, heat shield and wooden stock. |
| `ammo_crate` | prop | small (1200) | box | pickup, ammo | Steel ammo crate with clasps, carry handles and stencilled shell marks. |
| `ammo_box` | pickup | tiny (600) | box | pickup, ammo | Open cardboard ammo carton with visible brass rounds. |
| `medkit` | pickup | tiny (600) | box | pickup, health | White first-aid case with red cross, latch and handle. |
| `grenade` | weapon | tiny (600) | capsule | explosive | Fragmentation grenade with segmented body, spoon, pin ring and fuse. |
| `barricade` | structure | tiny (600) | box | cover | Concrete jersey barrier with hazard chevrons and chipped corners. |
| `sandbags` | structure | tiny (600) | box | cover | Stacked sandbags in staggered rows. |
| `turret` | device | small (1200) | hull | defence | Tripod sentry gun with ammo drum, twin barrel shroud and sensor eye. |
| `drone` | device | medium (3000) | hull | sci-fi | Quad-rotor recon drone with ducted rotors, camera gimbal and status lights. |
| `supply_crate` | prop | small (1200) | box | loot, container | Reinforced supply crate with hazard band, locks and corner guards. |
| `explosive_barrel` | prop | small (1200) | cyl | explosive | Red hazard drum with flame decal, rim rings and glowing warning light. |
| `sci_fi_wall` | tile | small (1200) | box | modular | 2 m sci-fi wall panel with inset panels, vents, light strips and rivets. |
| `sci_fi_door` | tile | small (1200) | box | modular, door | 2 m sliding blast door with glowing seam, warning stripes and frame. |
| `sci_fi_floor` | tile | tiny (600) | mesh | modular | 2 m floor tile with anti-slip tread plates, trim and light strip. |
| `tire_stack` | prop | medium (3000) | cyl | cover | Tower of treaded tyres with hubcaps and a traffic cone. |
| `jump_pad` | device | tiny (600) | box | gameplay | Launch pad with hazard ring, spring plate and rising chevrons. |
| `fps_target` | prop | small (1200) | box | range | Shooting range target stand with bullseye board and steel base. |

## RPG / MMORPG - `rpg`

*Forged steel, arcane glow, timber-framed market stalls and castle stone.* Fantasy RPG / MMORPG: heroes' gear, lootable props, crafting stations, glow-coded magic (arcane violet, ember orange) and modular castle kits.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `rpg_sword` | weapon | small (1200) | box | weapon, hero | Broad sword with fuller, winged guard, wrapped grip and ember pommel gem. |
| `rpg_axe` | weapon | small (1200) | box | weapon | Bearded battle axe with twin-ground blade, gold collar and leather wrap. |
| `rpg_staff` | weapon | small (1200) | box | weapon, magic | Gnarled mage staff cradling a floating arcane crystal in gold claws. |
| `rpg_bow` | weapon | small (1200) | box | weapon, ranged | Recurve bow with gold limb tips, leather grip and drawn string with nocked arrow. |
| `rpg_shield` | weapon | small (1200) | hull | armour | Heater shield in team colour with steel rim, boss and crossed emblems. |
| `rpg_helmet` | prop | small (1200) | hull | armour | Knight helm with visor slits, gold crest ridge and red plume. |
| `potion` | pickup | small (1200) | cyl | pickup, consumable | Round-bottom potion flask with cork, label and glowing liquid (recolour by `color`). |
| `rpg_key` | pickup | tiny (600) | box | pickup, key | Ornate gold key with ring bow and glowing gem. |
| `crystal_cluster` | nature | tiny (600) | hull | magic, resource | Cluster of glowing arcane crystals bursting from dark rock. |
| `rpg_torch` | decor | small (1200) | cyl | light, fire | Iron wall torch with wrapped head, additive flame and warm halo. |
| `spell_book` | pickup | small (1200) | box | lore, book | Thick grimoire with metal corners, clasp, gem and ribbon bookmark. |
| `quest_board` | structure | medium (3000) | box | town, quest | Timber notice board under a shingle roof, pinned parchment notices, wax seals. |
| `anvil` | prop | tiny (600) | box | crafting | Blacksmith anvil on an oak stump with hammer and glowing hot metal. |
| `market_stall` | structure | large (5600) | box | town, trade | Striped awning market stall with timber counter, crates of produce, barrels and hanging lantern. |
| `castle_tower` | building | medium (3000) | mesh | castle, hero | Round crenellated stone tower with arrow slits, banner and conical blue-slate roof (8 m). |
| `castle_wall` | building | medium (3000) | box | castle | Crenellated curtain wall section with buttresses, arrow slits and stone course bands (4 m). |
| `dungeon_gate` | structure | medium (3000) | box | dungeon, door | Heavy iron portcullis with spikes in a torch-lit stone arch. |
| `portal_gate` | structure | medium (3000) | box | magic, portal | Standing stone archway holding a swirling additive arcane portal disc. |
| `rpg_fountain` | structure | large (5600) | mesh | town, water | Tiered stone plaza fountain with carved pillars, water discs and gold finial. |
| `rpg_chest` | prop | small (1200) | box | loot | Iron-banded treasure chest with gold lock, curved lid and glowing gem. |
| `rpg_pillar` | structure | small (1200) | cyl | dungeon | Fluted broken-top stone column with capital and base moulding. |

## MOBA / Battle Royale - `moba`

*Top-down readability first: team blue/red, gold trim, shrubs, lanes and loot rarity.* MOBA and Battle Royale: structures that read from a 40-degree top-down camera, telegraphed team colours, concealment brush, lane/river tiles and rarity-coded loot.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `nexus_crystal` | structure | medium (3000) | hull | objective, hero | Team-coloured nexus crystal floating in a gold ring between stone pylons. |
| `moba_tower` | structure | medium (3000) | cyl | objective, hero | Team-coloured guard tower: stepped plinth, stone shaft, glowing crystal crown (4 m). |
| `moba_inhibitor` | structure | medium (3000) | cyl | objective | Round inhibitor dais with armoured ring and levitating team crystal. |
| `moba_wall` | structure | medium (3000) | box | barrier | Mossy stone wall segment with crystal growths and broken masonry. |
| `moba_bush` | nature | medium (3000) | hull | brush, stealth | Dense round bush with berry clusters, good for concealment. |
| `moba_brush` | nature | medium (3000) | hull | brush, stealth | Seeded clump of tall grass blades (recolour / rescale for brushes). |
| `moba_lane_tile` | tile | medium (3000) | mesh | modular, ground | 3 m lane tile: worn stone slab road with gold inlays and grass verges. |
| `moba_river_tile` | tile | medium (3000) | mesh | modular, ground | 3 m river tile: reflective water disc, mossy stones, reeds and lily pads. |
| `loot_crate_br` | prop | small (1200) | box | loot, rarity | Battle-royale loot crate recoloured by rarity (common / rare / epic / legendary). |
| `airdrop_crate` | prop | small (1200) | box | loot, airdrop | Military airdrop crate with parachute-cloth canopy, rope rigging and hazard marks. |
| `loot_spawn_pad` | device | small (1200) | cyl | gameplay | Octagonal loot spawn pad with glowing ring, upward beams and floating cubes. |
| `pickaxe` | weapon | small (1200) | box | tool | Harvesting pickaxe with steel head, wrapped grip and leather loop. |
| `spawn_beacon` | device | small (1200) | cyl | gameplay | Team beacon pylon with antenna fins, hazard bands and pulsing light cap. |
| `buff_shrine` | structure | medium (3000) | hull | buff, magic | Mossy stone shrine cradling a glowing buff orb between rune-carved horns. |
| `moba_ward` | device | medium (3000) | cyl | vision | Totem ward with carved bone charm, glowing eye gem and cloth streamers. |
| `energy_orb` | pickup | small (1200) | hull | pickup, magic | Swirling energy orb in a gold cradle ring with additive core glow. |
| `med_pack_br` | pickup | tiny (600) | box | pickup, health | Compact field med pack with red cross, strap and buckle. |

## Horror & survival - `horror`

*Bleached bone, rusted iron, sickly green light and long cold shadows.* Horror, co-op survival and asymmetric hide-and-seek: graveyards, ritual rooms, generators, lockers, camp props, low-key lighting with small pools of sickly-pale light.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `dead_tree` | nature | large (5600) | hull | tree, hero | Twisted leafless tree with clawed roots, forked branches and hanging moss. |
| `gravestone` | prop | small (1200) | box | graveyard | Weathered headstone (round, cross or obelisk) leaning on a soil mound. |
| `mausoleum` | building | medium (3000) | mesh | graveyard | Small stone crypt with columns, iron gate, peaked roof, finial and sickly lamp. |
| `horror_lamp` | decor | medium (3000) | cyl | light | Wrought-iron street lamp with caged glass, cobwebs and a sickly pale glow. |
| `vault_door` | structure | medium (3000) | box | door, hero | Round bunker vault door with spoked handwheel, hazard ring, rivets and keypad. |
| `locker` | furniture | small (1200) | box | cover, storage | Dented steel locker with vent slots, handle, number tag and rust streaks. |
| `hospital_bed` | furniture | medium (3000) | box | asylum | Wheeled iron hospital bed with stained sheet, blanket, pillow and headboard. |
| `generator` | device | medium (3000) | box | objective, machine | Portable fuel generator with cage frame, tank, exhaust, gauges and glowing power lamp. |
| `workbench` | furniture | medium (3000) | box | crafting | Cluttered timber workbench with pegboard tools, vice, lantern and vice. |
| `tent` | structure | small (1200) | hull | camp | A-frame canvas tent with ridge pole, guy ropes, pegs and an open dark flap. |
| `watchtower` | building | medium (3000) | mesh | camp, hero | Timber lookout tower with ladder, railed platform, shingle roof and searchlight (5.6 m). |
| `wooden_spikes` | structure | medium (3000) | box | trap, barricade | Sharpened log stakes lashed with rope across a low timber brace. |
| `ritual_altar` | structure | medium (3000) | box | ritual, hero | Draped stone altar with iron rings, skull, candles, obsidian bowl and glowing runes. |
| `candle_cluster` | decor | medium (3000) | cyl | light | Group of tall dripping candles with warm additive flames and wax pools. |
| `hanging_cage` | decor | medium (3000) | none | set-dressing | Rusted iron gibbet cage hanging from a timber gallows arm. |
| `rune_circle` | decor | medium (3000) | none | ritual, fx | Glowing arcane rune circle with concentric rings, star and floating glyph shards. |
| `flashlight` | pickup | medium (3000) | box | pickup, tool | Hand torch with knurled grip, lens, switch and wrist strap. |
| `iron_fence` | structure | medium (3000) | box | barrier, graveyard | Stone-based wrought-iron fence with spear tips and scrollwork. |

## Puzzle / logic - `puzzle`

*Gold mechanisms, glowing state colours and shape-language pieces.* Puzzle and logic games: state-readable mechanisms (glow = active, colour pairs = locked/unlocked), grids that align to 1 m, clean top-down/3-quarter framing.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `pressure_plate` | device | tiny (600) | box | trigger | Square floor plate with bevelled pad, glowing inlay frame and corner bolts. |
| `big_button` | device | small (1200) | cyl | trigger | Chunky octagonal pedestal with domed push cap, spring neck and glowing ring. |
| `goal_pad` | device | medium (3000) | cyl | goal | Round goal dais with glowing target rings, inward chevrons, pylons and floating ring. |
| `weighted_cube` | prop | medium (3000) | box | movable | Heavy stone cube with steel corner brackets, glowing runes and gold carry ring. |
| `lever` | device | small (1200) | box | trigger | Stone housing with steel fork, pivoting wooden arm, ruby knob and red/green lamps. |
| `gear` | device | medium (3000) | box | mechanism | Upright cog wheel with bevelled teeth, spokes, gold hub and glowing axle gem. |
| `puzzle_lock` | device | medium (3000) | box | lock | Dial lock panel with three concentric rings, keyhole and red/green status lamps. |
| `puzzle_door` | building | medium (3000) | box | door, hero | Double stone puzzle door with glowing seam, ring emblem, rune bars and floating key gem. |
| `laser_emitter` | device | medium (3000) | hull | logic, beam | Laser emitter pylon: armoured column, pronged lens head, glowing core and heat sink. |
| `laser_receiver` | device | medium (3000) | hull | logic, beam | Laser receiver pylon with concave sensor dish, rings, cross-hair prongs and lamp. |
| `mirror_pillar` | device | small (1200) | cyl | logic, beam | Round stone column topped with a 45-degree gold-framed mirror and aiming lamp. |
| `ice_block` | prop | small (1200) | box | movable, elemental | Translucent ice push-block with inner crystal core, frost cap, bubbles and base shards. |
| `portal_ring` | structure | medium (3000) | hull | goal, hero | Standing portal: stone plinth, thick rune ring, floating shards and swirling arcane discs. |
| `puzzle_key` | pickup | small (1200) | box | pickup, key | Relic key with ringed three-spoke bow, gem, collared shaft and diamond teeth. |
| `tetromino` | piece | small (1200) | box | shape | Four-cell block piece (I, O, T, S, Z, J, L) with studs, bevels and centre pip. |
| `magnet` | device | medium (3000) | hull | logic, pull | Horseshoe magnet on its arc with steel pole shoes, glowing field arcs and sparks. |
| `pipe_tile` | tile | medium (3000) | mesh | modular, logic | 1 m modular pipe tile (straight, corner, elbow, tee, cross, end) with flanges and gauge. |
| `puzzle_shape` | piece | tiny (600) | box | shape | Chunky shape piece (triangle, diamond, hexagon, pentagon, circle, square, star, heart, gear, cross, leaf). |

## Rhythm / music - `rhythm`

*Neon cyan and pink, stage trusses, instruments and glossy party lights.* Rhythm games, dance and music stages: high-contrast emissive neon over dark stage surfaces, speakers, instruments and light rigs that bloom against night skies.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `speaker_stack` | device | medium (3000) | box | stage, audio | Stacked PA speakers with woofer cone, tweeter horn, neon rims, EQ bar and top handle. |
| `boombox` | device | medium (3000) | box | audio, retro | Retro boombox with twin speakers, cassette deck, sliders, carry handle and whip antenna. |
| `dj_turntable` | device | medium (3000) | box | dj, stage | DJ turntable and mixer: spinning platter with vinyl, tonearm, faders, VU meters and glowing rim. |
| `spotlight` | decor | medium (3000) | hull | light, stage | Tripod stage spotlight with tilted PAR can, coloured gel ring and big emissive lens. |
| `stage_truss` | structure | large (5600) | box | stage, hero | Goalpost truss with latticed box beams, neon tubes and three hanging spotlights (3.6 m). |
| `microphone` | prop | medium (3000) | cyl | vocal, stage | Round-base mic stand with telescopic pole, tilted capsule, glowing mesh grille and cable. |
| `drum` | prop | medium (3000) | cyl | instrument | Floor tom on three legs with lacquered shell, cream heads, gold lugs and drumsticks. |
| `guitar` | prop | medium (3000) | box | instrument | Electric guitar on an A-frame stand: double-cutaway body, pickups, fretted neck, tuners and strings. |
| `keyboard` | prop | medium (3000) | box | instrument | Synthesizer on an X-stand with 14 keys, control knobs, glowing strip and music rest. |
| `vinyl_disc` | decor | medium (3000) | box | music, retro | Vinyl record half out of its sleeve on a display easel with grooves, label and neon shine. |
| `jukebox` | device | medium (3000) | box | retro, hero | Arch-top jukebox with nested glowing tubes, record window, grille bars and button row. |
| `neon_note` | decor | small (1200) | none | neon, sign | Glowing neon music note on a slim stand (single quaver or beamed pair) with halo. |
| `balloon_cluster` | decor | medium (3000) | cyl | party | Bunch of glossy balloons tied with curling strings to a golden weight. |
| `gift_box` | decor | small (1200) | box | party, reward | Wrapped present with overhanging lid, crossing ribbons, two-loop bow, tag and sparkles. |
| `cake` | decor | large (5600) | box | party, reward | Two-tier celebration cake on a gold stand with scalloped icing, cherries, sprinkles and lit candles. |
| `trophy` | decor | medium (3000) | box | reward, hero | Championship cup on a wooden plinth with fluted gold bowl, scroll handles, star and gem. |
| `disco_ball` | decor | medium (3000) | none | light, party | Hanging mirror ball with faceted shell, coloured glint plates, gold cap and chain. |

## Party / social deduction - `party`

*Party colours, chunky readable stations and clear task / vote iconography.* Party games and social deduction: meeting tables, voting booths, task stations, cute tokens and celebratory decor with saturated colour blocking.

| Prop | Category | Budget | Collider | Tags | What it is |
|---|---|---|---|---|---|
| `meeting_table` | furniture | large (5600) | mesh | meeting, hero | Round council table with pedestal, glowing inlay rings, centre call button and six colour-coded stools. |
| `podium` | furniture | medium (3000) | box | meeting | Speaker podium with stone steps, gilded star crest, tilted lectern, gooseneck mic and banners. |
| `voting_booth` | structure | medium (3000) | mesh | voting, hero | Polling booth with panelled walls, scalloped curtain bundles, writing shelf, ballot slip, star header and lamp. |
| `ballot_box` | prop | medium (3000) | box | voting | Pedestal ballot box: transparent box full of slips, gold lid with slot, padlock and red/green lamps. |
| `task_console` | device | medium (3000) | hull | task, sci-fi | Sci-fi task station with tilted glowing screen, key grid, side grips, antenna and hologram rings. |
| `meeple_token` | piece | medium (3000) | hull | token, character | Board-game pawn with glossy lathe body, head, outstretched arms, glowing base ring (recolour by `color`). |
| `dice` | piece | medium (3000) | box | game | Oversized rounded d6 with pips on three faces, coloured edge bands, gold corners and sparkles. |
| `playing_cards` | piece | medium (3000) | box | game | Three fanned playing cards with rounded stock, heart/diamond/star emblems, corner pips and gold frames. |
| `party_banner` | decor | medium (3000) | none | decor, hero | Bunting between two wooden poles: sagging rope, triangular flags in party colours and gold finials (2.6 m). |
| `photo_booth` | structure | large (5600) | mesh | decor, hero | Photo booth on a raised platform: star-patterned back wall, drapes, marquee-bulb header, tripod camera with ring light and top hat. |
| `pinata` | decor | medium (3000) | none | decor, hero | Layered star piñata with fringe, tassels and confetti hanging from a timber frame (2.1 m). |
| `confetti_cannon` | decor | large (5600) | hull | decor, fx | Striped party popper cone with gold bands, confetti burst, curling streamers and glow rim. |
| `emergency_bell` | device | medium (3000) | hull | alarm, hero | Alarm bell on a timber post: bracket arm, big red dome with gold lip, clapper, striker hammer and warning lamp. |
| `vent_grate` | tile | small (1200) | mesh | stealth, tile | Floor vent grate with angled slats, corner bolts and two glowing eyes peeking from the dark duct. |
| `security_camera` | device | medium (3000) | box | security | CCTV camera on a bracketed arm with sun hood, lens, IR LEDs, status light and cable. |
| `trivia_buzzer` | prop | medium (3000) | cyl | quiz | Tabletop quiz buzzer with dark base, gold band, glossy red dome and indicator LED. |

## Collider kinds

- `box` - BoxCollider fitted to the mesh bounds (crates, furniture, cover, booths).
- `cyl` - upright CapsuleCollider from the footprint radius (poles, trees, barrels, torches, towers).
- `hull` - convex MeshCollider per mesh part (pickups, rocks, gems, mechanisms).
- `mesh` - convex MeshCollider per mesh part (static hero geometry: buildings, fountains, gates, vehicles).
- `none` - no collider (hanging decor, ground tiles, FX cards).
- pickups (`trigger` in the Unity manifest) get an `isTrigger` collider and the `GameKitPickup` spin/bob script.

## Choosing props for a brief

1. Start from the genre default set (`examples/genres/<genre>.json`) and swap props with the same category.
2. Keep one hero prop per scene render, 3-6 supporting props and a ground element (tile, rug, platform).
3. Recolour through the palette (`color`, `team`, `rarity`, `variant` keys) instead of editing geometry.
4. For anything missing, write a function with `Kit` (see `references/3d-guide.md`) and register it in `catalog.py`.
