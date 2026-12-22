"""Ready-made low-poly game props built from mesh primitives.

Every prop takes colours as hex or palette keys (pass palette=Palette(...)
from gamekit) and returns a Mesh with named materials, pivot at the base
centre, roughly 1 unit = 1 metre. Sizes are typical defaults; scale freely.
"""
import math
import random

import numpy as np

from .mesh import (Material, Mesh, merge, lathe, cylinder, cone, icosphere, box, extrude, jitter,
                   star_outline, heart_outline)


_DEFAULT = None


def _c(color, palette):
    """Palette key or hex -> hex. Without a palette, keys resolve in 'candy'."""
    global _DEFAULT
    if isinstance(color, str) and not color.startswith("#"):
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


def _shade(color, k):
    from gamekit.palette import darken, lighten, rgb_to_hex
    return rgb_to_hex(darken(color, k) if k > 0 else lighten(color, -k))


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
