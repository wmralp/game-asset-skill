"""Original game characters: anatomically proportioned, smooth, rigged and animated.

Characters are built as signed distance fields (``sdf.py``) - a skeleton of
joints, anatomy parts (ribcage, pelvis, muscles, hands with fingers, a face
with brows, cheekbones, nose, lips, ears and eye sockets), then clothing,
armour and hair as shells over the body - and meshed with surface nets. The
head and hands are meshed on finer grids than the body, so faces and fingers
keep their detail. Every vertex is skinned to a 22-bone humanoid skeleton
(Unity / Mixamo style names), and idle / walk / run clips are generated.

    from gamekit import Palette
    from gamekit3d import characters as CH, export3d as X, render as R
    m = CH.character(archetype="knight", build="athletic", quality="high", palette=Palette("rpg"))
    X.write_glb(m, "out/knight.glb")                    # skinned + idle/walk/run
    R.render(m, 512).save("out/knight.png")
    R.render(CH.pose(m, "walk", 0.25), 512)             # any frame of a clip

Options: archetype (villager, adventurer, knight, mage, ranger, rogue, soldier,
athlete), body (masc, fem, neutral), build (slim, average, athletic, heavy),
style (realistic 7.5 heads, heroic 8, stylized 6, chibi 3.5), height (m),
skin, hair (short, long, ponytail, bun, buzz, bald, curly), hair_color,
beard (none, stubble, short, full), eye_color, colors {cloth, cloth2, leather,
metal, accent}, helmet, cape, hood, held (a catalog prop name such as
rpg_sword), quality (draft, standard, high, ultra) or cell (m), seed.

Characters are original: generic fantasy / modern archetypes, never a
specific existing character.
"""
import math

import numpy as np

from . import sdf as S
from .mesh import Material, Mesh, merge, uv_sphere

QUALITY_CELLS = {"draft": 0.026, "standard": 0.017, "high": 0.012, "ultra": 0.0085}   # body grid, m at 1.75 m
STYLES = {"realistic": 7.5, "heroic": 8.0, "stylized": 6.0, "chibi": 3.5}
ARCHETYPES = ("villager", "adventurer", "knight", "mage", "ranger", "rogue", "soldier", "athlete")
BUILDS = ("slim", "average", "athletic", "heavy")
HAIR = ("short", "long", "ponytail", "bun", "buzz", "bald", "curly")
BEARDS = ("none", "stubble", "short", "full")
SKIN_TONES = {"porcelain": "#f3d7c6", "fair": "#eac0a4", "light": "#dda783", "medium": "#c68863",
              "tan": "#a96f4a", "brown": "#87553a", "dark": "#5e3a28", "deep": "#3f271c"}
HAIR_COLORS = {"black": "#1d1714", "dark_brown": "#3b2a20", "brown": "#6a4630", "auburn": "#8a3f22",
               "blonde": "#c9a565", "platinum": "#e2d8c4", "grey": "#9a958e", "red": "#a8401f"}

BONES = [  # name, parent
    ("Hips", None), ("Spine", "Hips"), ("Chest", "Spine"), ("UpperChest", "Chest"), ("Neck", "UpperChest"),
    ("Head", "Neck"),
    ("LeftShoulder", "UpperChest"), ("LeftUpperArm", "LeftShoulder"), ("LeftLowerArm", "LeftUpperArm"),
    ("LeftHand", "LeftLowerArm"),
    ("RightShoulder", "UpperChest"), ("RightUpperArm", "RightShoulder"), ("RightLowerArm", "RightUpperArm"),
    ("RightHand", "RightLowerArm"),
    ("LeftUpperLeg", "Hips"), ("LeftLowerLeg", "LeftUpperLeg"), ("LeftFoot", "LeftLowerLeg"), ("LeftToes", "LeftFoot"),
    ("RightUpperLeg", "Hips"), ("RightLowerLeg", "RightUpperLeg"), ("RightFoot", "RightLowerLeg"), ("RightToes", "RightFoot"),
]
BONE_INDEX = {b: i for i, (b, _) in enumerate(BONES)}


# ================================================================ skeleton ==

def _skeleton(H, heads, body, build, apose=42.0):
    """Joint positions (metres, feet at y=0, facing +Z, character's left = +X)."""
    hh = H / heads                                   # head height (crown to chin)
    chin = H - hh
    Hb0 = 0.8667                                     # realistic chin height / H
    sy = chin / (Hb0 * H)                            # body (below chin) vertical scale vs. realistic
    fem = {"fem": 1.0, "masc": 0.0}.get(body, 0.5)
    wmul = {"slim": 0.93, "average": 1.0, "athletic": 1.04, "heavy": 1.1}[build]
    chibi = heads < 5
    wid = (1.0 + (0.35 if chibi else 0.0)) * wmul

    def Y(frac):
        return frac * H * sy

    sh_x = (0.104 - 0.012 * fem) * H * wid * (0.95 if chibi else 1.0)
    hip_x = (0.050 + 0.006 * fem) * H * wid
    j = {}
    j["Hips"] = np.array([0, Y(0.535), 0.0])
    j["Spine"] = np.array([0, Y(0.60), -0.004 * H])
    j["Chest"] = np.array([0, Y(0.675), -0.006 * H])
    j["UpperChest"] = np.array([0, Y(0.745), -0.008 * H])
    j["Neck"] = np.array([0, Y(0.818), -0.012 * H])
    j["Head"] = np.array([0, chin + 0.36 * hh, -0.012 * H - 0.05 * hh])
    upper = 0.186 * H * sy * (0.92 if chibi else 1.0)
    lower = 0.146 * H * sy * (0.92 if chibi else 1.0)
    a = math.radians(apose)
    for side, sx in (("Left", 1), ("Right", -1)):
        sh = np.array([sx * sh_x, Y(0.805), -0.012 * H])
        d = np.array([sx * math.sin(a), -math.cos(a), 0.0])
        j[side + "Shoulder"] = np.array([sx * 0.022 * H, Y(0.790), -0.008 * H])
        j[side + "UpperArm"] = sh
        j[side + "LowerArm"] = sh + d * upper
        j[side + "Hand"] = sh + d * (upper + lower)
        hip = np.array([sx * hip_x, Y(0.522), 0.0])
        j[side + "UpperLeg"] = hip
        j[side + "LowerLeg"] = np.array([sx * hip_x * 1.02, Y(0.285), 0.004 * H])
        j[side + "Foot"] = np.array([sx * hip_x * 1.14, max(Y(0.045), 0.06 * H * sy), -0.004 * H])
        j[side + "Toes"] = np.array([sx * hip_x * 1.2, 0.012 * H, 0.105 * H * (0.85 + 0.15 * sy)])
    info = {"H": H, "hh": hh, "chin": chin, "sy": sy, "fem": fem, "wid": wid, "chibi": chibi,
            "arm_dir": {"Left": np.array([math.sin(a), -math.cos(a), 0]), "Right": np.array([-math.sin(a), -math.cos(a), 0])}}
    return j, info


# ============================================================= anatomy ======

class Part:
    """One anatomy / clothing primitive: a distance function, its bone, layer and blend."""
    __slots__ = ("name", "fn", "bone", "layer", "k", "c", "r")

    def __init__(self, name, fn, bone, layer, k, c, r):
        self.name, self.fn, self.bone, self.layer, self.k = name, fn, bone, layer, k
        self.c, self.r = np.asarray(c, float), float(r)      # bounding sphere (for culling)


def _body_parts(j, info, build, body):
    """Skin anatomy as Parts (layer 'skin')."""
    H, hh, fem = info["H"], info["hh"], info["fem"]
    sy = info["sy"]
    w = info["wid"]
    mus = {"slim": 0.85, "average": 1.0, "athletic": 1.35, "heavy": 0.9}[build]
    fat = {"slim": 0.9, "average": 1.0, "athletic": 0.95, "heavy": 1.28}[build]
    parts = []

    def add(name, fn, bone, k, c, r):
        parts.append(Part(name, fn, bone, "skin", k, c, r))

    def E(name, c, radii, bone, k, R=None):
        c = np.asarray(c, float)
        rr = np.asarray(radii, float)
        add(name, lambda p, c=c, rr=rr, R=R: S.ellipsoid(p, c, rr, R), bone, k, c, rr.max())

    def RC(name, a, b, ra, rb, bone, k):
        a, b = np.asarray(a, float), np.asarray(b, float)
        add(name, lambda p, a=a, b=b, ra=ra, rb=rb: S.round_cone(p, a, b, ra, rb), bone, k,
            (a + b) / 2, np.linalg.norm(b - a) / 2 + max(ra, rb))

    ys = lambda f: f * H * sy
    # ---- torso
    E("ribcage", (0, ys(0.705), -0.006 * H), ((0.085 - 0.009 * fem) * H * w * fat, 0.112 * H * sy, (0.058 - 0.003 * fem) * H * fat),
      "Chest", 0.05 * H)
    E("upper_back", (0, ys(0.768), -0.022 * H), ((0.084 - 0.009 * fem) * H * w, 0.055 * H * sy, 0.044 * H), "UpperChest", 0.04 * H)
    E("abdomen", (0, ys(0.615), 0.002 * H), ((0.073 - 0.005 * fem) * H * w * fat, 0.072 * H * sy, 0.050 * H * fat ** 1.5),
      "Spine", 0.05 * H)
    E("pelvis", (0, ys(0.535), -0.006 * H), ((0.083 + 0.016 * fem) * H * w * fat, 0.064 * H * sy, (0.055 + 0.005 * fem) * H * fat),
      "Hips", 0.045 * H)
    for sx, side in ((1, "Left"), (-1, "Right")):
        E("glute" + side, (sx * 0.044 * H * w, ys(0.505), -0.032 * H), ((0.046 + 0.006 * fem) * H * fat,) * 3, "Hips", 0.035 * H)
        E("lat" + side, (sx * 0.064 * H * w, ys(0.715), -0.014 * H), (0.028 * H * mus, 0.07 * H * sy, 0.036 * H), "Chest", 0.04 * H)
        if fem > 0.6:
            E("breast" + side, (sx * 0.046 * H, ys(0.712), 0.040 * H), (0.040 * H, 0.036 * H, 0.032 * H), "UpperChest", 0.03 * H)
        else:
            E("pec" + side, (sx * 0.046 * H, ys(0.738), 0.030 * H), (0.050 * H * w, 0.030 * H * mus ** 0.7, 0.018 * H * mus),
              "UpperChest", 0.035 * H)
        # trapezius slope from neck to shoulder
        RC("trap" + side, j["Neck"] + (0, -0.032 * H, -0.008 * H), j[side + "UpperArm"] + (-sx * 0.02 * H, 0.002 * H, -0.002 * H),
           0.030 * H, 0.025 * H, "UpperChest", 0.035 * H)
    # ---- neck
    RC("neck", j["Neck"] + (0, -0.02 * H, 0.002 * H), j["Head"] + (0, -0.02 * hh, 0.03 * hh),
       (0.042 - 0.005 * fem) * H * (1.1 if info["chibi"] else 1.0), (0.034 - 0.004 * fem) * H, "Neck", 0.035 * H)
    # ---- arms
    for side, sx in (("Left", 1), ("Right", -1)):
        sh, el, wr = j[side + "UpperArm"], j[side + "LowerArm"], j[side + "Hand"]
        d = info["arm_dir"][side]
        E("deltoid" + side, sh + (sx * 0.003 * H, -0.004 * H, 0), (0.029 * H * mus ** 0.5, 0.034 * H, 0.031 * H * mus ** 0.4),
          side + "UpperArm", 0.03 * H)
        RC("upperarm" + side, sh, el, 0.029 * H * fat, 0.021 * H, side + "UpperArm", 0.025 * H)
        mid = sh + (el - sh) * 0.5
        E("biceps" + side, mid + (0, 0, 0.008 * H), (0.024 * H * mus ** 0.6, 0.05 * H, 0.024 * H * mus ** 0.6),
          side + "UpperArm", 0.02 * H, R=S.basis(d))
        RC("forearm" + side, el, wr, 0.024 * H * mus ** 0.35, 0.0155 * H, side + "LowerArm", 0.02 * H)
        E("forearm_m" + side, el + (wr - el) * 0.28 + (0, 0, 0.004 * H), (0.022 * H * mus ** 0.4, 0.05 * H, 0.021 * H),
          side + "LowerArm", 0.02 * H, R=S.basis(d))
        parts += _hand_parts(side, sx, wr, d, H, fem)
    # ---- legs
    for side, sx in (("Left", 1), ("Right", -1)):
        hp, kn, an = j[side + "UpperLeg"], j[side + "LowerLeg"], j[side + "Foot"]
        RC("thigh" + side, hp + (sx * 0.004 * H, 0.01 * H, 0), kn, (0.049 + 0.005 * fem) * H * fat, 0.031 * H, side + "UpperLeg",
           0.035 * H)
        E("quad" + side, hp + (kn - hp) * 0.45 + (0, 0, 0.010 * H), (0.034 * H * mus ** 0.4, 0.085 * H * sy, 0.032 * H),
          side + "UpperLeg", 0.03 * H)
        E("knee" + side, kn + (0, 0, 0.008 * H), (0.030 * H, 0.034 * H, 0.030 * H), side + "LowerLeg", 0.02 * H)
        RC("shin" + side, kn, an + (0, 0.01 * H, 0), 0.031 * H, 0.0185 * H, side + "LowerLeg", 0.025 * H)
        E("calf" + side, kn + (an - kn) * 0.3 + (0, 0, -0.012 * H), (0.030 * H * mus ** 0.4, 0.065 * H * sy, 0.032 * H * mus ** 0.4),
          side + "LowerLeg", 0.025 * H)
        parts += _foot_parts(side, sx, an, j[side + "Toes"], H)
    parts += _head_parts(j, info)
    return parts


def _hand_parts(side, sx, wr, d, H, fem):
    """Palm, four fingers and a thumb; palm faces the thigh, thumb forward."""
    parts = []
    s = 1.0 - 0.06 * fem
    palm_len, palm_w, palm_t = 0.056 * H * s, 0.024 * H * s, 0.0085 * H * s
    fwd = np.array([0.0, 0.0, 1.0])
    nrm = np.cross(fwd, d) * sx                       # palm normal, toward the body
    nrm /= np.linalg.norm(nrm)
    R = np.stack([nrm, d, fwd])                       # local x = palm normal, y = along hand, z = width
    pc = wr + d * (palm_len * 0.5)
    bone = side + "Hand"

    def P(name, fn, c, r, k):
        parts.append(Part(name + side, fn, bone, "skin", k, c, r))

    P("palm", lambda p, c=pc: S.round_box(p, c, (palm_t * 0.45, palm_len * 0.42, palm_w * 0.82), palm_t * 0.55, R),
      pc, palm_len, 0.008 * H)
    P("wristpad", lambda p, c=wr + d * 0.01 * H: S.ellipsoid(p, c, (palm_t * 0.9, 0.018 * H, palm_w * 0.85), R),
      wr, 0.03 * H, 0.01 * H)
    lens = [0.044, 0.050, 0.047, 0.037]
    for i, L in enumerate(lens):
        zoff = (1.5 - i) * palm_w * 0.52 * (1 if True else 1)
        base = pc + d * palm_len * 0.48 + fwd * zoff
        curl = d * 0.92 + nrm * 0.38
        curl /= np.linalg.norm(curl)
        mid = base + d * (L * H * s * 0.55)
        tip = mid + curl * (L * H * s * 0.45)
        r0 = (0.0052 - 0.0005 * i) * H * s
        P("finger%d_a" % i, lambda p, a=base, b=mid, r0=r0: S.round_cone(p, a, b, r0, r0 * 0.9), (base + mid) / 2,
          L * H * 0.4, 0.004 * H)
        P("finger%d_b" % i, lambda p, a=mid, b=tip, r0=r0: S.round_cone(p, a, b, r0 * 0.9, r0 * 0.72), (mid + tip) / 2,
          L * H * 0.35, 0.003 * H)
    # thumb: from the base of the palm, forward and down
    tb = wr + d * palm_len * 0.18 + fwd * palm_w * 0.65 + nrm * palm_t * 0.3
    tdir = d * 0.55 + fwd * 0.72 + nrm * 0.42
    tdir /= np.linalg.norm(tdir)
    tm = tb + tdir * 0.026 * H * s
    tt = tm + (tdir * 0.8 + nrm * 0.25) * 0.024 * H * s
    P("thumb_a", lambda p, a=tb, b=tm: S.round_cone(p, a, b, 0.0085 * H * s, 0.0062 * H * s), (tb + tm) / 2, 0.03 * H, 0.008 * H)
    P("thumb_b", lambda p, a=tm, b=tt: S.round_cone(p, a, b, 0.0062 * H * s, 0.0052 * H * s), (tm + tt) / 2, 0.025 * H, 0.004 * H)
    return parts


def _foot_parts(side, sx, ankle, toes, H):
    parts = []
    bone_f, bone_t = side + "Foot", side + "Toes"

    def P(name, fn, bone, c, r, k):
        parts.append(Part(name + side, fn, bone, "skin", k, c, r))

    heel = np.array([ankle[0], 0.026 * H, ankle[2] - 0.022 * H])
    P("heel", lambda p, c=heel: S.ellipsoid(p, c, (0.024 * H, 0.026 * H, 0.032 * H)), bone_f, heel, 0.035 * H, 0.015 * H)
    P("ankle", lambda p, c=ankle: S.sphere(p, c, 0.022 * H), bone_f, ankle, 0.025 * H, 0.015 * H)
    mid = (heel + toes) / 2 + np.array([0, 0.004 * H, 0])
    R = S.basis(toes - heel)
    P("instep", lambda p, c=mid: S.round_box(p, c, (0.020 * H, 0.050 * H, 0.010 * H), 0.010 * H, R), bone_f, mid, 0.07 * H, 0.015 * H)
    P("toes", lambda p, c=toes + (0, 0.002 * H, -0.01 * H): S.ellipsoid(p, c, (0.028 * H, 0.012 * H, 0.026 * H)), bone_t, toes,
      0.035 * H, 0.012 * H)
    return parts


def head_frame(j, info):
    """Landmarks of the head. T is the ear canal (tragion); offsets are in head heights (hh)."""
    hh, chibi = info["hh"], info["chibi"]
    top = info["H"]
    chin = top - hh
    tz = j["Neck"][2] + (0.02 if chibi else 0.0) * hh
    T = np.array([0.0, chin + 0.44 * hh, tz])
    eye_y = T[1] + (0.02 if chibi else 0.06) * hh
    return {"T": T, "top": top, "chin": chin, "tz": tz, "eye_y": eye_y, "hh": hh,
            "mouth_y": T[1] - (0.20 if chibi else 0.252) * hh, "nose_y": T[1] - (0.14 if chibi else 0.185) * hh}


def _head_parts(j, info):
    """Skull, forehead, brow, cheekbones, jaw, chin, nose, lips, lids and ears (layers skin + lips).

    Built on real head proportions: eyes at half the head height, ear canal level with the
    nose root, nose tip ~12 cm in front of the ear canal, jaw angle below the ear lobe."""
    H, hh, fem, chibi = info["H"], info["hh"], info["fem"], info["chibi"]
    hf = head_frame(j, info)
    T = hf["T"]
    jaw = 1.0 - 0.12 * fem
    k = 1.15 if chibi else 1.0
    parts = []

    def F(x, y, z):
        return T + np.array([x, y, z]) * hh

    def P(name, fn, c, r, kk, layer="skin"):
        parts.append(Part(name, fn, "Head", layer, kk, c, r))

    def E(name, c, radii, kk, layer="skin", R=None):
        c = np.asarray(c, float)
        rr = np.asarray(radii, float) * hh
        P(name, lambda p, c=c, rr=rr, R=R: S.ellipsoid(p, c, rr, R), c, rr.max(), kk * hh, layer)

    def RC(name, a, b, ra, rb, kk, layer="skin"):
        P(name, lambda p, a=a, b=b, ra=ra * hh, rb=rb * hh: S.round_cone(p, a, b, ra, rb), (a + b) / 2,
          np.linalg.norm(b - a) / 2 + max(ra, rb) * hh, kk * hh, layer)

    E("cranium", F(0, 0.20 * k, -0.02), (0.335 * k, 0.37 * k, 0.43 * k), 0.0)
    E("forehead", F(0, 0.15, 0.20), (0.28, 0.20, 0.215), 0.08)
    E("brow", F(0, 0.10, 0.355), (0.24, 0.045, 0.06), 0.05)
    E("midface", F(0, -0.08, 0.24), (0.235, 0.19, 0.20), 0.10)
    E("facefill", F(0, -0.17, 0.16), (0.25, 0.25, 0.22), 0.12)
    for sx in (1, -1):
        E("zygoma%d" % sx, F(sx * 0.215, 0.0, 0.215), (0.10, 0.065, 0.12), 0.08)
        E("cheekpad%d" % sx, F(sx * 0.165, -0.14, 0.26), (0.10, 0.11, 0.10), 0.10)
        E("temple%d" % sx, F(sx * 0.27, 0.10, 0.12), (0.06, 0.10, 0.12), 0.07)
        # mandible: ramus (below the ear) + body (to the chin)
        gon = F(sx * 0.215 * jaw, -0.25, 0.02)
        RC("ramus%d" % sx, F(sx * 0.24, -0.05, -0.01), gon, 0.065, 0.06, 0.10)
        RC("jawbody%d" % sx, gon, F(sx * 0.07, -0.40, 0.34), 0.06, 0.058, 0.10)
        # ear: rim + lobe, tilted back; the concha is carved (see _head_carves)
        Rr = S.basis((0, 1, -0.22))
        E("ear%d" % sx, F(sx * 0.335 * k, -0.02, -0.075), (0.028, 0.125, 0.07), 0.025, R=Rr)
    E("chin", F(0, -0.37, 0.375), (0.095 * jaw, 0.075, 0.07), 0.06)
    E("muzzle", F(0, -0.23, 0.355), (0.13, 0.12, 0.09), 0.07)
    # nose: bridge from the nasion to the tip, tip ball, wings (alae)
    nr = (0.85 if fem else 1.0) * (0.7 if chibi else 1.0)
    nb, nt = F(0, 0.04, 0.40), F(0, -0.13, 0.49 - (0.05 if chibi else 0))
    RC("nose", nb, nt, 0.028 * nr, 0.04 * nr, 0.04)
    E("nosetip", F(0, -0.14, 0.495 - (0.05 if chibi else 0)), (0.05 * nr, 0.045 * nr, 0.045 * nr), 0.03)
    for sx in (1, -1):
        E("ala%d" % sx, F(sx * 0.05 * nr, -0.165, 0.445), (0.038 * nr, 0.032, 0.035), 0.025)
    # lips
    lip = 1.0 + 0.15 * fem
    E("lip_up", F(0, -0.232, 0.445), (0.085, 0.021 * lip, 0.03), 0.015, layer="lips")
    E("lip_lo", F(0, -0.27, 0.435), (0.075, 0.026 * lip, 0.03), 0.015, layer="lips")
    # eyelids: thin crescents over the top and bottom of the eyeball
    ex, er, ez = _eye_layout(info)
    for sx in (1, -1):
        ec = np.array([sx * ex, hf["eye_y"], T[2] + ez])
        E("lid_up%d" % sx, ec + np.array([0, 0.044, 0.002]) * hh, (er / hh * 1.12, er / hh * 0.62, er / hh * 1.05), 0.012)
        E("lid_lo%d" % sx, ec + np.array([0, -0.050, 0.0]) * hh, (er / hh * 1.05, er / hh * 0.42, er / hh * 0.98), 0.012)
    return parts


def _eye_layout(info):
    """(half eye spacing, eyeball radius, eyeball centre z from the ear canal) in metres / hh units."""
    hh, chibi = info["hh"], info["chibi"]
    if chibi:
        return 0.17 * hh, 0.085 * hh, 0.27 * hh
    return 0.14 * hh, 0.052 * hh, 0.318 * hh


def _head_carves(j, info):
    """Eye sockets, nostrils, the mouth line and the ear bowls: subtracted from the skin field."""
    hh = info["hh"]
    hf = head_frame(j, info)
    T = hf["T"]
    ex, er, ez = _eye_layout(info)
    eyes = [np.array([sx * ex, hf["eye_y"], T[2] + ez]) for sx in (1, -1)]
    carves = []
    for e in eyes:
        carves.append((lambda p, c=e + np.array([0, 0.002, 0.012]) * hh: S.ellipsoid(p, c, (er * 1.35, er * 0.95, er * 1.0)),
                       0.018 * hh))
    for sx in (1, -1):
        carves.append((lambda p, c=T + np.array([sx * 0.026, -0.188, 0.462]) * hh: S.sphere(p, c, 0.011 * hh), 0.008 * hh))
        carves.append((lambda p, c=T + np.array([sx * 0.36, -0.03, -0.065]) * hh: S.ellipsoid(p, c, (0.02 * hh, 0.07 * hh, 0.04 * hh)),
                       0.01 * hh))
    carves.append((lambda p: S.ellipsoid(p, T + np.array([0, -0.251, 0.47]) * hh, (0.068 * hh, 0.0022 * hh, 0.03 * hh)),
                   0.004 * hh))
    return carves, eyes, er


# ================================================================ outfits ===

def _outfit(archetype, cols, j, info, hair, beard, helmet, cape, hood):
    """Clothing / armour / hair layers: list of (layer name, fn(cache, p) -> d, roughness tweaks)."""
    H, hh = info["H"], info["hh"]
    sy = info["sy"]
    ys = lambda f: f * H * sy
    hf = head_frame(j, info)
    top, chin, T = hf["top"], hf["chin"], hf["T"]
    arm = info["arm_dir"]
    L = []          # (layer, fn)

    torso = ["ribcage", "upper_back", "abdomen", "pelvis", "latLeft", "latRight", "pecLeft", "pecRight", "breastLeft",
             "breastRight", "trapLeft", "trapRight", "deltoidLeft", "deltoidRight"]
    arms_up = ["upperarmLeft", "upperarmRight", "bicepsLeft", "bicepsRight"]
    arms_lo = ["forearmLeft", "forearmRight", "forearm_mLeft", "forearm_mRight"]
    hips = ["pelvis", "gluteLeft", "gluteRight"]
    thighs = ["thighLeft", "thighRight", "quadLeft", "quadRight", "kneeLeft", "kneeRight"]
    shins = ["shinLeft", "shinRight", "calfLeft", "calfRight"]
    feet = ["heelLeft", "heelRight", "ankleLeft", "ankleRight", "instepLeft", "instepRight", "toesLeft", "toesRight"]
    hands = [n for n in ["palm", "wristpad", "thumb_a", "thumb_b"] + ["finger%d_%s" % (i, s) for i in range(4) for s in "ab"]]
    hands = [h + side for h in hands for side in ("Left", "Right")]
    head = ["cranium"]

    def arm_s(p, side, frm="UpperArm"):
        return (p - j[side + frm]) @ arm[side]

    def shell(names, t, region, fold=0.0, seed=0):
        def fn(cache, p):
            d = cache.union(names, p) - t
            if fold:
                d = d + fold * S.noise3(p * (1.0 / (0.035 * H)), seed) * 0.5
            return np.maximum(d, region(p))
        return fn

    sleeve = {"villager": 0.55, "adventurer": 0.9, "knight": 1.0, "mage": 1.05, "ranger": 0.95, "rogue": 1.0,
              "soldier": 1.0, "athlete": 0.0}[archetype]
    up_len = np.linalg.norm(j["LeftLowerArm"] - j["LeftUpperArm"])
    lo_len = np.linalg.norm(j["LeftHand"] - j["LeftLowerArm"])
    cuff = up_len * min(sleeve, 1.0) + max(sleeve - 1.0, 0) * lo_len * 10 if sleeve <= 1 else up_len + lo_len * 0.92
    if sleeve >= 0.95:
        cuff = up_len + lo_len * (0.86 if sleeve < 1.04 else 0.98)

    hem_y = {"villager": ys(0.47), "adventurer": ys(0.50), "knight": ys(0.44), "mage": ys(0.52), "ranger": ys(0.46),
             "rogue": ys(0.49), "soldier": ys(0.52), "athlete": ys(0.535)}[archetype]
    collar_y = j["Neck"][1] + (0.045 if archetype in ("mage", "rogue") else 0.022) * H

    names_shirt = torso + (arms_up + (arms_lo if sleeve > 1.0 or sleeve >= 0.95 else [])) if sleeve > 0 else torso
    if sleeve <= 0:
        names_shirt = [n for n in torso if not n.startswith("deltoid")]

    neck_r = 0.036 * H
    nz = j["Neck"][2]

    def neck_hole(p, extra):
        # neckline: a hole around the neck instead of a flat cut, so shoulders stay covered
        rad = np.sqrt(p[:, 0] ** 2 + ((p[:, 2] - nz) * 1.15) ** 2) - (neck_r + extra)
        return -np.maximum(rad, (collar_y - 0.03 * H) - p[:, 1])

    def shirt_region(p):
        r = np.maximum(hem_y - p[:, 1], neck_hole(p, 0.010 * H))
        r = np.maximum(r, p[:, 1] - (collar_y + 0.03 * H))
        if sleeve > 0:
            r = np.maximum(r, np.maximum(arm_s(p, "Left") - cuff, arm_s(p, "Right") - cuff))
        else:
            r = np.maximum(r, np.maximum(arm_s(p, "Left") - 0.02 * H, arm_s(p, "Right") - 0.02 * H))
        return r
    L.append(("cloth", shell(names_shirt, 0.008 * H, shirt_region, fold=0.0035 * H, seed=3)))

    # trousers
    pants_bottom = 0.06 * H if archetype != "athlete" else ys(0.33)
    waist_y = ys(0.60)

    def pants_region(p):
        return np.maximum(p[:, 1] - waist_y, pants_bottom - p[:, 1])
    L.append(("cloth2", shell(hips + ["abdomen"] + thighs + shins, 0.007 * H, pants_region, fold=0.003 * H, seed=5)))

    # boots
    boot_top = {"knight": ys(0.27), "ranger": ys(0.29), "soldier": ys(0.22), "rogue": ys(0.25), "athlete": ys(0.07),
                "mage": ys(0.11), "villager": ys(0.12), "adventurer": ys(0.24)}[archetype]

    def boot_region(p):
        return np.maximum(p[:, 1] - boot_top, -p[:, 1])

    def boot_fn(cache, p):
        d = cache.union(feet + shins, p) - 0.008 * H
        d = S.smin(d, S.round_box(p, (j["LeftFoot"][0], 0.009 * H, 0.03 * H), (0.03 * H, 0.009 * H, 0.074 * H), 0.006 * H), 0.01 * H)
        d = S.smin(d, S.round_box(p, (j["RightFoot"][0], 0.009 * H, 0.03 * H), (0.03 * H, 0.009 * H, 0.074 * H), 0.006 * H), 0.01 * H)
        return np.maximum(d, boot_region(p))
    L.append(("leather" if archetype != "athlete" else "accent", boot_fn))

    # belt
    if archetype not in ("athlete",):
        by = ys(0.585)

        def belt(cache, p):
            d = cache.union(["abdomen", "pelvis"], p) - 0.012 * H
            return np.maximum(d, np.abs(p[:, 1] - by) - 0.016 * H)
        L.append(("leather", belt))

    # gloves
    if archetype in ("knight", "ranger", "soldier", "rogue"):
        def glove_region(p):
            r1 = (j["LeftHand"] - p) @ arm["Left"] - 0.03 * H         # beyond the wrist minus a cuff
            r2 = (j["RightHand"] - p) @ arm["Right"] - 0.03 * H
            near = np.minimum(np.linalg.norm(p - j["LeftHand"], axis=1), np.linalg.norm(p - j["RightHand"], axis=1)) - 0.14 * H
            return np.maximum(np.minimum(r1, r2), near)
        L.append(("leather" if archetype != "knight" else "metal",
                  shell(hands + arms_lo, 0.0035 * H, glove_region)))

    # skirt / robe (mage robe to the ankles, knight tabard, villager tunic)
    if archetype in ("mage", "knight", "villager"):
        hem = {"mage": 0.05 * H, "knight": ys(0.36), "villager": ys(0.42)}[archetype]
        flare = {"mage": 0.15 * H, "knight": 0.105 * H, "villager": 0.11 * H}[archetype]
        top_y = ys(0.60)

        def skirt(cache, p, hem=hem, flare=flare):
            d = S.round_cone(p, (0, top_y, -0.004 * H), (0, hem, -0.004 * H), 0.088 * H * info["wid"], flare, )
            d = d + 0.003 * H * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 11) * np.clip((top_y - p[:, 1]) / (top_y - hem), 0, 1)
            return np.maximum(d, np.maximum(hem - p[:, 1], p[:, 1] - top_y))
        L.append(("cloth" if archetype != "knight" else "accent", skirt))
        info["skirt"] = (skirt, hem, top_y)

    # armour
    if archetype in ("knight", "soldier"):
        plate_t = 0.018 * H if archetype == "knight" else 0.016 * H

        def plate_region(p):
            return np.maximum(ys(0.565) - p[:, 1], p[:, 1] - (j["Neck"][1] - 0.006 * H))
        L.append(("metal" if archetype == "knight" else "cloth2",
                  shell(["ribcage", "upper_back", "abdomen", "pecLeft", "pecRight", "breastLeft", "breastRight", "latLeft", "latRight"],
                        plate_t, plate_region)))
        for side in ("Left", "Right"):
            c = j[side + "UpperArm"] + (0, 0.012 * H, 0)

            def pauldron(cache, p, c=c, side=side):
                d = S.ellipsoid(p, c, (0.056 * H, 0.046 * H, 0.058 * H))
                d = S.smax(d, (c[1] - 0.026 * H) - p[:, 1], 0.006 * H)
                ridge = S.torus_y(p, c + (0, -0.018 * H, 0), 0.05 * H, 0.006 * H, 1.0, 1.05)
                return S.smin(d, np.maximum(ridge, (c[1] - 0.03 * H) - p[:, 1]), 0.004 * H)
            L.append(("metal", pauldron))
        if archetype == "knight":
            def greaves(cache, p):
                d = cache.union(shins + ["kneeLeft", "kneeRight"], p) - 0.017 * H
                return np.maximum(d, np.maximum(p[:, 1] - ys(0.31), ys(0.12) - p[:, 1]))
            L.append(("metal", greaves))

    # cape
    if cape:
        sh_y = j["LeftUpperArm"][1] + 0.01 * H
        bot = ys(0.16) if archetype in ("knight", "mage") else ys(0.30)
        zc = j["UpperChest"][2]

        def cape_fn(cache, p):
            q = p - np.array([0, 0, zc + 0.02 * H])
            t = np.clip((sh_y - p[:, 1]) / (sh_y - bot), 0, 1)
            R = 0.118 * H * info["wid"] + 0.06 * H * t
            rad = np.sqrt((q[:, 0] / 1.0) ** 2 + (q[:, 2] * 1.25) ** 2)
            d = np.abs(rad - R) - 0.0085 * H
            d = d + 0.006 * H * np.sin(np.arctan2(q[:, 0], -q[:, 2]) * 7) * t
            back = q[:, 2] + 0.01 * H                    # keep the back half only
            return np.maximum(np.maximum(d, back), np.maximum(p[:, 1] - sh_y, bot - p[:, 1]))
        L.append(("cloth2", cape_fn, "thin"))

    # hood (mage, rogue)
    if hood:
        hc = T + np.array([0, 0.16, 0.0]) * hh

        def hood_fn(cache, p):
            d = S.ellipsoid(p, hc, (0.40 * hh, 0.50 * hh, 0.50 * hh))
            d = S.smin(d, S.round_cone(p, hc + (0, -0.1 * hh, -0.25 * hh), j["UpperChest"] + (0, 0.02 * H, -0.05 * H),
                                       0.25 * hh, 0.10 * H), 0.12 * hh)
            d = np.abs(d) - 0.012 * hh
            opening = S.round_box(p, T + np.array([0, -0.06, 0.45]) * hh, (0.21 * hh, 0.32 * hh, 0.30 * hh), 0.06 * hh)
            return np.maximum(np.maximum(d, -opening), (j["UpperChest"][1] - 0.02 * H) - p[:, 1])
        L.append(("cloth" if archetype == "mage" else "cloth2", hood_fn, "thin"))

    # helmet
    if helmet:
        hc = T + np.array([0, 0.15, 0.0]) * hh

        def helm(cache, p):
            d = S.ellipsoid(p, hc, (0.40 * hh, 0.48 * hh, 0.52 * hh))
            d = np.maximum(d, (chin + 0.12 * hh) - p[:, 1])
            slit = S.round_box(p, (0, hc[1] - 0.06 * hh, hc[2] + 0.45 * hh), (0.26 * hh, 0.025 * hh, 0.2 * hh), 0.005 * hh)
            d = np.maximum(d, -slit)
            ridge = S.round_box(p, (0, hc[1] + 0.25 * hh, hc[2]), (0.02 * hh, 0.28 * hh, 0.48 * hh), 0.01 * hh)
            return S.smin(d, np.maximum(ridge, (chin + 0.3 * hh) - p[:, 1]), 0.01 * hh)
        L.append(("metal", helm))

    # hair
    if hair != "bald" and not helmet:
        L.append(("hair", _hair_fn(hair, j, info)))
    if beard != "none" and not helmet:
        L.append(("hair", _beard_fn(beard, j, info)))
    return L


def _hair_fn(style, j, info):
    hh = info["hh"]
    hf = head_frame(j, info)
    T = hf["T"]
    t = {"buzz": 0.010, "short": 0.040, "curly": 0.065, "long": 0.045, "ponytail": 0.035, "bun": 0.035}[style] * hh

    def hairline(u):
        # u: offsets from the ear canal in head heights. Forehead line high, temples clear of the
        # ears, down to the nape at the back.
        hl = 0.36 - 0.58 * np.clip((0.25 - u[:, 2]) / 0.6, 0, 1)
        ears = (np.abs(u[:, 0]) > 0.22) & (u[:, 2] > -0.20)
        return np.where(ears, np.maximum(hl, 0.17), hl)

    def fn(cache, p):
        u = (p - T) / hh
        hl = hairline(u)
        taper = np.clip((u[:, 1] - hl) / 0.12, 0.12, 1.0)           # hair thins out toward the hairline
        d = cache.union(["cranium", "forehead", "temple1", "temple-1"], p) - t * taper
        if style in ("short", "curly", "long", "ponytail", "bun"):
            # crown volume, faded out toward the hairline so the edge hugs the skin
            vol = S.ellipsoid(p, T + np.array([0.03, 0.30, 0.0]) * hh, np.array([0.35, 0.24, 0.44]) * hh)
            d = S.smin(d, vol + (1 - taper) * 0.05 * hh - t * 0.3, 0.08 * hh)
        if style == "curly":
            d = d + 0.016 * hh * S.noise3(p * (1 / (0.04 * hh)), 4)
        elif style != "buzz":
            ang = np.arctan2(u[:, 0], u[:, 2])
            flow = ang * 22 + u[:, 1] * 4 + 2.0 * S.noise3(p * (1 / (0.08 * hh)), 2)
            d = d + 0.003 * hh * np.sin(flow) * taper
        d = np.maximum(d, (T[1] + hl * hh) - p[:, 1])
        if style == "long":
            back = S.round_box(p, T + np.array([0, -0.30, -0.30]) * hh, np.array([0.27, 0.42, 0.07]) * hh, 0.06 * hh)
            back = back + 0.006 * hh * np.sin(u[:, 0] * 60)
            d = S.smin(d, back, 0.06 * hh)
            for sx in (1, -1):
                side = S.round_box(p, T + np.array([sx * 0.30, -0.18, -0.02]) * hh, np.array([0.05, 0.30, 0.14]) * hh, 0.04 * hh)
                d = S.smin(d, side, 0.05 * hh)
        elif style == "ponytail":
            a = T + np.array([0, 0.22, -0.44]) * hh
            d = S.smin(d, S.round_cone(p, a, a + np.array([0, -0.55, -0.12]) * hh, 0.075 * hh, 0.035 * hh), 0.04 * hh)
        elif style == "bun":
            d = S.smin(d, S.sphere(p, T + np.array([0, 0.45, -0.34]) * hh, 0.13 * hh), 0.04 * hh)
        return d
    return fn


def _beard_fn(style, j, info):
    hh = info["hh"]
    hf = head_frame(j, info)
    T = hf["T"]
    t = {"stubble": 0.005, "short": 0.028, "full": 0.06}[style] * hh

    def fn(cache, p):
        u = (p - T) / hh
        d = cache.union(["jawbody1", "jawbody-1", "chin", "ramus1", "ramus-1", "muzzle", "cheekpad1", "cheekpad-1"], p) - t
        if style == "full":
            d = S.smin(d, S.ellipsoid(p, T + np.array([0, -0.45, 0.30]) * hh, np.array([0.15, 0.13, 0.11]) * hh), 0.05 * hh)
        d = d + 0.004 * hh * S.noise3(p * (1 / (0.02 * hh)), 9)
        # beard zone: below the cheekbones, in front of the ear, around (not over) the lips
        zone = np.maximum(u[:, 1] - (-0.10 + 0.25 * np.clip(-u[:, 2] + 0.1, 0, 1)), -0.02 - u[:, 2])
        moustache = np.maximum(np.abs(u[:, 1] + 0.205) - 0.025, np.abs(u[:, 0]) - 0.11)
        zone = np.maximum(zone, -moustache) if style == "stubble" else np.minimum(np.maximum(zone, u[:, 1] + 0.205), moustache)
        lips = S.ellipsoid(p, T + np.array([0, -0.252, 0.44]) * hh, np.array([0.095, 0.045, 0.06]) * hh)
        return np.maximum(np.maximum(d, zone), -lips)
    return fn


# ============================================================== evaluator ==

class _Field:
    """Evaluates the character field with per-call caching of every part distance."""

    def __init__(self, parts, carves, layers):
        self.parts = {p.name: p for p in parts}
        self.order = [p.name for p in parts]
        self.carves = carves
        self.layers = layers                        # [(layer, fn(cache, p))]
        self._p = None
        self._d = {}

    def part(self, name, p):
        if self._p is not p:
            self._p, self._d = p, {}
        if name not in self._d:
            pt = self.parts.get(name)
            if pt is None:
                self._d[name] = np.full(len(p), 1e3)
            else:
                # bounding-sphere culling: exact only near the part
                dc = np.linalg.norm(p - pt.c, axis=1) - pt.r
                out = dc.copy()
                near = dc < 0.06 * 1.75 + pt.k
                if near.any():
                    out[near] = pt.fn(p[near])
                self._d[name] = out
        return self._d[name]

    def _chain(self, names, p):
        d = None
        for n in names:
            x = self.part(n, p)
            d = x if d is None else S.smin(d, x, self.parts[n].k)
        return d

    def union(self, names, p):
        """Smooth union, but the left and right limbs never blend into each other: each side is
        unioned with the centre parts and the two sides meet with a hard min. Without this the
        thighs (and the pants over them) grow a web that stretches when the legs swing apart."""
        names = [n for n in names if n in self.parts]
        if not names:
            return np.full(len(p), 1e3)
        left = [n for n in names if self.parts[n].bone.startswith("Left")]
        right = [n for n in names if self.parts[n].bone.startswith("Right")]
        if not left or not right:
            return self._chain(names, p)
        centre = [n for n in names if n not in left and n not in right]
        side_l = self._chain(centre + left, p)
        side_r = self._chain(centre + right, p)
        return np.minimum(side_l, side_r)

    def skin(self, p):
        d = self.union([n for n in self.order if self.parts[n].layer == "skin"], p)
        for fn, k in self.carves:
            d = S.smax(d, -fn(p), k)
        lips = self.union([n for n in self.order if self.parts[n].layer == "lips"], p)
        return d, lips

    def layer_values(self, p):
        """(names, (n_layers, N) distances) with skin first."""
        sk, lips = self.skin(p)
        names, vals = ["skin", "lips"], [sk, lips]
        for lay in self.layers:
            names.append(lay[0])
            vals.append(lay[1](self, p))
        return names, np.stack(vals)

    def __call__(self, p):
        return self.layer_values(p)[1].min(0)


# ================================================================ builder ===

def _colors(archetype, palette, colors, skin, hair_color, eye_color, seed):
    rng = np.random.default_rng(seed)
    base = {
        "villager": {"cloth": "#b9a27c", "cloth2": "#5d4a3a", "leather": "#6b4a30", "metal": "#8f9296", "accent": "#7c3b2e"},
        "adventurer": {"cloth": "#4f6b52", "cloth2": "#4a3f36", "leather": "#7a5236", "metal": "#a9a49a", "accent": "#b88a3e"},
        "knight": {"cloth": "#2f4a7a", "cloth2": "#3a3a40", "leather": "#4a3426", "metal": "#b4b8bf", "accent": "#2c4f8c"},
        "mage": {"cloth": "#4a3577", "cloth2": "#2b2342", "leather": "#4e3a2c", "metal": "#c9a85a", "accent": "#d8b25c"},
        "ranger": {"cloth": "#3e5a3a", "cloth2": "#5a4a36", "leather": "#6d4b2f", "metal": "#8d8f8a", "accent": "#2f4a2c"},
        "rogue": {"cloth": "#2d2f36", "cloth2": "#23242a", "leather": "#3f3029", "metal": "#7d8088", "accent": "#7a2430"},
        "soldier": {"cloth": "#5a6047", "cloth2": "#474b3a", "leather": "#3b3428", "metal": "#5b5f63", "accent": "#3d4233"},
        "athlete": {"cloth": "#d84a3a", "cloth2": "#24304a", "leather": "#e8e8e8", "metal": "#9aa0a8", "accent": "#f2f2f2"},
    }[archetype]
    base.update(colors or {})
    base["skin"] = SKIN_TONES.get(skin, skin) if skin else list(SKIN_TONES.values())[int(rng.integers(1, 7))]
    base["hair"] = HAIR_COLORS.get(hair_color, hair_color) if hair_color else list(HAIR_COLORS.values())[int(rng.integers(0, 6))]
    base["eye"] = eye_color or ["#4a6a8a", "#5a4030", "#3d6b4a", "#6b5a3a"][int(rng.integers(0, 4))]
    return base


def _material(layer, cols):
    from gamekit.palette import darken, rgb_to_hex
    spec = {
        "skin": ("skin", cols["skin"], 0.52, 0.0),
        "lips": ("lips", rgb_to_hex(darken(cols["skin"], 0.06, hue_shift=-0.012)), 0.45, 0.0),
        "hair": ("hair", cols["hair"], 0.6, 0.0),
        "cloth": ("cloth", cols["cloth"], 0.85, 0.0),
        "cloth2": ("cloth_b", cols["cloth2"], 0.88, 0.0),
        "leather": ("leather", cols["leather"], 0.62, 0.0),
        "metal": ("metal", cols["metal"], 0.32, 0.9),
        "accent": ("accent", cols["accent"], 0.7, 0.0),
    }[layer]
    col = spec[1] if isinstance(spec[1], str) else rgb_to_hex(spec[1])
    return Material("char_" + spec[0], col, roughness=spec[2], metallic=spec[3], smooth=True)


def _mesh_region(field, lo, hi, cell, region=None, inset=None):
    """Mesh field ∩ region; inset(p) pushes the surface inward (overlap bands)."""
    def f(p):
        d = field(p)
        if inset is not None:
            d = d + inset(p)
        if region is not None:
            d = np.maximum(d, region(p))
        return d
    v, fc, n = S.mesh_sdf(f, lo, hi, cell)
    return v, fc, n


def character(archetype="adventurer", body="masc", build="average", style="realistic", height=1.75, skin=None,
              hair="short", hair_color=None, beard="none", eye_color=None, colors=None, helmet=None, cape=None,
              hood=None, held=None, quality="standard", cell=None, seed=1, palette=None, anims=("idle", "walk", "run"),
              name=None):
    """Build one rigged, animated character. Returns a Mesh with .skin and .anims (see export3d)."""
    if archetype not in ARCHETYPES:
        raise ValueError("unknown archetype %r - choose from %s" % (archetype, ", ".join(ARCHETYPES)))
    if build not in BUILDS:
        raise ValueError("unknown build %r - choose from %s" % (build, ", ".join(BUILDS)))
    if style not in STYLES:
        raise ValueError("unknown style %r - choose from %s" % (style, ", ".join(STYLES)))
    if hair not in HAIR:
        raise ValueError("unknown hair %r - choose from %s" % (hair, ", ".join(HAIR)))
    if beard not in BEARDS:
        raise ValueError("unknown beard %r - choose from %s" % (beard, ", ".join(BEARDS)))
    H = float(height)
    heads = STYLES[style]
    if helmet is None:
        helmet = False
    if cape is None:
        cape = archetype in ("knight", "mage")
    if hood is None:
        hood = archetype in ("rogue",)
    j, info = _skeleton(H, heads, body, build)
    parts = _body_parts(j, info, build, body)
    carves, eyes, er = _head_carves(j, info)
    cols = _colors(archetype, palette, colors, skin, hair_color, eye_color, seed)
    layers = _outfit(archetype, cols, j, info, hair, beard, helmet, cape, hood)
    field = _Field(parts, carves, layers)

    cell = float(cell or QUALITY_CELLS.get(quality, QUALITY_CELLS["standard"]) * H / 1.75)
    hh = info["hh"]
    top = H
    # ---- regions: head (finer), hands (finest), body
    neck_cut = j["Neck"][1] + 0.35 * (j["Head"][1] - j["Neck"][1])
    ov = cell * 1.5
    hand_r = 0.13 * H

    def hand_reg(p, side):
        s = (p - j[side + "Hand"]) @ info["arm_dir"][side]
        return np.maximum(-s - 0.005 * H, np.linalg.norm(p - j[side + "Hand"], axis=1) - hand_r)

    def head_reg(p):
        return neck_cut - ov - p[:, 1]

    def body_reg(p):
        r = p[:, 1] - (neck_cut + ov)
        for side in ("Left", "Right"):
            s = (p - j[side + "Hand"]) @ info["arm_dir"][side]
            near = np.linalg.norm(p - j[side + "Hand"], axis=1) - hand_r
            hreg = np.maximum(-s - 0.005 * H + ov * 2, near)    # inside the hand region (minus overlap)
            r = np.maximum(r, -hreg)
        return r

    def body_inset(p):
        t = np.clip((p[:, 1] - (neck_cut - ov)) / (2 * ov), 0, 1)
        ins = 0.6 * cell * t * t * (3 - 2 * t)
        for side in ("Left", "Right"):
            s = (p - j[side + "Hand"]) @ info["arm_dir"][side]
            near = np.linalg.norm(p - j[side + "Hand"], axis=1) < hand_r
            u = np.clip((s + 0.005 * H) / (2 * ov), 0, 1) * near
            ins = np.maximum(ins, 0.6 * cell * u * u * (3 - 2 * u))
        return ins

    xs = [j[k][0] for k in j]
    pad = 0.12 * H
    lo = np.array([min(xs) - pad, -0.01 * H, -0.32 * H])
    hi = np.array([max(xs) + pad, top + 0.12 * hh, 0.3 * H])
    regions = [(lo, np.array([hi[0], neck_cut + ov + cell * 2, hi[2]]), cell, body_reg, body_inset)]
    tz = head_frame(j, info)["tz"]
    hlo = np.array([-0.62 * hh, neck_cut - ov - cell * 2, tz - 0.75 * hh])
    hhi = np.array([0.62 * hh, top + 0.15 * hh, tz + 0.75 * hh])
    regions.append((hlo, hhi, cell * 0.5, head_reg, None))
    for side in ("Left", "Right"):
        c = j[side + "Hand"] + info["arm_dir"][side] * 0.05 * H
        regions.append((c - hand_r - cell, c + hand_r + cell, max(cell / 3.0, 0.0022 * H),
                        lambda p, side=side: hand_reg(p, side), None))

    # ---- mesh every layer on its own (crisp hems, seams and hairlines), on a shared grid per region
    n_layers = 1 + len(layers)                       # group 0 = skin + lips

    def group_values(p):
        names, vals = field.layer_values(p)
        return np.vstack([np.minimum(vals[0], vals[1])[None, :], vals[2:]])

    def group_fn(g, region, inset):
        def f(p):
            if g == 0:
                sk, lp = field.skin(p)
                d = np.minimum(sk, lp)
            else:
                d = layers[g - 1][1](field, p)
            if inset is not None:
                d = d + inset(p)
            return np.maximum(d, region(p))
        return f

    raw = []                                         # (group, verts, faces, normals)
    for rlo, rhi, rcell, region, inset in regions:
        G, shape = S.grid(rlo, rhi, rcell)
        vals = np.empty((n_layers, len(G)))
        for s0 in range(0, len(G), 250_000):
            gp = G[s0:s0 + 250_000]
            gv = group_values(gp)
            if inset is not None:
                gv = gv + inset(gp)[None, :]
            vals[:, s0:s0 + 250_000] = np.maximum(gv, region(gp)[None, :])
        for g in range(n_layers):
            Vg = vals[g].reshape(shape)
            if not (Vg < 0).any():
                continue
            v, fc, n = S.mesh_values(Vg, rlo, rcell, group_fn(g, region, inset))
            if len(fc):
                raw.append((g, v, fc, n))

    # ---- drop faces hidden inside another layer (skin under clothes, shirt under armour, caps)
    margin = 0.0012 * H
    mats_by_layer = {}
    V, F, N, FM = [], [], [], []
    off = 0
    for g, v, fc, n in raw:
        v = S.relax(v, fc, n, iters=1, amount=0.25)
        cen = v[fc].mean(1)
        gv = group_values(cen)
        keep_rows = [r for r in range(n_layers) if r != g and not (r > 0 and len(layers[r - 1]) > 2)]
        others = gv[keep_rows]
        keep = others.min(0) > -margin if len(others) else np.ones(len(fc), bool)
        fc = fc[keep]
        if not len(fc):
            continue
        used, inv = np.unique(fc.ravel(), return_inverse=True)
        v, n = v[used], n[used]
        fc = np.asarray(inv).reshape(-1, 3)
        if g == 0:
            sk, lp = field.skin(v[fc].mean(1))
            lname = np.where(lp < sk, "lips", "skin")
        else:
            lname = np.full(len(fc), layers[g - 1][0])
        fm = np.empty(len(fc), np.int64)
        for ln_ in np.unique(lname):
            if ln_ not in mats_by_layer:
                mats_by_layer[ln_] = len(mats_by_layer)
            fm[lname == ln_] = mats_by_layer[ln_]
        V.append(v)
        F.append(fc + off)
        N.append(n)
        FM.append(fm)
        off += len(v)
    mats = [None] * len(mats_by_layer)
    for lname, k in mats_by_layer.items():
        mats[k] = _material(lname, cols)
    m = Mesh(np.vstack(V), np.vstack(F), 0, mats, name or archetype)
    m.fm = np.concatenate(FM)
    m.vn = np.vstack(N)
    m.smooth = True

    # ---- eyes: separate smooth spheres with iris and pupil
    eye_parts = []
    for e in eyes:
        eb = uv_sphere(er * 0.98, 24, 16, name="eye")
        eb.translate(0, -er * 0.98, 0)
        eb.rotate("x", 90)                  # lathe axis -> forward, so the iris is a clean round cap
        cen = eb.v.copy()
        eb.translate(*e)
        z = cen[:, 2] / max(er * 0.98, 1e-9)
        fz = z[eb.f].mean(1)
        eb.materials = [Material("char_eye_white", "#eee8e0", roughness=0.25, smooth=True),
                        Material("char_iris", cols["eye"], roughness=0.2, smooth=True),
                        Material("char_pupil", "#0c0b0b", roughness=0.15, smooth=True)]
        eb.fm = np.where(fz > 0.93, 2, np.where(fz > 0.78, 1, 0))
        eye_parts.append(eb)
    out = merge(m, *eye_parts, name=name or archetype)
    from .mesh import vertex_normals
    vn = vertex_normals(out)
    vn[:len(m.v)] = m.vn
    out.vn = vn
    out.smooth = True

    # ---- held prop (rigid on the right hand)
    held_mesh = None
    if held:
        from . import catalog as CAT
        if held not in CAT.PROPS:
            raise ValueError("unknown held prop %r" % held)
        held_mesh = _place_held(CAT.PROPS[held](palette=palette) if palette is not None else CAT.PROPS[held](), j, info)
        nv0 = len(out.v)
        out2 = merge(out, held_mesh, name=out.name)
        vn2 = vertex_normals(out2)
        vn2[:nv0] = out.vn
        out2.vn, out2.smooth = vn2, True
        held_range = (nv0, len(out2.v))
        out = out2
    else:
        held_range = None

    # ---- skin weights
    joints, weights = _weights(out, field, j, info, len(m.v), len(out.v) if held_range is None else held_range[0], held_range)
    out.skin = {"bones": [b for b, _ in BONES], "parents": [BONE_INDEX[p] if p else -1 for _, p in BONES],
                "joints_pos": np.array([j[b] for b, _ in BONES]), "joints": joints, "weights": weights}
    out.anims = {a: _clip(a, j, info) for a in (anims or ())}
    out.character = {"archetype": archetype, "body": body, "build": build, "style": style, "height": H,
                     "colors": {k: v for k, v in cols.items()}, "cell": cell}
    return out


def _place_held(pm, j, info):
    """Put a prop in the right hand: grip at the palm, pointing forward-up like a held weapon."""
    from .export3d import clean_mesh
    pm = clean_mesh(pm)
    lo, hi = pm.bounds()
    size = float(max(hi - lo))
    H = info["H"]
    target = 0.62 * H if size > 0.5 * H else size
    pm.scale(target / max(size, 1e-6))
    lo, hi = pm.bounds()
    # grip near the bottom 18% of the prop
    grip = np.array([(lo[0] + hi[0]) / 2, lo[1] + (hi[1] - lo[1]) * 0.18, (lo[2] + hi[2]) / 2])
    pm.translate(*(-grip))
    tip = np.array([0.0, -0.45, 1.0])        # held low, tip forward
    tip /= np.linalg.norm(tip)
    pm.transform(S.basis(tip).T)
    hand = j["RightHand"] + info["arm_dir"]["Right"] * 0.045 * H + np.array([0, 0, 0.012 * H])
    pm.translate(*hand)
    for mt in pm.materials:
        mt.smooth = False
    return pm


def _weights(mesh, field, j, info, n_body, n_skin_end, held_range):
    """4 bone influences per vertex from part distances (smooth falloff), sides kept apart."""
    H = info["H"]
    nv = len(mesh.v)
    joints = np.zeros((nv, 4), np.uint16)
    weights = np.zeros((nv, 4), np.float32)
    P = mesh.v
    sig = 0.022 * H
    bone_parts = {}
    for name, pt in field.parts.items():
        bone_parts.setdefault(pt.bone, []).append(name)
    nb = len(BONES)
    W = np.zeros((nv, nb))
    pts = P[:n_skin_end]
    for b, names in bone_parts.items():
        d = None
        for nm in names:
            x = field.part(nm, pts)
            d = x if d is None else np.minimum(d, x)
        w = np.exp(-(np.maximum(d, 0) / sig) ** 2) * (d < sig * 3.5)
        W[:n_skin_end, BONE_INDEX[b]] = w
    # clothing far from skin (capes, robes, hoods): fall back to the nearest segment
    x = pts[:, 0]
    for b, _ in BONES:
        if b.startswith("Left"):
            W[:n_skin_end, BONE_INDEX[b]] *= np.clip((x + 0.001 * H) / (0.008 * H), 0, 1)
        elif b.startswith("Right"):
            W[:n_skin_end, BONE_INDEX[b]] *= np.clip((-x + 0.001 * H) / (0.008 * H), 0, 1)
    # the middle band (crotch, spine line) follows the hips/spine instead of stretching between legs
    # (below the crotch each side belongs to its own leg; a centre band is shared by the hips)
    mid = np.abs(x) < 0.006 * H
    low = (pts[:, 1] < j["Hips"][1]) & (pts[:, 1] > j["Hips"][1] - 0.06 * H)
    W[:n_skin_end][mid & low, BONE_INDEX["Hips"]] += 0.35
    # skirts, robes and tabards hang from the hips and follow both legs softly, so they swing
    # instead of tearing apart along the middle when the legs move
    if info.get("skirt"):
        sk_fn, hem, top_y = info["skirt"]
        y = pts[:, 1]
        on = (np.abs(sk_fn(None, pts)) < 0.02 * H) & (y < top_y) & (y > hem - 0.01 * H)
        if on.any():
            t = np.clip((top_y - y[on]) / max(top_y - hem, 1e-6), 0, 1)
            wl = 1.0 / (1.0 + np.exp(-x[on] / (0.045 * H)))
            w_leg = 0.2 + 0.5 * t
            rows = np.nonzero(on)[0]
            W[rows] = 0.0
            W[rows, BONE_INDEX["Hips"]] = 1.0 - w_leg
            W[rows, BONE_INDEX["LeftUpperLeg"]] = w_leg * wl
            W[rows, BONE_INDEX["RightUpperLeg"]] = w_leg * (1.0 - wl)
    empty = W[:n_skin_end].sum(1) < 1e-3
    if empty.any():
        segs = []
        for b, parent in BONES:
            kids = [c for c, pp in BONES if pp == b]
            end = j[kids[0]] if kids else j[b] + np.array([0, 0.08 * H, 0])
            segs.append((j[b], end))
        q = pts[empty]
        dd = np.stack([np.linalg.norm(q - (a + np.clip(((q - a) @ (e - a)) / max((e - a) @ (e - a), 1e-9), 0, 1)[:, None]
                                            * (e - a)), axis=1) for a, e in segs], 1)
        for b, _ in BONES:
            if b.startswith("Left"):
                dd[:, BONE_INDEX[b]] += 1e3 * (q[:, 0] < -0.015 * H)
            elif b.startswith("Right"):
                dd[:, BONE_INDEX[b]] += 1e3 * (q[:, 0] > 0.015 * H)
        nearest = dd.argmin(1)
        sub = np.zeros((len(q), nb))
        sub[np.arange(len(q)), nearest] = 1.0
        W[:n_skin_end][empty] = sub
        W[np.nonzero(empty)[0]] = sub
    # eyes -> head
    W[n_body:n_skin_end] = 0
    W[n_body:n_skin_end, BONE_INDEX["Head"]] = 1.0
    if held_range:
        W[held_range[0]:held_range[1]] = 0
        W[held_range[0]:held_range[1], BONE_INDEX["RightHand"]] = 1.0
    top = np.argsort(-W, axis=1)[:, :4]
    tw = np.take_along_axis(W, top, 1)
    tw = tw / np.maximum(tw.sum(1, keepdims=True), 1e-9)
    tw[tw.sum(1) < 0.5] = (1, 0, 0, 0)
    joints[:] = top.astype(np.uint16)
    weights[:] = tw.astype(np.float32)
    weights[:, 0] += 1.0 - weights.sum(1)
    return joints, weights


# =============================================================== animation ==

def _qaxis(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    h = math.radians(deg) / 2
    return np.array([*(a * math.sin(h)), math.cos(h)])


def _qmul(q1, q2):
    x1, y1, z1, w1 = q1
    x2, y2, z2, w2 = q2
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def _clip(name, j, info):
    """Keyframes {bone: {"rotation": (times, quats), "translation": (times, vec3)}} for a looping clip."""
    H = info["H"]
    if name == "idle":
        dur, n = 2.4, 25
    elif name == "walk":
        dur, n = 1.0, 25
    elif name == "run":
        dur, n = 0.66, 21
    else:
        raise ValueError("unknown clip %r (idle, walk, run)" % name)
    ts = np.linspace(0, dur, n)
    tracks = {}

    def rot(bone, fn):
        qs = []
        for t in ts:
            ph = 2 * math.pi * t / dur
            q = np.array([0, 0, 0, 1.0])
            for axis, deg in fn(ph):
                q = _qmul(q, _qaxis(axis, deg))
            qs.append(q / np.linalg.norm(q))
        tracks.setdefault(bone, {})["rotation"] = (ts.copy(), np.array(qs))

    hip0 = j["Hips"]
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    if name == "idle":
        rot("Chest", lambda ph: [(X, 1.6 * math.sin(ph))])
        rot("UpperChest", lambda ph: [(X, -0.8 * math.sin(ph))])
        rot("Head", lambda ph: [(Y, 3.0 * math.sin(ph * 0.5)), (X, 1.0 * math.sin(ph + 1))])
        rot("Hips", lambda ph: [(Z, 1.2 * math.sin(ph * 0.5))])
        for side, sx in (("Left", 1), ("Right", -1)):
            rot(side + "UpperArm", lambda ph, sx=sx: [(Z, sx * (-28 + 1.5 * math.sin(ph))), (X, -3)])
            rot(side + "LowerArm", lambda ph: [(X, -12 - 2 * math.sin(ph))])
        tracks.setdefault("Hips", {})["translation"] = (ts.copy(), np.array(
            [hip0 + (0.004 * H * math.sin(2 * math.pi * t / dur * 0.5), -0.002 * H * (1 + math.sin(2 * math.pi * t / dur)), 0)
             for t in ts]))
        return {"duration": dur, "tracks": tracks}
    amp = 1.0 if name == "walk" else 1.55
    lean = 0.0 if name == "walk" else 9.0
    for side, s0 in (("Left", 0.0), ("Right", math.pi)):
        rot(side + "UpperLeg", lambda ph, s0=s0: [(X, -26 * amp * math.sin(ph + s0) - (6 if name == "run" else 0))])
        rot(side + "LowerLeg", lambda ph, s0=s0: [(X, (8 + 34 * amp * max(0.0, math.sin(ph + s0 + 1.9)) +
                                                       10 * max(0.0, -math.sin(ph + s0))) * (1.0 if name == "walk" else 1.4))])
        rot(side + "Foot", lambda ph, s0=s0: [(X, -12 * math.sin(ph + s0 + 0.5) * amp)])
        sx = 1 if side == "Left" else -1
        elbow = 18 if name == "walk" else 78
        rot(side + "UpperArm", lambda ph, s0=s0, sx=sx: [(Z, sx * -32), (X, 24 * amp * math.sin(ph + s0))])
        rot(side + "LowerArm", lambda ph, s0=s0, e=elbow: [(X, -(e + 8 * math.sin(ph + s0 + 0.6)))])
    rot("Spine", lambda ph: [(X, lean * 0.5), (Y, -5 * amp * math.sin(ph))])
    rot("Chest", lambda ph: [(X, lean * 0.5), (Y, -4 * amp * math.sin(ph))])
    rot("Hips", lambda ph: [(Y, 6 * amp * math.sin(ph)), (Z, 2.5 * math.sin(ph))])
    rot("Head", lambda ph: [(X, -lean * 0.6), (Y, 3 * math.sin(ph))])
    tracks.setdefault("Hips", {})["translation"] = (ts.copy(), np.array(
        [hip0 + (0, -0.012 * H * amp + 0.012 * H * amp * abs(math.cos(2 * math.pi * t / dur)), 0) for t in ts]))
    return {"duration": dur, "tracks": tracks}


def _qrot(q, v):
    x, y, z, w = q
    u = np.array([x, y, z])
    return v + 2 * np.cross(u, np.cross(u, v) + w * v)


def _qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _sample(track, t):
    times, vals = track
    t = t % times[-1] if times[-1] > 0 else 0
    i = int(np.searchsorted(times, t, side="right") - 1)
    i = max(0, min(i, len(times) - 2))
    a = (t - times[i]) / max(times[i + 1] - times[i], 1e-9)
    v = vals[i] * (1 - a) + vals[i + 1] * a
    if len(v) == 4:
        v = v / np.linalg.norm(v)
    return v


def pose(mesh, clip="walk", t=0.0):
    """Return a posed copy of a rigged character at time t (seconds, or fraction 0-1 if < 1 and clip short)."""
    sk = mesh.skin
    an = mesh.anims[clip]
    tt = t * an["duration"] if 0 <= t <= 1 else t
    rest = sk["joints_pos"]
    parents = sk["parents"]
    nb = len(rest)
    G_R = [None] * nb
    G_T = [None] * nb
    for b in range(nb):
        name = sk["bones"][b]
        tr = an["tracks"].get(name, {})
        q = _sample(tr["rotation"], tt) if "rotation" in tr else np.array([0, 0, 0, 1.0])
        local_t = rest[b] - (rest[parents[b]] if parents[b] >= 0 else 0)
        if "translation" in tr:
            local_t = _sample(tr["translation"], tt) - (rest[parents[b]] if parents[b] >= 0 else 0)
        Rl = _qmat(q)
        if parents[b] < 0:
            G_R[b], G_T[b] = Rl, local_t
        else:
            pR, pT = G_R[parents[b]], G_T[parents[b]]
            G_R[b], G_T[b] = pR @ Rl, pT + pR @ local_t
    # skinning matrices: M_b = G_b * inverse(bind_b), bind = translation(rest)
    v = mesh.v
    out = np.zeros_like(v)
    nrm = np.zeros_like(v)
    vn = mesh.vn if mesh.vn is not None else None
    for k in range(4):
        jj = sk["joints"][:, k].astype(int)
        w = sk["weights"][:, k][:, None]
        for b in np.unique(jj):
            sel = jj == b
            if not sel.any():
                continue
            Rb, Tb = G_R[b], G_T[b]
            pv = (v[sel] - rest[b]) @ Rb.T + Tb
            out[sel] += w[sel] * pv
            if vn is not None:
                nrm[sel] += w[sel] * (vn[sel] @ Rb.T)
    pm = Mesh(out, mesh.f.copy(), 0, list(mesh.materials), mesh.name)
    pm.fm = mesh.fm.copy()
    pm.smooth = mesh.smooth
    pm.vn = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12) if vn is not None else None
    return pm


def walk_sheet(mesh, clip="walk", frames=8, directions=1, size=128, **kw):
    """Sprite frames of a clip: list (per direction) of lists of RGBA images."""
    from . import render as R
    rows = []
    for d in range(directions):
        yaw = 35 + d * 360.0 / directions
        row = []
        for i in range(frames):
            pm = pose(mesh, clip, i / float(frames))
            row.append(R.render(pm, size, yaw=yaw, **kw))
        rows.append(row)
    return rows


# clip -> (frames, ground speed in m/s at 1.75 m height); the frame rate follows the clip length
GAME_FRAMES = {"idle": (6, 0.0), "walk": (12, 1.45), "run": (10, 3.9)}


def animation_frames(mesh, clips=("idle", "walk", "run"), frames=None):
    """Posed copies of a rigged character for engines that play mesh flipbooks (the Unity
    GameKit importer does). Returns {"clips": {clip: [Mesh]}, "fps": {clip: fps},
    "speed": {clip: m/s}, "height": m}. Build the character at a coarse cell (e.g.
    cell=0.036, ~15k triangles) first: every frame is a full mesh."""
    out = {"clips": {}, "fps": {}, "speed": {}}
    lo, hi = mesh.bounds()
    H = float(hi[1] - lo[1])
    for c in clips:
        if c not in (mesh.anims or {}):
            continue
        n = int((frames or {}).get(c, GAME_FRAMES.get(c, (8, 0.0))[0]))
        dur = float(mesh.anims[c]["duration"])
        fr = []
        for i in range(n):
            pm = pose(mesh, c, i / float(n))
            pm.name = "%s_%s_%02d" % (mesh.name, c, i)
            fr.append(pm)
        out["clips"][c] = fr
        out["fps"][c] = n / dur
        out["speed"][c] = GAME_FRAMES.get(c, (0, 0.0))[1] * H / 1.75
    out["height"] = H
    return out
