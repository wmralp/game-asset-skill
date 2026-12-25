"""Hand-painted stylized look: bake painterly colour into a texture atlas.

The hand-painted style (think cosy RPG / mobile adventure art) carries almost
all of its lighting in the colour texture, not in the engine:
  * a soft warm key light from above, cool hue-shifted shadows,
  * values grouped into a few soft bands (reads clearly from far away),
  * bright, slightly broken highlights painted on convex edges ("edge wear"),
  * darker, saturated cavities in concave corners and near the ground,
  * visible brush strokes and colour blotches instead of photo detail,
  * unlit (or barely lit) shading in the engine so the paint stays as painted.

bake(mesh) gives every triangle its own patch in an atlas, rasterises each
texel's world position and normal, and paints it with the rules above. Noise
is sampled in world space, so neighbouring faces line up. The mesh comes back
with UVs, a texture and one material, ready for export3d, render and unity.
"""
import colorsys
import math

import numpy as np
from PIL import Image

from gamekit.palette import rgba

# ------------------------------------------------------------------ noise ---


def _hash(ix, iy, iz, seed):
    h = np.sin(ix * 127.1 + iy * 311.7 + iz * 74.7 + seed * 19.19) * 43758.5453
    return h - np.floor(h)


def vnoise3(p, seed=0):
    """Smooth value noise in 3D for points (N, 3); returns 0..1."""
    p = np.asarray(p, np.float64)
    i = np.floor(p)
    f = p - i
    u = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) *
                     (u[:, 2] if dz else 1 - u[:, 2]))
                out = out + w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out


def fbm3(p, octaves=3, seed=0):
    tot, amp, norm = 0, 1.0, 0
    for o in range(octaves):
        tot = tot + vnoise3(p * (2 ** o), seed + o) * amp
        norm += amp
        amp *= 0.5
    return tot / norm


# ------------------------------------------------------------------ colour --

def _hsv(c):
    r, g, b = [v / 255 for v in rgba(c)[:3]]
    return colorsys.rgb_to_hsv(r, g, b)


def _rgb(h, s, v):
    return np.array(colorsys.hsv_to_rgb(h % 1, min(1, max(0, s)), min(1, max(0, v))))


def paint_ramp(color, warm=0.03, cool=0.06):
    """Shadow / mid / light / highlight / cavity colours for one base colour.

    Light shifts toward yellow-orange, shadow toward blue-purple, and shadows
    gain saturation: the core trick of hand-painted colour.
    """
    h, s, v = _hsv(color)

    def toward(h0, target, k):
        d = ((target - h0 + 0.5) % 1) - 0.5
        return h0 + d * k
    return {
        "cavity": _rgb(toward(h, 0.70, cool * 3.5), s * 1.08 + 0.06, v * 0.45),
        "shadow": _rgb(toward(h, 0.68, cool * 2.5), s * 1.04 + 0.03, v * 0.64),
        "mid": _rgb(h, s, v),
        "light": _rgb(toward(h, 0.12, warm * 4), s * 0.85, v * 1.12 + 0.06),
        "highlight": _rgb(toward(h, 0.13, warm * 6), s * 0.45, min(1, v * 1.35 + 0.25)),
    }


STROKE_STYLES = {
    # name: (stroke stretch axis weight, stroke strength, blotch strength, edge width, highlight strength)
    "wood": (6.0, 0.16, 0.06, 0.030, 0.85),
    "stone": (1.6, 0.10, 0.12, 0.040, 0.75),
    "foliage": (1.0, 0.10, 0.16, 0.050, 0.55),
    "metal": (3.0, 0.08, 0.05, 0.020, 1.00),
    "gem": (1.0, 0.04, 0.04, 0.025, 1.00),
    "paint": (2.5, 0.09, 0.08, 0.030, 0.80),
}

KEYWORDS = [("wood", ("wood", "plank", "crate", "barrel_wood", "fence", "trunk", "stem", "chest_wood", "lid", "side")),
            ("stone", ("rock", "stone", "brick", "cobble")),
            ("foliage", ("leaves", "leaf", "grass", "top", "moss", "bush")),
            ("metal", ("metal", "coin", "band", "iron", "gold")),
            ("gem", ("gem", "crystal"))]


def style_for(material_name):
    n = material_name.lower()
    for style, keys in KEYWORDS:
        if any(k in n for k in keys):
            return style
    return "paint"


# --------------------------------------------------------------- geometry ---

def _edge_sharpness(mesh, n_face, cent):
    """Signed sharpness per face edge (M, 3): +1 convex crease, -1 concave, 0 smooth.

    Edge k of a face is the edge opposite vertex k.
    """
    key = np.round(mesh.v * 1e4).astype(np.int64)
    M = len(mesh.f)
    table = {}
    for fi in range(M):
        f = mesh.f[fi]
        for k in range(3):
            a, b = f[(k + 1) % 3], f[(k + 2) % 3]
            ka, kb = tuple(key[a]), tuple(key[b])
            e = (ka, kb) if ka < kb else (kb, ka)
            table.setdefault(e, []).append((fi, k))
    sharp = np.ones((M, 3))                 # open (boundary) edges count as convex
    for faces in table.values():
        if len(faces) < 2:
            continue
        (f1, k1), (f2, k2) = faces[0], faces[1]
        c = float(np.clip(n_face[f1] @ n_face[f2], -1, 1))
        ang = math.degrees(math.acos(c))
        s = float(np.clip((ang - 12) / 50, 0, 1))
        convex = (cent[f2] - cent[f1]) @ n_face[f1] < 1e-9
        val = s if convex else -s
        for f, k in faces:
            sharp[f, k] = val
    return sharp


def _corner_normals(mesh, n_face, area, angle=38):
    """Auto-smooth normals per face corner (M, 3, 3): faces closer than `angle` blend."""
    key = np.round(mesh.v * 1e4).astype(np.int64)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    vid = inv[mesh.f]                                   # welded vertex id per corner
    M = len(mesh.f)
    by_vertex = {}
    for fi in range(M):
        for k in range(3):
            by_vertex.setdefault(vid[fi, k], []).append(fi)
    cosl = math.cos(math.radians(angle))
    out = np.zeros((M, 3, 3))
    wn = n_face * area[:, None]
    for fi in range(M):
        for k in range(3):
            fs = by_vertex[vid[fi, k]]
            acc = np.zeros(3)
            for g in fs:
                if n_face[g] @ n_face[fi] >= cosl:
                    acc += wn[g]
            ln = np.linalg.norm(acc)
            out[fi, k] = acc / ln if ln > 1e-12 else n_face[fi]
    return out


# ---------------------------------------------------------------- packing ---
LADDER = [8, 10, 12, 14, 16, 20, 24, 28, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256]

def _pack(areas, atlas, density):
    """Give each face a half-cell. Returns (cell_px, pos (M,2), half (M,), fits)."""
    M = len(areas)
    want = np.sqrt(np.maximum(areas, 1e-9) * 2) * density
    ladder = np.array(LADDER)
    idx = np.clip(np.searchsorted(ladder, want), 0, len(ladder) - 1)
    sizes = ladder[idx]
    order = np.argsort(-sizes, kind="stable")
    pos = np.zeros((M, 2), int)
    half = np.zeros(M, int)
    cell_of = np.zeros(M, int)
    x = y = row_h = 0
    pending = {}
    for fi in order:
        s = sizes[fi]
        if s in pending:                    # pair with the waiting face of the same size
            other = pending.pop(s)
            pos[fi] = pos[other]
            half[fi] = 1
            cell_of[fi] = s
            continue
        if x + s > atlas:
            x, y, row_h = 0, y + row_h, 0
        if y + s > atlas:
            return sizes, pos, half, False
        pos[fi] = (x, y)
        cell_of[fi] = s
        pending[s] = fi
        x += s
        row_h = max(row_h, s)
    return sizes, pos, half, True


# ------------------------------------------------------------------- bake ---

def keeps_own_material(mat):
    """FX, glass and glowing parts stay as real materials (glow / blend in the engine)."""
    return bool(getattr(mat, "unlit", False)) or float(getattr(mat, "alpha", 1.0)) < 0.999 or bool(mat.emissive)


def _submesh(mesh, faces):
    from .mesh import Mesh
    used, inv = np.unique(mesh.f[faces].ravel(), return_inverse=True)
    sm = Mesh(mesh.v[used], np.asarray(inv).reshape(-1, 3), 0, list(mesh.materials), mesh.name)
    sm.fm = mesh.fm[faces].copy()
    return sm


def bake(mesh, atlas=1024, density=None, light=(-0.45, 0.85, 0.35), seed=7, edge_scale=1.0,
         bands=3, unlit=True, name=None, ground_dark=0.35, saturation=1.0):
    """Paint `mesh` in the hand-painted style.

    Returns a new Mesh with per-vertex .uv (0..1, top-left origin), .texture (PIL RGB
    atlas) and .tex_unlit. Material 0 is the painted atlas ("texture" == "painted");
    FX, glass and emissive parts keep their own materials after it (see
    keeps_own_material), so flames still glow and ice still blends in the engine."""
    from .mesh import Material, Mesh
    mats = mesh.materials or [Material("default", "#CCCCCC")]
    special = np.array([keeps_own_material(mats[int(k)]) if 0 <= int(k) < len(mats) else False for k in mesh.fm], bool)
    if not (~special).any():
        return mesh.copy()
    painted = _bake_core(_submesh(mesh, np.nonzero(~special)[0]) if special.any() else mesh, atlas, density, light,
                         seed, edge_scale, bands, unlit, name, ground_dark, saturation)
    if not special.any():
        return painted
    rest = _submesh(mesh, np.nonzero(special)[0])
    used = np.unique(rest.fm)
    remap = np.zeros(max(len(rest.materials), int(used.max()) + 1), np.int64)
    extra = []
    for k in used:
        remap[k] = 1 + len(extra)
        extra.append(rest.materials[int(k)])
    out = Mesh(np.vstack([painted.v, rest.v]), np.vstack([painted.f, rest.f + len(painted.v)]), 0,
               painted.materials + extra, painted.name)
    out.fm = np.concatenate([painted.fm, remap[rest.fm]])
    out.uv = np.vstack([painted.uv, np.zeros((len(rest.v), 2))])
    out.texture, out.tex_unlit = painted.texture, painted.tex_unlit
    return out


def is_painted_material(mat):
    return getattr(mat, "texture", None) == "painted"


def _bake_core(mesh, atlas, density, light, seed, edge_scale, bands, unlit, name, ground_dark, saturation):
    from .mesh import Material, Mesh
    m = mesh.copy()
    V, F = m.v, m.f
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    cr = np.cross(B - A, C - A)
    area = np.linalg.norm(cr, axis=1) / 2
    n_face = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    cent = (A + B + C) / 3
    lo, hi = m.bounds()
    size = float(np.max(hi - lo)) or 1.0
    sharp = _edge_sharpness(m, n_face, cent)
    cn = _corner_normals(m, n_face, area)

    # texel density: as high as fits in the atlas
    if density:
        d = density
        sizes, pos, half, ok = _pack(area, atlas, d)
    else:
        # binary search the largest texel density that still fits in the atlas
        lo_d, hi_d = 1e-3, atlas * 4.0 / math.sqrt(max(area.min(), 1e-9) * 2)
        best = None
        for _ in range(22):
            mid = math.sqrt(lo_d * hi_d)
            res = _pack(area, atlas, mid)
            if res[3]:
                best, lo_d = (mid, res), mid
            else:
                hi_d = mid
        if best is None:
            raise ValueError("mesh has too many triangles for a %d atlas" % atlas)
        d, (sizes, pos, half, ok) = best
    img = np.zeros((atlas, atlas, 3), np.float32)
    filled = np.zeros((atlas, atlas), bool)
    uv = np.zeros((len(F), 3, 2))

    L = np.array(light, float)
    L /= np.linalg.norm(L)
    styles = [style_for(mat.name) for mat in m.materials] if m.materials else ["paint"]
    ramps = [paint_ramp(mat.color) for mat in m.materials] if m.materials else [paint_ramp("#CCCCCC")]
    g = 1.0                                  # gutter in px
    for fi in range(len(F)):
        s = sizes[fi]
        x0, y0 = pos[fi]
        if half[fi] == 0:
            c = np.array([[x0 + g, y0 + g], [x0 + s - 2.4 * g, y0 + g], [x0 + g, y0 + s - 2.4 * g]])
        else:
            c = np.array([[x0 + s - g, y0 + s - g], [x0 + 2.4 * g, y0 + s - g], [x0 + s - g, y0 + 2.4 * g]])
        uv[fi] = c
        # texels covering this triangle (+1px so the edge texels are painted too)
        bx0, by0 = int(max(0, math.floor(c[:, 0].min()) - 1)), int(max(0, math.floor(c[:, 1].min()) - 1))
        bx1, by1 = int(min(atlas - 1, math.ceil(c[:, 0].max()) + 1)), int(min(atlas - 1, math.ceil(c[:, 1].max()) + 1))
        ys, xs = np.mgrid[by0:by1 + 1, bx0:bx1 + 1].astype(np.float64) + 0.5
        (ax, ay), (bx, by), (cx, cy) = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        w2 = 1 - w0 - w1
        tol = 1.2 / s
        inside = (w0 >= -tol) & (w1 >= -tol) & (w2 >= -tol)
        if not inside.any():
            continue
        W = np.stack([w0[inside], w1[inside], w2[inside]], 1).clip(0, 1)
        W /= W.sum(1, keepdims=True)
        P = W[:, :1] * A[fi] + W[:, 1:2] * B[fi] + W[:, 2:] * C[fi]
        Ns = W @ cn[fi]
        Ns /= np.maximum(np.linalg.norm(Ns, axis=1, keepdims=True), 1e-9)
        col = _paint_texels(P, W, Ns, n_face[fi], A[fi], B[fi], C[fi], area[fi], sharp[fi], lo, size,
                            L, styles[m.fm[fi]], ramps[m.fm[fi]], seed + int(m.fm[fi]) * 13, edge_scale,
                            bands, ground_dark)
        yy, xx = ys[inside].astype(int), xs[inside].astype(int)
        img[yy, xx] = col
        filled[yy, xx] = True

    img = _dilate(img, filled, 6)
    if (~filled).any():                        # unused space: mean colour (keeps mip levels clean)
        img[~_grow(filled, 6)] = img[filled].mean(0)
    if saturation != 1.0:
        gray = img.mean(2, keepdims=True)
        img = gray + (img - gray) * saturation
    tex = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")
    # one vertex per corner (every triangle owns its atlas patch), UVs 0..1 with the
    # glTF origin at the top-left, then weld corners that share position AND UV
    out = Mesh(V[F].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), 0, None, m.name)
    out.uv = (uv.reshape(-1, 2) / float(atlas)).astype(np.float64)
    out.texture = tex
    out.tex_unlit = bool(unlit)
    nm = name or (mesh.name + "_painted")
    out.materials = [Material(nm, "#FFFFFF", roughness=0.9, metallic=0.0, texture="painted")]
    out.fm = np.zeros(len(F), np.int64)
    return out.weld(1e-6)


def _paint_texels(P, W, Ns, n, A, B, C, area, sharp, lo, size, L, style, rp, seed, edge_scale, bands,
                  ground_dark):
    stretch, k_stroke, k_blotch, edge_w, k_hi = STROKE_STYLES[style]
    yn = np.clip((P[:, 1] - lo[1]) / size, 0, 1)
    # --- soft banded light: wrap lighting, then pull toward a few value bands
    lam = Ns @ L
    t0 = np.clip((lam + 0.45) / 1.45, 0, 1)
    # soft quantisation: smoothstep inside each band keeps painted transitions
    x = t0 * (bands - 1)
    fr = x - np.floor(x)
    fr = fr * fr * (3 - 2 * fr)
    fr = fr * fr * (3 - 2 * fr)
    q = (np.floor(x) + fr) / (bands - 1)
    t0 = t0 * 0.35 + q * 0.65
    sky = 0.5 + 0.5 * Ns[:, 1]
    t0 = t0 * 0.85 + sky * 0.15
    t = np.clip(t0 + 0.22 * (yn - 0.5), 0, 1)[:, None]          # light falls off toward the ground
    col = np.where(t < 0.5,
                   rp["shadow"] + (rp["mid"] - rp["shadow"]) * (t / 0.5),
                   rp["mid"] + (rp["light"] - rp["mid"]) * ((t - 0.5) / 0.5))
    # --- vertical gradient: darker and cooler toward the ground (painted AO)
    gk = np.clip(yn / 0.35, 0, 1) ** 0.8
    col = col * (1 - ground_dark * (1 - gk))[:, None] + rp["cavity"] * (ground_dark * 0.5 * (1 - gk))[:, None]
    # --- colour blotches and brush strokes (world space)
    sp = P / size
    blotch = fbm3(sp * 4.0, 3, seed) - 0.5
    # world-space strokes (continuous across faces): vertical grain on walls,
    # grain along X on tops and bottoms
    f = 22.0
    if abs(n[1]) < 0.7:
        sc = np.stack([sp[:, 0] * f, sp[:, 1] * f / stretch, sp[:, 2] * f], 1)
    else:
        sc = np.stack([sp[:, 0] * f / stretch, sp[:, 1] * f, sp[:, 2] * f], 1)
    stroke = fbm3(sc, 2, seed + 3) - 0.5
    col = col * (1 + blotch[:, None] * k_blotch * 2 + stroke[:, None] * k_stroke * 2)
    col = col + (rp["light"] - rp["mid"]) * (blotch[:, None] * k_blotch)
    # --- painted edge highlights (convex) and cavities (concave)
    edges = [np.linalg.norm(C - B), np.linalg.norm(A - C), np.linalg.norm(B - A)]
    hl = np.zeros(len(P))
    cav = np.zeros(len(P))
    ew = edge_w * size * edge_scale
    broken = fbm3(sp * 18.0, 2, seed + 7)
    for k in range(3):
        if edges[k] < 1e-9:
            continue
        hgt = 2 * area / edges[k]
        dist = W[:, k] * hgt
        s = sharp[k]
        width = ew * (0.75 + 0.5 * broken)
        f = np.clip(1 - dist / np.maximum(width, 1e-9), 0, 1) ** 1.6
        if s > 0:
            hl = np.maximum(hl, f * s)
        elif s < 0:
            cav = np.maximum(cav, np.clip(1 - dist / (ew * 1.6), 0, 1) ** 1.3 * -s)
    up = np.clip(0.55 + 0.45 * (Ns @ L), 0.25, 1)     # edges facing the light catch more paint
    hl = hl * up * k_hi * (broken > 0.32)
    col = col + (rp["highlight"] - col) * hl[:, None] * 0.85
    col = col + (rp["cavity"] - col) * cav[:, None] * 0.6
    if style == "gem":                                  # inner glow gradient for crystals
        col = col + (rp["highlight"] - col) * (np.clip(yn - 0.4, 0, 1) * 0.5)[:, None]
    return np.clip(col, 0, 1)


def _grow(mask, n):
    m = mask.copy()
    for _ in range(n):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def _dilate(img, filled, passes):
    """Spread colour into empty texels so mipmaps and filtering don't show seams."""
    img = img.copy()
    known = filled.copy()
    for _ in range(passes):
        acc = np.zeros_like(img)
        cnt = np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(np.roll(known, dy, 0), dx, 1)
            acc += np.roll(np.roll(img * known[..., None], dy, 0), dx, 1)
            cnt += sh
        new = (~known) & (cnt > 0)
        img[new] = acc[new] / cnt[new][:, None]
        known |= new
    return img


def wonky(mesh, amount=0.02, seed=5):
    """Hand-made irregularity: nudge vertices a little (keeps the base flat).

    The nudge follows the prop size but is capped at a 3 m prop, so a whole scene
    or a big building is not bent more than a crate."""
    from .mesh import jitter
    lo, hi = mesh.bounds()
    return jitter(mesh, amount * min(float(np.max(hi - lo)), 3.0), seed=seed, keep_floor=True)


# ------------------------------------------------------ tileable textures ---

def paint_texture(maps, light=(-0.45, 0.6, 0.65), bands=3, strokes=0.12, highlight=0.6, seed=11):
    """Turn a PBR set from gamekit3d.textures into a hand-painted tileable texture.

    Lighting is baked into the albedo (soft bands, warm lit tops, cool shadows,
    painted rim highlights on raised shapes, brush-stroke breakup). The result
    keeps tiling because every input map tiles and the strokes are periodic.
    """
    from .textures import fbm, stretch_noise, _blur_wrap
    alb = np.asarray(maps["albedo"], np.float32) / 255
    h = np.asarray(maps["height"], np.float32) / 255
    nrm = np.asarray(maps["normal"], np.float32) / 127.5 - 1
    ao = np.asarray(maps["ao"], np.float32) / 255
    N = alb.shape[0]
    Lv = np.array(light, float)
    Lv /= np.linalg.norm(Lv)
    # light from a smoothed height field: painted forms, not photo grit
    hb = _blur_wrap(h, 3.0)
    dx = (np.roll(hb, -1, 1) - np.roll(hb, 1, 1)) * 5.0 * N / 256
    dy = (np.roll(hb, -1, 0) - np.roll(hb, 1, 0)) * 5.0 * N / 256
    ns = np.dstack([-dx, dy, np.ones_like(hb)])
    ns /= np.linalg.norm(ns, axis=2, keepdims=True)
    lam = np.clip(ns @ Lv, -1, 1)
    t = np.clip((lam + 0.2) / 1.2, 0, 1)
    q = np.round(t * (bands - 1)) / (bands - 1)
    t = t * 0.4 + q * 0.6
    # simplify the colour detail (painted, not photographic)
    flat = np.stack([_blur_wrap(alb[..., k], 2.2) for k in range(3)], -1)
    hsv = np.vectorize(colorsys.rgb_to_hsv)
    hh, ss, vv = hsv(flat[..., 0], flat[..., 1], flat[..., 2])
    warm = 0.08 * (t - 0.5)
    hh = (hh - warm * 0.5) % 1
    ss = np.clip(ss * (1.1 - 0.25 * t) + 0.04, 0, 1)
    vv = np.clip(vv * (0.62 + 0.62 * t) * (0.7 + 0.3 * ao), 0, 1)
    rgb = np.stack(np.vectorize(colorsys.hsv_to_rgb)(hh, ss, vv), -1)
    # painted rim highlight on raised edges that face the light
    hs = _blur_wrap(h, 2.5)                       # broad shapes only, no grit
    gy = np.roll(hs, 2, 0) - hs
    gx = np.roll(hs, 2, 1) - hs
    rim = np.clip((gx * Lv[0] * -1 + gy * Lv[1]) * N / 22, 0, 1) ** 0.8 * np.clip(hs * 1.5, 0, 1)
    br = stretch_noise(N, seed, sx=1.5, sy=6)
    rim = rim * (br > 0.35)
    rgb = rgb + (np.clip(rgb * 1.45 + 0.12, 0, 1) - rgb) * (rim * highlight)[..., None]
    # periodic brush strokes
    st = stretch_noise(N, seed + 1, sx=1, sy=10) - 0.5
    bl = fbm(N, 2.6, seed + 2) - 0.5
    rgb = np.clip(rgb * (1 + st[..., None] * strokes * 2 + bl[..., None] * strokes), 0, 1)
    out = dict(maps)
    out["albedo"] = Image.fromarray((rgb * 255).astype(np.uint8), "RGB")
    # hand-painted sets usually ship a softer normal map (or none)
    soft = np.clip(nrm * np.array([0.45, 0.45, 1.0]), -1, 1)
    soft /= np.linalg.norm(soft, axis=2, keepdims=True)
    out["normal"] = Image.fromarray(((soft * 0.5 + 0.5) * 255).astype(np.uint8), "RGB")
    return out
