"""Ready-made low-poly game props built from mesh primitives.

Every prop takes colours as hex or palette keys (pass palette=Palette(...)
from gamekit) and returns a Mesh with named materials, pivot at the base
centre, roughly 1 unit = 1 metre. Sizes are typical defaults; scale freely.
"""
import math
import random

import numpy as np

from .mesh import (Material, Mesh, merge, lathe, cylinder, cone, icosphere, uv_sphere, capsule, torus, tube,
                   catmull, box, extrude, wedge, stairs, plane, disc, gear_outline, rounded_rect_outline,
                   ngon_outline, leaf_outline, jitter, star_outline, heart_outline, quad as _quad)


_DEFAULT = None

# Semantic colours used by the genre prop libraries. A palette key with the same
# name wins; otherwise these neutral, natural values are used so any genre prop
# still works with any palette (candy, forest, ...).
SEMANTIC = {
    "wood": "#A9744A", "wood_dark": "#6E4A2E", "bark": "#6B4A32", "leaf": "#4E9B58", "leaf_dark": "#2F6B42",
    "grass": "#6BBF59", "dirt": "#7A5638", "soil": "#5A3B28", "moss": "#7D9A4E", "stone": "#8D939E",
    "stone_dark": "#5C626E", "stone_light": "#C4C8CE", "metal": "#8C939E", "steel": "#AEB6C2",
    "iron": "#4A4F5A", "gold": "#F2B632", "glow": "#FFD46B", "ember": "#FF7A2E", "arcane": "#9B5CFF",
    "water": "#3DA5D9", "ice": "#A9E4FF", "sand": "#E2C48A", "cream": "#F2E8D5", "canvas": "#D9C7A3",
    "leather": "#7B4A2D", "parchment": "#E9D9B8", "rust": "#8B4A2B", "bone": "#DDD6C2", "blood": "#8E1B2A",
    "hazard": "#F2C230", "olive": "#5E6B45", "concrete": "#9A9A98", "gunmetal": "#3E4450",
    "neon_pink": "#FF3CF2", "neon_cyan": "#00F0FF", "neon_purple": "#B026FF", "glass": "#BFE9F5",
    "rope": "#C2A36B", "wax": "#F2E3C6", "terracotta": "#C8674B", "navy": "#27354F", "rust_dark": "#5A2E1E",
    "dark": "#1B1D26", "void": "#0B0C12", "smoke": "#3A3F4B",
}


def _c(color, palette):
    """Palette key or hex -> hex.

    Resolution order: the given palette's colours/UI -> semantic 3D colours (wood,
    stone, glow, ...) -> the 'candy' palette for the classic 2D colour names.
    """
    global _DEFAULT
    if isinstance(color, str) and not color.startswith("#"):
        if palette is not None:
            if color in getattr(palette, "colors", {}):
                return palette.colors[color]
            if color in getattr(palette, "ui", {}):
                return palette.ui[color]
        if color in SEMANTIC:
            return SEMANTIC[color]
        if palette is None:
            if _DEFAULT is None:
                from gamekit.palette import Palette
                _DEFAULT = Palette("candy")
            palette = _DEFAULT
        return palette[color]
    return color


def _m(mesh, name, color, palette=None, **kw):
    mesh.materials = [Material(name, _c(color, palette), **kw)]
    mesh.set_material(0)
    return mesh


def _fx(mesh, name, color, palette=None, alpha=0.5, strength=3.0):
    """Additive FX material: drawn as a glow in cinematic renders, emissive + transparent in engines."""
    col = _c(color, palette)
    mesh.materials = [Material(name, col, roughness=0.3, metallic=0.0, emissive=col,
                               emissive_strength=strength, alpha=alpha, unlit=True, double_sided=True)]
    mesh.set_material(0)
    return mesh


def _shade(color, k):
    from gamekit.palette import darken, lighten, rgb_to_hex
    if isinstance(color, str) and not color.startswith("#"):
        color = _c(color, None)
    return rgb_to_hex(darken(color, k) if k > 0 else lighten(color, -k))


def _rot_one(mesh, rot):
    if rot is None:
        return mesh
    if isinstance(rot, tuple) and len(rot) == 2 and isinstance(rot[0], str) and rot[0] in "xyz":
        return mesh.rotate(rot[0], rot[1])
    for axis, deg in rot:
        mesh.rotate(axis, deg)
    return mesh


class Kit:
    """Compact mesh builder used by the genre prop libraries.

    Every method adds one material-colored part to the kit and returns the kit,
    so props read as a parts list and end with `k.merge("name")`.

        k = Kit(palette)
        k.box("body", "wood", 1, 0.6, 0.7, at=(0, 0.2, 0), bevel=0.03)
        k.cyl("post", "iron", 0.05, 1.2, at=(0, 0.6, 0), seg=8)
        mesh = k.merge("thing")
    """

    def __init__(self, palette=None):
        self.pal = palette
        self.parts = []

    # -- colours --
    def col(self, color):
        return _c(color, self.pal)

    def shade(self, color, k):
        return _shade(self.col(color), k)

    # -- low level --
    def _place(self, mesh, at, rot, scale):
        if scale is not None:
            mesh.scale(*(scale if isinstance(scale, (list, tuple)) else [scale]))
        _rot_one(mesh, rot)
        if at is not None and tuple(at) != (0, 0, 0):
            mesh.translate(*at)
        return mesh

    def add(self, mesh, mat, color, at=(0, 0, 0), rot=None, scale=None, **mkw):
        self.parts.append(_m(self._place(mesh, at, rot, scale), mat, color, self.pal, **mkw))
        return self

    def fx(self, mesh, mat, color, at=(0, 0, 0), rot=None, scale=None, alpha=0.5, strength=3.0):
        self.parts.append(_fx(self._place(mesh, at, rot, scale), mat, color, self.pal, alpha=alpha, strength=strength))
        return self

    def raw(self, mesh):
        """Append an already-materialed mesh."""
        self.parts.append(mesh)
        return self

    # -- primitives --
    def box(self, mat, color, w, h, d, at=(0, 0, 0), rot=None, bevel=0.0, center=False, **mkw):
        """Box with its base at y=0 (or centred on `at` when center=True, handy with rot)."""
        m = box(w, h, d, bevel)
        if center:
            m.translate(0, -h / 2, 0)
        return self.add(m, mat, color, at=at, rot=rot, **mkw)

    def cyl(self, mat, color, r, h, at=(0, 0, 0), rot=None, seg=12, bevel=0.0, center=False, **mkw):
        """Cylinder. By default `at` is the centre of the bottom cap (y = at[1] .. at[1] + h);
        with center=True the cylinder is centred on `at` (handy with rot: at is the midpoint)."""
        m = cylinder(r, h, seg, bevel)
        if center:
            m.translate(0, -h / 2, 0)
        return self.add(m, mat, color, at=at, rot=rot, **mkw)

    def rod(self, mat, color, r, length, at=(0, 0, 0), axis="y", seg=8, bevel=0.0, rot=None, **mkw):
        """Centred rod along +X/+Y/+Z whose midpoint is `at`; `rot` then turns it around its centre."""
        base = {"x": ("z", -90), "y": None, "z": ("x", 90)}[axis]
        if rot is not None:
            rots = ([base] if base else []) + ([(rot[0], rot[1])] if isinstance(rot, tuple) and isinstance(rot[0], str) else list(rot))
        else:
            rots = base
        return self.cyl(mat, color, r, length, at=at, rot=rots, seg=seg, bevel=bevel, center=True, **mkw)

    def cone(self, mat, color, r, h, at=(0, 0, 0), rot=None, seg=10, center=False, **mkw):
        """Cone with its base at `at` and the tip at `at` + h along the (rotated) +Y axis."""
        m = cone(r, h, seg)
        if center:
            m.translate(0, -h / 2, 0)
        return self.add(m, mat, color, at=at, rot=rot, **mkw)

    def sphere(self, mat, color, r, at=(0, 0, 0), subdiv=1, scale=None, rot=None, **mkw):
        """Icosphere centred on its origin, then translated to `at`."""
        return self.add(icosphere(r, subdiv), mat, color, at=at, rot=rot, scale=scale, **mkw)

    def ball(self, mat, color, r, at=(0, 0, 0), seg=12, rings=8, scale=None, **mkw):
        """Smooth sphere with its base at `at` (y = at[1])."""
        return self.add(uv_sphere(r, seg, rings), mat, color, at=at, scale=scale, **mkw)

    def lathe(self, mat, color, profile, at=(0, 0, 0), rot=None, seg=12, phase=0.0, scale=None, **mkw):
        return self.add(lathe(profile, seg, phase=phase), mat, color, at=at, rot=rot, scale=scale, **mkw)

    def prism(self, mat, color, outline, depth, at=(0, 0, 0), rot=None, bevel=0.0, scale=None, **mkw):
        return self.add(extrude(outline, depth, bevel), mat, color, at=at, rot=rot, scale=scale, **mkw)

    def gable(self, mat, color, ridge_y, eave_y, half_span, length, thick=0.1, along="z", eave=0.06,
              ridge=None, at=(0, 0, 0), **mkw):
        """Gap-free gable roof: two sloped slabs that share the ridge line exactly (no light
        leaks at the top) plus an optional ridge cap colour. ``length`` is the full roof length
        along ``along`` ("z" or "x"); ``at`` offsets the whole roof."""
        slope = (ridge_y - eave_y) / half_span
        tv = thick * math.hypot(1.0, slope)
        xe = half_span + eave
        ye = ridge_y - slope * xe
        rot = None if along == "z" else ("y", 90)
        for s in (-1, 1):
            q = [(0.0, ridge_y), (s * xe, ye), (s * xe, ye + tv), (0.0, ridge_y + tv)]
            self.prism(mat, color, q, length, at=at, rot=rot, bevel=min(0.015, thick * 0.2), **mkw)
        if ridge is not None:
            c = min(0.2, half_span * 0.3)
            yb = ridge_y + tv - slope * c / 2
            self.prism(mat + "_ridge", ridge, [(-c / 2, yb), (0.0, ridge_y + tv + 0.05 * thick / 0.1),
                                               (c / 2, yb), (c / 2, yb - thick * 0.4), (-c / 2, yb - thick * 0.4)],
                       length + 0.04, at=at, rot=rot, bevel=0.01)
        return self

    def tube(self, mat, color, path, r=0.05, seg=6, smooth=0, caps=True, at=(0, 0, 0), **mkw):
        pts = catmull(path, smooth) if smooth else path
        return self.add(tube(pts, r, seg, caps), mat, color, at=at, **mkw)

    def torus(self, mat, color, R, r, at=(0, 0, 0), rot=None, seg_major=14, seg_minor=6, scale=None, **mkw):
        return self.add(torus(R, r, seg_major, seg_minor), mat, color, at=at, rot=rot, scale=scale, **mkw)

    def wedge(self, mat, color, w, h, d, at=(0, 0, 0), rot=None, **mkw):
        return self.add(wedge(w, h, d), mat, color, at=at, rot=rot, **mkw)

    def quad(self, mat, color, pts, **mkw):
        return self.add(_quad(*pts), mat, color, **mkw)

    def stairs(self, mat, color, w, h, d, steps=5, at=(0, 0, 0), rot=None, **mkw):
        return self.add(stairs(w, h, d, steps), mat, color, at=at, rot=rot, **mkw)

    def merge(self, name):
        return merge(*self.parts, name=name)


def add_flame(k, at=(0, 0, 0), height=0.5, width=0.17, lean=0.0, outer="ember", mid="glow", core="cream",
              strength=2.6, seg=7):
    """Stylised 3-lobe emissive flame (solid geometry: looks the same in every engine + blooms in render)."""
    x, y, z = at

    def lobe(mat, color, r, h, dx, dz, s, ln):
        col = k.col(color)
        k.cone(mat, color, r, h, at=(x + dx, y, z + dz), rot=("z", ln), seg=seg, roughness=0.35,
               emissive=col, emissive_strength=s)

    lobe("flame_outer", outer, width, height, 0.0, 0.0, strength, lean)
    lobe("flame_mid", mid, width * 0.66, height * 0.64, 0.0, width * 0.5, strength * 1.5, lean * 1.2)
    lobe("flame_core", core, width * 0.42, height * 0.46, width * 0.2, width * 0.55, strength * 2.0, lean * 1.6)


def add_halo(k, at=(0, 0, 0), radius=0.5, color="glow", alpha=0.32, vertical=True, strength=2.2):
    """Additive glow without any texture: three concentric octagonal discs per card.

    The stacked layers give a falloff from a bright core to a faint rim (rim = alpha,
    middle = 2x, core = 3x) so the glow reads as a soft orb in every engine instead of
    a flat square, and cinematic renders blur it further. `vertical=True` adds a second
    crossed card so the glow works from every camera angle.
    """
    x, y, z = at
    r = radius
    layer = alpha * 0.62
    for frac in (1.0, 0.68, 0.40):
        rr = r * frac
        card = disc(rr, 8).rotate("z", 22.5).rotate("x", 90).translate(x, y, z)
        k.fx(card, "fx_halo", color, alpha=layer, strength=strength)
        if vertical:
            side = disc(rr, 8).rotate("z", 22.5).rotate("z", 90).translate(x, y, z)
            k.fx(side, "fx_halo", color, alpha=layer, strength=strength)


# ------------------------------------------------------------ puzzle ----

def block(color="red", size=1.0, bevel=0.12, palette=None, name=None):
    """Chamfered cube for 3D block / match games."""
    c = _c(color, palette)
    m = box(size, size, size, bevel=size * bevel, name=name or "block")
    return _m(m, "block_%s" % str(color).lstrip("#"), c, roughness=0.35)


def gem(color="blue", size=0.6, facets=8, palette=None):
    c = _c(color, palette)
    r, h = size / 2, size
    m = lathe([(0, 0), (r, h * 0.58), (r * 0.62, h * 0.82), (0, h * 0.82)], facets, "gem", phase=180 / facets)
    return _m(m, "gem_%s" % color, c, roughness=0.15, metallic=0.1)


def coin(color="yellow", radius=0.35, thickness=0.07, palette=None, mark="star"):
    """Standing coin facing +Z with an embossed mark."""
    c = _c(color, palette)
    t, R = thickness, radius
    f = t * 0.32                     # recessed face, raised rim
    prof = [(0, -f), (R * 0.8, -f), (R * 0.8, -t / 2), (R * 0.92, -t / 2), (R, -t * 0.25), (R, t * 0.25),
            (R * 0.92, t / 2), (R * 0.8, t / 2), (R * 0.8, f), (0, f)]
    body = lathe(prof, 24, "coin").rotate("x", 90)
    _m(body, "coin_%s" % str(color).lstrip("#"), c, roughness=0.3, metallic=0.9)
    parts = [body]
    if mark:
        outline = star_outline(R * 0.5) if mark == "star" else heart_outline(R * 0.55)
        for z in (1, -1):
            e = extrude(outline, t * 0.3, bevel=t * 0.08).translate(0, 0, z * f)
            parts.append(_m(e, "coin_mark", _shade(c, -0.2), roughness=0.25, metallic=0.9))
    m = merge(*parts, name="coin")
    return m.translate(0, R + 0.02, 0)


def star3d(color="yellow", size=0.8, depth=0.22, palette=None):
    m = extrude(star_outline(size / 2), depth, bevel=depth * 0.3, name="star")
    m.to_floor()
    return _m(m, "star_%s" % color, _c(color, palette), roughness=0.35)


def heart3d(color="red", size=0.8, depth=0.25, palette=None):
    m = extrude(heart_outline(size / 2), depth, bevel=depth * 0.3, name="heart")
    m.to_floor()
    return _m(m, "heart_%s" % color, _c(color, palette), roughness=0.35)


# ------------------------------------------------------------- props ----

def crate(size=1.0, wood="#B9824A", frame=None, palette=None):
    wood = _c(wood, palette)
    frame = _c(frame, palette) if frame else _shade(wood, 0.28)
    s = size
    body = _m(box(s * 0.94, s * 0.94, s * 0.94, bevel=s * 0.02).translate(0, s * 0.03, 0), "crate_wood", wood)
    parts = [body]
    b = s * 0.12
    for ax in range(3):
        for su in (-1, 1):
            for sv in (-1, 1):
                dims = [b, b, b]
                dims[ax] = s
                e = box(*dims, bevel=b * 0.15)
                pos = [0.0, 0.0, 0.0]
                others = [i for i in range(3) if i != ax]
                pos[others[0]] = su * (s - b) / 2
                pos[others[1]] = sv * (s - b) / 2
                e.translate(pos[0], pos[1] - dims[1] / 2 + s / 2, pos[2])
                parts.append(_m(e, "crate_frame", frame))
    return merge(*parts, name="crate")


def barrel(height=1.0, radius=0.38, wood="#A86F3D", metal="#5E6470", palette=None, segments=12):
    wood, metal = _c(wood, palette), _c(metal, palette)
    h, r = height, radius
    prof = [(0, 0), (r * 0.82, 0)]
    for k in range(1, 8):
        y = h * k / 8
        prof.append((r * (0.82 + 0.18 * math.sin(math.pi * y / h)), y))
    prof += [(r * 0.82, h), (r * 0.7, h * 0.97), (0, h * 0.97)]
    body = _m(lathe(prof, segments, "barrel"), "barrel_wood", wood)
    parts = [body]
    for yy in (0.18, 0.82):
        y = h * yy
        rr = r * (0.82 + 0.18 * math.sin(math.pi * yy)) + 0.012
        band = cylinder(rr, h * 0.06, segments).translate(0, y - h * 0.03, 0)
        parts.append(_m(band, "barrel_metal", metal, roughness=0.4, metallic=0.8))
    return merge(*parts, name="barrel")


def rock(size=1.0, color="#8A8F99", seed=3, palette=None, detail=1):
    rnd = random.Random(seed)
    m = icosphere(size / 2, detail)
    jitter(m, size * 0.09, seed=seed, keep_floor=False)
    m.scale(rnd.uniform(0.9, 1.25), rnd.uniform(0.55, 0.8), rnd.uniform(0.85, 1.15))
    m.rotate("y", rnd.uniform(0, 360))
    lo = m.v[:, 1].min()
    m.v[:, 1] = np.maximum(m.v[:, 1], lo + size * 0.12)    # flatten the bottom so it sits on the ground
    m.drop_degenerate().to_floor()
    return _m(m, "rock", _c(color, palette), roughness=0.95)


def pine_tree(height=2.0, leaves="#3F8F5A", trunk="#7A5232", palette=None, tiers=3, seed=1):
    leaves, trunk = _c(leaves, palette), _c(trunk, palette)
    h = height
    parts = [_m(cylinder(h * 0.06, h * 0.3, 7), "tree_trunk", trunk)]
    for i in range(tiers):
        k = i / max(1, tiers - 1)
        r = h * (0.34 - 0.13 * k)
        c = cone(r, h * 0.4, 8).translate(0, h * (0.2 + 0.36 * k), 0).rotate("y", 17 * i)
        jitter(c, h * 0.015, seed=seed + i)
        parts.append(_m(c, "tree_leaves", _shade(leaves, -0.06 * i)))
    return merge(*parts, name="pine_tree")


def round_tree(height=2.0, leaves="#4FA868", trunk="#7A5232", palette=None, seed=2):
    leaves, trunk = _c(leaves, palette), _c(trunk, palette)
    rnd = random.Random(seed)
    h = height
    parts = [_m(cylinder(h * 0.07, h * 0.5, 7), "tree_trunk", trunk)]
    for k in range(4):
        r = h * rnd.uniform(0.2, 0.28)
        s = icosphere(r, 1)
        jitter(s, r * 0.12, seed=seed + k, keep_floor=False)
        a = k * 2.1
        s.translate(math.cos(a) * h * 0.12 * (k > 0), h * (0.62 + 0.08 * (k == 0)) + rnd.uniform(-0.04, 0.06) * h,
                    math.sin(a) * h * 0.12 * (k > 0))
        parts.append(_m(s, "tree_leaves", leaves))
    return merge(*parts, name="round_tree")


def mushroom(height=0.6, cap="red", stem="#F2E8D5", dots="#FFFFFF", palette=None):
    cap, stem, dots = _c(cap, palette), _c(stem, palette), _c(dots, palette)
    h = height
    st = lathe([(0, 0), (h * 0.14, 0), (h * 0.12, h * 0.5), (h * 0.1, h * 0.62), (0, h * 0.62)], 10, "stem")
    cp = lathe([(0, h * 0.5), (h * 0.46, h * 0.5), (h * 0.44, h * 0.62), (h * 0.34, h * 0.82),
                (h * 0.16, h * 0.96), (0, h)], 12, "cap")
    parts = [_m(st, "mushroom_stem", stem), _m(cp, "mushroom_cap", cap, roughness=0.6)]
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        d = icosphere(h * 0.05, 0).scale(1, 0.5, 1)
        d.translate(math.cos(a) * h * 0.17, h * 0.95, math.sin(a) * h * 0.17)
        parts.append(_m(d, "mushroom_dots", dots))
    return merge(*parts, name="mushroom")


def platform(shape="hex", size=2.0, height=0.5, top="#6BBF59", side="#8C6A4A", palette=None):
    """Ground tile: grass top + dirt side. shape: hex | square | round."""
    top, side = _c(top, palette), _c(side, palette)
    seg = {"hex": 6, "square": 4, "round": 20}[shape]
    phase = 45 if shape == "square" else 0
    R = size / 2 / (math.cos(math.pi / 4) if shape == "square" else 1)
    base = lathe([(0, 0), (R * 0.94, 0), (R, height * 0.75), (0, height * 0.75)], seg, "platform", phase)
    grass = lathe([(0, height * 0.72), (R * 1.02, height * 0.72), (R * 1.02, height * 0.92),
                   (R * 0.97, height), (0, height)], seg, "platform_top", phase)
    return merge(_m(base, "platform_side", side), _m(grass, "platform_top", top), name="platform")


def fence(length=2.0, height=0.8, wood="#C08A55", palette=None, posts=3):
    wood = _c(wood, palette)
    parts = []
    for i in range(posts):
        x = -length / 2 + length * i / (posts - 1)
        p = box(0.12, height, 0.12, bevel=0.015).translate(x, 0, 0)
        tip = cone(0.085, 0.1, 4).rotate("y", 45).translate(x, height, 0)
        parts += [_m(p, "fence_post", wood), _m(tip, "fence_post", wood)]
    for y in (0.3, 0.65):
        r = box(length + 0.1, 0.09, 0.05, bevel=0.01).translate(0, height * y, 0.07)
        parts.append(_m(r, "fence_rail", _shade(wood, 0.12)))
    return merge(*parts, name="fence")


def chest(size=0.9, wood="#9C6234", metal="yellow", palette=None):
    wood, metal = _c(wood, palette), _c(metal, palette)
    s = size
    body = box(s, s * 0.5, s * 0.62, bevel=s * 0.02)
    lid = box(s * 1.0, s * 0.24, s * 0.62, bevel=s * 0.1).translate(0, s * 0.5, 0)
    bands = []
    for x in (-0.33, 0.33):
        b = box(s * 0.08, s * 0.76, s * 0.65, bevel=s * 0.02).translate(x * s, 0, 0)
        bands.append(_m(b, "chest_metal", metal, roughness=0.3, metallic=0.9))
    lock = _m(box(s * 0.14, s * 0.16, s * 0.05, bevel=s * 0.01).translate(0, s * 0.38, s * 0.32),
              "chest_metal", metal, roughness=0.3, metallic=0.9)
    return merge(_m(body, "chest_wood", wood), _m(lid, "chest_wood", _shade(wood, -0.08)), *bands, lock,
                 name="chest")


PROPS = {
    "block": block, "gem": gem, "coin": coin, "star": star3d, "heart": heart3d, "crate": crate,
    "barrel": barrel, "rock": rock, "pine_tree": pine_tree, "round_tree": round_tree,
    "mushroom": mushroom, "platform": platform, "fence": fence, "chest": chest,
}
