"""Prop catalog: one registry for every 3D model the skill can build.

`catalog.PROPS` is the superset used by `make_3d.py` (the classic `props.PROPS`
names stay untouched for backwards compatibility). Every model also carries
metadata used by exporters, the Unity packager, the checker and the docs:

    genre     cozy | fps | rpg | moba | horror | puzzle | rhythm | party | classic
    category  building, structure, furniture, nature, prop, device, pickup,
              weapon, tile, piece, decor, fx
    collider  box (AABB), hull (convex), mesh (static mesh), cyl (capsule),
              none (no collider: hanging / fx / stickers)
    spin      True for pickups that look best slowly rotating (and bobbing)
    budget    triangle class ceiling: tiny 600, small 1200, medium 3000,
              large 5600, hero 9000 (see BUDGETS)

`GENRES` holds per-genre presentation defaults (palette, cinematic light
preset, skybox, screenshot framing) so one JSON spec can build a whole
consistent genre kit.
"""
from . import props as _classic, props_cozy, props_fps, props_rpg, props_moba, props_horror
from . import props_puzzle, props_rhythm, props_party

BUDGETS = {"tiny": 600, "small": 1200, "medium": 3000, "large": 5600, "hero": 9000}

GENRES = {
    "classic": {
        "title": "Classic toy-box", "palette": "candy", "preset": "studio", "sky": "day", "camera": (35, 22),
        "tagline": "Bright rounded basics that match the original 2D gamekit sprites.",
        "focus": "First prototypes, hyper-casual, kids and game-jam projects. Chunky readable shapes, candy palette.",
    },
    "cozy": {
        "title": "Cozy / life-sim", "palette": "cozy", "preset": "golden_hour", "sky": "sunset", "camera": (38, 24),
        "tagline": "Warm timber, terracotta roofs, glowing windows and hand-made clutter.",
        "focus": "Farming sims, village builders, decorating games. Readable silhouettes at 3/4 top-down, warm bounce light, clustering props into vignettes.",
    },
    "fps": {
        "title": "FPS / tactical shooter", "palette": "fps", "preset": "noon_tactical", "sky": "day", "camera": (32, 16),
        "tagline": "Gunmetal, hazard yellow, sandbags and hard-surface sci-fi modules.",
        "focus": "First-person shooters: weapon silhouettes, cover kits, pickups, modular 2 m wall/door/floor tiles with clean trim sheets and team-readable hazard accents.",
    },
    "rpg": {
        "title": "RPG / MMORPG", "palette": "rpg", "preset": "epic", "sky": "dusk", "camera": (36, 20),
        "tagline": "Forged steel, arcane glow, timber-framed market stalls and castle stone.",
        "focus": "Fantasy RPG / MMORPG: heroes' gear, lootable props, crafting stations, glow-coded magic (arcane violet, ember orange) and modular castle kits.",
    },
    "moba": {
        "title": "MOBA / Battle Royale", "palette": "moba", "preset": "moba_arena", "sky": "day", "camera": (40, 34),
        "tagline": "Top-down readability first: team blue/red, gold trim, shrubs, lanes and loot rarity.",
        "focus": "MOBA and Battle Royale: structures that read from a 40-degree top-down camera, telegraphed team colours, concealment brush, lane/river tiles and rarity-coded loot.",
    },
    "horror": {
        "title": "Horror & survival", "palette": "horror", "preset": "horror", "sky": "night", "camera": (34, 12),
        "tagline": "Bleached bone, rusted iron, sickly green light and long cold shadows.",
        "focus": "Horror, co-op survival and asymmetric hide-and-seek: graveyards, ritual rooms, generators, lockers, camp props, low-key lighting with small pools of sickly-pale light.",
    },
    "puzzle": {
        "title": "Puzzle / logic", "palette": "puzzle", "preset": "puzzle_clean", "sky": "day", "camera": (35, 28),
        "tagline": "Gold mechanisms, glowing state colours and shape-language pieces.",
        "focus": "Puzzle and logic games: state-readable mechanisms (glow = active, colour pairs = locked/unlocked), grids that align to 1 m, clean top-down/3-quarter framing.",
    },
    "rhythm": {
        "title": "Rhythm / music", "palette": "rhythm", "preset": "neon", "sky": "night_city", "camera": (35, 14),
        "tagline": "Neon cyan and pink, stage trusses, instruments and glossy party lights.",
        "focus": "Rhythm games, dance and music stages: high-contrast emissive neon over dark stage surfaces, speakers, instruments and light rigs that bloom against night skies.",
    },
    "party": {
        "title": "Party / social deduction", "palette": "party", "preset": "party_bright", "sky": "day", "camera": (36, 26),
        "tagline": "Party colours, chunky readable stations and clear task / vote iconography.",
        "focus": "Party games and social deduction: meeting tables, voting booths, task stations, cute tokens and celebratory decor with saturated colour blocking.",
    },
}

# name, builder, genre, category, collider, spin, budget, tags, description
_ROWS = [
    # ------------------------------------------------------------- classic ----
    ("block", _classic.block, "classic", "prop", "box", False, "tiny", "toy,cube", "Bevelled cube block."),
    ("gem", _classic.gem, "classic", "pickup", "hull", True, "tiny", "pickup,crystal", "Faceted gem pickup."),
    ("coin", _classic.coin, "classic", "pickup", "box", True, "small", "pickup,money", "Gold coin with embossed star."),
    ("star", _classic.star3d, "classic", "pickup", "hull", True, "tiny", "pickup", "Five-point star pickup."),
    ("heart", _classic.heart3d, "classic", "pickup", "hull", True, "tiny", "pickup,health", "Heart pickup."),
    ("crate", _classic.crate, "classic", "prop", "box", False, "small", "wood,container", "Plank crate with corner braces."),
    ("barrel", _classic.barrel, "classic", "prop", "cyl", False, "small", "wood,container", "Staved barrel with iron hoops."),
    ("rock", _classic.rock, "classic", "nature", "hull", False, "tiny", "rock", "Faceted low-poly boulder."),
    ("pine_tree", _classic.pine_tree, "classic", "nature", "cyl", False, "tiny", "tree", "Tiered low-poly pine."),
    ("round_tree", _classic.round_tree, "classic", "nature", "cyl", False, "tiny", "tree", "Lumpy low-poly broadleaf tree."),
    ("mushroom", _classic.mushroom, "classic", "nature", "cyl", False, "tiny", "plant", "Spotted toadstool."),
    ("platform", _classic.platform, "classic", "tile", "mesh", False, "tiny", "platform", "Hex or round floating platform with grass top."),
    ("fence", _classic.fence, "classic", "structure", "box", False, "tiny", "barrier", "Simple post-and-rail fence section."),
    ("chest", _classic.chest, "classic", "prop", "box", False, "tiny", "loot", "Little treasure chest with gold lock."),

    # ---------------------------------------------------------------- cozy ----
    ("cottage", props_cozy.cottage, "cozy", "building", "mesh", False, "medium", "house,hero", "Cream plaster cottage with terracotta gable roof, chimney, glowing windows, flower boxes and timber door."),
    ("cabin", props_cozy.cabin, "cozy", "building", "mesh", False, "medium", "house,logs", "Log cabin with saddle roof, stone chimney, porch light and stacked firewood."),
    ("well", props_cozy.well, "cozy", "structure", "hull", False, "small", "water", "Circular stone well with timber frame, little shingle roof, bucket and rope."),
    ("campfire", props_cozy.campfire, "cozy", "fx", "cyl", False, "tiny", "fire,light", "Ring of stones with crossed logs and an animated-style additive flame."),
    ("lantern_post", props_cozy.lantern_post, "cozy", "decor", "cyl", False, "small", "light,town", "Iron street lantern on a stone plinth with warm glowing glass and halo."),
    ("bench", props_cozy.bench, "cozy", "furniture", "box", False, "small", "village", "Slatted wooden park bench with scrolled iron armrests."),
    ("picket_fence", props_cozy.picket_fence, "cozy", "structure", "box", False, "small", "barrier,garden", "White picket fence section with posts, rails and pointed pickets."),
    ("mailbox", props_cozy.mailbox, "cozy", "decor", "box", False, "tiny", "village", "Red barn-style mailbox on a timber post with brass flag and letters."),
    ("garden_plot", props_cozy.garden_plot, "cozy", "prop", "box", False, "medium", "farming,garden", "Raised timber planter bed with tilled soil rows and sprouting crops."),
    ("bookshelf", props_cozy.bookshelf, "cozy", "furniture", "box", False, "small", "interior", "Three-shelf wooden bookcase packed with multicolour books and a potted plant."),
    ("bed", props_cozy.bed, "cozy", "furniture", "box", False, "small", "interior", "Wooden bed with pillow, folded sheet, quilted blanket and footboard."),
    ("sofa", props_cozy.sofa, "cozy", "furniture", "box", False, "small", "interior", "Plump two-seat fabric sofa with cushions and throw pillows."),
    ("fireplace", props_cozy.fireplace, "cozy", "structure", "box", False, "small", "interior,fire", "Stone hearth with timber mantel, arched firebox, logs, flames and soft halo."),
    ("flower_pot", props_cozy.flower_pot, "cozy", "decor", "cyl", False, "small", "garden", "Terracotta pot with leafy stems and colourful blooms."),
    ("scarecrow", props_cozy.scarecrow, "cozy", "decor", "hull", False, "small", "farm", "Straw-stuffed scarecrow on a timber post with patched shirt and floppy hat."),
    ("wheelbarrow", props_cozy.wheelbarrow, "cozy", "decor", "hull", False, "small", "farm", "Wooden wheelbarrow with steel wheel, loaded with soil and pumpkins."),
    ("tree_stump", props_cozy.tree_stump, "cozy", "nature", "cyl", False, "small", "tree,forest", "Chopped tree stump with rings, bark ribs, roots and a little sprout."),
    ("tea_table", props_cozy.tea_table, "cozy", "furniture", "box", False, "small", "interior", "Round café table under a striped parasol with teapot, cups and cake."),
    ("hanging_sign", props_cozy.hanging_sign, "cozy", "decor", "none", False, "small", "shop,sign", "Wrought-iron bracket with swinging wooden shop sign, emblem and chains."),
    ("bush", props_cozy.bush, "cozy", "nature", "hull", False, "tiny", "plant", "Clustered leafy shrub dotted with berries."),
    ("grass_patch", props_cozy.grass_patch, "cozy", "nature", "none", False, "large", "grass,ground,interactive", "2 x 2 m tileable grass blades; in Unity they bend away from the player (GameKitGrassBender) and sway in the wind."),

    # ----------------------------------------------------------------- fps ----
    ("fps_rifle", props_fps.fps_rifle, "fps", "weapon", "box", False, "small", "weapon,hero", "Assault rifle with receiver, rail, optic, curved magazine, stock and muzzle brake."),
    ("fps_pistol", props_fps.fps_pistol, "fps", "weapon", "box", False, "tiny", "weapon", "Compact sidearm with slide, sights and textured grip."),
    ("fps_shotgun", props_fps.fps_shotgun, "fps", "weapon", "box", False, "small", "weapon", "Pump shotgun with twin tubes, pump fore-end, heat shield and wooden stock."),
    ("ammo_crate", props_fps.ammo_crate, "fps", "prop", "box", False, "small", "pickup,ammo", "Steel ammo crate with clasps, carry handles and stencilled shell marks."),
    ("ammo_box", props_fps.ammo_box, "fps", "pickup", "box", False, "tiny", "pickup,ammo", "Open cardboard ammo carton with visible brass rounds."),
    ("medkit", props_fps.medkit, "fps", "pickup", "box", False, "tiny", "pickup,health", "White first-aid case with red cross, latch and handle."),
    ("grenade", props_fps.grenade, "fps", "weapon", "capsule", False, "tiny", "explosive", "Fragmentation grenade with segmented body, spoon, pin ring and fuse."),
    ("barricade", props_fps.barricade, "fps", "structure", "box", False, "tiny", "cover", "Concrete jersey barrier with hazard chevrons and chipped corners."),
    ("sandbags", props_fps.sandbags, "fps", "structure", "box", False, "tiny", "cover", "Stacked sandbags in staggered rows."),
    ("turret", props_fps.turret, "fps", "device", "hull", False, "small", "defence", "Tripod sentry gun with ammo drum, twin barrel shroud and sensor eye."),
    ("drone", props_fps.drone, "fps", "device", "hull", False, "medium", "sci-fi", "Quad-rotor recon drone with ducted rotors, camera gimbal and status lights."),
    ("supply_crate", props_fps.supply_crate, "fps", "prop", "box", False, "small", "loot,container", "Reinforced supply crate with hazard band, locks and corner guards."),
    ("explosive_barrel", props_fps.explosive_barrel, "fps", "prop", "cyl", False, "small", "explosive", "Red hazard drum with flame decal, rim rings and glowing warning light."),
    ("sci_fi_wall", props_fps.sci_fi_wall, "fps", "tile", "box", False, "small", "modular", "2 m sci-fi wall panel with inset panels, vents, light strips and rivets."),
    ("sci_fi_door", props_fps.sci_fi_door, "fps", "tile", "box", False, "small", "modular,door", "2 m sliding blast door with glowing seam, warning stripes and frame."),
    ("sci_fi_floor", props_fps.sci_fi_floor, "fps", "tile", "mesh", False, "tiny", "modular", "2 m floor tile with anti-slip tread plates, trim and light strip."),
    ("tire_stack", props_fps.tire_stack, "fps", "prop", "cyl", False, "medium", "cover", "Tower of treaded tyres with hubcaps and a traffic cone."),
    ("jump_pad", props_fps.jump_pad, "fps", "device", "box", False, "tiny", "gameplay", "Launch pad with hazard ring, spring plate and rising chevrons."),
    ("fps_target", props_fps.fps_target, "fps", "prop", "box", False, "small", "range", "Shooting range target stand with bullseye board and steel base."),

    # ----------------------------------------------------------------- rpg ----
    ("rpg_sword", props_rpg.rpg_sword, "rpg", "weapon", "box", False, "small", "weapon,hero", "Broad sword with fuller, winged guard, wrapped grip and ember pommel gem."),
    ("rpg_axe", props_rpg.rpg_axe, "rpg", "weapon", "box", False, "small", "weapon", "Bearded battle axe with twin-ground blade, gold collar and leather wrap."),
    ("rpg_staff", props_rpg.rpg_staff, "rpg", "weapon", "box", False, "small", "weapon,magic", "Gnarled mage staff cradling a floating arcane crystal in gold claws."),
    ("rpg_bow", props_rpg.rpg_bow, "rpg", "weapon", "box", False, "small", "weapon,ranged", "Recurve bow with gold limb tips, leather grip and drawn string with nocked arrow."),
    ("rpg_shield", props_rpg.rpg_shield, "rpg", "weapon", "hull", False, "small", "armour", "Heater shield in team colour with steel rim, boss and crossed emblems."),
    ("rpg_helmet", props_rpg.rpg_helmet, "rpg", "prop", "hull", False, "small", "armour", "Knight helm with visor slits, gold crest ridge and red plume."),
    ("potion", props_rpg.potion, "rpg", "pickup", "cyl", True, "small", "pickup,consumable", "Round-bottom potion flask with cork, label and glowing liquid (recolour by `color`)."),
    ("rpg_key", props_rpg.rpg_key, "rpg", "pickup", "box", True, "tiny", "pickup,key", "Ornate gold key with ring bow and glowing gem."),
    ("crystal_cluster", props_rpg.crystal_cluster, "rpg", "nature", "hull", False, "tiny", "magic,resource", "Cluster of glowing arcane crystals bursting from dark rock."),
    ("rpg_torch", props_rpg.rpg_torch, "rpg", "decor", "cyl", False, "small", "light,fire", "Iron wall torch with wrapped head, additive flame and warm halo."),
    ("spell_book", props_rpg.spell_book, "rpg", "pickup", "box", False, "small", "lore,book", "Thick grimoire with metal corners, clasp, gem and ribbon bookmark."),
    ("quest_board", props_rpg.quest_board, "rpg", "structure", "box", False, "medium", "town,quest", "Timber notice board under a shingle roof, pinned parchment notices, wax seals."),
    ("anvil", props_rpg.anvil, "rpg", "prop", "box", False, "tiny", "crafting", "Blacksmith anvil on an oak stump with hammer and glowing hot metal."),
    ("market_stall", props_rpg.market_stall, "rpg", "structure", "box", False, "large", "town,trade", "Striped awning market stall with timber counter, crates of produce, barrels and hanging lantern."),
    ("castle_tower", props_rpg.castle_tower, "rpg", "building", "mesh", False, "medium", "castle,hero", "Round crenellated stone tower with arrow slits, banner and conical blue-slate roof (8 m)."),
    ("castle_wall", props_rpg.castle_wall, "rpg", "building", "box", False, "medium", "castle", "Crenellated curtain wall section with buttresses, arrow slits and stone course bands (4 m)."),
    ("dungeon_gate", props_rpg.dungeon_gate, "rpg", "structure", "box", False, "medium", "dungeon,door", "Heavy iron portcullis with spikes in a torch-lit stone arch."),
    ("portal_gate", props_rpg.portal_gate, "rpg", "structure", "box", False, "medium", "magic,portal", "Standing stone archway holding a swirling additive arcane portal disc."),
    ("rpg_fountain", props_rpg.rpg_fountain, "rpg", "structure", "mesh", False, "large", "town,water", "Tiered stone plaza fountain with carved pillars, water discs and gold finial."),
    ("rpg_chest", props_rpg.rpg_chest, "rpg", "prop", "box", False, "small", "loot", "Iron-banded treasure chest with gold lock, curved lid and glowing gem."),
    ("rpg_pillar", props_rpg.rpg_pillar, "rpg", "structure", "cyl", False, "small", "dungeon", "Fluted broken-top stone column with capital and base moulding."),

    # ---------------------------------------------------------------- moba ----
    ("nexus_crystal", props_moba.nexus_crystal, "moba", "structure", "hull", False, "medium", "objective,hero", "Team-coloured nexus crystal floating in a gold ring between stone pylons."),
    ("moba_tower", props_moba.moba_tower, "moba", "structure", "cyl", False, "medium", "objective,hero", "Team-coloured guard tower: stepped plinth, stone shaft, glowing crystal crown (4 m)."),
    ("moba_inhibitor", props_moba.moba_inhibitor, "moba", "structure", "cyl", False, "medium", "objective", "Round inhibitor dais with armoured ring and levitating team crystal."),
    ("moba_wall", props_moba.moba_wall, "moba", "structure", "box", False, "medium", "barrier", "Mossy stone wall segment with crystal growths and broken masonry."),
    ("moba_bush", props_moba.moba_bush, "moba", "nature", "hull", False, "medium", "brush,stealth", "Dense round bush with berry clusters, good for concealment."),
    ("moba_brush", props_moba.moba_brush, "moba", "nature", "hull", False, "medium", "brush,stealth", "Seeded clump of tall grass blades (recolour / rescale for brushes)."),
    ("moba_lane_tile", props_moba.moba_lane_tile, "moba", "tile", "mesh", False, "medium", "modular,ground", "3 m lane tile: worn stone slab road with gold inlays and grass verges."),
    ("moba_river_tile", props_moba.moba_river_tile, "moba", "tile", "mesh", False, "medium", "modular,ground", "3 m river tile: reflective water disc, mossy stones, reeds and lily pads."),
    ("loot_crate_br", props_moba.loot_crate_br, "moba", "prop", "box", False, "small", "loot,rarity", "Battle-royale loot crate recoloured by rarity (common / rare / epic / legendary)."),
    ("airdrop_crate", props_moba.airdrop_crate, "moba", "prop", "box", False, "small", "loot,airdrop", "Military airdrop crate with parachute-cloth canopy, rope rigging and hazard marks."),
    ("loot_spawn_pad", props_moba.loot_spawn_pad, "moba", "device", "cyl", False, "small", "gameplay", "Octagonal loot spawn pad with glowing ring, upward beams and floating cubes."),
    ("pickaxe", props_moba.pickaxe, "moba", "weapon", "box", False, "small", "tool", "Harvesting pickaxe with steel head, wrapped grip and leather loop."),
    ("spawn_beacon", props_moba.spawn_beacon, "moba", "device", "cyl", False, "small", "gameplay", "Team beacon pylon with antenna fins, hazard bands and pulsing light cap."),
    ("buff_shrine", props_moba.buff_shrine, "moba", "structure", "hull", False, "medium", "buff,magic", "Mossy stone shrine cradling a glowing buff orb between rune-carved horns."),
    ("moba_ward", props_moba.moba_ward, "moba", "device", "cyl", False, "medium", "vision", "Totem ward with carved bone charm, glowing eye gem and cloth streamers."),
    ("energy_orb", props_moba.energy_orb, "moba", "pickup", "hull", True, "small", "pickup,magic", "Swirling energy orb in a gold cradle ring with additive core glow."),
    ("med_pack_br", props_moba.med_pack_br, "moba", "pickup", "box", False, "tiny", "pickup,health", "Compact field med pack with red cross, strap and buckle."),

    # -------------------------------------------------------------- horror ----
    ("dead_tree", props_horror.dead_tree, "horror", "nature", "hull", False, "large", "tree,hero", "Twisted leafless tree with clawed roots, forked branches and hanging moss."),
    ("gravestone", props_horror.gravestone, "horror", "prop", "box", False, "small", "graveyard", "Weathered headstone (round, cross or obelisk) leaning on a soil mound."),
    ("mausoleum", props_horror.mausoleum, "horror", "building", "mesh", False, "medium", "graveyard", "Small stone crypt with columns, iron gate, peaked roof, finial and sickly lamp."),
    ("horror_lamp", props_horror.horror_lamp, "horror", "decor", "cyl", False, "medium", "light", "Wrought-iron street lamp with caged glass, cobwebs and a sickly pale glow."),
    ("vault_door", props_horror.vault_door, "horror", "structure", "box", False, "medium", "door,hero", "Round bunker vault door with spoked handwheel, hazard ring, rivets and keypad."),
    ("locker", props_horror.locker, "horror", "furniture", "box", False, "small", "cover,storage", "Dented steel locker with vent slots, handle, number tag and rust streaks."),
    ("hospital_bed", props_horror.hospital_bed, "horror", "furniture", "box", False, "medium", "asylum", "Wheeled iron hospital bed with stained sheet, blanket, pillow and headboard."),
    ("generator", props_horror.generator, "horror", "device", "box", False, "medium", "objective,machine", "Portable fuel generator with cage frame, tank, exhaust, gauges and glowing power lamp."),
    ("workbench", props_horror.workbench, "horror", "furniture", "box", False, "medium", "crafting", "Cluttered timber workbench with pegboard tools, vice, lantern and vice."),
    ("tent", props_horror.tent, "horror", "structure", "hull", False, "small", "camp", "A-frame canvas tent with ridge pole, guy ropes, pegs and an open dark flap."),
    ("watchtower", props_horror.watchtower, "horror", "building", "mesh", False, "medium", "camp,hero", "Timber lookout tower with ladder, railed platform, shingle roof and searchlight (5.6 m)."),
    ("wooden_spikes", props_horror.wooden_spikes, "horror", "structure", "box", False, "medium", "trap,barricade", "Sharpened log stakes lashed with rope across a low timber brace."),
    ("ritual_altar", props_horror.ritual_altar, "horror", "structure", "box", False, "medium", "ritual,hero", "Draped stone altar with iron rings, skull, candles, obsidian bowl and glowing runes."),
    ("candle_cluster", props_horror.candle_cluster, "horror", "decor", "cyl", False, "medium", "light", "Group of tall dripping candles with warm additive flames and wax pools."),
    ("hanging_cage", props_horror.hanging_cage, "horror", "decor", "none", False, "medium", "set-dressing", "Rusted iron gibbet cage hanging from a timber gallows arm."),
    ("rune_circle", props_horror.rune_circle, "horror", "decor", "none", False, "medium", "ritual,fx", "Glowing arcane rune circle with concentric rings, star and floating glyph shards."),
    ("flashlight", props_horror.flashlight, "horror", "pickup", "box", False, "medium", "pickup,tool", "Hand torch with knurled grip, lens, switch and wrist strap."),
    ("iron_fence", props_horror.iron_fence, "horror", "structure", "box", False, "medium", "barrier,graveyard", "Stone-based wrought-iron fence with spear tips and scrollwork."),

    # -------------------------------------------------------------- puzzle ----
    ("pressure_plate", props_puzzle.pressure_plate, "puzzle", "device", "box", False, "tiny", "trigger", "Square floor plate with bevelled pad, glowing inlay frame and corner bolts."),
    ("big_button", props_puzzle.big_button, "puzzle", "device", "cyl", False, "small", "trigger", "Chunky octagonal pedestal with domed push cap, spring neck and glowing ring."),
    ("goal_pad", props_puzzle.goal_pad, "puzzle", "device", "cyl", False, "medium", "goal", "Round goal dais with glowing target rings, inward chevrons, pylons and floating ring."),
    ("weighted_cube", props_puzzle.weighted_cube, "puzzle", "prop", "box", False, "medium", "movable", "Heavy stone cube with steel corner brackets, glowing runes and gold carry ring."),
    ("lever", props_puzzle.lever, "puzzle", "device", "box", False, "small", "trigger", "Stone housing with steel fork, pivoting wooden arm, ruby knob and red/green lamps."),
    ("gear", props_puzzle.gear, "puzzle", "device", "box", False, "medium", "mechanism", "Upright cog wheel with bevelled teeth, spokes, gold hub and glowing axle gem."),
    ("puzzle_lock", props_puzzle.puzzle_lock, "puzzle", "device", "box", False, "medium", "lock", "Dial lock panel with three concentric rings, keyhole and red/green status lamps."),
    ("puzzle_door", props_puzzle.puzzle_door, "puzzle", "building", "box", False, "medium", "door,hero", "Double stone puzzle door with glowing seam, ring emblem, rune bars and floating key gem."),
    ("laser_emitter", props_puzzle.laser_emitter, "puzzle", "device", "hull", False, "medium", "logic,beam", "Laser emitter pylon: armoured column, pronged lens head, glowing core and heat sink."),
    ("laser_receiver", props_puzzle.laser_receiver, "puzzle", "device", "hull", False, "medium", "logic,beam", "Laser receiver pylon with concave sensor dish, rings, cross-hair prongs and lamp."),
    ("mirror_pillar", props_puzzle.mirror_pillar, "puzzle", "device", "cyl", False, "small", "logic,beam", "Round stone column topped with a 45-degree gold-framed mirror and aiming lamp."),
    ("ice_block", props_puzzle.ice_block, "puzzle", "prop", "box", False, "small", "movable,elemental", "Translucent ice push-block with inner crystal core, frost cap, bubbles and base shards."),
    ("portal_ring", props_puzzle.portal_ring, "puzzle", "structure", "hull", False, "medium", "goal,hero", "Standing portal: stone plinth, thick rune ring, floating shards and swirling arcane discs."),
    ("puzzle_key", props_puzzle.puzzle_key, "puzzle", "pickup", "box", True, "small", "pickup,key", "Relic key with ringed three-spoke bow, gem, collared shaft and diamond teeth."),
    ("tetromino", props_puzzle.tetromino, "puzzle", "piece", "box", False, "small", "shape", "Four-cell block piece (I, O, T, S, Z, J, L) with studs, bevels and centre pip."),
    ("magnet", props_puzzle.magnet, "puzzle", "device", "hull", False, "medium", "logic,pull", "Horseshoe magnet on its arc with steel pole shoes, glowing field arcs and sparks."),
    ("pipe_tile", props_puzzle.pipe_tile, "puzzle", "tile", "mesh", False, "medium", "modular,logic", "1 m modular pipe tile (straight, corner, elbow, tee, cross, end) with flanges and gauge."),
    ("puzzle_shape", props_puzzle.puzzle_shape, "puzzle", "piece", "box", False, "tiny", "shape", "Chunky shape piece (triangle, diamond, hexagon, pentagon, circle, square, star, heart, gear, cross, leaf)."),

    # -------------------------------------------------------------- rhythm ----
    ("speaker_stack", props_rhythm.speaker_stack, "rhythm", "device", "box", False, "medium", "stage,audio", "Stacked PA speakers with woofer cone, tweeter horn, neon rims, EQ bar and top handle."),
    ("boombox", props_rhythm.boombox, "rhythm", "device", "box", False, "medium", "audio,retro", "Retro boombox with twin speakers, cassette deck, sliders, carry handle and whip antenna."),
    ("dj_turntable", props_rhythm.dj_turntable, "rhythm", "device", "box", False, "medium", "dj,stage", "DJ turntable and mixer: spinning platter with vinyl, tonearm, faders, VU meters and glowing rim."),
    ("spotlight", props_rhythm.spotlight, "rhythm", "decor", "hull", False, "medium", "light,stage", "Tripod stage spotlight with tilted PAR can, coloured gel ring and big emissive lens."),
    ("stage_truss", props_rhythm.stage_truss, "rhythm", "structure", "box", False, "large", "stage,hero", "Goalpost truss with latticed box beams, neon tubes and three hanging spotlights (3.6 m)."),
    ("microphone", props_rhythm.microphone, "rhythm", "prop", "cyl", False, "medium", "vocal,stage", "Round-base mic stand with telescopic pole, tilted capsule, glowing mesh grille and cable."),
    ("drum", props_rhythm.drum, "rhythm", "prop", "cyl", False, "medium", "instrument", "Floor tom on three legs with lacquered shell, cream heads, gold lugs and drumsticks."),
    ("guitar", props_rhythm.guitar, "rhythm", "prop", "box", False, "medium", "instrument", "Electric guitar on an A-frame stand: double-cutaway body, pickups, fretted neck, tuners and strings."),
    ("keyboard", props_rhythm.keyboard, "rhythm", "prop", "box", False, "medium", "instrument", "Synthesizer on an X-stand with 14 keys, control knobs, glowing strip and music rest."),
    ("vinyl_disc", props_rhythm.vinyl_disc, "rhythm", "decor", "box", False, "medium", "music,retro", "Vinyl record half out of its sleeve on a display easel with grooves, label and neon shine."),
    ("jukebox", props_rhythm.jukebox, "rhythm", "device", "box", False, "medium", "retro,hero", "Arch-top jukebox with nested glowing tubes, record window, grille bars and button row."),
    ("neon_note", props_rhythm.neon_note, "rhythm", "decor", "none", False, "small", "neon,sign", "Glowing neon music note on a slim stand (single quaver or beamed pair) with halo."),
    ("balloon_cluster", props_rhythm.balloon_cluster, "rhythm", "decor", "cyl", False, "medium", "party", "Bunch of glossy balloons tied with curling strings to a golden weight."),
    ("gift_box", props_rhythm.gift_box, "rhythm", "decor", "box", False, "small", "party,reward", "Wrapped present with overhanging lid, crossing ribbons, two-loop bow, tag and sparkles."),
    ("cake", props_rhythm.cake, "rhythm", "decor", "box", False, "large", "party,reward", "Two-tier celebration cake on a gold stand with scalloped icing, cherries, sprinkles and lit candles."),
    ("trophy", props_rhythm.trophy, "rhythm", "decor", "box", False, "medium", "reward,hero", "Championship cup on a wooden plinth with fluted gold bowl, scroll handles, star and gem."),
    ("disco_ball", props_rhythm.disco_ball, "rhythm", "decor", "none", False, "medium", "light,party", "Hanging mirror ball with faceted shell, coloured glint plates, gold cap and chain."),

    # --------------------------------------------------------------- party ----
    ("meeting_table", props_party.meeting_table, "party", "furniture", "mesh", False, "large", "meeting,hero", "Round council table with pedestal, glowing inlay rings, centre call button and six colour-coded stools."),
    ("podium", props_party.podium, "party", "furniture", "box", False, "medium", "meeting", "Speaker podium with stone steps, gilded star crest, tilted lectern, gooseneck mic and banners."),
    ("voting_booth", props_party.voting_booth, "party", "structure", "mesh", False, "medium", "voting,hero", "Polling booth with panelled walls, scalloped curtain bundles, writing shelf, ballot slip, star header and lamp."),
    ("ballot_box", props_party.ballot_box, "party", "prop", "box", False, "medium", "voting", "Pedestal ballot box: transparent box full of slips, gold lid with slot, padlock and red/green lamps."),
    ("task_console", props_party.task_console, "party", "device", "hull", False, "medium", "task,sci-fi", "Sci-fi task station with tilted glowing screen, key grid, side grips, antenna and hologram rings."),
    ("meeple_token", props_party.meeple_token, "party", "piece", "hull", False, "medium", "token,character", "Board-game pawn with glossy lathe body, head, outstretched arms, glowing base ring (recolour by `color`)."),
    ("dice", props_party.dice, "party", "piece", "box", False, "medium", "game", "Oversized rounded d6 with pips on three faces, coloured edge bands, gold corners and sparkles."),
    ("playing_cards", props_party.playing_cards, "party", "piece", "box", False, "medium", "game", "Three fanned playing cards with rounded stock, heart/diamond/star emblems, corner pips and gold frames."),
    ("party_banner", props_party.party_banner, "party", "decor", "none", False, "medium", "decor,hero", "Bunting between two wooden poles: sagging rope, triangular flags in party colours and gold finials (2.6 m)."),
    ("photo_booth", props_party.photo_booth, "party", "structure", "mesh", False, "large", "decor,hero", "Photo booth on a raised platform: star-patterned back wall, drapes, marquee-bulb header, tripod camera with ring light and top hat."),
    ("pinata", props_party.pinata, "party", "decor", "none", False, "medium", "decor,hero", "Layered star piñata with fringe, tassels and confetti hanging from a timber frame (2.1 m)."),
    ("confetti_cannon", props_party.confetti_cannon, "party", "decor", "hull", False, "large", "decor,fx", "Striped party popper cone with gold bands, confetti burst, curling streamers and glow rim."),
    ("emergency_bell", props_party.emergency_bell, "party", "device", "hull", False, "medium", "alarm,hero", "Alarm bell on a timber post: bracket arm, big red dome with gold lip, clapper, striker hammer and warning lamp."),
    ("vent_grate", props_party.vent_grate, "party", "tile", "mesh", False, "small", "stealth,tile", "Floor vent grate with angled slats, corner bolts and two glowing eyes peeking from the dark duct."),
    ("security_camera", props_party.security_camera, "party", "device", "box", False, "medium", "security", "CCTV camera on a bracketed arm with sun hood, lens, IR LEDs, status light and cable."),
    ("trivia_buzzer", props_party.trivia_buzzer, "party", "prop", "cyl", False, "medium", "quiz", "Tabletop quiz buzzer with dark base, gold band, glossy red dome and indicator LED."),
]

CATALOG = {}
for _name, _fn, _genre, _cat, _col, _spin, _budget, _tags, _desc in _ROWS:
    CATALOG[_name] = {"name": _name, "fn": _fn, "genre": _genre, "category": _cat, "collider": _col, "spin": _spin,
                      "budget": _budget, "budget_tris": BUDGETS[_budget], "tags": _tags.split(","), "desc": _desc}

# the classic builder table stays the fallback for anything odd a user calls directly
PROPS = dict(_classic.PROPS)
PROPS.update({k: v["fn"] for k, v in CATALOG.items()})

GENRE_PROPS = {g: {k: v["fn"] for k, v in CATALOG.items() if v["genre"] == g} for g in GENRES}


def names(genre=None):
    """All prop names, optionally filtered to one genre."""
    if genre is None:
        return list(CATALOG)
    return [k for k, v in CATALOG.items() if v["genre"] == genre]


def meta(name):
    """Metadata dict for a prop name (raises KeyError with a helpful message)."""
    try:
        return CATALOG[name]
    except KeyError:
        raise KeyError("unknown prop %r - see references/prop-catalog.md (or catalog.names())" % (name,))


def by_category(category, genre=None):
    return [k for k, v in CATALOG.items() if v["category"] == category and (genre is None or v["genre"] == genre)]


def genre_defaults(genre):
    """Presentation defaults for a genre (palette, cinematic preset, skybox, camera angles)."""
    return dict(GENRES.get(genre, GENRES["classic"]))


def stats():
    """Quick summary: {genre: (count, tris_planned)}."""
    out = {}
    for g in GENRES:
        rows = [v for v in CATALOG.values() if v["genre"] == g]
        out[g] = (len(rows), sum(v["budget_tris"] for v in rows))
    return out
