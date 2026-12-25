"""FPS / arena-shooter props: original generic hardware, weapons and modular sci-fi kit.

Weapons are original generic designs built for this skill (no real-world brands or
existing game designs). Barrels point along +Z; pickups are pivoted at the base.
"""
import math

from .props import Kit, add_halo


# ---------------------------------------------------------------- weapons ----

def fps_rifle(palette=None, body="gunmetal", accent="steel", grip="dark", glow="glow", variant="assault"):
    """Original generic energy-carbine: receiver, rail, barrel, magazine, stock (~0.95 m long)."""
    k = Kit(palette)
    k.box("rifle_receiver", body, 0.09, 0.14, 0.44, at=(0, 0.6, 0.0), bevel=0.022, roughness=0.45, metallic=0.6)
    k.box("rifle_rail", accent, 0.05, 0.035, 0.36, at=(0, 0.74, 0.0), bevel=0.01, roughness=0.35, metallic=0.8)
    for z in (-0.1, 0.0, 0.1):
        k.box("rifle_rail_slot", grip, 0.056, 0.012, 0.03, at=(0, 0.772, z), roughness=0.6)
    # sight + glowing dot
    k.box("rifle_sight", body, 0.045, 0.06, 0.075, at=(0, 0.775, 0.02), bevel=0.01, roughness=0.45)
    k.box("rifle_sight_glass", glow, 0.03, 0.04, 0.012, at=(0, 0.79, 0.062), emissive=k.col(glow), emissive_strength=3.0)
    # handguard + vents
    k.box("rifle_handguard", accent, 0.078, 0.09, 0.26, at=(0, 0.625, 0.35), bevel=0.022, roughness=0.4, metallic=0.7)
    for sx in (-1, 1):
        for z in (0.29, 0.35, 0.41):
            k.box("rifle_vent", grip, 0.012, 0.026, 0.045, at=(sx * 0.038, 0.66, z), roughness=0.6)
    # barrel + muzzle
    k.rod("rifle_barrel", accent, 0.024, 0.28, at=(0, 0.655, 0.40), axis="z", seg=10, roughness=0.3, metallic=0.9)
    k.rod("rifle_muzzle", body, 0.04, 0.085, at=(0, 0.655, 0.545), axis="z", seg=10, bevel=0.012, roughness=0.4, metallic=0.7)
    k.rod("rifle_muzzle_glow", glow, 0.022, 0.02, at=(0, 0.655, 0.59), axis="z", seg=8, emissive=k.col(glow), emissive_strength=3.0)
    # stock
    k.box("rifle_stock", body, 0.07, 0.13, 0.26, at=(0, 0.56, -0.34), bevel=0.022, roughness=0.5, metallic=0.5)
    k.box("rifle_butt", grip, 0.085, 0.17, 0.045, at=(0, 0.53, -0.49), bevel=0.02, roughness=0.85)
    k.box("rifle_cheek", accent, 0.06, 0.035, 0.16, at=(0, 0.69, -0.34), bevel=0.012, roughness=0.45, metallic=0.6)
    # grip, trigger guard, foregrip
    k.box("rifle_grip", grip, 0.055, 0.16, 0.07, at=(0, 0.46, -0.1), rot=("x", -16), bevel=0.018, roughness=0.85)
    k.box("rifle_trigger_guard", body, 0.03, 0.018, 0.11, at=(0, 0.582, 0.0), roughness=0.5, metallic=0.6)
    k.box("rifle_trigger", accent, 0.014, 0.03, 0.014, at=(0, 0.588, 0.015), roughness=0.4, metallic=0.8)
    k.cyl("rifle_foregrip", grip, 0.023, 0.13, at=(0, 0.5, 0.37), seg=8, bevel=0.012, roughness=0.85)
    # magazine with energy window
    k.box("rifle_mag", body, 0.06, 0.2, 0.1, at=(0, 0.41, 0.07), rot=("x", 9), bevel=0.018, roughness=0.5, metallic=0.5)
    k.box("rifle_mag_core", glow, 0.064, 0.045, 0.06, at=(0, 0.5, 0.085), rot=("x", 9), emissive=k.col(glow), emissive_strength=2.6)
    # side glow strip
    for sx in (-1, 1):
        k.box("rifle_strip", glow, 0.012, 0.022, 0.16, at=(sx * 0.046, 0.69, -0.02), emissive=k.col(glow), emissive_strength=2.4)
    return k.merge("fps_rifle").to_floor()


def fps_pistol(palette=None, body="gunmetal", accent="steel", grip="dark", glow="glow"):
    """Original generic sidearm: slide, barrel, angled grip and glowing sight (0.28 m)."""
    k = Kit(palette)
    k.box("pistol_slide", body, 0.05, 0.07, 0.27, at=(0, 0.15, 0.05), bevel=0.016, roughness=0.4, metallic=0.7)
    k.box("pistol_frame", accent, 0.044, 0.045, 0.21, at=(0, 0.105, 0.02), bevel=0.012, roughness=0.45, metallic=0.6)
    k.rod("pistol_barrel", accent, 0.016, 0.07, at=(0, 0.185, 0.195), axis="z", seg=8, roughness=0.3, metallic=0.9)
    k.rod("pistol_muzzle_glow", glow, 0.012, 0.016, at=(0, 0.185, 0.231), axis="z", seg=8, emissive=k.col(glow), emissive_strength=3.0)
    k.box("pistol_grip", grip, 0.054, 0.17, 0.075, at=(0, -0.02, -0.06), rot=("x", -18), bevel=0.02, roughness=0.85)
    k.box("pistol_trigger_guard", body, 0.03, 0.018, 0.085, at=(0, 0.087, 0.025), roughness=0.5, metallic=0.6)
    k.box("pistol_trigger", accent, 0.014, 0.04, 0.014, at=(0, 0.095, 0.02), rot=("x", 15), roughness=0.4, metallic=0.8)
    k.box("pistol_sight_back", body, 0.036, 0.02, 0.02, at=(0, 0.22, -0.055), roughness=0.4, metallic=0.7)
    k.box("pistol_sight_front", glow, 0.014, 0.022, 0.014, at=(0, 0.22, 0.165), emissive=k.col(glow), emissive_strength=3.0)
    for sx in (-1, 1):
        k.box("pistol_slide_line", grip, 0.008, 0.022, 0.17, at=(sx * 0.026, 0.175, 0.05), roughness=0.6)
    return k.merge("fps_pistol").to_floor()


def fps_shotgun(palette=None, body="gunmetal", accent="steel", grip="wood", glow="ember"):
    """Original generic pump shotgun with under-barrel tube, ribbed pump and wooden stock (1.0 m)."""
    k = Kit(palette)
    k.box("shotgun_receiver", body, 0.07, 0.11, 0.3, at=(0, 0.56, 0.0), bevel=0.02, roughness=0.45, metallic=0.6)
    k.rod("shotgun_barrel", accent, 0.03, 0.66, at=(0, 0.625, 0.47), axis="z", seg=10, roughness=0.3, metallic=0.9)
    k.rod("shotgun_tube", body, 0.026, 0.56, at=(0, 0.555, 0.42), axis="z", seg=10, roughness=0.4, metallic=0.7)
    k.rod("shotgun_cap", accent, 0.032, 0.06, at=(0, 0.555, 0.72), axis="z", seg=10, bevel=0.01, metallic=0.9, roughness=0.3)
    k.box("shotgun_pump", grip, 0.085, 0.08, 0.2, at=(0, 0.5, 0.38), bevel=0.022, roughness=0.7)
    for z in (0.32, 0.36, 0.4, 0.44):
        k.box("shotgun_rib", k.shade(k.col(grip), -0.15), 0.09, 0.085, 0.018, at=(0, 0.497, z), bevel=0.006, roughness=0.7)
    k.box("shotgun_stock", grip, 0.065, 0.13, 0.34, at=(0, 0.5, -0.31), rot=("x", 8), bevel=0.028, roughness=0.65)
    k.box("shotgun_butt", k.shade(k.col(grip), -0.2), 0.075, 0.16, 0.04, at=(0, 0.47, -0.48), bevel=0.02, roughness=0.85)
    k.box("shotgun_grip", grip, 0.05, 0.13, 0.07, at=(0, 0.445, -0.1), rot=("x", -20), bevel=0.02, roughness=0.7)
    k.box("shotgun_guard", body, 0.028, 0.018, 0.1, at=(0, 0.535, -0.01), roughness=0.5, metallic=0.6)
    k.box("shotgun_sight", glow, 0.022, 0.025, 0.05, at=(0, 0.65, 0.76), bevel=0.008, emissive=k.col(glow), emissive_strength=2.6)
    k.box("shotgun_shell", "red", 0.035, 0.035, 0.07, at=(0.048, 0.56, 0.0), bevel=0.012, roughness=0.5)
    k.rod("shotgun_shell_base", "gold", 0.019, 0.015, at=(0.048, 0.5775, -0.04), axis="z", seg=8, metallic=0.8, roughness=0.35)
    return k.merge("fps_shotgun").to_floor()


# ----------------------------------------------------------- ammo / pickups ----

def ammo_crate(palette=None, color="olive", metal="steel", accent="hazard", glow="glow", size=0.9):
    """Military ammo crate with lid, latches, carry handle, hazard stripe and bullet tips (0.9 x 0.55 m)."""
    k = Kit(palette)
    s = size
    k.box("ammo_body", color, s, s * 0.45, s * 0.6, at=(0, 0, 0), bevel=s * 0.028, roughness=0.75)
    k.box("ammo_lid", k.shade(k.col(color), 0.06), s * 1.04, s * 0.12, s * 0.63, at=(0, s * 0.45, 0), bevel=s * 0.028,
          roughness=0.75)
    k.box("ammo_seam", k.shade(k.col(color), -0.2), s * 0.98, s * 0.025, s * 0.58, at=(0, s * 0.43, 0), roughness=0.8)
    for sx in (-0.3, 0.3):
        k.box("ammo_latch", metal, s * 0.07, s * 0.12, s * 0.05, at=(sx * s, s * 0.38, s * 0.31), bevel=s * 0.012,
              roughness=0.4, metallic=0.8)
    k.tube("ammo_handle", metal, [(-s * 0.16, s * 0.57, 0), (-s * 0.14, s * 0.64, 0), (s * 0.14, s * 0.64, 0),
                                  (s * 0.16, s * 0.57, 0)], r=s * 0.022, seg=7, smooth=3, roughness=0.5, metallic=0.7)
    for sx in (-1, 1):
        k.box("ammo_stripe", accent, s * 0.34, s * 0.055, s * 0.02, at=(0, s * 0.16, sx * s * 0.3), roughness=0.55,
              rot=("y", 0))
        for i in range(3):
            k.cone("ammo_bullet", "gold", s * 0.028, s * 0.075, at=((i - 1) * s * 0.1, s * 0.2, sx * (s * 0.305)),
                   rot=("x", 90 if sx > 0 else -90), seg=7, metallic=0.85, roughness=0.3)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("ammo_corner", metal, s * 0.08, s * 0.1, s * 0.08, at=(sx * (s / 2 - 0.02), 0, sz * (s * 0.3 - 0.02)),
                  bevel=s * 0.012, roughness=0.5, metallic=0.7)
    return k.merge("ammo_crate")


def ammo_box(palette=None, color="olive", metal="steel", accent="hazard"):
    """Small ammo pickup box with visible cartridges (0.36 x 0.25 m)."""
    k = Kit(palette)
    k.box("ammo_box_body", color, 0.36, 0.16, 0.22, at=(0, 0, 0), bevel=0.02, roughness=0.7)
    k.box("ammo_box_lid", k.shade(k.col(color), 0.1), 0.38, 0.045, 0.24, at=(0, 0.16, 0), bevel=0.018, roughness=0.7)
    k.box("ammo_box_band", accent, 0.37, 0.035, 0.23, at=(0, 0.08, 0), roughness=0.55)
    k.box("ammo_box_clasp", metal, 0.05, 0.06, 0.025, at=(0, 0.14, 0.12), bevel=0.008, metallic=0.8, roughness=0.4)
    for i in range(4):
        x = -0.12 + i * 0.08
        k.cyl("ammo_box_cartridge", "gold", 0.018, 0.07, at=(x, 0.205, 0.0), seg=7, metallic=0.85, roughness=0.3)
        k.cone("ammo_box_bullet", "orange", 0.018, 0.05, at=(x, 0.275, 0.0), seg=7, roughness=0.45)
    return k.merge("ammo_box")


def medkit(palette=None, shell="cream", cross="red", metal="steel", glow=None, size=0.5):
    """First-aid medkit with raised cross on top and front, handle and latches (0.5 x 0.4 m)."""
    k = Kit(palette)
    s = size
    k.box("medkit_body", shell, s, s * 0.62, s * 0.62, at=(0, 0, 0), bevel=s * 0.05, roughness=0.5)
    k.box("medkit_lid", k.shade(k.col(shell), 0.05), s * 1.02, s * 0.1, s * 0.64, at=(0, s * 0.62, 0), bevel=s * 0.04,
          roughness=0.5)
    # raised cross on the front and on the lid
    k.box("medkit_cross", cross, s * 0.32, s * 0.1, s * 0.03, at=(0, s * 0.2, s * 0.31), bevel=s * 0.012, roughness=0.45)
    k.box("medkit_cross", cross, s * 0.1, s * 0.32, s * 0.03, at=(0, s * 0.09, s * 0.31), bevel=s * 0.012, roughness=0.45)
    k.box("medkit_cross", cross, s * 0.32, s * 0.03, s * 0.1, at=(0, s * 0.73, 0), bevel=s * 0.01, roughness=0.45)
    k.box("medkit_cross", cross, s * 0.1, s * 0.03, s * 0.32, at=(0, s * 0.73, 0), bevel=s * 0.01, roughness=0.45)
    k.tube("medkit_handle", metal, [(-s * 0.16, s * 0.66, 0), (-s * 0.13, s * 0.78, 0), (s * 0.13, s * 0.78, 0),
                                    (s * 0.16, s * 0.66, 0)], r=s * 0.025, seg=6, smooth=3, roughness=0.5, metallic=0.6)
    for sx in (-0.28, 0.28):
        k.box("medkit_latch", metal, s * 0.07, s * 0.07, s * 0.035, at=(sx * s, s * 0.56, s * 0.32), bevel=s * 0.01,
              metallic=0.8, roughness=0.4)
    return k.merge("medkit")


def grenade(palette=None, body="gunmetal", accent="steel", glow="glow"):
    """Generic oval frag grenade with segmented shell, glow band, lever and pin ring (0.2 m)."""
    k = Kit(palette)
    k.sphere("grenade_body", body, 0.115, at=(0, 0.15, 0), subdiv=1, scale=(1.0, 1.18, 1.0), roughness=0.45, metallic=0.5)
    k.cyl("grenade_band", glow, 0.094, 0.035, at=(0, 0.145, 0), seg=12, emissive=k.col(glow), emissive_strength=2.4)
    for a in (0, 60, 120):
        k.torus("grenade_seam", accent, 0.113, 0.008, at=(0, 0.15, 0), rot=[("x", 90), ("y", a)], seg_major=12, seg_minor=4)
    k.cyl("grenade_neck", accent, 0.045, 0.06, at=(0, 0.285, 0), seg=10, metallic=0.7, roughness=0.4)
    k.box("grenade_lever", accent, 0.03, 0.16, 0.02, at=(-0.07, 0.2, 0), rot=("z", 8), bevel=0.008, metallic=0.7, roughness=0.4)
    k.torus("grenade_pin", "gold", 0.035, 0.009, at=(0.07, 0.33, 0), rot=("x", 90), seg_major=10, seg_minor=4, metallic=0.85,
            roughness=0.3)
    return k.merge("grenade")


def barricade(palette=None, color="concrete", accent="hazard", length=2.0):
    """Jersey-style concrete barrier with hazard band and chipped corners (2.0 x 1.0 x 0.62 m)."""
    k = Kit(palette)
    L = length
    k.box("barrier_base", color, L, 0.2, 0.62, at=(0, 0, 0), bevel=0.035, roughness=0.92)
    prof = [(-0.3, 0.0), (0.3, 0.0), (0.15, 0.52), (0.11, 0.78), (-0.11, 0.78), (-0.15, 0.52)]
    k.prism("barrier_wall", k.shade(k.col(color), -0.04), prof, L, at=(0, 0.2, 0), rot=("y", 90), bevel=0.02,
            roughness=0.92)
    k.box("barrier_cap", k.shade(k.col(color), 0.08), L * 0.98, 0.06, 0.3, at=(0, 0.98, 0), bevel=0.025, roughness=0.92)
    for sz in (-1, 1):
        k.box("barrier_stripe", accent, L * 0.4, 0.11, 0.025, at=(0, 0.56, sz * 0.205), roughness=0.6)
    for sx in (-1, 1):
        k.box("barrier_end", k.shade(k.col(color), -0.12), 0.06, 0.26, 0.34, at=(sx * (L / 2 - 0.01), 0.74, 0), bevel=0.025,
              roughness=0.92, rot=("z", sx * 8))
    return k.merge("barricade")


def sandbags(palette=None, color="sand", rows=3):
    """Stacked sandbag barricade: 3-2-1 pyramid with pinched, plump bags (1.2 x 0.75 x 0.45 m)."""
    k = Kit(palette)
    rnd = [0.04, -0.06, 0.03, -0.02, 0.05, -0.03]
    idx = 0
    for r in range(rows):
        n = rows - r
        y = 0.02 + r * 0.225
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.42
            c = k.shade(k.col(color), -0.05 * (idx % 3))
            k.box("sandbag", color, 0.42, 0.2, 0.34, at=(x, y, 0), rot=("y", rnd[idx % len(rnd)]), bevel=0.085, roughness=0.95)
            idx += 1
    return k.merge("sandbags")


# ------------------------------------------------------- sci-fi / hardware ----

def turret(palette=None, body="olive", metal="gunmetal", accent="steel", glow="glow", team="red"):
    """Automated sentry turret: tripod base, armored head, twin barrels and glowing sensor eye (1.0 m)."""
    k = Kit(palette)
    k.cyl("turret_base", metal, 0.36, 0.12, at=(0, 0, 0), seg=10, bevel=0.03, metallic=0.6, roughness=0.5)
    k.cyl("turret_post", accent, 0.13, 0.36, at=(0, 0.12, 0), seg=10, metallic=0.7, roughness=0.4)
    k.torus("turret_ring", body, 0.17, 0.04, at=(0, 0.44, 0), seg_major=12, seg_minor=5, roughness=0.55)
    k.box("turret_head", body, 0.44, 0.32, 0.5, at=(0, 0.48, 0), bevel=0.07, roughness=0.55)
    k.box("turret_brow", metal, 0.46, 0.08, 0.3, at=(0, 0.76, 0.06), bevel=0.03, roughness=0.5, metallic=0.5)
    for sx in (-0.11, 0.11):
        k.rod("turret_barrel", accent, 0.04, 0.62, at=(sx, 0.58, 0.5), axis="z", seg=10, metallic=0.8, roughness=0.35)
        k.rod("turret_muzzle", metal, 0.055, 0.09, at=(sx, 0.58, 0.77), axis="z", seg=10, bevel=0.015, metallic=0.6,
              roughness=0.45)
    k.sphere("turret_eye", team, 0.075, at=(0, 0.84, 0.23), subdiv=1, emissive=k.col(team), emissive_strength=3.4)
    k.rod("turret_eye_trim", metal, 0.095, 0.07, at=(0, 0.84, 0.26), axis="z", seg=10, bevel=0.02, roughness=0.45)
    k.rod("turret_drum", accent, 0.13, 0.16, at=(-0.3, 0.56, -0.06), axis="x", seg=10, bevel=0.02, metallic=0.6,
          roughness=0.45)
    k.cyl("turret_antenna", metal, 0.014, 0.34, at=(0.17, 0.8, -0.14), seg=5, metallic=0.7, roughness=0.4)
    k.sphere("turret_antenna_tip", glow, 0.03, at=(0.17, 1.15, -0.14), subdiv=0, emissive=k.col(glow), emissive_strength=2.8)
    for a in (0, 120, 240):
        k.box("turret_foot", metal, 0.14, 0.08, 0.28, at=(math.cos(math.radians(a)) * 0.36, 0, math.sin(math.radians(a)) * 0.36),
              rot=("y", -a), bevel=0.02, metallic=0.6, roughness=0.5)
    return k.merge("turret")


def drone(palette=None, body="gunmetal", accent="steel", glow="glow"):
    """Quad-rotor recon drone with glowing rotors, gimbal camera and landing skids (0.75 m span)."""
    k = Kit(palette)
    k.box("drone_body", body, 0.3, 0.13, 0.36, at=(0, 0.3, 0), bevel=0.05, roughness=0.45, metallic=0.4)
    k.box("drone_top", accent, 0.2, 0.045, 0.24, at=(0, 0.43, 0), bevel=0.02, roughness=0.4, metallic=0.7)
    k.sphere("drone_camera", "dark", 0.085, at=(0, 0.27, 0.19), subdiv=1)
    k.sphere("drone_lens", glow, 0.042, at=(0, 0.27, 0.262), subdiv=0, emissive=k.col(glow), emissive_strength=3.2)
    k.box("drone_eye", glow, 0.16, 0.025, 0.03, at=(0, 0.39, 0.18), emissive=k.col(glow), emissive_strength=2.4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            ax, az = sx * 0.34, sz * 0.34
            k.tube("drone_arm", accent, [(sx * 0.12, 0.36, sz * 0.12), (ax, 0.39, az)], r=0.028, seg=6, roughness=0.45, metallic=0.7)
            k.cyl("drone_motor", body, 0.055, 0.07, at=(ax, 0.4, az), seg=8, bevel=0.015, roughness=0.45)
            k.torus("drone_rotor_guard", body, 0.135, 0.02, at=(ax, 0.49, az), seg_major=14, seg_minor=5, roughness=0.5)
            k.cyl("drone_rotor", accent, 0.125, 0.012, at=(ax, 0.475, az), seg=12, roughness=0.35, metallic=0.7)
            k.sphere("drone_nav_light", ("red" if sx < 0 else "green"), 0.028, at=(ax, 0.415, az + sz * 0.06), subdiv=0,
                     emissive=k.col("red" if sx < 0 else "green"), emissive_strength=3.0)
        k.tube("drone_skid", accent, [(sx * 0.17, 0.2, -0.2), (sx * 0.19, 0.06, -0.22), (sx * 0.19, 0.06, 0.22),
                                      (sx * 0.17, 0.2, 0.2)], r=0.022, seg=6, smooth=4, roughness=0.5, metallic=0.7)
    k.cyl("drone_antenna", accent, 0.012, 0.16, at=(0.08, 0.47, -0.14), seg=5, metallic=0.7, roughness=0.4)
    k.sphere("drone_antenna_tip", glow, 0.026, at=(0.08, 0.63, -0.14), subdiv=0, emissive=k.col(glow), emissive_strength=2.8)
    return k.merge("drone")


def supply_crate(palette=None, body="navy", accent="steel", glow="glow", size=0.85):
    """Sci-fi supply crate with armored lid, corner guards, glowing strips and diamond lock (0.85 m)."""
    k = Kit(palette)
    s = size
    k.box("crate_body", body, s, s * 0.66, s, at=(0, 0, 0), bevel=s * 0.035, roughness=0.55)
    k.box("crate_lid", k.shade(k.col(body), 0.1), s * 1.05, s * 0.16, s * 1.05, at=(0, s * 0.66, 0), bevel=s * 0.04,
          roughness=0.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("crate_corner", accent, s * 0.1, s * 0.7, s * 0.1, at=(sx * (s / 2 - 0.03), 0, sz * (s / 2 - 0.03)),
                  bevel=s * 0.018, roughness=0.4, metallic=0.7)
    for sz in (-1, 1):
        k.box("crate_glow", glow, s * 0.52, s * 0.055, s * 0.03, at=(0, s * 0.38, sz * s * 0.5), emissive=k.col(glow),
              emissive_strength=2.6)
        k.box("crate_lock_plate", accent, s * 0.26, s * 0.26, s * 0.05, at=(0, s * 0.42, sz * s * 0.51), bevel=s * 0.02,
              roughness=0.4, metallic=0.7)
        k.box("crate_lock_core", glow, s * 0.12, s * 0.12, s * 0.04, at=(0, s * 0.49, sz * s * 0.53), rot=("z", 45),
              emissive=k.col(glow), emissive_strength=3.2)
    for sx in (-1, 1):
        k.box("crate_glow", glow, s * 0.03, s * 0.055, s * 0.5, at=(sx * s * 0.5, s * 0.38, 0), emissive=k.col(glow),
              emissive_strength=2.6)
        k.tube("crate_handle", accent, [(sx * (s * 0.52), s * 0.52, -s * 0.14), (sx * (s * 0.6), s * 0.52, -s * 0.12),
                                        (sx * (s * 0.6), s * 0.52, s * 0.12), (sx * (s * 0.52), s * 0.52, s * 0.14)],
               r=s * 0.025, seg=6, smooth=3, roughness=0.45, metallic=0.7)
    return k.merge("supply_crate")


def explosive_barrel(palette=None, color="red", accent="hazard", metal="steel", glow="glow"):
    """Volatile barrel: ribbed red drum, hazard band, warning diamond and glowing fuse ring (1.0 m)."""
    k = Kit(palette)
    col = k.col(color)
    prof = [(0, 0), (0.32, 0), (0.36, 0.08), (0.36, 0.42), (0.36, 0.58), (0.36, 0.92), (0.32, 1.0), (0.3, 0.98), (0, 0.98)]
    k.lathe("barrel_body", color, prof, seg=12, roughness=0.5, metallic=0.3)
    for y in (0.14, 0.86):
        k.torus("barrel_rib", k.shade(col, -0.12), 0.355, 0.03, at=(0, y, 0), seg_major=12, seg_minor=5, roughness=0.5, metallic=0.3)
    k.cyl("barrel_band", accent, 0.365, 0.2, at=(0, 0.4, 0), seg=12, roughness=0.55)
    for i in range(4):
        a = -0.6 + i * 0.4
        x = math.sin(a) * 0.37
        k.box("barrel_band_stripe", "dark", 0.06, 0.16, 0.02, at=(x, 0.42, math.cos(a) * 0.37), rot=("y", math.degrees(a)),
              roughness=0.6)
    k.box("barrel_warning", "dark", 0.17, 0.17, 0.03, at=(0, 0.68, 0.36), rot=("z", 45), bevel=0.015, roughness=0.5)
    k.box("barrel_warning_mark", accent, 0.035, 0.1, 0.03, at=(0, 0.69, 0.378), roughness=0.5)
    k.sphere("barrel_warning_dot", accent, 0.022, at=(0, 0.63, 0.378), subdiv=0, roughness=0.5)
    k.cyl("barrel_cap", metal, 0.09, 0.055, at=(0, 0.98, 0), seg=10, bevel=0.015, metallic=0.7, roughness=0.4)
    k.torus("barrel_fuse_ring", glow, 0.14, 0.022, at=(0, 1.0, 0), seg_major=12, seg_minor=5, emissive=k.col(glow),
            emissive_strength=2.8)
    return k.merge("explosive_barrel")


def sci_fi_wall(palette=None, body="gunmetal", panel="steel", accent="navy", glow="glow", width=2.0, height=2.6):
    """Modular sci-fi wall tile with inset panels, vent, bolts and a vertical light strip (2 x 2.6 m, thin on Z)."""
    k = Kit(palette)
    w, h = width, height
    k.box("wall_base", body, w, h, 0.24, at=(0, 0, 0), bevel=0.025, roughness=0.6, metallic=0.35)
    k.box("wall_base_plate", accent, w * 0.94, 0.2, 0.3, at=(0, 0, 0.01), bevel=0.02, roughness=0.65)
    k.box("wall_top_trim", panel, w * 0.98, 0.16, 0.32, at=(0, h - 0.16, 0.02), bevel=0.025, roughness=0.45, metallic=0.6)
    # large inset panels on the front (+Z)
    for sx in (-0.48, 0.48):
        k.box("wall_panel", panel, w * 0.34, h * 0.34, 0.07, at=(sx * w * 0.52, h * 0.2, 0.13), bevel=0.025, roughness=0.45,
              metallic=0.5)
        k.box("wall_panel_inner", accent, w * 0.24, h * 0.2, 0.05, at=(sx * w * 0.52, h * 0.27, 0.17), bevel=0.02, roughness=0.55)
        k.box("wall_glow", glow, w * 0.2, 0.05, 0.03, at=(sx * w * 0.52, h * 0.285, 0.2), emissive=k.col(glow), emissive_strength=2.5)
        # vent slats
        for i in range(4):
            k.box("wall_vent", "dark", w * 0.24, 0.035, 0.05, at=(sx * w * 0.52, h * 0.62 + i * 0.075, 0.15), roughness=0.7)
    # central light strip
    k.box("wall_strip_housing", body, 0.12, h * 0.7, 0.1, at=(0, h * 0.16, 0.14), bevel=0.02, roughness=0.5)
    k.box("wall_strip", glow, 0.055, h * 0.6, 0.04, at=(0, h * 0.21, 0.2), emissive=k.col(glow), emissive_strength=3.0)
    # bolts
    for sx in (-1, 1):
        for sy in (0.12, h - 0.2):
            k.cyl("wall_bolt", panel, 0.035, 0.04, at=(sx * (w / 2 - 0.1), sy, 0.12), rot=("x", 90), seg=6, metallic=0.8,
                  roughness=0.4)
    return k.merge("sci_fi_wall")


def sci_fi_door(palette=None, frame="gunmetal", door="steel", accent="navy", glow="glow", team="teal"):
    """Sci-fi sliding blast door in a heavy frame with glowing split line and hazard chevrons (2.0 x 2.6 m)."""
    k = Kit(palette)
    g = k.col(glow)
    for sx in (-1, 1):
        k.box("door_pillar", frame, 0.22, 2.6, 0.4, at=(sx * 0.89, 0, 0), bevel=0.035, roughness=0.55, metallic=0.35)
        k.box("door_pillar_strip", glow, 0.05, 1.9, 0.03, at=(sx * 0.84, 0.36, 0.2), emissive=g, emissive_strength=2.8)
    k.box("door_lintel", frame, 2.0, 0.36, 0.44, at=(0, 2.24, 0), bevel=0.04, roughness=0.55, metallic=0.35)
    k.box("door_lintel_sign", accent, 0.7, 0.14, 0.05, at=(0, 2.42, 0.22), bevel=0.02, roughness=0.5)
    k.box("door_lintel_glow", glow, 0.5, 0.045, 0.035, at=(0, 2.47, 0.25), emissive=g, emissive_strength=3.0)
    for sx in (-1, 1):
        k.box("door_leaf", door, 0.72, 2.12, 0.14, at=(sx * 0.37, 0.02, 0), bevel=0.035, roughness=0.45, metallic=0.55)
        k.box("door_leaf_inset", accent, 0.5, 0.72, 0.05, at=(sx * 0.39, 0.32, 0.08), bevel=0.025, roughness=0.55)
        k.box("door_leaf_inset", accent, 0.5, 0.72, 0.05, at=(sx * 0.39, 1.24, 0.08), bevel=0.025, roughness=0.55)
        for i in range(3):
            k.box("door_chevron", "hazard", 0.26, 0.055, 0.025, at=(sx * 0.39, 0.12 + i * 0.07, 0.12),
                  rot=("z", 18 if sx < 0 else -18), roughness=0.55)
        k.box("door_handle", frame, 0.05, 0.34, 0.07, at=(sx * 0.1, 0.92, 0.1), bevel=0.02, roughness=0.45, metallic=0.6)
    k.box("door_split_glow", glow, 0.035, 2.06, 0.05, at=(0, 0.05, 0.09), emissive=g, emissive_strength=3.2)
    return k.merge("sci_fi_door")


def sci_fi_floor(palette=None, body="gunmetal", panel="steel", accent="navy", glow="glow"):
    """Modular sci-fi floor tile: 2 x 2 m armored plate with glowing corner slits and bolts."""
    k = Kit(palette)
    g = k.col(glow)
    k.box("floor_base", body, 2.0, 0.16, 2.0, at=(0, 0, 0), bevel=0.035, roughness=0.7, metallic=0.25)
    k.box("floor_plate", accent, 1.74, 0.05, 1.74, at=(0, 0.16, 0), bevel=0.025, roughness=0.6)
    k.box("floor_center", panel, 1.2, 0.05, 1.2, at=(0, 0.2, 0), bevel=0.025, roughness=0.45, metallic=0.55)
    k.box("floor_center_icon", body, 0.62, 0.03, 0.62, at=(0, 0.245, 0), rot=("y", 45), bevel=0.02, roughness=0.5, metallic=0.4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box("floor_glow", glow, 0.3, 0.022, 0.05, at=(sx * 0.62, 0.21, sz * 0.72), emissive=g, emissive_strength=2.6)
            k.box("floor_glow", glow, 0.05, 0.022, 0.3, at=(sx * 0.72, 0.21, sz * 0.62), emissive=g, emissive_strength=2.6)
            k.cyl("floor_bolt", panel, 0.055, 0.035, at=(sx * 0.86, 0.2, sz * 0.86), seg=6, metallic=0.8, roughness=0.4)
    return k.merge("sci_fi_floor")


def tire_stack(palette=None, rubber="dark", rim="steel"):
    """Stack of three heavy tires with scuffed sidewalls and steel rims (0.9 x 0.72 m)."""
    k = Kit(palette)
    for y, dx, dz, tilt in ((0.14, 0, 0, 0), (0.39, 0.04, -0.02, 4), (0.63, -0.03, 0.03, -5)):
        k.torus("tire", rubber, 0.3, 0.13, at=(dx, y, dz), rot=("x", tilt), seg_major=16, seg_minor=7, roughness=0.95)
        k.cyl("tire_rim", rim, 0.17, 0.06, at=(dx, y - 0.03, dz), seg=12, bevel=0.015, metallic=0.6, roughness=0.45)
        k.cyl("tire_hub", "dark", 0.06, 0.08, at=(dx, y - 0.04, dz), seg=8)
    return k.merge("tire_stack")


def jump_pad(palette=None, body="gunmetal", pad="navy", glow="glow"):
    """Launch pad with glowing double-chevron up arrows on a beveled metal base (1.0 x 0.22 m)."""
    k = Kit(palette)
    g = k.col(glow)
    k.cyl("pad_base", body, 0.5, 0.14, at=(0, 0, 0), seg=12, bevel=0.035, roughness=0.55, metallic=0.4)
    k.cyl("pad_top", pad, 0.4, 0.05, at=(0, 0.14, 0), seg=12, bevel=0.015, roughness=0.5)
    for i, y in enumerate((0.19, 0.2)):
        w = 0.13 - i * 0.02
        zc = 0.1 - i * 0.09
        for sx in (-1, 1):
            k.box("pad_chevron", glow, 0.06, 0.02, 0.3, at=(sx * 0.1, 0.19, zc), rot=("y", sx * 42), emissive=g,
                  emissive_strength=3.2)
    for sz in (-1, 1):
        k.box("pad_glow", glow, 0.28, 0.022, 0.03, at=(0, 0.19, sz * 0.35), emissive=g, emissive_strength=2.8)
    for a in (45, 135, 225, 315):
        k.cyl("pad_bolt", "steel", 0.03, 0.03, at=(math.cos(math.radians(a)) * 0.44, 0.14, math.sin(math.radians(a)) * 0.44),
              seg=6, metallic=0.8, roughness=0.4)
    return k.merge("jump_pad")


def fps_target(palette=None, board="cream", ring="red", ring2="parchment", metal="steel", wood="wood"):
    """Shooting-range target on a steel stand: bullseye rings, clamp and feet (0.8 x 1.75 m)."""
    k = Kit(palette)
    for sx in (-0.32, 0.32):
        k.box("target_foot", metal, 0.07, 0.06, 0.62, at=(sx, 0, 0), bevel=0.02, metallic=0.6, roughness=0.45)
        k.box("target_leg", metal, 0.055, 0.95, 0.055, at=(sx, 0.05, -0.02), bevel=0.015, metallic=0.6, roughness=0.45)
    k.box("target_cross", metal, 0.72, 0.05, 0.09, at=(0, 0.28, -0.01), metallic=0.6, roughness=0.45)
    k.box("target_board", board, 0.66, 0.94, 0.075, at=(0, 0.42, 0.0), bevel=0.025, roughness=0.8)
    cy = 1.09
    for r, c, z in ((0.26, ring2, 0.0445), (0.2, ring, 0.0515), (0.13, ring2, 0.0585), (0.07, ring, 0.0655)):
        k.cyl("target_ring", c, r, 0.014, at=(0, cy - r, z), rot=("x", 90), seg=20, roughness=0.65)
    k.sphere("target_bull", "gold", 0.032, at=(0, cy, 0.068), subdiv=0, metallic=0.7, roughness=0.35)
    k.box("target_clip", metal, 0.14, 0.06, 0.115, at=(0, 1.33, -0.01), bevel=0.015, metallic=0.6, roughness=0.45)
    for sx in (-1, 1):
        for y in (0.52, 1.28):
            k.cyl("target_bolt", metal, 0.022, 0.02, at=(sx * 0.25, y, 0.037), rot=("x", 90), seg=6, metallic=0.8, roughness=0.4,
                  center=True)
    return k.merge("fps_target")


PROPS_FPS = {
    "fps_rifle": fps_rifle, "fps_pistol": fps_pistol, "fps_shotgun": fps_shotgun, "ammo_crate": ammo_crate,
    "ammo_box": ammo_box, "medkit": medkit, "grenade": grenade, "barricade": barricade, "sandbags": sandbags,
    "turret": turret, "drone": drone, "supply_crate": supply_crate, "explosive_barrel": explosive_barrel,
    "sci_fi_wall": sci_fi_wall, "sci_fi_door": sci_fi_door, "sci_fi_floor": sci_fi_floor,
    "tire_stack": tire_stack, "jump_pad": jump_pad, "fps_target": fps_target,
}
