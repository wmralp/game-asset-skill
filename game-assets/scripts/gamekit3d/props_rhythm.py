"""Rhythm, music and party-stage props: instruments, stage gear, neon signage and party food.

Neon palettes (neon_pink / neon_cyan / neon_purple) + emissive materials + additive halo
cards make these pop under the `neon` cinematic light preset. Y up, metres, base pivot, front +Z.
"""
import math

from .props import Kit, add_flame, add_halo
from .mesh import rounded_rect_outline, disc, quad

TAU = 2 * math.pi


def _knob(k, mat, color, x, y, z, r=0.035, h=0.04, axis="z", seg=8, **mkw):
    """Small control knob pointing along +Z (default) or +Y."""
    if axis == "z":
        k.rod(mat, color, r, h, at=(x, y, z), axis="z", seg=seg, **mkw)
    else:
        k.cyl(mat, color, r, h, at=(x, y, z), seg=seg, **mkw)


# ------------------------------------------------------------------ speakers ----

def speaker_stack(palette=None, body="dark", cone="iron", metal="steel", glow="neon_pink", accent="neon_cyan", width=0.95,
                  height=1.9):
    """Stacked PA speakers: two banded cabinets, big woofer with dust cap, tweeter horn, glowing rims, corner guards, top handle (1.9 m)."""
    k = Kit(palette)
    w = width
    h1 = height * 0.56
    h2 = height * 0.42
    d = w * 0.62
    g1 = k.col(glow)
    g2 = k.col(accent)
    # lower cabinet
    k.box("speaker_cab_low", body, w, h1, d, at=(0, 0.03, 0), bevel=0.05, roughness=0.62)
    k.box("speaker_cab_low_top", k.shade(k.col(body), 0.1), w + 0.02, 0.06, d + 0.02, at=(0, 0.03 + h1 - 0.04, 0), bevel=0.025, roughness=0.55)
    for sx in (-1, 1):
        for y in (0.03, 0.03 + h1 - 0.1):
            k.box("speaker_guard", metal, 0.07, 0.1, d + 0.03, at=(sx * (w / 2 - 0.03), y, 0), bevel=0.02, metallic=0.7, roughness=0.42)
    # big woofer on the lower cabinet
    wz = d / 2
    wy = 0.03 + h1 * 0.5
    k.cyl("speaker_rim", metal, w * 0.39, 0.05, at=(0, wy, wz - 0.01), rot=("x", 90), seg=20, bevel=0.015, metallic=0.7, roughness=0.42)
    k.torus("speaker_rim_glow", glow, w * 0.39, 0.026, at=(0, wy, wz + 0.035), rot=("x", 90), seg_major=24, seg_minor=5, emissive=g1,
            emissive_strength=3.0, roughness=0.2)
    k.torus("speaker_surround", k.col("dark"), w * 0.34, 0.05, at=(0, wy, wz + 0.02), rot=("x", 90), seg_major=22, seg_minor=6, roughness=0.7)
    k.lathe("speaker_cone", cone, [(0, 0.0), (w * 0.3, 0.0), (w * 0.2, 0.07), (w * 0.1, 0.1), (0, 0.11)], at=(0, wy, wz + 0.0),
            rot=("x", 90), seg=20, roughness=0.5, metallic=0.25)
    k.sphere("speaker_cap", k.shade(k.col(cone), 0.25), w * 0.11, at=(0, wy, wz + 0.1), subdiv=1, scale=(1, 1, 0.5), roughness=0.3,
             emissive=g1, emissive_strength=0.6)
    # bass port + badge
    k.box("speaker_port", "void", w * 0.42, 0.07, 0.03, at=(0, 0.03 + h1 * 0.12, wz), bevel=0.03, roughness=0.8)
    k.box("speaker_badge", glow, w * 0.16, 0.035, 0.025, at=(0, 0.03 + h1 * 0.9, wz + 0.005), bevel=0.01, emissive=g1,
          emissive_strength=2.8, roughness=0.2)
    # upper cabinet (slightly narrower, angled forward a touch)
    yb = 0.03 + h1 + 0.015
    k.box("speaker_cab_top", k.shade(k.col(body), 0.04), w * 0.92, h2, d * 0.8, at=(0, yb, 0.02), bevel=0.05, roughness=0.6)
    tw = w * 0.92
    tz = 0.02 + d * 0.4
    ty = yb + h2 * 0.62
    k.cyl("speaker_tweeter_rim", metal, tw * 0.3, 0.045, at=(0, ty, tz - 0.01), rot=("x", 90), seg=18, bevel=0.012, metallic=0.7,
          roughness=0.42)
    k.torus("speaker_tweeter_glow", accent, tw * 0.3, 0.022, at=(0, ty, tz + 0.03), rot=("x", 90), seg_major=20, seg_minor=5,
            emissive=g2, emissive_strength=3.0, roughness=0.2)
    k.lathe("speaker_horn", cone, [(0, 0.0), (tw * 0.1, 0.0), (tw * 0.24, 0.075), (tw * 0.2, 0.08), (tw * 0.08, 0.02), (0, 0.02)],
            at=(0, ty, tz), rot=("x", 90), seg=18, roughness=0.4, metallic=0.3)
    k.sphere("speaker_horn_cap", k.shade(k.col(cone), 0.3), tw * 0.06, at=(0, ty, tz + 0.03), subdiv=0, roughness=0.3)
    k.box("speaker_eq", accent, tw * 0.5, 0.08, 0.03, at=(0, yb + h2 * 0.17, tz + 0.0), bevel=0.02, emissive=g2, emissive_strength=2.4,
          roughness=0.25)
    for i in range(4):
        k.box("speaker_eq_bar", "void", 0.022, 0.05, 0.015, at=(-tw * 0.18 + i * tw * 0.12, yb + h2 * 0.17 + 0.015, tz + 0.02),
              roughness=0.6)
    # top handle
    k.tube("speaker_handle", metal, [(-0.18, yb + h2, 0.02), (-0.18, yb + h2 + 0.08, 0.02), (0.18, yb + h2 + 0.08, 0.02),
                                     (0.18, yb + h2, 0.02)], r=0.028, seg=6, smooth=2, metallic=0.7, roughness=0.42)
    add_halo(k, (0, wy, wz + 0.16), radius=w * 0.5, color=glow, alpha=0.22, strength=2.3)
    add_halo(k, (0, ty, tz + 0.16), radius=tw * 0.42, color=accent, alpha=0.2, strength=2.2)
    return k.merge("speaker_stack")


def boombox(palette=None, body="dark", metal="steel", cone="iron", glow="neon_cyan", accent="neon_pink", gold="gold",
            dark="void", glass="glass"):
    """Retro boombox: two round speakers, cassette deck with twin reels, slider mixer, carry handle and whip antenna (0.95 x 0.58 m)."""
    k = Kit(palette)
    W, H, D = 0.94, 0.44, 0.24
    g1, g2 = k.col(glow), k.col(accent)
    k.box("boom_body", body, W, H, D, at=(0, 0.04, 0), bevel=0.055, roughness=0.5)
    k.box("boom_top", k.shade(k.col(body), 0.1), W * 0.96, 0.05, D + 0.02, at=(0, 0.04 + H - 0.03, 0), bevel=0.03, roughness=0.45)
    k.box("boom_face", k.shade(k.col(body), 0.04), W * 0.92, H * 0.8, 0.03, at=(0, 0.1, D / 2 - 0.01), bevel=0.025, roughness=0.42)
    for sx in (-1, 1):
        k.box("boom_foot", metal, 0.12, 0.04, D * 0.8, at=(sx * 0.34, 0, 0), bevel=0.015, metallic=0.7, roughness=0.42)
        cx = sx * 0.3
        cy = 0.04 + H * 0.5
        k.cyl("boom_speaker_rim", metal, 0.175, 0.04, at=(cx, cy, D / 2 + 0.005), rot=("x", 90), seg=18, bevel=0.012, metallic=0.72,
              roughness=0.4)
        k.torus("boom_speaker_glow", glow if sx < 0 else accent, 0.175, 0.02, at=(cx, cy, D / 2 + 0.03), rot=("x", 90), seg_major=20,
                seg_minor=5, emissive=g1 if sx < 0 else g2, emissive_strength=3.0, roughness=0.2)
        k.lathe("boom_cone", cone, [(0, 0), (0.145, 0), (0.09, 0.05), (0.045, 0.072), (0, 0.078)], at=(cx, cy, D / 2 + 0.01),
                rot=("x", 90), seg=16, roughness=0.5, metallic=0.2)
        k.sphere("boom_cap", k.shade(k.col(cone), 0.3), 0.055, at=(cx, cy, D / 2 + 0.085), subdiv=0, scale=(1, 1, 0.5), roughness=0.3)
    # cassette deck in the middle
    my = 0.04 + H * 0.56
    k.box("boom_deck", dark, 0.3, 0.19, 0.04, at=(0, my - 0.075, D / 2 + 0.012), bevel=0.02, roughness=0.55)
    k.box("boom_window", "glass", 0.24, 0.1, 0.02, at=(0, my - 0.03, D / 2 + 0.034), bevel=0.012, roughness=0.1,
          emissive=k.col(glass), emissive_strength=0.4)
    for sx in (-1, 1):
        k.cyl("boom_reel", "cream", 0.03, 0.012, at=(sx * 0.06, my + 0.02, D / 2 + 0.046), rot=("x", 90), seg=10, roughness=0.4)
        k.cyl("boom_reel_hub", "dark", 0.014, 0.02, at=(sx * 0.06, my + 0.02, D / 2 + 0.05), rot=("x", 90), seg=6, roughness=0.5)
    k.box("boom_deck_glow", accent, 0.3, 0.02, 0.03, at=(0, my + 0.09, D / 2 + 0.02), bevel=0.008, emissive=g2, emissive_strength=2.8,
          roughness=0.2)
    for i in range(5):
        k.box("boom_key", metal if i not in (1, 3) else accent, 0.04, 0.03, 0.035, at=(-0.12 + i * 0.06, my - 0.12, D / 2 + 0.03),
              bevel=0.01, metallic=0.7, roughness=0.4, emissive=g2 if i in (1, 3) else None, emissive_strength=2.2 if i in (1, 3) else 0)
    # top controls: sliders and knobs
    for i in range(4):
        k.box("boom_slider_slot", dark, 0.018, 0.02, 0.14, at=(-0.2 + i * 0.075, 0.04 + H + 0.005, 0.0), roughness=0.6)
        k.box("boom_slider", accent if i % 2 else metal, 0.035, 0.035, 0.04,
              at=(-0.2 + i * 0.075, 0.04 + H + 0.015, -0.05 + 0.035 * ((i * 3) % 4)), bevel=0.01,
              emissive=g2 if i % 2 else None, emissive_strength=2.4 if i % 2 else 0, metallic=0.7, roughness=0.4)
    for i in range(3):
        _knob(k, metal, "gold", 0.2 + i * 0.075, 0.04 + H + 0.003, 0.03, r=0.032, h=0.04, axis="y", seg=8, metallic=0.8, roughness=0.35)
    # carry handle
    k.tube("boom_handle", metal, [(-0.36, 0.04 + H, 0), (-0.36, 0.04 + H + 0.15, 0), (-0.2, 0.04 + H + 0.19, 0), (0.2, 0.04 + H + 0.19, 0),
                                  (0.36, 0.04 + H + 0.15, 0), (0.36, 0.04 + H, 0)], r=0.028, seg=7, smooth=3, metallic=0.75, roughness=0.4)
    for sx in (-1, 1):
        k.box("boom_handle_mount", metal, 0.1, 0.05, 0.1, at=(sx * 0.36, 0.04 + H - 0.01, 0), bevel=0.02, metallic=0.75, roughness=0.4)
    # whip antenna
    k.rod("boom_antenna", metal, 0.012, 0.54, at=(0.42, 0.04 + H + 0.3, -0.06), axis="y", rot=("z", -12), seg=5, metallic=0.8,
          roughness=0.35)
    k.sphere("boom_antenna_tip", accent, 0.026, at=(0.475, 0.04 + H + 0.56, -0.06), subdiv=0, emissive=g2, emissive_strength=3.0)
    add_halo(k, (0, 0.42, D / 2 + 0.16), radius=0.34, color=glow, alpha=0.18, strength=2.1)
    return k.merge("boombox")


# ---------------------------------------------------------------- stage gear ----

def dj_turntable(palette=None, body="dark", top="stage", metal="steel", cone=None, glow="neon_cyan", accent="neon_pink",
                vinyl="void", label="red", gold="gold"):
    """DJ turntable / mixer unit: plinth, spinning platter with vinyl grooves and label, tonearm, crossfader, knobs, glowing VU meters (0.95 x 0.3 m)."""
    k = Kit(palette)
    g1, g2 = k.col(glow), k.col(accent)
    W, D, H = 0.9, 0.6, 0.15
    k.box("deck_body", body, W, H, D, at=(0, 0.02, 0), bevel=0.04, roughness=0.5)
    k.box("deck_top", k.shade(k.col(body), 0.1), W * 0.97, 0.03, D * 0.97, at=(0, 0.02 + H - 0.01, 0), bevel=0.025, roughness=0.42)
    y0 = 0.02 + H + 0.015
    for sx in (-1, 1):
        k.box("deck_foot", metal, 0.12, 0.03, 0.1, at=(sx * 0.34, 0, 0.2), bevel=0.01, metallic=0.7, roughness=0.42)
        k.box("deck_foot", metal, 0.12, 0.03, 0.1, at=(sx * 0.34, 0, -0.2), bevel=0.01, metallic=0.7, roughness=0.42)
    # platter on the left
    px, pz = -0.17, -0.02
    k.rod("deck_platter", metal, 0.245, 0.045, at=(px, y0 + 0.02, pz), axis="y", seg=24, bevel=0.01, metallic=0.78, roughness=0.38)
    k.rod("deck_vinyl", vinyl, 0.22, 0.022, at=(px, y0 + 0.05, pz), axis="y", seg=24, roughness=0.3)
    for rr, kk in ((0.195, 0.07), (0.16, 0.1), (0.115, 0.08)):
        k.torus("deck_groove", k.shade(k.col(vinyl), kk), rr, 0.006, at=(px, y0 + 0.062, pz), seg_major=26, seg_minor=4, roughness=0.3)
    k.cyl("deck_label", label, 0.075, 0.012, at=(px, y0 + 0.062, pz), seg=18, roughness=0.45, emissive=k.col(label), emissive_strength=0.9)
    k.rod("deck_spindle", metal, 0.015, 0.05, at=(px, y0 + 0.08, pz), axis="y", seg=8, metallic=0.85, roughness=0.3)
    k.torus("deck_platter_glow", glow, 0.252, 0.02, at=(px, y0 + 0.02, pz), seg_major=26, seg_minor=5, emissive=g1, emissive_strength=3.0,
            roughness=0.2)
    # strobe dots on the platter rim
    for i in range(8):
        a = TAU * i / 8
        k.box("deck_strobe", glow, 0.03, 0.012, 0.03, at=(px + math.cos(a) * 0.232, y0 + 0.046, pz + math.sin(a) * 0.232), rot=("y", -math.degrees(a)),
              emissive=g1, emissive_strength=3.2, roughness=0.2)
    # tonearm (right side of the platter)
    k.cyl("deck_arm_base", metal, 0.055, 0.05, at=(0.16, y0, -0.18), seg=12, bevel=0.015, metallic=0.8, roughness=0.36)
    k.tube("deck_arm", metal, [(0.16, y0 + 0.06, -0.18), (0.17, y0 + 0.085, -0.06), (0.08, y0 + 0.08, 0.12), (0.03, y0 + 0.07, 0.16)],
           r=0.014, seg=6, smooth=3, metallic=0.82, roughness=0.34)
    k.box("deck_cartridge", accent, 0.05, 0.035, 0.07, at=(0.01, y0 + 0.055, 0.17), rot=("y", 25), bevel=0.012, emissive=g2,
          emissive_strength=2.6, roughness=0.3)
    k.torus("deck_arm_weight", metal, 0.035, 0.018, at=(0.158, y0 + 0.06, -0.22), rot=("x", 90), seg_major=12, seg_minor=5, metallic=0.8,
            roughness=0.36)
    # mixer strip on the right
    mx = 0.34
    k.box("deck_mixer", top, 0.15, 0.03, 0.5, at=(mx, y0, 0.0), bevel=0.012, roughness=0.45)
    for i in range(3):
        k.box("deck_vu", glow if i != 1 else accent, 0.028, 0.1, 0.03, at=(mx - 0.04 + i * 0.04, y0 + 0.03, -0.19), bevel=0.008,
              emissive=g1 if i != 1 else g2, emissive_strength=3.0, roughness=0.2)
    for i in range(2):
        k.box("deck_fader_slot", "void", 0.022, 0.012, 0.17, at=(mx - 0.03 + i * 0.06, y0 + 0.03, -0.04), roughness=0.7)
        k.box("deck_fader", metal if i else accent, 0.05, 0.03, 0.035, at=(mx - 0.03 + i * 0.06, y0 + 0.035, -0.09 + i * 0.09),
              bevel=0.01, metallic=0.75, roughness=0.38, emissive=g2 if i == 0 else None, emissive_strength=2.4 if i == 0 else 0)
    k.box("deck_crossfader_slot", "void", 0.11, 0.012, 0.022, at=(mx, y0 + 0.03, 0.1), roughness=0.7)
    k.box("deck_crossfader", accent, 0.035, 0.035, 0.05, at=(mx + 0.02, y0 + 0.035, 0.1), bevel=0.012, emissive=g2, emissive_strength=2.8,
          roughness=0.3)
    for i in range(3):
        _knob(k, metal, "gold", mx - 0.04 + i * 0.04, y0 + 0.02, 0.19, r=0.028, h=0.04, axis="y", seg=8, metallic=0.85, roughness=0.34)
    k.box("deck_start", accent, 0.07, 0.025, 0.05, at=(mx, y0 + 0.02, 0.34), bevel=0.012, emissive=g2, emissive_strength=3.0, roughness=0.25)
    add_halo(k, (px, y0 + 0.3, pz), radius=0.3, color=glow, alpha=0.16, strength=2.0)
    return k.merge("dj_turntable")


def spotlight(palette=None, body="dark", metal="steel", cone=None, lens="glow", gel="neon_pink", base="iron", glow="glow"):
    """Stage spotlight on a tripod: three legs, centre column, yoke, tilted PAR can with coloured gel rim and big emissive lens (1.75 m)."""
    k = Kit(palette)
    g = k.col(lens)
    top = 1.18
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.tube("spot_leg", metal, [(c * 0.42, 0.03, s * 0.42), (c * 0.2, top * 0.5, s * 0.2), (c * 0.045, top, s * 0.045)], r=0.028,
               seg=6, smooth=2, metallic=0.72, roughness=0.4)
        k.sphere("spot_foot", "dark", 0.05, at=(c * 0.42, 0.05, s * 0.42), subdiv=0, roughness=0.8)
        k.box("spot_brace", metal, 0.5, 0.03, 0.03, at=(c * 0.21, 0.24, s * 0.21), rot=("y", -a), center=True, bevel=0.01,
              metallic=0.7, roughness=0.42)
    k.rod("spot_column", metal, 0.035, top - 0.1, at=(0, (top + 0.1) / 2, 0), axis="y", seg=8, metallic=0.75, roughness=0.4)
    for y in (0.42, 0.78):
        k.torus("spot_clamp", body, 0.052, 0.024, at=(0, y, 0), seg_major=10, seg_minor=5, roughness=0.5)
    k.rod("spot_column_top", body, 0.045, 0.3, at=(0, top + 0.1, 0), axis="y", seg=8, roughness=0.5)
    hy = top + 0.18
    # yoke
    k.box("spot_yoke_base", body, 0.12, 0.07, 0.12, at=(0, hy - 0.04, 0), bevel=0.02, roughness=0.5)
    for sx in (-1, 1):
        k.box("spot_yoke_arm", body, 0.05, 0.34, 0.09, at=(sx * 0.2, hy, 0.0), bevel=0.018, roughness=0.5)
        k.cyl("spot_yoke_bolt", metal, 0.045, 0.04, at=(sx * 0.215, hy + 0.2, 0.0), rot=("z", sx * 90), seg=8, metallic=0.8,
              roughness=0.36)
    cy = hy + 0.2
    tilt = [("x", 38)]                     # aims up-forward
    # PAR can body (lathe along Y -> rotate x 90 to face +Z, then tilt)
    can = [(0, 0.0), (0.17, 0.0), (0.19, 0.05), (0.19, 0.36), (0.21, 0.4), (0.21, 0.45), (0.19, 0.45)]
    k.lathe("spot_can", body, can, at=(0, cy, 0), rot=[("x", 90 + 38)], seg=16, roughness=0.48, metallic=0.25)
    # lens + gel rim placed along the tilted axis
    ax, ay, az = 0.0, math.sin(math.radians(38)), math.cos(math.radians(38))
    lx, ly, lz = ax * 0.43, cy + ay * 0.43, az * 0.43
    k.torus("spot_gel_ring", gel, 0.205, 0.032, at=(lx, ly, lz), rot=[("x", 90 + 38)], seg_major=18, seg_minor=6, emissive=k.col(gel),
            emissive_strength=2.8, roughness=0.25)
    k.rod("spot_lens", lens, 0.185, 0.035, at=(lx - ax * 0.01, ly - ay * 0.01, lz - az * 0.01), axis="z", rot=("x", 38), seg=16,
          roughness=0.08, emissive=g, emissive_strength=3.6)
    # back vent + barn doors hint + cable
    k.torus("spot_back_ring", metal, 0.175, 0.024, at=(0, cy - ay * 0.02, -az * 0.02), rot=[("x", 90 + 38)], seg_major=16, seg_minor=5,
            metallic=0.72, roughness=0.4)
    k.tube("spot_cable", "dark", [(0, cy - 0.19, 0.0), (0.08, cy - 0.34, -0.05), (0.02, hy + 0.05, -0.1), (0.14, hy - 0.3, -0.08),
                                   (0.16, 0.3, -0.1), (0.26, 0.05, -0.2)], r=0.022, seg=6, smooth=4, roughness=0.7)
    for a in (-1, 1):
        k.box("spot_barn", body, 0.26, 0.02, 0.18, at=(lx + a * 0.2, ly + 0.04, lz + 0.12), rot=[("x", 38), ("y", a * 22)], center=True,
              bevel=0.008, roughness=0.5)
    k.sphere("spot_lens_glow", "cream", 0.1, at=(lx + ax * 0.05, ly + ay * 0.05, lz + az * 0.05), subdiv=0, emissive=g, emissive_strength=3.8,
             roughness=0.1)
    add_halo(k, (lx + ax * 0.16, ly + ay * 0.16, lz + az * 0.16), radius=0.42, color=gel, alpha=0.26, strength=2.5)
    return k.merge("spotlight")


def stage_truss(palette=None, metal="steel", dark="dark", glow="neon_cyan", accent="neon_pink", spotlight="glow", width=3.0,
                height=2.6):
    """Goalpost stage truss: two box trusses, crossbeam, diagonal lacing, three hanging spotlights and neon tube strips (3.1 x 2.7 m)."""
    k = Kit(palette)
    g1, g2 = k.col(glow), k.col(accent)
    W, H, S = width, height, 0.26      # S = truss section size
    x0 = W / 2
    def truss(p0, p1, n, r=0.028):
        (ax, ay, az), (bx, by, bz) = p0, p1
        for ox, oz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.tube("truss_chord", metal, [(ax + ox * S / 2, ay, az + oz * S / 2), (bx + ox * S / 2, by, bz + oz * S / 2)], r=r, seg=6,
                   metallic=0.72, roughness=0.4)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            for (ox, oz), (px, pz) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
                if (i + (ox > 0)) % 2:
                    ox, oz, px, pz = px, pz, ox, oz
                a = (ax + (bx - ax) * t0 + ox * S / 2, ay + (by - ay) * t0, az + (bz - az) * t0 + oz * S / 2)
                b = (ax + (bx - ax) * t1 + px * S / 2, ay + (by - ay) * t1, az + (bz - az) * t1 + pz * S / 2)
                k.tube("truss_lace", metal, [a, b], r=r * 0.62, seg=5, metallic=0.68, roughness=0.42)
    # base plates + vertical towers
    for sx in (-1, 1):
        k.box("truss_base", dark, S + 0.36, 0.05, S + 0.36, at=(sx * x0, 0, 0), bevel=0.02, roughness=0.55)
        k.box("truss_base_trim", accent, S + 0.4, 0.025, S + 0.4, at=(sx * x0, 0.05, 0), bevel=0.01, emissive=g2, emissive_strength=2.6,
              roughness=0.3)
        k.box("truss_base_post", metal, S * 0.5, 0.08, S * 0.5, at=(sx * x0, 0.075, 0), bevel=0.02, metallic=0.7, roughness=0.42)
        truss((sx * x0, 0.15, 0), (sx * x0, H, 0), 7)
        # neon tube on the inner face of each tower
        k.rod("truss_neon", glow if sx < 0 else accent, 0.022, H - 0.5, at=(sx * (x0 - S / 2 - 0.03), H / 2 + 0.1, 0), axis="y", seg=6,
              emissive=g1 if sx < 0 else g2, emissive_strength=3.2, roughness=0.2)
    truss((-x0, H, 0), (x0, H, 0), 10)
    # neon strip under the crossbeam
    k.rod("truss_neon_top", glow, 0.024, W - 0.5, at=(0, H - S / 2 - 0.035, 0), axis="x", seg=6, emissive=g1, emissive_strength=3.2,
          roughness=0.2)
    # mounting clamps + three hanging spotlights
    for i, sx in enumerate((-0.85, 0.0, 0.85)):
        cx = sx
        k.box("truss_clamp", dark, 0.14, 0.14, 0.14, at=(cx, H - S / 2 - 0.1, 0), bevel=0.025, roughness=0.55)
        k.tube("truss_hook", metal, [(cx, H - S / 2 - 0.16, 0), (cx, H - S / 2 - 0.26, 0)], r=0.022, seg=5, metallic=0.75, roughness=0.4)
        cy = H - S / 2 - 0.38
        k.box("truss_lamp_yoke", dark, 0.3, 0.05, 0.08, at=(cx, cy + 0.06, 0), bevel=0.018, roughness=0.5)
        can_tilt = 16 + i * 8
        k.lathe("truss_lamp_can", dark, [(0, 0), (0.11, 0), (0.13, 0.035), (0.13, 0.22), (0.145, 0.25), (0.145, 0.29), (0.12, 0.29)],
                at=(cx, cy, 0.02), rot=[("x", 90 + can_tilt)], seg=12, roughness=0.48, metallic=0.25)
        ax, ay, az = 0.0, math.sin(math.radians(can_tilt)), math.cos(math.radians(can_tilt))
        col = (accent, glow, accent)[i]
        k.torus("truss_lamp_ring", col, 0.14, 0.024, at=(cx + ax * 0.28, cy + ay * 0.28, 0.02 + az * 0.28), rot=[("x", 90 + can_tilt)],
                seg_major=14, seg_minor=5, emissive=k.col(col), emissive_strength=2.8, roughness=0.25)
        k.rod("truss_lamp_lens", spotlight, 0.12, 0.025, at=(cx + ax * 0.285, cy + ay * 0.285, 0.02 + az * 0.285), axis="z", rot=("x", can_tilt),
              seg=14, emissive=k.col(spotlight), emissive_strength=3.6, roughness=0.08)
        add_halo(k, (cx + ax * 0.42, cy + ay * 0.42, 0.02 + az * 0.42), radius=0.3, color=col, alpha=0.24, strength=2.4)
    # side fill lights on the towers
    for sx in (-1, 1):
        k.box("truss_fill", dark, 0.14, 0.2, 0.16, at=(sx * (x0 - S / 2 - 0.1), 1.5, 0.02), bevel=0.03, roughness=0.5)
        k.box("truss_fill_lens", glow, 0.1, 0.15, 0.03, at=(sx * (x0 - S / 2 - 0.1), 1.525, 0.1), bevel=0.02, emissive=g1,
              emissive_strength=3.0, roughness=0.15)
    return k.merge("stage_truss")


# ---------------------------------------------------------------- instruments ----

def microphone(palette=None, stand="steel", mic="dark", grille="neon_cyan", glow="glow", base="iron", ring="gold", wood=None):
    """Stage microphone on a round-base stand: telescopic pole, clutch, tilted mic with glowing mesh grille and red ring (1.5 m)."""
    k = Kit(palette)
    g = k.col(grille)
    prof = [(0, 0), (0.17, 0), (0.18, 0.025), (0.15, 0.055), (0.04, 0.075), (0, 0.075)]
    k.lathe("mic_base", base, prof, seg=16, roughness=0.5, metallic=0.55)
    k.torus("mic_base_ring", grille, 0.172, 0.014, at=(0, 0.03, 0), seg_major=20, seg_minor=4, emissive=g, emissive_strength=2.6,
            roughness=0.2)
    k.rod("mic_pole_low", stand, 0.022, 0.62, at=(0, 0.07 + 0.31, 0), axis="y", seg=8, metallic=0.78, roughness=0.38)
    k.torus("mic_clutch", mic, 0.036, 0.018, at=(0, 0.72, 0), seg_major=12, seg_minor=5, roughness=0.5)
    k.rod("mic_pole_high", stand, 0.016, 0.55, at=(0, 0.72 + 0.27, 0), axis="y", seg=8, metallic=0.8, roughness=0.36)
    k.cyl("mic_clip", mic, 0.04, 0.08, at=(0, 1.25, 0), seg=10, bevel=0.012, roughness=0.5)
    # mic capsule tilted forward on the top: local axis Y, rotated about X by +62 deg -> points up-forward (+Z)
    tilt = 58
    cy, cz = 1.42, 0.1
    mrot = [("x", tilt)]
    ax, ay, az = 0.0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    k.rod("mic_handle", mic, 0.036, 0.19, at=(0, cy, cz), axis="y", rot=("x", tilt), seg=12, bevel=0.01, roughness=0.42, metallic=0.35)
    k.torus("mic_band", "red", 0.04, 0.012, at=(0 + ax * 0.085, cy + ay * 0.085, cz + az * 0.085), rot=[("x", tilt + 90)], seg_major=12,
            seg_minor=5, roughness=0.35, emissive=k.col("red"), emissive_strength=0.8)
    # grille: slightly bigger ribbed sphere at the top of the handle
    gy, gz = cy + ay * 0.17, cz + az * 0.17
    k.sphere("mic_grille", grille, 0.082, at=(0, gy + ay * 0.05, gz + az * 0.05), subdiv=1, scale=(1.0, 1.12, 1.0), rot=("x", tilt),
             roughness=0.32, metallic=0.55, emissive=g, emissive_strength=1.3)
    for s in (-0.035, 0.0, 0.035):
        k.torus("mic_grille_rib", k.shade(k.col(grille), -0.15), 0.08 - abs(s) * 0.25, 0.008, at=(0, gy + ay * (0.05 + s), gz + az * (0.05 + s)),
                rot=[("x", tilt + 90)], seg_major=14, seg_minor=4, metallic=0.6, roughness=0.35, emissive=g, emissive_strength=0.9)
    k.torus("mic_grille_ring", ring, 0.086, 0.015, at=(0, gy - ay * 0.02, gz - az * 0.02), rot=[("x", tilt + 90)], seg_major=16, seg_minor=5,
            metallic=0.85, roughness=0.3)
    # cable looping down the pole
    k.tube("mic_cable", "dark", [(0, cy - ay * 0.09, cz - az * 0.09), (0.06, 1.2, 0.02), (-0.05, 0.95, -0.02), (0.04, 0.6, 0.0),
                                 (0.1, 0.2, 0.06), (0.3, 0.03, 0.18)], r=0.014, seg=5, smooth=4, roughness=0.7)
    add_halo(k, (0, gy + ay * 0.06, gz + az * 0.06), radius=0.2, color=grille, alpha=0.2, strength=2.1)
    return k.merge("microphone")


def drum(palette=None, shell="red", head="cream", hoop="steel", gold="gold", wood="wood", glow="glow", glow_ring=False):
    """Floor tom / snare on three legs: lacquered shell with ribs, cream heads, steel hoops, gold lugs, three angled legs (0.62 m)."""
    k = Kit(palette)
    r, h, y0 = 0.27, 0.34, 0.13
    k.cyl("drum_shell", shell, r, h, at=(0, y0, 0), seg=20, roughness=0.22, metallic=0.2)
    k.cyl("drum_head_top", head, r * 0.96, 0.025, at=(0, y0 + h - 0.012, 0), seg=20, roughness=0.72)
    k.cyl("drum_head_bottom", head, r * 0.96, 0.025, at=(0, y0 - 0.008, 0), seg=20, roughness=0.72)
    for yy in (y0 + 0.03, y0 + h - 0.03):
        k.torus("drum_hoop", hoop, r + 0.012, 0.024, at=(0, yy, 0), seg_major=24, seg_minor=6, metallic=0.82, roughness=0.34)
    k.torus("drum_rib", k.shade(k.col(shell), 0.18), r + 0.004, 0.014, at=(0, y0 + h * 0.5, 0), seg_major=24, seg_minor=4, metallic=0.3,
            roughness=0.25)
    # lugs around the shell
    for i in range(8):
        a = TAU * i / 8 + 0.2
        x, z = math.cos(a) * (r + 0.015), math.sin(a) * (r + 0.015)
        k.box("drum_lug", gold, 0.05, 0.13, 0.045, at=(x, y0 + h * 0.5 - 0.065, z), rot=("y", -math.degrees(a) + 90), bevel=0.015,
              metallic=0.85, roughness=0.32)
        k.rod("drum_tension", hoop, 0.011, 0.1, at=(x * 1.01, y0 + h - 0.075, z * 1.01), axis="y", seg=5, metallic=0.82, roughness=0.34)
        k.rod("drum_tension", hoop, 0.011, 0.1, at=(x * 1.01, y0 + 0.075, z * 1.01), axis="y", seg=5, metallic=0.82, roughness=0.34)
    # badge on the front
    k.box("drum_badge", gold, 0.13, 0.06, 0.02, at=(0, y0 + h * 0.55, r + 0.002), bevel=0.015, metallic=0.85, roughness=0.32)
    k.sphere("drum_badge_gem", glow if glow_ring else "cream", 0.022, at=(0, y0 + h * 0.55, r + 0.015), subdiv=0,
             emissive=k.col(glow) if glow_ring else None, emissive_strength=2.8 if glow_ring else 0.0, roughness=0.2)
    # three legs
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        px, pz = c * (r + 0.035), s * (r + 0.035)
        k.tube("drum_leg", hoop, [(px, y0 + 0.2, pz), (c * (r + 0.1), y0 * 0.5, s * (r + 0.1)), (c * (r + 0.16), 0.012, s * (r + 0.16))],
               r=0.018, seg=6, smooth=2, metallic=0.82, roughness=0.34)
        k.box("drum_leg_mount", gold, 0.06, 0.075, 0.07, at=(px * 0.97, y0 + 0.19, pz * 0.97), rot=("y", -a + 90), bevel=0.018, metallic=0.85,
              roughness=0.32)
        k.sphere("drum_foot", "dark", 0.03, at=(c * (r + 0.16), 0.03, s * (r + 0.16)), subdiv=0, roughness=0.85)
    # drumsticks resting on the head
    for i, (x, z, ry) in enumerate(((-0.07, 0.0, 24), (0.06, 0.03, 14))):
        k.rod("drum_stick", wood, 0.014, 0.42, at=(x, y0 + h + 0.035 + i * 0.028, z), axis="z", rot=("y", ry), seg=6, roughness=0.7)
        k.sphere("drum_stick_tip", wood, 0.022, at=(x + math.sin(math.radians(ry)) * 0.2, y0 + h + 0.035 + i * 0.028, z + math.cos(math.radians(ry)) * 0.2),
                 subdiv=0, scale=(1, 0.8, 1.2), roughness=0.7)
    if glow_ring:
        k.torus("drum_glow_rim", glow, r * 0.97, 0.016, at=(0, y0 + h + 0.008, 0), seg_major=26, seg_minor=4, emissive=k.col(glow),
                emissive_strength=3.0, roughness=0.2)
        add_halo(k, (0, y0 + h + 0.12, 0), radius=0.34, color=glow, alpha=0.16, strength=2.0)
    return k.merge("drum")


def guitar(palette=None, body="red", guard="cream", neck="wood_dark", fret="gold", bridge="steel", tuning="gold", dark="void",
            stand="steel", glow="glow"):
    """Electric guitar on an A-frame stand: offset double-cutaway body, pickguard, pickups, knobs, fretted neck, headstock with tuners (1.15 m)."""
    k = Kit(palette)
    # body outline in XY (headless) — lower bout, waist, horns
    outline = [(-0.2, 0.02), (-0.22, 0.1), (-0.19, 0.2), (-0.12, 0.27), (-0.09, 0.33), (-0.15, 0.42), (-0.14, 0.47), (-0.07, 0.45),
               (-0.025, 0.38), (0.04, 0.39), (0.085, 0.47), (0.15, 0.48), (0.17, 0.42), (0.13, 0.33), (0.17, 0.24), (0.22, 0.15),
               (0.23, 0.08), (0.19, 0.02), (0.1, 0.0), (-0.1, 0.0)]
    yb = 0.14
    k.prism("guitar_body", body, outline, 0.075, at=(0, yb, 0), bevel=0.035, roughness=0.22, metallic=0.15)
    # pickguard
    pg = [(0.02, 0.05), (0.2, 0.09), (0.2, 0.22), (0.11, 0.36), (0.05, 0.4), (0.02, 0.3), (-0.04, 0.2), (-0.03, 0.1)]
    k.prism("guitar_guard", guard, pg, 0.02, at=(0, yb, 0.042), bevel=0.008, roughness=0.4)
    # pickups (two humbuckers) + bridge + tailpiece
    for y in (0.2, 0.31):
        k.box("guitar_pickup_ring", dark, 0.17, 0.075, 0.03, at=(0.01, yb + y - 0.037, 0.052), bevel=0.018, roughness=0.5)
        k.box("guitar_pickup", bridge, 0.13, 0.05, 0.025, at=(0.01, yb + y - 0.025, 0.068), bevel=0.012, metallic=0.75, roughness=0.36)
        for i in range(6):
            k.box("guitar_pole", dark, 0.012, 0.012, 0.01, at=(-0.04 + i * 0.021, yb + y, 0.082), roughness=0.6)
    k.box("guitar_bridge", bridge, 0.13, 0.04, 0.035, at=(0.02, yb + 0.05, 0.06), bevel=0.012, metallic=0.8, roughness=0.34)
    k.box("guitar_tail", bridge, 0.14, 0.03, 0.03, at=(0.02, yb + 0.012, 0.058), bevel=0.012, metallic=0.8, roughness=0.34)
    # knobs + switch
    for i, (x, y) in enumerate(((0.15, 0.09), (0.1, 0.06), (0.18, 0.15))):
        _knob(k, tuning, "gold", x, yb + y, 0.05, r=0.028, h=0.035, axis="z", seg=8, metallic=0.85, roughness=0.32)
    k.rod("guitar_switch", bridge, 0.008, 0.05, at=(0.1, yb + 0.3, 0.07), axis="z", rot=("x", 0), seg=5, metallic=0.8, roughness=0.35)
    k.sphere("guitar_switch_tip", guard, 0.022, at=(0.1, yb + 0.32, 0.1), subdiv=0, roughness=0.4)
    # neck: from the neck pocket up along Y, leaning back slightly
    lean = 5.0
    n_len = 0.56
    ny0 = yb + 0.36
    ncy, ncz = ny0 + n_len * 0.5 * math.cos(math.radians(lean)), -n_len * 0.5 * math.sin(math.radians(lean)) + 0.02
    k.box("guitar_neck", neck, 0.075, n_len, 0.055, at=(0, ncy, ncz), rot=("x", -lean), center=True, bevel=0.015, roughness=0.55)
    k.box("guitar_fretboard", dark, 0.064, n_len * 0.98, 0.02, at=(0, ncy, ncz + 0.033), rot=("x", -lean), center=True, bevel=0.006,
          roughness=0.6)
    for i in range(12):
        t = (i + 0.6) / 13
        fy = ny0 + n_len * t * math.cos(math.radians(lean))
        fz = 0.02 - n_len * t * math.sin(math.radians(lean)) + 0.046
        k.box("guitar_fret", fret, 0.062, 0.01, 0.012, at=(0, fy, fz), rot=("x", -lean), center=True, metallic=0.85, roughness=0.3)
    # headstock
    hy = ny0 + n_len * math.cos(math.radians(lean))
    hz = 0.02 - n_len * math.sin(math.radians(lean)) + 0.02
    k.box("guitar_head", body, 0.1, 0.19, 0.035, at=(0, hy - 0.02, hz), rot=[("x", -lean), ("y", 0)], center=True, bevel=0.02,
          roughness=0.25, metallic=0.15)
    for sx in (-1, 1):
        for i in range(3):
            ty = hy + 0.02 + i * 0.05
            k.rod("guitar_tuner_post", tuning, 0.012, 0.04, at=(sx * 0.035, ty, hz - 0.015), axis="z", seg=5, metallic=0.85, roughness=0.32)
            k.rod("guitar_tuner_key", tuning, 0.014, 0.05, at=(sx * 0.075, ty, hz - 0.035), axis="z", seg=6, rot=("y", 0), metallic=0.85,
                  roughness=0.32)
            k.sphere("guitar_tuner_btn", "cream", 0.022, at=(sx * 0.105, ty, hz - 0.04), subdiv=0, scale=(0.6, 1.2, 1.0), roughness=0.4)
    # strings (6 thin rods from bridge to headstock)
    for i in range(6):
        sx = -0.042 + i * 0.017
        p0 = (sx * 0.7 + 0.02, yb + 0.075, 0.08)
        p1 = (sx, ny0 + 0.02, 0.068)
        p2 = (sx, hy, hz + 0.0)
        k.tube("guitar_string", tuning, [p0, p1, p2], r=0.0028, seg=4, roughness=0.3, metallic=0.85)
    # strap buttons + cable jack
    k.sphere("guitar_strap_btn", tuning, 0.024, at=(0.235, yb + 0.2, 0), subdiv=0, metallic=0.85, roughness=0.32)
    k.sphere("guitar_strap_btn", tuning, 0.024, at=(0, yb + 0.48, -0.04), subdiv=0, metallic=0.85, roughness=0.32)
    # A-frame stand
    for sx in (-1, 1):
        k.tube("guitar_stand_leg", stand, [(sx * 0.25, 0.02, 0.24), (sx * 0.13, 0.12, -0.02), (sx * 0.1, 0.5, -0.14)], r=0.02, seg=6, smooth=2,
               metallic=0.72, roughness=0.4)
        k.sphere("guitar_stand_foot", "dark", 0.035, at=(sx * 0.25, 0.035, 0.24), subdiv=0, roughness=0.85)
        k.box("guitar_stand_arm", stand, 0.04, 0.04, 0.14, at=(sx * 0.11, 0.3, 0.02), rot=("x", 12), bevel=0.012, metallic=0.72,
              roughness=0.4)
    k.rod("guitar_stand_bar", stand, 0.02, 0.24, at=(0, 0.31, 0.075), axis="x", seg=6, metallic=0.72, roughness=0.4)
    k.tube("guitar_stand_back", stand, [(-0.1, 0.02, -0.2), (0, 0.7, -0.24), (0.1, 0.02, -0.2)], r=0.02, seg=6, smooth=2, metallic=0.72,
           roughness=0.4)
    add_halo(k, (0.0, yb + 0.25, 0.12), radius=0.32, color=glow, alpha=0.08, strength=1.6)
    return k.merge("guitar")


def keyboard(palette=None, body="dark", white="cream", black="void", red="red", glow="neon_cyan", accent="neon_pink",
             stand="steel", gold="gold"):
    """Synthesizer on an X-stand: 14 white keys, black keys, control panel with knobs, wheels, glowing strip and music rest (1.1 m)."""
    k = Kit(palette)
    g1 = k.col(glow)
    W, D = 1.05, 0.34
    dy = 0.72
    k.box("key_body", body, W, 0.09, D, at=(0, dy, 0.02), bevel=0.035, roughness=0.5)
    top = dy + 0.09
    # key bed (front half)
    nkeys = 14
    kw = (W - 0.1) / nkeys
    kz = 0.02 + D / 2 - 0.105
    for i in range(nkeys):
        x = -W / 2 + 0.05 + kw * (i + 0.5)
        k.box("key_white", white, kw * 0.92, 0.03, 0.19, at=(x, top - 0.012, kz), bevel=0.008, roughness=0.4)
    for i in range(nkeys - 1):
        if i % 7 in (0, 1, 3, 4, 5):
            x = -W / 2 + 0.05 + kw * (i + 1)
            k.box("key_black", black, kw * 0.56, 0.035, 0.115, at=(x, top + 0.016, kz - 0.035), bevel=0.01, roughness=0.35)
    # control panel (back half)
    pz = 0.02 - D / 2 + 0.075
    k.box("key_panel", k.shade(k.col(body), 0.1), W - 0.08, 0.02, 0.13, at=(0, top, pz), bevel=0.01, roughness=0.45)
    for i in range(8):
        x = -0.4 + i * 0.075
        _knob(k, stand, gold if i % 3 == 0 else white, x, top + 0.02, pz, r=0.022, h=0.03, axis="y", seg=7, metallic=0.75, roughness=0.38)
    for i in range(4):
        k.box("key_btn", accent if i % 2 else glow, 0.045, 0.02, 0.035, at=(0.24 + i * 0.062, top + 0.02, pz), bevel=0.008,
              emissive=k.col(accent if i % 2 else glow), emissive_strength=2.8, roughness=0.25)
    k.box("key_screen", glow, 0.19, 0.018, 0.06, at=(-0.36, top + 0.02, pz - 0.005), bevel=0.006, emissive=g1, emissive_strength=3.0,
          roughness=0.15)
    # pitch / mod wheels on the left cheek
    for i in range(2):
        k.rod("key_wheel", red if i == 0 else black, 0.03, 0.022, at=(-W / 2 + 0.02, top - 0.03, 0.02 + 0.03 + i * 0.06), axis="x", seg=10,
              roughness=0.5)
    # glowing strip under the front lip
    k.box("key_glow_strip", glow, W - 0.12, 0.018, 0.02, at=(0, dy + 0.03, 0.02 + D / 2 + 0.002), emissive=g1, emissive_strength=3.0,
          roughness=0.2)
    # music rest
    k.box("key_rest", k.shade(k.col(body), 0.06), 0.62, 0.24, 0.025, at=(0, top - 0.01, 0.02 - D / 2 + 0.02), rot=("x", -16), bevel=0.012,
          roughness=0.5)
    k.box("key_rest_lip", stand, 0.62, 0.03, 0.04, at=(0, top - 0.01, 0.02 - D / 2 - 0.01), bevel=0.012, metallic=0.7, roughness=0.4)
    # X-stand
    for sx in (-1, 1):
        k.tube("key_stand_leg", stand, [(sx * 0.42, 0.02, 0.26), (0, dy - 0.05, 0.0), (-sx * 0.42, 0.02, -0.26)], r=0.022, seg=6, smooth=2,
               metallic=0.72, roughness=0.4)
        k.tube("key_stand_leg", stand, [(sx * 0.42, 0.02, -0.26), (0, dy - 0.05, 0.0), (-sx * 0.42, 0.02, 0.26)], r=0.022, seg=6, smooth=2,
               metallic=0.72, roughness=0.4)
        k.sphere("key_stand_foot", "dark", 0.04, at=(sx * 0.42, 0.04, 0.26), subdiv=0, roughness=0.85)
        k.sphere("key_stand_foot", "dark", 0.04, at=(sx * 0.42, 0.04, -0.26), subdiv=0, roughness=0.85)
    k.rod("key_stand_hinge", gold, 0.035, 0.14, at=(0, dy - 0.06, 0), axis="x", seg=8, metallic=0.8, roughness=0.36)
    add_halo(k, (0, dy + 0.1, 0.16), radius=0.4, color=glow, alpha=0.12, strength=1.9)
    return k.merge("keyboard")


# ------------------------------------------------------------- decor / pickups ----

def vinyl_disc(palette=None, sleeve="purple", vinyl="void", label="red", shine="neon_cyan", gold="gold", accent="neon_pink"):
    """Vinyl record half out of its sleeve on a small display easel: sleeve art, grooved disc with label and coloured shine (0.52 m)."""
    k = Kit(palette)
    # easel
    k.box("vinyl_base", "dark", 0.6, 0.05, 0.34, at=(0, 0, 0), bevel=0.02, roughness=0.55)
    k.box("vinyl_back", "dark", 0.54, 0.52, 0.04, at=(0, 0.05, -0.14), bevel=0.02, roughness=0.55)
    # sleeve: front plane with border & art
    k.prism("vinyl_sleeve", sleeve, rounded_rect_outline(0.44, 0.44, 0.03, 3), 0.025, at=(-0.04, 0.31, -0.1), bevel=0.01, roughness=0.5)
    k.cyl("vinyl_art_sun", accent, 0.09, 0.02, at=(-0.04, 0.34, -0.085), rot=("x", 90), seg=18, roughness=0.3, emissive=k.col(accent),
          emissive_strength=1.6)
    for i in range(4):
        k.box("vinyl_art_stripe", gold, 0.36 - i * 0.06, 0.022, 0.02, at=(-0.04, 0.16 + i * 0.035, -0.085), roughness=0.35, metallic=0.5,
              emissive=k.col(gold), emissive_strength=0.6)
    k.box("vinyl_art_frame", shine, 0.44, 0.035, 0.03, at=(-0.04, 0.105, -0.085), bevel=0.008, emissive=k.col(shine),
          emissive_strength=2.4, roughness=0.25)
    # disc: centred at (0.12, 0.31, -0.06), rotated x 90 to face +Z
    dx, dy, dz = 0.13, 0.31, -0.065
    k.rod("vinyl_disc", vinyl, 0.205, 0.022, at=(dx, dy, dz), axis="z", seg=28, roughness=0.3)
    for rr, kk in ((0.195, 0.06), (0.17, 0.1), (0.145, 0.07), (0.12, 0.11), (0.095, 0.08)):
        k.torus("vinyl_groove", k.shade(k.col(vinyl), kk), rr, 0.005, at=(dx, dy, dz + 0.013), rot=("x", 90), seg_major=28, seg_minor=4,
                roughness=0.3)
    k.cyl("vinyl_label", label, 0.065, 0.012, at=(dx, dy, dz + 0.014), rot=("x", 90), seg=20, roughness=0.45, emissive=k.col(label),
          emissive_strength=0.9)
    k.sphere("vinyl_spindle", gold, 0.016, at=(dx, dy, dz + 0.024), subdiv=0, metallic=0.85, roughness=0.3)
    k.torus("vinyl_shine", shine, 0.205, 0.011, at=(dx, dy, dz), rot=("x", 90), seg_major=30, seg_minor=4, emissive=k.col(shine),
            emissive_strength=2.8, roughness=0.2)
    add_halo(k, (dx, dy, dz + 0.08), radius=0.28, color=shine, alpha=0.18, strength=2.0)
    return k.merge("vinyl_disc")


def jukebox(palette=None, wood="wood_dark", body="red", gold="gold", glow="neon_pink", accent="neon_cyan", glass="glass",
            dark="void", metal="steel", cream="cream"):
    """Retro arch-top jukebox: glowing tube bands, record window with disc, speaker grille, button row, chrome trim and legs (1.72 m)."""
    k = Kit(palette)
    g1, g2 = k.col(glow), k.col(accent)
    W = 0.9
    # base cabinet with legs
    for sx in (-1, 1):
        k.box("juke_leg", wood, 0.14, 0.16, 0.5, at=(sx * 0.34, 0, 0), bevel=0.03, roughness=0.6)
        k.box("juke_leg_trim", gold, 0.16, 0.04, 0.52, at=(sx * 0.34, 0.03, 0), bevel=0.015, metallic=0.85, roughness=0.32)
    k.box("juke_low", body, W, 0.62, 0.56, at=(0, 0.16, 0), bevel=0.06, roughness=0.25, metallic=0.15)
    k.box("juke_low_trim", gold, W + 0.02, 0.055, 0.58, at=(0, 0.74, 0), bevel=0.02, metallic=0.85, roughness=0.3)
    # speaker grille: 5 gold bars with dark cloth behind
    k.box("juke_grille", "void", 0.62, 0.34, 0.04, at=(0, 0.3, 0.265), bevel=0.05, roughness=0.85)
    for i in range(5):
        k.box("juke_grille_bar", gold, 0.64, 0.035, 0.05, at=(0, 0.34 + i * 0.065, 0.27), bevel=0.015, metallic=0.85, roughness=0.32)
    for sx in (-1, 1):
        k.rod("juke_grille_side", gold, 0.03, 0.38, at=(sx * 0.31, 0.47, 0.27), axis="y", seg=8, metallic=0.85, roughness=0.32)
    # arch top built from a prism in XY (arch outline), depth 0.56
    arch = [(-0.45, 0.0), (0.45, 0.0), (0.45, 0.42), (0.4, 0.6), (0.28, 0.76), (0.12, 0.86), (0.0, 0.885), (-0.12, 0.86),
            (-0.28, 0.76), (-0.4, 0.6), (-0.45, 0.42)]
    k.prism("juke_top", body, arch, 0.56, at=(0, 0.79, 0), bevel=0.05, roughness=0.25, metallic=0.15)
    k.prism("juke_top_trim", gold, [(x * 1.035, y * 1.03) for x, y in arch], 0.5, at=(0, 0.8, 0.03), bevel=0.03, metallic=0.85,
            roughness=0.3)
    k.prism("juke_top_face", k.shade(k.col(body), 0.08), [(x * 0.93, y * 0.94) for x, y in arch], 0.6, at=(0, 0.79, 0.0), bevel=0.035,
            roughness=0.25, metallic=0.15)
    # glowing arch tubes (nested arcs of glowing torus quarters? use boxes along the arch + circles)
    for i in range(9):
        a = math.radians(18 + i * 18)
        col = g1 if i % 2 == 0 else g2
        x, y = math.cos(a) * 0.36, 0.8 + 0.42 + math.sin(a) * 0.36
        k.sphere("juke_tube_dot", glow if i % 2 == 0 else accent, 0.036, at=(x, y, 0.305), subdiv=0, scale=(1.0, 1.0, 0.5),
                 emissive=k.col(glow if i % 2 == 0 else accent), emissive_strength=3.2, roughness=0.2)
        x2, y2 = math.cos(a) * 0.3, 0.8 + 0.42 + math.sin(a) * 0.3
        k.sphere("juke_tube_dot", glow if i % 2 else accent, 0.026, at=(x2, y2, 0.31), subdiv=0, scale=(1.0, 1.0, 0.5),
                 emissive=k.col(glow if i % 2 else accent), emissive_strength=3.4, roughness=0.2)
    # record window in the middle of the arch
    wy = 1.12
    k.box("juke_window", glass, 0.62, 0.34, 0.05, at=(0, wy - 0.17, 0.285), bevel=0.04, roughness=0.08, alpha=0.6,
          emissive=k.col(glass), emissive_strength=0.3)
    k.rod("juke_record", "void", 0.135, 0.02, at=(0, wy, 0.275), axis="z", seg=22, roughness=0.32)
    for rr, kk in ((0.125, 0.07), (0.1, 0.1), (0.075, 0.08)):
        k.torus("juke_record_groove", k.shade(k.col("void"), kk), rr, 0.005, at=(0, wy, 0.288), rot=("x", 90), seg_major=22, seg_minor=4,
                roughness=0.32)
    k.cyl("juke_record_label", accent, 0.045, 0.012, at=(0, wy, 0.29), rot=("x", 90), seg=16, roughness=0.4, emissive=g2, emissive_strength=2.2)
    k.torus("juke_window_ring", gold, 0.16, 0.024, at=(0, wy, 0.31), rot=("x", 90), seg_major=20, seg_minor=5, metallic=0.85, roughness=0.3)
    for i in range(6):
        k.box("juke_window_bar", gold, 0.64, 0.025, 0.03, at=(0, wy - 0.15 + i * 0.06, 0.315), bevel=0.008, metallic=0.8, roughness=0.34)
    # button row under the window
    for i in range(7):
        k.box("juke_button", (accent, glow, gold)[i % 3], 0.055, 0.03, 0.03, at=(-0.27 + i * 0.09, 0.84, 0.292), bevel=0.012,
              metallic=0.5, roughness=0.3, emissive=k.col((accent, glow, gold)[i % 3]), emissive_strength=2.4 if i % 3 != 2 else 0.8)
    k.box("juke_button_shelf", gold, 0.7, 0.04, 0.06, at=(0, 0.8, 0.29), bevel=0.015, metallic=0.85, roughness=0.32)
    # crest ornament
    k.sphere("juke_crest", gold, 0.07, at=(0, 1.72, 0.25), subdiv=1, scale=(1.3, 0.8, 0.5), metallic=0.85, roughness=0.3)
    k.sphere("juke_crest_gem", accent, 0.035, at=(0, 1.72, 0.3), subdiv=0, emissive=g2, emissive_strength=3.2, roughness=0.15)
    add_halo(k, (0, 1.24, 0.4), radius=0.55, color=glow, alpha=0.2, strength=2.2)
    return k.merge("jukebox")


def neon_note(palette=None, color="neon_pink", glow=None, accent="neon_cyan", dark="dark", metal="steel", size=1.0,
              variant="single"):
    """Glowing neon music note on a slim stand: single quaver or beamed pair, each with halo (about 1.0 m tall)."""
    k = Kit(palette)
    s = size
    c = k.col(color)
    acc = k.col(accent)
    # stand
    k.lathe("note_base", dark, [(0, 0), (0.17 * s, 0), (0.16 * s, 0.03 * s), (0.05 * s, 0.06 * s), (0, 0.06 * s)], seg=14, roughness=0.5,
            metallic=0.5)
    k.rod("note_pole", metal, 0.022 * s, 0.34 * s, at=(0, 0.23 * s, 0), axis="y", seg=8, metallic=0.78, roughness=0.38)
    k.torus("note_base_ring", color, 0.16 * s, 0.014 * s, at=(0, 0.04 * s, 0), seg_major=18, seg_minor=4, emissive=c, emissive_strength=2.8,
            roughness=0.2)

    def note_head(x, y, z):
        k.sphere("note_head", color, 0.085 * s, at=(x, y, z), subdiv=1, scale=(1.25, 0.92, 0.42), rot=("z", -22), roughness=0.2,
                 emissive=c, emissive_strength=3.2)
        k.sphere("note_head_core", "cream", 0.04 * s, at=(x - 0.025 * s, y + 0.005 * s, z + 0.03 * s), subdiv=0, scale=(1.2, 0.85, 0.4),
                 rot=("z", -22), emissive=c, emissive_strength=3.8, roughness=0.1)

    def stem(x, y):
        k.rod("note_stem", color, 0.026 * s, 0.56 * s, at=(x, y + 0.28 * s, 0), axis="y", seg=8, emissive=c, emissive_strength=3.0,
              roughness=0.2)

    if variant == "beamed":
        y0 = 0.42 * s
        note_head(-0.16 * s, y0, 0.0)
        note_head(0.18 * s, y0 + 0.05 * s, 0.0)
        stem(-0.085 * s, y0 + 0.03 * s)
        stem(0.255 * s, y0 + 0.08 * s)
        k.box("note_beam", color, 0.42 * s, 0.085 * s, 0.055 * s, at=(0.08 * s, y0 + 0.6 * s, 0), rot=("z", 5), bevel=0.02 * s,
              emissive=c, emissive_strength=3.2, roughness=0.2)
        k.box("note_beam2", accent, 0.4 * s, 0.05 * s, 0.05 * s, at=(0.075 * s, y0 + 0.5 * s, 0), rot=("z", 5), bevel=0.015 * s,
              emissive=acc, emissive_strength=3.0, roughness=0.2)
        add_halo(k, (0.0, y0 + 0.32 * s, 0.08), radius=0.34 * s, color=color, alpha=0.22, strength=2.3)
    else:
        y0 = 0.46 * s
        note_head(0.0, y0, 0.0)
        stem(0.078 * s, y0 + 0.03 * s)
        # flag: curved tube from the stem top
        k.tube("note_flag", color, [(0.078 * s, y0 + 0.59 * s, 0), (0.17 * s, y0 + 0.52 * s, 0), (0.2 * s, y0 + 0.42 * s, 0),
                                    (0.15 * s, y0 + 0.34 * s, 0)], r=0.028 * s, seg=7, smooth=4, emissive=c, emissive_strength=3.0,
               roughness=0.2)
        k.tube("note_flag_glint", accent, [(0.1 * s, y0 + 0.57 * s, 0.03 * s), (0.17 * s, y0 + 0.5 * s, 0.03 * s),
                                           (0.185 * s, y0 + 0.43 * s, 0.03 * s)], r=0.012 * s, seg=5, smooth=3, emissive=acc,
               emissive_strength=3.2, roughness=0.2)
        add_halo(k, (0.06 * s, y0 + 0.3 * s, 0.08), radius=0.3 * s, color=color, alpha=0.22, strength=2.3)
    return k.merge("neon_note")


def balloon_cluster(palette=None, colors=("balloon_red", "balloon_blue", "balloon_yellow"), string="rope", weight="gold",
                    count=7, height=1.55):
    """Bunch of party balloons tied to a golden weight: glossy oval balloons, knots, curling strings and tiny highlights (1.95 m)."""
    k = Kit(palette)
    k.box("balloon_weight", weight, 0.24, 0.12, 0.24, at=(0, 0, 0), bevel=0.035, metallic=0.85, roughness=0.32)
    k.box("balloon_weight_top", "red", 0.14, 0.05, 0.14, at=(0, 0.12, 0), bevel=0.02, roughness=0.4)
    k.torus("balloon_weight_ring", weight, 0.055, 0.016, at=(0, 0.2, 0), rot=("x", 90), seg_major=10, seg_minor=4, metallic=0.85,
            roughness=0.32)
    # deterministic layout: one tall centre balloon, then rings at decreasing heights
    slots = [(0.0, 0.0, 1.78, 0.123), (0.22, 0.06, 1.56, 0.115), (-0.22, 0.08, 1.58, 0.115), (0.1, -0.22, 1.5, 0.11),
             (-0.1, 0.24, 1.46, 0.108), (0.26, 0.26, 1.33, 0.1), (-0.25, -0.2, 1.34, 0.1), (0.02, 0.02, 1.3, 0.095)]
    fallback = ("red", "teal", "yellow", "pink", "purple", "green", "orange")
    for i, (x, z, y, r) in enumerate(slots[:max(1, min(count, len(slots)))]):
        col = colors[i % len(colors)]
        try:
            c = k.col(col)
        except KeyError:
            col = fallback[i % len(fallback)]
            c = k.col(col)
        # strings: from the knot down to the weight ring with a slight sideways sway
        kx, kz = x * 0.86, z * 0.86
        ky = y - r * 1.18
        mx, mz = (kx * 0.45 + 0.045 * math.sin(i * 1.7)), (kz * 0.45 + 0.045 * math.cos(i * 1.3))
        k.tube("balloon_string", string, [(0.0, 0.2, 0.0), (mx * 0.7, 0.2 + (ky - 0.2) * 0.5, mz * 0.7), (kx * 0.95, 0.2 + (ky - 0.2) * 0.82, kz * 0.95),
                                          (kx, ky, kz)], r=0.007, seg=4, smooth=3, roughness=0.85)
        k.cone("balloon_knot", k.shade(c, -0.12), r * 0.3, r * 0.34, at=(kx, ky - r * 0.02, kz), seg=6, roughness=0.36)
        k.sphere("balloon", col, r, at=(x, y + r * 0.16, z), subdiv=1, scale=(0.94, 1.16, 0.94), roughness=0.14, metallic=0.05,
                 emissive=c, emissive_strength=0.22)
        # glossy highlight + lighter belly
        k.sphere("balloon_shine", "cream", r * 0.26, at=(x - r * 0.34, y + r * 0.72, z + r * 0.62), subdiv=0, scale=(0.7, 1.25, 0.55),
                 rot=("z", 24), roughness=0.1, emissive=k.col("cream"), emissive_strength=0.5)
        k.sphere("balloon_belly", k.shade(c, 0.24), r * 0.5, at=(x + r * 0.1, y - r * 0.18, z + r * 0.35), subdiv=0, scale=(1.0, 1.25, 0.55),
                 roughness=0.16, emissive=c, emissive_strength=0.35)
    try:
        hcol = k.col(colors[0])
    except KeyError:
        hcol = k.col(fallback[0])
    add_halo(k, (0, 1.5, 0.1), radius=0.6, color=hcol, alpha=0.12, strength=1.8)
    return k.merge("balloon_cluster")


def gift_box(palette=None, box="red", ribbon="gold", lid="purple", accent="neon_cyan", tag="cream", gold="gold", bow=True,
             size=0.52):
    """Wrapped present: cube box, lifted lid, crossing ribbon bands, big two-loop bow, gift tag and sparkles (0.52 m, 0.74 m with bow)."""
    k = Kit(palette)
    s = size
    h = s * 0.82
    k.box("gift_body", box, s, h, s, at=(0, 0, 0), bevel=s * 0.045, roughness=0.5)
    # ribbon bands around the body
    for a in (0, 90):
        k.box("gift_ribbon", ribbon, s * 0.2, h + 0.004, s + 0.012, at=(0, -0.002, 0), rot=("y", a), roughness=0.35, metallic=0.35,
              bevel=s * 0.01)
    # lid overhanging
    k.box("gift_lid", lid, s * 1.08, s * 0.17, s * 1.08, at=(0, h - 0.005, 0), bevel=s * 0.04, roughness=0.45)
    ly = h + s * 0.165
    for a in (0, 90):
        k.box("gift_ribbon_lid", ribbon, s * 0.2, 0.014, s * 1.1, at=(0, ly - 0.006, 0), rot=("y", a), roughness=0.35, metallic=0.35,
              bevel=s * 0.008)
    if bow:
        by = ly + 0.03
        for sx in (-1, 1):
            k.torus("gift_bow_loop", ribbon, s * 0.17, s * 0.048, at=(sx * s * 0.17, by + s * 0.05, 0), rot=[("x", 78), ("z", sx * 28)],
                    seg_major=16, seg_minor=6, roughness=0.32, metallic=0.4, scale=(1.0, 0.82, 1.0))
            k.tube("gift_bow_tail", ribbon, [(sx * 0.02, by, 0.02), (sx * s * 0.13, by - s * 0.02, s * 0.12),
                                             (sx * s * 0.2, by - s * 0.01, s * 0.2)], r=s * 0.032, seg=6, smooth=3, roughness=0.35,
                   metallic=0.4)
        k.sphere("gift_bow_knot", ribbon, s * 0.075, at=(0, by + 0.01, 0), subdiv=1, scale=(1.1, 0.85, 1.0), roughness=0.35, metallic=0.4)
    # tag hanging on the front
    k.box("gift_tag", tag, s * 0.2, s * 0.13, 0.02, at=(s * 0.3, h * 0.5, s / 2 + 0.012), rot=("z", -14), bevel=s * 0.02, roughness=0.8)
    k.sphere("gift_tag_hole", "dark", 0.018, at=(s * 0.3 - s * 0.07, h * 0.5 + s * 0.035, s / 2 + 0.024), subdiv=0)
    k.tube("gift_tag_string", ribbon, [(s * 0.3 - s * 0.07, h * 0.5 + s * 0.035, s / 2 + 0.024), (s * 0.28, h * 0.62, s / 2 + 0.02),
                                       (s * 0.22, h - 0.02, s / 2 - 0.02)], r=0.007, seg=4, smooth=2, roughness=0.8)
    # sparkles
    for i, (x, y, z, r) in enumerate(((s * 0.42, h + s * 0.3, s * 0.38, 0.035), (-s * 0.46, h * 0.85, s * 0.3, 0.028),
                                      (s * 0.1, h + s * 0.46, -s * 0.3, 0.026), (-s * 0.3, s * 0.16, s * 0.42, 0.03))):
        k.sphere("gift_sparkle", accent, r, at=(x, y, z), subdiv=0, emissive=k.col(accent), emissive_strength=3.2, roughness=0.1)
    add_halo(k, (0, ly + 0.08, 0.05), radius=s * 0.55, color=accent, alpha=0.14, strength=1.9)
    return k.merge("gift_box")


def cake(palette=None, sponge="cream", icing="pink", icing2="purple", cherry="red", plate="gold", candle="neon_cyan",
          glow="glow", cream="cream", accent="neon_pink"):
    """Two-tier celebration cake on a gold stand: scalloped icing, drips, cherries, sprinkles, candles with flames and glow (0.72 m)."""
    k = Kit(palette)
    g = k.col(glow)
    # stand
    k.lathe("cake_plate", plate, [(0, 0), (0.3, 0), (0.33, 0.03), (0.32, 0.06), (0.2, 0.07), (0.07, 0.09), (0.07, 0.15), (0.2, 0.17),
                                  (0, 0.18)], seg=20, metallic=0.82, roughness=0.34)
    y0 = 0.17
    # lower tier
    k.cyl("cake_tier_low", sponge, 0.27, 0.2, at=(0, y0, 0), seg=22, bevel=0.03, roughness=0.88)
    k.cyl("cake_icing_low", icing, 0.278, 0.06, at=(0, y0 + 0.17, 0), seg=22, bevel=0.02, roughness=0.55)
    for i in range(12):
        a = TAU * i / 12
        k.sphere("cake_drip", icing, 0.042, at=(math.cos(a) * 0.262, y0 + 0.165, math.sin(a) * 0.262), subdiv=0,
                 scale=(0.7, 1.5 + 0.5 * (i % 2), 0.7), roughness=0.5)
        k.sphere("cake_scallop", icing, 0.05, at=(math.cos(a + 0.26) * 0.258, y0 + 0.19, math.sin(a + 0.26) * 0.258), subdiv=0,
                 scale=(1.2, 0.6, 1.2), roughness=0.5)
    # upper tier
    y1 = y0 + 0.23
    k.cyl("cake_tier_high", sponge, 0.18, 0.16, at=(0, y1 - 0.01, 0), seg=20, bevel=0.025, roughness=0.88)
    k.cyl("cake_icing_high", icing2, 0.188, 0.05, at=(0, y1 + 0.13, 0), seg=20, bevel=0.02, roughness=0.52)
    for i in range(9):
        a = TAU * i / 9 + 0.2
        k.sphere("cake_drip", icing2, 0.034, at=(math.cos(a) * 0.175, y1 + 0.125, math.sin(a) * 0.175), subdiv=0,
                 scale=(0.7, 1.5 + 0.4 * (i % 2), 0.7), roughness=0.5)
        k.sphere("cake_scallop", icing2, 0.04, at=(math.cos(a + 0.34) * 0.172, y1 + 0.148, math.sin(a + 0.34) * 0.172), subdiv=0,
                 scale=(1.2, 0.6, 1.2), roughness=0.5)
    # cherries around the base of the upper tier + top
    for i in range(6):
        a = TAU * i / 6 + 0.5
        cx, cz = math.cos(a) * 0.225, math.sin(a) * 0.225
        k.sphere("cake_cherry", cherry, 0.035, at=(cx, y0 + 0.225, cz), subdiv=1, roughness=0.15, emissive=k.col(cherry),
                 emissive_strength=0.9)
    for i, (x, z) in enumerate(((0.1, 0.06), (-0.1, 0.07), (0.02, -0.11))):
        k.sphere("cake_cherry", cherry, 0.036, at=(x, y1 + 0.185, z), subdiv=1, roughness=0.15, emissive=k.col(cherry),
                 emissive_strength=0.9)
        k.tube("cake_cherry_stem", "leaf_dark", [(x, y1 + 0.215, z), (x + 0.02, y1 + 0.26, z + 0.01), (x + 0.05, y1 + 0.27, z + 0.03)],
               r=0.006, seg=4, smooth=2, roughness=0.8)
    # sprinkles on the icing
    for i in range(12):
        a = TAU * i / 12 + 0.4
        c = (accent, "neon_cyan", "gold", "cream")[i % 4]
        rr = 0.21 if i % 2 else 0.14
        yy = y0 + 0.232 if i % 2 else y1 + 0.182
        k.box("cake_sprinkle", c, 0.045, 0.016, 0.018, at=(math.cos(a) * rr, yy, math.sin(a) * rr), rot=("y", math.degrees(a) + 20),
              bevel=0.005, roughness=0.4, emissive=k.col(c), emissive_strength=1.2 if c.startswith("neon") else 0.3)
    # candles
    cy = y1 + 0.18
    for i, (x, z, hh, col) in enumerate(((0.0, 0.0, 0.24, "neon_pink"), (0.08, 0.05, 0.2, candle), (-0.085, 0.04, 0.21, "gold"),
                                         (0.01, -0.09, 0.19, candle))):
        k.cyl("cake_candle", col, 0.022, hh, at=(x, cy, z), seg=8, bevel=0.008, roughness=0.45, emissive=k.col(col),
              emissive_strength=1.4)
        for s in range(5):
            k.torus("cake_candle_stripe", "cream", 0.023, 0.006, at=(x, cy + 0.03 + s * hh * 0.19, z), rot=("x", 8 * (s % 2 * 2 - 1)),
                    seg_major=8, seg_minor=4, roughness=0.5)
        k.cyl("cake_wick", "dark", 0.006, 0.03, at=(x, cy + hh - 0.004, z), seg=4, roughness=0.8)
        add_flame(k, (x, cy + hh + 0.012, z), height=0.105, width=0.036, strength=3.2, seg=6)
    add_halo(k, (0, cy + 0.3, 0), radius=0.36, color=glow, alpha=0.2, strength=2.1)
    return k.merge("cake")


def trophy(palette=None, gold="gold", base="wood_dark", plate="gold", gem="neon_cyan", metal="steel", glow="glow"):
    """Championship cup: stepped wooden plinth, metal stem, fluted gold bowl with scroll handles, star emblem and gem (0.78 m)."""
    k = Kit(palette)
    k.box("trophy_plinth", base, 0.44, 0.11, 0.44, at=(0, 0, 0), bevel=0.03, roughness=0.55)
    k.box("trophy_plinth_trim", plate, 0.46, 0.03, 0.46, at=(0, 0.11, 0), bevel=0.012, metallic=0.85, roughness=0.32)
    k.box("trophy_plaque", gold, 0.26, 0.1, 0.02, at=(0, 0.02, 0.222), bevel=0.012, metallic=0.88, roughness=0.3)
    k.box("trophy_plaque_line", k.shade(k.col(gold), -0.25), 0.18, 0.014, 0.01, at=(0, 0.065, 0.234), roughness=0.4)
    k.box("trophy_plaque_line", k.shade(k.col(gold), -0.25), 0.14, 0.014, 0.01, at=(0, 0.04, 0.234), roughness=0.4)
    k.box("trophy_plinth2", metal, 0.3, 0.07, 0.3, at=(0, 0.14, 0), bevel=0.03, metallic=0.8, roughness=0.34)
    k.lathe("trophy_stem", gold, [(0, 0), (0.08, 0), (0.055, 0.035), (0.035, 0.07), (0.035, 0.15), (0.058, 0.18), (0.08, 0.2), (0, 0.2)],
            at=(0, 0.21, 0), seg=14, metallic=0.88, roughness=0.28)
    # bowl: wide chalice profile from y=0.41
    bowl = [(0, 0), (0.075, 0), (0.13, 0.045), (0.19, 0.15), (0.215, 0.28), (0.225, 0.34), (0.205, 0.34), (0.19, 0.27), (0.16, 0.16),
            (0.105, 0.08), (0.05, 0.05), (0, 0.05)]
    k.lathe("trophy_bowl", gold, bowl, at=(0, 0.41, 0), seg=20, metallic=0.9, roughness=0.24)
    k.torus("trophy_rim", k.shade(k.col(gold), 0.1), 0.225, 0.022, at=(0, 0.75, 0), seg_major=22, seg_minor=6, metallic=0.9, roughness=0.24)
    k.torus("trophy_bowl_band", k.shade(k.col(gold), -0.12), 0.17, 0.016, at=(0, 0.56, 0), seg_major=20, seg_minor=5, metallic=0.88,
            roughness=0.3)
    # scroll handles (tube loops in the XY plane on both sides)
    for sx in (-1, 1):
        k.tube("trophy_handle", gold, [(sx * 0.18, 0.69, 0), (sx * 0.3, 0.71, 0), (sx * 0.34, 0.63, 0), (sx * 0.31, 0.54, 0),
                                       (sx * 0.21, 0.5, 0), (sx * 0.16, 0.55, 0)], r=0.022, seg=7, smooth=4, metallic=0.9, roughness=0.26)
    # star emblem + gem
    k.prism("trophy_star", k.shade(k.col(plate), 0.12), [(x * 0.11, y * 0.11) for x, y in _star(5)], 0.025, at=(0, 0.6, 0.188),
            bevel=0.01, metallic=0.9, roughness=0.25)
    k.sphere("trophy_gem", gem, 0.065, at=(0, 0.77, 0), subdiv=1, emissive=k.col(gem), emissive_strength=3.2, roughness=0.12)
    # confetti sparks
    for i, (x, y, z, r) in enumerate(((0.36, 0.82, 0.05, 0.028), (-0.38, 0.78, 0.02, 0.024), (0.24, 0.92, -0.06, 0.022),
                                      (-0.2, 0.9, 0.06, 0.02))):
        k.sphere("trophy_spark", gem if i % 2 else "cream", r, at=(x, y, z), subdiv=0, emissive=k.col(gem) if i % 2 else k.col("cream"),
                 emissive_strength=3.2, roughness=0.1)
    add_halo(k, (0, 0.78, 0.05), radius=0.36, color=gem, alpha=0.18, strength=2.1)
    return k.merge("trophy")


def _star(points=5, inner=0.46):
    return [((1.0 if i % 2 == 0 else inner) * math.cos(math.pi / 2 + i * math.pi / points),
             (1.0 if i % 2 == 0 else inner) * math.sin(math.pi / 2 + i * math.pi / points)) for i in range(points * 2)]


def disco_ball(palette=None, metal="steel", glass="glass", glow="neon_pink", accent="neon_cyan", gold="gold", ceiling=None,
               radius=0.34, chain=0.5):
    """Hanging mirror ball: faceted mirrored sphere with a grid of coloured glint plates, gold cap and chain links (total about 1.5 m)."""
    k = Kit(palette)
    R = radius
    top = R * 2 + chain + 0.12
    k.torus("disco_mount", metal, 0.08, 0.022, at=(0, top, 0), seg_major=12, seg_minor=5, metallic=0.8, roughness=0.36)
    for i in range(max(2, int(chain / 0.11))):
        k.torus("disco_link", metal, 0.05, 0.014, at=(0, top - 0.06 - i * 0.09, 0), rot=[("x", 90), ("y", 90 * (i % 2))], seg_major=10,
                seg_minor=4, metallic=0.8, roughness=0.36)
    cy = chain + R + 0.06
    k.sphere("disco_ball", metal, R, at=(0, cy, 0), subdiv=1, roughness=0.12, metallic=0.92)
    k.cyl("disco_cap", gold, R * 0.34, 0.05, at=(0, cy + R * 0.92, 0), seg=12, bevel=0.015, metallic=0.88, roughness=0.3)
    k.torus("disco_cap_ring", gold, R * 0.36, 0.022, at=(0, cy + R * 0.9, 0), seg_major=14, seg_minor=5, metallic=0.88, roughness=0.3)
    # glint plates around the equator and upper/lower rings
    cols = (glow, accent, "cream", glow, accent, "gold")
    n = 0
    for lat, rr, yy, cnt in ((0.0, R * 0.985, 0.0, 12), (0.42, R * 0.91, R * 0.42, 9), (-0.42, R * 0.91, -R * 0.42, 9),
                             (0.76, R * 0.64, R * 0.76, 6), (-0.76, R * 0.64, -R * 0.76, 6)):
        for i in range(cnt):
            a = TAU * i / cnt + (0.26 if n % 2 else 0.0) + 0.2 * (rr < R * 0.95)
            c = cols[n % len(cols)]
            k.box("disco_tile", c, R * 0.24, R * 0.24, 0.03, at=(math.cos(a) * rr, cy + yy, math.sin(a) * rr),
                  rot=[("x", 90 * lat * 0.9), ("y", -math.degrees(a))], bevel=0.012, roughness=0.1, metallic=0.55,
                  emissive=k.col(c), emissive_strength=2.6)
            n += 1
    add_halo(k, (0, cy, 0), radius=R * 1.5, color=glow, alpha=0.2, strength=2.2)
    add_halo(k, (0, cy, 0), radius=R * 1.9, color=accent, alpha=0.1, strength=1.8)
    return k.merge("disco_ball")


PROPS_RHYTHM = {
    "speaker_stack": speaker_stack, "boombox": boombox, "dj_turntable": dj_turntable, "spotlight": spotlight,
    "stage_truss": stage_truss, "microphone": microphone, "drum": drum, "guitar": guitar, "keyboard": keyboard,
    "vinyl_disc": vinyl_disc, "jukebox": jukebox, "neon_note": neon_note, "balloon_cluster": balloon_cluster,
    "gift_box": gift_box, "cake": cake, "trophy": trophy, "disco_ball": disco_ball,
}
