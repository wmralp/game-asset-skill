"""RPG / MMORPG / fantasy-adventure props: weapons, armour, loot, village and dungeon kit.

Original generic fantasy designs (no existing game characters or brands). Y up, metres,
pivot at the base centre, front = +Z unless noted.
"""
import math

from .props import Kit, add_flame, add_halo
from .mesh import quad, Mesh

TAU = 2 * math.pi


def _crystal(k, mat, color, r, h, at=(0, 0, 0), rot=None, seg=6, strength=2.2, **mkw):
    """Faceted crystal shard: pointed prism, glowing."""
    col = k.col(color)
    prof = [(0.0, 0.0), (r * 0.72, 0.0), (r, h * 0.3), (r * 0.82, h * 0.74), (0.0, h)]
    k.lathe(mat, color, prof, at=at, rot=rot, seg=seg, roughness=0.12, metallic=0.1,
            emissive=k.col(color), emissive_strength=strength, **mkw)


# ------------------------------------------------------------------ weapons ----

def rpg_sword(palette=None, steel="steel", gold="gold", grip="leather", gem="ember", name="rpg_sword"):
    """Leaf-bladed longsword standing on its pommel: fuller, swept guard, gem pommel (1.08 m)."""
    k = Kit(palette)
    blade = [(-0.055, 0.30), (0.055, 0.30), (0.05, 0.62), (0.064, 0.78), (0.042, 0.92), (0.0, 1.06),
             (-0.042, 0.92), (-0.064, 0.78), (-0.05, 0.62)]
    k.prism("sword_blade", steel, blade, 0.03, bevel=0.022, roughness=0.25, metallic=0.9)
    k.box("sword_fuller", k.shade(steel, -0.18), 0.016, 0.36, 0.036, at=(0, 0.34, 0), roughness=0.3, metallic=0.9)
    # guard: central block + two swept quillons + gold caps
    k.box("sword_guard", gold, 0.16, 0.065, 0.085, at=(0, 0.265, 0), bevel=0.022, roughness=0.3, metallic=0.9)
    for sx in (-1, 1):
        k.box("sword_guard", gold, 0.15, 0.05, 0.07, at=(sx * 0.14, 0.285, 0), rot=("z", sx * 18), bevel=0.02,
              roughness=0.3, metallic=0.9)
        k.sphere("sword_guard_tip", gold, 0.036, at=(sx * 0.215, 0.315, 0), subdiv=0, roughness=0.3, metallic=0.9)
    # grip with wrap rings
    k.cyl("sword_grip", grip, 0.029, 0.21, at=(0, 0.06, 0), seg=10, roughness=0.8)
    for y in (0.09, 0.14, 0.19, 0.24):
        k.torus("sword_wrap", k.shade(k.col(grip), -0.18), 0.03, 0.008, at=(0, y, 0), seg_major=10, seg_minor=4,
                roughness=0.85)
    # pommel + gem
    k.sphere("sword_pommel", gold, 0.052, at=(0, 0.055, 0), subdiv=1, roughness=0.3, metallic=0.9)
    k.sphere("sword_gem", gem, 0.028, at=(0, 0.055, 0.042), subdiv=0, roughness=0.1, emissive=k.col(gem),
             emissive_strength=2.6)
    return k.merge(name)


def rpg_axe(palette=None, steel="steel", wood="wood_dark", gold="gold", grip="leather", gem="ember"):
    """Bearded battle axe: crescent blade, back spike, wrapped haft and glowing rune (1.22 m)."""
    k = Kit(palette)
    k.cyl("axe_haft", wood, 0.034, 1.2, seg=9, roughness=0.7)
    for y in (0.18, 0.26, 0.34, 0.42, 0.5):
        k.torus("axe_wrap", grip, 0.036, 0.012, at=(0, y, 0), seg_major=9, seg_minor=4, roughness=0.85)
    k.sphere("axe_pommel", gold, 0.048, at=(0, 0.05, 0), subdiv=0, metallic=0.85, roughness=0.35)
    k.cyl("axe_collar", gold, 0.055, 0.25, at=(0, 0.82, 0), seg=10, bevel=0.015, metallic=0.85, roughness=0.35)
    # crescent blade (+X)
    blade = [(0.04, 0.80), (0.11, 0.76), (0.27, 0.70), (0.34, 0.80), (0.37, 0.94), (0.33, 1.08), (0.24, 1.12),
             (0.11, 1.07), (0.04, 1.04)]
    k.prism("axe_blade", steel, blade, 0.04, bevel=0.03, roughness=0.28, metallic=0.9)
    k.box("axe_rune", gem, 0.012, 0.1, 0.046, at=(0.17, 0.86, 0), rot=("z", -8), emissive=k.col(gem), emissive_strength=2.4)
    # back spike (-X)
    spike = [(-0.04, 0.86), (-0.15, 0.9), (-0.21, 0.96), (-0.12, 0.84), (-0.04, 0.82)]
    k.prism("axe_spike", steel, spike, 0.035, bevel=0.02, roughness=0.3, metallic=0.9)
    k.cyl("axe_cap", gold, 0.04, 0.07, at=(0, 1.15, 0), seg=8, bevel=0.015, metallic=0.85, roughness=0.35)
    return k.merge("rpg_axe")


def rpg_staff(palette=None, wood="wood_dark", gold="gold", arcane="arcane", leaf="leaf"):
    """Mage staff: gnarled shaft, leaf shoots, gold claw ring cradling a floating arcane crystal (1.85 m)."""
    k = Kit(palette)
    k.tube("staff_shaft", wood, [(0, 0.0, 0), (0.02, 0.35, 0), (-0.015, 0.7, 0.01), (0.015, 1.05, 0), (0.0, 1.36, 0)],
           r=0.03, seg=7, smooth=4, roughness=0.75)
    k.tube("staff_root", wood, [(0, 0.1, 0), (0.06, 0.04, 0.02), (0.1, 0.0, 0.03)], r=0.018, seg=6, smooth=3)
    k.tube("staff_root", wood, [(0, 0.12, 0), (-0.07, 0.05, -0.02), (-0.11, 0.0, -0.02)], r=0.018, seg=6, smooth=3)
    for y, a in ((0.62, 0.4), (0.95, 2.6), (0.8, 4.4)):
        k.sphere("staff_leaf", leaf, 0.07, at=(math.cos(a) * 0.075, y, math.sin(a) * 0.075), subdiv=0,
                 scale=(1.3, 0.35, 0.7), rot=("y", -math.degrees(a)))
    # claw ring
    k.torus("staff_ring", gold, 0.125, 0.028, at=(0, 1.56, 0), rot=("x", 90), seg_major=16, seg_minor=6, metallic=0.85,
            roughness=0.3)
    for a in (0, 90, 180, 270):
        x, y = math.cos(math.radians(a)) * 0.1, math.sin(math.radians(a)) * 0.1 + 1.56
        k.cone("staff_claw", gold, 0.03, 0.1, at=(x, y, 0), rot=("z", -a - 90), seg=5, metallic=0.85, roughness=0.3)
    k.tube("staff_claw_top", gold, [(-0.12, 1.62, 0), (-0.08, 1.72, 0), (0, 1.76, 0), (0.08, 1.72, 0), (0.12, 1.62, 0)],
           r=0.024, seg=6, smooth=4, metallic=0.85, roughness=0.3)
    # floating crystal
    _crystal(k, "staff_crystal", arcane, 0.075, 0.21, at=(0, 1.455, 0), seg=6, strength=3.2)
    add_halo(k, (0, 1.56, 0), radius=0.27, color=arcane, alpha=0.2, strength=2.4)
    return k.merge("rpg_staff")


def rpg_bow(palette=None, wood="wood", grip="leather", gold="gold", string="cream"):
    """Recurve longbow: laminated limbs, wrapped grip, gold nocks and taut string (1.35 m)."""
    k = Kit(palette)
    pts = [(0.05, 0.0, 0), (0.15, 0.12, 0), (0.26, 0.34, 0), (0.3, 0.52, 0), (0.31, 0.66, 0), (0.3, 0.8, 0),
           (0.26, 0.98, 0), (0.15, 1.2, 0), (0.05, 1.32, 0)]
    k.tube("bow_limb", wood, pts, r=0.028, seg=7, smooth=4, roughness=0.65)
    k.rod("bow_grip", grip, 0.038, 0.24, at=(0.312, 0.66, 0), axis="y", seg=8, roughness=0.85)
    for y in (0.56, 0.66, 0.76):
        k.torus("bow_grip_ring", k.shade(k.col(grip), -0.2), 0.04, 0.008, at=(0.311, y, 0), seg_major=9, seg_minor=4)
    for y in (0.02, 1.3):
        k.sphere("bow_nock", gold, 0.032, at=(0.05, y, 0), subdiv=0, metallic=0.85, roughness=0.35)
    k.tube("bow_string", string, [(0.05, 0.02, 0), (0.05, 1.3, 0)], r=0.008, seg=5, roughness=0.8)
    return k.merge("rpg_bow")


def rpg_shield(palette=None, steel="steel", wood="wood", color="red", gold="gold", team="blue"):
    """Heater shield (team colour can be 'red' or 'blue'): iron rim, heraldic cross and steel boss (1.0 m)."""
    k = Kit(palette)
    rim = [(-0.35, 0.98), (0.35, 0.98), (0.375, 0.8), (0.355, 0.62), (0.28, 0.4), (0.14, 0.17), (0.0, 0.02),
           (-0.14, 0.17), (-0.28, 0.4), (-0.355, 0.62), (-0.375, 0.8)]
    k.prism("shield_rim", steel, rim, 0.12, bevel=0.035, roughness=0.35, metallic=0.8)
    face = [(x * 0.85, 0.5 + (y - 0.5) * 0.86) for x, y in rim]
    k.prism("shield_face", color, face, 0.105, bevel=0.03, roughness=0.45, metallic=0.25)
    k.box("shield_stripe_v", gold, 0.1, 0.7, 0.02, at=(0, 0.16, 0.053), bevel=0.006, roughness=0.35, metallic=0.8)
    k.box("shield_stripe_h", gold, 0.5, 0.085, 0.02, at=(0, 0.645, 0.053), bevel=0.006, roughness=0.35, metallic=0.8)
    k.sphere("shield_boss", steel, 0.08, at=(0, 0.69, 0.05), subdiv=1, scale=(1.0, 1.0, 0.55), roughness=0.3, metallic=0.9)
    for sx in (-1, 1):
        for y, z in ((0.88, 0.055), (0.62, 0.055)):
            k.sphere("shield_rivet", gold, 0.018, at=(sx * 0.26, y, z), subdiv=0, metallic=0.85, roughness=0.35)
        k.box("shield_strap", "leather", 0.05, 0.34, 0.03, at=(sx * 0.12, 0.35, -0.07), bevel=0.01)
    return k.merge("rpg_shield")


def rpg_helmet(palette=None, steel="steel", gold="gold", plume="red", dark="dark"):
    """Knight's close helm: domed skull, riveted brow band, visor grille, crest plume and glowing eye slit (0.5 m)."""
    k = Kit(palette)
    prof = [(0.0, 0.0), (0.195, 0.0), (0.205, 0.07), (0.2, 0.2), (0.165, 0.31), (0.1, 0.39), (0.0, 0.43)]
    k.lathe("helm_skull", steel, prof, seg=14, roughness=0.3, metallic=0.85)
    k.torus("helm_brow", gold, 0.207, 0.026, at=(0, 0.21, 0), seg_major=14, seg_minor=5, metallic=0.85, roughness=0.35)
    # visor plate on the front with glowing eye slit
    k.box("helm_visor", k.shade(k.col(steel), -0.08), 0.27, 0.15, 0.07, at=(0, 0.1, 0.17), bevel=0.03, roughness=0.35,
          metallic=0.85)
    k.box("helm_eye_glow", "glow", 0.2, 0.024, 0.02, at=(0, 0.185, 0.232), emissive=k.col("glow"), emissive_strength=2.6)
    for i in range(4):
        k.box("helm_slit", dark, 0.022, 0.075, 0.02, at=(-0.066 + i * 0.044, 0.115, 0.232), roughness=0.7)
    k.box("helm_breath", gold, 0.04, 0.09, 0.03, at=(0, 0.105, 0.24), bevel=0.012, metallic=0.85, roughness=0.35)
    # cheek hinges
    for sx in (-1, 1):
        k.cyl("helm_hinge", gold, 0.04, 0.03, at=(sx * 0.2, 0.2, 0.02), rot=("z", sx * 90), seg=8, metallic=0.85,
              roughness=0.35)
        k.sphere("helm_rivet", gold, 0.017, at=(sx * 0.185, 0.21, 0.085), subdiv=0, metallic=0.85, roughness=0.35)
    # crest: arched plume along the top (XZ mid-plane)
    crest = [(0, 0.41, 0.13), (0, 0.47, 0.05), (0, 0.485, -0.04), (0, 0.44, -0.13), (0, 0.35, -0.19)]
    k.tube("helm_crest", plume, crest, r=0.038, seg=7, smooth=4, roughness=0.85)
    k.sphere("helm_crest_tip", plume, 0.05, at=(0, 0.33, -0.2), subdiv=0, roughness=0.85)
    # neck guard
    k.torus("helm_rim", k.shade(k.col(steel), -0.1), 0.2, 0.03, at=(0, 0.02, 0), seg_major=14, seg_minor=5, metallic=0.85,
            roughness=0.35)
    return k.merge("rpg_helmet")


# ------------------------------------------------------------- consumables ----

def potion(palette=None, color="red", glass="glass", cork="wax", size=1.0, name="potion", label="gold"):
    """Glowing round flask with cork and banded label ('red' = health, 'blue' = mana, 'green' = stamina)."""
    k = Kit(palette)
    s = size
    prof = [(0.0, 0.0), (0.07, 0.0), (0.095, 0.035), (0.1, 0.12), (0.085, 0.19), (0.05, 0.235), (0.042, 0.27),
            (0.046, 0.3), (0.058, 0.305), (0.058, 0.325), (0.0, 0.325)]
    k.lathe("potion_glass", glass, [(r * s, y * s) for r, y in prof], seg=12, roughness=0.06, metallic=0.0,
            alpha=0.32)
    liquid = [(0.0, 0.012), (0.068, 0.012), (0.09, 0.04), (0.092, 0.115), (0.078, 0.175), (0.0, 0.175)]
    k.lathe("potion_liquid", color, [(r * s, y * s) for r, y in liquid], seg=12, roughness=0.15,
            emissive=k.col(color), emissive_strength=2.6)
    k.cyl("potion_cork", cork, 0.036 * s, 0.06 * s, at=(0, 0.318 * s, 0), seg=8, bevel=0.008 * s, roughness=0.9)
    k.torus("potion_band", label, 0.098 * s, 0.012 * s, at=(0, 0.1 * s, 0), seg_major=12, seg_minor=5, metallic=0.7,
            roughness=0.4)
    k.box("potion_tag", "parchment", 0.09 * s, 0.11 * s, 0.012 * s, at=(0, 0.075 * s, 0.098 * s), bevel=0.01 * s,
          roughness=0.85)
    return k.merge(name)


def rpg_key(palette=None, gold="gold", gem="glow"):
    """Ornate dungeon key: ringed bow with gem, notched bit (0.32 m)."""
    k = Kit(palette)
    k.torus("key_bow", gold, 0.085, 0.026, at=(0, 0.23, 0), rot=("x", 90), seg_major=14, seg_minor=6, metallic=0.9,
            roughness=0.3)
    k.sphere("key_gem", gem, 0.035, at=(0, 0.23, 0), subdiv=0, emissive=k.col(gem), emissive_strength=2.6)
    k.rod("key_shaft", gold, 0.022, 0.27, at=(0, 0.135, 0), axis="y", seg=8, metallic=0.9, roughness=0.3)
    k.torus("key_collar", gold, 0.036, 0.014, at=(0, 0.155, 0), seg_major=10, seg_minor=5, metallic=0.9, roughness=0.3)
    k.box("key_bit", gold, 0.1, 0.05, 0.028, at=(0.055, 0.035, 0), bevel=0.01, metallic=0.9, roughness=0.3)
    k.box("key_tooth", gold, 0.03, 0.06, 0.028, at=(0.1, 0.0, 0), bevel=0.008, metallic=0.9, roughness=0.3)
    return k.merge("rpg_key")


def crystal_cluster(palette=None, color="arcane", rock="stone_dark", accent="ice"):
    """Arcane crystal formation: rock base with one tall shard and six smaller leaning crystals (1.15 m)."""
    k = Kit(palette)
    k.sphere("cluster_rock", rock, 0.36, at=(0, 0.13, 0), subdiv=1, scale=(1.1, 0.36, 1.0), roughness=0.95)
    k.sphere("cluster_rock", k.shade(k.col(rock), -0.1), 0.2, at=(0.25, 0.12, 0.12), subdiv=0, scale=(1.0, 0.6, 1.0),
             roughness=0.95)
    _crystal(k, "crystal", color, 0.11, 0.82, at=(0, 0.1, 0), rot=("y", 15), seg=6, strength=2.6)
    _crystal(k, "crystal", color, 0.075, 0.52, at=(0.19, 0.12, 0.08), rot=[("z", -28), ("y", 20)], seg=6, strength=2.3)
    _crystal(k, "crystal", accent, 0.07, 0.46, at=(-0.2, 0.12, 0.06), rot=[("z", 30), ("y", -15)], seg=6, strength=2.3)
    _crystal(k, "crystal", color, 0.06, 0.38, at=(-0.06, 0.12, -0.2), rot=[("x", 26), ("y", 30)], seg=6, strength=2.1)
    _crystal(k, "crystal", accent, 0.055, 0.32, at=(0.13, 0.1, -0.18), rot=[("x", -24), ("y", -40)], seg=6, strength=2.1)
    _crystal(k, "crystal", color, 0.05, 0.24, at=(-0.24, 0.1, -0.08), rot=[("z", 42), ("y", 60)], seg=6, strength=2.0)
    _crystal(k, "crystal", accent, 0.045, 0.2, at=(0.03, 0.12, 0.25), rot=[("x", 40), ("y", 10)], seg=6, strength=2.0)
    add_halo(k, (0, 0.42, 0), radius=0.4, color=color, alpha=0.18, strength=2.0)
    return k.merge("crystal_cluster")


def rpg_torch(palette=None, wood="wood_dark", iron="iron", ember="ember"):
    """Standing brazier torch: tripod foot, iron pole, flared basket with coals and a three-lobe flame (2.05 m)."""
    k = Kit(palette)
    for a in (30, 150, 270):
        k.box("torch_foot", iron, 0.05, 0.05, 0.34, at=(math.cos(math.radians(a)) * 0.11, 0.0, math.sin(math.radians(a)) * 0.11),
              rot=("y", -a), bevel=0.015, metallic=0.6, roughness=0.5)
    k.cyl("torch_base", iron, 0.09, 0.12, at=(0, 0.03, 0), seg=8, bevel=0.02, metallic=0.6, roughness=0.5)
    k.cyl("torch_pole", wood, 0.038, 1.25, at=(0, 0.12, 0), seg=8, roughness=0.75)
    for y in (0.55, 0.62, 0.69, 0.76):
        k.torus("torch_wrap", "leather", 0.042, 0.014, at=(0, y, 0), seg_major=9, seg_minor=4, roughness=0.85)
    k.lathe("torch_basket", iron, [(0.0, 0.0), (0.055, 0.0), (0.13, 0.1), (0.175, 0.24), (0.165, 0.26), (0.19, 0.27),
                                   (0.19, 0.3), (0.13, 0.2), (0.06, 0.16), (0.0, 0.16)], at=(0, 1.3, 0), seg=10,
            metallic=0.55, roughness=0.5)
    for sx, sz, r in ((0.0, 0.0, 0.1), (0.07, 0.04, 0.07), (-0.06, 0.05, 0.06), (-0.02, -0.07, 0.065)):
        k.sphere("torch_coal", ember, r, at=(sx, 1.58, sz), subdiv=0, scale=(1.0, 0.6, 1.0),
                 emissive=k.col(ember), emissive_strength=2.4)
    add_flame(k, (0, 1.62, 0), height=0.46, width=0.17, strength=2.8)
    add_halo(k, (0, 1.82, 0), radius=0.36, color="glow", alpha=0.2, strength=1.8)
    return k.merge("rpg_torch")


def spell_book(palette=None, cover="purple", pages="parchment", gold="gold", gem="arcane"):
    """Floating grimoire, slightly open: embossed cover, glowing rune, crystal clasp and ribbon (0.62 m)."""
    k = Kit(palette)
    # back cover, page block, front cover tilted open
    k.box("book_back", k.shade(k.col(cover), -0.08), 0.46, 0.58, 0.035, at=(0, 0.0, -0.075), bevel=0.014, roughness=0.65)
    k.box("book_pages", pages, 0.42, 0.54, 0.075, at=(0, 0.02, -0.02), bevel=0.012, roughness=0.9)
    for i in range(4):
        k.box("book_page_line", k.shade(k.col(pages), -0.12), 0.425, 0.008, 0.078, at=(0, 0.09 + i * 0.11, -0.02))
    k.box("book_front", cover, 0.46, 0.58, 0.04, at=(0, 0.0, 0.065), rot=("x", -9), bevel=0.014, roughness=0.65)
    k.box("book_spine", k.shade(k.col(cover), -0.15), 0.05, 0.59, 0.17, at=(-0.215, 0.0, 0.0), rot=("x", -4),
          bevel=0.02, roughness=0.65)
    # gold corners and rune emblem on the front cover (tilted with it)
    for sx in (-1, 1):
        for y in (0.03, 0.5):
            k.box("book_corner", gold, 0.075, 0.075, 0.05, at=(sx * 0.195, y, 0.075), bevel=0.016, rot=("x", -9),
                  metallic=0.85, roughness=0.35)
    k.box("book_rune_frame", gold, 0.2, 0.2, 0.03, at=(0, 0.29, 0.105), rot=[("x", -9), ("z", 45)], bevel=0.02,
          metallic=0.85, roughness=0.35)
    k.box("book_rune", gem, 0.13, 0.13, 0.03, at=(0, 0.29, 0.118), rot=[("x", -9), ("z", 45)], roughness=0.12,
          emissive=k.col(gem), emissive_strength=3.0)
    k.sphere("book_clasp", gold, 0.04, at=(0.23, 0.29, 0.075), subdiv=0, metallic=0.85, roughness=0.35)
    k.tube("book_ribbon", "red", [(0.05, 0.045, 0.03), (0.09, 0.03, 0.09), (0.03, 0.025, 0.13), (0.095, 0.035, 0.17)],
           r=0.018, seg=4, smooth=3, roughness=0.85)
    add_halo(k, (0, 0.33, 0.09), radius=0.3, color=gem, alpha=0.16, strength=2.0)
    return k.merge("spell_book")


# ---------------------------------------------------------- village / world ----

def quest_board(palette=None, wood="wood", board="parchment", roof="wood_dark", wax="red", gold="gold"):
    """Village notice board under a tiny shingled roof with pinned parchment quests and wax seals (1.9 x 2.35 m)."""
    k = Kit(palette)
    for sx in (-0.82, 0.82):
        k.box("board_post", wood, 0.11, 2.0, 0.11, at=(sx, 0, 0), bevel=0.02, roughness=0.8)
        k.box("board_post_foot", "stone", 0.24, 0.12, 0.24, at=(sx, 0, 0), bevel=0.03, roughness=0.9)
    for i in range(3):
        k.box("board_plank", k.shade(k.col(wood), 0.08 - 0.07 * i), 1.62, 0.34, 0.07, at=(0, 0.82 + i * 0.355, 0),
              bevel=0.015, roughness=0.82)
    k.box("board_frame_top", roof, 1.8, 0.1, 0.13, at=(0, 1.86, 0), bevel=0.02)
    k.box("board_frame_bottom", roof, 1.8, 0.1, 0.13, at=(0, 0.72, 0), bevel=0.02)
    for sx in (-1, 1):
        k.box("board_frame_side", roof, 0.1, 1.24, 0.13, at=(sx * 0.84, 0.72, 0), bevel=0.02)
    # little roof ridge along X
    for s in (-1, 1):
        k.box("board_roof", roof, 2.1, 0.055, 0.42, at=(0, 2.1, s * 0.16), rot=("x", s * 32), bevel=0.02, roughness=0.8)
    k.box("board_ridge", k.shade(k.col(roof), -0.12), 2.14, 0.06, 0.12, at=(0, 2.2, 0), bevel=0.02)
    # pinned notes (slightly rotated, with text lines and pins)
    notes = ((-0.5, 1.42, 0.3, 0.36, 6, 0), (0.05, 1.45, 0.26, 0.3, -4, 1), (0.52, 1.38, 0.28, 0.34, 5, 2),
             (-0.42, 0.98, 0.3, 0.26, -5, 3), (0.12, 0.96, 0.26, 0.24, 3, 0), (0.58, 0.97, 0.24, 0.28, -7, 1))
    for x, y, w, h, rz, kind in notes:
        col = k.shade(k.col(board), -0.05 * kind)
        k.box("note", board, w, h, 0.012, at=(x, y - h / 2, 0.043), rot=("z", rz), roughness=0.9)
        for t in range(3):
            k.box("note_line", k.shade(col, 0.45), w * 0.62, 0.014, 0.006, at=(x - w * 0.04, y - 0.065 - t * 0.06, 0.05),
                  rot=("z", rz), roughness=0.9)
        k.sphere("note_pin", gold, 0.02, at=(x, y - 0.025, 0.058), subdiv=0, metallic=0.7, roughness=0.35)
        if kind == 1:
            k.cyl("note_seal", wax, 0.03, 0.014, at=(x + w * 0.26, y - h + 0.045, 0.043), rot=("x", 90), seg=8, roughness=0.5)
    return k.merge("quest_board")


def anvil(palette=None, iron="iron", steel="steel", wood="bark", ember="ember", gold="gold"):
    """Blacksmith's anvil on an oak stump with a glowing hot blade blank and a resting hammer (0.95 x 0.85 m)."""
    k = Kit(palette)
    prof = [(0, 0), (0.3, 0), (0.29, 0.1), (0.27, 0.3), (0.28, 0.34), (0, 0.34)]
    k.lathe("stump", wood, prof, seg=11, roughness=0.95)
    k.torus("stump_band", iron, 0.285, 0.018, at=(0, 0.2, 0), seg_major=11, seg_minor=4, metallic=0.6, roughness=0.5)
    # anvil side profile in XY, extruded along Z
    body = [(-0.26, 0.0), (0.2, 0.0), (0.2, 0.05), (0.08, 0.08), (0.07, 0.15), (0.2, 0.17), (0.2, 0.25), (0.44, 0.31),
            (0.2, 0.34), (-0.24, 0.34), (-0.33, 0.3), (-0.24, 0.26), (-0.07, 0.24), (-0.09, 0.15), (-0.22, 0.08),
            (-0.26, 0.05)]
    k.prism("anvil_body", iron, body, 0.17, at=(0, 0.34, 0), bevel=0.022, roughness=0.5, metallic=0.75)
    k.box("anvil_face", steel, 0.42, 0.022, 0.15, at=(-0.02, 0.68, 0), bevel=0.008, roughness=0.35, metallic=0.9)
    k.box("anvil_hardy", "dark", 0.045, 0.004, 0.045, at=(-0.17, 0.702, 0), roughness=0.6)
    # glowing blade blank
    k.box("anvil_blank", ember, 0.5, 0.018, 0.06, at=(0.02, 0.704, 0.0), rot=("y", 8), bevel=0.006, roughness=0.35,
          emissive=k.col(ember), emissive_strength=2.8)
    # hammer resting on the stump side
    k.rod("hammer_handle", "wood", 0.02, 0.36, at=(0.24, 0.4, 0.24), axis="y", rot=[("x", 38), ("z", -18)], seg=7)
    k.box("hammer_head", iron, 0.13, 0.06, 0.06, at=(0.33, 0.51, 0.33), rot=[("x", 38), ("z", -18)], bevel=0.015, center=True,
          roughness=0.5, metallic=0.7)
    return k.merge("anvil")


def market_stall(palette=None, wood="wood", awning_a="red", awning_b="cream", counter="wood_dark", bread="gold",
                 produce=("orange", "red", "green"), cloth="blue"):
    """Medieval market stall: striped awning, wooden counter, shelf of bread, potions, fruit crates and a lantern (3.1 x 2.5 x 1.9 m)."""
    k = Kit(palette)
    w, d = 2.8, 1.2
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("stall_post", wood, 0.09, 2.05 if sz < 0 else 1.75, 0.09, at=(sx * (w / 2 - 0.06), 0, sz * (d / 2 - 0.06)),
                  bevel=0.018, roughness=0.8)
    # counter
    k.box("stall_counter", counter, w, 0.82, 0.1, at=(0, 0, d / 2 - 0.02), bevel=0.025, roughness=0.8)
    for i in range(5):
        k.box("stall_slat", k.shade(k.col(counter), 0.1 - 0.05 * (i % 2)), w - 0.12, 0.13, 0.03, at=(0, 0.1 + i * 0.155, d / 2 + 0.035),
              bevel=0.012)
    k.box("stall_top", wood, w + 0.1, 0.08, d + 0.35, at=(0, 0.82, 0.12), bevel=0.025, roughness=0.75)
    for sx in (-1, 1):
        k.box("stall_side", counter, 0.08, 0.82, d, at=(sx * (w / 2 - 0.05), 0, 0), bevel=0.02, roughness=0.8)
    k.box("stall_back", k.shade(k.col(counter), -0.1), w, 1.5, 0.06, at=(0, 0, -d / 2 + 0.04), roughness=0.85)
    for y in (0.52, 1.0, 1.42):
        k.box("stall_shelf", wood, w - 0.2, 0.055, 0.3, at=(0, y, -d / 2 + 0.22), bevel=0.015)
    # striped awning sloping from back (high) to front (low), with scalloped valance
    strips = 7
    sw = (w + 0.3) / strips
    for i in range(strips):
        x = -w / 2 - 0.15 + sw * (i + 0.5)
        k.box("awning", awning_a if i % 2 == 0 else awning_b, sw, 0.045, 1.72, at=(x, 1.96, 0.12), rot=("x", 17),
              bevel=0.012, roughness=0.9)
        k.box("awning_valance", awning_a if i % 2 == 0 else awning_b, sw, 0.16, 0.04, at=(x, 1.63, 0.94), bevel=0.02,
              roughness=0.9)
    k.cyl("awning_front_bar", wood, 0.035, w + 0.2, at=(-w / 2 - 0.1, 1.72, d / 2 + 0.16), rot=("z", -90), seg=7)
    k.cyl("awning_back_bar", wood, 0.035, w + 0.2, at=(-w / 2 - 0.1, 2.1, -d / 2 - 0.1), rot=("z", -90), seg=7)
    # goods on the counter
    for i, (dx, kind) in enumerate(((-1.0, "bread"), (-0.62, "bread"), (-0.2, "crate"), (0.35, "crate"), (0.95, "potions"))):
        if kind == "bread":
            for j in range(3):
                k.sphere("bread", bread, 0.085, at=(dx + (j - 1) * 0.05, 0.93 + 0.06 * j, 0.18 + j * 0.11), subdiv=0,
                         scale=(1.25, 0.72, 0.8), roughness=0.85)
        elif kind == "crate":
            col = produce[(i + 1) % 3]
            k.box("produce_crate", wood, 0.44, 0.17, 0.36, at=(dx, 0.9, 0.2), bevel=0.02, roughness=0.85)
            k.box("produce_crate_trim", k.shade(k.col(wood), -0.15), 0.46, 0.035, 0.38, at=(dx, 1.03, 0.2), bevel=0.012)
            for a in range(5):
                k.sphere("produce", col if a % 2 else produce[(i + 2) % 3], 0.062, subdiv=0,
                         at=(dx - 0.14 + (a % 3) * 0.14, 1.085 + 0.03 * (a // 3), 0.15 + (a // 3) * 0.13), roughness=0.6)
        else:
            for j in range(3):
                k.lathe("stall_potion", ("red", "blue", "green")[j],
                        [(0, 0), (0.05, 0), (0.065, 0.03), (0.065, 0.1), (0.03, 0.16), (0.028, 0.2), (0, 0.2)],
                        at=(dx - 0.14 + j * 0.15, 0.9, 0.12 + 0.06 * (j % 2)), seg=8, roughness=0.15,
                        emissive=k.col(("red", "blue", "green")[j]), emissive_strength=2.0)
    # shelf goods: sacks, jugs, cloth bolts
    for i in range(3):
        x = -0.9 + i * 0.9
        k.sphere("sack", "canvas" if i != 1 else "cream", 0.16, at=(x, 1.07, -d / 2 + 0.24), subdiv=1, scale=(1.0, 1.1, 0.8),
                 roughness=0.95)
        k.cyl("sack_tie", "rope", 0.06, 0.06, at=(x, 1.23, -d / 2 + 0.24), seg=6, roughness=0.9)
    for i in range(4):
        k.cyl("shelf_jug", ("terracotta", "teal", "purple", "gold")[i], 0.07, 0.24, at=(-1.05 + i * 0.24, 1.48, -d / 2 + 0.24),
              seg=8, bevel=0.025, roughness=0.4)
    for i in range(3):
        k.box("cloth_bolt", (cloth, awning_a, produce[2])[i], 0.28, 0.14, 0.3, at=(0.45 + i * 0.34, 1.055, -d / 2 + 0.25), bevel=0.05,
              roughness=0.9)
    # hanging lantern
    k.cyl("stall_lantern_chain", "iron", 0.01, 0.2, at=(-w / 2 + 0.3, 1.48, d / 2 - 0.02), seg=5)
    k.sphere("stall_lantern", "glow", 0.075, at=(-w / 2 + 0.3, 1.48, d / 2 - 0.02), subdiv=1, emissive=k.col("glow"),
             emissive_strength=3.0)
    return k.merge("market_stall")


def castle_tower(palette=None, stone="stone", stone_dark="stone_dark", roof="terracotta", wood="wood_dark", flag="red",
                 gold="gold", glow="glow"):
    """Round stone watchtower: flared base, arrow-slit windows, crenellated parapet, conical roof and pennant (8.2 m)."""
    k = Kit(palette)
    prof = [(0.0, 0.0), (1.85, 0.0), (1.85, 0.55), (1.62, 1.0), (1.55, 2.6), (1.58, 4.4), (1.52, 5.3), (1.76, 5.3),
            (1.76, 5.42), (1.45, 5.42), (1.45, 5.62), (0.0, 5.62)]
    k.lathe("tower_wall", stone, prof, seg=16, roughness=0.93)
    for y, r in ((1.0, 1.63), (2.75, 1.575), (4.45, 1.575)):
        k.torus("tower_band", stone_dark, r, 0.055, at=(0, y, 0), seg_major=16, seg_minor=5, roughness=0.93)
    # merlons around the parapet
    for i in range(10):
        a = TAU * i / 10
        k.box("tower_merlon", k.shade(k.col(stone), -0.04 * (i % 2)), 0.52, 0.5, 0.34,
              at=(math.cos(a) * 1.55, 5.62, math.sin(a) * 1.55), rot=("y", -math.degrees(a) + 90), bevel=0.035,
              roughness=0.93)
    # conical roof + finial
    k.cone("tower_roof", roof, 1.68, 1.75, at=(0, 5.42, 0), seg=16, roughness=0.85)
    k.torus("tower_eave", k.shade(k.col(roof), -0.15), 1.66, 0.07, at=(0, 5.5, 0), seg_major=16, seg_minor=5, roughness=0.85)
    k.cyl("tower_finial", gold, 0.035, 0.9, at=(0, 7.06, 0), seg=6, metallic=0.8, roughness=0.4)
    k.sphere("tower_finial_ball", gold, 0.11, at=(0, 7.12, 0), subdiv=1, metallic=0.8, roughness=0.4)
    k.prism("tower_flag", flag, [(0, 0), (0.8, 0.12), (0, 0.34)], 0.025, at=(0.02, 7.62, 0), roughness=0.9,
            double_sided=True)
    # door (rounded arch) facing +Z
    k.prism("tower_door_frame", stone_dark, [(-0.62, 0), (0.62, 0), (0.62, 1.15), (0.45, 1.42), (0, 1.52), (-0.45, 1.42), (-0.62, 1.15)],
            0.22, at=(0, 0.0, 1.86), bevel=0.04, roughness=0.9)
    k.prism("tower_door", wood, [(-0.48, 0), (0.48, 0), (0.48, 1.1), (0.32, 1.32), (0, 1.38), (-0.32, 1.32), (-0.48, 1.1)],
            0.2, at=(0, 0.0, 1.96), bevel=0.03, roughness=0.75)
    k.torus("tower_door_ring", gold, 0.07, 0.02, at=(0.2, 0.62, 2.06), rot=("x", 90), seg_major=10, seg_minor=4, metallic=0.8)
    # glowing arrow slits on the front and sides
    for y, ang in ((2.0, 0), (3.3, 0), (4.55, 0), (2.6, 90), (3.9, -90), (3.4, 180)):
        r = 1.585 if ang in (0, 90, -90, 180) else 1.58
        x, z = math.sin(math.radians(ang)) * r, math.cos(math.radians(ang)) * r
        k.box("tower_slit_frame", stone_dark, 0.3, 0.72, 0.12, at=(x, y, z), rot=("y", ang), bevel=0.03, roughness=0.9)
        k.box("tower_slit", glow, 0.13, 0.56, 0.1, at=(x * 1.02, y + 0.06, z * 1.02), rot=("y", ang), roughness=0.3,
              emissive=k.col(glow), emissive_strength=2.4)
    # ivy
    for a, y in ((0.5, 1.3), (0.75, 1.8), (0.35, 2.2), (1.0, 1.5)):
        k.sphere("tower_ivy", "moss", 0.24, at=(math.sin(a) * 1.58, y, math.cos(a) * 1.58), subdiv=0, scale=(1.2, 1.0, 0.45),
                 rot=("y", math.degrees(a)))
    return k.merge("castle_tower")


def castle_wall(palette=None, stone="stone", stone_dark="stone_dark", wood="wood_dark", flag="blue", gold="gold", glow="glow"):
    """Curtain wall segment: coursed stone, crenellated walkway, arrow slits, torch, banner and ivy (4.0 x 3.6 x 1.05 m)."""
    k = Kit(palette)
    L, H = 4.0, 2.9
    k.box("wall_base", k.shade(k.col(stone), -0.08), L + 0.12, 0.42, 1.12, at=(0, 0, 0), bevel=0.05, roughness=0.94)
    k.box("wall_body", stone, L, H, 0.86, at=(0, 0.42, 0), bevel=0.035, roughness=0.93)
    for i in range(4):
        k.box("wall_course", k.shade(k.col(stone), (-0.05, 0.04)[i % 2]), L + 0.03, 0.1, 0.9, at=(0, 0.8 + i * 0.56, 0),
              bevel=0.02, roughness=0.93)
    k.box("wall_walkway", stone_dark, L + 0.16, 0.16, 1.06, at=(0, H + 0.42, 0), bevel=0.035, roughness=0.93)
    for i in range(5):
        x = -L / 2 + 0.42 + i * ((L - 0.84) / 4)
        k.box("wall_merlon", k.shade(k.col(stone), (-0.03, 0.05)[i % 2]), 0.52, 0.52, 0.92, at=(x, H + 0.58, 0), bevel=0.045,
              roughness=0.93)
        k.box("wall_merlon_cap", stone_dark, 0.57, 0.07, 0.97, at=(x, H + 1.1, 0), bevel=0.02, roughness=0.93)
    # arrow slits + window frames on the front
    for x, y in ((-1.1, 1.75), (0.0, 1.75), (1.1, 1.75)):
        k.box("wall_slit_frame", stone_dark, 0.34, 0.86, 0.1, at=(x, y, 0.43), bevel=0.03, roughness=0.92)
        k.box("wall_slit", "dark", 0.15, 0.68, 0.08, at=(x, y + 0.06, 0.45), roughness=0.85)
    # banner
    k.cyl("wall_banner_rod", wood, 0.035, 0.95, at=(-0.42, 2.62, 0.52), rot=("z", -90), seg=7)
    k.prism("wall_banner", flag, [(0, 0), (0.6, 0), (0.6, -1.15), (0.3, -0.92), (0, -1.15)], 0.03, at=(-0.3, 2.6, 0.52),
            bevel=0.01, roughness=0.9, double_sided=True)
    k.box("wall_banner_stripe", gold, 0.62, 0.08, 0.036, at=(-0.3, 2.15, 0.52), roughness=0.6)
    k.sphere("wall_banner_emblem", gold, 0.11, at=(0.0, 1.92, 0.545), subdiv=0, scale=(1.0, 1.0, 0.25), roughness=0.5)
    # wall torch (right side)
    k.box("wall_torch_bracket", "iron", 0.07, 0.07, 0.32, at=(1.35, 1.9, 0.52), bevel=0.02, metallic=0.6, roughness=0.5)
    k.cyl("wall_torch_cup", "iron", 0.06, 0.2, at=(1.35, 1.86, 0.66), seg=8, bevel=0.01, metallic=0.6, roughness=0.5)
    add_flame(k, (1.35, 2.04, 0.66), height=0.34, width=0.11, strength=2.8, seg=6)
    add_halo(k, (1.35, 2.18, 0.66), radius=0.3, color="glow", alpha=0.18, strength=1.8)
    # ivy patches
    for x, y, r in ((-1.7, 0.5, 0.3), (-1.45, 1.0, 0.24), (-1.72, 1.5, 0.2), (1.78, 0.8, 0.26), (1.6, 1.3, 0.2)):
        k.sphere("wall_ivy", "moss", r, at=(x, y, 0.44), subdiv=0, scale=(1.15, 1.0, 0.3), roughness=0.95)
    return k.merge("castle_wall")


def dungeon_gate(palette=None, stone="stone", stone_dark="stone_dark", iron="iron", steel="steel", ember="ember", rune="arcane"):
    """Dungeon portcullis: stone pillars, voussoir arch, glowing keystone rune, iron bars with spikes and two torches (3.2 x 3.6 x 0.9 m)."""
    k = Kit(palette)
    for sx in (-1, 1):
        k.box("gate_pillar_base", stone_dark, 0.8, 0.36, 0.9, at=(sx * 1.15, 0, 0), bevel=0.05, roughness=0.93)
        k.box("gate_pillar", stone, 0.62, 2.5, 0.72, at=(sx * 1.15, 0.36, 0), bevel=0.04, roughness=0.92)
        k.box("gate_pillar_cap", stone_dark, 0.76, 0.18, 0.86, at=(sx * 1.15, 2.86, 0), bevel=0.04, roughness=0.93)
        k.box("gate_pillar_stripe", k.shade(k.col(stone), 0.06), 0.66, 0.12, 0.76, at=(sx * 1.15, 1.6, 0), bevel=0.02,
              roughness=0.92)
        # torch on the front of each pillar
        k.box("gate_torch_bracket", iron, 0.08, 0.08, 0.26, at=(sx * 1.15, 1.95, 0.44), bevel=0.02, metallic=0.6, roughness=0.5)
        k.cyl("gate_torch_cup", iron, 0.07, 0.2, at=(sx * 1.15, 1.9, 0.6), seg=8, bevel=0.012, metallic=0.6, roughness=0.5)
        add_flame(k, (sx * 1.15, 2.08, 0.6), height=0.34, width=0.12, strength=2.8, seg=6)
        add_halo(k, (sx * 1.15, 2.22, 0.6), radius=0.28, color="glow", alpha=0.18, strength=1.8)
    # arch of wedge stones
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        x, y = math.cos(a) * 1.02, 2.95 + math.sin(a) * 0.95
        k.box("gate_arch_stone", k.shade(k.col(stone), -0.05 + 0.05 * (i % 2)), 0.12 if i == 4 else 0.3, 0.42, 0.8,
              at=(x, y - 0.21, 0), rot=("z", math.degrees(a) - 90), bevel=0.035, roughness=0.93)
    k.box("gate_keystone", "gold", 0.36, 0.52, 0.86, at=(0, 3.62, 0), bevel=0.05, roughness=0.4, metallic=0.6)
    k.box("gate_rune", rune, 0.12, 0.3, 0.9, at=(0, 3.73, 0), emissive=k.col(rune), emissive_strength=2.8)
    k.sphere("gate_rune_dot", rune, 0.06, at=(0, 3.98, 0.02), subdiv=0, emissive=k.col(rune), emissive_strength=2.8)
    # portcullis bars
    for i in range(6):
        x = -0.75 + i * 0.3
        k.cyl("gate_bar", iron, 0.04, 2.46, at=(x, 0.38, 0), seg=7, metallic=0.65, roughness=0.5)
        k.cone("gate_spike", steel, 0.055, 0.18, at=(x, 0.38, 0), rot=("x", 180), seg=7, metallic=0.8, roughness=0.35)
    for y in (0.5, 1.25, 2.0, 2.7):
        k.rod("gate_brace", steel, 0.035, 1.72, at=(0, y, 0.05), axis="x", seg=7, metallic=0.8, roughness=0.4)
    # side chains
    for sx in (-0.84, 0.84):
        k.cyl("gate_chain", iron, 0.022, 2.2, at=(sx, 0.5, 0.07), seg=6, metallic=0.65, roughness=0.5)
    return k.merge("dungeon_gate")


def portal_gate(palette=None, stone="stone", stone_dark="stone_dark", arcane="arcane", rune="glow", gold="gold"):
    """Arcane portal: stepped dais, rune stone ring on fluted pedestal, two rune obelisks and a swirling glowing vortex (2.4 m)."""
    k = Kit(palette)
    k.box("portal_dais", stone_dark, 3.0, 0.18, 1.5, at=(0, 0, 0), bevel=0.05, roughness=0.93)
    k.box("portal_dais2", stone, 2.5, 0.2, 1.2, at=(0, 0.18, 0), bevel=0.045, roughness=0.92)
    k.box("portal_plinth", stone_dark, 1.5, 0.24, 0.86, at=(0, 0.38, 0), bevel=0.04, roughness=0.92)
    ring_y = 1.72
    k.torus("portal_ring", stone, 1.02, 0.19, at=(0, ring_y, 0), rot=("x", 90), seg_major=18, seg_minor=7, roughness=0.88)
    k.torus("portal_ring_trim", gold, 1.02, 0.055, at=(0, ring_y, 0.16), rot=("x", 90), seg_major=18, seg_minor=5, metallic=0.85,
            roughness=0.35)
    k.torus("portal_ring_trim", gold, 1.02, 0.055, at=(0, ring_y, -0.16), rot=("x", 90), seg_major=18, seg_minor=5, metallic=0.85,
            roughness=0.35)
    # rune stones set around the ring
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        k.box("portal_rune", rune, 0.13, 0.2, 0.1, at=(math.cos(a) * 1.02, ring_y + math.sin(a) * 1.02, 0.2), rot=("z", math.degrees(a)),
              bevel=0.025, emissive=k.col(rune), emissive_strength=2.6)
    # obelisks with glowing caps
    for sx in (-1, 1):
        k.box("portal_obelisk", stone, 0.4, 1.95, 0.42, at=(sx * 1.28, 0.38, 0), bevel=0.045, roughness=0.92)
        k.cone("portal_obelisk_tip", stone_dark, 0.27, 0.32, at=(sx * 1.28, 2.33, 0), rot=("y", 45), seg=4, roughness=0.9)
        k.box("portal_obelisk_rune", rune, 0.06, 1.1, 0.03, at=(sx * 1.28, 0.9, 0.215), emissive=k.col(rune),
              emissive_strength=2.4)
        k.box("portal_obelisk_rune", rune, 0.06, 0.4, 0.03, at=(sx * 1.28, 0.9, 0.215), rot=("z", 90), emissive=k.col(rune),
              emissive_strength=2.4)
    # vortex: layered additive discs facing +Z
    for r, col, a, yoff, z in ((0.86, arcane, 0.5, 0.0, 0.02), (0.62, "blue", 0.42, 0.0, 0.03), (0.4, rune, 0.5, 0.0, 0.04),
                               (0.2, "cream", 0.6, 0.0, 0.05)):
        k.fx(_disc_z(r, ring_y, z), "portal_vortex", col, alpha=a, strength=2.4)
    # halo: 4 cards around the vortex
    k.fx(quad((-1.0, ring_y - 0.95, -0.3), (1.0, ring_y - 0.95, -0.3), (1.0, ring_y + 0.95, -0.3), (-1.0, ring_y + 0.95, -0.3)),
         "portal_halo", arcane, alpha=0.16, strength=1.8)
    return k.merge("portal_gate")


def _disc_z(radius, y, z, seg=20):
    """Disc in the XY plane facing +Z (for vortex cards)."""
    V = [(0.0, y, z)] + [(radius * math.cos(TAU * i / seg), y + radius * math.sin(TAU * i / seg), z) for i in range(seg)]
    F = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    return Mesh(V, F)


def rpg_fountain(palette=None, stone="stone", stone_dark="stone_dark", water="water", gold="gold", glow="glow", moss="moss"):
    """Tiered village fountain: wide basin, pedestal column, upper bowl, glowing orb finial and four arcing water streams (2.9 m)."""
    k = Kit(palette)
    basin = [(0, 0), (1.38, 0), (1.42, 0.1), (1.32, 0.2), (1.34, 0.56), (1.44, 0.62), (1.44, 0.72), (1.26, 0.72),
             (1.24, 0.62), (1.2, 0.3), (0, 0.3)]
    k.lathe("fountain_basin", stone, basin, seg=18, roughness=0.9)
    k.torus("fountain_rim", stone_dark, 1.36, 0.085, at=(0, 0.72, 0), seg_major=18, seg_minor=6, roughness=0.9)
    k.cyl("fountain_water", water, 1.22, 0.03, at=(0, 0.56, 0), seg=18, roughness=0.06, metallic=0.05)
    k.torus("fountain_water_ring", k.shade(k.col(water), 0.25), 0.62, 0.025, at=(0, 0.6, 0), seg_major=18, seg_minor=4,
            roughness=0.06)
    k.torus("fountain_water_ring", k.shade(k.col(water), 0.25), 1.02, 0.02, at=(0, 0.6, 0), seg_major=18, seg_minor=4,
            roughness=0.06)
    pedestal = [(0, 0.3), (0.46, 0.3), (0.4, 0.42), (0.26, 0.5), (0.22, 1.05), (0.3, 1.16), (0.3, 1.26), (0, 1.26)]
    k.lathe("fountain_pedestal", stone, pedestal, seg=14, roughness=0.9)
    k.torus("fountain_pedestal_ring", stone_dark, 0.27, 0.045, at=(0, 0.8, 0), seg_major=14, seg_minor=5, roughness=0.9)
    bowl = [(0, 1.26), (0.34, 1.26), (0.64, 1.38), (0.78, 1.52), (0.74, 1.56), (0.6, 1.44), (0.3, 1.4), (0, 1.4)]
    k.lathe("fountain_bowl", stone, bowl, seg=16, roughness=0.9)
    k.cyl("fountain_bowl_water", water, 0.67, 0.025, at=(0, 1.5, 0), seg=16, roughness=0.06, metallic=0.05)
    k.torus("fountain_bowl_rim", gold, 0.76, 0.03, at=(0, 1.54, 0), seg_major=16, seg_minor=5, metallic=0.8, roughness=0.4)
    k.lathe("fountain_spire", stone, [(0, 1.42), (0.16, 1.42), (0.1, 1.62), (0.08, 1.86), (0.16, 1.92), (0, 1.92)], seg=10,
            roughness=0.9)
    k.sphere("fountain_orb", glow, 0.2, at=(0, 2.2, 0), subdiv=1, emissive=k.col(glow), emissive_strength=2.8, roughness=0.2)
    k.torus("fountain_orb_crown", gold, 0.21, 0.028, at=(0, 2.0, 0), rot=("x", 0), seg_major=12, seg_minor=5, metallic=0.85,
            roughness=0.35)
    add_halo(k, (0, 2.2, 0), radius=0.42, color=glow, alpha=0.2, strength=2.0)
    # streams: from the upper bowl rim down into the basin (4 sides)
    for a in (45, 135, 225, 315):
        cx, cz = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = [(cx * 0.74, 1.55, cz * 0.74), (cx * 0.92, 1.5, cz * 0.92), (cx * 1.02, 1.2, cz * 1.02),
               (cx * 1.06, 0.8, cz * 1.06), (cx * 1.08, 0.6, cz * 1.08)]
        k.tube("fountain_stream", k.shade(k.col(water), 0.2), pts, r=0.04, seg=6, smooth=4, roughness=0.05,
               emissive=k.col(water), emissive_strength=0.5)
    # moss and little flowers on the rim
    for a, r, s in ((0.4, 1.42, 0.16), (2.2, 1.42, 0.13), (3.6, 1.4, 0.17), (5.0, 1.42, 0.12)):
        k.sphere("fountain_moss", moss, s, at=(math.cos(a) * r, 0.74, math.sin(a) * r), subdiv=0, scale=(1.2, 0.5, 1.0),
                 roughness=0.95)
    return k.merge("rpg_fountain")


def rpg_chest(palette=None, wood="wood", iron="iron", gold="gold", glow="glow", gem="red"):
    """Arched treasure chest: iron-banded oak, glowing seam, gold lock plate with gem and side handles (0.95 x 0.78 m)."""
    k = Kit(palette)
    W, D, H = 0.9, 0.58, 0.38
    k.box("chest_body", wood, W, H, D, at=(0, 0.04, 0), bevel=0.03, roughness=0.8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("chest_foot", iron, 0.12, 0.05, 0.12, at=(sx * (W / 2 - 0.05), 0, sz * (D / 2 - 0.05)), bevel=0.015,
                  metallic=0.6, roughness=0.5)
    lid = [(-0.46, 0.0), (0.46, 0.0), (0.45, 0.1), (0.37, 0.2), (0.22, 0.26), (0.0, 0.275), (-0.22, 0.26), (-0.37, 0.2),
           (-0.45, 0.1)]
    k.prism("chest_lid", k.shade(k.col(wood), 0.06), lid, D + 0.02, at=(0, 0.44, 0), bevel=0.035, roughness=0.8)
    # glowing seam just under the lid
    k.box("chest_seam", glow, W - 0.04, 0.022, D + 0.01, at=(0, 0.416, 0), emissive=k.col(glow), emissive_strength=2.6)
    # iron bands wrapping the body and lid
    for x in (-0.32, 0.0, 0.32):
        k.box("chest_band_body", iron, 0.07, H - 0.02, D + 0.03, at=(x, 0.05, 0), bevel=0.015, metallic=0.6, roughness=0.5)
    for x in (-0.32, 0.32):
        k.prism("chest_band_lid", iron, [(x - 0.035, 0.0), (x + 0.035, 0.0), (x + 0.035, 0.12), (x + 0.02, 0.255),
                                         (x, 0.272), (x - 0.02, 0.255), (x - 0.035, 0.12)], D + 0.04, at=(0, 0.44, 0),
                bevel=0.012, metallic=0.6, roughness=0.5)
    # lock plate
    k.box("chest_lock_plate", gold, 0.2, 0.24, 0.045, at=(0, 0.3, D / 2 + 0.025), bevel=0.035, roughness=0.35, metallic=0.85)
    k.box("chest_keyhole", "dark", 0.04, 0.06, 0.02, at=(0, 0.42, D / 2 + 0.05), bevel=0.012, roughness=0.6)
    k.sphere("chest_gem", gem, 0.045, at=(0, 0.36, D / 2 + 0.062), subdiv=0, roughness=0.1, emissive=k.col(gem),
             emissive_strength=2.6)
    for sx in (-1, 1):
        k.torus("chest_handle", iron, 0.075, 0.02, at=(sx * (W / 2 + 0.02), 0.24, 0), rot=("z", 90), seg_major=10, seg_minor=5,
                metallic=0.6, roughness=0.5)
        for y in (0.52, 0.66):
            k.sphere("chest_rivet", gold, 0.02, at=(sx * 0.32, y, D / 2 + 0.03), subdiv=0, metallic=0.85, roughness=0.35)
    return k.merge("rpg_chest")


def rpg_pillar(palette=None, stone="stone", stone_dark="stone_dark", moss="moss", gold="gold"):
    """Weathered stone column with fluted shaft, capital and trailing ivy (0.95 x 2.75 m)."""
    k = Kit(palette)
    k.box("pillar_plinth", stone_dark, 0.92, 0.24, 0.92, at=(0, 0, 0), bevel=0.04, roughness=0.93)
    k.box("pillar_base", stone, 0.78, 0.16, 0.78, at=(0, 0.24, 0), bevel=0.04, roughness=0.92)
    k.cyl("pillar_shaft", stone, 0.3, 1.9, at=(0, 0.4, 0), seg=12, roughness=0.92)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        k.rod("pillar_flute", k.shade(k.col(stone), -0.08), 0.035, 1.86, at=(math.cos(a) * 0.285, 1.35, math.sin(a) * 0.285),
              axis="y", seg=5, roughness=0.92)
    k.torus("pillar_neck", stone_dark, 0.31, 0.05, at=(0, 2.28, 0), seg_major=12, seg_minor=5, roughness=0.92)
    k.box("pillar_capital", stone, 0.72, 0.2, 0.72, at=(0, 2.32, 0), bevel=0.055, roughness=0.92)
    k.box("pillar_abacus", stone_dark, 0.9, 0.14, 0.9, at=(0, 2.52, 0), bevel=0.035, roughness=0.93)
    for a, y, r in ((0.6, 0.45, 0.22), (0.9, 0.85, 0.18), (0.4, 1.25, 0.15), (2.4, 0.5, 0.2), (3.9, 0.42, 0.17)):
        k.sphere("pillar_ivy", moss, r, at=(math.cos(a) * 0.3, y, math.sin(a) * 0.3), subdiv=0, scale=(1.0, 1.1, 0.55),
                 rot=("y", -math.degrees(a)), roughness=0.95)
    return k.merge("rpg_pillar")


PROPS_RPG = {
    "rpg_sword": rpg_sword, "rpg_axe": rpg_axe, "rpg_staff": rpg_staff, "rpg_bow": rpg_bow, "rpg_shield": rpg_shield,
    "rpg_helmet": rpg_helmet, "potion": potion, "rpg_key": rpg_key, "crystal_cluster": crystal_cluster,
    "rpg_torch": rpg_torch, "spell_book": spell_book, "quest_board": quest_board, "anvil": anvil,
    "market_stall": market_stall, "castle_tower": castle_tower, "castle_wall": castle_wall,
    "dungeon_gate": dungeon_gate, "portal_gate": portal_gate, "rpg_fountain": rpg_fountain, "rpg_chest": rpg_chest,
    "rpg_pillar": rpg_pillar,
}
