"""Signed distance fields + a surface-nets mesher (numpy only).

Organic shapes (characters, creatures, smooth props) are easier to build as
smooth unions of simple distance fields than as polygons. This module has the
primitives, smooth boolean operators and ``mesh_sdf``, which turns a field into
a watertight, smooth triangle mesh with per-vertex normals from the field's
gradient.

    from gamekit3d import sdf
    f = lambda p: sdf.smin(sdf.sphere(p, (0, 1, 0), 0.4), sdf.round_cone(p, (0, 0, 0), (0, 1, 0), 0.2, 0.1), 0.1)
    m = sdf.mesh_sdf(f, lo=(-0.6, -0.3, -0.6), hi=(0.6, 1.5, 0.6), cell=0.01)

All functions take points p as an (N, 3) float array and return (N,) distances
(negative inside).
"""
import numpy as np


# ------------------------------------------------------------ primitives ---

def sphere(p, c, r):
    return np.linalg.norm(p - np.asarray(c, float), axis=1) - r


def ellipsoid(p, c, radii, R=None):
    """Approximate ellipsoid distance (good near the surface). R: optional 3x3 world->local."""
    q = p - np.asarray(c, float)
    if R is not None:
        q = q @ np.asarray(R, float).T
    r = np.asarray(radii, float)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def round_cone(p, a, b, ra, rb):
    """Capsule whose radius goes from ra at a to rb at b (exact)."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ba = b - a
    l2 = float(ba @ ba)
    rr = ra - rb
    a2 = l2 - rr * rr
    il2 = 1.0 / max(l2, 1e-12)
    pa = p - a
    y = pa @ ba
    z = y - l2
    w = pa * l2 - np.outer(y, ba)
    x2 = (w * w).sum(1)
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - ra
    d1 = np.sqrt(x2 + z2) * il2 - rb
    d2 = np.sqrt(x2 + y2) * il2 - ra
    out = np.where(np.sign(y) * a2 * y2 < k, d2, d3)
    return np.where(np.sign(z) * a2 * z2 > k, d1, out)


def capsule(p, a, b, r):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ba = b - a
    t = np.clip(((p - a) @ ba) / max(float(ba @ ba), 1e-12), 0, 1)
    return np.linalg.norm(p - a - np.outer(t, ba), axis=1) - r


def round_box(p, c, half, r=0.0, R=None):
    """Box with rounded edges. half: half extents (before rounding); R: 3x3 world->local."""
    q = p - np.asarray(c, float)
    if R is not None:
        q = q @ np.asarray(R, float).T
    q = np.abs(q) - np.asarray(half, float)
    out = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)
    return out - r


def plane(p, n, d=0.0):
    """Half-space n.p + d <= 0 is inside (n need not be unit)."""
    n = np.asarray(n, float)
    return (p @ n) / np.linalg.norm(n) + d


def torus_y(p, c, R, r, sx=1.0, sz=1.0):
    """Torus around the Y axis; sx/sz make the ring elliptical (approximate)."""
    q = p - np.asarray(c, float)
    ring = np.sqrt((q[:, 0] / sx) ** 2 + (q[:, 2] / sz) ** 2) - R
    return np.sqrt(ring * ring + q[:, 1] ** 2) - r


# ------------------------------------------------------------- operators ---

def smin(a, b, k):
    """Polynomial smooth minimum (smooth union), blend radius k."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    """Smooth maximum (smooth intersection / subtraction with -b)."""
    return -smin(-a, -b, k)


def basis(forward, up=(0, 1, 0)):
    """3x3 world->local matrix whose local +y is `forward` (unit), for oriented primitives."""
    f = np.asarray(forward, float)
    f = f / np.linalg.norm(f)
    u = np.asarray(up, float)
    if abs(float(f @ u)) > 0.95:
        u = np.array([0.0, 0.0, 1.0])
    x = np.cross(u, f)
    x /= np.linalg.norm(x)
    z = np.cross(x, f)
    return np.stack([x, f, z])


# ---------------------------------------------------------------- noise ----

def _hash(ix, iy, iz, seed):
    h = np.sin(ix * 127.1 + iy * 311.7 + iz * 74.7 + seed * 13.37) * 43758.5453
    return h - np.floor(h)


def noise3(p, seed=0):
    """Smooth value noise in [-1, 1]."""
    i = np.floor(p)
    f = p - i
    u = f * f * (3 - 2 * f)
    ix, iy, iz = i[:, 0], i[:, 1], i[:, 2]
    out = 0.0
    for dx in (0, 1):
        wx = u[:, 0] if dx else 1 - u[:, 0]
        for dy in (0, 1):
            wy = u[:, 1] if dy else 1 - u[:, 1]
            for dz in (0, 1):
                wz = u[:, 2] if dz else 1 - u[:, 2]
                out = out + _hash(ix + dx, iy + dy, iz + dz, seed) * wx * wy * wz
    return out * 2 - 1


# ---------------------------------------------------------- surface nets ---

_CORNERS = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]])
_EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]


def gradient(f, p, eps=1e-4):
    """Central-difference gradient of field f at points p."""
    g = np.empty_like(p)
    for k in range(3):
        d = np.zeros(3)
        d[k] = eps
        g[:, k] = f(p + d) - f(p - d)
    return g / (2 * eps)


def grid(lo, hi, cell):
    """Grid points (N, 3) and shape for mesh_values / mesh_sdf."""
    lo = np.asarray(lo, float)
    hi = np.asarray(hi, float)
    n = np.maximum(np.ceil((hi - lo) / cell).astype(int) + 1, 2)
    xs = lo[0] + np.arange(n[0]) * cell
    ys = lo[1] + np.arange(n[1]) * cell
    zs = lo[2] + np.arange(n[2]) * cell
    return np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3), tuple(n)


def mesh_sdf(f, lo, hi, cell, project=3, chunk=400_000):
    """Mesh the zero level set of f inside the box lo..hi with grid spacing `cell`.

    Surface nets: one vertex per surface cell (mean of edge crossings), one quad per
    sign-changing grid edge, then vertices are projected onto the true surface with a
    few Newton steps. Returns (verts, faces, normals) with outward normals and
    counter-clockwise faces.
    """
    G, n = grid(lo, hi, cell)
    vals = np.empty(len(G))
    for s in range(0, len(G), chunk):
        vals[s:s + chunk] = f(G[s:s + chunk])
    return mesh_values(vals.reshape(n), lo, cell, f, project)


def mesh_values(V, lo, cell, f=None, project=3):
    """Surface nets on precomputed grid values V (nx, ny, nz); f (optional) refines the vertices."""
    lo = np.asarray(lo, float)
    n = np.array(V.shape)
    inside = V < 0
    if inside.all() or not inside.any():
        return np.zeros((0, 3)), np.zeros((0, 3), np.int64), np.zeros((0, 3))
    # active cells: corners disagree
    cs = [inside[dx:n[0] - 1 + dx, dy:n[1] - 1 + dy, dz:n[2] - 1 + dz] for dx, dy, dz in _CORNERS]
    anyin = np.zeros_like(cs[0])
    allin = np.ones_like(cs[0])
    for c in cs:
        anyin |= c
        allin &= c
    active = anyin & ~allin
    idx = np.argwhere(active)
    if not len(idx):
        return np.zeros((0, 3)), np.zeros((0, 3), np.int64), np.zeros((0, 3))
    cell_id = -np.ones(active.shape, np.int64)
    cell_id[tuple(idx.T)] = np.arange(len(idx))
    # vertex = mean of the zero crossings on the cell's 12 edges
    acc = np.zeros((len(idx), 3))
    cnt = np.zeros(len(idx))
    base = idx
    for a, b in _EDGES:
        ca, cb = _CORNERS[a], _CORNERS[b]
        va = V[tuple((base + ca).T)]
        vb = V[tuple((base + cb).T)]
        m = (va < 0) != (vb < 0)
        if not m.any():
            continue
        t = va[m] / (va[m] - vb[m])
        pa = (base[m] + ca).astype(float)
        pb = (base[m] + cb).astype(float)
        acc[m] += pa + (pb - pa) * t[:, None]
        cnt[m] += 1
    verts = lo + (acc / np.maximum(cnt, 1)[:, None]) * cell
    # quads around sign-changing grid edges
    quads = []
    for axis in range(3):
        o1, o2 = [a for a in range(3) if a != axis]
        sl0 = [slice(None)] * 3
        sl1 = [slice(None)] * 3
        sl0[axis] = slice(0, n[axis] - 1)
        sl1[axis] = slice(1, n[axis])
        e = inside[tuple(sl0)] != inside[tuple(sl1)]
        # an edge needs the 4 cells around it: index > 0 in the other two axes, and < n-1
        e[tuple(slice(0, 1) if a == o1 else slice(None) for a in range(3))] = False
        e[tuple(slice(0, 1) if a == o2 else slice(None) for a in range(3))] = False
        lim = [n[0] - 1, n[1] - 1, n[2] - 1]
        if e.shape[o1] > lim[o1]:
            e[tuple(slice(lim[o1], None) if a == o1 else slice(None) for a in range(3))] = False
        if e.shape[o2] > lim[o2]:
            e[tuple(slice(lim[o2], None) if a == o2 else slice(None) for a in range(3))] = False
        pts = np.argwhere(e)
        if not len(pts):
            continue
        flip = inside[tuple(pts.T)]          # inside at the lower end -> orientation
        c = []
        for d1, d2 in ((0, 0), (1, 0), (1, 1), (0, 1)):
            q = pts.copy()
            q[:, o1] -= 1 - d1
            q[:, o2] -= 1 - d2
            c.append(cell_id[tuple(q.T)])
        c = np.stack(c, 1)
        ok = (c >= 0).all(1)
        c, flip = c[ok], flip[ok]
        # orientation: right-handed (axis, o1, o2) cycle gives +axis normal
        rh = (axis, o1, o2) in ((0, 1, 2), (1, 2, 0), (2, 0, 1))
        rev = flip if rh else ~flip
        c[rev] = c[rev][:, ::-1]
        quads.append(c)
    Q = np.vstack(quads)
    # split each quad along its shorter diagonal
    d02 = np.linalg.norm(verts[Q[:, 0]] - verts[Q[:, 2]], axis=1)
    d13 = np.linalg.norm(verts[Q[:, 1]] - verts[Q[:, 3]], axis=1)
    a = d02 <= d13
    t1 = np.where(a[:, None], Q[:, [0, 1, 2]], Q[:, [0, 1, 3]])
    t2 = np.where(a[:, None], Q[:, [0, 2, 3]], Q[:, [1, 2, 3]])
    faces = np.vstack([t1, t2])
    if f is None:
        fa, fb, fc = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
        fn = np.cross(fb - fa, fc - fa)
        nrm = np.zeros_like(verts)
        for k in range(3):
            np.add.at(nrm, faces[:, k], fn)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        return verts, faces, nrm
    # project onto the surface (Newton steps along the gradient), limited to one cell
    p0 = verts.copy()
    for _ in range(project):
        d = f(verts)
        g = gradient(f, verts, cell * 0.05)
        g2 = np.maximum((g * g).sum(1), 1e-12)
        verts = verts - (d / g2)[:, None] * g
        off = verts - p0
        ln = np.linalg.norm(off, axis=1)
        far = ln > cell
        verts[far] = p0[far] + off[far] * (cell / ln[far])[:, None]
    nrm = gradient(f, verts, cell * 0.25)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    # make winding agree with the field normal
    fa, fb, fc = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    fn = np.cross(fb - fa, fc - fa)
    wrong = (fn * (nrm[faces[:, 0]] + nrm[faces[:, 1]] + nrm[faces[:, 2]])).sum(1) < 0
    faces[wrong] = faces[wrong][:, ::-1]
    area = np.linalg.norm(fn, axis=1)
    faces = faces[area > 1e-14]
    return verts, faces, nrm


def relax(verts, faces, normals=None, iters=1, amount=0.3):
    """Tangential Laplacian relaxation (evens out triangle sizes, keeps the shape)."""
    v = verts.copy()
    n = len(v)
    for _ in range(iters):
        acc = np.zeros_like(v)
        cnt = np.zeros(n)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            np.add.at(acc, faces[:, a], v[faces[:, b]])
            np.add.at(cnt, faces[:, a], 1)
        avg = acc / np.maximum(cnt, 1)[:, None]
        d = avg - v
        if normals is not None:
            d -= (d * normals).sum(1, keepdims=True) * normals
        v = v + d * amount
    return v
