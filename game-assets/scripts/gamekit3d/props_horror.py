"""Horror and survival props: graveyard, abandoned hospital, backwoods camp and ritual set dressing.

Atmosphere comes from desaturated colours + a single warm or sickly glow per prop
(emissive materials + additive halo cards that bloom in the cinematic renderer).
Y up, metres, pivot at the base centre, front = +Z.
"""
import math

from .props import Kit, add_flame, add_halo
from .mesh import rounded_rect_outline, disc

TAU = 2 * math.pi


def _teeth_edge(k, mat, color, x, y, z, n, w, h, d, **mkw):
    """Row of little hanging/standing blocks (teeth, icicles, notches)."""
    for i in range(n):
        k.box(mat, color, w, h * (0.6 + 0.4 * ((i * 7) % 3) / 2), d, at=(x + (i - (n - 1) / 2) * w * 1.45, y, z), **mkw)


# ------------------------------------------------------------------- nature ----

def dead_tree(palette=None, bark="bark", bark_dark=None, moss="moss", seed=0):
    """Gnarled leafless tree: flaring roots, twisted trunk and five clawing branch systems (about 4.4 m)."""
    k = Kit(palette)
    dark = bark_dark or k.shade(bark, -0.15)
    twist = [0.06, -0.07, 0.09, -0.04, 0.07, -0.06]
    # roots
    for i in range(6):
        a = TAU * i / 6 + 0.3 + 0.2 * seed
        c, s = math.cos(a), math.sin(a)
        r = 0.85 + 0.2 * ((i + seed) % 3)
        k.tube("tree_root", bark, [(c * 0.1, 0.62, s * 0.1), (c * 0.32, 0.34, s * 0.32), (c * r * 0.62, 0.23, s * r * 0.62),
                                   (c * r, 0.17, s * r)], r=0.075, seg=6, smooth=3, roughness=0.95)
    # trunk in three tapering sections
    t1 = [(0, 0.24, 0), (0.04 + twist[0], 0.55, 0.03), (0.06 + twist[1], 1.05, -0.03), (0.08 + twist[2], 1.55, 0.04)]
    t2 = [(0.08 + twist[2], 1.5, 0.04), (0.02 + twist[3], 2.05, 0.0), (-0.06 + twist[4], 2.6, -0.04), (-0.1 + twist[5], 3.05, 0.02)]
    t3 = [(-0.1 + twist[5], 3.0, 0.02), (-0.16, 3.4, 0.06), (-0.13, 3.75, 0.1)]
    k.tube("tree_trunk", bark, t1, r=0.23, seg=8, smooth=4, roughness=0.96)
    k.tube("tree_trunk", bark, t2, r=0.165, seg=8, smooth=4, roughness=0.96)
    k.tube("tree_trunk", dark, t3, r=0.1, seg=7, smooth=4, roughness=0.96)
    k.torus("tree_knot", dark, 0.12, 0.045, at=(0.13, 1.15, 0.13), rot=[("x", 80), ("y", 20)], seg_major=10, seg_minor=4,
            roughness=0.96)
    # branches
    bases = [(1.55, 0.5, 1), (1.95, 2.3, -1), (2.35, 4.1, -1), (2.75, 0.9, 1), (2.95, 3.2, 1)]
    for hi, (y, ang, sgn) in enumerate(bases):
        c, s = math.cos(ang), math.sin(ang)
        dx, dz = c * sgn, s * sgn
        reach = 1.15 + 0.25 * (hi % 3)
        p0 = (dx * 0.1, y, dz * 0.1)
        p1 = (dx * reach * 0.42, y + 0.32, dz * reach * 0.42)
        p2 = (dx * reach * 0.8, y + 0.4, dz * reach * 0.8)
        p3 = (dx * reach, y + 0.82 + 0.1 * (hi % 2), dz * reach)
        k.tube("tree_branch", bark, [p0, p1, p2, p3], r=0.07 - 0.008 * hi, seg=6, smooth=4, roughness=0.96)
        # twigs forking upward
        k.tube("tree_twig", dark, [p1, (p1[0] * 1.15, p1[1] + 0.45, p1[2] * 1.15), (p1[0] * 1.2 + dz * 0.25, p1[1] + 0.85, p1[2] * 1.2 - dx * 0.25)],
               r=0.034, seg=5, smooth=3, roughness=0.96)
        k.tube("tree_twig", dark, [p2, (p2[0] * 1.05 - dz * 0.18, p2[1] + 0.36, p2[2] * 1.05 + dx * 0.18),
                                   (p2[0] * 1.08 - dz * 0.36, p2[1] + 0.72, p2[2] * 1.08 + dx * 0.36)], r=0.03, seg=5, smooth=3,
               roughness=0.96)
        k.tube("tree_twig", dark, [p3, (p3[0] + dx * 0.22, p3[1] + 0.34, p3[2] + dz * 0.22),
                                   (p3[0] + dx * 0.28 + dz * 0.14, p3[1] + 0.62, p3[2] + dz * 0.28 - dx * 0.14)], r=0.026, seg=5,
               smooth=3, roughness=0.96)
    # roots moss + hanging moss strands
    for i, (x, y, z, r) in enumerate(((0.3, 0.2, 0.2, 0.14), (-0.34, 0.16, -0.12, 0.12), (0.12, 0.75, 0.22, 0.1))):
        k.sphere("tree_moss", moss, r, at=(x, y, z), subdiv=0, scale=(1.2, 0.55, 1.0), roughness=0.95)
    for x, y, z, ln in ((0.72, 1.86, 0.3, 0.6), (-0.7, 2.2, 0.15, 0.75), (0.3, 2.6, -0.72, 0.5)):
        k.tube("tree_moss_strand", moss, [(x, y, z), (x + 0.03, y - ln * 0.5, z + 0.02), (x - 0.02, y - ln, z)], r=0.026, seg=5,
               smooth=3, roughness=0.95)
    return k.merge("dead_tree")


def gravestone(palette=None, variant="round", stone="stone", stone_dark="stone_dark", moss="moss", soil="soil", gold="gold"):
    """Gravestone with fresh mound and moss. variant: 'round', 'cross' or 'obelisk' (0.8-1.3 m)."""
    k = Kit(palette)
    k.sphere("grave_mound", soil, 0.46, at=(0, 0.112, 0.25), subdiv=1, scale=(1.0, 0.24, 1.55), roughness=0.97)
    k.box("grave_slab", stone_dark, 0.8, 0.12, 0.46, at=(0, 0, -0.05), bevel=0.035, roughness=0.94)
    if variant == "cross":
        outline = [(-0.09, 0.0), (0.09, 0.0), (0.09, 0.44), (0.33, 0.44), (0.33, 0.62), (0.09, 0.62), (0.09, 1.0),
                   (-0.09, 1.0), (-0.09, 0.62), (-0.33, 0.62), (-0.33, 0.44), (-0.09, 0.44)]
        k.prism("grave_stone", stone, outline, 0.16, at=(0, 0.1, -0.05), bevel=0.035, roughness=0.92)
        k.box("grave_plaque", stone_dark, 0.3, 0.1, 0.03, at=(0, 0.2, 0.0), bevel=0.012, roughness=0.9)
        k.box("grave_line", k.shade(k.col(stone), 0.2), 0.2, 0.02, 0.02, at=(0, 0.25, 0.016), roughness=0.9)
    elif variant == "obelisk":
        k.box("grave_base", stone, 0.56, 0.24, 0.56, at=(0, 0.1, -0.05), bevel=0.03, roughness=0.92)
        k.box("grave_shaft", stone, 0.36, 0.72, 0.36, at=(0, 0.34, -0.05), bevel=0.025, roughness=0.92)
        k.box("grave_band", stone_dark, 0.4, 0.08, 0.4, at=(0, 0.34, -0.06), bevel=0.02, roughness=0.9)
        k.cone("grave_tip", stone, 0.27, 0.3, at=(0, 1.06, -0.05), rot=("y", 45), seg=4, roughness=0.92)
        k.box("grave_plaque", gold, 0.22, 0.16, 0.03, at=(0, 0.62, 0.13), bevel=0.012, metallic=0.7, roughness=0.4)
    else:
        k.prism("grave_stone", stone, rounded_rect_outline(0.58, 0.92, 0.27, 5), 0.16, at=(0, 0.56, -0.05), bevel=0.035,
                roughness=0.92)
        k.prism("grave_panel", stone_dark, rounded_rect_outline(0.42, 0.74, 0.2, 4), 0.02, at=(0, 0.56, 0.03), bevel=0.008,
                roughness=0.9)
        k.box("grave_cross_v", k.shade(k.col(stone), 0.12), 0.05, 0.36, 0.03, at=(0, 0.38, 0.045), bevel=0.008, roughness=0.85)
        k.box("grave_cross_h", k.shade(k.col(stone), 0.12), 0.22, 0.05, 0.03, at=(0, 0.62, 0.045), bevel=0.008, roughness=0.85)
        k.box("grave_crack", k.shade(k.col(stone), -0.35), 0.025, 0.3, 0.02, at=(0.18, 0.45, 0.1), rot=("z", 18), roughness=0.9)
    # moss, weeds and a dead flower
    k.sphere("grave_moss", moss, 0.18, at=(-0.24, 0.14, 0.02), subdiv=0, scale=(1.1, 0.5, 0.9), roughness=0.95)
    k.sphere("grave_moss", moss, 0.12, at=(0.25, 0.1, -0.02), subdiv=0, scale=(1.2, 0.5, 0.9), roughness=0.95)
    for i, x in enumerate((-0.16, 0.05, 0.22)):
        k.cone("grave_weed", "leaf_dark", 0.03, 0.2 + 0.05 * (i % 2), at=(x, 0.06, 0.46 + 0.05 * (i % 2)), rot=("z", (-1) ** i * 12),
               seg=4, roughness=0.9)
    k.cyl("grave_flower_stem", "leaf_dark", 0.012, 0.24, at=(0.12, 0.06, 0.66), seg=5, rot=("x", -12))
    k.sphere("grave_flower", "purple", 0.045, at=(0.12, 0.29, 0.61), subdiv=0, scale=(1.0, 0.6, 1.0), roughness=0.7)
    return k.merge("gravestone")


# -------------------------------------------------------------- structures ----

def mausoleum(palette=None, stone="stone", stone_dark="stone_dark", iron="iron", roof="stone_dark", glow="sick", moss="moss"):
    """Small stone mausoleum: stepped base, pilasters, pediment, iron gate, corner urns and a sickly green lantern (3.2 m)."""
    k = Kit(palette)
    g = k.col(glow)
    k.box("maus_base", stone_dark, 2.8, 0.28, 2.5, at=(0, 0, 0), bevel=0.05, roughness=0.94)
    k.box("maus_step", stone, 1.6, 0.14, 0.5, at=(0, 0, 1.38), bevel=0.035, roughness=0.93)
    k.box("maus_body", stone, 2.1, 1.9, 1.7, at=(0, 0.28, -0.1), bevel=0.035, roughness=0.93)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("maus_pilaster", k.shade(k.col(stone), 0.06), 0.24, 1.9, 0.24, at=(sx * 0.96, 0.28, -0.1 + sz * 0.74),
                  bevel=0.035, roughness=0.92)
    k.box("maus_entablature", stone_dark, 2.44, 0.2, 2.04, at=(0, 2.18, -0.1), bevel=0.045, roughness=0.93)
    k.box("maus_frieze", k.shade(k.col(stone), 0.1), 2.26, 0.1, 1.86, at=(0, 2.38, -0.1), bevel=0.025, roughness=0.92)
    # pediment (triangle across X, extruded along Z)
    k.prism("maus_pediment", roof, [(-1.24, 0.0), (1.24, 0.0), (0.0, 0.68)], 2.1, at=(0, 2.48, -0.1), bevel=0.05, roughness=0.93)
    k.prism("maus_pediment_inset", stone, [(-0.86, 0.08), (0.86, 0.08), (0.0, 0.5)], 2.16, at=(0, 2.48, -0.1), bevel=0.03,
            roughness=0.9)
    k.sphere("maus_emblem", stone_dark, 0.14, at=(0, 2.76, 0.93), subdiv=0, scale=(1.0, 1.15, 0.4), roughness=0.9)
    # roof slabs
    for sx in (-1, 1):
        k.box("maus_roof", roof, 1.62, 0.1, 2.24, at=(sx * 0.56, 2.82, -0.1), rot=("z", -sx * 26), bevel=0.03, roughness=0.94)
    # door: stone frame, dark arch, iron bars and lock
    k.prism("maus_door_frame", stone_dark, rounded_rect_outline(1.1, 1.62, 0.4, 4), 0.16, at=(0, 1.11, 0.76), bevel=0.04,
            roughness=0.92)
    k.prism("maus_door_dark", "void", rounded_rect_outline(0.86, 1.42, 0.3, 4), 0.1, at=(0, 1.07, 0.82), bevel=0.02,
            roughness=0.8)
    for i in range(4):
        k.cyl("maus_bar", iron, 0.025, 1.3, at=(-0.27 + i * 0.18, 0.4, 0.88), seg=6, metallic=0.6, roughness=0.55)
    for y in (0.62, 1.18):
        k.rod("maus_bar_h", iron, 0.028, 0.84, at=(0, y, 0.89), axis="x", seg=6, metallic=0.6, roughness=0.55)
    k.box("maus_lock", iron, 0.16, 0.2, 0.07, at=(0, 0.82, 0.9), bevel=0.025, metallic=0.65, roughness=0.5)
    # lantern over the door
    k.box("maus_lantern_bracket", iron, 0.05, 0.05, 0.2, at=(0, 2.04, 0.82), metallic=0.6, roughness=0.55)
    k.box("maus_lantern_cage", iron, 0.2, 0.06, 0.2, at=(0, 2.08, 0.95), bevel=0.02, metallic=0.6, roughness=0.55)
    k.box("maus_lantern_glass", glow, 0.14, 0.2, 0.14, at=(0, 1.88, 0.95), bevel=0.03, emissive=g, emissive_strength=2.8,
          roughness=0.25)
    k.box("maus_lantern_base", iron, 0.18, 0.04, 0.18, at=(0, 1.84, 0.95), metallic=0.6, roughness=0.55)
    add_halo(k, (0, 1.98, 0.97), radius=0.34, color=glow, alpha=0.2, strength=2.0)
    # urns on the front corners
    for sx in (-1, 1):
        k.lathe("maus_urn", stone_dark, [(0, 0), (0.14, 0), (0.1, 0.08), (0.2, 0.26), (0.16, 0.38), (0.09, 0.42), (0.12, 0.48),
                                         (0, 0.49)], at=(sx * 0.98, 2.58, 0.62), seg=10, roughness=0.9)
    # moss, ivy and cracks
    for x, y, z, r in ((-0.9, 0.4, 1.0, 0.26), (-0.75, 0.95, 1.02, 0.2), (-1.05, 0.36, 0.6, 0.24), (1.02, 0.36, 0.3, 0.22)):
        k.sphere("maus_ivy", moss, r, at=(x, y, z), subdiv=0, scale=(1.1, 1.0, 0.5), roughness=0.95)
    k.box("maus_crack", k.shade(k.col(stone), -0.32), 0.035, 0.6, 0.03, at=(0.72, 1.25, 0.76), rot=("z", 14), roughness=0.9)
    return k.merge("mausoleum")


def horror_lamp(palette=None, iron="iron", steel="steel", glow="sick", base="stone_dark"):
    """Broken street lamp: leaning post, drooping arm, caged flickering gas lamp (3.2 m)."""
    k = Kit(palette)
    g = k.col(glow)
    prof = [(0, 0), (0.24, 0), (0.24, 0.14), (0.16, 0.28), (0.11, 0.42), (0.13, 0.5), (0, 0.5)]
    k.lathe("lamp_base", base, prof, seg=10, roughness=0.92)
    k.tube("lamp_post", iron, [(0, 0.5, 0), (0.03, 1.2, 0.0), (-0.03, 1.9, 0.02), (0.04, 2.55, 0.0), (0.2, 3.05, 0.04),
                               (0.52, 3.22, 0.07), (0.8, 3.1, 0.08), (0.86, 2.92, 0.08)], r=0.055, seg=7, smooth=4, metallic=0.55,
           roughness=0.55)
    k.torus("lamp_collar", iron, 0.075, 0.03, at=(0, 0.52, 0), seg_major=10, seg_minor=5, metallic=0.55, roughness=0.55)
    k.torus("lamp_collar", iron, 0.07, 0.025, at=(0.05, 2.5, 0.0), seg_major=10, seg_minor=5, metallic=0.55, roughness=0.55)
    lx, lz = 0.86, 0.08
    k.cone("lamp_shade", iron, 0.26, 0.16, at=(lx, 2.76, lz), seg=10, metallic=0.55, roughness=0.55)
    k.cyl("lamp_glass", glow, 0.13, 0.3, at=(lx, 2.48, lz), seg=10, roughness=0.2, emissive=g, emissive_strength=2.4)
    k.torus("lamp_rim", iron, 0.15, 0.025, at=(lx, 2.47, lz), seg_major=10, seg_minor=5, metallic=0.55, roughness=0.55)
    for i in range(4):
        a = TAU * i / 4 + 0.4
        k.rod("lamp_cage_bar", iron, 0.012, 0.32, at=(lx + math.cos(a) * 0.145, 2.63, lz + math.sin(a) * 0.145), axis="y", seg=5,
              metallic=0.55, roughness=0.55)
    k.cyl("lamp_cap", iron, 0.05, 0.09, at=(lx, 2.76 + 0.14, lz), seg=6, metallic=0.55, roughness=0.55)
    add_halo(k, (lx, 2.64, lz), radius=0.46, color=glow, alpha=0.22, strength=2.2)
    # bent hazard sign + cobweb strand
    k.box("lamp_sign", "hazard", 0.3, 0.2, 0.03, at=(-0.08, 1.62, 0.04), rot=[("z", 14), ("y", -8)], bevel=0.01, roughness=0.6)
    k.tube("lamp_wire", "dark", [(lx + 0.2, 2.74, lz), (lx + 0.3, 2.4, lz + 0.03), (lx + 0.25, 2.1, lz + 0.02)], r=0.012, seg=4,
           smooth=3, roughness=0.7)
    return k.merge("horror_lamp")


def vault_door(palette=None, concrete="concrete", steel="steel", iron="iron", hazard="hazard", glow="glow", red="red"):
    """Heavy round vault door in a hazard-striped concrete frame: bolted disc, triple locking bars, spoked wheel and keypad (2.1 m)."""
    k = Kit(palette)
    g = k.col(glow)
    k.box("vault_frame", concrete, 2.1, 2.1, 0.34, at=(0, 0, 0), bevel=0.06, roughness=0.92)
    # hazard stripes around the frame front
    for i in range(6):
        k.box("vault_hazard", hazard, 0.24, 0.1, 0.03, at=(-0.75 + i * 0.3, 2.0, 0.175), rot=("z", 0), roughness=0.6)
        k.box("vault_hazard", hazard, 0.24, 0.1, 0.03, at=(-0.75 + i * 0.3, 0.0, 0.175), roughness=0.6)
    for i in range(5):
        k.box("vault_hazard", hazard, 0.1, 0.24, 0.03, at=(-0.94, 0.25 + i * 0.32, 0.175), rot=("z", 0), roughness=0.6)
        k.box("vault_hazard", hazard, 0.1, 0.24, 0.03, at=(0.84, 0.25 + i * 0.32, 0.175), roughness=0.6)
    k.rod("vault_door", steel, 0.82, 0.18, at=(-0.06, 1.02, 0.24), axis="z", seg=22, roughness=0.42, metallic=0.8)
    k.rod("vault_door_inner", iron, 0.7, 0.08, at=(-0.06, 1.02, 0.33), axis="z", seg=22, roughness=0.5, metallic=0.7)
    k.torus("vault_door_rim", steel, 0.79, 0.05, at=(-0.06, 1.02, 0.33), rot=("x", 90), seg_major=24, seg_minor=6, metallic=0.8,
            roughness=0.4)
    for i in range(10):
        a = TAU * i / 10 + 0.15
        k.sphere("vault_bolt", steel, 0.05, at=(-0.06 + math.cos(a) * 0.62, 1.02 + math.sin(a) * 0.62, 0.37), subdiv=0, metallic=0.85,
                 roughness=0.35)
    for a in (12, 72, 132):
        k.box("vault_lock_bar", steel, 1.36, 0.1, 0.07, at=(-0.06, 1.02, 0.39), rot=("z", a), bevel=0.025, center=True,
              metallic=0.8, roughness=0.4)
    k.torus("vault_wheel", steel, 0.28, 0.04, at=(-0.06, 1.02, 0.5), rot=("x", 90), seg_major=18, seg_minor=6, metallic=0.85,
            roughness=0.35)
    k.rod("vault_wheel_axle", iron, 0.07, 0.14, at=(-0.06, 1.02, 0.46), axis="z", seg=10, metallic=0.7, roughness=0.45)
    k.box("vault_wheel_spoke_h", steel, 0.5, 0.05, 0.05, at=(-0.06, 1.02, 0.5), center=True, metallic=0.85, roughness=0.35)
    k.box("vault_wheel_spoke_v", steel, 0.05, 0.5, 0.05, at=(-0.06, 1.02, 0.5), center=True, metallic=0.85, roughness=0.35)
    # hinges and keypad
    for y in (0.45, 1.6):
        k.box("vault_hinge", iron, 0.2, 0.24, 0.2, at=(-0.88, y, 0.22), bevel=0.04, metallic=0.65, roughness=0.5)
    k.box("vault_keypad", "dark", 0.24, 0.34, 0.08, at=(0.82, 1.28, 0.2), bevel=0.03, roughness=0.6)
    k.box("vault_keypad_screen", glow, 0.16, 0.07, 0.03, at=(0.82, 1.46, 0.245), emissive=g, emissive_strength=2.8, roughness=0.2)
    for r in range(3):
        for c in range(3):
            k.box("vault_key", steel, 0.045, 0.04, 0.02, at=(0.75 + c * 0.07, 1.3 - r * 0.065, 0.245), roughness=0.45, metallic=0.5)
    k.sphere("vault_alert", red, 0.045, at=(0.82, 1.68, 0.22), subdiv=0, emissive=k.col(red), emissive_strength=3.0)
    add_halo(k, (0.82, 1.68, 0.26), radius=0.22, color=red, alpha=0.18, strength=1.8)
    return k.merge("vault_door")


# -------------------------------------------------------- interior / camp ----

def locker(palette=None, metal=None, door="teal", iron="iron", rust="rust", tag="gold"):
    """Dented steel locker, door slightly ajar, vents, handle, rust streaks and a number tag (1.95 m)."""
    k = Kit(palette)
    body = metal or "olive"
    k.box("locker_foot", iron, 0.56, 0.06, 0.46, at=(0, 0, 0), bevel=0.015, metallic=0.5, roughness=0.6)
    k.box("locker_body", body, 0.6, 1.82, 0.5, at=(0, 0.06, 0), bevel=0.025, roughness=0.55, metallic=0.35)
    k.box("locker_inner", "void", 0.5, 1.72, 0.46, at=(0, 0.1, 0.02), roughness=0.9)
    # door hinged on the left, swung open a little
    k.box("locker_door", door, 0.55, 1.74, 0.04, at=(-0.27, 0.1, 0.255), rot=("y", -14), bevel=0.015, roughness=0.5, metallic=0.4)
    dx = -0.2
    for i in range(3):
        k.box("locker_vent", "dark", 0.26, 0.022, 0.02, at=(dx, 1.62 + i * 0.05, 0.285), rot=("y", -14), roughness=0.6)
        k.box("locker_vent", "dark", 0.26, 0.022, 0.02, at=(dx, 0.26 + i * 0.05, 0.295), rot=("y", -14), roughness=0.6)
    k.box("locker_handle", iron, 0.05, 0.2, 0.06, at=(0.09, 0.92, 0.29), rot=("y", -14), bevel=0.02, metallic=0.65, roughness=0.45)
    k.box("locker_tag", tag, 0.14, 0.09, 0.02, at=(dx, 1.38, 0.288), rot=("y", -14), bevel=0.01, roughness=0.45, metallic=0.5)
    for y in (0.28, 1.62):
        k.box("locker_hinge", iron, 0.05, 0.1, 0.05, at=(-0.29, y, 0.25), bevel=0.012, metallic=0.6, roughness=0.5)
    k.box("locker_top", k.shade(k.col(body), 0.08), 0.64, 0.05, 0.54, at=(0, 1.88, 0), bevel=0.02, roughness=0.55, metallic=0.35)
    for x, y, r in ((-0.24, 0.2, 0.1), (0.25, 1.5, 0.08), (0.26, 0.42, 0.11), (0.2, 1.86, 0.07)):
        k.sphere("locker_rust", rust, r, at=(x, y, 0.25 if y < 1.8 else 0.2), subdiv=0, scale=(0.9, 1.5, 0.18), roughness=0.95)
    k.box("locker_dent", k.shade(k.col(door), -0.18), 0.16, 0.2, 0.035, at=(-0.05, 0.6, 0.283), rot=[("y", -14), ("z", 8)], bevel=0.03,
          roughness=0.55, metallic=0.4)
    return k.merge("locker")


def hospital_bed(palette=None, frame="steel", iron="iron", sheet="cream", blanket="teal", blood="blood", leather="leather"):
    """Abandoned hospital bed: tubular rails, stained mattress, draped blanket, straps and IV pole (2.2 m)."""
    k = Kit(palette)
    for sx in (-0.42, 0.42):
        for sz in (-0.86, 0.86):
            k.rod("bed_wheel", "dark", 0.07, 0.05, at=(sx, 0.07, sz), axis="x", seg=10, roughness=0.8)
            k.rod("bed_leg", frame, 0.026, 0.46, at=(sx, 0.28, sz), axis="y", seg=7, metallic=0.75, roughness=0.4)
    k.box("bed_frame", frame, 0.94, 0.08, 2.02, at=(0, 0.44, 0), bevel=0.02, metallic=0.75, roughness=0.42)
    k.box("bed_mattress", sheet, 0.86, 0.15, 1.88, at=(0, 0.52, 0), bevel=0.055, roughness=0.9)
    # head and foot boards: U-shaped tubes with vertical bars
    for sz, hh in ((-0.96, 1.05), (0.96, 0.86)):
        k.tube("bed_board", frame, [(-0.46, 0.44, sz), (-0.46, hh, sz), (-0.2, hh + 0.05, sz), (0.2, hh + 0.05, sz), (0.46, hh, sz),
                                    (0.46, 0.44, sz)], r=0.03, seg=6, smooth=3, metallic=0.75, roughness=0.4)
        for x in (-0.22, 0.0, 0.22):
            k.rod("bed_board_bar", frame, 0.016, hh - 0.48, at=(x, (hh + 0.48) / 2, sz), axis="y", seg=5, metallic=0.7, roughness=0.45)
    # pillow
    k.box("bed_pillow", sheet, 0.6, 0.13, 0.36, at=(0, 0.65, -0.66), rot=("x", -6), bevel=0.06, roughness=0.95)
    # blanket: lumpy top layer with a fold and a draped side flap
    k.box("bed_blanket", blanket, 0.9, 0.09, 1.15, at=(0, 0.66, 0.3), bevel=0.045, roughness=0.92)
    k.box("bed_blanket_fold", k.shade(k.col(blanket), -0.12), 0.9, 0.1, 0.16, at=(0, 0.66, -0.26), bevel=0.045, roughness=0.92)
    k.box("bed_blanket_drape", blanket, 0.05, 0.42, 0.9, at=(0.45, 0.34, 0.32), bevel=0.02, roughness=0.92)
    for z in (0.02, 0.56):
        k.box("bed_strap", leather, 0.92, 0.035, 0.07, at=(0, 0.68, z), bevel=0.012, roughness=0.85)
        for sx in (-1, 1):
            k.box("bed_buckle", iron, 0.07, 0.05, 0.09, at=(sx * 0.3, 0.705, z), bevel=0.012, metallic=0.7, roughness=0.4)
    # stains
    for x, z, r in ((0.15, 0.42, 0.14), (-0.2, 0.18, 0.1), (0.05, -0.42, 0.08)):
        k.sphere("bed_stain", blood, r, at=(x, 0.735, z), subdiv=0, scale=(1.3, 0.09, 1.0), roughness=0.6)
    # side rail (left)
    k.tube("bed_rail", frame, [(-0.46, 0.66, -0.5), (-0.52, 0.82, -0.46), (-0.52, 0.82, 0.36), (-0.46, 0.66, 0.42)],
           r=0.024, seg=6, smooth=3, metallic=0.75, roughness=0.4)
    for z in (-0.25, 0.0, 0.25):
        k.rod("bed_rail_bar", frame, 0.016, 0.38, at=(-0.52, 0.76, z), axis="y", seg=5, metallic=0.7, roughness=0.45)
    # IV pole at the head (right side)
    k.rod("iv_pole", frame, 0.022, 1.9, at=(0.56, 0.95, -0.86), axis="y", seg=7, metallic=0.75, roughness=0.4)
    k.cyl("iv_base", frame, 0.2, 0.06, at=(0.56, 0.04, -0.86), seg=10, bevel=0.02, metallic=0.7, roughness=0.45)
    k.tube("iv_hook", frame, [(0.56, 1.88, -0.86), (0.72, 1.95, -0.86), (0.78, 1.9, -0.86)], r=0.016, seg=5, smooth=3,
           metallic=0.7, roughness=0.4)
    k.tube("iv_bag", "glass", [(0.76, 1.88, -0.86), (0.76, 1.78, -0.86)], r=0.02, seg=5, roughness=0.2)
    k.box("iv_bag_body", "cream", 0.14, 0.24, 0.06, at=(0.76, 1.6, -0.86), bevel=0.04, roughness=0.3)
    k.tube("iv_line", "cream", [(0.76, 1.6, -0.86), (0.72, 1.3, -0.8), (0.6, 1.0, -0.66), (0.44, 0.8, -0.5)], r=0.009, seg=4,
           smooth=3, roughness=0.6)
    return k.merge("hospital_bed")


def generator(palette=None, body="hazard", tank="red", steel="steel", iron="iron", dark="dark", glow="glow"):
    """Portable petrol generator: roll cage, finned engine, fuel tank, exhaust, control panel with glowing gauge and wheels (0.95 x 0.95 m)."""
    k = Kit(palette)
    g = k.col(glow)
    for sx in (-1, 1):
        k.box("gen_skid", iron, 0.07, 0.07, 0.66, at=(sx * 0.32, 0.07, 0), bevel=0.015, metallic=0.6, roughness=0.5)
        k.rod("gen_wheel", "dark", 0.095, 0.07, at=(sx * 0.38, 0.095, -0.18), axis="x", seg=12, roughness=0.85)
        k.rod("gen_wheel_hub", steel, 0.04, 0.085, at=(sx * 0.38, 0.095, -0.18), axis="x", seg=8, metallic=0.7, roughness=0.4)
    k.box("gen_body", body, 0.72, 0.42, 0.5, at=(0, 0.16, 0.02), bevel=0.04, roughness=0.55, metallic=0.2)
    # roll cage: 4 posts + two top hoops
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.tube("gen_cage", steel, [(sx * 0.4, 0.08, sz * 0.3 + 0.02), (sx * 0.4, 0.98, sz * 0.3 + 0.02)], r=0.028, seg=6,
                   metallic=0.7, roughness=0.4)
        k.tube("gen_cage_top", steel, [(sx * 0.4, 0.98, -0.28), (sx * 0.4, 1.02, 0.0), (sx * 0.4, 0.98, 0.32)], r=0.028, seg=6,
               smooth=3, metallic=0.7, roughness=0.4)
    for sz in (-0.28, 0.32):
        k.rod("gen_cage_cross", steel, 0.026, 0.84, at=(0, 0.99, sz), axis="x", seg=6, metallic=0.7, roughness=0.4)
    # fuel tank on top
    k.box("gen_tank", tank, 0.56, 0.2, 0.4, at=(0, 0.62, 0.02), bevel=0.055, roughness=0.45)
    k.cyl("gen_cap", iron, 0.055, 0.05, at=(0.16, 0.82, 0.05), seg=8, bevel=0.015, metallic=0.65, roughness=0.45)
    k.box("gen_tank_stripe", k.shade(k.col(tank), 0.2), 0.57, 0.04, 0.41, at=(0, 0.69, 0.02), roughness=0.5)
    # finned engine block on the right
    k.rod("gen_engine", iron, 0.14, 0.34, at=(0.0, 0.46, -0.2), axis="x", seg=10, metallic=0.6, roughness=0.5)
    for i in range(5):
        k.torus("gen_fin", steel, 0.155, 0.018, at=(-0.12 + i * 0.06, 0.46, -0.2), rot=("z", 90), seg_major=12, seg_minor=4,
                metallic=0.7, roughness=0.4)
    k.tube("gen_exhaust", iron, [(0.36, 0.52, -0.14), (0.5, 0.58, -0.14), (0.52, 0.86, -0.14), (0.56, 1.06, -0.14)], r=0.032, seg=6,
           smooth=3, metallic=0.55, roughness=0.55)
    # control panel on the front
    k.box("gen_panel", dark, 0.5, 0.26, 0.05, at=(0, 0.2, 0.265), bevel=0.025, roughness=0.55)
    k.cyl("gen_gauge", "cream", 0.065, 0.022, at=(-0.12, 0.39, 0.288), rot=("x", 90), seg=12, roughness=0.3)
    k.box("gen_gauge_needle", "red", 0.012, 0.05, 0.01, at=(-0.12, 0.42, 0.312), rot=("z", 30), roughness=0.5)
    k.box("gen_glow", glow, 0.1, 0.036, 0.02, at=(0.1, 0.36, 0.295), emissive=g, emissive_strength=2.8, roughness=0.2)
    for i in range(3):
        k.box("gen_switch", ("red", "hazard", "teal")[i], 0.04, 0.06, 0.035, at=(0.01 + i * 0.07, 0.27, 0.295), bevel=0.012,
              roughness=0.5)
    k.cyl("gen_outlet", steel, 0.03, 0.02, at=(-0.16, 0.24, 0.29), rot=("x", 90), seg=8, metallic=0.7, roughness=0.4)
    k.tube("gen_handle", steel, [(-0.26, 0.62, 0.34), (-0.26, 0.8, 0.4), (-0.12, 0.86, 0.42), (0.12, 0.86, 0.42), (0.26, 0.8, 0.4),
                                 (0.26, 0.62, 0.34)], r=0.025, seg=6, smooth=3, metallic=0.7, roughness=0.4)
    add_halo(k, (0.1, 0.38, 0.33), radius=0.14, color=glow, alpha=0.16, vertical=False, strength=1.6)
    return k.merge("generator")


def workbench(palette=None, wood="wood", wood_dark="wood_dark", iron="iron", steel="steel", glow="glow", rust="rust"):
    """Carpenter's workbench: plank top, tool rack with hammer and saw, vise, lower shelf with jars and a hanging caged bulb (1.85 m)."""
    k = Kit(palette)
    g = k.col(glow)
    k.box("bench_top", wood, 1.85, 0.1, 0.72, at=(0, 0.86, 0), bevel=0.025, roughness=0.82)
    k.box("bench_top_edge", k.shade(k.col(wood), -0.1), 1.86, 0.06, 0.74, at=(0, 0.84, 0), bevel=0.015, roughness=0.82)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("bench_leg", wood_dark, 0.11, 0.84, 0.11, at=(sx * 0.8, 0, sz * 0.27), bevel=0.02, roughness=0.8)
    k.box("bench_stretcher", wood_dark, 1.5, 0.07, 0.07, at=(0, 0.22, 0.27), bevel=0.015, roughness=0.8)
    k.box("bench_stretcher", wood_dark, 1.5, 0.07, 0.07, at=(0, 0.22, -0.27), bevel=0.015, roughness=0.8)
    k.box("bench_shelf", k.shade(k.col(wood), -0.08), 1.62, 0.05, 0.56, at=(0, 0.26, 0), bevel=0.015, roughness=0.85)
    k.box("bench_rack", wood_dark, 1.85, 0.56, 0.06, at=(0, 1.0, -0.33), bevel=0.02, roughness=0.8)
    k.box("bench_pegrail", wood, 1.6, 0.07, 0.05, at=(0, 1.42, -0.29), bevel=0.015, roughness=0.8)
    # tools on the rack
    for x, mat, col, w, h in ((-0.6, "tool_handle", "wood_dark", 0.06, 0.52), (-0.4, "tool_metal", steel, 0.08, 0.44),
                              (-0.15, "tool_handle", "red", 0.08, 0.36), (0.12, "tool_metal", steel, 0.06, 0.5)):
        k.box("bench_peg", wood, 0.04, 0.04, 0.1, at=(x, 1.4, -0.26), bevel=0.01)
        if mat == "tool_metal" and x < 0:
            k.box("bench_wrench", col, w, h, 0.025, at=(x, 1.0, -0.24), bevel=0.01, metallic=0.75, roughness=0.4)
            k.torus("bench_wrench_jaw", col, 0.05, 0.022, at=(x, 1.02, -0.24), rot=("x", 90), seg_major=10, seg_minor=4,
                    metallic=0.75, roughness=0.4)
        elif mat == "tool_metal":
            # hand saw: blade prism with teeth + wooden handle
            blade = [(0, 0), (0.13, 0.0), (0.05, 0.5), (0, 0.5)]
            k.prism("bench_saw", col, blade, 0.018, at=(x - 0.04, 0.94, -0.24), bevel=0.004, roughness=0.4, metallic=0.8)
            k.box("bench_saw_handle", "wood_dark", 0.12, 0.16, 0.05, at=(x - 0.02, 1.38, -0.24), bevel=0.03, roughness=0.8)
        else:
            k.box("bench_hammer_handle", col, w * 0.7, h, 0.035, at=(x, 1.02, -0.24), bevel=0.012, roughness=0.8)
            k.box("bench_hammer_head", iron, 0.16, 0.07, 0.07, at=(x - 0.055, 1.0, -0.24), bevel=0.018, metallic=0.65,
                  roughness=0.5)
    # vise on the left front corner
    k.box("bench_vise_base", iron, 0.2, 0.08, 0.22, at=(-0.66, 0.96, 0.2), bevel=0.025, metallic=0.6, roughness=0.5)
    k.box("bench_vise_jaw", steel, 0.24, 0.16, 0.08, at=(-0.66, 1.04, 0.14), bevel=0.025, metallic=0.7, roughness=0.42)
    k.box("bench_vise_jaw", steel, 0.24, 0.16, 0.08, at=(-0.66, 1.04, 0.28), bevel=0.025, metallic=0.7, roughness=0.42)
    k.rod("bench_vise_screw", iron, 0.025, 0.32, at=(-0.66, 1.1, 0.36), axis="z", seg=7, metallic=0.65, roughness=0.5)
    k.rod("bench_vise_bar", steel, 0.018, 0.3, at=(-0.66, 1.1, 0.52), axis="x", seg=6, metallic=0.7, roughness=0.45)
    # clutter on the shelf and top
    for i, x in enumerate((-0.5, -0.3, 0.2)):
        k.cyl("bench_jar", ("glass", "terracotta", "glass")[i], 0.07, 0.17 + 0.03 * (i % 2), at=(x, 0.285, -0.05 + 0.08 * (i % 2)),
              seg=8, bevel=0.02, roughness=0.25)
        k.cyl("bench_jar_lid", iron, 0.06, 0.03, at=(x, 0.46 + 0.03 * (i % 2), -0.05 + 0.08 * (i % 2)), seg=8, bevel=0.01,
              metallic=0.6, roughness=0.5)
    k.box("bench_box", rust, 0.3, 0.16, 0.22, at=(0.45, 0.285, 0.0), bevel=0.025, roughness=0.8)
    k.box("bench_plank", wood, 0.7, 0.035, 0.16, at=(0.42, 0.96, 0.22), rot=("y", 12), bevel=0.012, roughness=0.82)
    k.sphere("bench_shavings", k.shade(k.col(wood), 0.2), 0.05, at=(0.15, 0.975, 0.24), subdiv=0, scale=(1.4, 0.4, 1.0))
    # hanging work light
    k.tube("bench_lamp_wire", "dark", [(0.0, 1.95, -0.1), (0.02, 1.8, -0.05), (0.0, 1.72, 0.0)], r=0.012, seg=4, smooth=3)
    k.cone("bench_lamp_shade", iron, 0.17, 0.12, at=(0.0, 1.64, 0.0), seg=10, metallic=0.55, roughness=0.55)
    k.sphere("bench_bulb", glow, 0.055, at=(0.0, 1.62, 0.0), subdiv=1, emissive=g, emissive_strength=3.2)
    add_halo(k, (0.0, 1.64, 0.0), radius=0.36, color=glow, alpha=0.2, strength=2.0)
    return k.merge("workbench")


def tent(palette=None, canvas="canvas", canvas_dark=None, wood="wood_dark", rope="rope", glow="ember", iron="iron"):
    """Canvas A-frame tent: sloped fly, ridge pole, guy ropes with pegs, rolled door flaps and a warm glow inside (1.6 m)."""
    k = Kit(palette)
    dark = canvas_dark or k.shade(canvas, -0.14)
    ridge, eave, half, depth = 1.55, 0.06, 0.95, 2.3
    ang = math.degrees(math.atan2(ridge - eave, half))
    length = math.hypot(half, ridge - eave) + 0.08
    for sx in (-1, 1):
        k.box("tent_fly", canvas, length, 0.045, depth, at=(sx * half / 2, (ridge + eave) / 2 + 0.02, 0), rot=("z", -sx * ang),
              bevel=0.015, roughness=0.94)
        # rolled-up side skirt
        k.cyl("tent_skirt", dark, 0.055, depth, at=(sx * (half - 0.02), eave + 0.02, -depth / 2), rot=("x", -90), seg=6, roughness=0.94)
    k.rod("tent_ridge", wood, 0.035, depth + 0.3, at=(0, ridge + 0.03, 0), axis="z", seg=7)
    for sz in (-1, 1):
        k.rod("tent_pole", wood, 0.035, ridge + 0.08, at=(0, (ridge + 0.08) / 2, sz * (depth / 2 + 0.06)), axis="y", seg=7)
        # gable triangle
        k.prism("tent_gable", canvas if sz < 0 else dark, [(-half, eave), (half, eave), (0.0, ridge)], 0.035,
                at=(0, 0, sz * (depth / 2)), bevel=0.012, roughness=0.94)
    # front door: dark opening with flanking flaps and warm inner glow
    k.prism("tent_door", "void", [(-0.3, 0.08), (0.3, 0.08), (0.12, 1.18), (-0.12, 1.18)], 0.03, at=(0, 0, depth / 2 + 0.02),
            roughness=0.85)
    for sx in (-1, 1):
        k.prism("tent_flap", canvas, [(sx * 0.3, 0.08), (sx * 0.52, 0.08), (sx * 0.22, 1.2), (sx * 0.12, 1.18)], 0.04,
                at=(0, 0, depth / 2 + 0.045), bevel=0.012, roughness=0.94)
        k.box("tent_tie", dark, 0.05, 0.03, 0.03, at=(sx * 0.33, 0.7, depth / 2 + 0.08), roughness=0.9)
    k.box("tent_inner_glow", glow, 0.3, 0.1, 0.02, at=(0, 0.1, depth / 2 + 0.005), emissive=k.col(glow), emissive_strength=2.2)
    add_halo(k, (0, 0.56, depth / 2 + 0.1), radius=0.42, color=glow, alpha=0.2, strength=1.9)
    # guy ropes + pegs
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = sx * 1.55, sz * (depth / 2 + 0.25)
            k.tube("tent_guy", rope, [(sx * 0.42, 0.85, sz * depth / 2), (px, 0.03, pz)], r=0.012, seg=5, roughness=0.9)
            k.box("tent_peg", wood, 0.045, 0.22, 0.045, at=(px, 0.112, pz), rot=[("x", sz * 18), ("z", -sx * 18)], bevel=0.012,
                  center=True)
    # bedroll peeking out of the entrance + lantern inside
    k.cyl("tent_bedroll", "teal", 0.13, 0.6, at=(-0.42, 0.14, depth / 2 + 0.16), rot=("z", -90), seg=10, bevel=0.04, roughness=0.9)
    for z in (-0.16, 0.16):
        k.torus("tent_bedroll_tie", rope, 0.135, 0.016, at=(-0.42 + z, 0.14, depth / 2 + 0.16), rot=("z", 90), seg_major=10,
                seg_minor=4, roughness=0.9)
    return k.merge("tent")


def watchtower(palette=None, wood="wood", wood_dark="wood_dark", roof="wood_dark", iron="iron", glow="glow", canvas="canvas"):
    """Lookout watchtower: splayed log legs with X-braces, railed deck, pyramid roof, ladder and a spotlight (5.0 m)."""
    k = Kit(palette)
    g = k.col(glow)
    top, spread = 2.3, 0.92
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sz in corners:
        k.tube("wt_leg", wood, [(sx * spread, 0.0, sz * spread), (sx * (spread - 0.14), 1.2, sz * (spread - 0.14)),
                                (sx * 0.66, top, sz * 0.66)], r=0.085, seg=7, smooth=3, roughness=0.9)
    # X braces on the four sides
    for i in range(4):
        (ax, az), (bx, bz) = corners[i], corners[(i + 1) % 4]
        for s in (-1, 1):
            p0 = (ax * 0.86 if s > 0 else bx * 0.86, 0.25, az * 0.86 if s > 0 else bz * 0.86)
            p1 = (bx * 0.7 if s > 0 else ax * 0.7, 2.05, bz * 0.7 if s > 0 else az * 0.7)
            k.tube("wt_brace", wood_dark, [p0, p1], r=0.045, seg=6, roughness=0.9)
    k.box("wt_deck", wood, 1.9, 0.12, 1.9, at=(0, top, 0), bevel=0.03, roughness=0.88)
    k.box("wt_deck_trim", wood_dark, 2.0, 0.08, 2.0, at=(0, top - 0.04, 0), bevel=0.02, roughness=0.88)
    # railings
    for sx, sz in corners:
        k.box("wt_post", wood_dark, 0.1, 0.95, 0.1, at=(sx * 0.86, top + 0.08, sz * 0.86), bevel=0.02, roughness=0.88)
    for s in (-1, 1):
        for axis in ("x", "z"):
            if axis == "x":
                k.box("wt_rail", wood, 1.78, 0.08, 0.07, at=(0, top + 0.94, s * 0.86), bevel=0.02, roughness=0.88)
                k.box("wt_rail_mid", wood_dark, 1.78, 0.06, 0.05, at=(0, top + 0.5, s * 0.86), bevel=0.015, roughness=0.88)
                for x in (-0.43, 0.0, 0.43):
                    k.box("wt_baluster", wood, 0.055, 0.42, 0.055, at=(x, top + 0.5, s * 0.86), bevel=0.012, roughness=0.88)
            else:
                k.box("wt_rail", wood, 0.07, 0.08, 1.78, at=(s * 0.86, top + 0.94, 0), bevel=0.02, roughness=0.88)
                k.box("wt_rail_mid", wood_dark, 0.05, 0.06, 1.78, at=(s * 0.86, top + 0.5, 0), bevel=0.015, roughness=0.88)
                for z in (-0.43, 0.0, 0.43):
                    k.box("wt_baluster", wood, 0.055, 0.42, 0.055, at=(s * 0.86, top + 0.5, z), bevel=0.012, roughness=0.88)
    # roof: 4 corner posts, pyramid roof, finial
    for sx, sz in corners:
        k.box("wt_roof_post", wood_dark, 0.11, 0.95, 0.11, at=(sx * 0.86, top + 1.02, sz * 0.86), bevel=0.02, roughness=0.88)
    k.box("wt_roof_plate", wood_dark, 2.0, 0.1, 2.0, at=(0, top + 1.95, 0), bevel=0.025, roughness=0.88)
    k.cone("wt_roof", roof, 1.72, 0.95, at=(0, top + 1.98, 0), rot=("y", 45), seg=4, roughness=0.9)
    k.cyl("wt_roof_finial", iron, 0.03, 0.4, at=(0, top + 2.88, 0), seg=6)
    k.sphere("wt_roof_ball", iron, 0.07, at=(0, top + 2.94, 0), subdiv=0, metallic=0.6, roughness=0.5)
    # ladder on the front (+Z)
    for sx in (-0.26, 0.26):
        k.tube("wt_ladder_rail", wood, [(sx, 0.02, 1.34), (sx, 1.2, 1.14), (sx, top + 0.1, 1.0)], r=0.04, seg=6, roughness=0.9)
    for i in range(7):
        t = (i + 0.5) / 7
        y = t * (top + 0.05)
        z = 1.34 - t * 0.34
        k.rod("wt_ladder_rung", wood_dark, 0.03, 0.56, at=(0, y, z), axis="x", seg=6, roughness=0.9)
    # spotlight on the front rail
    k.box("wt_light_housing", "gunmetal", 0.34, 0.26, 0.3, at=(-0.2, top + 1.04, 0.72), bevel=0.06, rot=("x", 14), roughness=0.5,
          metallic=0.4)
    k.cyl("wt_light_lens", glow, 0.115, 0.04, at=(-0.2, top + 1.06, 0.87), rot=("x", 104), seg=12, emissive=g, emissive_strength=3.2)
    k.box("wt_light_mount", iron, 0.08, 0.14, 0.08, at=(-0.2, top + 0.98, 0.8), metallic=0.6, roughness=0.5)
    add_halo(k, (-0.2, top + 1.24, 0.95), radius=0.42, color=glow, alpha=0.22, strength=2.2)
    # tarp tied to one side + bucket
    k.box("wt_tarp", canvas, 0.04, 0.8, 1.3, at=(0.93, top - 0.72, -0.1), rot=("y", 0), bevel=0.02, roughness=0.95)
    k.lathe("wt_bucket", "rust", [(0, 0), (0.14, 0), (0.17, 0.28), (0.155, 0.28), (0.13, 0.03), (0, 0.03)],
            at=(0.5, top + 0.12, 0.45), seg=10, roughness=0.85)
    return k.merge("watchtower")


def wooden_spikes(palette=None, wood="bark", wood_dark="wood_dark", steel=None, rope="rope", iron="iron"):
    """Sharpened-log barricade: five leaning stakes behind two lashed logs (2.1 x 1.32 x 0.82 m)."""
    k = Kit(palette)
    tip = steel or k.shade(wood, 0.22)
    for y in (0.34, 0.72):
        k.rod("spikes_rail", wood, 0.085, 2.05, at=(0, y, 0.02), axis="x", seg=8, roughness=0.95)
    for i in range(5):
        x = -0.82 + i * 0.41
        h = 1.12 - 0.08 * abs(i - 2)
        k.rod("spikes_stake", wood, 0.075, h, at=(x, 0.06 + h * 0.5 * math.cos(math.radians(22)), 0.1 + h * 0.5 * math.sin(math.radians(22))),
              axis="y", rot=("x", 22), seg=7, roughness=0.95)
        ty = 0.06 + h * math.cos(math.radians(22))
        tz = 0.1 + h * math.sin(math.radians(22))
        k.cone("spikes_tip", tip, 0.07, 0.24, at=(x, ty, tz), rot=("x", 22), seg=7, roughness=0.62)
        for y in (0.34, 0.72):
            sy = 0.06 + (y - 0.06) / math.cos(math.radians(22))
            sz = 0.1 + (y - 0.06) * math.tan(math.radians(22))
            k.torus("spikes_lash", rope, 0.088, 0.022, at=(x, sy, sz), rot=("x", 22), seg_major=10, seg_minor=4, roughness=0.92)
    for sx in (-0.9, 0.9):
        k.tube("spikes_brace", wood_dark, [(sx, 0.84, -0.04), (sx * 0.86, 0.02, -0.62)], r=0.055, seg=6, roughness=0.95)
        k.box("spikes_brace_foot", wood_dark, 0.16, 0.08, 0.3, at=(sx * 0.86, 0.0, -0.62), bevel=0.02, roughness=0.95)
    return k.merge("wooden_spikes")


def ritual_altar(palette=None, stone="stone", stone_dark="stone_dark", cloth="blood", gold="gold", wax="wax", bone="bone",
                 glow="ember", arcane="arcane", steel="steel", iron="iron"):
    """Ritual altar: carved stone slab, blood-red runner, skull, dagger, bowl and burning candles under an ember glow (1.45 m)."""
    k = Kit(palette)
    k.box("altar_floor", stone_dark, 2.0, 0.16, 1.1, at=(0, 0, 0), bevel=0.045, roughness=0.94)
    k.box("altar_body", stone, 1.5, 0.72, 0.7, at=(0, 0.16, 0), bevel=0.05, roughness=0.92)
    k.box("altar_top", stone_dark, 1.72, 0.11, 0.86, at=(0, 0.88, 0), bevel=0.04, roughness=0.9)
    for i in range(4):
        x = -0.5 + i * 0.33
        k.box("altar_rune", arcane, 0.05, 0.26, 0.03, at=(x, 0.38, 0.352), rot=("z", (i % 2) * 45), emissive=k.col(arcane),
              emissive_strength=2.2)
    # runner cloth over the top and down the front
    k.box("altar_cloth", cloth, 0.46, 0.025, 0.88, at=(0, 0.99, 0), bevel=0.008, roughness=0.9)
    k.box("altar_cloth_front", cloth, 0.46, 0.52, 0.025, at=(0, 0.5, 0.445), rot=("x", -6), bevel=0.008, roughness=0.9)
    k.box("altar_cloth_trim", gold, 0.47, 0.035, 0.03, at=(0, 0.5, 0.46), rot=("x", -6), roughness=0.55, metallic=0.5)
    # skull
    k.sphere("altar_skull", bone, 0.115, at=(-0.38, 1.06, 0.06), subdiv=1, scale=(1.0, 1.05, 1.12), roughness=0.7)
    k.box("altar_jaw", bone, 0.15, 0.08, 0.13, at=(-0.38, 0.96, 0.09), bevel=0.03, roughness=0.7)
    for sx in (-0.042, 0.042):
        k.sphere("altar_eye_socket", "void", 0.032, at=(-0.38 + sx, 1.075, 0.165), subdiv=0)
    k.sphere("altar_ember_eye", glow, 0.016, at=(-0.38, 1.07, 0.18), subdiv=0, emissive=k.col(glow), emissive_strength=3.2)
    # bowl + dagger
    k.lathe("altar_bowl", iron, [(0, 0), (0.08, 0), (0.13, 0.05), (0.16, 0.11), (0.14, 0.11), (0.1, 0.06),
                                 (0, 0.05)], at=(0.34, 1.0, 0.1), seg=10, roughness=0.5, metallic=0.6)
    k.cyl("altar_bowl_glow", arcane, 0.11, 0.015, at=(0.34, 1.105, 0.1), seg=10, roughness=0.1, emissive=k.col(arcane),
          emissive_strength=2.6)
    k.box("altar_dagger_blade", steel, 0.035, 0.012, 0.3, at=(0.05, 1.02, 0.2), rot=("y", 18), bevel=0.008, center=True,
          roughness=0.25, metallic=0.9)
    k.box("altar_dagger_guard", gold, 0.12, 0.025, 0.035, at=(-0.095, 1.03, 0.05), rot=("y", 18), bevel=0.01, center=True,
          metallic=0.85, roughness=0.35)
    k.rod("altar_dagger_grip", "leather", 0.02, 0.12, at=(-0.17, 1.035, 0.02), axis="z", rot=("y", 18), seg=7, roughness=0.85)
    # candles
    for x, z, h in ((-0.68, 0.25, 0.2), (-0.56, -0.2, 0.3), (0.62, -0.22, 0.24), (0.68, 0.25, 0.16), (0.16, -0.28, 0.34)):
        k.cyl("altar_candle", wax, 0.038, h, at=(x, 0.99, z), seg=8, bevel=0.01, roughness=0.85)
        add_flame(k, (x, 0.99 + h, z), height=0.1, width=0.034, strength=3.2, seg=5)
        k.sphere("altar_wax", wax, 0.05, at=(x + 0.02, 1.0, z), subdiv=0, scale=(1.3, 0.3, 1.0), roughness=0.85)
    add_halo(k, (0.0, 1.62, 0.05), radius=0.4, color=arcane, alpha=0.16, strength=2.0)
    return k.merge("ritual_altar")


def candle_cluster(palette=None, wax="wax", wax_red="red", glow="glow", ember="ember"):
    """Cluster of seven melted candles of different heights with wax pools and flickering flames (0.5 m)."""
    k = Kit(palette)
    for x, z, r in ((0.0, 0.0, 0.2), (0.13, 0.08, 0.13), (-0.12, 0.06, 0.14), (0.02, -0.14, 0.12)):
        k.sphere("candle_pool", wax, r, at=(x, r * 0.13 + 0.004, z), subdiv=1, scale=(1.15, 0.13, 1.05), roughness=0.75)
    candles = [(0.0, 0.02, 0.34, 0.05, wax), (0.14, 0.07, 0.2, 0.042, wax_red), (-0.13, 0.04, 0.26, 0.045, wax),
               (-0.02, -0.15, 0.16, 0.04, wax), (0.09, -0.09, 0.1, 0.036, wax_red), (-0.08, -0.06, 0.13, 0.034, wax),
               (0.2, -0.04, 0.08, 0.032, wax)]
    for x, z, h, r, col in candles:
        k.cyl("candle", col, r, h, at=(x, 0.01, z), seg=9, bevel=0.012, roughness=0.8)
        # drips
        for a in (0.6, 2.8, 4.4):
            k.sphere("candle_drip", col, r * 0.42, at=(x + math.cos(a) * r * 0.9, 0.01 + h * 0.72, z + math.sin(a) * r * 0.9), subdiv=0,
                     scale=(1.0, 2.2, 1.0), roughness=0.75)
        k.cyl("candle_wick", "dark", 0.008, 0.03, at=(x, 0.01 + h - 0.005, z), seg=4, roughness=0.9)
        add_flame(k, (x, 0.01 + h + 0.015, z), height=0.075 + h * 0.14, width=0.028 + r * 0.15, strength=3.2, seg=5)
    add_halo(k, (0, 0.36, 0), radius=0.3, color=glow, alpha=0.2, strength=2.0)
    return k.merge("candle_cluster")


def hanging_cage(palette=None, wood="wood_dark", iron="iron", steel="steel", bone="bone", rust="rust", stone="stone_dark"):
    """Gibbet post with a chained iron cage holding a skull (2.75 m)."""
    k = Kit(palette)
    k.lathe("cage_base", stone, [(0, 0), (0.28, 0), (0.26, 0.14), (0.16, 0.24), (0, 0.24)], seg=9, roughness=0.93)
    k.box("cage_post", wood, 0.15, 2.45, 0.15, at=(0, 0.2, 0), bevel=0.03, roughness=0.9)
    k.box("cage_arm", wood, 1.0, 0.12, 0.12, at=(0.02, 2.5, 0), bevel=0.03, roughness=0.9)
    k.tube("cage_brace", k.shade(k.col(wood), -0.1), [(0.04, 2.0, 0), (0.3, 2.28, 0), (0.56, 2.5, 0)], r=0.04, seg=6, smooth=3,
           roughness=0.9)
    for y in (0.5, 2.1):
        k.torus("cage_post_band", iron, 0.11, 0.025, at=(0, y, 0), seg_major=10, seg_minor=4, metallic=0.55, roughness=0.55)
    cx = 0.64
    # chain links
    for i in range(4):
        k.torus("cage_link", iron, 0.05, 0.016, at=(cx, 2.3 - i * 0.085, 0), rot=[("x", 90), ("z", 90 * (i % 2))], seg_major=10,
                seg_minor=4, metallic=0.55, roughness=0.55)
    top_y, bot_y = 1.79, 1.02
    k.torus("cage_top_ring", iron, 0.25, 0.035, at=(cx, top_y, 0), seg_major=14, seg_minor=5, metallic=0.55, roughness=0.55)
    k.torus("cage_bottom_ring", iron, 0.26, 0.04, at=(cx, bot_y, 0), seg_major=14, seg_minor=5, metallic=0.55, roughness=0.55)
    k.cone("cage_cap", iron, 0.28, 0.2, at=(cx, top_y + 0.03, 0), seg=12, metallic=0.55, roughness=0.55)
    k.cyl("cage_floor", iron, 0.25, 0.04, at=(cx, bot_y - 0.06, 0), seg=12, metallic=0.55, roughness=0.55)
    for i in range(8):
        a = TAU * i / 8
        x, z = cx + math.cos(a) * 0.25, math.sin(a) * 0.25
        k.rod("cage_bar", iron, 0.018, top_y - bot_y + 0.04, at=(x, (top_y + bot_y) / 2, z), axis="y", seg=5, metallic=0.55,
              roughness=0.55)
        k.sphere("cage_rust", rust, 0.05, at=(x, bot_y + 0.12 + 0.3 * (i % 3), z), subdiv=0, scale=(0.6, 1.4, 0.6), roughness=0.95)
    # skull + bone inside
    k.sphere("cage_skull", bone, 0.115, at=(cx + 0.03, bot_y + 0.14, 0.03), subdiv=1, scale=(1.0, 1.05, 1.1), roughness=0.7)
    k.box("cage_jaw", bone, 0.14, 0.07, 0.12, at=(cx + 0.03, bot_y + 0.05, 0.06), bevel=0.025, roughness=0.7)
    for sx in (-0.04, 0.04):
        k.sphere("cage_eye", "void", 0.03, at=(cx + 0.03 + sx, bot_y + 0.155, 0.135), subdiv=0)
    k.rod("cage_bone", bone, 0.022, 0.3, at=(cx - 0.08, bot_y + 0.04, -0.02), axis="x", rot=("y", 35), seg=6, roughness=0.75)
    return k.merge("hanging_cage")


# ------------------------------------------------------------- fx / pickups ----

def rune_circle(palette=None, arcane="arcane", glow="glow", red="red", radius=1.2):
    """Glowing ritual circle on the floor: translucent discs, double ring, hexagram, 12 runes and 4 ember nodes (2.6 m)."""
    k = Kit(palette)
    a_col = k.col(arcane)
    R = radius
    k.fx(disc(R + 0.06, 30), "rune_disc", arcane, at=(0, 0.012, 0), alpha=0.16, strength=2.0)
    k.fx(disc(R * 0.86, 26), "rune_disc", arcane, at=(0, 0.016, 0), alpha=0.1, strength=1.6)
    k.fx(disc(R * 0.36, 20), "rune_disc", glow, at=(0, 0.02, 0), alpha=0.2, strength=2.2)
    k.torus("rune_ring", arcane, R, 0.028, at=(0, 0.035, 0), seg_major=36, seg_minor=5, roughness=0.2, emissive=a_col,
            emissive_strength=3.0)
    k.torus("rune_ring_inner", arcane, R * 0.86, 0.018, at=(0, 0.03, 0), seg_major=30, seg_minor=4, roughness=0.2, emissive=a_col,
            emissive_strength=2.6)
    k.torus("rune_ring_core", glow, R * 0.36, 0.022, at=(0, 0.035, 0), seg_major=20, seg_minor=5, roughness=0.2,
            emissive=k.col(glow), emissive_strength=2.8)
    # hexagram (two overlapping triangles) inscribed between the inner and outer rings
    rr = R * 0.82
    for tri in range(2):
        pts = [(rr * math.cos(TAU * i / 3 + tri * math.pi / 3 + math.pi / 2), rr * math.sin(TAU * i / 3 + tri * math.pi / 3 + math.pi / 2))
               for i in range(3)]
        for i in range(3):
            (x1, z1), (x2, z2) = pts[i], pts[(i + 1) % 3]
            ln = math.hypot(x2 - x1, z2 - z1)
            ang = math.degrees(math.atan2(z2 - z1, x2 - x1))
            k.box("rune_line", arcane, 0.045, 0.02, ln, at=((x1 + x2) / 2, 0.03, (z1 + z2) / 2), rot=("y", -ang), roughness=0.2,
                  emissive=a_col, emissive_strength=2.6)
    # twelve glyph marks around the outer ring
    for i in range(12):
        a = TAU * i / 12 + 0.13
        x, z = math.cos(a) * R * 0.93, math.sin(a) * R * 0.93
        if i % 2:
            k.box("rune_glyph", glow, 0.05, 0.022, 0.16, at=(x, 0.035, z), rot=("y", -math.degrees(a)), emissive=k.col(glow),
                  emissive_strength=2.8)
        else:
            k.box("rune_glyph", glow, 0.11, 0.022, 0.11, at=(x, 0.035, z), rot=("y", -math.degrees(a) + 45), emissive=k.col(glow),
                  emissive_strength=2.8)
            k.box("rune_glyph_cut", arcane, 0.06, 0.024, 0.05, at=(x, 0.036, z), rot=("y", -math.degrees(a)), emissive=a_col,
                  emissive_strength=2.2)
    # four ember nodes
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        x, z = math.cos(a) * R * 0.7, math.sin(a) * R * 0.7
        k.cyl("rune_node", red, 0.07, 0.16, at=(x, 0.02, z), seg=8, bevel=0.025, roughness=0.85)
        add_flame(k, (x, 0.19, z), height=0.18, width=0.06, strength=3.2, seg=5)
    add_halo(k, (0, R * 0.75, 0), radius=R * 0.75, color=arcane, alpha=0.14, vertical=False, strength=1.8)
    return k.merge("rune_circle")


def flashlight(palette=None, body="gunmetal", steel="steel", grip="dark", glow="glow", hazard="hazard"):
    """Heavy-duty flashlight standing on its tail cap: knurled grip, flared head with glowing lens and wrist strap (0.44 m)."""
    k = Kit(palette)
    g = k.col(glow)
    k.cyl("torch_cap", grip, 0.045, 0.04, at=(0, 0, 0), seg=12, bevel=0.012, roughness=0.8)
    k.cyl("torch_body", body, 0.038, 0.2, at=(0, 0.04, 0), seg=12, roughness=0.42, metallic=0.6)
    for y in (0.06, 0.085, 0.11, 0.135, 0.16):
        k.torus("torch_knurl", grip, 0.04, 0.008, at=(0, y, 0), seg_major=12, seg_minor=4, roughness=0.85)
    k.box("torch_switch", hazard, 0.03, 0.07, 0.035, at=(0, 0.17, 0.036), bevel=0.012, roughness=0.5)
    k.lathe("torch_head", steel, [(0, 0), (0.042, 0), (0.05, 0.02), (0.068, 0.09), (0.062, 0.1), (0.074, 0.112), (0.058, 0.112),
                                  (0.03, 0.04), (0, 0.04)], at=(0, 0.24, 0), seg=14, metallic=0.75, roughness=0.35)
    k.cyl("torch_lens", glow, 0.055, 0.012, at=(0, 0.341, 0), seg=14, roughness=0.1, emissive=g, emissive_strength=3.2)
    k.torus("torch_head_ring", grip, 0.069, 0.012, at=(0, 0.345, 0), seg_major=14, seg_minor=4, roughness=0.6)
    k.tube("torch_strap", "rope", [(0.04, 0.05, 0), (0.09, 0.07, 0.03), (0.1, 0.03, 0.04), (0.06, 0.01, 0.02)], r=0.008, seg=5,
           smooth=3, roughness=0.9)
    add_halo(k, (0, 0.56, 0), radius=0.2, color=glow, alpha=0.22, strength=2.2)
    return k.merge("flashlight")


def iron_fence(palette=None, stone="stone", stone_dark="stone_dark", iron="iron", steel="steel", rust="rust", moss="moss"):
    """Wrought-iron fence segment between two capped stone posts: spear-tipped bars, rails and scrolls (2.3 x 1.8 m)."""
    k = Kit(palette)
    for sx in (-1, 1):
        k.box("fence_post", stone, 0.28, 1.42, 0.28, at=(sx * 1.0, 0, 0), bevel=0.04, roughness=0.93)
        k.box("fence_post_base", stone_dark, 0.36, 0.16, 0.36, at=(sx * 1.0, 0, 0), bevel=0.04, roughness=0.93)
        k.cone("fence_post_cap", stone_dark, 0.24, 0.24, at=(sx * 1.0, 1.42, 0), rot=("y", 45), seg=4, roughness=0.93)
        k.sphere("fence_post_ball", stone, 0.07, at=(sx * 1.0, 1.68, 0), subdiv=0, roughness=0.9)
    for y in (0.32, 1.08):
        k.rod("fence_rail", iron, 0.03, 1.74, at=(0, y, 0), axis="x", seg=6, metallic=0.55, roughness=0.55)
    for i in range(8):
        x = -0.77 + i * 0.22
        k.rod("fence_bar", iron, 0.022, 1.36, at=(x, 0.8, 0), axis="y", seg=6, metallic=0.55, roughness=0.55)
        k.cone("fence_spear", steel, 0.045, 0.17, at=(x, 1.48, 0), seg=5, metallic=0.6, roughness=0.5)
        if i in (0, 3, 4, 7):
            k.torus("fence_rust", rust, 0.03, 0.012, at=(x, 0.32, 0), seg_major=8, seg_minor=4, roughness=0.95)
    for x in (-0.55, 0.0, 0.55):
        k.torus("fence_scroll", iron, 0.09, 0.02, at=(x, 0.7, 0), rot=("x", 90), seg_major=12, seg_minor=4, metallic=0.55, roughness=0.55)
        k.torus("fence_scroll", iron, 0.055, 0.016, at=(x + 0.11, 0.74, 0), rot=("x", 90), seg_major=10, seg_minor=4, metallic=0.55,
                roughness=0.55)
    for sx, y in ((-1, 0.18), (1, 1.2)):
        k.sphere("fence_moss", moss, 0.15, at=(sx * 1.0, y, 0.1), subdiv=0, scale=(1.0, 0.7, 0.8), roughness=0.95)
    return k.merge("iron_fence")


PROPS_HORROR = {
    "dead_tree": dead_tree, "gravestone": gravestone, "mausoleum": mausoleum, "horror_lamp": horror_lamp,
    "vault_door": vault_door, "locker": locker, "hospital_bed": hospital_bed, "generator": generator,
    "workbench": workbench, "tent": tent, "watchtower": watchtower, "wooden_spikes": wooden_spikes,
    "ritual_altar": ritual_altar, "candle_cluster": candle_cluster, "hanging_cage": hanging_cage,
    "rune_circle": rune_circle, "flashlight": flashlight, "iron_fence": iron_fence,
}
