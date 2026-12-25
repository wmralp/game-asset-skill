"""Puzzle-game props: interactive devices, mechanism pieces, logic tiles and shape pieces.

Colour-coded so gameplay reads at a glance: gold = neutral mechanism, glow = active,
red/teal = locked/unlocked pairs. Y up, metres, pivot at the base centre, front = +Z.
"""
import math

from .props import Kit, add_halo
from .mesh import (gear_outline, rounded_rect_outline, ngon_outline, star_outline, heart_outline, circle_outline,
                   leaf_outline, disc, quad)

TAU = 2 * math.pi


def _shape_outline(shape, size):
    """Centred 2D outline for a puzzle shape, roughly `size` across."""
    s = size
    if shape == "triangle":
        return ngon_outline(s * 0.58, 3, math.pi / 2)
    if shape == "diamond":
        return ngon_outline(s * 0.58, 4, 0.0)
    if shape == "hexagon":
        return ngon_outline(s * 0.55, 6, math.pi / 6)
    if shape == "pentagon":
        return ngon_outline(s * 0.56, 5, math.pi / 2)
    if shape == "circle":
        return circle_outline(s * 0.5, 22)
    if shape == "square":
        return rounded_rect_outline(s * 0.84, s * 0.84, s * 0.1, 3)
    if shape == "star":
        return star_outline(s * 0.58, 5, 0.46)
    if shape == "heart":
        return heart_outline(s * 0.62, 28)
    if shape == "gear":
        return gear_outline(s * 0.56, 9, 0.76)
    if shape == "leaf":
        raw = leaf_outline(s, s * 0.56, 10)
    elif shape == "cross":
        a, b = s * 0.17, s * 0.5
        raw = [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a)]
    else:
        raw = ngon_outline(s * 0.55, 6, math.pi / 6)
    xs = [p[0] for p in raw]
    ys = [p[1] for p in raw]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [(x - cx, y - cy) for x, y in raw]


def _shard(k, mat, color, r, h, at=(0, 0, 0), rot=None, seg=6, strength=2.2):
    prof = [(0.0, 0.0), (r * 0.74, 0.0), (r, h * 0.3), (r * 0.8, h * 0.72), (0.0, h)]
    k.lathe(mat, color, prof, at=at, rot=rot, seg=seg, roughness=0.1, metallic=0.05, emissive=k.col(color),
            emissive_strength=strength)


# ------------------------------------------------------------ floor devices ----

def pressure_plate(palette=None, base="stone", stone_dark="stone_dark", plate="gold", glow="glow", accent="teal",
                   size=1.2, pressed=False):
    """Square step plate with a bevelled pad, glowing corner trim, chevrons and four corner bolts (1.2 m)."""
    k = Kit(palette)
    s = size
    h = 0.07
    k.box("plate_base", stone_dark, s, h, s, at=(0, 0, 0), bevel=s * 0.035, roughness=0.9)
    k.box("plate_rim", base, s * 0.84, 0.05, s * 0.84, at=(0, h, 0), bevel=s * 0.03, roughness=0.85)
    pad_h = 0.035 if pressed else 0.085
    k.box("plate_pad", plate, s * 0.66, pad_h, s * 0.66, at=(0, h + 0.045, 0), bevel=s * 0.05, roughness=0.38, metallic=0.65)
    # glowing inlay frame on the pad top
    top = h + 0.045 + pad_h + 0.004
    for sx in (-1, 1):
        k.box("plate_glow", glow, s * 0.52, 0.014, 0.045, at=(0, top, sx * s * 0.25), emissive=k.col(glow),
              emissive_strength=2.8 if not pressed else 3.4, roughness=0.3)
        k.box("plate_glow", glow, 0.045, 0.014, s * 0.5, at=(sx * s * 0.25, top, 0), emissive=k.col(glow),
              emissive_strength=2.8 if not pressed else 3.4, roughness=0.3)
    # centre diamond glyph
    k.box("plate_glyph", accent, s * 0.2, 0.02, s * 0.2, at=(0, top, 0), rot=("y", 45), bevel=0.012, emissive=k.col(accent),
          emissive_strength=3.0, roughness=0.25)
    k.sphere("plate_core", "cream", s * 0.055, at=(0, top + 0.02, 0), subdiv=0, emissive=k.col(accent),
             emissive_strength=3.2, roughness=0.15)
    # corner trim wedges + bolts
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("plate_trim", glow, s * 0.13, 0.022, s * 0.13, at=(sx * s * 0.405, h + 0.03, sz * s * 0.405), rot=("y", 45),
                  emissive=k.col(glow), emissive_strength=2.4, roughness=0.3)
            k.cyl("plate_bolt", "steel", s * 0.032, 0.022, at=(sx * s * 0.385, h + 0.04, sz * s * 0.385), seg=6, metallic=0.8,
                  roughness=0.35)
    add_halo(k, (0, top + 0.1, 0), radius=s * 0.24, color=accent, alpha=0.14, strength=1.8)
    return k.merge("pressure_plate")


def big_button(palette=None, base="stone_dark", metal="steel", button="red", gold="gold", glow="glow"):
    """Chunky arcade-style floor button: octagonal pedestal, domed push cap on a spring neck, glowing ring (0.72 m)."""
    k = Kit(palette)
    prof = [(0, 0), (0.36, 0), (0.36, 0.06), (0.3, 0.13), (0.26, 0.22), (0.28, 0.26), (0, 0.26)]
    k.lathe("button_base", base, prof, seg=8, phase=22.5, roughness=0.7, metallic=0.25)
    k.torus("button_ring", glow, 0.255, 0.03, at=(0, 0.27, 0), seg_major=20, seg_minor=6, emissive=k.col(glow),
            emissive_strength=3.0, roughness=0.2)
    k.cyl("button_neck", metal, 0.15, 0.07, at=(0, 0.24, 0), seg=12, bevel=0.02, metallic=0.75, roughness=0.4)
    # domed cap: lathe profile with a soft top
    cap = [(0, 0), (0.2, 0), (0.215, 0.03), (0.2, 0.075), (0.15, 0.125), (0.08, 0.155), (0, 0.165)]
    k.lathe("button_cap", button, cap, at=(0, 0.3, 0), seg=16, roughness=0.28, metallic=0.1)
    k.torus("button_collar", gold, 0.21, 0.022, at=(0, 0.32, 0), seg_major=18, seg_minor=5, metallic=0.85, roughness=0.3)
    # highlight dome + arrow marks
    k.sphere("button_shine", k.shade(k.col(button), 0.25), 0.075, at=(-0.07, 0.45, 0.06), subdiv=0, scale=(1.0, 0.45, 1.0),
             roughness=0.15, emissive=k.col(button), emissive_strength=0.8)
    for a in (0, 90, 180, 270):
        x, z = math.cos(math.radians(a)) * 0.24, math.sin(math.radians(a)) * 0.24
        k.box("button_mark", gold, 0.07, 0.012, 0.03, at=(x, 0.263, z), rot=("y", -a + 90), center=True, roughness=0.4,
              metallic=0.8)
    for a in (45, 135, 225, 315):
        k.cyl("button_bolt", metal, 0.022, 0.02, at=(math.cos(math.radians(a)) * 0.31, 0.12, math.sin(math.radians(a)) * 0.31),
              seg=6, metallic=0.8, roughness=0.35)
    add_halo(k, (0, 0.5, 0), radius=0.34, color=button, alpha=0.16, strength=2.0)
    return k.merge("big_button")


def goal_pad(palette=None, base="stone_dark", stone="stone", gold="gold", glow="green", accent="glow", rune="teal",
             radius=0.95):
    """Goal zone: round dais with glowing target discs, inward chevrons, four marker pylons and a floating ring (0.9 m)."""
    k = Kit(palette)
    R = radius
    g = k.col(glow)
    prof = [(0, 0), (R, 0), (R, 0.07), (R * 0.94, 0.12), (R * 0.82, 0.15), (0, 0.15)]
    k.lathe("goal_base", base, prof, seg=20, roughness=0.85)
    k.fx(disc(R * 0.76, 28), "goal_glow", glow, at=(0, 0.158, 0), alpha=0.34, strength=2.2)
    k.torus("goal_ring_outer", gold, R * 0.86, 0.035, at=(0, 0.15, 0), seg_major=24, seg_minor=6, metallic=0.85, roughness=0.32)
    k.torus("goal_ring_mid", glow, R * 0.66, 0.024, at=(0, 0.165, 0), seg_major=24, seg_minor=5, emissive=g, emissive_strength=3.0,
            roughness=0.2)
    k.torus("goal_ring_core", accent, R * 0.3, 0.026, at=(0, 0.165, 0), seg_major=18, seg_minor=5, emissive=k.col(accent),
            emissive_strength=3.0, roughness=0.2)
    # inward pointing chevrons
    for i in range(8):
        a = TAU * i / 8
        cx, cz = math.cos(a) * R * 0.48, math.sin(a) * R * 0.48
        for s in (-1, 1):
            ox, oz = -math.sin(a) * s * 0.065, math.cos(a) * s * 0.065
            k.box("goal_chevron", glow, 0.2, 0.018, 0.05, at=(cx + ox * 0.85, 0.166, cz + oz * 0.85),
                  rot=("y", -math.degrees(a) + 180 + s * 36), emissive=g, emissive_strength=3.0, roughness=0.25)
    # four marker pylons on the rim
    for a in (45, 135, 225, 315):
        cx, cz = math.cos(math.radians(a)) * R * 0.86, math.sin(math.radians(a)) * R * 0.86
        k.box("goal_pylon", stone, 0.13, 0.3, 0.13, at=(cx, 0.1, cz), rot=("y", -a), bevel=0.03, roughness=0.8)
        k.box("goal_pylon_cap", gold, 0.16, 0.045, 0.16, at=(cx, 0.4, cz), rot=("y", -a), bevel=0.015, metallic=0.85,
              roughness=0.32)
        k.sphere("goal_pylon_light", glow, 0.055, at=(cx, 0.48, cz), subdiv=0, emissive=g, emissive_strength=3.2)
    # floating ring
    k.torus("goal_float_ring", gold, R * 0.34, 0.032, at=(0, 0.66, 0), seg_major=20, seg_minor=6, metallic=0.85, roughness=0.3)
    k.torus("goal_float_ring_glow", rune, R * 0.34, 0.016, at=(0, 0.66, 0), seg_major=20, seg_minor=4, emissive=k.col(rune),
            emissive_strength=3.0)
    add_halo(k, (0, 0.66, 0), radius=R * 0.5, color=glow, alpha=0.18, strength=2.0)
    return k.merge("goal_pad")


def weighted_cube(palette=None, stone="stone", stone_dark="stone_dark", metal="steel", gold="gold", glow="glow",
                  rune="arcane", size=0.62):
    """Heavy stone cube with steel edge brackets, glowing runes on every face and a gold carry ring on top."""
    k = Kit(palette)
    s = size
    r = k.col(rune)
    k.box("cube_body", stone, s, s, s, at=(0, 0, 0), bevel=s * 0.07, roughness=0.88)
    k.box("cube_core_band", stone_dark, s * 1.015, s * 0.16, s * 1.015, at=(0, s * 0.42, 0), bevel=s * 0.02, roughness=0.86)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("cube_bracket", metal, s * 0.13, s * 1.02, s * 0.13, at=(sx * (s / 2 - s * 0.03), 0, sz * (s / 2 - s * 0.03)),
                  bevel=s * 0.03, metallic=0.75, roughness=0.4)
            k.box("cube_foot", metal, s * 0.2, s * 0.07, s * 0.2, at=(sx * (s / 2 - s * 0.06), 0, sz * (s / 2 - s * 0.06)),
                  bevel=s * 0.02, metallic=0.75, roughness=0.4)
            k.box("cube_top", metal, s * 0.2, s * 0.07, s * 0.2, at=(sx * (s / 2 - s * 0.06), s - s * 0.07, sz * (s / 2 - s * 0.06)),
                  bevel=s * 0.02, metallic=0.75, roughness=0.4)
    # glowing runes: one on each side wall and one on the top
    for a in (0, 90, 180, 270):
        cx, cz = math.sin(math.radians(a)) * (s / 2 + 0.004), math.cos(math.radians(a)) * (s / 2 + 0.004)
        k.box("cube_rune", rune, s * 0.2, s * 0.2, 0.025, at=(cx, s * 0.5, cz), rot=[("y", a), ("z", 45)], center=True,
              bevel=0.012, emissive=r, emissive_strength=2.8, roughness=0.2)
        k.box("cube_rune_core", glow, s * 0.085, s * 0.085, 0.03, at=(cx * 1.02, s * 0.5, cz * 1.02), rot=[("y", a), ("z", 45)],
              center=True, emissive=k.col(glow), emissive_strength=3.2, roughness=0.2)
    k.box("cube_rune_top", rune, s * 0.3, 0.025, s * 0.3, at=(0, s - 0.01, 0), rot=("y", 45), bevel=0.012, emissive=r,
          emissive_strength=2.8, roughness=0.2)
    # carry ring on top
    k.torus("cube_ring_mount", gold, s * 0.14, s * 0.028, at=(0, s + 0.03, 0), seg_major=14, seg_minor=5, metallic=0.85,
            roughness=0.32)
    k.torus("cube_ring", gold, s * 0.19, s * 0.032, at=(0, s + 0.16, 0), rot=("x", 90), seg_major=18, seg_minor=6, metallic=0.85,
            roughness=0.32)
    return k.merge("weighted_cube")


# ---------------------------------------------------------------- mechanisms ----

def lever(palette=None, stone="stone_dark", metal="steel", wood="wood", gold="gold", handle="red", glow="glow",
          pulled=False, tilt=34.0):
    """Wall/floor switch lever: bolted stone housing, steel fork, wooden arm with glowing ruby knob (0.95 m)."""
    k = Kit(palette)
    k.box("lever_base", stone, 0.56, 0.16, 0.46, at=(0, 0, 0), bevel=0.04, roughness=0.88)
    k.box("lever_housing", k.shade(k.col(stone), 0.08), 0.36, 0.32, 0.3, at=(0, 0.16, 0), bevel=0.045, roughness=0.85)
    k.box("lever_plate", gold, 0.26, 0.1, 0.035, at=(0, 0.27, 0.155), bevel=0.02, metallic=0.82, roughness=0.35)
    k.box("lever_slot", "void", 0.2, 0.035, 0.02, at=(0, 0.32, 0.172), bevel=0.008, roughness=0.7)
    for sx in (-1, 1):
        k.box("lever_fork", metal, 0.06, 0.3, 0.12, at=(sx * 0.135, 0.44, 0), bevel=0.02, metallic=0.75, roughness=0.4)
        k.sphere("lever_bolt", metal, 0.03, at=(sx * 0.21, 0.14, 0.17), subdiv=0, metallic=0.8, roughness=0.35)
        k.sphere("lever_bolt", metal, 0.03, at=(sx * 0.21, 0.14, -0.17), subdiv=0, metallic=0.8, roughness=0.35)
    pivot_y = 0.58
    k.rod("lever_axle", metal, 0.045, 0.38, at=(0, pivot_y, 0), axis="x", seg=10, metallic=0.8, roughness=0.35)
    for sx in (-1, 1):
        k.cyl("lever_axle_cap", gold, 0.065, 0.03, at=(sx * 0.19 - 0.015, pivot_y, 0), rot=("z", sx * 90), seg=10, metallic=0.85,
              roughness=0.32)
    # arm swings toward +Z (forward = pulled)
    ang = -tilt if pulled else tilt
    arm_len = 0.58
    k.rod("lever_arm", wood, 0.042, arm_len, at=(0, pivot_y - math.cos(math.radians(ang)) * arm_len * 0.5,
                                                  math.sin(math.radians(ang)) * arm_len * 0.5),
          axis="y", rot=("x", -ang), seg=9, roughness=0.72)
    knob_y = pivot_y - math.cos(math.radians(ang)) * arm_len
    knob_z = math.sin(math.radians(ang)) * arm_len
    k.sphere("lever_knob", handle, 0.085, at=(0, knob_y, knob_z), subdiv=1, roughness=0.28, emissive=k.col(handle),
             emissive_strength=1.2)
    k.torus("lever_knob_band", gold, 0.06, 0.018, at=(0, pivot_y - math.cos(math.radians(ang)) * arm_len * 0.74,
                                                      math.sin(math.radians(ang)) * arm_len * 0.74),
            rot=("x", -ang + 90), seg_major=10, seg_minor=4, metallic=0.85, roughness=0.32)
    # two status lamps (lit one depends on state)
    for sx, on in ((-1, pulled), (1, not pulled)):
        col = "green" if on else "red"
        k.sphere("lever_lamp", col, 0.04, at=(sx * 0.13, 0.24, 0.16), subdiv=0, emissive=k.col(col),
                 emissive_strength=3.2 if on else 0.5, roughness=0.2)
    add_halo(k, (sx * 0.13, 0.24, 0.2), radius=0.14, color="green" if pulled else "red", alpha=0.16, strength=1.8)
    return k.merge("lever")


def gear(palette=None, metal="steel", iron="iron", gold="gold", glow="glow", teeth=12, radius=0.45, thick=0.14,
          stand=True):
    """Upright cog wheel on an axle: bevelled teeth, gold hub, six spokes and a glowing axle gem (0.95 m)."""
    k = Kit(palette)
    r = radius
    cy = 0.1 + r
    k.prism("gear_teeth", metal, gear_outline(r, teeth, 0.78), thick, at=(0, cy, 0), bevel=thick * 0.22, roughness=0.4,
            metallic=0.85)
    k.torus("gear_rim_inner", iron, r * 0.62, thick * 0.3, at=(0, cy, 0), rot=("x", 90), seg_major=22, seg_minor=6, roughness=0.5,
            metallic=0.7)
    for i in range(6):
        a = TAU * i / 6 + 0.26
        k.box("gear_spoke", iron, r * 0.5, r * 0.12, thick * 0.62, at=(math.cos(a) * r * 0.36, cy + math.sin(a) * r * 0.36, 0),
              rot=("z", math.degrees(a)), center=True, bevel=0.015, roughness=0.5, metallic=0.7)
    k.rod("gear_hub", gold, r * 0.3, thick + 0.06, at=(0, cy, 0), axis="z", seg=16, bevel=0.025, metallic=0.85, roughness=0.32)
    k.rod("gear_hub_inner", iron, r * 0.17, thick + 0.1, at=(0, cy, 0), axis="z", seg=12, bevel=0.02, metallic=0.7, roughness=0.45)
    for sx in (-1, 1):
        k.sphere("gear_hub_gem", glow, r * 0.09, at=(0, cy, sx * (thick / 2 + 0.055)), subdiv=0, emissive=k.col(glow),
                 emissive_strength=3.0, roughness=0.15)
        for i in range(6):
            a = TAU * i / 6
            k.sphere("gear_rivet", gold, r * 0.045, at=(math.cos(a) * r * 0.74, cy + math.sin(a) * r * 0.74, sx * (thick / 2)),
                     subdiv=0, metallic=0.85, roughness=0.32)
    if stand:
        k.box("gear_base", "stone_dark", r * 2.1, 0.1, thick + 0.42, at=(0, 0, 0), bevel=0.035, roughness=0.88)
        for sx in (-1, 1):
            k.tube("gear_strut", iron, [(sx * r * 0.78, 0.1, 0), (sx * r * 0.42, cy * 0.55, 0), (sx * r * 0.14, cy, 0)],
                   r=0.04, seg=6, smooth=3, roughness=0.5, metallic=0.7)
    else:
        k.rod("gear_axle", iron, r * 0.09, thick + 0.5, at=(0, cy, 0), axis="z", seg=10, metallic=0.7, roughness=0.45)
    add_halo(k, (0, cy, 0), radius=r * 0.62, color=glow, alpha=0.1, strength=1.6)
    return k.merge("gear")


def puzzle_lock(palette=None, stone="stone_dark", metal="steel", gold="gold", glow="glow", rune="arcane", red="red",
                green="green"):
    """Dial lock panel: dark slab, three concentric gold/steel/arcane rings with notches, keyhole, status lamps (0.95 m)."""
    k = Kit(palette)
    k.box("lock_plinth", stone, 0.86, 0.1, 0.36, at=(0, 0, 0), bevel=0.03, roughness=0.88)
    k.box("lock_slab", "dark", 0.74, 0.86, 0.13, at=(0, 0.1, 0), bevel=0.04, roughness=0.62)
    # gold frame bars
    for sx in (-1, 1):
        k.box("lock_frame", gold, 0.07, 0.9, 0.17, at=(sx * 0.345, 0.08, 0), bevel=0.022, metallic=0.82, roughness=0.35)
    for y in (0.08, 0.9):
        k.box("lock_frame", gold, 0.76, 0.07, 0.17, at=(0, y, 0), bevel=0.022, metallic=0.82, roughness=0.35)
    cy, cz = 0.52, 0.075
    # three dial rings
    k.torus("lock_ring_outer", gold, 0.29, 0.032, at=(0, cy, cz), rot=("x", 90), seg_major=26, seg_minor=6, metallic=0.85,
            roughness=0.32)
    k.torus("lock_ring_mid", metal, 0.21, 0.028, at=(0, cy, cz + 0.012), rot=("x", 90), seg_major=22, seg_minor=6, metallic=0.8,
            roughness=0.35)
    k.torus("lock_ring_inner", rune, 0.13, 0.026, at=(0, cy, cz + 0.024), rot=("x", 90), seg_major=18, seg_minor=6,
            emissive=k.col(rune), emissive_strength=2.8, roughness=0.2)
    # notches / markers on the rings
    for i, (rr, col, zz) in enumerate(((0.29, gold, cz + 0.03), (0.21, metal, cz + 0.04), (0.13, rune, cz + 0.05))):
        a = 0.6 + i * 1.9
        k.box("lock_notch", col, 0.055, 0.11, 0.03, at=(math.cos(a) * rr, cy + math.sin(a) * rr, zz), rot=("z", math.degrees(a) - 90),
              bevel=0.01, emissive=k.col(col) if col == rune else None, emissive_strength=2.4 if col == rune else 0.0,
              metallic=0.8, roughness=0.32)
        k.sphere("lock_notch_tip", "cream" if col == gold else rune, 0.028, at=(math.cos(a) * rr, cy + math.sin(a) * rr, zz + 0.02),
                 subdiv=0, emissive=k.col("cream") if col == gold else k.col(rune), emissive_strength=2.8, roughness=0.2)
    # keyhole
    k.cyl("lock_keyhole_top", "void", 0.058, 0.025, at=(0, cy, cz + 0.04), rot=("x", 90), seg=12, roughness=0.7)
    k.box("lock_keyhole_slot", "void", 0.055, 0.13, 0.03, at=(0, cy - 0.1, cz + 0.038), bevel=0.015, roughness=0.7)
    # status lamps across the top
    for i, col in enumerate((red, red, green)):
        lit = i == 2
        k.cyl("lock_lamp_bezel", gold, 0.05, 0.02, at=(-0.18 + i * 0.18, 0.76, 0.07), rot=("x", 90), seg=10, metallic=0.85,
              roughness=0.35)
        k.sphere("lock_lamp", col, 0.04, at=(-0.18 + i * 0.18, 0.76, 0.085), subdiv=0, emissive=k.col(col),
                 emissive_strength=3.2 if lit else 0.5, roughness=0.2)
    # corner rivets
    for sx in (-1, 1):
        for y in (0.16, 0.88):
            k.sphere("lock_rivet", gold, 0.025, at=(sx * 0.34, y, 0.085), subdiv=0, metallic=0.85, roughness=0.32)
    k.box("lock_gem", rune, 0.085, 0.085, 0.035, at=(0, 0.76, 0.07), rot=[("z", 45)], bevel=0.014, emissive=k.col(rune),
          emissive_strength=2.8, roughness=0.2)
    add_halo(k, (0, 0.63, 0.14), radius=0.34, color=rune, alpha=0.16, strength=2.0)
    return k.merge("puzzle_lock")


def puzzle_door(palette=None, stone="stone", stone_dark="stone_dark", gold="gold", glow="glow", rune="arcane",
                metal="steel"):
    """Double puzzle door in a stone frame: glowing centre seam, ring emblem, four rune bars, floating keystone gem (2.6 m)."""
    k = Kit(palette)
    r = k.col(rune)
    # frame
    for sx in (-1, 1):
        k.box("door_jamb", stone_dark, 0.28, 2.34, 0.5, at=(sx * 0.84, 0, 0), bevel=0.045, roughness=0.9)
        k.box("door_jamb_band", gold, 0.32, 0.09, 0.54, at=(sx * 0.84, 1.05, 0), bevel=0.025, metallic=0.82, roughness=0.36)
    k.box("door_lintel", stone_dark, 2.1, 0.32, 0.56, at=(0, 2.34, 0), bevel=0.05, roughness=0.9)
    k.box("door_lintel_trim", gold, 1.6, 0.07, 0.6, at=(0, 2.35, 0), bevel=0.02, metallic=0.82, roughness=0.36)
    # leaves
    for sx in (-1, 1):
        k.box("door_leaf", stone, 0.68, 2.06, 0.16, at=(sx * 0.35, 0.16, 0), bevel=0.035, roughness=0.86)
        k.box("door_leaf_inset", k.shade(k.col(stone), 0.07), 0.54, 1.86, 0.2, at=(sx * 0.35, 0.26, 0), bevel=0.03, roughness=0.84)
        for y in (0.4, 0.95, 1.5, 2.02):
            k.box("door_strap", metal, 0.7, 0.07, 0.22, at=(sx * 0.35, y, 0), bevel=0.02, metallic=0.7, roughness=0.42)
            for x in (0.09, 0.6):
                k.sphere("door_stud", gold, 0.03, at=(sx * x, y + 0.035, 0.115), subdiv=0, metallic=0.85, roughness=0.32)
        # vertical rune strip
        for i in range(3):
            k.box("door_rune", rune, 0.055, 0.17, 0.03, at=(sx * 0.56, 0.62 + i * 0.3, 0.105), rot=("z", 45 if i % 2 else 0), bevel=0.01,
                  emissive=r, emissive_strength=2.6, roughness=0.2)
    # glowing seam between the leaves
    k.box("door_seam", glow, 0.04, 2.04, 0.06, at=(0, 0.17, 0.085), emissive=k.col(glow), emissive_strength=3.2, roughness=0.2)
    # ring emblem straddling both leaves
    cy = 1.3
    k.torus("door_emblem_ring", gold, 0.36, 0.055, at=(0, cy, 0.12), rot=("x", 90), seg_major=24, seg_minor=6, metallic=0.85,
            roughness=0.32)
    k.torus("door_emblem_ring_inner", rune, 0.25, 0.03, at=(0, cy, 0.135), rot=("x", 90), seg_major=20, seg_minor=5, emissive=r,
            emissive_strength=2.8, roughness=0.2)
    k.torus("door_emblem_cross", gold, 0.25, 0.035, at=(0, cy, 0.13), rot=("x", 90), seg_major=20, seg_minor=5, metallic=0.85,
            roughness=0.32)
    for a in (0, 60, 120):
        k.box("door_emblem_spoke", gold, 0.5, 0.05, 0.05, at=(0, cy, 0.13), rot=("z", a), center=True, bevel=0.015, metallic=0.85,
              roughness=0.32)
    k.sphere("door_emblem_orb", rune, 0.105, at=(0, cy, 0.15), subdiv=1, emissive=r, emissive_strength=3.2, roughness=0.15)
    add_halo(k, (0, cy, 0.18), radius=0.42, color=rune, alpha=0.18, strength=2.1)
    # keystone socket + floating gem above the lintel
    k.box("door_keystone", stone, 0.36, 0.34, 0.6, at=(0, 2.44, 0), rot=("z", 45), bevel=0.05, roughness=0.86)
    k.sphere("door_keystone_gem", rune, 0.1, at=(0, 2.62, 0.18), subdiv=1, emissive=r, emissive_strength=3.4, roughness=0.12)
    add_halo(k, (0, 2.62, 0.22), radius=0.26, color=rune, alpha=0.18, strength=2.0)
    return k.merge("puzzle_door")


# --------------------------------------------------------------- logic kit ----

def laser_emitter(palette=None, base="stone_dark", body="gunmetal", metal="steel", gold="gold", glow="red", dark="dark"):
    """Laser emitter pylon: stone foot, armoured column, rotating head with lens barrel, three focus prongs and core (1.25 m)."""
    k = Kit(palette)
    g = k.col(glow)
    prof = [(0, 0), (0.34, 0), (0.34, 0.07), (0.27, 0.16), (0.2, 0.2), (0, 0.2)]
    k.lathe("emitter_foot", base, prof, seg=8, phase=22.5, roughness=0.85)
    k.box("emitter_column", body, 0.26, 0.56, 0.26, at=(0, 0.2, 0), bevel=0.045, roughness=0.48, metallic=0.45)
    k.box("emitter_stripe", glow, 0.275, 0.055, 0.275, at=(0, 0.5, 0), emissive=g, emissive_strength=2.8, roughness=0.25)
    k.box("emitter_stripe", glow, 0.275, 0.035, 0.275, at=(0, 0.28, 0), emissive=g, emissive_strength=2.4, roughness=0.25)
    k.box("emitter_collar", metal, 0.34, 0.09, 0.34, at=(0, 0.76, 0), bevel=0.03, metallic=0.75, roughness=0.4)
    # head block
    hy = 0.85
    k.box("emitter_head", body, 0.4, 0.34, 0.44, at=(0, hy, 0), bevel=0.06, roughness=0.46, metallic=0.45)
    k.box("emitter_head_top", metal, 0.44, 0.07, 0.48, at=(0, hy + 0.34, 0), bevel=0.025, metallic=0.75, roughness=0.4)
    for sx in (-1, 1):
        k.box("emitter_cheek", metal, 0.07, 0.24, 0.32, at=(sx * 0.21, hy + 0.04, 0), bevel=0.02, metallic=0.75, roughness=0.4)
        k.cyl("emitter_dial", gold, 0.06, 0.03, at=(sx * 0.245, hy + 0.15, 0), rot=("z", sx * 90), seg=10, metallic=0.85,
              roughness=0.32)
    # lens barrel pointing +Z
    k.rod("emitter_barrel", metal, 0.13, 0.26, at=(0, hy + 0.17, 0.3), axis="z", seg=14, bevel=0.03, metallic=0.75, roughness=0.38)
    k.torus("emitter_barrel_ring", gold, 0.135, 0.025, at=(0, hy + 0.17, 0.42), rot=("x", 90), seg_major=16, seg_minor=5,
            metallic=0.85, roughness=0.32)
    k.rod("emitter_lens", glow, 0.095, 0.04, at=(0, hy + 0.17, 0.445), axis="z", seg=14, roughness=0.1, emissive=g,
          emissive_strength=3.4)
    # three focus prongs around the lens
    for a in (90, 210, 330):
        x, y = math.cos(math.radians(a)) * 0.19, hy + 0.17 + math.sin(math.radians(a)) * 0.19
        k.box("emitter_prong", body, 0.07, 0.07, 0.3, at=(x, y, 0.34), rot=("z", 0), center=True, bevel=0.02, roughness=0.46,
              metallic=0.5)
        k.box("emitter_prong_tip", glow, 0.045, 0.045, 0.035, at=(x * 0.92, hy + 0.17 + (y - hy - 0.17) * 0.92, 0.5), center=True,
              emissive=g, emissive_strength=3.0, roughness=0.2)
    k.sphere("emitter_core", glow, 0.06, at=(0, hy + 0.17, 0.48), subdiv=1, emissive=g, emissive_strength=3.6, roughness=0.1)
    # back heat sink
    for i in range(3):
        k.box("emitter_fin", metal, 0.3, 0.04, 0.07, at=(0, hy + 0.07 + i * 0.1, -0.25), bevel=0.012, metallic=0.75, roughness=0.4)
    add_halo(k, (0, hy + 0.17, 0.52), radius=0.3, color=glow, alpha=0.24, strength=2.4)
    return k.merge("laser_emitter")


def laser_receiver(palette=None, base="stone_dark", body="gunmetal", metal="steel", gold="gold", glow="teal", dark="dark"):
    """Laser receiver pylon: stone foot, armoured column and a concave sensor dish with rings, cross-hairs and status lamp (1.3 m)."""
    k = Kit(palette)
    g = k.col(glow)
    prof = [(0, 0), (0.34, 0), (0.34, 0.07), (0.27, 0.16), (0.2, 0.2), (0, 0.2)]
    k.lathe("receiver_foot", base, prof, seg=8, phase=22.5, roughness=0.85)
    k.box("receiver_column", body, 0.26, 0.62, 0.26, at=(0, 0.2, 0), bevel=0.045, roughness=0.48, metallic=0.45)
    k.box("receiver_stripe", glow, 0.275, 0.055, 0.275, at=(0, 0.5, 0), emissive=g, emissive_strength=2.8, roughness=0.25)
    k.box("receiver_stripe", glow, 0.275, 0.035, 0.275, at=(0, 0.3, 0), emissive=g, emissive_strength=2.4, roughness=0.25)
    k.box("receiver_collar", metal, 0.34, 0.09, 0.34, at=(0, 0.82, 0), bevel=0.03, metallic=0.75, roughness=0.4)
    cy = 1.02
    # dish: shallow bowl facing +Z built as a lathe rotated x 90 (profile radius along +Y -> +Z)
    dish = [(0, 0.0), (0.2, 0.02), (0.36, 0.09), (0.43, 0.17), (0.41, 0.185), (0.33, 0.11), (0.18, 0.045), (0, 0.035)]
    k.lathe("receiver_dish", metal, dish, at=(0, cy, 0.1), rot=("x", 90), seg=20, metallic=0.75, roughness=0.38)
    k.torus("receiver_dish_rim", gold, 0.42, 0.03, at=(0, cy, 0.27), rot=("x", 90), seg_major=24, seg_minor=6, metallic=0.85,
            roughness=0.32)
    k.torus("receiver_dish_ring", glow, 0.24, 0.022, at=(0, cy, 0.175), rot=("x", 90), seg_major=20, seg_minor=5, emissive=g,
            emissive_strength=3.0, roughness=0.2)
    k.rod("receiver_sensor", glow, 0.085, 0.05, at=(0, cy, 0.17), axis="z", seg=14, bevel=0.02, emissive=g, emissive_strength=3.2,
          roughness=0.15)
    k.sphere("receiver_core", "cream", 0.042, at=(0, cy, 0.2), subdiv=0, emissive=g, emissive_strength=3.8, roughness=0.1)
    # cross-hair prongs on the rim
    for a in (0, 90, 180, 270):
        x, y = math.cos(math.radians(a)) * 0.42, cy + math.sin(math.radians(a)) * 0.42
        k.box("receiver_prong", body, 0.05, 0.16, 0.05, at=(x, y, 0.3), rot=("z", a - 90), bevel=0.015, roughness=0.48, metallic=0.5) \
            if a in (0, 180) else k.box("receiver_prong", body, 0.16, 0.05, 0.05, at=(x, y, 0.3), bevel=0.015, roughness=0.48,
                                        metallic=0.5)
        k.sphere("receiver_tip", glow, 0.034, at=(x * 0.86, cy + (y - cy) * 0.86, 0.33), subdiv=0, emissive=g, emissive_strength=3.2)
    # status lamp on top + cable from the back
    k.cyl("receiver_lamp_base", metal, 0.05, 0.05, at=(0, 1.42, -0.02), seg=8, metallic=0.75, roughness=0.4)
    k.sphere("receiver_lamp", glow, 0.06, at=(0, 1.52, -0.02), subdiv=1, emissive=g, emissive_strength=3.4, roughness=0.15)
    k.tube("receiver_cable", "dark", [(0, 0.88, -0.12), (0.06, 0.6, -0.24), (-0.04, 0.3, -0.26), (0.02, 0.08, -0.3)], r=0.03, seg=6,
           smooth=4, roughness=0.7)
    add_halo(k, (0, cy, 0.36), radius=0.42, color=glow, alpha=0.24, strength=2.4)
    return k.merge("laser_receiver")


def mirror_pillar(palette=None, stone="stone", stone_dark="stone_dark", metal="steel", glass="glass", gold="gold",
                  glow="glow", frame=None):
    """Beam deflector: round stone column topped with a gold-rimmed mirror tilted 45 degrees and a small aiming lamp (1.1 m)."""
    k = Kit(palette)
    prof = [(0, 0), (0.3, 0), (0.3, 0.08), (0.22, 0.18), (0.16, 0.24), (0.15, 0.66), (0.19, 0.72), (0.24, 0.78), (0.24, 0.84), (0, 0.84)]
    k.lathe("mirror_column", stone, prof, seg=12, roughness=0.88)
    k.torus("mirror_column_band", stone_dark, 0.17, 0.03, at=(0, 0.5, 0), seg_major=14, seg_minor=5, roughness=0.88)
    k.torus("mirror_column_ring", gold, 0.225, 0.03, at=(0, 0.82, 0), seg_major=16, seg_minor=5, metallic=0.85, roughness=0.32)
    cy = 0.84 + 0.36
    # mirror assembly tilted 45 deg about X so it faces up-forward
    tilt = [("x", -45)]
    k.box("mirror_back", metal, 0.72, 0.72, 0.07, at=(0, cy, 0), rot=tilt, center=True, bevel=0.025, metallic=0.72, roughness=0.42)
    k.box("mirror_glass", glass, 0.6, 0.6, 0.03, at=(0, cy, 0), rot=tilt, center=True, bevel=0.012, roughness=0.03, metallic=0.15,
          emissive=k.col(glass), emissive_strength=0.5)
    # gold frame bars around the mirror: offsets placed along the 45-degree tilted plane
    c45 = math.cos(math.radians(45))
    for s in (-1, 1):
        k.box("mirror_frame", gold, 0.78, 0.07, 0.1, at=(0, cy + s * 0.36 * c45, -s * 0.36 * c45), rot=tilt, center=True, bevel=0.022,
              metallic=0.85, roughness=0.32)
        k.box("mirror_frame", gold, 0.07, 0.78, 0.1, at=(s * 0.36, cy, 0), rot=tilt, center=True, bevel=0.022, metallic=0.85,
              roughness=0.32)
    # pivot yoke
    for sx in (-1, 1):
        k.box("mirror_yoke", metal, 0.07, 0.42, 0.1, at=(sx * 0.42, 0.82, 0), bevel=0.02, metallic=0.75, roughness=0.4)
        k.cyl("mirror_pivot", gold, 0.055, 0.05, at=(sx * 0.455, cy, 0), rot=("z", sx * 90), seg=10, metallic=0.85, roughness=0.32)
    k.sphere("mirror_lamp", glow, 0.055, at=(0, 0.9, 0.22), subdiv=0, emissive=k.col(glow), emissive_strength=3.0)
    add_halo(k, (0, cy, 0.06), radius=0.46, color=glow, alpha=0.14, strength=1.9)
    return k.merge("mirror_pillar")


def ice_block(palette=None, ice="ice", glass="glass", stone="stone_dark", snow="cream", crystal="teal", size=1.0):
    """Frozen push-block: cracked-looking translucent ice cube with a glowing core crystal, frost cap, snow base and shards (1.1 m)."""
    k = Kit(palette)
    s = size
    k.box("ice_foot", stone, s * 1.16, 0.09, s * 1.16, at=(0, 0, 0), bevel=0.035, roughness=0.86)
    k.box("ice_snow", snow, s * 1.08, 0.05, s * 1.08, at=(0, 0.09, 0), bevel=0.04, roughness=0.95)
    y0 = 0.12
    k.box("ice_body", ice, s * 0.9, s * 0.86, s * 0.9, at=(0, y0, 0), bevel=s * 0.09, roughness=0.06, metallic=0.02,
          emissive=k.col(ice), emissive_strength=0.4, alpha=0.78)
    # inner block (inset faces so the ice reads as layered)
    k.box("ice_inner", glass, s * 0.56, s * 0.54, s * 0.56, at=(0, y0 + s * 0.16, 0), bevel=s * 0.06, roughness=0.04,
          emissive=k.col(crystal), emissive_strength=0.5)
    _shard(k, "ice_core", crystal, s * 0.13, s * 0.42, at=(0, y0 + s * 0.22, 0), seg=6, strength=2.4)
    for i, (x, y, z, r) in enumerate(((0.2, 0.3, 0.24, 0.04), (-0.24, 0.5, 0.2, 0.032), (0.18, 0.66, -0.22, 0.036),
                                     (-0.2, 0.26, -0.26, 0.028), (0.26, 0.5, -0.14, 0.024))):
        k.sphere("ice_bubble", "cream", r * s, at=(x * s, y0 + y * s, z * s), subdiv=0, roughness=0.1,
                 emissive=k.col(ice), emissive_strength=0.9)
    # frost cap on top
    k.box("ice_frost", snow, s * 0.86, 0.055, s * 0.86, at=(0, y0 + s * 0.86 - 0.02, 0), bevel=s * 0.05, roughness=0.95)
    for x, z, r in ((0.22, 0.2, 0.14), (-0.26, -0.14, 0.12), (0.06, -0.28, 0.1)):
        k.sphere("ice_frost_lump", snow, r * s, at=(x * s, y0 + s * 0.87, z * s), subdiv=0, scale=(1.2, 0.45, 1.1), roughness=0.95)
    # shards growing around the base
    for i, (a, hh, rr) in enumerate(((0.5, 0.46, 0.085), (2.1, 0.34, 0.07), (3.5, 0.4, 0.075), (4.9, 0.28, 0.06), (5.8, 0.22, 0.05))):
        cx, cz = math.cos(a) * s * 0.55, math.sin(a) * s * 0.55
        lean = 24 if i % 2 else -20
        _shard(k, "ice_shard", ice, rr * s, hh * s, at=(cx, 0.11, cz), rot=[("x", lean * 0.4), ("z", lean)], seg=5, strength=1.3)
    # carved rune on the front face
    k.box("ice_rune", crystal, s * 0.13, s * 0.13, 0.03, at=(0, y0 + s * 0.43, s * 0.452), rot=("z", 45), bevel=0.01,
          emissive=k.col(crystal), emissive_strength=2.8, roughness=0.15)
    add_halo(k, (0, y0 + s * 0.43, 0.1), radius=s * 0.5, color=crystal, alpha=0.13, strength=1.8)
    return k.merge("ice_block")


def portal_ring(palette=None, stone="stone", stone_dark="stone_dark", gold="gold", arcane="arcane", rune="teal",
                metal="steel", radius=0.9):
    """Standing puzzle portal: stone plinth, thick rune ring, eight floating rune shards and a swirling arcane disc (2.4 m)."""
    k = Kit(palette)
    R = radius
    cy = R + 0.32
    k.box("portal_foot", stone_dark, R * 2.3, 0.26, 0.9, at=(0, 0, 0), bevel=0.05, roughness=0.9)
    k.box("portal_foot_top", stone, R * 1.5, 0.16, 0.6, at=(0, 0.26, 0), bevel=0.04, roughness=0.88)
    for sx in (-1, 1):
        k.box("portal_support", metal, 0.16, 0.5, 0.34, at=(sx * R * 0.62, 0.38, 0), bevel=0.035, metallic=0.7, roughness=0.42)
    k.torus("portal_ring", stone, R * 0.92, 0.16, at=(0, cy, 0), rot=("x", 90), seg_major=26, seg_minor=8, roughness=0.86)
    k.torus("portal_ring_gold", gold, R * 0.92, 0.055, at=(0, cy, 0.13), rot=("x", 90), seg_major=26, seg_minor=5, metallic=0.85,
            roughness=0.32)
    k.torus("portal_ring_gold", gold, R * 0.92, 0.055, at=(0, cy, -0.13), rot=("x", 90), seg_major=26, seg_minor=5, metallic=0.85,
            roughness=0.32)
    k.torus("portal_ring_glow", arcane, R * 0.74, 0.025, at=(0, cy, 0.03), rot=("x", 90), seg_major=30, seg_minor=5, emissive=k.col(arcane),
            emissive_strength=2.8, roughness=0.2)
    # vortex discs facing +Z
    k.fx(disc(R * 0.74, 26), "portal_disc", arcane, at=(0, cy, 0.02), rot=("x", 90), alpha=0.4, strength=2.2)
    k.fx(disc(R * 0.5, 22), "portal_disc", "blue", at=(0, cy, 0.035), rot=("x", 90), alpha=0.38, strength=2.2)
    k.fx(disc(R * 0.26, 18), "portal_disc", "cream", at=(0, cy, 0.05), rot=("x", 90), alpha=0.5, strength=2.6)
    # eight floating rune shards around the ring
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        x, y = math.cos(a) * R * 1.06, cy + math.sin(a) * R * 1.06
        k.box("portal_rune", rune, 0.1, 0.22, 0.08, at=(x, y, 0), rot=("z", math.degrees(a)), center=True, bevel=0.025,
              emissive=k.col(rune), emissive_strength=2.8, roughness=0.2)
        k.sphere("portal_rune_tip", "cream", 0.03, at=(x, y, 0.05), subdiv=0, emissive=k.col(rune), emissive_strength=3.0)
    # keystone and status crystals on the plinth
    k.box("portal_key", stone, 0.34, 0.36, 0.3, at=(0, cy + R * 0.92 + 0.04, 0), rot=("z", 45), bevel=0.05, roughness=0.86)
    k.sphere("portal_key_gem", rune, 0.1, at=(0, cy + R * 0.92 + 0.22, 0.12), subdiv=1, emissive=k.col(rune), emissive_strength=3.4,
             roughness=0.15)
    for sx in (-1, 1):
        k.cyl("portal_pip", arcane, 0.06, 0.18, at=(sx * R * 0.95, 0.4, 0.3), seg=8, bevel=0.02, emissive=k.col(arcane),
              emissive_strength=2.8, roughness=0.2)
    add_halo(k, (0, cy, 0.12), radius=R * 0.82, color=arcane, alpha=0.16, strength=2.1)
    return k.merge("portal_ring")


# ------------------------------------------------------------ pickup / pieces ----

def puzzle_key(palette=None, gold="gold", glow="glow", gem="teal", steel="steel"):
    """Relic key: three-spoke ringed bow with a gem, collared shaft and twin diamond teeth (0.36 m)."""
    k = Kit(palette)
    yb = 0.38
    k.torus("pkey_bow", gold, 0.095, 0.03, at=(0, yb, 0), rot=("x", 90), seg_major=16, seg_minor=6, metallic=0.88, roughness=0.3)
    for a in (90, 210, 330):
        k.box("pkey_spoke", gold, 0.03, 0.1, 0.035, at=(math.cos(math.radians(a)) * 0.05, yb + math.sin(math.radians(a)) * 0.05, 0),
              rot=("z", a - 90), center=True, bevel=0.008, metallic=0.88, roughness=0.3)
    k.sphere("pkey_gem", gem, 0.045, at=(0, yb, 0.02), subdiv=1, emissive=k.col(gem), emissive_strength=3.0, roughness=0.12)
    k.sphere("pkey_gem_back", gem, 0.045, at=(0, yb, -0.02), subdiv=1, emissive=k.col(gem), emissive_strength=2.4, roughness=0.15)
    k.rod("pkey_shaft", gold, 0.028, 0.3, at=(0, 0.18, 0), axis="y", seg=8, metallic=0.88, roughness=0.3)
    k.torus("pkey_collar", steel, 0.048, 0.02, at=(0, 0.27, 0), seg_major=12, seg_minor=5, metallic=0.85, roughness=0.35)
    k.torus("pkey_collar2", steel, 0.042, 0.016, at=(0, 0.12, 0), seg_major=12, seg_minor=5, metallic=0.85, roughness=0.35)
    k.box("pkey_tooth_a", gold, 0.11, 0.065, 0.034, at=(0.065, 0.18, 0), bevel=0.015, metallic=0.88, roughness=0.3)
    k.box("pkey_tooth_b", gold, 0.075, 0.05, 0.034, at=(0.05, 0.11, 0), bevel=0.015, metallic=0.88, roughness=0.3)
    k.sphere("pkey_tip", steel, 0.034, at=(0, 0.035, 0), subdiv=0, metallic=0.85, roughness=0.3)
    add_halo(k, (0, yb, 0.04), radius=0.2, color=gem, alpha=0.16, strength=1.9)
    return k.merge("puzzle_key")


TETROMINOES = {
    "I": [(0, 0), (1, 0), (2, 0), (3, 0)],
    "O": [(0, 0), (1, 0), (0, 1), (1, 1)],
    "T": [(0, 0), (1, 0), (2, 0), (1, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
}


def tetromino(shape="T", palette=None, color="teal", glow="glow", cell=0.34, thick=0.24, emissive=0.35, studs=True,
              name="tetromino"):
    """Four-cell block piece lying flat on the floor. shape: I, O, T, S, Z, J or L. Centred on its footprint, base y=0."""
    k = Kit(palette)
    cells = TETROMINOES.get(str(shape).upper(), TETROMINOES["T"])
    xs = [c[0] for c in cells]
    zs = [c[1] for c in cells]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    c = k.col(color)
    for i, (x, z) in enumerate(cells):
        px, pz = (x - cx) * cell, (z - cz) * cell
        k.box("tetro_block", k.shade(c, 0.05 - 0.08 * (i % 2)), cell * 0.94, thick, cell * 0.94, at=(px, 0, pz),
              bevel=cell * 0.1, roughness=0.32, metallic=0.08, emissive=c, emissive_strength=emissive)
        k.box("tetro_face", k.shade(c, 0.22), cell * 0.7, 0.022, cell * 0.7, at=(px, thick, pz), bevel=cell * 0.07,
              roughness=0.25, emissive=c, emissive_strength=emissive + 0.2)
        if studs:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    k.cyl("tetro_stud", k.shade(c, 0.34), cell * 0.055, 0.03, at=(px + sx * cell * 0.3, thick + 0.018, pz + sz * cell * 0.3),
                          seg=6, roughness=0.25, emissive=c, emissive_strength=emissive + 0.3)
    # centre pip
    k.box("tetro_pip", glow, cell * 0.16, 0.03, cell * 0.16, at=(0, thick + 0.024, 0), rot=("y", 45), bevel=0.01,
          emissive=k.col(glow), emissive_strength=2.8, roughness=0.2)
    return k.merge(name)


def magnet(palette=None, red="red", steel="steel", glow="glow", gold="gold", radius=0.3, tube_r=0.09):
    """U-shaped horseshoe magnet standing on its arc: red body, steel pole shoes, glowing field arcs and a floating iron bead (0.85 m)."""
    k = Kit(palette)
    cy = radius + tube_r
    a0, a1 = math.radians(200), math.radians(340)
    pts = [(math.cos(a0 + (a1 - a0) * i / 14) * radius, cy + math.sin(a0 + (a1 - a0) * i / 14) * radius, 0) for i in range(15)]
    k.tube("magnet_body", red, pts, r=tube_r, seg=10, roughness=0.32, metallic=0.25)
    ex, ey = math.cos(a0) * radius, cy + math.sin(a0) * radius
    pole_len = 0.32
    for sx in (-1, 1):
        px = sx * abs(ex)
        k.rod("magnet_pole", red, tube_r, pole_len, at=(px, ey + pole_len / 2 - 0.03, 0), axis="y", seg=10, roughness=0.32,
              metallic=0.25)
        k.rod("magnet_shoe", steel, tube_r * 1.06, 0.11, at=(px, ey + pole_len - 0.05, 0), axis="y", seg=10, bevel=0.015,
              metallic=0.85, roughness=0.32)
        k.rod("magnet_band", gold, tube_r * 1.07, 0.04, at=(px, ey + pole_len - 0.13, 0), axis="y", seg=10, bevel=0.01,
              metallic=0.85, roughness=0.32)
        k.torus("magnet_arc", glow, tube_r * 1.1, 0.018, at=(px, ey + pole_len + 0.03, 0), seg_major=12, seg_minor=4,
                emissive=k.col(glow), emissive_strength=2.6, roughness=0.2)
    # field sparks between the poles
    for i, (x, y, r) in enumerate(((0.0, ey + pole_len + 0.14, 0.035), (-0.09, ey + pole_len + 0.22, 0.026),
                                   (0.1, ey + pole_len + 0.2, 0.022))):
        k.sphere("magnet_spark", "cream", r, at=(x, y, 0.02 * (i % 2)), subdiv=0, emissive=k.col(glow), emissive_strength=3.4,
                 roughness=0.1)
    k.torus("magnet_field", glow, 0.12, 0.014, at=(0, ey + pole_len + 0.16, 0), rot=("x", 90), seg_major=16, seg_minor=4,
            emissive=k.col(glow), emissive_strength=2.4, roughness=0.2)
    # top highlight stripe
    for a in (235, 270, 305):
        ar = math.radians(a)
        k.sphere("magnet_shine", k.shade(k.col(red), 0.25), tube_r * 0.28, at=(math.cos(ar) * (radius + tube_r * 0.55),
                                                                               cy + math.sin(ar) * (radius + tube_r * 0.55), 0.05),
                 subdiv=0, scale=(1.5, 0.8, 0.5), roughness=0.25)
    add_halo(k, (0, ey + pole_len + 0.08, 0), radius=0.3, color=glow, alpha=0.18, strength=2.0)
    return k.merge("magnet")


PIPE_ARMS = {
    "straight": [(-1, 0), (1, 0)],
    "corner": [(1, 0), (0, 1)],
    "tee": [(-1, 0), (1, 0), (0, 1)],
    "cross": [(1, 0), (-1, 0), (0, 1), (0, -1)],
    "end": [(1, 0)],
    "elbow": [(1, 0), (0, -1)],
}


def pipe_tile(shape="straight", palette=None, stone="stone_dark", body="teal", metal="steel", gold="gold", glow="glow",
              tile=1.0, pipe_r=0.105, liquid="water", name="pipe_tile"):
    """Modular pipe tile (1 m cell). shape: straight, corner, elbow, tee, cross or end. Pipe axis sits 0.27 m above the floor."""
    k = Kit(palette)
    T = tile
    y = 0.27
    g = k.col(glow)
    k.box("pipe_plate", stone, T, 0.1, T, at=(0, 0, 0), bevel=T * 0.025, roughness=0.86)
    k.box("pipe_frame", k.shade(k.col(stone), 0.08), T * 0.88, 0.025, T * 0.88, at=(0, 0.1, 0), bevel=T * 0.02, roughness=0.8)
    arms = PIPE_ARMS.get(shape, PIPE_ARMS["straight"])
    # joints at each connected edge
    for dx, dz in arms:
        ex, ez = dx * T * 0.5, dz * T * 0.5
        if dx:
            k.rod("pipe_run", body, pipe_r, T * 0.5, at=(dx * T * 0.25, y, 0), axis="x", seg=12, roughness=0.34, metallic=0.3)
            k.torus("pipe_flange", metal, pipe_r * 1.24, 0.032, at=(ex - dx * 0.035, y, 0), rot=("z", 90), seg_major=14, seg_minor=5,
                    metallic=0.78, roughness=0.38)
            k.torus("pipe_glow_ring", glow, pipe_r * 1.12, 0.018, at=(dx * T * 0.2, y, 0), rot=("z", 90), seg_major=14, seg_minor=4,
                    emissive=g, emissive_strength=2.8, roughness=0.2)
            for s in (-1, 1):
                k.box("pipe_bolt", gold, 0.035, 0.035, 0.035, at=(ex - dx * 0.035, y + s * pipe_r * 1.24, 0), bevel=0.01,
                      metallic=0.85, roughness=0.32)
        else:
            k.rod("pipe_run", body, pipe_r, T * 0.5, at=(0, y, dz * T * 0.25), axis="z", seg=12, roughness=0.34, metallic=0.3)
            k.torus("pipe_flange", metal, pipe_r * 1.24, 0.032, at=(0, y, ez - dz * 0.035), rot=("x", 90), seg_major=14, seg_minor=5,
                    metallic=0.78, roughness=0.38)
            k.torus("pipe_glow_ring", glow, pipe_r * 1.12, 0.018, at=(0, y, dz * T * 0.2), rot=("x", 90), seg_major=14, seg_minor=4,
                    emissive=g, emissive_strength=2.8, roughness=0.2)
            for s in (-1, 1):
                k.box("pipe_bolt", gold, 0.035, 0.035, 0.035, at=(s * pipe_r * 1.24, y, ez - dz * 0.035), bevel=0.01,
                      metallic=0.85, roughness=0.32)
    # centre hub
    if len(arms) >= 2:
        # use a sphere joint at the centre for elbows, a collar for straight runs
        if shape in ("corner", "elbow"):
            k.sphere("pipe_elbow", body, pipe_r * 1.26, at=(0, y, 0), subdiv=1, roughness=0.34, metallic=0.3)
            k.torus("pipe_elbow_band", gold, pipe_r * 1.1, 0.024, at=(0, y, 0), rot=("x", 45), seg_major=14, seg_minor=5,
                    metallic=0.85, roughness=0.32)
        else:
            k.rod("pipe_hub", metal, pipe_r * 1.22, 0.09, at=(0, y, 0), axis="y", seg=14, bevel=0.02, metallic=0.78, roughness=0.38)
            k.cyl("pipe_hub_cap", gold, pipe_r * 0.8, 0.03, at=(0, y + 0.045, 0), seg=10, metallic=0.85, roughness=0.32)
            k.sphere("pipe_hub_light", glow, 0.04, at=(0, y + 0.085, 0), subdiv=0, emissive=g, emissive_strength=3.0)
    # pressure gauge on the plate in the free quadrant
    free = {"straight": (0, -0.28) if True else None, "corner": (-0.28, -0.28), "elbow": (-0.28, 0.28), "tee": (0, -0.28),
            "cross": (0.3, 0.3), "end": (0, -0.3)}.get(shape, (0, -0.28))
    gx, gz = free
    k.cyl("pipe_gauge_base", metal, 0.07, 0.04, at=(gx, 0.1, gz), seg=10, metallic=0.75, roughness=0.4)
    k.sphere("pipe_gauge", glow, 0.06, at=(gx, 0.15, gz), subdiv=1, scale=(1.0, 0.55, 1.0), emissive=g, emissive_strength=2.8,
             roughness=0.2)
    add_halo(k, (0, 0.42, 0), radius=0.36, color=glow, alpha=0.1, vertical=False, strength=1.6)
    return k.merge(name)


def puzzle_shape(shape="triangle", palette=None, color="gold", glow="glow", accent="teal", size=0.8, depth=0.22,
                 emissive=0.0, base="stone_dark", name="puzzle_shape"):
    """Chunky shape piece standing on its edge: triangle, diamond, hexagon, pentagon, circle, square, star, heart, gear, cross or leaf.

    Bevelled main silhouette + raised inner gem + a small glowing pip. `emissive` > 0 makes the piece glow (goal pieces).
    """
    k = Kit(palette)
    outline = _shape_outline(shape, size)
    ys = [p[1] for p in outline]
    lift = 0.07 if base else 0.0
    if base:
        k.lathe("shape_socket", base, [(0, 0), (size * 0.46, 0), (size * 0.46, 0.04), (size * 0.38, 0.07), (0, 0.07)], seg=8,
                phase=22.5, roughness=0.86)
    y0 = -min(ys) + 0.02 + lift
    c = k.col(color)
    k.prism("shape_body", color, outline, depth, at=(0, y0, 0), bevel=depth * 0.22, roughness=0.3, metallic=0.25,
            emissive=c if emissive > 0 else None, emissive_strength=emissive)
    # inset raised face (same shape scaled toward the centre)
    inner = [(x * 0.58, y * 0.58) for x, y in outline]
    k.prism("shape_face", k.shade(c, 0.16), inner, depth * 0.4, at=(0, y0, depth * 0.36), bevel=depth * 0.14, roughness=0.24,
            metallic=0.3, emissive=c if emissive > 0 else None, emissive_strength=emissive + 0.2)
    k.sphere("shape_gem", accent, size * 0.085, at=(0, y0, depth * 0.58), subdiv=1, scale=(1, 1, 0.55), roughness=0.15,
             emissive=k.col(accent), emissive_strength=2.8)
    add_halo(k, (0, y0 + 0.1, depth * 0.5), radius=size * 0.46, color=accent, alpha=0.08 + 0.05 * (emissive > 0), strength=1.7)
    return k.merge(name)


PROPS_PUZZLE = {
    "pressure_plate": pressure_plate, "big_button": big_button, "goal_pad": goal_pad, "weighted_cube": weighted_cube,
    "lever": lever, "gear": gear, "puzzle_lock": puzzle_lock, "puzzle_door": puzzle_door,
    "laser_emitter": laser_emitter, "laser_receiver": laser_receiver, "mirror_pillar": mirror_pillar,
    "ice_block": ice_block, "portal_ring": portal_ring, "puzzle_key": puzzle_key, "tetromino": tetromino,
    "magnet": magnet, "pipe_tile": pipe_tile, "puzzle_shape": puzzle_shape,
}
