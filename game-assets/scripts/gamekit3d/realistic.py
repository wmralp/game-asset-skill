"""Realistic PBR look: bake physically based texture maps for any model.

Where the hand-painted style puts the light into the colour, the realistic style
keeps the colour free of lighting and lets the engine light it. bake(mesh) gives
every triangle its own patch in an atlas (like painted.bake) and fills four maps:

  albedo     base colour with real material detail (wood grain and rings, stone
             mottling and cracks, roof tiles in rows, brushed or rusty metal,
             woven cloth, leafy foliage, plaster, soil) plus wear: lighter
             chipped edges, dirt in corners and near the ground, colour variation
  normal     tangent-space normal map (OpenGL, +Y up) from the same height detail
  orm        glTF occlusion (R), roughness (G), metallic (B)
  plus Unity helpers: metalsmooth (R metallic, A smoothness) and mask (HDRP)

Ambient occlusion is traced against a voxel copy of the mesh, so the inside of
a chimney, the gap under a roof and the corner between a wall and a step really
get darker. Material families come from the material name (see FAMILIES) and the
material's own colour, metallic and roughness stay the starting point.
FX, glass and glowing parts keep their own materials, as in the painted bake.
"""
import math

import numpy as np
from PIL import Image

from .painted import (_pack, _edge_sharpness, _corner_normals, _submesh, keeps_own_material, _dilate, _grow,
                      vnoise3, fbm3)
from gamekit.palette import rgba

# family: name keywords (first match wins, checked in this order)
FAMILIES = [
    ("glow", ("flame", "fire", "glow", "light", "halo", "neon")),
    ("roof", ("roof", "shingle", "tile_roof", "thatch")),
    ("brick", ("brick",)),
    ("foliage", ("leaf", "leaves", "foliage", "bush", "grass", "moss", "hedge", "fern", "ivy", "plant", "vine", "petal")),
    ("wood", ("wood", "timber", "log", "plank", "board", "beam", "post", "door", "deck", "barrel", "crate", "bench",
              "frame", "handle", "stump", "trunk", "shelf", "table", "chair", "fence", "picket", "branch", "stick",
              "lid", "box", "cart", "wheel", "ladder", "porch", "rail", "bucket", "axle", "sign", "board")),
    ("metal", ("metal", "iron", "steel", "gold", "silver", "bronze", "copper", "brass", "chain", "nail", "hinge",
               "band", "knob", "crank", "blade", "gun", "barrel_metal", "pipe", "coin", "armor", "armour", "helmet")),
    ("cloth", ("cloth", "canvas", "fabric", "rope", "cushion", "pillow", "blanket", "bed", "sofa", "banner",
               "flag", "curtain", "rug", "carpet", "sack", "tent", "awning", "sail", "straw", "hay")),
    ("soil", ("soil", "dirt", "mud", "sand", "ground", "earth", "garden", "field")),
    ("rock", ("rock", "boulder", "cliff", "pebble")),
    ("stone", ("stone", "cobble", "foundation", "chimney", "pillar", "column", "step", "slab",
               "grave", "well_wall", "rim", "marble", "concrete", "base", "pedestal", "altar")),
    ("plaster", ("wall", "plaster", "stucco", "render", "gable", "cabin_core")),
]


TECH_WORDS = ("sci", "laser", "drone", "turret", "console", "vent", "portal", "generator", "security", "locker",
              "vault", "beacon", "energy", "nexus", "ammo", "reactor", "cyber", "robot", "mech", "terminal", "spawn")
TECH_GENRES = ("scifi", "sci-fi", "space", "cyber", "cyberpunk", "mecha")


def is_tech(name="", genre=""):
    """True for sci-fi / machine models: their 'wood' and 'door' parts are painted metal panels."""
    n = (name or "").lower()
    return (genre or "").lower() in TECH_GENRES or any(w in n for w in TECH_WORDS)


def family_for(mat, tech=False):
    n = mat.name.lower()
    words = set(n.replace("-", "_").split("_"))
    metal = float(getattr(mat, "metallic", 0.0))
    if metal > 0.5 or (tech and metal >= 0.25):
        return "metal"
    for fam, keys in FAMILIES:
        if fam == "foliage" and "door" in words:   # a door leaf is not a plant leaf
            continue
        if any(k in n for k in keys):
            if tech and fam in ("wood", "foliage", "plaster", "cloth"):
                return "painted_surface"           # sci-fi panels: painted metal, not timber
            return fam
    return "painted_surface"


# ------------------------------------------------------------------ helpers --

def _components(mesh):
    """Connected pieces (faces sharing a welded vertex): one id per face."""
    key = np.round(mesh.v * 1e4).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    vid = np.asarray(inv).reshape(-1)[mesh.f]
    parent = np.arange(int(vid.max()) + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in vid:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[rc] = ra
    roots = np.array([find(a) for a in vid[:, 0]])
    _, comp = np.unique(roots, return_inverse=True)
    return comp


def _piece_frames(mesh, comp):
    """Per piece: centroid, main axis (grain / tile direction) and size."""
    n = int(comp.max()) + 1
    cen = np.zeros((n, 3))
    axis = np.zeros((n, 3))
    ext = np.zeros(n)
    for c in range(n):
        vi = np.unique(mesh.f[comp == c].ravel())
        P = mesh.v[vi]
        m = P.mean(0)
        cen[c] = m
        if len(P) < 3:
            axis[c] = (0, 1, 0)
            continue
        cov = np.cov((P - m).T)
        w, vecs = np.linalg.eigh(cov)
        a = vecs[:, -1]
        if a[np.argmax(np.abs(a))] < 0:
            a = -a
        axis[c] = a
        ext[c] = float(np.sqrt(max(w[-1], 0)) * 3.4)
    return cen, axis, ext


def _voronoi(p, seed=0):
    """F1, F2 distances to jittered cell points in 3D (N,3) -> (N,), (N,)."""
    i = np.floor(p)
    best1 = np.full(len(p), 9.0)
    best2 = np.full(len(p), 9.0)
    cid = np.zeros(len(p))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + np.array([dx, dy, dz])
                h1 = np.sin(c[:, 0] * 127.1 + c[:, 1] * 311.7 + c[:, 2] * 74.7 + seed * 3.1) * 43758.5453
                h2 = np.sin(c[:, 0] * 269.5 + c[:, 1] * 183.3 + c[:, 2] * 246.1 + seed * 5.7) * 43758.5453
                h3 = np.sin(c[:, 0] * 113.5 + c[:, 1] * 271.9 + c[:, 2] * 124.6 + seed * 7.3) * 43758.5453
                j = np.stack([h1 - np.floor(h1), h2 - np.floor(h2), h3 - np.floor(h3)], 1)
                d = np.linalg.norm(c + j - p, axis=1)
                closer = d < best1
                best2 = np.where(closer, best1, np.minimum(best2, d))
                cid = np.where(closer, h1 - np.floor(h1), cid)
                best1 = np.minimum(best1, d)
    return best1, best2, cid


def _lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def _base(mat):
    r, g, b, _a = rgba(mat.color)
    return np.array([r, g, b], np.float64) / 255.0


# --------------------------------------------------------- material models --
# Each returns (albedo sRGB (N,3), height (N,) in metres, roughness (N,), metallic (N,))

def _stone(P, Ns, base, rough0, seed, scale=5.0, crack_k=0.45):
    f1, f2, cid = _voronoi(P * scale, seed)
    crack = np.clip(1.0 - (f2 - f1) * 9.0, 0, 1) ** 3
    mott = fbm3(P * 7.0, 3, seed + 1)
    speck = (vnoise3(P * 120.0, seed + 2) > 0.82).astype(float)
    big = fbm3(P * 1.3, 2, seed + 3)
    col = base * (0.78 + 0.32 * mott[:, None] + 0.12 * (cid[:, None] - 0.5) + 0.18 * (big[:, None] - 0.5))
    col = col * (1 - crack_k * crack[:, None]) + 0.06 * speck[:, None]
    h = 0.0025 * (mott - 0.5) - 0.0025 * crack + 0.0012 * (big - 0.5)
    rough = np.clip(rough0 * (0.95 + 0.1 * mott) + 0.05 * crack, 0.55, 1.0)
    return col, h, rough, np.zeros(len(P))


def _brick(P, Ns, base, rough0, seed):
    n = Ns
    up = np.array([0.0, 1.0, 0.0])
    side = np.cross(up, n)
    sl = np.linalg.norm(side, axis=1, keepdims=True)
    side = np.where(sl > 1e-3, side / np.maximum(sl, 1e-9), np.array([1.0, 0, 0]))
    u = np.einsum("ij,ij->i", P, side)
    v = P[:, 1]
    bh, bw, mort = 0.075, 0.22, 0.012
    row = np.floor(v / bh)
    uu = u + (row % 2) * bw * 0.5
    col_i = np.floor(uu / bw)
    fu = uu - col_i * bw
    fv = v - row * bh
    m = np.minimum(np.minimum(fu, bw - fu), np.minimum(fv, bh - fv))
    is_mortar = np.clip(1 - (m - mort * 0.5) / (mort * 0.6), 0, 1)
    rnd = np.sin(row * 12.9898 + col_i * 78.233 + seed) * 43758.5453
    rnd = rnd - np.floor(rnd)
    grit = fbm3(P * 30.0, 2, seed + 1)
    bc = base * (0.8 + 0.35 * rnd[:, None]) * (0.9 + 0.2 * grit[:, None])
    mc = np.array([0.72, 0.69, 0.64]) * (0.85 + 0.15 * grit[:, None])
    col = bc + (mc - bc) * is_mortar[:, None]
    h = -0.006 * is_mortar + 0.0008 * (grit - 0.5)
    rough = np.clip(0.82 + 0.1 * is_mortar + 0.05 * grit, 0.6, 1)
    return col, h, rough, np.zeros(len(P))


def _roof(P, Ns, base, rough0, seed):
    up = np.array([0.0, 1.0, 0.0])
    down = -(up - (Ns @ up)[:, None] * Ns)
    dl = np.linalg.norm(down, axis=1, keepdims=True)
    flat = dl[:, 0] < 0.15
    down = np.where(flat[:, None], np.array([0, 0, 1.0]), down / np.maximum(dl, 1e-9))
    across = np.cross(Ns, down)
    v = np.einsum("ij,ij->i", P, down)
    u = np.einsum("ij,ij->i", P, across)
    th, tw = 0.16, 0.22
    row = np.floor(v / th)
    uu = u + (row % 2) * tw * 0.5
    ci = np.floor(uu / tw)
    fv = (v - row * th) / th            # 0 at the top of a tile row, 1 at its lower edge
    fu = (uu - ci * tw) / tw
    rnd = np.sin(row * 12.9898 + ci * 78.233 + seed) * 43758.5453
    rnd = rnd - np.floor(rnd)
    gap = np.clip(1 - np.minimum(fu, 1 - fu) / 0.05, 0, 1) ** 2
    lip = np.clip((fv - 0.86) / 0.14, 0, 1)          # shadowed lower edge of each tile
    grit = fbm3(P * 18.0, 2, seed + 1)
    moss = np.clip((fbm3(P * 2.2, 3, seed + 2) - 0.62) * 4.0, 0, 1) * np.clip(1 - fv * 0.3, 0, 1)
    col = base * (0.78 + 0.3 * rnd[:, None]) * (0.9 + 0.2 * grit[:, None])
    col = col * (1 - 0.35 * lip[:, None]) * (1 - 0.5 * gap[:, None])
    col = col + (np.array([0.27, 0.33, 0.16]) - col) * (moss * 0.55)[:, None]
    h = 0.006 * fv - 0.004 * gap + 0.0006 * (grit - 0.5)
    rough = np.clip(rough0 * 0.95 + 0.08 * grit + 0.1 * moss, 0.5, 1)
    return col, h, rough, np.zeros(len(P))


def _metal(P, Ns, base, ax, rough0, metal0, seed, rusty):
    brushed = fbm3(np.stack([(P @ ax) * 3.0, (P @ np.cross(ax, [0.2, 0.9, 0.3])) * 220.0,
                             (P @ np.cross(ax, [0.9, 0.1, 0.4])) * 220.0], 1), 2, seed)
    smudge = fbm3(P * 6.0, 3, seed + 1)
    rust = np.clip((fbm3(P * 5.0, 4, seed + 2) - (0.6 if rusty else 0.9)) * 3.5, 0, 1)
    pits = (vnoise3(P * 90.0, seed + 3) > 0.86).astype(float) * rust
    col = base * (0.88 + 0.16 * brushed[:, None] + 0.1 * (smudge[:, None] - 0.5))
    rc = np.array([0.42, 0.22, 0.1]) * (0.75 + 0.5 * smudge[:, None])
    col = col + (rc - col) * rust[:, None]
    metal = np.clip(metal0 * (1 - rust * 0.95), 0, 1)
    rough = np.clip(rough0 * (0.8 + 0.3 * smudge) + 0.08 * (brushed - 0.5) + rust * 0.5, 0.12, 1)
    h = 0.0002 * (brushed - 0.5) - 0.0008 * pits + 0.0005 * rust
    return col, h, rough, metal


def _cloth(P, Ns, base, rough0, seed):
    f = 260.0
    w1 = np.sin(P[:, 0] * f + np.sin(P[:, 2] * f * 0.5) * 0.6)
    w2 = np.sin((P[:, 1] + P[:, 2]) * f)
    weave = 0.5 + 0.25 * (w1 * w2)
    fuzz = fbm3(P * 40.0, 2, seed)
    stain = fbm3(P * 3.0, 3, seed + 1)
    col = base * (0.86 + 0.18 * weave[:, None] + 0.12 * (fuzz[:, None] - 0.5) - 0.1 * np.clip(stain - 0.6, 0, 1)[:, None] * 3)
    h = 0.0004 * (weave - 0.5) + 0.0006 * (fuzz - 0.5)
    rough = np.clip(0.9 + 0.08 * fuzz, 0.75, 1.0)
    return col, h, rough, np.zeros(len(P))


def _foliage(P, Ns, base, rough0, seed):
    f1, f2, cid = _voronoi(P * 14.0, seed)
    leaf = np.clip(1 - f1 * 1.6, 0, 1)
    vein = np.clip(1 - (f2 - f1) * 14.0, 0, 1)
    big = fbm3(P * 2.0, 3, seed + 1)
    hue = (cid - 0.5) * 0.16
    col = base * (0.7 + 0.45 * leaf[:, None] + 0.15 * (big[:, None] - 0.5))
    col = col + np.array([0.06, 0.05, -0.04]) * hue[:, None] * 4
    col = col * (1 - 0.4 * vein[:, None])
    h = 0.004 * leaf - 0.002 * vein
    rough = np.clip(0.72 + 0.15 * (1 - leaf), 0.5, 0.95)
    return col, h, rough, np.zeros(len(P))


def _soil(P, Ns, base, rough0, seed):
    g = fbm3(P * 25.0, 3, seed)
    clump = fbm3(P * 4.0, 3, seed + 1)
    peb = np.clip(1 - _voronoi(P * 30.0, seed + 2)[0] * 3.0, 0, 1) ** 2
    col = base * (0.75 + 0.3 * g[:, None] + 0.2 * (clump[:, None] - 0.5)) + 0.08 * peb[:, None]
    h = 0.002 * (g - 0.5) + 0.0015 * peb
    rough = np.clip(0.92 + 0.06 * g, 0.8, 1)
    return col, h, rough, np.zeros(len(P))


def _plaster(P, Ns, base, rough0, seed):
    g = fbm3(P * 9.0, 4, seed)
    fine = vnoise3(P * 90.0, seed + 1)
    patches = np.clip((fbm3(P * 1.6, 3, seed + 2) - 0.6) * 3.0, 0, 1)
    col = base * (0.9 + 0.12 * g[:, None] + 0.03 * fine[:, None])
    col = col * (1 - 0.12 * patches[:, None])
    h = 0.0008 * (g - 0.5) + 0.00025 * (fine - 0.5)
    rough = np.clip(0.88 + 0.06 * g, 0.7, 1)
    return col, h, rough, np.zeros(len(P))


def _painted_surface(P, Ns, base, rough0, metal0, seed):
    g = fbm3(P * 8.0, 3, seed)
    fine = vnoise3(P * 70.0, seed + 1)
    col = base * (0.93 + 0.1 * g[:, None] + 0.02 * fine[:, None])
    h = 0.0003 * (g - 0.5) + 0.00015 * (fine - 0.5)
    rough = np.clip(rough0 * (0.92 + 0.15 * g), 0.15, 1)
    return col, h, rough, np.full(len(P), float(metal0))


# ---------------------------------------------------------------- occlusion --

def _voxels(mesh, res=72):
    lo, hi = mesh.bounds()
    pad = (hi - lo).max() * 0.08 + 0.02
    lo, hi = lo - pad, hi + pad
    cell = float((hi - lo).max()) / res
    dims = np.ceil((hi - lo) / cell).astype(int) + 1
    occ = np.zeros(dims, bool)
    V, F = mesh.v, mesh.f
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    # sample each triangle densely enough for the voxel size
    elen = np.maximum.reduce([np.linalg.norm(B - A, axis=1), np.linalg.norm(C - A, axis=1), np.linalg.norm(C - B, axis=1)])
    nsub = np.clip(np.ceil(elen / (cell * 0.5)).astype(int), 1, 40)
    for k in np.unique(nsub):
        sel = nsub == k
        a, b, c = A[sel], B[sel], C[sel]
        for i in range(k + 1):
            for j in range(k + 1 - i):
                u, v = i / k, j / k
                p = a + (b - a) * u + (c - a) * v
                idx = np.floor((p - lo) / cell).astype(int)
                idx = np.clip(idx, 0, dims - 1)
                occ[idx[:, 0], idx[:, 1], idx[:, 2]] = True
    return occ, lo, cell


def _ao(P, Ns, vox, ground_y, samples=14, max_dist=None, seed=3):
    occ, lo, cell = vox
    dims = np.array(occ.shape)
    if max_dist is None:
        max_dist = cell * 14
    rng = np.random.default_rng(seed)
    dirs = rng.standard_normal((samples, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    acc = np.zeros(len(P))
    wsum = np.zeros(len(P))
    steps = 6
    for d in dirs:
        cosv = Ns @ d
        flip = cosv < 0
        dd = np.where(flip[:, None], -d, d)                 # hemisphere around the normal
        w = np.abs(cosv)
        hit = np.zeros(len(P), bool)
        for s in range(1, steps + 1):
            t = cell * 1.5 + (max_dist - cell * 1.5) * (s / steps) ** 1.6
            q = P + Ns * cell * 1.2 + dd * t
            idx = np.floor((q - lo) / cell).astype(int)
            inb = np.all((idx >= 0) & (idx < dims), axis=1)
            ii = np.clip(idx, 0, dims - 1)
            h = occ[ii[:, 0], ii[:, 1], ii[:, 2]] & inb
            h |= q[:, 1] < ground_y - cell * 0.2              # the ground blocks too
            hit |= h
        acc += w * (~hit)
        wsum += w
    return np.clip(acc / np.maximum(wsum, 1e-9), 0, 1)


# --------------------------------------------------------------------- bake --

def bake(mesh, atlas=1024, density=None, seed=7, wear=1.0, dirt=1.0, ao_strength=1.0, name=None,
         ao_samples=14, normal_strength=3.0, genre=None, tech=None):
    """Bake realistic PBR maps for `mesh`.

    Returns a new Mesh with .uv, .texture (albedo, PIL RGB), .tex_maps
    {"normal", "orm", "metalsmooth", "mask"} (PIL), .tex_unlit = False and one material
    with texture == "pbr" (FX, glass and emissive parts keep their own materials after it).
    wear: 0..2 edge chipping, dirt: 0..2 grime in corners and near the ground,
    normal_strength: bump depth of the normal map (1 = physical millimetres, 3 = game-ready).
    genre / tech: sci-fi and machine models (tech=True, or a tech genre or model name) get painted-metal
    panels where a fantasy prop would get timber."""
    if tech is None:
        tech = is_tech(name, genre)
    from .mesh import Material, Mesh
    mats = mesh.materials or [Material("default", "#CCCCCC")]
    special = np.array([keeps_own_material(mats[int(k)]) if 0 <= int(k) < len(mats) else False for k in mesh.fm], bool)
    if not (~special).any():
        return mesh.copy()
    core = _submesh(mesh, np.nonzero(~special)[0]) if special.any() else mesh
    pbr = _bake_core(core, mesh, atlas, density, seed, wear, dirt, ao_strength, name, ao_samples, normal_strength, tech)
    if not special.any():
        return pbr
    rest = _submesh(mesh, np.nonzero(special)[0])
    used = np.unique(rest.fm)
    remap = np.zeros(max(len(rest.materials), int(used.max()) + 1), np.int64)
    extra = []
    for k in used:
        remap[k] = 1 + len(extra)
        extra.append(rest.materials[int(k)])
    out = Mesh(np.vstack([pbr.v, rest.v]), np.vstack([pbr.f, rest.f + len(pbr.v)]), 0, pbr.materials + extra, pbr.name)
    out.fm = np.concatenate([pbr.fm, remap[rest.fm]])
    out.uv = np.vstack([pbr.uv, np.zeros((len(rest.v), 2))])
    out.texture, out.tex_unlit, out.tex_maps = pbr.texture, False, pbr.tex_maps
    return out


def is_pbr_material(mat):
    return getattr(mat, "texture", None) == "pbr"


def _bake_core(src, full, atlas, density, seed, wear, dirt, ao_strength, name, ao_samples, normal_strength=3.0, tech=False):
    from .mesh import Material, Mesh
    m = src.copy()
    V, F = m.v, m.f
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    cr = np.cross(B - A, C - A)
    area = np.linalg.norm(cr, axis=1) / 2
    n_face = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    cent = (A + B + C) / 3
    lo, hi = full.bounds()
    sharp = _edge_sharpness(m, n_face, cent)
    cn = _corner_normals(m, n_face, area)
    comp = _components(m)
    pcen, pax, _pext = _piece_frames(m, comp)

    if density:
        sizes, pos, half, ok = _pack(area, atlas, density)
    else:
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
        density, (sizes, pos, half, ok) = best

    # ---- 1. rasterise every triangle into texel lists
    uv = np.zeros((len(F), 3, 2))
    T_xy, T_P, T_N, T_f, T_W = [], [], [], [], []
    g = 1.0
    for fi in range(len(F)):
        s = sizes[fi]
        x0, y0 = pos[fi]
        if half[fi] == 0:
            c = np.array([[x0 + g, y0 + g], [x0 + s - 2.4 * g, y0 + g], [x0 + g, y0 + s - 2.4 * g]])
        else:
            c = np.array([[x0 + s - g, y0 + s - g], [x0 + 2.4 * g, y0 + s - g], [x0 + s - g, y0 + 2.4 * g]])
        uv[fi] = c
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
        Wraw = np.stack([w0[inside], w1[inside], w2[inside]], 1)
        W = Wraw.clip(0, 1)
        W /= W.sum(1, keepdims=True)
        P = W[:, :1] * A[fi] + W[:, 1:2] * B[fi] + W[:, 2:] * C[fi]
        Ns = W @ cn[fi]
        Ns /= np.maximum(np.linalg.norm(Ns, axis=1, keepdims=True), 1e-9)
        W = Wraw
        T_xy.append(np.stack([xs[inside].astype(int), ys[inside].astype(int)], 1))
        T_P.append(P)
        T_N.append(Ns)
        T_f.append(np.full(len(P), fi))
        T_W.append(W)
    XY = np.concatenate(T_xy)
    P = np.concatenate(T_P)
    Ns = np.concatenate(T_N)
    FI = np.concatenate(T_f)
    W = np.concatenate(T_W)
    N = len(P)

    # ---- 2. material detail per family
    col = np.zeros((N, 3))
    hgt = np.zeros(N)
    rough = np.zeros(N)
    metal = np.zeros(N)
    fam_of_mat = [family_for(mt, tech) for mt in m.materials]
    mat_of = m.fm[FI]
    for mi, mt in enumerate(m.materials):
        sel = mat_of == mi
        if not sel.any():
            continue
        fam = fam_of_mat[mi]
        base = _base(mt)
        r0 = float(getattr(mt, "roughness", 0.8))
        m0 = float(getattr(mt, "metallic", 0.0))
        pp, nn = P[sel], Ns[sel]
        cid = comp[FI[sel]]
        ax, cen = pax[cid], pcen[cid]
        sd = seed + mi * 17
        if fam == "wood":
            out = _wood_multi(pp, nn, base, ax, cen, r0, sd)
        elif fam == "stone":
            out = _stone(pp, nn, base, r0, sd)
        elif fam == "rock":
            out = _stone(pp, nn, base, r0, sd, scale=2.2, crack_k=0.28)
        elif fam == "brick":
            out = _brick(pp, nn, base, r0, sd)
        elif fam == "roof":
            out = _roof(pp, nn, base, r0, sd)
        elif fam == "metal":
            rusty = any(k in mt.name.lower() for k in ("iron", "nail", "hinge", "chain", "band", "crank", "steel"))
            out = _metal(pp, nn, base, ax.mean(0) / max(np.linalg.norm(ax.mean(0)), 1e-9), max(r0, 0.25),
                         max(m0, 0.85), sd, rusty)
        elif fam == "cloth":
            out = _cloth(pp, nn, base, r0, sd)
        elif fam == "foliage":
            out = _foliage(pp, nn, base, r0, sd)
        elif fam == "soil":
            out = _soil(pp, nn, base, r0, sd)
        elif fam == "plaster":
            out = _plaster(pp, nn, base, r0, sd)
        else:
            out = _painted_surface(pp, nn, base, r0, m0, sd)
        col[sel], hgt[sel], rough[sel], metal[sel] = out

    # ---- 3. wear: chipped convex edges, grime in concave corners and near the ground
    convex = np.zeros(N)
    concave = np.zeros(N)
    edges = np.stack([np.linalg.norm(C - B, axis=1), np.linalg.norm(A - C, axis=1), np.linalg.norm(B - A, axis=1)], 1)
    size = float(np.max(hi - lo)) or 1.0
    ew = 0.012 + 0.006 * min(size, 4.0)
    chip_noise = fbm3(P * 22.0, 2, seed + 91)
    for k in range(3):
        hk = 2 * area[FI] / np.maximum(edges[FI, k], 1e-9)
        dist = np.maximum(W[:, k], 0.0) * hk
        sk = sharp[FI, k]
        f = np.clip(1 - dist / (ew * (0.6 + 0.8 * chip_noise)), 0, 1)
        convex = np.maximum(convex, f * np.clip(sk, 0, 1))
        concave = np.maximum(concave, np.clip(1 - dist / (ew * 2.2), 0, 1) ** 1.5 * np.clip(-sk, 0, 1))
    chips = (convex > 0.35) & (chip_noise > 0.45)
    fams = np.array(fam_of_mat, dtype=object)[mat_of]
    painted_like = np.isin(fams, ["painted_surface", "wood", "metal", "roof"])
    lift = np.where(painted_like, 0.18, 0.1) * wear
    col = col + (np.clip(col * 1.35 + 0.06, 0, 1) - col) * (convex * lift)[:, None]
    rough = np.clip(rough - convex * 0.12 * wear * (metal > 0.5), 0.08, 1)
    col = col * (1 - (chips * 0.25 * wear)[:, None])
    hgt = hgt - chips * 0.0006 * wear
    grime_c = np.array([0.18, 0.15, 0.11])
    yrel = P[:, 1] - lo[1]
    ground = np.clip(1 - yrel / 0.35, 0, 1) ** 1.5 * (fbm3(P * 6.0, 2, seed + 92) * 0.6 + 0.6)
    drip = np.clip((fbm3(np.stack([P[:, 0] * 8, P[:, 1] * 1.5, P[:, 2] * 8], 1), 3, seed + 93) - 0.62) * 2.5, 0, 1) \
        * (np.abs(Ns[:, 1]) < 0.5)
    grime = np.clip(concave * 0.7 + ground * 0.45 + drip * 0.25, 0, 1) * dirt
    col = col + (grime_c - col) * (grime * 0.55)[:, None]
    rough = np.clip(rough + grime * 0.1, 0, 1)

    # ---- 4. ambient occlusion from a voxel copy of the whole model
    vox = _voxels(full)
    # AO is smooth: trace every other texel in x and y, then fill the rest from neighbours
    sub = ((XY[:, 0] % 2) == 0) & ((XY[:, 1] % 2) == 0)
    ao_s = _ao(P[sub], Ns[sub], vox, float(lo[1]), samples=ao_samples, seed=seed)
    ao_img = np.ones((atlas, atlas, 1), np.float32)
    known = np.zeros((atlas, atlas), bool)
    ao_img[XY[sub, 1], XY[sub, 0], 0] = ao_s
    known[XY[sub, 1], XY[sub, 0]] = True
    ao_img = _dilate(ao_img, known, 3)
    ao = ao_img[XY[:, 1], XY[:, 0], 0].astype(np.float64)
    ao = np.clip(1 - (1 - ao) * 1.25 * ao_strength, 0.15, 1)
    ao = ao * (1 - 0.35 * concave)

    # ---- 5. normals from the height detail (finite differences in the atlas)
    Himg = np.zeros((atlas, atlas), np.float32)
    filled = np.zeros((atlas, atlas), bool)
    Himg[XY[:, 1], XY[:, 0]] = hgt
    filled[XY[:, 1], XY[:, 0]] = True
    Hd = _dilate(Himg[..., None], filled, 4)[..., 0]
    texel_m = 1.0 / density                       # metres per texel (approximate)
    gx = (np.roll(Hd, -1, 1) - np.roll(Hd, 1, 1)) / (2 * texel_m)
    gy = (np.roll(Hd, -1, 0) - np.roll(Hd, 1, 0)) / (2 * texel_m)
    nimg = np.stack([-gx * normal_strength, gy * normal_strength, np.ones_like(gx)], -1)           # OpenGL convention (+Y up in UV v)
    nimg /= np.linalg.norm(nimg, axis=-1, keepdims=True)

    def to_img(vals, ch, passes=6, fill=None):
        img = np.zeros((atlas, atlas, ch), np.float32)
        img[XY[:, 1], XY[:, 0]] = vals.reshape(N, ch)
        img = _dilate(img, filled, passes)
        if (~filled).any():
            rest = ~_grow(filled, passes)
            img[rest] = fill if fill is not None else img[filled].mean(0)
        return img

    alb = to_img(_srgb(_lin(np.clip(col, 0, 1))), 3)
    rough_i = to_img(rough, 1)[..., 0]
    metal_i = to_img(metal, 1)[..., 0]
    ao_i = to_img(ao, 1)[..., 0]
    nimg = np.where(_grow(filled, 6)[..., None], nimg, np.array([0, 0, 1.0]))

    def u8(a):
        return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    albedo = Image.fromarray(u8(alb), "RGB")
    normal = Image.fromarray(u8(nimg * 0.5 + 0.5), "RGB")
    orm = Image.fromarray(u8(np.stack([ao_i, rough_i, metal_i], -1)), "RGB")
    ms = Image.fromarray(u8(np.stack([metal_i, metal_i, metal_i, 1 - rough_i], -1)), "RGBA")
    mask = Image.fromarray(u8(np.stack([metal_i, ao_i, np.zeros_like(ao_i), 1 - rough_i], -1)), "RGBA")

    out = Mesh(V[F].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), 0, None, m.name)
    out.uv = (uv.reshape(-1, 2) / float(atlas)).astype(np.float64)
    out.texture = albedo
    out.tex_maps = {"normal": normal, "orm": orm, "metalsmooth": ms, "mask": mask}
    out.tex_unlit = False
    nm = name or (src.name + "_pbr")
    out.materials = [Material(nm, "#FFFFFF", roughness=float(np.median(rough)), metallic=float(np.median(metal)),
                              texture="pbr")]
    out.fm = np.zeros(len(F), np.int64)
    out.uv_texel_m = texel_m
    return out.weld(1e-6)


def _wood_multi(P, Ns, base, ax, cen, rough0, seed):
    """Wood with each piece's own grain direction and ring centre."""
    rel = P - cen
    along = np.einsum("ij,ij->i", rel, ax)
    radial = rel - along[:, None] * ax
    r = np.linalg.norm(radial, axis=1)
    warp = fbm3(P * 3.0, 3, seed) * 0.05 + fbm3(P * 0.8 + 3.1, 2, seed + 1) * 0.04
    rings = (0.5 + 0.5 * np.sin((r + warp) * 2 * math.pi * 22.0 + along * 0.6)) ** 3
    perp1 = np.cross(ax, np.array([0.31, 0.83, 0.47]))
    perp1 /= np.maximum(np.linalg.norm(perp1, axis=1, keepdims=True), 1e-9)
    perp2 = np.cross(ax, perp1)
    fib = fbm3(np.stack([along * 2.0, np.einsum("ij,ij->i", rel, perp1) * 70.0,
                         np.einsum("ij,ij->i", rel, perp2) * 70.0], 1), 2, seed + 2)
    kn = _voronoi(np.stack([along * 2.4, np.einsum("ij,ij->i", rel, perp1) * 2.4,
                            np.einsum("ij,ij->i", rel, perp2) * 2.4], 1), seed + 3)[0]
    knots = np.clip(1.0 - kn * 7.0, 0, 1) ** 2
    plank = fbm3(cen * 3.7 + 0.5, 1, seed + 4) - 0.5                 # each piece a little different
    dark = base * 0.6
    light = np.clip(base * 1.14 + 0.02, 0, 1)
    t = np.clip(0.55 + 0.7 * (fib - 0.5) - 0.38 * rings + plank * 0.5, 0, 1)
    col = dark + (light - dark) * t[:, None]
    col = col * (1 - 0.45 * knots[:, None])
    h = -0.0007 * rings - 0.0005 * (fib - 0.5) - 0.0014 * knots
    rough = np.clip(rough0 * (0.92 + 0.16 * fib) + 0.05 * rings, 0.35, 0.95)
    return col, h, rough, np.zeros(len(P))

