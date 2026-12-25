"""Cozy / farming / life-sim props (cottagecore set).

All functions take `palette=Palette("cozy")` (or any palette: semantic colours
fall back to natural values). Y up, metres, pivot at the base centre, front = +Z.
"""
import math

from .props import Kit, add_flame, add_halo
from .mesh import lathe, leaf_outline


def _window(k, palette, x, y, z, w=0.5, h=0.5, glow="glow", frame="wood_dark", facing="z", mullion=True):
    """Framed emissive window; facing 'z' (on a front/back wall) or 'x' (side wall)."""
    col = k.col(glow)
    if facing == "z":
        k.box("window_frame", frame, w + 0.12, h + 0.12, 0.06, at=(x, y - 0.06, z), bevel=0.012)
        k.box("window_glass", glow, w, h, 0.05, at=(x, y, z + 0.03), emissive=col, emissive_strength=2.2, roughness=0.2)
        if mullion:
            k.box("window_frame", frame, 0.035, h, 0.03, at=(x, y, z + 0.065))
            k.box("window_frame", frame, w, 0.035, 0.03, at=(x, y + h / 2 - 0.017, z + 0.065))
    else:
        k.box("window_frame", frame, 0.06, h + 0.12, w + 0.12, at=(x, y - 0.06, z), bevel=0.012)
        k.box("window_glass", glow, 0.05, h, w, at=(x + (0.03 if x > 0 else -0.03), y, z),
              emissive=col, emissive_strength=2.2, roughness=0.2)
        if mullion:
            k.box("window_frame", frame, 0.03, h, 0.035, at=(x + (0.065 if x > 0 else -0.065), y, z))
            k.box("window_frame", frame, 0.03, 0.035, w, at=(x + (0.065 if x > 0 else -0.065), y + h / 2 - 0.017, z))


def _roof_gable(k, palette, ridge_y, eave_y, half_span, depth, roof="terracotta", thick=0.12, overhang=0.3,
                ridge_along="z", eave=0.08, gable=None):
    """Two sloped roof slabs + ridge cap, built so nothing leaks light: the slabs are
    extruded quads that share the ridge line exactly, and ``gable=(color, half_width,
    wall_top, wall_depth)`` fills the triangle under the roof down to the wall top."""
    slope = (ridge_y - eave_y) / half_span
    k.gable("roof", roof, ridge_y, eave_y, half_span, depth * 2 + overhang * 2, thick=thick, along=ridge_along,
            eave=eave, ridge=k.shade(roof, -0.12), roughness=0.85)
    rot = None if ridge_along == "z" else ("y", 90)
    if gable:
        color, w, wall_top, wall_d = gable
        yw = ridge_y - slope * w + 0.01            # tuck 1 cm under the slab
        k.prism("gable", color, [(-w, wall_top - 0.02), (w, wall_top - 0.02), (w, yw), (0.0, ridge_y + 0.01), (-w, yw)],
                wall_d, rot=rot, roughness=0.85)


def _flower(k, x, y, z, color, stem=0.16, scale=1.0):
    col = k.col(color)
    k.cyl("flower_stem", "leaf_dark", 0.012 * scale, stem, at=(x, y, z), seg=5)
    cy = y + stem
    k.sphere("flower_petal", color, 0.055 * scale, at=(x, cy, z), subdiv=0)
    k.sphere("flower_petal", color, 0.045 * scale, at=(x + 0.05 * scale, cy - 0.01, z + 0.02 * scale), subdiv=0)
    k.sphere("flower_petal", color, 0.045 * scale, at=(x - 0.045 * scale, cy - 0.01, z - 0.02 * scale), subdiv=0)
    k.sphere("flower_center", "gold", 0.03 * scale, at=(x, cy + 0.035 * scale, z), subdiv=0,
             emissive=k.col("gold"), emissive_strength=1.1)


def _plant_leaves(k, x, y, z, leaf="leaf", n=5, r=0.16, seed=0):
    rnd = _rng(seed)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd() * 0.5
        t = 0.5 + rnd() * 0.5
        k.sphere("plant_leaf", leaf, r * (0.7 + 0.4 * t), subdiv=0,
                 at=(x + math.cos(a) * r * 0.75 * t, y + r * 0.6 * (1 - t), z + math.sin(a) * r * 0.75 * t),
                 scale=(1.0, 0.55, 1.0), roughness=0.75)
    k.sphere("plant_leaf", k.shade(leaf, -0.12), r * 0.8, subdiv=0, at=(x, y + r * 1.15, z), scale=(1.0, 0.9, 1.0))


def _rng(seed):
    import random
    r = random.Random(seed)
    return r.random


# ------------------------------------------------------------- buildings ----

def cottage(palette=None, wall="cream", roof="terracotta", wood="wood_dark", stone="stone", glow="glow"):
    """Timber-framed storybook cottage with glowing windows, chimney and flower box (3.8 x 3.3 x 3.6 m)."""
    k = Kit(palette)
    k.box("foundation", stone, 3.3, 0.24, 2.7, at=(0, 0, 0), bevel=0.05, roughness=0.9)
    k.box("wall", wall, 3.0, 1.7, 2.4, at=(0, 0.24, 0), bevel=0.035, roughness=0.85)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("timber", wood, 0.15, 1.7, 0.15, at=(sx * 1.45, 0.24, sz * 1.15), bevel=0.02)
    k.box("timber", wood, 3.08, 0.13, 2.48, at=(0, 1.94, 0), bevel=0.02)
    k.box("timber", wood, 0.13, 1.64, 0.1, at=(0, 0.27, 1.21))
    # roof: ridge along Z, half-span 1.92, ridge 3.5, eave 1.98
    _roof_gable(k, palette, 3.52, 1.96, 1.92, 1.2, roof=roof, gable=(wall, 1.5, 1.94, 2.4))
    # chimney
    k.box("chimney", stone, 0.42, 1.25, 0.42, at=(0.95, 2.6, -0.55), bevel=0.03, roughness=0.9)
    k.box("chimney_cap", stone, 0.52, 0.1, 0.52, at=(0.95, 3.85, -0.55), bevel=0.03, roughness=0.9)
    # door
    k.box("door", k.shade(wood, -0.15), 0.62, 1.1, 0.09, at=(0.62, 0.24, 1.2), bevel=0.03, roughness=0.6)
    k.sphere("door_knob", "gold", 0.035, at=(0.4, 0.86, 1.26), subdiv=0, roughness=0.3, metallic=0.9)
    k.box("door_step", stone, 0.9, 0.1, 0.36, at=(0.62, 0, 1.4), bevel=0.03, roughness=0.9)
    # windows
    _window(k, palette, -0.72, 1.05, 1.2, 0.52, 0.52, glow=glow, frame=wood)
    _window(k, palette, 0.0, 1.05, -1.2, 0.52, 0.52, glow=glow, frame=wood)
    _window(k, palette, 1.5, 1.05, 0.0, 0.52, 0.52, glow=glow, frame=wood, facing="x")
    _window(k, palette, -1.5, 1.05, 0.0, 0.52, 0.52, glow=glow, frame=wood, facing="x")
    # flower box under the front window
    k.box("flower_box", wood, 0.62, 0.13, 0.16, at=(-0.72, 0.9, 1.32), bevel=0.02)
    for i, c in enumerate(("pink", "yellow", "pink")):
        _flower(k, -0.9 + i * 0.18, 1.03, 1.34, c, stem=0.1, scale=0.75)
    return k.merge("cottage")


def cabin(palette=None, log="wood", roof="wood_dark", stone="stone", glow="glow"):
    """Log cabin with a porch roof, stacked log walls and a warm porch lantern (4.0 x 3.6 x 3.4 m)."""
    k = Kit(palette)
    k.box("foundation", stone, 3.3, 0.22, 2.8, at=(0, 0, 0), bevel=0.05, roughness=0.9)
    # stacked horizontal logs on the 4 walls
    rows, h = 6, 0.26
    for r in range(rows):
        y = 0.22 + r * (h + 0.02)
        k.cyl("log_wall", k.shade(log, -0.05 * (r % 2)), 0.14, 3.1, at=(-1.55, y + 0.14, 1.2), rot=("z", -90), seg=7)
        k.cyl("log_wall", k.shade(log, -0.05 * ((r + 1) % 2)), 0.14, 3.1, at=(-1.55, y + 0.14, -1.2), rot=("z", -90), seg=7)
        xo = 0.13 if r % 2 else -0.13
        k.cyl("log_wall", k.shade(log, -0.05 * (r % 2)), 0.14, 2.4, at=(1.42 + xo * 0.4, y + 0.14, -1.2), rot=("x", 90), seg=7)
        k.cyl("log_wall", k.shade(log, -0.05 * ((r + 1) % 2)), 0.14, 2.4, at=(-1.42 - xo * 0.4, y + 0.14, -1.2), rot=("x", 90), seg=7)
    k.box("cabin_core", k.shade(log, 0.1), 2.9, 1.62, 2.22, at=(0, 0.24, 0), roughness=0.85)
    top = 0.22 + rows * (h + 0.02)
    _roof_gable(k, palette, top + 1.42, top + 0.04, 1.95, 1.31, roof=roof, thick=0.14, overhang=0.42,
                gable=(k.shade(log, 0.08), 1.55, top, 2.62))
    # porch: two posts + small sloped roof + deck
    k.box("porch_deck", stone, 3.2, 0.12, 1.0, at=(0, 0, 1.85), bevel=0.03, roughness=0.9)
    for sx in (-1.35, 1.35):
        k.cyl("porch_post", log, 0.075, 1.85, at=(sx, 0.12, 2.25), seg=7)
    zb, yb, zf, yf = 1.28, top + 0.22, 2.55, 1.96
    k.prism("porch_roof", roof, [(zb, yb), (zf, yf), (zf, yf + 0.1), (zb, yb + 0.1)], 3.3, rot=("y", -90),
            bevel=0.015, roughness=0.85)
    # door + window + lantern
    k.box("door", k.shade(roof, 0.1), 0.68, 1.15, 0.1, at=(0.0, 0.24, 1.2), bevel=0.03, roughness=0.6)
    k.sphere("door_knob", "gold", 0.04, at=(0.22, 0.88, 1.27), subdiv=0, metallic=0.9, roughness=0.3)
    _window(k, palette, -0.88, 1.0, 1.2, 0.5, 0.5, glow=glow)
    _window(k, palette, 1.52, 1.0, 0.1, 0.5, 0.5, glow=glow, frame=roof, facing="x")
    k.sphere("lantern_light", glow, 0.085, at=(0.55, 1.65, 1.34), subdiv=1, emissive=k.col(glow), emissive_strength=3.2)
    k.box("lantern_cap", "iron", 0.14, 0.05, 0.14, at=(0.55, 1.74, 1.34), bevel=0.015)
    k.box("lantern_bar", "iron", 0.03, 0.2, 0.03, at=(0.55, 1.78, 1.34))
    return k.merge("cabin")


def well(palette=None, stone="stone", wood="wood", roof="terracotta", water="water", iron="iron"):
    """Stone well with shingled roof, crank, rope and hanging bucket (1.9 x 2.5 x 1.6 m)."""
    k = Kit(palette)
    prof = [(0, 0), (0.72, 0), (0.74, 0.22), (0.68, 0.5), (0.7, 0.78), (0.0, 0.78)]
    k.lathe("well_wall", stone, prof, seg=14, roughness=0.92)
    k.cyl("well_water", water, 0.62, 0.02, at=(0, 0.79, 0), seg=14, roughness=0.08, metallic=0.1)
    k.torus("well_rim", k.shade(stone, -0.1), 0.66, 0.085, at=(0, 0.83, 0), seg_major=14, seg_minor=5, roughness=0.9)
    for sx in (-0.62, 0.62):
        k.box("well_post", wood, 0.11, 1.75, 0.11, at=(sx, 0, 0), bevel=0.02)
    k.box("well_beam", wood, 1.5, 0.1, 0.1, at=(0, 1.72, 0), bevel=0.02)
    # roof ridge along X
    k.gable("well_roof", roof, 2.42, 1.9, 0.68, 1.9, thick=0.08, along="x", eave=0.05,
            ridge=k.shade(roof, -0.12), roughness=0.85)
    for sx in (-0.62, 0.62):                  # posts carry on up to the ridge, so the roof sits on them
        k.box("well_post", wood, 0.11, 0.69, 0.11, at=(sx, 1.74, 0), bevel=0.02)
    # axle, crank, rope, bucket
    k.cyl("well_axle", wood, 0.06, 1.42, at=(-0.71, 1.52, 0), rot=("z", -90), seg=8)
    k.cyl("well_crank", iron, 0.03, 0.22, at=(0.74, 1.52, 0), rot=("z", -90), seg=6, metallic=0.8, roughness=0.4)
    k.box("well_crank_handle", iron, 0.05, 0.24, 0.05, at=(0.94, 1.34, 0), bevel=0.015, metallic=0.8, roughness=0.4)
    k.cyl("well_rope", "rope", 0.018, 0.42, at=(0, 1.1, 0), seg=5)
    k.cyl("well_bucket", wood, 0.14, 0.24, at=(0, 0.86, 0), seg=10, bevel=0.01)
    k.torus("well_bucket_band", iron, 0.143, 0.018, at=(0, 1.04, 0), seg_major=10, seg_minor=4, metallic=0.8, roughness=0.4)
    k.torus("well_bucket_handle", iron, 0.145, 0.015, at=(0, 1.1, 0), rot=("x", 90), seg_major=10, seg_minor=4, metallic=0.8, roughness=0.4)
    return k.merge("well")


def campfire(palette=None, stone="stone", wood="bark", ember="ember"):
    """Stone-ringed campfire with crossed logs and a layered emissive flame (1.2 x 0.8 m)."""
    k = Kit(palette)
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.sphere("fire_ring_stone", k.shade(stone, -0.08 + 0.16 * (i % 3 == 0)), 0.13,
                 at=(math.cos(a) * 0.43, 0.07, math.sin(a) * 0.43), subdiv=0, scale=(1.15, 0.72, 1.0), roughness=0.95)
    for i in range(3):
        a = i * math.pi / 3 + 0.3
        k.cyl("fire_log", wood, 0.065, 0.8, at=(-0.4 * math.cos(a), 0.085 + 0.05 * i, -0.4 * math.sin(a)),
              rot=[("z", 90), ("y", math.degrees(a))], seg=7, roughness=0.9)
    k.sphere("fire_ember", ember, 0.11, at=(0.05, 0.05, 0.02), subdiv=0, scale=(1.5, 0.35, 1.3),
             emissive=k.col(ember), emissive_strength=2.2)
    add_flame(k, (0, 0.1, 0), height=0.52, width=0.2, strength=2.6)
    add_halo(k, (0, 0.46, 0), radius=0.44, color="ember", alpha=0.24, strength=1.8)
    return k.merge("campfire")


def lantern_post(palette=None, iron="iron", stone="stone", glow="glow"):
    """Curved iron street lantern with a warm glowing glass lantern (0.6 x 2.6 m)."""
    k = Kit(palette)
    k.cyl("lamp_base", stone, 0.17, 0.16, seg=8, bevel=0.03, roughness=0.9)
    k.cyl("lamp_post", iron, 0.045, 2.05, at=(0, 0.16, 0), seg=8, metallic=0.7, roughness=0.45)
    k.cyl("lamp_collar", iron, 0.075, 0.07, at=(0, 0.24, 0), seg=8, metallic=0.7, roughness=0.45)
    k.tube("lamp_arm", iron, [(0.0, 2.2, -0.05), (0.0, 2.42, 0.02), (0.12, 2.5, 0.05), (0.28, 2.46, 0.05), (0.36, 2.36, 0.05)],
           r=0.032, seg=6, smooth=5, metallic=0.7, roughness=0.45)
    lx, ly, lz = 0.36, 2.36, 0.05
    k.cyl("lantern_ring", iron, 0.025, 0.05, at=(lx, ly - 0.05, lz), seg=6, metallic=0.7, roughness=0.45)
    k.cone("lantern_cap", iron, 0.16, 0.12, at=(lx, ly - 0.22, lz), seg=6, metallic=0.7, roughness=0.45)
    k.cone("lantern_cap", iron, 0.17, 0.1, at=(lx, ly - 0.3, lz), seg=6, metallic=0.7, roughness=0.45)
    k.box("lantern_glass", glow, 0.17, 0.24, 0.17, at=(lx, ly - 0.53, lz), bevel=0.035, emissive=k.col(glow),
          emissive_strength=3.0, roughness=0.2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("lantern_frame", iron, 0.022, 0.26, 0.022, at=(lx + sx * 0.09, ly - 0.54, lz + sz * 0.09),
                  metallic=0.7, roughness=0.45)
    k.box("lantern_bottom", iron, 0.2, 0.035, 0.2, at=(lx, ly - 0.565, lz), metallic=0.7, roughness=0.45)
    add_halo(k, (lx, ly - 0.41, lz), radius=0.36, color="glow", alpha=0.24, strength=2.0)
    return k.merge("lantern_post")


# -------------------------------------------------------------- furniture ----

def bench(palette=None, wood="wood", iron="iron", fabric=None):
    """Garden bench: wooden slats on an iron frame (1.65 x 0.9 x 0.62 m)."""
    k = Kit(palette)
    for i in range(3):
        k.box("bench_slat", k.shade(wood, -0.04 * i), 1.6, 0.055, 0.14, at=(0, 0.44, -0.12 + i * 0.16),
              bevel=0.015, roughness=0.7)
    for i in range(3):
        k.box("bench_back", k.shade(wood, -0.03 * i), 1.6, 0.13, 0.05, at=(0, 0.58 + i * 0.16, -0.3 - i * 0.035),
              rot=("x", -12), bevel=0.015, roughness=0.7)
    for sx in (-0.68, 0.68):
        k.box("bench_leg", iron, 0.06, 0.44, 0.05, at=(sx, 0, 0.2), metallic=0.6, roughness=0.5)
        k.box("bench_leg", iron, 0.06, 0.44, 0.05, at=(sx, 0, -0.22), metallic=0.6, roughness=0.5)
        k.box("bench_rail", iron, 0.06, 0.05, 0.52, at=(sx, 0.36, -0.01), metallic=0.6, roughness=0.5)
        k.tube("bench_arm", iron, [(sx, 0.44, -0.28), (sx, 0.62, -0.12), (sx, 0.64, 0.12), (sx, 0.55, 0.27)],
               r=0.032, seg=6, smooth=4, metallic=0.6, roughness=0.5)
        k.box("bench_backpost", iron, 0.055, 0.62, 0.055, at=(sx, 0.46, -0.3), rot=("x", -10), metallic=0.6, roughness=0.5)
    return k.merge("bench")


def picket_fence(palette=None, wood="cream", length=2.0, pickets=7, height=0.8):
    """White picket fence segment with pointed pickets and two rails (2.0 x 0.95 m)."""
    k = Kit(palette)
    w = k.col(wood)
    for y in (0.28, 0.58):
        k.box("fence_rail", k.shade(w, -0.06), length, 0.07, 0.045, at=(0, y, -0.04), bevel=0.01)
    for i in range(pickets):
        x = -length / 2 + length * (i + 0.5) / pickets
        h = height * (0.92 if i % 2 else 1.0)
        k.box("fence_picket", w, 0.105, h, 0.035, at=(x, 0.02, 0), bevel=0.01)
        k.cone("fence_picket", w, 0.075, 0.11, at=(x, 0.02 + h, 0), seg=4, rot=("y", 45))
    for sx in (-length / 2, length / 2):
        k.box("fence_post", k.shade(w, -0.08), 0.12, height + 0.14, 0.12, at=(sx, 0, 0), bevel=0.02)
        k.sphere("fence_post_cap", w, 0.075, at=(sx, height + 0.14, 0), subdiv=0)
    return k.merge("picket_fence")


def mailbox(palette=None, body="red", wood="wood_dark", iron="iron", gold="gold"):
    """Bouncy cartoon mailbox on a wooden post with a raised flag (0.45 x 1.45 m)."""
    k = Kit(palette)
    k.box("mailbox_post", wood, 0.11, 0.95, 0.11, at=(0, 0, 0), bevel=0.02)
    k.box("mailbox_base", wood, 0.3, 0.05, 0.34, at=(0, 0.95, 0), bevel=0.015)
    k.box("mailbox_body", body, 0.3, 0.2, 0.52, at=(0, 1.0, 0), bevel=0.025, roughness=0.45)
    k.cyl("mailbox_top", body, 0.15, 0.52, at=(0, 1.2, -0.26), rot=("x", 90), seg=12, roughness=0.45)
    k.box("mailbox_door", k.shade(body, -0.12), 0.24, 0.18, 0.03, at=(0, 1.03, 0.265), bevel=0.01, roughness=0.45)
    k.sphere("mailbox_knob", gold, 0.03, at=(0, 1.22, 0.285), subdiv=0, metallic=0.9, roughness=0.3)
    k.cyl("mailbox_flag_pole", gold, 0.016, 0.3, at=(0.17, 1.03, 0.02), seg=5, metallic=0.9, roughness=0.3)
    k.box("mailbox_flag", "hazard", 0.03, 0.09, 0.14, at=(0.19, 1.26, 0.06), bevel=0.01, roughness=0.45)
    return k.merge("mailbox")


def garden_plot(palette=None, wood="wood", soil="soil", leaf="leaf", crop="orange"):
    """Raised wooden vegetable bed with soil rows, cabbages and carrots (1.5 x 0.5 x 1.1 m)."""
    k = Kit(palette)
    for sx in (-0.7, 0.7):
        k.box("plot_board", wood, 0.08, 0.2, 1.06, at=(sx, 0, 0), bevel=0.015, roughness=0.8)
    for sz in (-0.49, 0.49):
        k.box("plot_board", k.shade(wood, -0.05), 1.48, 0.2, 0.08, at=(0, 0, sz), bevel=0.015, roughness=0.8)
    k.box("plot_soil", soil, 1.32, 0.16, 0.9, at=(0, 0.02, 0), roughness=0.95)
    for i in range(3):
        z = -0.28 + i * 0.28
        k.box("plot_row", k.shade(soil, -0.12), 1.14, 0.05, 0.14, at=(0, 0.16, z), bevel=0.03, roughness=0.95)
        for j in range(3):
            x = -0.38 + j * 0.38
            if i == 1:      # cabbages
                _plant_leaves(k, x, 0.19, z, leaf=leaf, n=6, r=0.115, seed=i * 3 + j)
                k.sphere("cabbage_heart", k.shade(leaf, -0.15), 0.06, at=(x, 0.27, z), subdiv=0)
            elif i == 0:    # carrots: leafy top + orange shoulder peeking out
                k.cone("carrot_top", leaf, 0.075, 0.2, at=(x, 0.2, z), seg=6, roughness=0.75)
                k.sphere("carrot_root", crop, 0.055, at=(x, 0.2, z), subdiv=0, scale=(1.0, 0.6, 1.0))
            else:           # flowers
                _flower(k, x, 0.2, z, ("pink", "yellow", "purple")[j], stem=0.2, scale=1.1)
    return k.merge("garden_plot")


def bookshelf(palette=None, wood="wood", height=1.8, width=1.0, depth=0.32):
    """Tall wooden bookshelf filled with a rainbow of books and a little plant (1.0 x 1.95 m)."""
    k = Kit(palette)
    h, w, d = height, width, depth
    k.box("shelf_back", k.shade(wood, -0.18), w, h, 0.04, at=(0, 0, -d / 2 + 0.02), roughness=0.8)
    for sx in (-1, 1):
        k.box("shelf_side", wood, 0.07, h, d, at=(sx * (w / 2 - 0.035), 0, 0), bevel=0.012, roughness=0.75)
    k.box("shelf_plinth", k.shade(wood, -0.1), w, 0.12, d, at=(0, 0, 0), bevel=0.02)
    k.box("shelf_top", wood, w + 0.08, 0.07, d + 0.05, at=(0, h - 0.07, 0.01), bevel=0.02)
    colors = ("red", "blue", "yellow", "green", "purple", "teal", "pink", "orange")
    rows = 4
    for r in range(rows):
        y = 0.12 + r * ((h - 0.2) / rows)
        k.box("shelf_board", k.shade(wood, -0.04), w - 0.1, 0.045, d - 0.03, at=(0, y, 0.01))
        if r == rows - 1:
            # plant + a lying stack instead of a full row
            _plant_leaves(k, w * 0.28, y + 0.05, 0.02, leaf="leaf", n=5, r=0.1, seed=5)
            k.cyl("shelf_pot", "terracotta", 0.075, 0.11, at=(w * 0.28, y + 0.045, 0.02), seg=8, bevel=0.015)
            for q in range(2):
                k.box("book", colors[(q + 3) % 8], 0.3, 0.045, 0.2, at=(-w * 0.14, y + 0.05 + q * 0.05, 0.02),
                      roughness=0.7)
            continue
        n = 7 if r % 2 == 0 else 6
        x = -w / 2 + 0.1
        for b in range(n):
            bw = 0.055 + 0.02 * ((b + r) % 3)
            bh = 0.24 + 0.05 * ((b * 3 + r) % 4) * 0.6
            col = colors[(b + r * 3) % 8]
            tilt = 8 if (b == n - 1 and r == 1) else 0
            k.box("book", col, bw, bh, 0.2, at=(x + bw / 2, y + 0.045, 0.065), rot=("z", tilt), roughness=0.7)
            if b % 2 == 0:
                k.box("book_band", "gold", bw + 0.004, 0.022, 0.205, at=(x + bw / 2, y + 0.045 + bh * 0.72, 0.065),
                      roughness=0.35, metallic=0.5)
            x += bw + 0.012
    return k.merge("bookshelf")


def bed(palette=None, wood="wood", sheet="cream", blanket="teal", pillow="cream", fabric="fabric"):
    """Wooden single bed with mattress, folded blanket, pillow and headboard (1.14 x 0.95 x 2.12 m)."""
    k = Kit(palette)
    k.box("bed_frame", wood, 1.08, 0.18, 2.0, at=(0, 0.16, 0), bevel=0.03, roughness=0.75)
    for sx in (-0.48, 0.48):
        for sz in (-0.92, 0.92):
            k.box("bed_leg", k.shade(wood, -0.12), 0.11, 0.18, 0.11, at=(sx, 0, sz), bevel=0.02)
    k.box("bed_headboard", wood, 1.12, 0.82, 0.09, at=(0, 0.16, -1.0), bevel=0.03, roughness=0.75)
    k.box("bed_headboard_panel", k.shade(wood, 0.12), 0.86, 0.5, 0.03, at=(0, 0.36, -0.945), bevel=0.02)
    k.box("bed_footboard", wood, 1.12, 0.42, 0.09, at=(0, 0.16, 1.0), bevel=0.03, roughness=0.75)
    k.box("bed_mattress", sheet, 0.98, 0.2, 1.88, at=(0, 0.34, 0), bevel=0.08, roughness=0.9)
    # blanket over the lower two thirds + folded cuff
    k.box("bed_blanket", blanket, 1.01, 0.09, 1.2, at=(0, 0.5, 0.3), bevel=0.045, roughness=0.9)
    k.box("bed_blanket_cuff", k.shade(k.col(blanket), -0.15), 1.02, 0.1, 0.18, at=(0, 0.5, -0.28), bevel=0.045, roughness=0.9)
    k.box("bed_blanket_stripe", pillow, 0.35, 0.006, 1.14, at=(0.0, 0.594, 0.32), roughness=0.9)
    k.box("bed_pillow", pillow, 0.68, 0.15, 0.36, at=(0, 0.53, -0.72), bevel=0.07, roughness=0.95)
    return k.merge("bed")


def sofa(palette=None, fabric="teal", cushion="cream", wood="wood_dark", accent="yellow"):
    """Two-seat cozy sofa with plump cushions, throw pillows and wooden feet (1.9 x 0.95 x 0.9 m)."""
    k = Kit(palette)
    base_col = k.col(fabric)
    for sx in (-0.82, 0.82):
        for sz in (-0.3, 0.3):
            k.cyl("sofa_foot", wood, 0.05, 0.14, at=(sx, 0, sz), seg=8, bevel=0.012)
    k.box("sofa_base", base_col, 1.86, 0.3, 0.84, at=(0, 0.12, 0), bevel=0.07, roughness=0.9)
    k.box("sofa_back", k.shade(base_col, -0.06), 1.86, 0.62, 0.2, at=(0, 0.4, -0.33), bevel=0.08, roughness=0.9)
    for sx in (-1, 1):
        k.box("sofa_arm", k.shade(base_col, -0.03), 0.24, 0.6, 0.86, at=(sx * 0.81, 0.2, 0), bevel=0.08, roughness=0.9)
    for sx in (-0.37, 0.37):
        k.box("sofa_cushion", k.shade(base_col, 0.08), 0.7, 0.16, 0.62, at=(sx, 0.41, 0.07), bevel=0.07, roughness=0.9)
    for sx in (-0.4, 0.4):
        k.box("sofa_back_cushion", k.shade(base_col, 0.04), 0.7, 0.46, 0.15, at=(sx, 0.56, -0.22),
              rot=("x", -10), bevel=0.06, roughness=0.9)
    k.box("sofa_pillow", accent, 0.36, 0.34, 0.12, at=(-0.58, 0.57, -0.08), rot=[("x", -18), ("z", 10)], bevel=0.06,
          roughness=0.92)
    k.box("sofa_pillow", cushion, 0.34, 0.32, 0.12, at=(0.6, 0.57, -0.08), rot=[("x", -18), ("z", -12)], bevel=0.06,
          roughness=0.92)
    return k.merge("sofa")


def fireplace(palette=None, stone="stone", brick=None, wood="wood", iron="iron", ember="ember", glow="glow"):
    """Stone fireplace with mantel, hearth, logs and glowing flame (2.0 x 2.9 x 1.15 m)."""
    k = Kit(palette)
    br = brick or k.shade(stone, -0.05)
    k.box("hearth", stone, 2.1, 0.12, 1.2, at=(0, 0, 0.1), bevel=0.03, roughness=0.92)
    k.box("firebox_surround", br, 1.86, 1.28, 0.78, at=(0, 0.12, -0.05), bevel=0.04, roughness=0.9)
    k.box("firebox_dark", "dark", 0.94, 0.84, 0.1, at=(0, 0.14, 0.335), roughness=0.95)     # recessed opening
    for sx in (-0.52, 0.52):
        k.box("firebox_pillar", stone, 0.16, 1.0, 0.2, at=(sx, 0.12, 0.36), bevel=0.035, roughness=0.9)
    k.box("firebox_lintel", stone, 1.2, 0.16, 0.2, at=(0, 1.12, 0.36), bevel=0.035, roughness=0.9)
    k.box("mantel", wood, 2.08, 0.14, 0.98, at=(0, 1.42, 0.04), bevel=0.035, roughness=0.7)
    k.box("chimney_breast", k.shade(br, -0.04), 1.2, 1.36, 0.62, at=(0, 1.56, -0.12), bevel=0.03, roughness=0.9)
    # fire
    for i, (dz, ry) in enumerate(((-0.07, 14), (0.07, -12), (0.0, 2))):
        k.rod("fire_log", "bark", 0.055, 0.6, at=(0, 0.22 + 0.075 * (i == 2), 0.38 + dz), axis="x", rot=("y", ry),
              seg=7, roughness=0.9)
    k.sphere("fire_ember", ember, 0.12, at=(0, 0.2, 0.4), subdiv=0, scale=(2.0, 0.35, 0.7), emissive=k.col(ember),
             emissive_strength=2.3)
    add_flame(k, (0, 0.24, 0.4), height=0.44, width=0.16, strength=2.6)
    for i, x in enumerate((-0.82, 0.84)):
        k.cyl("mantel_candle", "wax", 0.03, 0.14 + 0.04 * i, at=(x, 1.56, 0.28), seg=7)
        add_flame(k, (x, 1.72 + 0.04 * i, 0.28), height=0.11, width=0.04, strength=3.2, seg=5)
    k.box("mantel_clock", "wood_dark", 0.26, 0.3, 0.12, at=(0.0, 1.56, 0.2), bevel=0.03)
    k.cyl("mantel_clock_face", "cream", 0.085, 0.02, at=(0, 1.66, 0.26), rot=("x", 90), seg=12)
    return k.merge("fireplace")


def flower_pot(palette=None, pot="terracotta", leaf="leaf", color="pink", height=0.75):
    """Terracotta pot with a lush leafy plant and flowers (0.55 x 0.75 x 0.55 m)."""
    k = Kit(palette)
    prof = [(0, 0), (0.15, 0), (0.2, 0.26), (0.24, 0.3), (0.24, 0.38), (0.2, 0.38), (0.19, 0.33), (0, 0.33)]
    k.lathe("pot", pot, prof, seg=12, roughness=0.88)
    k.cyl("pot_soil", "soil", 0.19, 0.03, at=(0, 0.345, 0), seg=12, roughness=0.95)
    k.cyl("plant_stem", "leaf_dark", 0.022, height * 0.55, at=(0, 0.36, 0), seg=6)
    _plant_leaves(k, 0.0, 0.36 + height * 0.36, 0.0, leaf=leaf, n=7, r=0.24, seed=3)
    for i, a in enumerate((0.3, 2.2, 4.3)):
        fx, fz = math.cos(a) * 0.16, math.sin(a) * 0.16
        k.cyl("flower_stem", "leaf_dark", 0.012, 0.2, at=(fx * 0.6, 0.36 + height * 0.42, fz * 0.6), seg=5)
        _flower(k, fx, 0.36 + height * 0.42 + 0.2, fz, color if i != 1 else "yellow", stem=0.04, scale=1.25)
    return k.merge("flower_pot")


def scarecrow(palette=None, wood="wood", cloth="red", straw="yellow", hat="wood_dark", pants="blue"):
    """Friendly scarecrow with floppy hat, outstretched arms and straw tufts (1.5 x 2.1 m)."""
    k = Kit(palette)
    k.cyl("scarecrow_post", wood, 0.055, 1.75, seg=7, roughness=0.85)
    k.box("scarecrow_arms", wood, 1.36, 0.07, 0.07, at=(0, 1.3, 0), bevel=0.02)
    k.box("scarecrow_shirt", cloth, 0.56, 0.56, 0.24, at=(0, 0.86, 0), bevel=0.07, roughness=0.9)
    for sx in (-1, 1):
        k.box("scarecrow_sleeve", k.shade(k.col(cloth), -0.05), 0.34, 0.2, 0.2, at=(sx * 0.44, 1.23, 0), bevel=0.05, roughness=0.9)
        for s2 in (-1, 0, 1):
            k.cone("scarecrow_straw", straw, 0.035, 0.2, at=(sx * 0.72, 1.2 + 0.11 * s2, 0.03 * s2),
                   rot=("z", -sx * (70 + 15 * s2)), seg=5, roughness=0.9)
    k.box("scarecrow_pants", pants, 0.44, 0.3, 0.2, at=(0, 0.58, 0), bevel=0.06, roughness=0.9)
    for sx in (-0.12, 0.12):
        for s2 in (-1, 0, 1):
            k.cone("scarecrow_straw", straw, 0.03, 0.16, at=(sx + s2 * 0.06, 0.56, 0.07 * s2), rot=("x", 180), seg=5,
                   roughness=0.9)
    k.sphere("scarecrow_head", "cream", 0.19, at=(0, 1.6, 0), subdiv=1)
    k.sphere("scarecrow_eye", "dark", 0.028, at=(-0.07, 1.65, 0.165), subdiv=0)
    k.sphere("scarecrow_eye", "dark", 0.028, at=(0.07, 1.65, 0.165), subdiv=0)
    k.box("scarecrow_stitch", "dark", 0.12, 0.022, 0.02, at=(0, 1.55, 0.18), rot=("z", -8))
    k.box("scarecrow_stitch", "dark", 0.02, 0.1, 0.02, at=(0.06, 1.55, 0.18))
    k.cyl("scarecrow_hat_brim", hat, 0.36, 0.04, at=(0, 1.76, 0), seg=12, roughness=0.85)
    k.cyl("scarecrow_hat_crown", hat, 0.19, 0.2, at=(0, 1.78, 0), seg=10, bevel=0.04, roughness=0.85)
    k.cyl("scarecrow_hat_band", cloth, 0.197, 0.055, at=(0, 1.81, 0), seg=10, roughness=0.8)
    return k.merge("scarecrow")


def wheelbarrow(palette=None, wood="wood", iron="iron", soil="soil", leaf="leaf", crop="orange"):
    """Wooden wheelbarrow with spoked wheel, handles and a harvest load (1.3 x 0.9 x 0.85 m)."""
    k = Kit(palette)
    # tub: floor + 4 sloped sides made of boxes
    k.box("barrow_floor", wood, 0.62, 0.07, 0.78, at=(0, 0.34, 0.0), bevel=0.02, roughness=0.8)
    k.box("barrow_side", k.shade(k.col(wood), 0.05), 0.06, 0.34, 0.84, at=(-0.34, 0.34, 0), rot=("z", -14), bevel=0.015, roughness=0.8)
    k.box("barrow_side", k.shade(k.col(wood), 0.05), 0.06, 0.34, 0.84, at=(0.34, 0.34, 0), rot=("z", 14), bevel=0.015, roughness=0.8)
    k.box("barrow_end", wood, 0.7, 0.32, 0.06, at=(0, 0.34, -0.4), rot=("x", -12), bevel=0.015, roughness=0.8)
    k.box("barrow_front", wood, 0.7, 0.3, 0.06, at=(0, 0.34, 0.4), rot=("x", 12), bevel=0.015, roughness=0.8)
    # load: soil mound + carrots + leaves
    k.sphere("barrow_load", soil, 0.32, at=(0, 0.46, 0), subdiv=1, scale=(1.0, 0.55, 1.15), roughness=0.95)
    for i in range(3):
        x = -0.16 + i * 0.16
        k.cone("barrow_carrot", crop, 0.05, 0.2, at=(x, 0.62, 0.1 * (i - 1)), rot=("x", 60), seg=6, emissive=None, roughness=0.6)
        k.sphere("barrow_carrot_top", leaf, 0.07, at=(x, 0.68, 0.16 + 0.03 * i), subdiv=0, scale=(0.8, 0.7, 0.9))
    # handles (two rails extending back to -Z, tilted up)
    for sx in (-0.27, 0.27):
        k.box("barrow_handle", wood, 0.055, 0.055, 1.28, at=(sx, 0.34, -0.18), rot=("x", -10), bevel=0.015, roughness=0.8)
    # legs
    for sx in (-0.25, 0.25):
        k.box("barrow_leg", wood, 0.055, 0.34, 0.055, at=(sx, 0, -0.3), bevel=0.012)
    # wheel at the front (+Z)
    wy, wz = 0.25, 0.52
    k.torus("barrow_wheel", "dark", 0.2, 0.05, at=(0, wy, wz), rot=("z", 90), seg_major=14, seg_minor=6, roughness=0.85)
    k.rod("barrow_hub", iron, 0.06, 0.12, at=(0, wy, wz), axis="x", seg=8, metallic=0.6, roughness=0.45)
    for a in (0, 60, 120):
        k.box("barrow_spoke", wood, 0.035, 0.38, 0.03, at=(0, wy, wz), rot=("x", a), bevel=0.01, center=True)
    k.box("barrow_fork", wood, 0.07, 0.07, 0.42, at=(-0.29, 0.32, 0.38), rot=("x", 22), bevel=0.015, center=True)
    k.box("barrow_fork", wood, 0.07, 0.07, 0.42, at=(0.29, 0.32, 0.38), rot=("x", 22), bevel=0.015, center=True)
    return k.merge("wheelbarrow")


def tree_stump(palette=None, bark="bark", wood="cream", leaf="leaf"):
    """Mossy tree stump with root flares, growth rings and a tiny mushroom (0.95 x 0.5 m)."""
    k = Kit(palette)
    prof = [(0, 0), (0.4, 0), (0.37, 0.14), (0.33, 0.3), (0.35, 0.44), (0.3, 0.5), (0.0, 0.5)]
    k.lathe("stump_bark", bark, prof, seg=11, roughness=0.95)
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.4
        k.sphere("stump_root", k.shade(k.col(bark), -0.06), 0.15, at=(math.cos(a) * 0.38, 0.085, math.sin(a) * 0.38),
                 subdiv=0, scale=(1.5, 0.55, 0.7), rot=("y", -math.degrees(a)), roughness=0.95)
    k.cyl("stump_top", wood, 0.305, 0.025, at=(0, 0.495, 0), seg=11, roughness=0.8)
    k.torus("stump_ring1", k.shade(k.col(wood), -0.2), 0.11, 0.012, at=(0, 0.522, 0), seg_major=12, seg_minor=4, roughness=0.8)
    k.torus("stump_ring2", k.shade(k.col(wood), -0.2), 0.21, 0.012, at=(0, 0.522, 0), seg_major=14, seg_minor=4, roughness=0.8)
    # mossy patch + mushroom
    k.sphere("stump_moss", "moss", 0.14, at=(-0.23, 0.3, 0.17), subdiv=0, scale=(1.0, 0.45, 1.0), roughness=0.95)
    k.cyl("stump_shroom_stem", "cream", 0.028, 0.1, at=(0.31, 0.02, 0.24), seg=7)
    k.lathe("stump_shroom_cap", "red", [(0, 0.08), (0.1, 0.08), (0.085, 0.14), (0, 0.17)], at=(0.31, 0.0, 0.24), seg=9, roughness=0.6)
    return k.merge("tree_stump")


def tea_table(palette=None, wood="wood", fabric="pink", cream="cream", gold="gold"):
    """Round cafe table with a pot of tea, two cups and a small vase (1.3 x 0.85 x 1.3 m)."""
    k = Kit(palette)
    k.cyl("table_top", wood, 0.52, 0.06, at=(0, 0.72, 0), seg=18, bevel=0.02, roughness=0.6)
    k.cyl("table_post", k.shade(k.col(wood), -0.1), 0.06, 0.7, at=(0, 0.02, 0), seg=10)
    k.cyl("table_foot", k.shade(k.col(wood), -0.1), 0.3, 0.05, at=(0, 0, 0), seg=14, bevel=0.015)
    # cloth runner
    k.cyl("table_cloth", fabric, 0.535, 0.018, at=(0, 0.775, 0), seg=18, roughness=0.92)
    # teapot
    k.sphere("teapot", cream, 0.13, at=(0, 0.89, 0), subdiv=1, scale=(1.0, 0.82, 1.0), roughness=0.35)
    k.sphere("teapot_lid", gold, 0.045, at=(0, 1.01, 0), subdiv=0, metallic=0.7, roughness=0.3)
    k.tube("teapot_spout", cream, [(0.11, 0.9, 0), (0.19, 0.94, 0), (0.22, 1.02, 0)], r=0.024, seg=6, roughness=0.35)
    k.torus("teapot_handle", cream, 0.065, 0.018, at=(-0.14, 0.92, 0), rot=("x", 90), seg_major=10, seg_minor=5, roughness=0.35)
    # cups + saucers
    for i, sx in enumerate((-0.27, 0.27)):
        k.cyl("saucer", cream, 0.09, 0.015, at=(sx, 0.795, 0.2), seg=12, roughness=0.4)
        k.lathe("teacup", fabric if i else cream, [(0, 0), (0.04, 0), (0.06, 0.07), (0.052, 0.075), (0.035, 0.015), (0, 0.015)],
                at=(sx, 0.81, 0.2), seg=10, roughness=0.35)
    # vase with flower
    k.lathe("vase", "teal", [(0, 0), (0.05, 0), (0.075, 0.08), (0.045, 0.19), (0.06, 0.24), (0, 0.24)],
            at=(-0.22, 0.79, -0.2), seg=10, roughness=0.35)
    k.cyl("vase_stem", "leaf_dark", 0.01, 0.22, at=(-0.22, 1.03, -0.2), seg=5)
    k.sphere("vase_flower", "yellow", 0.06, at=(-0.22, 1.27, -0.2), subdiv=0)
    return k.merge("tea_table")


def hanging_sign(palette=None, wood="wood", iron="iron", board="wood_dark", emblem="gold"):
    """Shop sign on a bracket: original emblem is a simple painted mug, no text (0.95 x 2.2 m)."""
    k = Kit(palette)
    k.cyl("sign_post", wood, 0.065, 2.15, seg=8, roughness=0.8)
    k.box("sign_foot", "stone", 0.34, 0.14, 0.34, at=(0, 0, 0), bevel=0.04, roughness=0.9)
    k.box("sign_bracket", iron, 0.8, 0.05, 0.05, at=(0.36, 2.02, 0), bevel=0.015, metallic=0.6, roughness=0.45)
    k.tube("sign_brace", iron, [(0.02, 1.72, 0), (0.3, 1.9, 0), (0.62, 2.0, 0)], r=0.025, seg=6, smooth=4, metallic=0.6, roughness=0.45)
    for x in (0.25, 0.62):
        k.cyl("sign_chain", iron, 0.014, 0.16, at=(x, 1.86, 0), seg=5, metallic=0.6, roughness=0.45)
    k.box("sign_board", board, 0.74, 0.44, 0.06, at=(0.43, 1.42, 0), bevel=0.03, roughness=0.75)
    # emblem: steaming mug (original, generic)
    k.box("sign_emblem", emblem, 0.16, 0.16, 0.03, at=(0.43, 1.52, 0.04), bevel=0.025, roughness=0.4, metallic=0.4)
    k.torus("sign_emblem", emblem, 0.05, 0.015, at=(0.55, 1.61, 0.04), rot=("x", 90), seg_major=10, seg_minor=4, roughness=0.4, metallic=0.4)
    for dx in (-0.04, 0.02):
        k.tube("sign_steam", "cream", [(0.43 + dx, 1.7, 0.04), (0.45 + dx, 1.74, 0.04), (0.42 + dx, 1.79, 0.04)],
               r=0.012, seg=5, smooth=3, roughness=0.6)
    return k.merge("hanging_sign")


def bush(palette=None, leaf="leaf", berries="pink", size=0.8, seed=1):
    """Rounded garden bush with tiny berry flowers (0.8-1.0 m)."""
    k = Kit(palette)
    rnd = _rng(seed)
    for i in range(5):
        a = i * 2 * math.pi / 5 + rnd()
        r = size * (0.26 + 0.06 * rnd())
        k.sphere("bush_leaves", k.shade(leaf, -0.06 * (i % 2)), r, subdiv=0,
                 at=(math.cos(a) * size * 0.2, r * 0.86 + size * 0.04 * rnd(), math.sin(a) * size * 0.2),
                 scale=(1.0, 0.86, 1.0), roughness=0.85)
    k.sphere("bush_leaves", k.shade(leaf, -0.1), size * 0.34, subdiv=1, at=(0, size * 0.52, 0), scale=(1.0, 0.9, 1.0), roughness=0.85)
    for i in range(6):
        a = i * 1.9 + rnd()
        k.sphere("bush_berries", berries, size * 0.045, subdiv=0,
                 at=(math.cos(a) * size * 0.32, size * (0.4 + 0.3 * rnd()), math.sin(a) * size * 0.32))
    return k.merge("bush")


PROPS_COZY = {
    "cottage": cottage, "cabin": cabin, "well": well, "campfire": campfire, "lantern_post": lantern_post,
    "bench": bench, "picket_fence": picket_fence, "mailbox": mailbox, "garden_plot": garden_plot,
    "bookshelf": bookshelf, "bed": bed, "sofa": sofa, "fireplace": fireplace, "flower_pot": flower_pot,
    "scarecrow": scarecrow, "wheelbarrow": wheelbarrow, "tree_stump": tree_stump, "tea_table": tea_table,
    "hanging_sign": hanging_sign, "bush": bush,
}


def grass_patch(palette=None, leaf="leaf", leaf_dark="leaf_dark", size=2.0, density=260, height=0.42, seed=3,
                bend=None, wind=0.0):
    """Tileable patch of grass blades (size x size m) for ground cover.

    Every blade is a 3-segment tapered strip, root at y=0, so engines can bend it by height:
    the Unity export gives it the GameKit/Grass shader, which bends the blades away from
    whatever carries a GameKitGrassBender (the player, NPCs) and lets them spring back.
    bend  optional static bends for renders, e.g. [(x, z, radius)] flattens a trodden path
          (each entry pushes blades outward and down, strongest at the centre).
    wind  0..1 static lean in +X for a windswept look in renders.
    Materials are named grass_blade / grass_blade_dry so the Unity importer knows them.
    """
    import numpy as np
    from .mesh import Mesh
    rng = np.random.default_rng(seed)
    n = int(max(1, density) * size * size)
    xs = rng.uniform(-size / 2, size / 2, n)
    zs = rng.uniform(-size / 2, size / 2, n)
    hs = height * rng.uniform(0.55, 1.15, n)
    ws = rng.uniform(0.018, 0.032, n)
    ang = rng.uniform(0, 2 * math.pi, n)
    lean = rng.uniform(0.05, 0.35, n)
    lean_a = rng.uniform(0, 2 * math.pi, n)
    dry = rng.random(n) < 0.22
    bend = list(bend or [])
    out = {False: ([], []), True: ([], [])}
    seg_t = np.array([0.0, 0.38, 0.72, 1.0])
    seg_w = np.array([1.0, 0.82, 0.5, 0.0])
    for i in range(n):
        ca, sa = math.cos(ang[i]), math.sin(ang[i])
        lx, lz = math.cos(lean_a[i]) * lean[i] + wind * 0.8, math.sin(lean_a[i]) * lean[i]
        bx = bz = 0.0
        down = 0.0
        for (px, pz, pr) in bend:
            dx, dz = xs[i] - px, zs[i] - pz
            d = math.hypot(dx, dz)
            f = max(0.0, 1.0 - d / pr)
            f = f * f * (3 - 2 * f)
            if d > 1e-4:
                bx += dx / d * f * 1.1
                bz += dz / d * f * 1.1
            down = max(down, f)
        V, F = out[bool(dry[i])]
        base = sum(len(v) for v in [V]) and len(V)
        k0 = len(V)
        for t, w in zip(seg_t, seg_w):
            t2 = t * t
            ox = (lx + bx) * t2 * hs[i]
            oz = (lz + bz) * t2 * hs[i]
            y = hs[i] * t * (1.0 - 0.62 * down * t)
            # keep the blade length roughly constant when it bends
            lat = math.hypot(ox, oz)
            if lat > 1e-6:
                y = max(0.02 * t, min(y, math.sqrt(max((hs[i] * t) ** 2 - lat * lat * 0.6, 0.0))))
            hw = ws[i] * w
            V.append((xs[i] + ox - ca * hw, y, zs[i] + oz - sa * hw))
            if w > 0:
                V.append((xs[i] + ox + ca * hw, y, zs[i] + oz + sa * hw))
        # strip: v0 v1 | v2 v3 | v4 v5 | tip v6
        F += [(k0, k0 + 1, k0 + 3), (k0, k0 + 3, k0 + 2),
              (k0 + 2, k0 + 3, k0 + 5), (k0 + 2, k0 + 5, k0 + 4),
              (k0 + 4, k0 + 5, k0 + 6)]
    k = Kit(palette)
    for is_dry, (V, F) in out.items():
        if not V:
            continue
        col = k.shade(leaf, 0.12) if is_dry else leaf
        if is_dry:
            col = k.shade("wheat", 0.0) if palette is not None and _has(palette, "wheat") else k.shade(leaf, 0.22)
        k.add(Mesh(V, F, name="grass"), "grass_blade_dry" if is_dry else "grass_blade", col,
              double_sided=True, roughness=0.9)
    k.box("grass_soil", leaf_dark, size, 0.02, size, at=(0, -0.019, 0), roughness=0.95)
    return k.merge("grass_patch")


def _has(palette, name):
    try:
        palette[name]
        return True
    except Exception:
        return False
