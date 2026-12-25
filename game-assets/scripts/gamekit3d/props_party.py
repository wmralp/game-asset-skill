"""Party / social-deduction props: meeting room, voting gear, task stations, decor and party items.

Bright, chunky and readable: saturated party colours (red/pink/teal/yellow/purple), gold trim,
emissive highlights and halos. Y up, metres, base pivot, front +Z.
"""
import math

from .props import Kit, add_flame, add_halo
from .mesh import rounded_rect_outline, star_outline, heart_outline, ngon_outline, circle_outline, disc, quad

TAU = 2 * math.pi
PARTY = ("confetti", "pink", "teal", "yellow", "purple", "orange", "balloon_red", "balloon_blue")


def _c(k, color, fb="pink"):
    try:
        return k.col(color)
    except KeyError:
        return k.col(fb)


def _star2d(points=5, r=0.5, inner=0.46, rot=0.0):
    return star_outline(r, points, inner) if rot == 0.0 else [(x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot))
                                                              for x, y in star_outline(r, points, inner)]


# -------------------------------------------------------------- meeting room ----

def meeting_table(palette=None, wood="wood", wood_dark="wood_dark", metal="metal", gold="gold", glow="glow", accent="teal",
                  red="red", floor="stone", radius=0.95, seats=6):
    """Round council table with pedestal, inlay ring, glowing centre call-button and six colour-coded stools (1.9 m across)."""
    k = Kit(palette)
    R = radius
    y_top = 0.76
    # pedestal
    k.lathe("table_foot", k.shade(_c(k, "wood_dark"), 0.15), [(0, 0), (R * 0.5, 0), (R * 0.52, 0.045), (R * 0.38, 0.08), (R * 0.2, 0.11),
                                                               (R * 0.15, 0.16), (0, 0.16)], seg=24, roughness=0.6)
    k.lathe("table_column", _c(k, wood_dark), [(0, 0.14), (R * 0.13, 0.14), (R * 0.11, 0.3), (R * 0.16, 0.5), (R * 0.11, 0.62),
                                               (R * 0.22, 0.68), (0, 0.68)], seg=20, roughness=0.55)
    k.torus("table_ring", _c(k, gold), R * 0.16, 0.03, at=(0, 0.46, 0), seg_major=22, seg_minor=6, metallic=0.82, roughness=0.34)
    # top
    k.lathe("table_top", _c(k, wood), [(0, 0), (R, 0), (R, 0.055), (R - 0.06, 0.085), (0, 0.085)], at=(0, 0.67, 0), seg=32, roughness=0.48)
    k.torus("table_edge", _c(k, gold), R - 0.02, 0.028, at=(0, 0.72, 0), seg_major=34, seg_minor=6, metallic=0.82, roughness=0.34)
    k.torus("table_inlay", _c(k, glow), R * 0.72, 0.014, at=(0, 0.759, 0), seg_major=36, seg_minor=4, emissive=k.col(glow),
            emissive_strength=2.4, roughness=0.25)
    k.torus("table_inlay2", _c(k, accent), R * 0.42, 0.012, at=(0, 0.759, 0), seg_major=28, seg_minor=4, emissive=k.col(accent),
            emissive_strength=2.2, roughness=0.25)
    # centre call button (red dome, gold collar)
    k.lathe("table_call_base", _c(k, "metal"), [(0, 0), (0.16, 0), (0.16, 0.03), (0.12, 0.06), (0, 0.06)], at=(0, 0.755, 0), seg=18,
            metallic=0.75, roughness=0.4)
    k.torus("table_call_ring", _c(k, gold), 0.15, 0.02, at=(0, 0.79, 0), seg_major=20, seg_minor=5, metallic=0.85, roughness=0.32)
    k.lathe("table_call_dome", _c(k, red), [(0, 0), (0.115, 0), (0.12, 0.025), (0.1, 0.07), (0.05, 0.095), (0, 0.1)], at=(0, 0.805, 0),
            seg=18, roughness=0.26, emissive=_c(k, red), emissive_strength=0.7)
    k.sphere("table_call_shine", "cream", 0.035, at=(-0.04, 0.89, 0.035), subdiv=0, scale=(1.0, 0.45, 1.0), roughness=0.12)
    add_halo(k, (0, 1.06, 0), radius=0.22, color=red, alpha=0.16, strength=2.0)
    # place settings + stools
    cols = ("red", "teal", "yellow", "purple", "orange", "pink", "green", "blue")
    for i in range(max(2, min(seats, 8))):
        a = TAU * i / max(2, min(seats, 8)) + 0.35
        c, s = math.cos(a), math.sin(a)
        # place mat / coaster
        k.cyl("table_mat", _c(k, cols[i % len(cols)], "pink"), 0.13, 0.012, at=(c * R * 0.62, 0.755, s * R * 0.62), seg=14,
              roughness=0.6)
        k.cyl("table_cup", "cream", 0.042, 0.075, at=(c * R * 0.74 + 0.03, 0.76, s * R * 0.74), seg=10, roughness=0.35)
        k.torus("table_cup_handle", "cream", 0.026, 0.009, at=(c * R * 0.74 + 0.03 + c * 0.05, 0.8, s * R * 0.74 + s * 0.05),
                rot=[("x", 90), ("y", -math.degrees(a))], seg_major=8, seg_minor=4, roughness=0.35)
        # stool
        sx, sz = c * (R + 0.42), s * (R + 0.42)
        face = [("y", -math.degrees(a) + 90)]
        k.lathe("stool_base", _c(k, "metal"), [(0, 0), (0.2, 0), (0.2, 0.03), (0.06, 0.06), (0.05, 0.34), (0, 0.34)], at=(sx, 0, sz), seg=14,
                metallic=0.65, roughness=0.45)
        k.cyl("stool_seat", _c(k, cols[i % len(cols)], "pink"), 0.21, 0.08, at=(sx, 0.34, sz), seg=18, bevel=0.03, roughness=0.45)
        k.box("stool_back", _c(k, cols[i % len(cols)], "pink"), 0.34, 0.26, 0.06,
              at=(sx - c * 0.2, 0.46, sz - s * 0.2), rot=face, center=True, bevel=0.025, roughness=0.45)
        k.box("stool_back_post", _c(k, "metal"), 0.05, 0.26, 0.05, at=(sx - c * 0.19, 0.4, sz - s * 0.19), rot=face, bevel=0.012,
              metallic=0.7, roughness=0.42)
    return k.merge("meeting_table")


def podium(palette=None, wood="wood", wood_dark="wood_dark", gold="gold", red="red", blue="blue", glow="glow",
           stone="stone", metal="metal", cream="cream"):
    """Speaker podium: stepped stone base, wooden column with gilded star crest, tilted lectern top with lip, gooseneck mic and side banners (1.45 m)."""
    k = Kit(palette)
    k.box("podium_step", _c(k, stone), 1.0, 0.1, 0.8, at=(0, 0, 0), bevel=0.03, roughness=0.82)
    k.box("podium_step2", _c(k, "wood_dark"), 0.84, 0.1, 0.66, at=(0, 0.1, 0), bevel=0.028, roughness=0.6)
    k.box("podium_column", _c(k, wood), 0.56, 0.82, 0.44, at=(0, 0.2, -0.02), bevel=0.035, roughness=0.5)
    k.box("podium_panel", _c(k, "wood_dark"), 0.4, 0.62, 0.04, at=(0, 0.3, 0.2), bevel=0.03, roughness=0.55)
    k.box("podium_panel_inlay", _c(k, gold), 0.28, 0.46, 0.025, at=(0, 0.38, 0.215), bevel=0.02, metallic=0.82, roughness=0.34)
    k.prism("podium_star", _c(k, gold), _star2d(5, 0.13, 0.46), 0.03, at=(0, 0.61, 0.22), bevel=0.012, metallic=0.88, roughness=0.3)
    k.prism("podium_star_inner", _c(k, red), _star2d(5, 0.06, 0.5), 0.03, at=(0, 0.61, 0.235), bevel=0.008, roughness=0.4)
    # side pilasters
    for sx in (-1, 1):
        k.box("podium_pilaster", _c(k, gold), 0.06, 0.84, 0.06, at=(sx * 0.3, 0.2, 0.2), bevel=0.02, metallic=0.82, roughness=0.34)
        k.box("podium_pilaster_cap", _c(k, gold), 0.09, 0.05, 0.09, at=(sx * 0.3, 1.02, 0.2), bevel=0.018, metallic=0.85, roughness=0.32)
    # sloped top
    ty = 1.06
    tilt = -20
    k.box("podium_top", _c(k, wood), 0.76, 0.06, 0.54, at=(0, ty, 0.05), rot=("x", tilt), center=True, bevel=0.025, roughness=0.45)
    k.box("podium_top_inlay", _c(k, gold), 0.64, 0.015, 0.4, at=(0, ty + 0.022, 0.04), rot=("x", tilt), center=True, bevel=0.008,
          metallic=0.82, roughness=0.33)
    k.box("podium_lip", _c(k, gold), 0.8, 0.07, 0.06, at=(0, ty - 0.095, 0.3), rot=("x", tilt), center=True, bevel=0.02, metallic=0.85,
          roughness=0.32)
    k.box("podium_glow", _c(k, glow), 0.66, 0.016, 0.02, at=(0, ty - 0.055, 0.3), rot=("x", tilt), center=True, emissive=k.col(glow),
          emissive_strength=2.6, roughness=0.25)
    # notes sheet + glass
    k.box("podium_notes", _c(k, cream), 0.26, 0.012, 0.17, at=(0.14, ty + 0.04, 0.08), rot=("x", tilt), center=True, roughness=0.85)
    k.cyl("podium_glass", "glass", 0.038, 0.11, at=(-0.2, ty + 0.02, 0.1), seg=10, roughness=0.08, alpha=0.6)
    # gooseneck microphone
    k.cyl("podium_mic_base", _c(k, "metal"), 0.045, 0.025, at=(-0.04, ty + 0.03, 0.02), seg=10, metallic=0.75, roughness=0.4)
    k.tube("podium_mic_neck", _c(k, "metal"), [(-0.04, ty + 0.05, 0.02), (-0.04, ty + 0.17, 0.0), (-0.02, ty + 0.25, 0.06),
                                               (-0.02, ty + 0.31, 0.12)], r=0.011, seg=6, smooth=4, metallic=0.8, roughness=0.35)
    k.sphere("podium_mic_head", "dark", 0.04, at=(-0.02, ty + 0.34, 0.135), subdiv=1, scale=(0.85, 1.2, 0.85), rot=("x", 40), roughness=0.5,
             metallic=0.4)
    # side banners
    for sx, col in ((-1, red), (1, blue)):
        k.rod("podium_arm", _c(k, "metal"), 0.022, 0.34, at=(sx * 0.5, 1.28, 0.0), axis="x", seg=7, metallic=0.75, roughness=0.4)
        k.box("podium_cloth", _c(k, col), 0.2, 0.72, 0.03, at=(sx * 0.55, 0.58, 0.0), bevel=0.012, roughness=0.8)
        k.box("podium_cloth_trim", _c(k, gold), 0.22, 0.05, 0.04, at=(sx * 0.55, 1.28, 0.0), bevel=0.014, metallic=0.82, roughness=0.34)
        k.prism("podium_cloth_star", _c(k, gold), _star2d(5, 0.07, 0.46), 0.02, at=(sx * 0.55, 0.96, 0.024), bevel=0.008, metallic=0.85,
                roughness=0.32)
        k.box("podium_cloth_tail", _c(k, col), 0.14, 0.1, 0.03, at=(sx * 0.55, 0.5, 0.0), rot=("z", sx * 30), center=True, bevel=0.008,
              roughness=0.8)
    add_halo(k, (0, 1.05, 0.28), radius=0.34, color=glow, alpha=0.12, strength=1.9)
    return k.merge("podium")


def voting_booth(palette=None, wood="wood", wood_dark="wood_dark", curtain="red", gold="gold", stage="stage", glow="glow",
                 metal="metal", cream="cream", accent="teal"):
    """Polling booth: wooden platform, panelled back and side walls, scalloped red curtain halves, writing shelf with ballot slip, star header and lamp (2.3 m)."""
    k = Kit(palette)
    H = 1.92
    k.box("booth_platform", _c(k, wood_dark), 1.36, 0.14, 1.2, at=(0, 0, 0), bevel=0.035, roughness=0.6)
    k.box("booth_platform_top", _c(k, wood), 1.28, 0.03, 1.12, at=(0, 0.14, 0), bevel=0.02, roughness=0.5)
    y0 = 0.17
    k.box("booth_back", _c(k, wood), 1.24, H, 0.08, at=(0, y0, -0.52), bevel=0.03, roughness=0.52)
    k.box("booth_back_panel", _c(k, "wood_dark"), 1.0, 1.45, 0.03, at=(0, y0 + 0.2, -0.475), bevel=0.025, roughness=0.56)
    for sx in (-1, 1):
        k.box("booth_side", _c(k, wood), 0.09, H, 1.02, at=(sx * 0.575, y0, -0.02), bevel=0.025, roughness=0.52)
        k.box("booth_side_panel", _c(k, curtain), 0.03, 1.1, 0.7, at=(sx * 0.525, y0 + 0.34, -0.04), bevel=0.02, roughness=0.52)
        k.box("booth_side_trim", _c(k, gold), 0.11, 0.06, 1.06, at=(sx * 0.575, y0 + H - 0.04, -0.02), bevel=0.02, metallic=0.82,
              roughness=0.34)
    # writing shelf on the back wall
    sy = 1.08
    k.box("booth_shelf", _c(k, wood), 1.0, 0.05, 0.36, at=(0, sy, -0.3), bevel=0.02, roughness=0.48)
    for sx in (-1, 1):
        k.box("booth_shelf_bracket", _c(k, gold), 0.05, 0.2, 0.2, at=(sx * 0.4, sy - 0.2, -0.38), bevel=0.016, metallic=0.82, roughness=0.34)
    # ballot slip + pen
    k.box("booth_slip", _c(k, cream), 0.18, 0.01, 0.26, at=(0.1, sy + 0.05, -0.28), rot=("y", 12), bevel=0.004, roughness=0.85)
    for i in range(4):
        k.box("booth_slip_line", "dark", 0.11 - (i % 2) * 0.03, 0.004, 0.014, at=(0.09 + (i % 2) * 0.01, sy + 0.057, -0.35 + i * 0.045),
              rot=("y", 12), roughness=0.7)
    k.box("booth_slip_check", _c(k, accent), 0.035, 0.006, 0.035, at=(0.17, sy + 0.058, -0.2), rot=("y", 12), roughness=0.5)
    k.rod("booth_pen", _c(k, accent), 0.012, 0.16, at=(-0.28, sy + 0.065, -0.28), axis="x", rot=("y", 28), seg=6, roughness=0.4)
    k.rod("booth_pen_cap", _c(k, gold), 0.014, 0.04, at=(-0.36, sy + 0.065, -0.33), axis="x", rot=("y", 28), seg=6, metallic=0.82,
          roughness=0.34)
    k.cyl("booth_ink", _c(k, "metal"), 0.03, 0.055, at=(0.3, sy + 0.05, -0.18), seg=10, metallic=0.7, roughness=0.4)
    # curtain rail + curtain halves pulled to the sides
    ry = y0 + H - 0.12
    k.rod("booth_rail", _c(k, gold), 0.024, 1.04, at=(0, ry, 0.47), axis="x", seg=8, metallic=0.85, roughness=0.32)
    for sx in (-1, 1):
        for s in (0, 1):
            k.torus("booth_rail_ring", _c(k, gold), 0.038, 0.01, at=(sx * (0.2 + s * 0.3), ry, 0.47), rot=("y", 90), seg_major=10,
                    seg_minor=4, metallic=0.85, roughness=0.32)
        # gathered curtain bundle: three overlapping vertical folds
        for s in range(3):
            x = sx * (0.38 + s * 0.075)
            rr = 0.085 - s * 0.014
            k.cyl("booth_curtain", _c(k, curtain), rr, ry - y0 - 0.05, at=(x, y0 + 0.02, 0.47 + (s % 2) * 0.02), seg=10, bevel=0.025,
                  roughness=0.72, scale=(1.0, 1.0, 0.7))
        k.box("booth_curtain_tie", _c(k, gold), 0.26, 0.05, 0.14, at=(sx * 0.46, y0 + 0.6, 0.47), bevel=0.02, metallic=0.82, roughness=0.34)
    # header board
    hy = y0 + H
    k.box("booth_header", _c(k, stage), 1.46, 0.32, 0.16, at=(0, hy, 0.0), bevel=0.04, roughness=0.5)
    k.box("booth_header_trim", _c(k, gold), 1.5, 0.055, 0.2, at=(0, hy + 0.0, 0.0), bevel=0.02, metallic=0.85, roughness=0.32)
    k.box("booth_header_trim", _c(k, gold), 1.5, 0.055, 0.2, at=(0, hy + 0.27, 0.0), bevel=0.02, metallic=0.85, roughness=0.32)
    k.prism("booth_header_star", _c(k, gold), _star2d(5, 0.105, 0.46), 0.04, at=(0, hy + 0.16, 0.085), bevel=0.014, metallic=0.88,
            roughness=0.3)
    for sx in (-1, 1):
        k.box("booth_header_stripe", _c(k, glow), 0.4, 0.035, 0.02, at=(sx * 0.42, hy + 0.14, 0.085), bevel=0.01, emissive=k.col(glow),
              emissive_strength=2.8, roughness=0.25)
        k.sphere("booth_bulb", "cream", 0.045, at=(sx * 0.65, hy + 0.05, 0.09), subdiv=0, emissive=k.col(glow), emissive_strength=3.2,
                 roughness=0.15)
        k.sphere("booth_bulb", "cream", 0.045, at=(sx * 0.65, hy + 0.26, 0.09), subdiv=0, emissive=k.col(glow), emissive_strength=3.2,
                 roughness=0.15)
    # hanging lamp inside
    k.rod("booth_lamp_cord", "dark", 0.008, 0.34, at=(0, hy - 0.16, -0.05), axis="y", seg=5, roughness=0.7)
    k.lathe("booth_lamp_shade", _c(k, accent), [(0.02, 0), (0.16, 0.1), (0.17, 0.12), (0.15, 0.12), (0.02, 0.02)], at=(0, hy - 0.42, -0.05),
            seg=16, roughness=0.4, metallic=0.3)
    k.sphere("booth_lamp_bulb", "cream", 0.06, at=(0, hy - 0.44, -0.05), subdiv=1, emissive=k.col(glow), emissive_strength=3.4,
             roughness=0.12)
    add_halo(k, (0, hy - 0.44, -0.05), radius=0.24, color=glow, alpha=0.22, strength=2.2)
    add_halo(k, (0, hy + 0.16, 0.2), radius=0.36, color=glow, alpha=0.14, strength=1.9)
    return k.merge("voting_booth")


def ballot_box(palette=None, wood="wood_dark", wood2="wood", glass="glass", gold="gold", cream="cream", stage="stage",
               glow="glow", red="red", green="green", metal="metal", accent="teal"):
    """Ballot box on a pedestal: transparent locked box full of slips, gold-trimmed lid with slot, padlock, red/green counters, star finial (1.55 m)."""
    k = Kit(palette)
    # pedestal
    k.box("ballot_foot", _c(k, wood), 0.62, 0.1, 0.62, at=(0, 0, 0), bevel=0.03, roughness=0.58)
    k.box("ballot_column", _c(k, "wood2"), 0.4, 0.68, 0.4, at=(0, 0.1, 0), bevel=0.035, roughness=0.5)
    k.box("ballot_column_trim", _c(k, gold), 0.44, 0.05, 0.44, at=(0, 0.76, 0), bevel=0.018, metallic=0.82, roughness=0.34)
    k.box("ballot_plaque", _c(k, gold), 0.26, 0.14, 0.025, at=(0, 0.36, 0.2), bevel=0.014, metallic=0.85, roughness=0.32)
    k.box("ballot_plaque_glyph", _c(k, "wood"), 0.16, 0.022, 0.012, at=(0, 0.44, 0.216), roughness=0.6)
    k.box("ballot_plaque_glyph", _c(k, "wood"), 0.1, 0.022, 0.012, at=(0, 0.39, 0.216), roughness=0.6)
    k.box("ballot_top", _c(k, "wood2"), 0.56, 0.07, 0.56, at=(0, 0.81, 0), bevel=0.025, roughness=0.5)
    # box
    by = 0.88
    k.box("ballot_glass", _c(k, glass), 0.44, 0.38, 0.44, at=(0, by, 0), bevel=0.03, roughness=0.06, alpha=0.5,
          emissive=k.col(glass), emissive_strength=0.25)
    # corner posts
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("ballot_post", _c(k, gold), 0.05, 0.4, 0.05, at=(sx * 0.215, by - 0.01, sz * 0.215), bevel=0.015, metallic=0.85,
                  roughness=0.32)
    # slips inside (staggered, tilted)
    slips = [(-0.08, 0.02, 0.04, 18, "cream"), (0.07, -0.06, 0.02, -24, "pink"), (0.02, 0.08, 0.05, 40, "teal"),
             (-0.1, -0.07, 0.09, -12, "cream"), (0.09, 0.07, 0.11, 8, "yellow"), (-0.02, 0.0, 0.14, 30, "purple"),
             (0.05, -0.02, 0.17, -15, "cream"), (-0.06, 0.05, 0.2, 22, "orange")]
    for i, (x, z, h, ry, col) in enumerate(slips):
        k.box("ballot_slip", _c(k, col), 0.15, 0.012, 0.1, at=(x, by + 0.03 + h, z), rot=[("x", 12 - (i % 3) * 12), ("y", ry)],
              center=True, roughness=0.85)
    # lid + slot
    ly = by + 0.39
    k.box("ballot_lid", _c(k, gold), 0.5, 0.08, 0.5, at=(0, ly, 0), bevel=0.03, metallic=0.86, roughness=0.32)
    k.box("ballot_slot_frame", _c(k, stage), 0.28, 0.025, 0.06, at=(0, ly + 0.08, 0.02), bevel=0.01, roughness=0.5)
    k.box("ballot_slot", "void", 0.22, 0.02, 0.025, at=(0, ly + 0.097, 0.02), bevel=0.006, roughness=0.8)
    k.box("ballot_slot_glow", _c(k, glow), 0.24, 0.012, 0.012, at=(0, ly + 0.095, 0.052), emissive=k.col(glow), emissive_strength=2.6,
          roughness=0.25)
    # a slip half-inserted
    k.box("ballot_slip_in", _c(k, cream), 0.11, 0.1, 0.012, at=(0.02, ly + 0.07, 0.02), rot=[("y", 10), ("x", -8)], center=True, roughness=0.85)
    # padlock hanging on the front
    k.box("ballot_lock_body", _c(k, gold), 0.12, 0.1, 0.05, at=(0, ly - 0.14, 0.235), bevel=0.02, metallic=0.88, roughness=0.3)
    k.torus("ballot_lock_shackle", _c(k, metal), 0.04, 0.013, at=(0, ly - 0.04, 0.235), rot=("x", 90), seg_major=14, seg_minor=5, metallic=0.82,
            roughness=0.34)
    k.box("ballot_lock_keyhole", "void", 0.022, 0.045, 0.012, at=(0, ly - 0.105, 0.26), bevel=0.008, roughness=0.7)
    # counters: red + green lamps at the pedestal front
    for sx, col in ((-1, red), (1, green)):
        k.cyl("ballot_lamp_bezel", _c(k, gold), 0.05, 0.03, at=(sx * 0.14, 0.62, 0.2), rot=("x", 90), seg=10, metallic=0.85, roughness=0.32)
        k.sphere("ballot_lamp", _c(k, col), 0.04, at=(sx * 0.14, 0.62, 0.225), subdiv=0, emissive=k.col(col), emissive_strength=3.0,
                 roughness=0.2)
    # star finial
    k.rod("ballot_finial_post", _c(k, gold), 0.03, 0.14, at=(0, ly + 0.08, -0.16), axis="y", seg=8, metallic=0.86, roughness=0.32)
    k.prism("ballot_finial_star", _c(k, gold), _star2d(5, 0.11, 0.46), 0.04, at=(0, ly + 0.3, -0.16), bevel=0.014, metallic=0.9,
            roughness=0.28)
    add_halo(k, (0, by + 0.2, 0.05), radius=0.36, color=glow, alpha=0.13, strength=1.9)
    return k.merge("ballot_box")


def task_console(palette=None, stage="stage", body="dark", metal="metal", glow="neon_cyan", accent="neon_pink", gold="gold",
                 glass="glass", dark="void", screen="teal"):
    """Sci-fi task station: pedestal, tilted terminal with glowing screen and key grid, side grips, status antenna and a hologram projection (1.55 m)."""
    k = Kit(palette)
    g1, g2 = k.col(glow), k.col(accent)
    prof = [(0, 0), (0.34, 0), (0.36, 0.05), (0.28, 0.12), (0.2, 0.16), (0.16, 0.2), (0.16, 0.7), (0.22, 0.76), (0.26, 0.82), (0, 0.82)]
    k.lathe("console_base", _c(k, stage), prof, seg=8, phase=22.5, roughness=0.42, metallic=0.35)
    k.torus("console_base_ring", _c(k, glow), 0.3, 0.022, at=(0, 0.09, 0), seg_major=8, seg_minor=5, emissive=g1, emissive_strength=2.8,
            roughness=0.2)
    k.box("console_trim", _c(k, gold), 0.36, 0.06, 0.36, at=(0, 0.72, 0), rot=("y", 45), center=True, bevel=0.02, metallic=0.82,
          roughness=0.34)
    # terminal body (tilted back 22 deg)
    ty = 0.86
    tilt = -22
    k.box("console_body", _c(k, body), 0.62, 0.44, 0.14, at=(0, ty + 0.2, 0.02), rot=("x", tilt), center=True, bevel=0.045, roughness=0.4,
          metallic=0.3)
    # screen (emissive quad layered on the tilted face)
    sz_off = 0.077
    for i, (sw, sh, col, al, st) in enumerate(((0.5, 0.34, glow, 0.22, 2.0), (0.4, 0.25, screen, 0.5, 2.4))):
        k.fx(quad((-sw / 2, -sh / 2, 0), (sw / 2, -sh / 2, 0), (sw / 2, sh / 2, 0), (-sw / 2, sh / 2, 0)), "console_screen",
             col, at=(0, ty + 0.21 + i * 0.002, 0.02 + sz_off + i * 0.02), rot=[("x", tilt)], alpha=al, strength=st)
    # screen frame bars
    for (bw, bh, ox, oy) in ((0.56, 0.035, 0, 0.185), (0.56, 0.035, 0, -0.185), (0.035, 0.37, -0.28, 0), (0.035, 0.37, 0.28, 0)):
        k.box("console_frame", _c(k, metal), bw, bh, 0.045, at=(ox, ty + 0.21 + oy * math.cos(math.radians(tilt)) - 0.02, 0.02 - oy * math.sin(math.radians(tilt)) + sz_off + 0.01),
              rot=("x", tilt), center=True, bevel=0.012, metallic=0.72, roughness=0.4)
    # scan-line bars on the screen (emissive)
    for i in range(3):
        k.box("console_bar", _c(k, accent), 0.3 - i * 0.06, 0.022, 0.012,
              at=(-0.06 + i * 0.03, ty + 0.32 - i * 0.075 - 0.0, 0.02 + sz_off + 0.05 + i * 0.016), rot=("x", tilt), bevel=0.006,
              emissive=g2, emissive_strength=3.0, roughness=0.2)
    # keyboard deck below the screen, tilted more
    ktilt = -58
    k.box("console_deck", _c(k, body), 0.6, 0.05, 0.28, at=(0, ty - 0.02, 0.17), rot=("x", ktilt), center=True, bevel=0.025, roughness=0.42,
          metallic=0.3)
    for r in range(2):
        for c in range(6):
            k.box("console_key", _c(k, metal), 0.065, 0.025, 0.07,
                  at=(-0.2 + c * 0.08 - r * 0.02, ty + 0.012 - r * 0.048, 0.105 + r * 0.1), rot=("x", ktilt), center=True, bevel=0.012,
                  metallic=0.65, roughness=0.42, emissive=g1 if (r + c) % 5 == 0 else None, emissive_strength=1.8 if (r + c) % 5 == 0 else 0)
    k.box("console_key_glow", _c(k, glow), 0.16, 0.03, 0.06, at=(0.2, ty + 0.06, 0.06), rot=("x", ktilt), center=True, bevel=0.01,
          emissive=g1, emissive_strength=3.0, roughness=0.2)
    # side grips + arms
    for sx in (-1, 1):
        k.box("console_arm", _c(k, gold), 0.07, 0.1, 0.1, at=(sx * 0.33, ty + 0.08, 0.04), bevel=0.025, metallic=0.82, roughness=0.34)
        k.rod("console_grip", _c(k, metal), 0.032, 0.24, at=(sx * 0.42, ty + 0.06, 0.04), axis="y", seg=8, bevel=0.012, metallic=0.72,
              roughness=0.4)
        k.sphere("console_grip_cap", _c(k, accent), 0.04, at=(sx * 0.42, ty + 0.2, 0.04), subdiv=0, emissive=g2, emissive_strength=3.0,
                 roughness=0.2)
        k.sphere("console_grip_cap", _c(k, accent), 0.04, at=(sx * 0.42, ty - 0.08, 0.04), subdiv=0, emissive=g2, emissive_strength=3.0,
                 roughness=0.2)
    # antenna + beacon
    k.rod("console_antenna", _c(k, metal), 0.016, 0.42, at=(0.24, ty + 0.52, -0.1), axis="y", seg=6, rot=("z", -8), metallic=0.75,
          roughness=0.38)
    k.sphere("console_beacon", _c(k, accent), 0.045, at=(0.27, ty + 0.74, -0.1), subdiv=1, emissive=g2, emissive_strength=3.4, roughness=0.15)
    # cable down the back
    k.tube("console_cable", "dark", [(0, 0.6, -0.17), (0.1, 0.42, -0.24), (-0.06, 0.24, -0.26), (0.04, 0.06, -0.3)], r=0.026, seg=6, smooth=4,
           roughness=0.7)
    # hologram projection above the screen
    hy = ty + 0.86
    for i, (rr, al, col) in enumerate(((0.2, 0.4, glow), (0.13, 0.45, accent), (0.07, 0.55, "cream"))):
        k.fx(disc(rr, 18), "console_holo", col, at=(0, hy + i * 0.005, 0.02), rot=("x", 90), alpha=al, strength=2.6)
    for i in range(3):
        k.torus("console_holo_ring", _c(k, glow if i % 2 == 0 else accent), 0.12 + i * 0.05, 0.012, at=(0, hy + 0.02 + i * 0.05, 0.02),
                rot=[("x", 90), ("z", 10 * i)], seg_major=20, seg_minor=4, emissive=g1 if i % 2 == 0 else g2, emissive_strength=2.8,
                roughness=0.2)
    add_halo(k, (0, ty + 0.22, 0.2), radius=0.4, color=glow, alpha=0.18, strength=2.1)
    add_halo(k, (0, hy + 0.06, 0.06), radius=0.26, color=accent, alpha=0.18, strength=2.1)
    return k.merge("task_console")


# ------------------------------------------------------------------ tokens ----

def meeple_token(palette=None, color="red", accent="gold", stand="dark", base_ring=True, size=1.0):
    """Board-game pawn: glossy lathe body with head and outstretched arms on a round base with a glowing ring (0.62 m). `color` recolours the figure."""
    k = Kit(palette)
    s = size
    c = _c(k, color, "pink")
    k.lathe("meeple_base", _c(k, stand), [(0, 0), (0.26 * s, 0), (0.27 * s, 0.03 * s), (0.24 * s, 0.06 * s), (0, 0.06 * s)], seg=20,
            roughness=0.5, metallic=0.3)
    if base_ring:
        k.torus("meeple_ring", c, 0.27 * s, 0.018 * s, at=(0, 0.03 * s, 0), seg_major=22, seg_minor=5, emissive=c, emissive_strength=2.4,
                roughness=0.22)
    body = [(0, 0), (0.2 * s, 0), (0.2 * s, 0.04 * s), (0.16 * s, 0.08 * s), (0.135 * s, 0.12 * s), (0.13 * s, 0.3 * s), (0.16 * s, 0.4 * s),
            (0.115 * s, 0.5 * s), (0.09 * s, 0.53 * s), (0, 0.53 * s)]
    k.lathe("meeple_body", c, body, at=(0, 0.055 * s, 0), seg=18, roughness=0.22, metallic=0.08,
            emissive=c, emissive_strength=0.22)
    # arms (two flattened spheres angled slightly up)
    for sx in (-1, 1):
        k.sphere("meeple_arm", c, 0.105 * s, at=(sx * 0.2 * s, 0.45 * s, 0), subdiv=1, scale=(1.25, 0.72, 0.78), rot=("z", sx * 18),
                 roughness=0.22, metallic=0.08, emissive=c, emissive_strength=0.22)
        k.sphere("meeple_hand", k.shade(c, -0.16), 0.045 * s, at=(sx * 0.3 * s, 0.48 * s, 0), subdiv=0, roughness=0.2, emissive=c,
                 emissive_strength=0.34)
    # head
    k.sphere("meeple_head", c, 0.14 * s, at=(0, 0.695 * s, 0), subdiv=2, roughness=0.2, metallic=0.08, emissive=c, emissive_strength=0.22)
    k.torus("meeple_collar", _c(k, accent), 0.1 * s, 0.022 * s, at=(0, 0.565 * s, 0), seg_major=16, seg_minor=5, metallic=0.85, roughness=0.3)
    # highlight + cheeks
    k.sphere("meeple_shine", "cream", 0.05 * s, at=(-0.06 * s, 0.75 * s, 0.07 * s), subdiv=0, scale=(0.9, 1.1, 0.7), rot=("z", 24),
             roughness=0.1, emissive=k.col("cream"), emissive_strength=0.4)
    k.sphere("meeple_shine_body", "cream", 0.036 * s, at=(-0.085 * s, 0.36 * s, 0.075 * s), subdiv=0, scale=(0.8, 1.5, 0.6), rot=("z", 12),
             roughness=0.1, emissive=k.col("cream"), emissive_strength=0.3)
    add_halo(k, (0, 0.74 * s, 0.06), radius=0.3 * s, color=c, alpha=0.14, strength=1.8)
    return k.merge("meeple_token")


def dice(palette=None, color="cream", pip="dark", accent="gold", edge="pink", size=0.5, seed=0):
    """Oversized rounded d6: pips carved into three faces (5 top, 4 front, 3 right), coloured edge inlays and sparkles (0.5 m)."""
    k = Kit(palette)
    s = size
    c = _c(k, color)
    k.box("dice_body", c, s, s, s, at=(0, 0, 0), bevel=s * 0.12, roughness=0.24, metallic=0.05, emissive=c, emissive_strength=0.08)
    # coloured translucent inner core shows through the beveled edges as inlays
    for y in (s * 0.02, s * 0.9):
        k.box("dice_band", _c(k, edge), s * 1.004, s * 0.08, s * 1.004, at=(0, y, 0), bevel=s * 0.01, roughness=0.3, metallic=0.1,
              emissive=k.col(edge), emissive_strength=0.3)
    pr = s * 0.065
    faces = {
        "top": (5, 0.0, [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)]),
        "front": (4, 0.0, [(-1, -1), (1, -1), (-1, 1), (1, 1)]),
        "right": (3, 0.0, [(-1, -1), (0, 0), (1, 1)]),
    }
    off = s * 0.29
    pcol = _c(k, pip)
    for i, (x, z) in enumerate(faces["top"][2]):
        k.sphere("dice_pip", pcol, pr, at=(x * off, s - pr * 0.25, z * off), subdiv=1, scale=(1.0, 0.35, 1.0), roughness=0.35)
    for x, y in faces["front"][2]:
        k.sphere("dice_pip", pcol, pr, at=(x * off, s / 2 + y * off, s - pr * 0.25), subdiv=1, scale=(1.0, 1.0, 0.35), roughness=0.35)
    for z, y in faces["right"][2]:
        k.sphere("dice_pip", pcol, pr, at=(s - pr * 0.25, s / 2 + y * off, z * off), subdiv=1, scale=(0.35, 1.0, 1.0), roughness=0.35)
    # gold corner caps / glitter
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("dice_corner", _c(k, accent), s * 0.1, s * 0.1, s * 0.1, at=(sx * (s / 2 - s * 0.05), s - s * 0.05, sz * (s / 2 - s * 0.05)),
                  rot=[("y", 45)], center=True, bevel=s * 0.025, metallic=0.85, roughness=0.3)
    rnd = ((seed * 9301 + 49297) % 233280) / 233280.0
    for i in range(4):
        a = rnd * TAU + i * 1.57
        rr = s * (0.72 + 0.12 * ((i * 7 + seed) % 3))
        k.sphere("dice_spark", accent if i % 2 == 0 else "cream", s * 0.035, at=(math.cos(a) * rr, s * (1.05 + 0.14 * (i % 3)),
                                                                             math.sin(a) * rr), subdiv=0,
                 emissive=k.col(accent) if i % 2 == 0 else k.col("cream"), emissive_strength=3.0, roughness=0.1)
    add_halo(k, (0, s + 0.06, 0), radius=s * 0.72, color=accent, alpha=0.12, strength=1.8)
    return k.merge("dice")


def playing_cards(palette=None, card="cream", red="red", dark="dark", gold="gold", accent="teal", count=3, card_h=0.44):
    """Three fanned playing cards standing upright: rounded card stock, heart / diamond / star emblems, corner pips and gold edge frames (0.48 m)."""
    k = Kit(palette)
    h = card_h
    w = h * 0.68
    n = max(1, min(count, 5))
    cw = _c(k, card)
    for i in range(n):
        t = (i - (n - 1) / 2)
        ang = -t * 15.0
        x = t * 0.105
        y = h / 2 + 0.02 + abs(t) * 0.028
        z = -abs(t) * 0.03 + (i == n // 2) * 0.04
        rot = [("x", -7), ("y", -ang * 0.7), ("z", ang)]
        outline = rounded_rect_outline(w, h, 0.045, 3)
        k.prism("card_stock", cw, outline, 0.012, at=(x, y, z), rot=rot, bevel=0.005, roughness=0.75)
        # back card peeking (offset behind)
        k.prism("card_back", _c(k, accent), [(px * 0.97, py * 0.97) for px, py in outline], 0.006, at=(x + 0.014, y + 0.006, z - 0.014),
                rot=[("x", -7), ("y", -ang * 0.7), ("z", ang + 4)], bevel=0.003, roughness=0.55)
        # face emblem
        ex = x + 0.0
        ey = y + 0.02
        ez = z + 0.009 * math.cos(math.radians(ang * 0.7))
        if i % 3 == 0:
            k.prism("card_pip", _c(k, red), heart_outline(0.105, 18), 0.008, at=(ex, ey, ez + 0.004), rot=rot, bevel=0.004, roughness=0.4,
                    emissive=k.col(red), emissive_strength=0.5)
        elif i % 3 == 1:
            k.prism("card_pip", _c(k, red), ngon_outline(0.085, 4, 0.0), 0.008, at=(ex, ey, ez + 0.004), rot=rot + [("z", 0)],
                    bevel=0.004, roughness=0.4, emissive=k.col(red), emissive_strength=0.5)
            k.prism("card_pip_in", _c(k, gold), ngon_outline(0.04, 4, 0.0), 0.01, at=(ex, ey, ez + 0.006), rot=rot, bevel=0.003,
                    metallic=0.85, roughness=0.3)
        else:
            k.prism("card_pip", _c(k, gold), _star2d(5, 0.095, 0.46), 0.008, at=(ex, ey, ez + 0.004), rot=rot, bevel=0.004,
                    metallic=0.86, roughness=0.3)
        # corner indices: small pip + bar top-left and mirrored bottom-right
        for sgn in (1, -1):
            px = x + sgn * (-w * 0.32)
            py = y + sgn * (h * 0.33)
            k.sphere("card_index", _c(k, red) if i % 2 == 0 else _c(k, dark), 0.02, at=(px, py, ez + 0.004 + sgn * 0.0), subdiv=0,
                     scale=(1.0, 1.0, 0.5), roughness=0.4)
            k.box("card_index_bar", _c(k, red) if i % 2 == 0 else _c(k, dark), 0.014, 0.055, 0.006, at=(px, py - 0.055 * sgn - 0.028, ez + 0.003),
                  roughness=0.4)
        # gold frame line
        k.box("card_frame_top", _c(k, gold), w * 0.84, 0.012, 0.008, at=(x, y + h * 0.44, ez + 0.003), rot=rot, center=True, metallic=0.82,
              roughness=0.34)
        k.box("card_frame_bottom", _c(k, gold), w * 0.84, 0.012, 0.008, at=(x, y - h * 0.44, ez + 0.003), rot=rot, center=True,
              metallic=0.82, roughness=0.34)
    add_halo(k, (0, h * 0.75, 0.1), radius=0.3, color=card, alpha=0.1, strength=1.6)
    return k.merge("playing_cards")


# ------------------------------------------------------------------- decor ----

def party_banner(palette=None, wood="wood_dark", wood2="wood", gold="gold", rope="cream", pole_h=2.2, span=2.2, flags=8,
                 metal="metal"):
    """Bunting banner between two wooden poles: sagging rope, triangular flags in party colours, gold finials and stone feet (2.4 m wide, 2.5 m tall)."""
    k = Kit(palette)
    hx = span / 2
    cols = ("confetti", "balloon_red", "balloon_blue", "balloon_yellow", "pink", "teal", "purple", "orange")
    for sx in (-1, 1):
        k.lathe("banner_foot", _c(k, "metal"), [(0, 0), (0.2, 0), (0.2, 0.06), (0.12, 0.1), (0.06, 0.14), (0, 0.14)], at=(sx * hx, 0, 0),
                seg=14, metallic=0.6, roughness=0.48)
        k.rod("banner_pole", _c(k, wood), 0.045, pole_h - 0.1, at=(sx * hx, 0.1 + (pole_h - 0.1) / 2, 0), axis="y", seg=10, bevel=0.008,
              roughness=0.55)
        k.box("banner_pole_band", _c(k, gold), 0.11, 0.06, 0.11, at=(sx * hx, 0.14, 0), bevel=0.02, metallic=0.84, roughness=0.32)
        k.box("banner_pole_band", _c(k, gold), 0.11, 0.05, 0.11, at=(sx * hx, pole_h - 0.2, 0), bevel=0.018, metallic=0.84, roughness=0.32)
        k.sphere("banner_finial", _c(k, gold), 0.085, at=(sx * hx, pole_h, 0), subdiv=1, scale=(1.0, 1.15, 1.0), metallic=0.9, roughness=0.28)
        k.prism("banner_finial_star", _c(k, gold), _star2d(5, 0.06, 0.46), 0.025, at=(sx * hx, pole_h + 0.17, 0.0), bevel=0.008, metallic=0.9,
                roughness=0.28)
    # rope: sagging curve
    top = pole_h - 0.16
    sag = 0.3

    def rope_y(x):
        return top - sag * (1 - (x / hx) ** 2)

    pts = [(hx * (-1 + 2 * i / 20), rope_y(hx * (-1 + 2 * i / 20)), 0.0) for i in range(21)]
    k.tube("banner_rope", _c(k, rope), pts, r=0.018, seg=6, smooth=1, roughness=0.85)
    n = max(3, min(flags, 12))
    for i in range(n):
        x = hx * (-0.86 + 1.72 * (i + 0.5) / n)
        y = rope_y(x)
        col = cols[i % len(cols)]
        c = _c(k, col, "pink")
        fw = 0.11
        fl = 0.34
        outline = [(-fw, 0.0), (0.0, -fl), (fw, 0.0)]
        k.prism("banner_flag", col, outline, 0.014, at=(x, y + 0.01, 0.0), rot=("z", 0), bevel=0.006, roughness=0.62,
                emissive=c if col.startswith("balloon") or col == "confetti" else None, emissive_strength=0.15)
        # white/gold tip stripe
        k.prism("banner_flag_tip", _c(k, "cream"), [(-fw * 0.42, -fl * 0.62), (0.0, -fl * 0.99), (fw * 0.42, -fl * 0.62)], 0.017,
                at=(x, y + 0.012, 0.0), bevel=0.004, roughness=0.6)
        k.sphere("banner_flag_bead", _c(k, gold), 0.024, at=(x, y + 0.01, 0.0), subdiv=0, metallic=0.85, roughness=0.32)
    add_halo(k, (0, top - sag * 0.5, 0.1), radius=0.5, color="pink", alpha=0.1, strength=1.7)
    return k.merge("party_banner")


def photo_booth(palette=None, wood="wood", wood_dark="wood_dark", stage="stage", curtain="purple", red="red", gold="gold",
                glow="glow", metal="metal", glass="glass", accent="teal", pink="pink", cream="cream"):
    """Party photo booth: raised platform, corner posts, star-studded back wall, drapes, marquee bulb header, tripod camera with ring light and a prop top hat (2.55 m)."""
    k = Kit(palette)
    W, D, H = 1.7, 1.5, 2.05
    k.box("booth2_platform", _c(k, wood_dark), W + 0.2, 0.12, D + 0.2, at=(0, 0, 0), bevel=0.035, roughness=0.6)
    k.box("booth2_floor", _c(k, wood), W + 0.06, 0.025, D + 0.06, at=(0, 0.12, 0), bevel=0.018, roughness=0.48)
    k.box("booth2_glow_edge", _c(k, glow), W + 0.12, 0.02, 0.03, at=(0, 0.115, D / 2 + 0.1), emissive=k.col(glow), emissive_strength=2.6,
          roughness=0.25)
    y0 = 0.14
    hz = -D / 2 + 0.06
    # back wall (stage colour) with star pattern and panel frame
    k.box("booth2_back", _c(k, stage), W, H, 0.1, at=(0, y0, hz), bevel=0.03, roughness=0.55)
    k.box("booth2_back_panel", _c(k, curtain), W - 0.3, H - 0.5, 0.03, at=(0, y0 + 0.28, hz + 0.055), bevel=0.03, roughness=0.5)
    rnd = [0.12, 0.4, 0.7, 0.26, 0.55, 0.85, 0.15, 0.45, 0.75]
    for i in range(9):
        sx = (rnd[i] - 0.5) * (W - 0.6)
        sy = y0 + 0.45 + ((i * 37) % 100) / 100.0 * (H - 0.9)
        col = (gold, "cream", gold, accent, gold, "cream", gold, "pink", gold)[i]
        k.prism("booth2_star", _c(k, col), _star2d(5, 0.085 if i % 2 else 0.11, 0.46), 0.02, at=(sx, sy, hz + 0.075), bevel=0.008,
                metallic=0.86 if col == "gold" else 0.1, roughness=0.32, emissive=k.col(col) if col != "gold" else None,
                emissive_strength=2.2 if col != "gold" else 0)
    # corner posts
    for sx in (-1, 1):
        k.box("booth2_post", _c(k, wood), 0.1, H, 0.1, at=(sx * (W / 2 - 0.05), y0, D / 2 - 0.05), bevel=0.025, roughness=0.5)
        k.box("booth2_post_base", _c(k, gold), 0.14, 0.1, 0.14, at=(sx * (W / 2 - 0.05), y0, D / 2 - 0.05), bevel=0.022, metallic=0.82,
              roughness=0.34)
        # side drapes: gathered folds along the back half
        for s in range(4):
            x = sx * (W / 2 - 0.1 - s * 0.07)
            k.cyl("booth2_drape", _c(k, curtain), 0.085 - s * 0.01, H - 0.42, at=(x, y0 + 0.02, D / 2 - 0.14 - s * 0.07), seg=10,
                  bevel=0.025, roughness=0.72, scale=(1.0, 1.0, 0.8))
        k.box("booth2_drape_tie", _c(k, gold), 0.34, 0.055, 0.3, at=(sx * (W / 2 - 0.19), y0 + 0.86, D / 2 - 0.19), bevel=0.02,
              metallic=0.82, roughness=0.34)
    # header with marquee bulbs
    hy = y0 + H
    k.box("booth2_header", _c(k, red), W + 0.16, 0.36, D + 0.14, at=(0, hy, 0), bevel=0.05, roughness=0.42)
    k.box("booth2_header_trim", _c(k, gold), W + 0.2, 0.05, D + 0.18, at=(0, hy, 0), bevel=0.02, metallic=0.85, roughness=0.32)
    k.box("booth2_header_trim", _c(k, gold), W + 0.2, 0.05, D + 0.18, at=(0, hy + 0.31, 0), bevel=0.02, metallic=0.85, roughness=0.32)
    k.box("booth2_header_panel", _c(k, stage), W - 0.5, 0.24, D - 0.4, at=(0, hy + 0.06, 0), bevel=0.03, roughness=0.5)
    for i in range(7):
        x = -0.54 + i * 0.18
        for z, face in ((D / 2 + 0.075, 1), (-D / 2 - 0.075, -1)):
            k.sphere("booth2_bulb", "cream", 0.048, at=(x, hy + 0.18, z), subdiv=0, emissive=k.col(glow), emissive_strength=3.2,
                     roughness=0.14)
    for i in range(5):
        z = -0.48 + i * 0.24
        for sx in (-1, 1):
            k.sphere("booth2_bulb", "cream", 0.048, at=(sx * (W / 2 + 0.085), hy + 0.18, z), subdiv=0, emissive=k.col(glow),
                     emissive_strength=3.2, roughness=0.14)
    # marquee star on the front of the header
    k.prism("booth2_header_star", _c(k, gold), _star2d(5, 0.16, 0.46), 0.05, at=(0, hy + 0.18, D / 2 + 0.07), bevel=0.02, metallic=0.9,
            roughness=0.28)
    k.sphere("booth2_header_gem", _c(k, accent), 0.05, at=(0, hy + 0.18, D / 2 + 0.105), subdiv=0, emissive=k.col(accent), emissive_strength=3.2,
             roughness=0.15)
    # camera on a tripod
    cx, cz = 0.0, -0.05
    cy = 1.22
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.tube("booth2_tripod_leg", _c(k, metal), [(cx + c * 0.45, y0 + 0.01, cz + s * 0.4), (cx + c * 0.12, cy - 0.05, cz + s * 0.1),
                                                   (cx, cy, cz)], r=0.024, seg=6, smooth=2, metallic=0.75, roughness=0.38)
        k.sphere("booth2_tripod_foot", "dark", 0.04, at=(cx + c * 0.45, y0 + 0.03, cz + s * 0.4), subdiv=0, roughness=0.8)
    k.box("booth2_camera", _c(k, "dark"), 0.3, 0.22, 0.24, at=(cx, cy + 0.02, cz), bevel=0.045, roughness=0.4, metallic=0.25)
    k.box("booth2_camera_top", _c(k, "metal"), 0.18, 0.08, 0.18, at=(cx, cy + 0.24, cz), bevel=0.03, metallic=0.7, roughness=0.4)
    k.rod("booth2_lens", _c(k, "metal"), 0.075, 0.14, at=(cx, cy + 0.11, cz + 0.16), axis="z", seg=14, bevel=0.02, metallic=0.72,
          roughness=0.38)
    k.rod("booth2_lens_glass", _c(k, glass), 0.058, 0.03, at=(cx, cy + 0.11, cz + 0.235), axis="z", seg=14, roughness=0.05,
          emissive=k.col(glass), emissive_strength=0.4)
    # ring light around the lens
    k.torus("booth2_ring", _c(k, glow), 0.17, 0.032, at=(cx, cy + 0.11, cz + 0.25), rot=("x", 90), seg_major=24, seg_minor=6,
            emissive=k.col(glow), emissive_strength=3.2, roughness=0.18)
    k.sphere("booth2_flash", "cream", 0.035, at=(cx - 0.1, cy + 0.27, cz + 0.1), subdiv=0, emissive=k.col(glow), emissive_strength=3.4,
             roughness=0.15)
    add_halo(k, (cx, cy + 0.11, cz + 0.34), radius=0.34, color=glow, alpha=0.24, strength=2.4)
    # prop stool with a top hat + star wand at the side
    sx = -0.55
    k.lathe("booth2_stool", _c(k, "metal"), [(0, 0), (0.15, 0), (0.15, 0.03), (0.045, 0.06), (0.045, 0.42), (0, 0.42)], at=(sx, y0, 0.25),
            seg=12, metallic=0.65, roughness=0.45)
    k.cyl("booth2_stool_top", _c(k, accent), 0.19, 0.07, at=(sx, y0 + 0.42, 0.25), seg=16, bevel=0.025, roughness=0.45)
    k.cyl("booth2_hat_brim", _c(k, "dark"), 0.17, 0.025, at=(sx, y0 + 0.49, 0.25), seg=18, roughness=0.45)
    k.cyl("booth2_hat_crown", _c(k, "dark"), 0.1, 0.22, at=(sx, y0 + 0.5, 0.25), seg=16, bevel=0.02, roughness=0.45)
    k.torus("booth2_hat_band", _c(k, pink), 0.104, 0.018, at=(sx, y0 + 0.55, 0.25), seg_major=18, seg_minor=5, emissive=k.col(pink),
            emissive_strength=2.4, roughness=0.25)
    k.torus("booth2_hat_band", _c(k, glow), 0.104, 0.014, at=(sx, y0 + 0.62, 0.25), seg_major=18, seg_minor=5, emissive=k.col(glow),
            emissive_strength=2.4, roughness=0.25)
    # star wand leaning on the right post
    wx, wz = 0.58, 0.38
    k.rod("booth2_wand", _c(k, "cream"), 0.018, 0.8, at=(wx, y0 + 0.38, wz), axis="y", rot=[("x", -12), ("z", 10)], seg=7, roughness=0.65)
    k.prism("booth2_wand_star", _c(k, glow), _star2d(5, 0.11, 0.46), 0.035, at=(wx - 0.07, y0 + 0.8, wz + 0.085), rot=[("x", -12), ("z", 10)],
            bevel=0.012, emissive=k.col(glow), emissive_strength=3.2, roughness=0.2)
    return k.merge("photo_booth")


def pinata(palette=None, wood="wood_dark", gold="gold", rope="cream", star="pink", mid="teal", back="yellow", accent="purple",
            glow="glow", metal="metal"):
    """Star piñata hanging from a wooden frame: layered fringed star in party colours with tassels and confetti, on a rope from a timber bar (2.1 m)."""
    k = Kit(palette)
    span = 0.7
    for sx in (-1, 1):
        k.box("pinata_foot", _c(k, "metal"), 0.32, 0.08, 0.32, at=(sx * span, 0, 0), bevel=0.025, metallic=0.6, roughness=0.45)
        k.rod("pinata_post", _c(k, wood), 0.045, 1.95, at=(sx * span, 0.08 + 0.975, 0), axis="y", seg=9, bevel=0.008, roughness=0.55)
        k.sphere("pinata_post_cap", _c(k, gold), 0.06, at=(sx * span, 2.07, 0), subdiv=0, metallic=0.85, roughness=0.3)
    k.rod("pinata_bar", _c(k, wood), 0.05, span * 2 + 0.2, at=(0, 1.86, 0), axis="x", seg=9, bevel=0.008, roughness=0.55)
    for sx in (-1, 1):
        k.torus("pinata_band", _c(k, gold), 0.058, 0.016, at=(sx * (span - 0.05), 1.86, 0), rot=("y", 90), seg_major=10, seg_minor=4,
                metallic=0.85, roughness=0.32)
    # rope + hook
    k.torus("pinata_hook", _c(k, metal), 0.045, 0.014, at=(0, 1.8, 0), rot=("x", 90), seg_major=12, seg_minor=4, metallic=0.8, roughness=0.36)
    py = 1.28
    k.rod("pinata_rope", _c(k, rope), 0.014, 1.8 - py - 0.3, at=(0, (1.8 + py + 0.3) / 2, 0), axis="y", seg=6, roughness=0.85)
    # three layered stars (front = smallest)
    s1 = star_outline(0.37, 5, 0.47)
    s2 = star_outline(0.33, 5, 0.47)
    s3 = star_outline(0.29, 5, 0.47)
    k.prism("pinata_star_back", _c(k, back), s1, 0.16, at=(0, py, 0.0), bevel=0.035, roughness=0.62, emissive=_c(k, back), emissive_strength=0.15)
    k.prism("pinata_star_mid", _c(k, mid), s2, 0.12, at=(0, py, 0.075), bevel=0.03, roughness=0.62, emissive=_c(k, mid), emissive_strength=0.15)
    k.prism("pinata_star_front", _c(k, star), s3, 0.08, at=(0, py, 0.14), bevel=0.025, roughness=0.62, emissive=_c(k, star), emissive_strength=0.2)
    k.sphere("pinata_centre", _c(k, gold), 0.075, at=(0, py, 0.2), subdiv=1, scale=(1.0, 1.0, 0.5), metallic=0.85, roughness=0.3)
    k.sphere("pinata_centre_gem", _c(k, accent), 0.04, at=(0, py, 0.235), subdiv=0, emissive=k.col(accent), emissive_strength=2.8,
             roughness=0.15)
    # fringe strips radiating from the points + tassels on the lower tips
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r0, r1 = 0.3, 0.43
        is_tip = i % 2 == 0
        col = (star, mid, back, accent)[i % 4]
        x0, y0 = math.cos(a) * r0, py + math.sin(a) * r0
        x1, y1 = math.cos(a) * r1, py + math.sin(a) * r1
        k.tube("pinata_fringe", _c(k, col), [(x0, y0, 0.02), (x1, y1, 0.0)], r=0.022 if is_tip else 0.016, seg=5, roughness=0.65)
        if is_tip:
            k.sphere("pinata_tip", _c(k, gold), 0.04, at=(x1, y1, 0.0), subdiv=0, metallic=0.86, roughness=0.3)
        if is_tip and math.sin(a) < -0.1:
            # hanging tassel
            k.tube("pinata_tassel", _c(k, col), [(x1, y1, 0.0), (x1 + 0.02, y1 - 0.16, 0.02), (x1 - 0.01, y1 - 0.3, 0.03)], r=0.02, seg=5,
                   smooth=3, roughness=0.65)
            k.sphere("pinata_tassel_bead", _c(k, gold), 0.03, at=(x1 + 0.02, y1 - 0.16, 0.02), subdiv=0, metallic=0.86, roughness=0.3)
    # confetti burst around the star
    conf = ("pink", "teal", "yellow", "gold", "purple", "orange", "cream")
    for i in range(14):
        a = TAU * i / 14 + 0.3
        rr = 0.5 + 0.14 * ((i * 5) % 4)
        yy = py + math.sin(a * 2.0 + i) * 0.3
        if yy < 0.35:
            yy = 0.4 + 0.1 * (i % 3)
        col = conf[i % len(conf)]
        if i % 3 == 0:
            k.sphere("pinata_confetti", _c(k, col), 0.03, at=(math.cos(a) * rr, yy, 0.05 + 0.1 * (i % 2)), subdiv=0, roughness=0.4,
                     emissive=k.col(col), emissive_strength=0.9)
        else:
            k.box("pinata_confetti", _c(k, col), 0.07, 0.07, 0.012, at=(math.cos(a) * rr, yy, 0.04 + 0.12 * (i % 2)),
                  rot=[("z", i * 37.0), ("y", i * 19.0)], bevel=0.004, roughness=0.4, emissive=k.col(col), emissive_strength=0.7)
    add_halo(k, (0, py, 0.14), radius=0.42, color=star, alpha=0.18, strength=2.1)
    return k.merge("pinata")


def confetti_cannon(palette=None, body="teal", stripe="gold", red="red", pink="pink", cream="cream", glow="glow",
                    purple="purple", metal="metal", yellow="yellow", accent="orange"):
    """Party popper: striped lathe cone with gold bands on a dark base ring, a burst of confetti curls and streamers, glow rim (0.95 m)."""
    k = Kit(palette)
    k.lathe("cannon_base", _c(k, "metal"), [(0, 0), (0.2, 0), (0.21, 0.03), (0.17, 0.07), (0.14, 0.1), (0, 0.1)], seg=20, metallic=0.62,
            roughness=0.42)
    k.torus("cannon_base_ring", _c(k, glow), 0.2, 0.018, at=(0, 0.035, 0), seg_major=22, seg_minor=5, emissive=k.col(glow),
            emissive_strength=2.6, roughness=0.2)
    prof = [(0, 0), (0.13, 0), (0.15, 0.04), (0.175, 0.2), (0.2, 0.34), (0.235, 0.56), (0.25, 0.64), (0.24, 0.66), (0.225, 0.64)]
    k.lathe("cannon_body", _c(k, body), prof, at=(0, 0.1, 0), seg=24, roughness=0.38, metallic=0.15, emissive=_c(k, body), emissive_strength=0.12)
    # diagonal stripes: thin tilted bands wrapped as torus segments
    for i, (yy, rr, col) in enumerate(((0.24, 0.185, stripe), (0.36, 0.203, red), (0.48, 0.222, stripe), (0.58, 0.24, pink))):
        k.torus("cannon_stripe", _c(k, col), rr, 0.016, at=(0, 0.1 + yy, 0), rot=("x", 10), seg_major=26, seg_minor=5, roughness=0.4,
                emissive=k.col(col) if col in (pink, red) else None, emissive_strength=0.4)
    k.torus("cannon_rim", _c(k, stripe), 0.246, 0.024, at=(0, 0.1 + 0.655, 0), seg_major=26, seg_minor=6, metallic=0.86, roughness=0.3)
    k.fx(disc(0.22, 22), "cannon_glow", glow, at=(0, 0.1 + 0.668, 0), alpha=0.45, strength=2.4)
    # confetti burst
    base_y = 0.78
    cols = ("pink", "yellow", "teal", "gold", "purple", "red", "cream", "orange")
    for i in range(18):
        a = TAU * i / 18 + 0.2
        rr = 0.12 + 0.26 * ((i * 7) % 5) / 4.0
        yy = base_y + 0.06 + 0.34 * ((i * 3) % 6) / 5.0 + 0.08 * (i % 2)
        col = cols[i % len(cols)]
        x, z = math.cos(a) * rr, math.sin(a) * rr
        if i % 3 == 0:
            k.box("cannon_confetti", _c(k, col), 0.075, 0.012, 0.05, at=(x, yy, z), rot=[("x", 20 + i * 13), ("y", i * 31.0), ("z", i * 17.0)],
                  bevel=0.003, roughness=0.42, emissive=k.col(col), emissive_strength=0.8)
        elif i % 3 == 1:
            k.tube("cannon_streamer", _c(k, col), [(x * 0.3, base_y, z * 0.3), (x * 0.7, yy - 0.02, z * 0.7), (x * 1.05, yy + 0.06, z * 1.05),
                                                   (x * 0.9, yy + 0.16, z * 0.8), (x * 1.15, yy + 0.22, z * 0.95)], r=0.016, seg=5, smooth=3,
                   roughness=0.5, emissive=k.col(col), emissive_strength=0.9)
        else:
            k.sphere("cannon_confetti_dot", _c(k, col), 0.035, at=(x, yy, z), subdiv=0, roughness=0.4, emissive=k.col(col),
                     emissive_strength=1.0)
    # streamer ribbons
    for i in range(4):
        a = 0.7 + i * 1.57
        cx, cz = math.cos(a), math.sin(a)
        k.tube("cannon_ribbon", _c(k, (red, yellow, pink, "cream")[i]),
               [(cx * 0.05, base_y, cz * 0.05), (cx * 0.26, base_y + 0.16, cz * 0.26), (cx * 0.16, base_y + 0.32, cz * 0.16),
                (cx * 0.34, base_y + 0.44, cz * 0.34), (cx * 0.24, base_y + 0.56, cz * 0.24)], r=0.024, seg=6, smooth=4, roughness=0.45,
               emissive=_c(k, (red, yellow, pink, "cream")[i], "pink"), emissive_strength=0.7)
    add_halo(k, (0, base_y + 0.2, 0), radius=0.44, color="pink", alpha=0.17, strength=2.0)
    return k.merge("confetti_cannon")


# ------------------------------------------------------- interaction / story ----

def emergency_bell(palette=None, base="dark", metal="metal", bell="red", gold="gold", wood="wood_dark", glow="glow",
                   accent="yellow", stand="stone"):
    """Alarm bell on a post: stone foot, timber post, steel bracket arm, big red bell dome with gold lip and clapper, striker hammer and lamp (1.9 m)."""
    k = Kit(palette)
    k.lathe("bell_foot", _c(k, stand), [(0, 0), (0.28, 0), (0.29, 0.05), (0.22, 0.12), (0.12, 0.16), (0, 0.16)], seg=8, phase=22.5,
            roughness=0.82)
    k.box("bell_post", _c(k, wood), 0.15, 1.72, 0.15, at=(0, 0.14, 0), bevel=0.03, roughness=0.55)
    k.box("bell_post_cap", _c(k, gold), 0.19, 0.06, 0.19, at=(0, 1.84, 0), bevel=0.02, metallic=0.85, roughness=0.32)
    # bracket arm reaching forward
    ay = 1.72
    k.box("bell_arm", _c(k, metal), 0.1, 0.1, 0.62, at=(0, ay, 0.3), bevel=0.025, metallic=0.72, roughness=0.4)
    k.tube("bell_brace", _c(k, metal), [(0, ay - 0.42, 0.06), (0, ay - 0.18, 0.26), (0, ay, 0.46)], r=0.03, seg=6, smooth=3, metallic=0.72,
           roughness=0.4)
    k.box("bell_arm_band", _c(k, gold), 0.13, 0.045, 0.1, at=(0, ay, 0.06), bevel=0.015, metallic=0.85, roughness=0.32)
    # hanging eye + bell (bell hangs mouth-down: widest ring at the bottom)
    bz = 0.55
    by = ay - 0.1
    k.torus("bell_eye", _c(k, metal), 0.05, 0.018, at=(0, by - 0.03, bz), rot=("x", 90), seg_major=12, seg_minor=5, metallic=0.8, roughness=0.36)
    dome = [(0, 0), (0.07, 0.01), (0.12, 0.06), (0.2, 0.17), (0.26, 0.3), (0.29, 0.42), (0.31, 0.48), (0.33, 0.5), (0.31, 0.51), (0.285, 0.5),
            (0.265, 0.42), (0.23, 0.3), (0.17, 0.18), (0.1, 0.08), (0.05, 0.04), (0, 0.035)]
    bell_y = by - 0.06 - 0.5
    k.lathe("bell_dome", _c(k, bell), dome, at=(0, bell_y, bz), seg=24, roughness=0.24, metallic=0.45, emissive=_c(k, bell),
            emissive_strength=0.2)
    k.torus("bell_lip", _c(k, gold), 0.325, 0.03, at=(0, bell_y + 0.505, bz), seg_major=26, seg_minor=6, metallic=0.88, roughness=0.28)
    k.torus("bell_band", _c(k, gold), 0.235, 0.02, at=(0, bell_y + 0.32, bz), seg_major=24, seg_minor=5, metallic=0.85, roughness=0.32)
    k.sphere("bell_knob", _c(k, gold), 0.055, at=(0, bell_y + 0.57, bz), subdiv=1, metallic=0.88, roughness=0.3)
    k.sphere("bell_clapper", _c(k, "dark"), 0.075, at=(0.02, bell_y + 0.03, bz + 0.03), subdiv=1, roughness=0.4, metallic=0.5)
    k.rod("bell_rod", _c(k, "dark"), 0.02, 0.42, at=(0.01, bell_y + 0.08, bz + 0.015), axis="y", seg=6, roughness=0.5, metallic=0.5)
    k.sphere("bell_highlight", "cream", 0.045, at=(-0.16, bell_y + 0.42, bz + 0.2), subdiv=0, scale=(0.7, 1.6, 0.5), rot=("z", 26),
             roughness=0.1, emissive=k.col("cream"), emissive_strength=0.4)
    # striker hammer on a side arm
    hy = ay - 0.35
    k.box("bell_striker_arm", _c(k, metal), 0.06, 0.06, 0.34, at=(0.2, hy, 0.2), rot=("y", 28), bevel=0.018, metallic=0.72, roughness=0.4)
    k.sphere("bell_striker_head", _c(k, accent), 0.085, at=(0.285, hy + 0.03, 0.365), subdiv=1, roughness=0.35, metallic=0.3,
             emissive=k.col(accent), emissive_strength=0.5)
    k.torus("bell_striker_pivot", _c(k, gold), 0.045, 0.018, at=(0.16, hy + 0.03, 0.08), rot=("x", 90), seg_major=10, seg_minor=4,
            metallic=0.85, roughness=0.32)
    # warning lamp on the post
    ly = 1.5
    k.cyl("bell_lamp_base", _c(k, metal), 0.075, 0.04, at=(0, ly, 0.12), rot=("x", 90), seg=10, metallic=0.7, roughness=0.4)
    k.sphere("bell_lamp", _c(k, accent), 0.07, at=(0, ly, 0.17), subdiv=1, emissive=k.col(accent), emissive_strength=3.2, roughness=0.18)
    k.box("bell_sign", _c(k, bell), 0.3, 0.16, 0.03, at=(0, 0.74, 0.085), bevel=0.02, roughness=0.42)
    k.box("bell_sign_mark", _c(k, "cream"), 0.16, 0.03, 0.012, at=(0, 0.815, 0.104), roughness=0.6)
    k.box("bell_sign_mark", _c(k, "cream"), 0.1, 0.03, 0.012, at=(0, 0.765, 0.104), roughness=0.6)
    add_halo(k, (0, bell_y + 0.3, bz + 0.12), radius=0.42, color=bell, alpha=0.16, strength=2.0)
    add_halo(k, (0, ly, 0.24), radius=0.16, color=accent, alpha=0.2, strength=2.0)
    return k.merge("emergency_bell")


def vent_grate(palette=None, frame="metal", iron="iron", dark="void", glow="glow", accent="teal", stone="stone_dark",
               width=1.3, depth=0.8):
    """Floor vent grate: stone surround, steel frame with angled slats, corner bolts and two glowing eyes peeking from the dark duct below (1.3 x 0.8 m)."""
    k = Kit(palette)
    W, D = width, depth
    k.box("vent_surround", _c(k, stone), W + 0.16, 0.06, D + 0.16, at=(0, 0, 0), bevel=0.03, roughness=0.85)
    k.box("vent_frame", _c(k, frame), W, 0.08, D, at=(0, 0.06, 0), bevel=0.03, metallic=0.68, roughness=0.42)
    k.box("vent_duct", _c(k, "dark"), W - 0.14, 0.03, D - 0.14, at=(0, 0.075, 0), bevel=0.01, roughness=0.85)
    # inner duct walls (dark recess)
    for z in (-(D - 0.14) / 2 + 0.01, (D - 0.14) / 2 - 0.01):
        k.box("vent_wall", _c(k, dark), W - 0.14, 0.05, 0.02, at=(0, 0.1, z), roughness=0.8)
    # slats: angled steel bars across X
    n = 7
    for i in range(n):
        z = -(D - 0.24) / 2 + (D - 0.24) * i / (n - 1)
        k.box("vent_slat", _c(k, "iron"), W - 0.16, 0.022, 0.075, at=(0, 0.128, z), rot=("x", 32), center=True, bevel=0.007, metallic=0.62,
              roughness=0.45)
    # centre spine + edge light strip
    k.box("vent_spine", _c(k, frame), 0.06, 0.03, D - 0.16, at=(0, 0.135, 0), bevel=0.012, metallic=0.7, roughness=0.4)
    k.box("vent_glow_strip", _c(k, glow), 0.03, 0.014, 0.22, at=(0.46, 0.138, D / 2 - 0.075), emissive=k.col(glow), emissive_strength=2.8,
          roughness=0.22)
    k.box("vent_glow_strip", _c(k, accent), 0.03, 0.014, 0.22, at=(-0.46, 0.138, -D / 2 + 0.075), emissive=k.col(accent),
          emissive_strength=2.8, roughness=0.22)
    # corner bolts
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.cyl("vent_bolt", _c(k, frame), 0.04, 0.025, at=(sx * (W / 2 - 0.08), 0.14, sz * (D / 2 - 0.07)), seg=6, bevel=0.008,
                  metallic=0.72, roughness=0.4)
    # glowing eyes under the slats
    for sx in (-1, 1):
        k.sphere("vent_eye", _c(k, glow), 0.062, at=(sx * 0.1, 0.105, 0.05), subdiv=1, scale=(1.15, 0.8, 0.5), roughness=0.15,
                 emissive=k.col(glow), emissive_strength=3.4)
        k.sphere("vent_pupil", "void", 0.028, at=(sx * 0.1 - 0.008, 0.105, 0.08), subdiv=0, scale=(0.6, 1.2, 0.4), roughness=0.3)
    add_halo(k, (0, 0.42, 0.05), radius=0.3, color=glow, alpha=0.14, strength=2.0)
    return k.merge("vent_grate")


def security_camera(palette=None, body="cream", dark="dark", metal="metal", iron="iron", glow="glow", accent="red",
                    stone="stone_dark", glass="glass", gold="gold"):
    """CCTV camera on a bracket: wall plate, jointed arm, tilted housing with sun hood, lens barrel with glass, IR LEDs, red status light and cable (1.2 m)."""
    k = Kit(palette)
    # mounting plate (vertical on the wall at z = 0, y 0.78..1.08)
    k.box("cam_plate", _c(k, stone), 0.26, 0.34, 0.07, at=(0, 0.78, 0.112), bevel=0.025, roughness=0.82)
    for sx in (-1, 1):
        for yy in (0.84, 1.06):
            k.cyl("cam_plate_bolt", _c(k, metal), 0.028, 0.025, at=(sx * 0.085, yy, 0.15), rot=("x", 90), seg=6, metallic=0.75,
                  roughness=0.38)
    # joint arm
    k.sphere("cam_joint", _c(k, "metal"), 0.075, at=(0, 1.02, 0.19), subdiv=1, roughness=0.42, metallic=0.6)
    k.rod("cam_arm", _c(k, "metal"), 0.04, 0.36, at=(0, 1.07, 0.37), axis="z", rot=("x", -14), seg=8, metallic=0.72, roughness=0.38)
    k.torus("cam_joint_ring", _c(k, gold), 0.062, 0.018, at=(0, 1.02, 0.19), rot=("x", 90), seg_major=12, seg_minor=5, metallic=0.85,
            roughness=0.32)
    # camera housing, tilted 16 deg down
    tilt = 16
    cy, cz = 1.12, 0.62
    rot = [("x", tilt)]
    k.box("cam_body", _c(k, body), 0.2, 0.19, 0.46, at=(0, cy, cz), rot=rot, center=True, bevel=0.045, roughness=0.4, metallic=0.15)
    k.box("cam_hood", _c(k, body), 0.25, 0.035, 0.56, at=(0, cy + 0.115, cz + 0.02), rot=rot, center=True, bevel=0.015, roughness=0.4,
          metallic=0.15)
    k.box("cam_stripe", _c(k, "dark"), 0.206, 0.055, 0.4, at=(0, cy - 0.005, cz), rot=rot, center=True, bevel=0.01, roughness=0.5)
    k.box("cam_label", _c(k, accent), 0.14, 0.035, 0.012, at=(0, cy + 0.04, cz - 0.234), roughness=0.5)
    # lens barrel pointing +Z along the tilted axis
    s, c = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
    def along(t):
        # local +Z after rotating about X by +tilt: (0, -sin, cos)
        return (0.0, cy - s * t, cz + c * t)
    lx, ly, lz = along(0.25)
    k.rod("cam_lens", _c(k, "dark"), 0.075, 0.1, at=(lx, ly, lz), axis="z", rot=rot, seg=14, bevel=0.018, roughness=0.42, metallic=0.3)
    gx, gy, gz = along(0.302)
    k.rod("cam_glass", _c(k, glass), 0.06, 0.02, at=(gx, gy, gz), axis="z", rot=rot, seg=14, roughness=0.05, emissive=k.col(glass),
          emissive_strength=0.8)
    k.torus("cam_lens_ring", _c(k, "metal"), 0.076, 0.016, at=(gx - 0.005, gy + 0.002, gz - 0.004), rot=[("x", 90 + tilt)], seg_major=16,
            seg_minor=5, metallic=0.78, roughness=0.36)
    # IR LEDs around the lens
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        ox, oy = math.cos(a) * 0.095, math.sin(a) * 0.095
        px, py, pz = along(0.235)
        k.sphere("cam_ir", _c(k, "dark"), 0.02, at=(ox, py + oy * math.cos(math.radians(tilt)), pz - oy * math.sin(math.radians(tilt))),
                 subdiv=0, roughness=0.3, emissive=_c(k, accent), emissive_strength=1.2)
    # status LED
    k.sphere("cam_status", _c(k, accent), 0.028, at=(0.075, cy + 0.102 - s * 0.05, cz - 0.15 + c * 0.05), subdiv=0, emissive=k.col(accent),
             emissive_strength=3.4, roughness=0.15)
    # mount clamp under the body + cable
    k.box("cam_clamp", _c(k, "metal"), 0.12, 0.1, 0.12, at=(0, cy - 0.09, cz - 0.14), bevel=0.03, metallic=0.7, roughness=0.4)
    k.tube("cam_cable", _c(k, "dark"), [(0, cy - 0.02, cz - 0.24), (0.06, 1.02, 0.34), (0.1, 0.95, 0.2), (0.14, 0.74, 0.13), (0.2, 0.5, 0.13),
                                        (0.24, 0.24, 0.12), (0.3, 0.05, 0.2)], r=0.02, seg=6, smooth=5, roughness=0.7)
    add_halo(k, (gx, gy + 0.0, gz + 0.1), radius=0.26, color=accent, alpha=0.18, strength=2.1)
    return k.merge("security_camera")


def trivia_buzzer(palette=None, body="red", base="dark", gold="gold", glow="glow", accent="teal", metal="metal", cream="cream"):
    """Tabletop quiz buzzer: dark round base with gold band, glossy red dome, white hit ring, small cable and side lamp (0.34 m)."""
    k = Kit(palette)
    k.lathe("buzz_base", _c(k, base), [(0, 0), (0.24, 0), (0.25, 0.03), (0.23, 0.07), (0.17, 0.1), (0.15, 0.11), (0, 0.11)], seg=22,
            roughness=0.45, metallic=0.35)
    k.torus("buzz_band", _c(k, gold), 0.238, 0.022, at=(0, 0.045, 0), seg_major=24, seg_minor=6, metallic=0.86, roughness=0.3)
    k.torus("buzz_neck", _c(k, metal), 0.15, 0.028, at=(0, 0.115, 0), seg_major=22, seg_minor=6, metallic=0.72, roughness=0.4)
    # dome
    dome = [(0, 0), (0.16, 0), (0.175, 0.03), (0.165, 0.09), (0.13, 0.155), (0.075, 0.2), (0.025, 0.215), (0, 0.217)]
    k.lathe("buzz_dome", _c(k, body), dome, at=(0, 0.13, 0), seg=22, roughness=0.22, metallic=0.12, emissive=_c(k, body),
            emissive_strength=0.4)
    k.torus("buzz_ring", "cream", 0.168, 0.016, at=(0, 0.17, 0), seg_major=24, seg_minor=5, roughness=0.35, emissive=k.col("cream"),
            emissive_strength=0.5)
    # highlight
    k.sphere("buzz_shine", "cream", 0.05, at=(-0.07, 0.3, 0.06), subdiv=0, scale=(1.1, 0.5, 0.8), rot=("z", 20), roughness=0.1,
             emissive=k.col("cream"), emissive_strength=0.6)
    # indicator LED + cable
    k.sphere("buzz_led", _c(k, accent), 0.032, at=(0.21, 0.085, 0.0), subdiv=0, emissive=k.col(accent), emissive_strength=3.2, roughness=0.15)
    k.box("buzz_led_plate", _c(k, metal), 0.08, 0.03, 0.09, at=(0.2, 0.06, 0.0), bevel=0.012, metallic=0.72, roughness=0.4)
    k.tube("buzz_cable", _c(k, "dark"), [(0.24, 0.06, 0), (0.36, 0.03, 0.05), (0.46, 0.02, -0.06), (0.6, 0.02, 0.02), (0.74, 0.02, -0.04)],
           r=0.018, seg=6, smooth=4, roughness=0.7)
    k.box("buzz_plug", _c(k, "dark"), 0.07, 0.045, 0.1, at=(0.75, 0, -0.04), bevel=0.015, roughness=0.55)
    add_halo(k, (0, 0.4, 0), radius=0.32, color=body, alpha=0.16, strength=2.0)
    return k.merge("trivia_buzzer")


PROPS_PARTY = {
    "meeting_table": meeting_table, "podium": podium, "voting_booth": voting_booth, "ballot_box": ballot_box,
    "task_console": task_console, "meeple_token": meeple_token, "dice": dice, "playing_cards": playing_cards,
    "party_banner": party_banner, "photo_booth": photo_booth, "pinata": pinata, "confetti_cannon": confetti_cannon,
    "emergency_bell": emergency_bell, "vent_grate": vent_grate, "security_camera": security_camera, "trivia_buzzer": trivia_buzzer,
}
