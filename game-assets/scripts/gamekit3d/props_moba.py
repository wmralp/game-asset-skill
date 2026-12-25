"""MOBA and Battle Royale props: team structures, lane/river tiles, brushes, loot and BR gadgets.

`team="blue"` / `team="red"` swaps the team colour on structures so the same prop works
for both sides. Y up, metres, pivot at the base centre, front = +Z.
"""
import math

from .props import Kit, add_halo
from .mesh import leaf_outline

TAU = 2 * math.pi


def _shard(k, mat, color, r, h, at=(0, 0, 0), rot=None, seg=6, strength=2.6, lean=0.0):
    """Glowing faceted crystal shard (pointed prism)."""
    prof = [(0.0, 0.0), (r * 0.74, 0.0), (r, h * 0.3), (r * 0.8, h * 0.72), (0.0, h)]
    k.lathe(mat, color, prof, at=at, rot=rot, seg=seg, roughness=0.12, metallic=0.1, emissive=k.col(color),
            emissive_strength=strength)


def _blade(k, x, z, h, lean_x, lean_z, color="leaf", w=0.09, rot_y=0.0):
    """One extruded grass blade leaning outward."""
    k.prism("grass_blade", color, leaf_outline(h, w, 6), 0.022, at=(x, 0, z),
            rot=[("x", lean_x), ("z", lean_z), ("y", rot_y)], bevel=0.006, roughness=0.8)


# ------------------------------------------------------- team structures ----

def nexus_crystal(palette=None, team="blue", stone="stone", stone_dark="stone_dark", gold="gold"):
    """Team nexus: stepped dais, rune pedestal, giant floating team crystal with orbit rings and shards (3.0 m)."""
    k = Kit(palette)
    dais = [(0, 0), (1.3, 0), (1.3, 0.16), (1.12, 0.3), (0.86, 0.36), (0, 0.36)]
    k.lathe("nexus_dais", stone_dark, dais, seg=14, roughness=0.88)
    k.torus("nexus_dais_ring", stone, 1.03, 0.075, at=(0, 0.31, 0), seg_major=14, seg_minor=6, roughness=0.88)
    k.torus("nexus_glow_ring", team, 0.74, 0.045, at=(0, 0.4, 0), seg_major=16, seg_minor=5, roughness=0.2,
            emissive=k.col(team), emissive_strength=2.6)
    ped = [(0, 0.36), (0.42, 0.36), (0.34, 0.58), (0.26, 0.9), (0.4, 1.0), (0.42, 1.08), (0, 1.08)]
    k.lathe("nexus_pedestal", stone, ped, seg=12, roughness=0.86)
    k.torus("nexus_pedestal_band", gold, 0.41, 0.04, at=(0, 1.06, 0), seg_major=14, seg_minor=5, metallic=0.85, roughness=0.3)
    for a in (0, 120, 240):
        cx, cz = math.cos(math.radians(a)) * 0.36, math.sin(math.radians(a)) * 0.36
        k.box("nexus_rune", team, 0.07, 0.34, 0.06, at=(cx, 0.62, cz), rot=("y", -a), bevel=0.02, emissive=k.col(team),
              emissive_strength=2.6)
    # main crystal
    _shard(k, "nexus_crystal", team, 0.44, 1.42, at=(0, 1.16, 0), seg=6, strength=3.0)
    # belt ring + tilted orbit ring
    k.torus("nexus_ring", gold, 0.6, 0.045, at=(0, 1.8, 0), seg_major=18, seg_minor=5, metallic=0.85, roughness=0.3)
    k.torus("nexus_orbit", team, 0.74, 0.028, at=(0, 1.86, 0), rot=[("x", 24), ("z", 14)], seg_major=18, seg_minor=4, roughness=0.2,
            emissive=k.col(team), emissive_strength=2.4)
    # orbiting shards + base crystals
    for a, y, rr in ((20, 1.35, 0.64), (150, 2.1, 0.68), (265, 1.6, 0.66)):
        _shard(k, "nexus_shard", team, 0.1, 0.34, at=(math.cos(math.radians(a)) * rr, y, math.sin(math.radians(a)) * rr),
               rot=[("z", 22), ("y", a)], seg=5, strength=2.8)
    for a in (40, 210):
        _shard(k, "nexus_crystal_small", team, 0.12, 0.5, at=(math.cos(math.radians(a)) * 0.92, 0.34, math.sin(math.radians(a)) * 0.92),
               rot=("z", 12 if a < 90 else -12), seg=5, strength=2.4)
    add_halo(k, (0, 1.86, 0), radius=0.85, color=team, alpha=0.2, strength=2.2)
    return k.merge("nexus_crystal")


def moba_tower(palette=None, team="blue", stone="stone", stone_dark="stone_dark", gold="gold", wood="wood_dark"):
    """Team turret: stepped base, tapered rune column, team banners and a glowing crown crystal (4.1 m)."""
    k = Kit(palette)
    base = [(0, 0), (1.0, 0), (1.0, 0.18), (0.84, 0.3), (0.62, 0.36), (0, 0.36)]
    k.lathe("tower_base", stone_dark, base, seg=12, roughness=0.88)
    k.torus("tower_base_ring", team, 0.8, 0.04, at=(0, 0.33, 0), seg_major=14, seg_minor=5, roughness=0.2,
            emissive=k.col(team), emissive_strength=2.4)
    col = [(0, 0.36), (0.56, 0.36), (0.44, 0.62), (0.32, 1.0), (0.28, 2.3), (0.34, 2.55), (0.46, 2.72), (0.5, 2.86), (0, 2.86)]
    k.lathe("tower_column", stone, col, seg=12, roughness=0.86)
    for y, r in ((1.1, 0.305), (2.35, 0.295)):
        k.torus("tower_band", stone_dark, r, 0.045, at=(0, y, 0), seg_major=12, seg_minor=5, roughness=0.88)
    k.torus("tower_capital", gold, 0.47, 0.06, at=(0, 2.84, 0), seg_major=14, seg_minor=5, metallic=0.85, roughness=0.32)
    k.cyl("tower_crown", stone_dark, 0.42, 0.16, at=(0, 2.88, 0), seg=12, bevel=0.04, roughness=0.88)
    # rune strips on the column front and sides
    for a in (0, 90, 180, 270):
        cx, cz = math.sin(math.radians(a)) * 0.295, math.cos(math.radians(a)) * 0.295
        k.box("tower_rune", team, 0.075, 0.9, 0.05, at=(cx, 1.3, cz), rot=("y", a), bevel=0.02, emissive=k.col(team),
              emissive_strength=2.4)
        k.box("tower_rune", team, 0.28, 0.07, 0.05, at=(cx * 1.02, 1.7, cz * 1.02), rot=("y", a), bevel=0.02,
              emissive=k.col(team), emissive_strength=2.4)
    # banners on a wooden crossbar
    k.rod("tower_banner_bar", wood, 0.04, 1.25, at=(0, 2.5, 0), axis="x", seg=7)
    for sx in (-1, 1):
        k.prism("tower_banner", team, [(0, 0), (0.26, 0), (0.26, -0.72), (0.13, -0.56), (0, -0.72)], 0.03,
                at=(sx * 0.36 - 0.13, 2.52, 0.3), bevel=0.01, roughness=0.9)
        k.sphere("tower_banner_gem", gold, 0.05, at=(sx * 0.36, 2.2, 0.33), subdiv=0, scale=(1.0, 1.0, 0.4), metallic=0.85,
                 roughness=0.3)
    # crown crystal + shards
    _shard(k, "tower_crystal", team, 0.26, 0.92, at=(0, 3.02, 0), seg=6, strength=3.1)
    for a in (0, 120, 240):
        _shard(k, "tower_shard", team, 0.08, 0.3, at=(math.cos(math.radians(a)) * 0.36, 3.02, math.sin(math.radians(a)) * 0.36),
               rot=("z", 0), seg=5, strength=2.6)
    add_halo(k, (0, 3.5, 0), radius=0.62, color=team, alpha=0.2, strength=2.2)
    return k.merge("moba_tower")


def moba_inhibitor(palette=None, team="blue", stone="stone", stone_dark="stone_dark", gold="gold"):
    """Team inhibitor: round altar ringed by four stone pylons with a caged glowing orb and crystal collar (1.8 m)."""
    k = Kit(palette)
    base = [(0, 0), (1.0, 0), (1.0, 0.16), (0.86, 0.3), (0.64, 0.38), (0.5, 0.5), (0, 0.5)]
    k.lathe("inhibitor_base", stone_dark, base, seg=14, roughness=0.88)
    k.torus("inhibitor_ring", gold, 0.8, 0.055, at=(0, 0.24, 0), seg_major=14, seg_minor=5, metallic=0.85, roughness=0.32)
    k.torus("inhibitor_glow", team, 0.62, 0.04, at=(0, 0.43, 0), seg_major=16, seg_minor=5, roughness=0.2, emissive=k.col(team),
            emissive_strength=2.4)
    for a in (45, 135, 225, 315):
        cx, cz = math.cos(math.radians(a)) * 0.62, math.sin(math.radians(a)) * 0.62
        k.box("inhibitor_pylon", stone, 0.16, 0.82, 0.16, at=(cx, 0.3, cz), rot=("y", -a + 45), bevel=0.03, roughness=0.88)
        k.box("inhibitor_pylon_cap", gold, 0.2, 0.08, 0.2, at=(cx, 1.12, cz), rot=("y", -a + 45), bevel=0.025, metallic=0.85,
              roughness=0.32)
        k.sphere("inhibitor_pylon_light", team, 0.055, at=(cx, 1.24, cz), subdiv=0, emissive=k.col(team), emissive_strength=3.0)
    # orb + cage rings
    k.sphere("inhibitor_orb", team, 0.3, at=(0, 1.12, 0), subdiv=1, emissive=k.col(team), emissive_strength=2.8, roughness=0.15)
    k.torus("inhibitor_cage", gold, 0.42, 0.035, at=(0, 1.12, 0), rot=("x", 72), seg_major=18, seg_minor=5, metallic=0.85,
            roughness=0.3)
    k.torus("inhibitor_cage", gold, 0.42, 0.035, at=(0, 1.12, 0), rot=[("x", -32), ("y", 40)], seg_major=18, seg_minor=5,
            metallic=0.85, roughness=0.3)
    k.torus("inhibitor_cage", gold, 0.42, 0.03, at=(0, 1.12, 0), rot=[("x", 100), ("y", 20)], seg_major=18, seg_minor=5,
            metallic=0.85, roughness=0.3)
    add_halo(k, (0, 1.12, 0), radius=0.55, color=team, alpha=0.22, strength=2.2)
    return k.merge("moba_inhibitor")


# ------------------------------------------------------------ terrain kit ----

def moba_wall(palette=None, stone="stone", stone_dark="stone_dark", moss="moss", leaf="leaf", accent="arcane"):
    """Jungle terrain wall: layered rock slab with mossy top, creeping vines and a small crystal seam (2.6 x 1.1 x 1.95 m)."""
    k = Kit(palette)
    slab = [(-1.25, 0), (1.25, 0), (1.22, 0.5), (1.0, 0.95), (0.62, 1.45), (0.25, 1.82), (-0.2, 1.95), (-0.62, 1.62),
            (-0.98, 1.1), (-1.24, 0.55)]
    k.prism("wall_rock", stone_dark, slab, 1.0, bevel=0.1, roughness=0.96)
    inner = [(-0.95, 0), (0.98, 0), (0.92, 0.48), (0.7, 0.9), (0.36, 1.3), (0.05, 1.6), (-0.3, 1.72), (-0.62, 1.42),
             (-0.86, 0.95)]
    k.prism("wall_rock_face", stone, inner, 1.1, bevel=0.09, roughness=0.94)
    # smaller buttress rock on the side
    side = [(-0.42, 0), (0.46, 0), (0.36, 0.5), (0.1, 0.9), (-0.2, 0.78), (-0.4, 0.42)]
    k.prism("wall_rock_side", k.shade(k.col(stone), -0.05), side, 0.7, at=(1.25, 0, 0.3), rot=("y", -18), bevel=0.07,
            roughness=0.95)
    # cracks
    k.box("wall_crack", k.shade(k.col(stone), -0.3), 0.05, 0.6, 0.03, at=(0.25, 0.5, 0.55), rot=("z", 14), roughness=0.95)
    k.box("wall_crack", k.shade(k.col(stone), -0.3), 0.04, 0.34, 0.03, at=(-0.42, 0.62, 0.55), rot=("z", -22), roughness=0.95)
    # mossy caps and trailing vines
    for x, y, z, r in ((-0.35, 1.8, 0.1, 0.28), (0.1, 1.84, -0.1, 0.24), (0.5, 1.5, 0.15, 0.22), (-0.8, 1.25, 0.2, 0.2)):
        k.sphere("wall_moss", moss, r, at=(x, y, z), subdiv=1, scale=(1.25, 0.5, 1.1), roughness=0.95)
    for x, y, ln in ((-0.7, 1.2, 0.6), (-0.45, 1.35, 0.85), (0.62, 1.3, 0.7), (0.2, 1.6, 0.5)):
        k.tube("wall_vine", "leaf_dark", [(x, y, 0.56), (x + 0.06, y - ln * 0.4, 0.6), (x - 0.04, y - ln * 0.75, 0.57),
                                          (x + 0.05, y - ln, 0.6)], r=0.022, seg=5, smooth=4, roughness=0.9)
        for j in range(3):
            k.sphere("wall_vine_leaf", leaf, 0.085, at=(x + (0.1 if j % 2 else -0.1), y - ln * (0.3 + j * 0.25), 0.61), subdiv=0,
                     scale=(1.25, 0.55, 0.5), roughness=0.85)
    # crystal seam
    _shard(k, "wall_crystal", accent, 0.07, 0.3, at=(0.42, 0.55, 0.52), rot=("z", -32), seg=5, strength=2.4)
    _shard(k, "wall_crystal", accent, 0.05, 0.2, at=(0.55, 0.5, 0.5), rot=("z", -55), seg=5, strength=2.2)
    return k.merge("moba_wall")


def moba_bush(palette=None, leaf="leaf", leaf_dark="leaf_dark", berry="pink", size=1.0):
    """Tall concealment brush: dense clump of leaf clusters with a few bright berries (1.7 x 1.15 x 1.2 m)."""
    k = Kit(palette)
    s = size
    lumps = [(0, 0.62, 0, 0.5), (0.42, 0.5, 0.12, 0.4), (-0.44, 0.52, 0.05, 0.4), (0.15, 0.42, -0.38, 0.38),
             (-0.18, 0.45, 0.36, 0.36), (0.05, 0.86, 0.05, 0.38), (-0.3, 0.78, -0.2, 0.3), (0.32, 0.8, -0.12, 0.3),
             (0.25, 0.72, 0.3, 0.28), (-0.1, 0.98, -0.05, 0.26)]
    for i, (x, y, z, r) in enumerate(lumps):
        col = k.shade(leaf, -0.1) if i % 3 == 1 else (k.col(leaf_dark) if i % 4 == 3 else k.col(leaf))
        k.sphere("bush_leaf", col, r * s, at=(x * s, y * s, z * s), subdiv=1, scale=(1.0, 0.92, 1.0), roughness=0.88,
                 emissive=None)
    # leaf sprays
    for i in range(10):
        a = i * 2.4
        r = 0.42 + 0.14 * (i % 3)
        k.prism("bush_spray", k.shade(leaf, 0.08), leaf_outline(0.34, 0.14, 5), 0.02,
                at=(math.cos(a) * r * s, 0.55 * s + 0.22 * s * (i % 3), math.sin(a) * r * s),
                rot=[("x", 50), ("y", math.degrees(a)), ("z", 0)], bevel=0.005, roughness=0.85)
    for i in range(7):
        a = i * 1.7 + 0.5
        k.sphere("bush_berry", berry, 0.05 * s, at=(math.cos(a) * 0.58 * s, (0.55 + 0.3 * (i % 3)) * s, math.sin(a) * 0.52 * s),
                 subdiv=0, roughness=0.5)
    return k.merge("moba_bush")


def moba_brush(palette=None, leaf="leaf", leaf_dark="leaf_dark", seed=0, blades=16):
    """Low grass patch (0.95 x 0.5 m): fanned extruded blades in two greens, great for scattering."""
    k = Kit(palette)
    rnd = (seed * 9301 + 49297) % 233280
    for i in range(blades):
        rnd = (rnd * 9301 + 49297) % 233280
        u = rnd / 233280.0
        rnd = (rnd * 9301 + 49297) % 233280
        v = rnd / 233280.0
        a = TAU * i / blades + u * 0.4
        r = 0.42 * (0.15 + 0.85 * (v ** 0.6))
        h = 0.3 + 0.28 * u
        _blade(k, math.cos(a) * r, math.sin(a) * r, h, lean_x=math.sin(a) * -22, lean_z=math.cos(a) * 22,
               color=("leaf" if i % 3 else "leaf_dark"), w=0.1, rot_y=math.degrees(a))
    return k.merge("moba_brush")


def moba_lane_tile(palette=None, stone="stone_dark", dirt="dirt", grass="grass", gold="gold"):
    """Modular 3 m lane tile: stone kerb, packed-earth lane, cobble wheel ruts and grass verges (3.0 x 0.34 x 3.0 m)."""
    k = Kit(palette)
    k.box("tile_base", stone, 3.0, 0.24, 3.0, at=(0, 0, 0), bevel=0.03, roughness=0.92)
    k.box("tile_lane", dirt, 2.9, 0.06, 2.9, at=(0, 0.24, 0), roughness=0.96)
    k.box("tile_center", k.shade(k.col(dirt), 0.16), 2.9, 0.055, 1.3, at=(0, 0.265, 0), roughness=0.95)
    for i in range(6):
        x = -1.2 + i * 0.48
        k.box("tile_cobble", k.shade(k.col("stone"), -0.05 + 0.06 * (i % 2)), 0.36, 0.035, 0.5, at=(x, 0.31, 0.14 * (1 if i % 2 else -1)),
              rot=("y", 4 * (1 if i % 2 else -1)), bevel=0.03, roughness=0.9)
    for sz in (-1, 1):
        k.box("tile_verge", grass, 2.94, 0.075, 0.72, at=(0, 0.29, sz * 1.08), roughness=0.95)
        for i in range(5):
            x = -1.2 + i * 0.6 + (0.1 if sz > 0 else -0.05)
            _blade(k, x, sz * (1.02 + 0.04 * (i % 3)), 0.24 + 0.05 * (i % 2), lean_x=sz * 16, lean_z=6, color="leaf", w=0.08,
                   rot_y=20 * i)
    k.box("tile_edge_a", gold, 0.6, 0.04, 0.08, at=(-0.9, 0.3, 0.56), roughness=0.6)
    k.box("tile_edge_b", gold, 0.6, 0.04, 0.08, at=(0.9, 0.3, -0.56), roughness=0.6)
    return k.merge("moba_lane_tile")


def moba_river_tile(palette=None, water="water", stone="stone", moss="moss", leaf="leaf", lily="pink", sand="sand"):
    """Modular 3 m river tile: clear water over sand bed, ripple rings, rock, lily pads, lotus and reeds (3.0 x 0.3 x 3.0 m)."""
    k = Kit(palette)
    k.box("river_base", "stone_dark", 3.0, 0.2, 3.0, at=(0, 0, 0), bevel=0.03, roughness=0.92)
    k.box("river_bed", sand, 2.96, 0.03, 2.96, at=(0, 0.2, 0), roughness=0.95)
    k.box("river_water", water, 2.94, 0.035, 2.94, at=(0, 0.225, 0), roughness=0.05, metallic=0.05, emissive=k.col(water),
          emissive_strength=0.35)
    for r, x, z in ((0.52, 0.35, 0.3), (0.3, -0.55, -0.5), (0.22, 0.9, -0.7)):
        k.torus("river_ripple", k.shade(k.col(water), 0.3), r, 0.03, at=(x, 0.27, z), seg_major=18, seg_minor=4, roughness=0.08)
    # rock at the bank
    k.sphere("river_rock", stone, 0.34, at=(-0.95, 0.28, 0.85), subdiv=1, scale=(1.3, 0.62, 1.0), roughness=0.95)
    k.sphere("river_rock_moss", moss, 0.2, at=(-0.98, 0.46, 0.85), subdiv=0, scale=(1.2, 0.35, 1.0), roughness=0.95)
    # lily pads + lotus
    for x, z, r in ((0.62, 0.45, 0.2), (0.28, 0.78, 0.15), (0.86, 0.08, 0.13)):
        k.cyl("river_lily_pad", leaf, r, 0.02, at=(x, 0.262, z), seg=12, roughness=0.6)
    k.sphere("river_lotus", lily, 0.075, at=(0.62, 0.33, 0.45), subdiv=0, roughness=0.55)
    k.sphere("river_lotus", "cream", 0.04, at=(0.62, 0.36, 0.45), subdiv=0, roughness=0.55)
    # reeds in the corner
    for i in range(6):
        a = 1.2 + i * 0.16
        bx, bz = -1.05 + 0.1 * math.cos(a), -0.95 + 0.12 * math.sin(a) + (i % 3) * 0.11
        h = 0.72 + 0.12 * (i % 3)
        k.cyl("river_reed", "leaf_dark", 0.02, h, at=(bx, 0.22, bz), seg=5, roughness=0.85)
        k.cyl("river_reed_head", "bark", 0.035, 0.16, at=(bx, 0.22 + h - 0.02, bz), seg=6, bevel=0.03, roughness=0.85)
    return k.merge("moba_river_tile")


# ---------------------------------------------------------- BR loot + kit ----

def loot_crate_br(palette=None, rarity="rare", wood="wood", metal="steel", dark="dark"):
    """Battle Royale loot crate: banded supply box with colour-coded rarity glow (0.92 x 0.56 x 0.66 m).

    rarity: 'common' (cream), 'rare' (blue), 'epic' (purple), 'legendary' (orange / gold).
    """
    glow = {"common": "cream", "rare": "blue", "epic": "purple", "legendary": "orange"}.get(rarity, "blue")
    k = Kit(palette)
    g = k.col(glow)
    k.box("crate_body", wood, 0.9, 0.4, 0.62, at=(0, 0.02, 0), bevel=0.03, roughness=0.82)
    k.box("crate_lid", k.shade(k.col(wood), 0.08), 0.94, 0.1, 0.66, at=(0, 0.42, 0), bevel=0.03, roughness=0.82)
    for sy in (0.17, 0.47):
        k.box("crate_glow_band", glow, 0.95, 0.04, 0.67, at=(0, sy, 0), roughness=0.3, emissive=g, emissive_strength=2.8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("crate_corner", metal, 0.08, 0.52, 0.08, at=(sx * 0.43, 0.0, sz * 0.29), bevel=0.018, metallic=0.7,
                  roughness=0.42)
        k.box("crate_handle", metal, 0.05, 0.035, 0.24, at=(sx * 0.47, 0.3, 0), bevel=0.012, metallic=0.7, roughness=0.42)
    k.box("crate_emblem", glow, 0.12, 0.12, 0.03, at=(0, 0.47, 0.33), rot=[("z", 45)], bevel=0.012, roughness=0.3,
          emissive=g, emissive_strength=3.0)
    for sx in (-0.28, 0.28):
        k.box("crate_brace", metal, 0.09, 0.42, 0.65, at=(sx, 0.01, 0), bevel=0.02, metallic=0.65, roughness=0.45)
    return k.merge("loot_crate_br")


def airdrop_crate(palette=None, body="navy", metal="steel", accent="hazard", glow="orange", rope="rope", canvas="canvas"):
    """Airdrop supply drop: armored cube on skids, hazard chevrons, beacon lamp and bundled parachute straps (1.45 m)."""
    k = Kit(palette)
    g = k.col(glow)
    k.box("drop_body", body, 1.06, 0.92, 1.06, at=(0, 0.1, 0), bevel=0.05, roughness=0.6, metallic=0.25)
    k.box("drop_lid", k.shade(k.col(body), 0.12), 1.12, 0.14, 1.12, at=(0, 1.02, 0), bevel=0.045, roughness=0.55, metallic=0.3)
    k.box("drop_belly", metal, 1.14, 0.12, 1.14, at=(0, 0.0, 0), bevel=0.035, metallic=0.65, roughness=0.45)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("drop_rail", accent, 0.1, 1.06, 0.1, at=(sx * 0.55, 0.06, sz * 0.55), bevel=0.025, roughness=0.55)
            k.cyl("drop_shock", metal, 0.1, 0.18, at=(sx * 0.4, 0.0, sz * 0.4), seg=8, bevel=0.02, metallic=0.6, roughness=0.5)
    for sz in (-1, 1):
        for i in range(3):
            k.box("drop_chevron", accent, 0.2, 0.06, 0.03, at=(-0.24 + i * 0.24, 0.78, sz * 0.54), rot=("z", 18 if i % 2 else -18),
                  roughness=0.55)
        k.box("drop_glow", glow, 0.62, 0.06, 0.03, at=(0, 0.42, sz * 0.537), emissive=g, emissive_strength=2.8)
    # beacon mast + lamp
    k.cyl("drop_mast", metal, 0.05, 0.24, at=(0, 1.16, 0), seg=8, metallic=0.65, roughness=0.45)
    k.torus("drop_mast_ring", accent, 0.09, 0.028, at=(0, 1.28, 0), seg_major=10, seg_minor=5, roughness=0.5)
    k.sphere("drop_lamp", glow, 0.115, at=(0, 1.46, 0), subdiv=1, emissive=g, emissive_strength=3.4, roughness=0.15)
    k.cone("drop_lamp_cap", metal, 0.15, 0.1, at=(0, 1.57, 0), seg=10, metallic=0.65, roughness=0.45)
    add_halo(k, (0, 1.46, 0), radius=0.5, color=glow, alpha=0.22, strength=2.4)
    # straps disappearing upward + a little canopy bundle on the lid corner
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.tube("drop_strap", rope, [(sx * 0.46, 1.15, sz * 0.46), (sx * 0.34, 1.36, sz * 0.34)], r=0.025, seg=5, roughness=0.9)
    k.sphere("drop_canopy", canvas, 0.22, at=(0.3, 1.17, -0.28), subdiv=1, scale=(1.25, 0.45, 1.0), roughness=0.95)
    return k.merge("airdrop_crate")


def loot_spawn_pad(palette=None, metal="steel", body="gunmetal", pad="navy", glow="teal"):
    """Loot spawn pad: beveled metal disc with glowing ring, inward chevrons and radial tick marks (1.6 m)."""
    k = Kit(palette)
    g = k.col(glow)
    prof = [(0, 0), (0.8, 0), (0.82, 0.05), (0.78, 0.1), (0.64, 0.12), (0, 0.12)]
    k.lathe("pad_base", body, prof, seg=16, roughness=0.55, metallic=0.45)
    k.cyl("pad_surface", pad, 0.64, 0.03, at=(0, 0.12, 0), seg=16, roughness=0.5, metallic=0.2)
    k.torus("pad_glow_ring", glow, 0.61, 0.035, at=(0, 0.15, 0), seg_major=20, seg_minor=5, roughness=0.2, emissive=g,
            emissive_strength=3.0)
    k.torus("pad_inner_ring", metal, 0.32, 0.022, at=(0, 0.155, 0), seg_major=16, seg_minor=5, metallic=0.7, roughness=0.4)
    for a in (0, 90, 180, 270):
        for s in (-1, 1):
            x, z = math.cos(math.radians(a)) * 0.44 - math.sin(math.radians(a)) * s * 0.07, math.sin(math.radians(a)) * 0.44 + math.cos(math.radians(a)) * s * 0.07
            k.box("pad_chevron", glow, 0.2, 0.02, 0.055, at=(x, 0.152, z), rot=("y", -a - s * 42), emissive=g,
                  emissive_strength=3.0)
        k.box("pad_tick", metal, 0.05, 0.025, 0.14, at=(math.cos(math.radians(a)) * 0.72, 0.115, math.sin(math.radians(a)) * 0.72),
              rot=("y", -a), bevel=0.01, metallic=0.7, roughness=0.4)
    for a in (45, 135, 225, 315):
        k.cyl("pad_bolt", metal, 0.04, 0.035, at=(math.cos(math.radians(a)) * 0.72, 0.11, math.sin(math.radians(a)) * 0.72), seg=6,
              metallic=0.8, roughness=0.35)
    add_halo(k, (0, 0.52, 0), radius=0.5, color=glow, alpha=0.12, vertical=False, strength=1.6)
    return k.merge("loot_spawn_pad")


def pickaxe(palette=None, steel="steel", wood="wood", grip="leather", iron="iron"):
    """Mining pickaxe: wrapped handle, steel collar, curved double head with pointed tips (0.98 m)."""
    k = Kit(palette)
    k.cyl("pick_handle", wood, 0.027, 0.96, seg=8, roughness=0.7)
    for y in (0.06, 0.13, 0.2, 0.27):
        k.torus("pick_wrap", grip, 0.03, 0.011, at=(0, y, 0), seg_major=9, seg_minor=4, roughness=0.85)
    k.sphere("pick_pommel", iron, 0.036, at=(0, 0.04, 0), subdiv=0, metallic=0.65, roughness=0.45)
    k.box("pick_collar", iron, 0.1, 0.13, 0.09, at=(0, 0.86, 0), bevel=0.025, metallic=0.65, roughness=0.45)
    k.tube("pick_head", steel, [(-0.34, 0.86, 0), (-0.22, 0.95, 0), (-0.08, 0.985, 0), (0.0, 0.99, 0), (0.08, 0.985, 0),
                                (0.22, 0.95, 0), (0.34, 0.86, 0)], r=0.042, seg=6, smooth=4, metallic=0.85, roughness=0.3)
    for sx in (-1, 1):
        k.cone("pick_tip", steel, 0.048, 0.19, at=(sx * 0.34, 0.86, 0), rot=("z", -sx * 122), seg=6, metallic=0.85, roughness=0.3)
    return k.merge("pickaxe")


def spawn_beacon(palette=None, metal="steel", body="gunmetal", accent="hazard", glow="teal"):
    """Respawn beacon: tripod, armoured control box, pulsing lamp and whip antenna (1.85 m)."""
    k = Kit(palette)
    g = k.col(glow)
    for a in (30, 150, 270):
        x, z = math.cos(math.radians(a)) * 0.3, math.sin(math.radians(a)) * 0.3
        k.tube("beacon_leg", metal, [(x, 0.02, z), (math.cos(math.radians(a)) * 0.2, 0.55, math.sin(math.radians(a)) * 0.2),
                                     (math.cos(math.radians(a)) * 0.09, 0.92, math.sin(math.radians(a)) * 0.09)], r=0.03, seg=6,
               metallic=0.65, roughness=0.45)
        k.box("beacon_foot", accent, 0.14, 0.05, 0.2, at=(x, 0, z), rot=("y", -a), bevel=0.015, roughness=0.6)
    k.cyl("beacon_core", metal, 0.09, 0.5, at=(0, 0.5, 0), seg=8, metallic=0.65, roughness=0.45)
    k.torus("beacon_collar", accent, 0.11, 0.035, at=(0, 0.95, 0), seg_major=10, seg_minor=5, roughness=0.5)
    k.box("beacon_box", body, 0.36, 0.3, 0.3, at=(0, 0.95, 0), bevel=0.045, roughness=0.5, metallic=0.3)
    k.box("beacon_screen", glow, 0.2, 0.11, 0.02, at=(0, 1.08, 0.152), bevel=0.012, emissive=g, emissive_strength=2.8,
          roughness=0.2)
    k.box("beacon_strip", glow, 0.38, 0.035, 0.32, at=(0, 0.97, 0), emissive=g, emissive_strength=2.6)
    for sx in (-1, 1):
        k.rod("beacon_handle", accent, 0.02, 0.2, at=(sx * 0.2, 1.1, 0), axis="y", seg=6, roughness=0.55)
    k.cyl("beacon_mast", metal, 0.035, 0.16, at=(0, 1.25, 0), seg=8, metallic=0.65, roughness=0.45)
    k.sphere("beacon_lamp", glow, 0.085, at=(0, 1.48, 0), subdiv=1, emissive=g, emissive_strength=3.4, roughness=0.15)
    k.torus("beacon_lamp_guard", accent, 0.1, 0.02, at=(0, 1.48, 0), seg_major=12, seg_minor=4, roughness=0.5)
    k.rod("beacon_antenna", metal, 0.011, 0.42, at=(0.12, 1.55, -0.08), axis="y", seg=5, metallic=0.7, roughness=0.4)
    k.sphere("beacon_antenna_tip", glow, 0.026, at=(0.12, 1.77, -0.08), subdiv=0, emissive=g, emissive_strength=3.0)
    add_halo(k, (0, 1.48, 0), radius=0.38, color=glow, alpha=0.24, strength=2.2)
    return k.merge("spawn_beacon")


def buff_shrine(palette=None, stone="stone", stone_dark="stone_dark", gold="gold", orb="arcane", rune="glow", moss="moss"):
    """Jungle buff shrine: mossy round dais with four rune pylons, floating crystal and gold rings (1.45 m)."""
    k = Kit(palette)
    base = [(0, 0), (0.68, 0), (0.68, 0.14), (0.56, 0.28), (0.3, 0.34), (0, 0.34)]
    k.lathe("shrine_base", stone_dark, base, seg=12, roughness=0.9)
    k.torus("shrine_ring", gold, 0.53, 0.045, at=(0, 0.3, 0), seg_major=14, seg_minor=5, metallic=0.85, roughness=0.32)
    k.torus("shrine_glow", rune, 0.38, 0.03, at=(0, 0.36, 0), seg_major=14, seg_minor=4, roughness=0.2, emissive=k.col(rune),
            emissive_strength=2.4)
    for a in (45, 135, 225, 315):
        cx, cz = math.cos(math.radians(a)) * 0.46, math.sin(math.radians(a)) * 0.46
        k.box("shrine_pylon", stone, 0.16, 0.58, 0.16, at=(cx, 0.26, cz), rot=("y", -a + 45), bevel=0.03, roughness=0.9)
        k.box("shrine_pylon_rune", orb, 0.07, 0.3, 0.17, at=(cx, 0.4, cz), rot=("y", -a + 45), bevel=0.02,
              emissive=k.col(orb), emissive_strength=2.6)
    k.lathe("shrine_altar", stone, [(0, 0.34), (0.22, 0.34), (0.16, 0.5), (0.21, 0.58), (0.3, 0.62), (0.3, 0.7), (0, 0.7)],
            seg=10, roughness=0.9)
    _shard(k, "shrine_crystal", orb, 0.14, 0.5, at=(0, 0.78, 0), seg=6, strength=3.0)
    k.torus("shrine_orbit", gold, 0.3, 0.03, at=(0, 1.02, 0), rot=[("x", 18), ("z", -14)], seg_major=16, seg_minor=5,
            metallic=0.85, roughness=0.32)
    add_halo(k, (0, 1.02, 0), radius=0.44, color=orb, alpha=0.22, strength=2.2)
    for a, r in ((0.4, 0.64), (2.3, 0.62), (4.1, 0.66), (5.4, 0.6)):
        k.sphere("shrine_moss", moss, 0.14, at=(math.cos(a) * r, 0.12, math.sin(a) * r), subdiv=0, scale=(1.2, 0.5, 1.0),
                 roughness=0.95)
    return k.merge("buff_shrine")


def moba_ward(palette=None, wood="wood", wood_dark="wood_dark", bone="bone", glow="glow", cloth="red", accent="teal", leaf="leaf"):
    """Totem ward: carved wooden guardian with glowing eyes, bone horns, feather charms and a grass skirt (1.3 m)."""
    k = Kit(palette)
    g = k.col(glow)
    k.cyl("ward_pole", wood, 0.055, 1.15, seg=8, roughness=0.8)
    k.box("ward_head", wood_dark, 0.28, 0.28, 0.26, at=(0, 0.74, 0), bevel=0.045, roughness=0.8)
    k.box("ward_brow", wood_dark, 0.32, 0.06, 0.1, at=(0, 0.96, 0.11), bevel=0.02, roughness=0.8)
    for sx in (-1, 1):
        k.sphere("ward_eye", glow, 0.05, at=(sx * 0.08, 0.89, 0.13), subdiv=0, emissive=g, emissive_strength=3.2)
        k.tube("ward_horn", bone, [(sx * 0.13, 0.98, 0), (sx * 0.24, 1.05, 0.02), (sx * 0.28, 1.16, 0.06)], r=0.035, seg=6,
               smooth=4, roughness=0.6)
        k.prism("ward_feather", cloth, [(0, 0), (0.07, -0.05), (0.06, -0.26), (0, -0.34), (-0.06, -0.26), (-0.07, -0.05)], 0.02,
                at=(sx * 0.24, 0.82, 0.02), rot=("z", sx * 12), bevel=0.008, roughness=0.85)
        k.sphere("ward_feather_bead", accent, 0.03, at=(sx * 0.27, 0.8, 0.04), subdiv=0, roughness=0.5)
    k.box("ward_mouth", "dark", 0.14, 0.05, 0.05, at=(0, 0.8, 0.125), bevel=0.012, roughness=0.7)
    k.box("ward_mouth_teeth", "cream", 0.1, 0.02, 0.06, at=(0, 0.81, 0.128), roughness=0.5)
    k.torus("ward_ring", glow, 0.135, 0.03, at=(0, 0.66, 0), seg_major=12, seg_minor=5, roughness=0.2, emissive=g,
            emissive_strength=2.6)
    k.box("ward_arm_l", wood_dark, 0.09, 0.2, 0.16, at=(-0.19, 0.62, 0), rot=("z", 22), bevel=0.03, roughness=0.8)
    k.box("ward_arm_r", wood_dark, 0.09, 0.2, 0.16, at=(0.19, 0.62, 0), rot=("z", -22), bevel=0.03, roughness=0.8)
    for i in range(8):
        a = TAU * i / 8
        k.prism("ward_skirt", leaf if i % 2 else "leaf_dark", leaf_outline(0.36, 0.13, 5), 0.02,
                at=(math.cos(a) * 0.07, 0.56, math.sin(a) * 0.07), rot=[("x", 150), ("y", math.degrees(a))], bevel=0.005,
                roughness=0.85)
    k.sphere("ward_base_stone", "stone", 0.2, at=(0, 0.12, 0), subdiv=0, scale=(1.25, 0.6, 1.1), roughness=0.95)
    add_halo(k, (0, 0.89, 0.12), radius=0.26, color=glow, alpha=0.14, strength=2.0)
    return k.merge("moba_ward")


def energy_orb(palette=None, color="blue", ring="gold", core_a="cream", core_b="teal"):
    """Pickup orb: glowing sphere with inner core and two orbiting rings (0.55 m, floating)."""
    k = Kit(palette)
    c = k.col(color)
    k.sphere("orb_glow", color, 0.2, at=(0, 0.27, 0), subdiv=1, roughness=0.12, emissive=c, emissive_strength=2.6)
    k.sphere("orb_core", core_b, 0.1, at=(0, 0.27, 0), subdiv=1, roughness=0.1, emissive=k.col(core_b), emissive_strength=3.0)
    k.sphere("orb_shine", core_a, 0.04, at=(-0.07, 0.36, 0.12), subdiv=0, roughness=0.1, emissive=k.col(core_a),
             emissive_strength=3.4)
    k.torus("orb_ring", ring, 0.29, 0.022, at=(0, 0.27, 0), rot=("x", 20), seg_major=16, seg_minor=5, metallic=0.85, roughness=0.3)
    k.torus("orb_ring", ring, 0.29, 0.022, at=(0, 0.27, 0), rot=[("x", -40), ("y", 50)], seg_major=16, seg_minor=5, metallic=0.85,
            roughness=0.3)
    add_halo(k, (0, 0.37, 0), radius=0.36, color=color, alpha=0.26, strength=2.2)
    return k.merge("energy_orb")


def med_pack_br(palette=None, shell="cream", cross="red", metal="steel", strap="olive"):
    """Field med pouch: rounded pack with red cross, strap buckles, glow strip and roll on top (0.4 m)."""
    k = Kit(palette)
    k.box("medpack_body", shell, 0.36, 0.26, 0.18, at=(0, 0, 0), bevel=0.05, roughness=0.6)
    k.box("medpack_flap", k.shade(k.col(shell), -0.06), 0.37, 0.09, 0.2, at=(0, 0.19, 0), bevel=0.04, roughness=0.6)
    k.box("medpack_cross", cross, 0.15, 0.055, 0.02, at=(0, 0.12, 0.092), bevel=0.012, roughness=0.45)
    k.box("medpack_cross", cross, 0.055, 0.17, 0.02, at=(0, 0.075, 0.092), bevel=0.012, roughness=0.45)
    for sx in (-1, 1):
        k.box("medpack_strap", strap, 0.035, 0.3, 0.2, at=(sx * 0.11, 0.0, 0), bevel=0.01, roughness=0.85)
        k.box("medpack_buckle", metal, 0.05, 0.04, 0.03, at=(sx * 0.11, 0.2, 0.105), bevel=0.01, metallic=0.75, roughness=0.4)
    k.rod("medpack_roll", shell, 0.055, 0.34, at=(0, 0.33, -0.02), axis="x", seg=8, roughness=0.85)
    k.box("medpack_tag", "teal", 0.07, 0.05, 0.025, at=(0.132, 0.08, 0.095), bevel=0.01, roughness=0.5)
    return k.merge("med_pack_br")


PROPS_MOBA = {
    "nexus_crystal": nexus_crystal, "moba_tower": moba_tower, "moba_inhibitor": moba_inhibitor, "moba_wall": moba_wall,
    "moba_bush": moba_bush, "moba_brush": moba_brush, "moba_lane_tile": moba_lane_tile, "moba_river_tile": moba_river_tile,
    "loot_crate_br": loot_crate_br, "airdrop_crate": airdrop_crate, "loot_spawn_pad": loot_spawn_pad, "pickaxe": pickaxe,
    "spawn_beacon": spawn_beacon, "buff_shrine": buff_shrine, "moba_ward": moba_ward, "energy_orb": energy_orb,
    "med_pack_br": med_pack_br,
}
