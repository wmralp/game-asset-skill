"""Minimal triangle-mesh toolkit for low-poly game props (numpy only).

Conventions (match glTF, Godot, Unity after import, three.js):
  * Y is up, units are metres, a prop's pivot is at the centre of its base.
  * Triangles are counter-clockwise when seen from outside (outward normals).
  * Every face carries a material index into Mesh.materials.
"""
import math

import numpy as np


class Material:
    """PBR material. Only `name` and `color` are required.

    emissive          sRGB hex glow colour (None = not emissive)
    emissive_strength HDR multiplier for the glow (used by cinematic renders / glTF / Unity)
    alpha             1 = opaque, < 1 = transparent (glTF BLEND, Unity transparent)
    unlit             True = FX / glow card: ignores lights, drawn additively by the cinematic
                      renderer, exported as KHR_materials_unlit + BLEND. A material with
                      alpha < 1 but unlit=False is ordinary alpha-blended glass/ice.
    double_sided      True = visible from both sides (leaves, cloth, FX)
    texture           optional name of a PBR texture set (see references/3d-guide.md)
    smooth            True = smooth-shaded (organic parts: skin, cloth, hair of characters)
    """

    def __init__(self, name, color, roughness=0.8, metallic=0.0, emissive=None,
                 emissive_strength=1.0, alpha=1.0, unlit=False, double_sided=False, texture=None,
                 smooth=False):
        self.name = name
        self.color = color            # sRGB hex or (r, g, b)
        self.roughness = roughness
        self.metallic = metallic
        self.emissive = emissive      # sRGB hex or None
        self.emissive_strength = float(emissive_strength)
        self.alpha = float(alpha)
        self.unlit = bool(unlit)
        self.double_sided = bool(double_sided)
        self.texture = texture
        self.smooth = bool(smooth)

    @property
    def fx(self):
        """FX materials are drawn additively in the cinematic renderer (glow, flames, beams)."""
        return self.unlit

    def __repr__(self):
        return "Material(%s, %s)" % (self.name, self.color)


class Mesh:
    def __init__(self, verts=None, faces=None, mat=0, materials=None, name="mesh"):
        self.v = np.zeros((0, 3), np.float64) if verts is None else np.asarray(verts, np.float64)
        self.f = np.zeros((0, 3), np.int64) if faces is None else np.asarray(faces, np.int64)
        self.fm = np.full(len(self.f), mat, np.int64)
        self.materials = materials or []
        self.name = name
        self.uv = None                # optional per-vertex UVs, shape (len(v), 2), glTF origin (top-left)
        self.texture = None           # optional baked base-colour image (PIL), see painted.bake()
        self.tex_unlit = False        # True = the texture already holds the lighting (hand-painted)
        self.tex_maps = None          # realistic PBR bake: {"normal", "orm", ...} PIL images (realistic.bake)
        self.smooth = False           # True = organic surface: smooth-shade (characters)
        self.vn = None                # optional per-vertex normals (len(v), 3)

    # ---- transforms (all return self for chaining) -----------------------
    def translate(self, x=0, y=0, z=0):
        self.v = self.v + np.array([x, y, z])
        return self

    def scale(self, sx=1, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self.v = self.v * np.array([sx, sy, sz])
        self.vn = None
        if sx * sy * sz < 0:
            self.f = self.f[:, ::-1].copy()
        return self

    def rotate(self, axis="y", degrees=0):
        a = math.radians(degrees)
        c, s = math.cos(a), math.sin(a)
        R = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]],
             "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
             "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
        self.v = self.v @ np.array(R).T
        if self.vn is not None:
            self.vn = self.vn @ np.array(R).T
        return self

    def set_material(self, index):
        self.fm[:] = index
        return self

    def copy(self):
        m = Mesh(self.v.copy(), self.f.copy(), 0, list(self.materials), self.name)
        m.fm = self.fm.copy()
        m.uv = None if self.uv is None else self.uv.copy()
        m.texture = self.texture
        m.tex_unlit = self.tex_unlit
        m.tex_maps = dict(self.tex_maps) if getattr(self, "tex_maps", None) else None
        m.smooth = self.smooth
        m.vn = None if self.vn is None else self.vn.copy()
        for k in ("skin", "anims"):
            if hasattr(self, k):
                setattr(m, k, getattr(self, k))
        return m

    def flip(self):
        """Reverse triangle winding (use after mirroring by hand)."""
        self.f = self.f[:, ::-1].copy()
        return self

    def mirror(self, axis="x"):
        """Mirror across a plane through the origin; winding is fixed automatically."""
        i = {"x": 0, "y": 1, "z": 2}[axis]
        s = [1.0, 1.0, 1.0]
        s[i] = -1.0
        self.v = self.v * np.array(s)
        self.vn = None
        self.f = self.f[:, ::-1].copy()
        return self

    def transform(self, matrix):
        """Apply a 3x3 (rotation/scale) or 4x4 homogeneous matrix."""
        M = np.asarray(matrix, np.float64)
        if M.shape == (4, 4):
            v = self.v @ M[:3, :3].T + M[:3, 3]
            if np.linalg.det(M[:3, :3]) < 0:
                self.f = self.f[:, ::-1].copy()
            self.v = v
            self.vn = None
        elif M.shape == (3, 3):
            if np.linalg.det(M) < 0:
                self.f = self.f[:, ::-1].copy()
            self.v = self.v @ M.T
            self.vn = None
        else:
            raise ValueError("matrix must be 3x3 or 4x4")
        return self

    def weld(self, eps=1e-5):
        """Merge duplicate vertices, remap faces, drop degenerate triangles (smaller export)."""
        if not len(self.v):
            return self
        key = np.round(self.v / eps).astype(np.int64)
        if self.uv is not None:        # keep UV seams: only merge corners that share a UV too
            key = np.hstack([key, np.round(self.uv / 1e-6).astype(np.int64)])
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        inv = np.asarray(inv).reshape(-1)
        self.v = self.v[first]
        if self.uv is not None:
            self.uv = self.uv[first]
        if self.vn is not None and len(self.vn) == len(inv):
            self.vn = self.vn[first]
        self.f = inv[self.f]
        keep = (self.f[:, 0] != self.f[:, 1]) & (self.f[:, 1] != self.f[:, 2]) & (self.f[:, 0] != self.f[:, 2])
        self.f, self.fm = self.f[keep], self.fm[keep]
        return self.drop_degenerate()

    def decimate(self, ratio=0.5, min_tris=12):
        """Cheap LOD: vertex-cluster decimation. Returns a new mesh with about `ratio`
        of the triangles (keeps material assignment, pivot and bounds)."""
        tris = len(self.f)
        copy = self.copy()
        if tris <= min_tris or ratio >= 0.999 or not len(self.v):
            return copy
        lo, hi = self.v.min(0), self.v.max(0)
        ext = float(np.max(hi - lo)) or 1.0
        target = max(4, int(round(tris * ratio)))
        best = None
        for frac in np.linspace(0.012, 0.6, 28):
            cell = frac * ext
            keys = np.floor((self.v - lo) / cell + 1e-9).astype(np.int64)
            _, inv = np.unique(keys, axis=0, return_inverse=True)
            k = int(inv.max()) + 1
            rep = np.zeros((k, 3))
            cnt = np.zeros(k)
            np.add.at(rep, inv, self.v)
            np.add.at(cnt, inv, 1.0)
            rep /= cnt[:, None]
            f = inv[self.f]
            ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
            f2, fm2 = f[ok], self.fm[ok]
            if len(f2):
                a, b, c = rep[f2[:, 0]], rep[f2[:, 1]], rep[f2[:, 2]]
                area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
                f2, fm2 = f2[area > 1e-12], fm2[area > 1e-12]
            n = len(f2)
            if n < 4:
                continue
            score = abs(n - target) + (0 if n <= target else (n - target) * 4)
            if best is None or score < best[0]:
                # compact used vertices
                used, inv2 = np.unique(f2.ravel(), return_inverse=True)
                m = Mesh(rep[used], inv2.reshape(-1, 3), 0, list(self.materials), self.name)
                m.fm = fm2.astype(np.int64)
                best = (score, m)
        return best[1] if best is not None else copy

    # ---- queries ---------------------------------------------------------
    def bounds(self):
        return self.v.min(0), self.v.max(0)

    def face_normals(self):
        a, b, c = self.v[self.f[:, 0]], self.v[self.f[:, 1]], self.v[self.f[:, 2]]
        n = np.cross(b - a, c - a)
        ln = np.linalg.norm(n, axis=1, keepdims=True)
        return n / np.maximum(ln, 1e-12), ln[:, 0] / 2

    def drop_degenerate(self, eps=1e-10):
        _, area = self.face_normals()
        keep = area > eps
        self.f, self.fm = self.f[keep], self.fm[keep]
        return self

    def to_floor(self):
        """Move so the lowest point sits on y=0 and the base is centred on x/z."""
        lo, hi = self.bounds()
        return self.translate(-(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2)

    def triangle_count(self):
        return len(self.f)


def vertex_normals(mesh):
    """Area-weighted per-vertex normals (for smooth shading)."""
    v, f = mesh.v, mesh.f
    if not len(f):
        return np.zeros_like(v)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def merge(*meshes, name="mesh"):
    """Join meshes; materials are de-duplicated by name (same name = shared slot).

    Empty meshes are skipped. If two materials share a name but have a different
    look, the later one is renamed (`name_2`) so colours never bleed between parts.
    """
    out = Mesh(name=name)
    mats, index = [], {}
    vs, fs, fms = [], [], []
    off = 0
    for m in meshes:
        if len(m.v) == 0 or len(m.f) == 0:
            continue
        remap = []
        for mat in (m.materials or [Material("default", "#CCCCCC")]):
            key = (mat.name, str(mat.color), round(mat.roughness, 3), round(mat.metallic, 3), mat.emissive,
                   round(mat.emissive_strength, 3), round(mat.alpha, 3), mat.unlit, mat.double_sided, mat.texture,
                   getattr(mat, "smooth", False))
            nm = mat.name
            k = 2
            while nm in index and index[nm][0] != key:
                nm = "%s_%d" % (mat.name, k)
                k += 1
            if nm not in index:
                index[nm] = (key, len(mats))
                if nm != mat.name:
                    import copy as _copy
                    mat = _copy.copy(mat)
                    mat.name = nm
                mats.append(mat)
            remap.append(index[nm][1])
        vs.append(m.v)
        fs.append(m.f + off)
        fms.append(np.array(remap, np.int64)[m.fm] if len(m.fm) else m.fm.astype(np.int64))
        off += len(m.v)
    if vs:
        out.v = np.vstack(vs)
        out.f = np.vstack(fs)
        out.fm = np.concatenate(fms)
    out.materials = mats
    return out


def place(mesh, at=(0, 0, 0), rot=None, scale=None):
    """Convenience: scale, rotate (axis, degrees) or [(axis, deg), ...], then translate."""
    if scale is not None:
        mesh.scale(*(scale if isinstance(scale, (list, tuple)) else [scale]))
    if rot:
        for axis, deg in ([rot] if isinstance(rot, tuple) and len(rot) == 2 and isinstance(rot[0], str) else rot):
            mesh.rotate(axis, deg)
    mesh.translate(*at)
    return mesh


# ---------------------------------------------------------------- noise ----

def _hash3(p, seed):
    p = np.asarray(p, np.float64)
    h = np.sin(p @ np.array([127.1, 311.7, 74.7]) + seed * 17.13) * 43758.5453
    return h - np.floor(h)


def jitter(mesh, amount=0.05, seed=1, keep_floor=True):
    """Move each vertex randomly (same position -> same offset, so seams stay closed)."""
    key = np.round(mesh.v * 1000)
    off = np.stack([_hash3(key, seed + k) - 0.5 for k in range(3)], 1) * 2 * amount
    if keep_floor:
        off[mesh.v[:, 1] <= mesh.v[:, 1].min() + 1e-6, 1] = 0
    mesh.v = mesh.v + off
    return mesh


# ----------------------------------------------------------- primitives ----

def lathe(profile, segments=16, name="lathe", phase=0.0):
    """Revolve a profile [(radius, y), ...] around Y.

    Run the profile from the bottom centre outward, up the side, and back to
    the top centre (r=0 at both ends closes the caps). Few segments (6-10) give
    a faceted low-poly look; 16-32 give a round one.
    """
    prof = np.asarray(profile, np.float64)
    n = len(prof)
    th = np.linspace(0, 2 * math.pi, segments, endpoint=False) + math.radians(phase)
    V = []
    for r, y in prof:
        for t in th:
            V.append((r * math.cos(t), y, -r * math.sin(t)))
    F = []
    for i in range(n - 1):
        for j in range(segments):
            j2 = (j + 1) % segments
            a, b = i * segments + j, i * segments + j2
            c, d = (i + 1) * segments + j, (i + 1) * segments + j2
            F.append((a, b, c))
            F.append((b, d, c))
    return Mesh(V, F, name=name).drop_degenerate()


def cylinder(radius=0.5, height=1.0, segments=16, bevel=0.0, name="cylinder"):
    b = min(bevel, radius * 0.5, height * 0.5)
    if b > 0:
        prof = [(0, 0), (radius - b, 0), (radius, b), (radius, height - b), (radius - b, height), (0, height)]
    else:
        prof = [(0, 0), (radius, 0), (radius, height), (0, height)]
    return lathe(prof, segments, name)


def cone(radius=0.5, height=1.0, segments=12, name="cone"):
    return lathe([(0, 0), (radius, 0), (0, height)], segments, name)


def icosphere(radius=0.5, subdiv=1, name="sphere"):
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
         (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
         (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    for _ in range(subdiv):
        cache, F2 = {}, []

        def mid(i, j):
            k = (min(i, j), max(i, j))
            if k not in cache:
                m = (V[i] + V[j]) / 2
                V.append(m / np.linalg.norm(m))
                cache[k] = len(V) - 1
            return cache[k]
        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            F2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = F2
    return Mesh(np.array(V) * radius, F, name=name)


def box(w=1.0, h=1.0, d=1.0, bevel=0.0, name="box"):
    """Box with optional chamfered edges, base at y=0."""
    a, b, c = w / 2, h / 2, d / 2
    r = min(bevel, a, b, c) * 0.999
    V, F = [], []

    def tri(p, q, s):
        p, q, s = map(np.array, (p, q, s))
        if np.dot(np.cross(q - p, s - p), (p + q + s)) < 0:
            q, s = s, q
        k = len(V)
        V.extend([p, q, s])
        F.append((k, k + 1, k + 2))

    def quad(p, q, s, t):
        tri(p, q, s)
        tri(p, s, t)
    ext = np.array([a, b, c])
    inn = ext - r
    for ax in range(3):
        for sg in (-1, 1):
            u, v = [i for i in range(3) if i != ax]
            pts = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3)
                p[ax] = sg * ext[ax]
                p[u] = su * inn[u]
                p[v] = sv * inn[v]
                pts.append(p)
            quad(*pts)
    if r > 0:
        for ax in range(3):                     # 12 edge strips
            u, v = [i for i in range(3) if i != ax]
            for su in (-1, 1):
                for sv in (-1, 1):
                    def P(sa, on):
                        p = np.zeros(3)
                        p[ax] = sa * inn[ax]
                        p[u] = su * (ext[u] if on == "u" else inn[u])
                        p[v] = sv * (ext[v] if on == "v" else inn[v])
                        return p
                    quad(P(-1, "u"), P(1, "u"), P(1, "v"), P(-1, "v"))
        for sx in (-1, 1):                      # 8 corner triangles
            for sy in (-1, 1):
                for sz in (-1, 1):
                    s = np.array([sx, sy, sz])
                    pts = []
                    for ax in range(3):
                        p = s * inn
                        p[ax] = s[ax] * ext[ax]
                        pts.append(p)
                    tri(*pts)
    m = Mesh(np.array(V), F, name=name)
    return m.translate(0, b, 0)


# ------------------------------------------------------------- extrusion ----

def _area(poly):
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def triangulate(poly):
    """Ear clipping for a simple polygon (list of (x, y)), returns CCW index triples."""
    P = np.asarray(poly, float)
    idx = list(range(len(P)))
    if _area(P) < 0:
        idx.reverse()
    tris = []

    def inside(p, a, b, c):
        d1 = (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])
        d2 = (p[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (p[1] - c[1])
        d3 = (p[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (p[1] - a[1])
        neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        return not (neg and pos)
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        n = len(idx)
        for k in range(n):
            i0, i1, i2 = idx[(k - 1) % n], idx[k], idx[(k + 1) % n]
            a, b, c = P[i0], P[i1], P[i2]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-12:
                continue
            if any(inside(P[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def _offset(poly, d):
    """Inset (d<0) / outset (d>0) a CCW polygon along mitred vertex normals."""
    P = np.asarray(poly, float)
    prv, nxt = np.roll(P, 1, 0), np.roll(P, -1, 0)
    e1, e2 = P - prv, nxt - P
    n1 = np.stack([e1[:, 1], -e1[:, 0]], 1)
    n2 = np.stack([e2[:, 1], -e2[:, 0]], 1)
    n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-12)
    n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-12)
    m = n1 + n2
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    cos = np.clip((m * n1).sum(1), 0.35, 1)
    return P + m * (d / cos)[:, None]


def _simple(poly):
    """True if no two non-adjacent edges of the polygon cross."""
    P = np.asarray(poly, float)
    n = len(P)
    A, B = P, np.roll(P, -1, 0)
    for i in range(n):
        p, r = A[i], B[i] - A[i]
        q, sv = A, B - A
        den = r[0] * sv[:, 1] - r[1] * sv[:, 0]
        ok = np.abs(den) > 1e-12
        qp = q - p
        t = np.where(ok, (qp[:, 0] * sv[:, 1] - qp[:, 1] * sv[:, 0]) / np.where(ok, den, 1), -1)
        u = np.where(ok, (qp[:, 0] * r[1] - qp[:, 1] * r[0]) / np.where(ok, den, 1), -1)
        hit = ok & (t > 1e-6) & (t < 1 - 1e-6) & (u > 1e-6) & (u < 1 - 1e-6)
        hit[[i, (i - 1) % n, (i + 1) % n]] = False
        if hit.any():
            return False
    return True


def resample(poly, n):
    """Even spacing along the outline (avoids crowded points at cusps)."""
    P = np.asarray(poly, float)
    Q = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, cum[-1], n, endpoint=False)
    x = np.interp(t, cum, Q[:, 0])
    y = np.interp(t, cum, Q[:, 1])
    return list(zip(x, y))


def extrude(poly, depth=0.2, bevel=0.0, name="extrude"):
    """Extrude a 2D outline (x right, y up) along Z, centred on z=0, optional bevel."""
    P = np.asarray(poly, float)
    if _area(P) < 0:
        P = P[::-1]
    n = len(P)
    hz = depth / 2
    b = min(bevel, hz * 0.9)
    inner = None
    while b > 1e-6:
        inner = _offset(P, -b)
        if _area(inner) > 0 and len(triangulate(inner)) == n - 2 and _simple(inner):
            break
        b *= 0.5          # inset crossed itself (sharp tip / cusp): try a smaller bevel
        inner = None
    if inner is not None:
        rings = [(inner, -hz), (P, -hz + b), (P, hz - b), (inner, hz)]
    else:
        rings = [(P, -hz), (P, hz)]
    V = []
    for ring, z in rings:
        for x, y in ring:
            V.append((x, y, z))
    F = []
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            a, bb = r * n + i, r * n + j
            c, d = (r + 1) * n + i, (r + 1) * n + j
            F.append((a, bb, d))
            F.append((a, d, c))
    cap = triangulate(rings[0][0])
    top_off = (len(rings) - 1) * n
    for i0, i1, i2 in cap:
        F.append((top_off + i0, top_off + i1, top_off + i2))   # front (+Z), CCW
        F.append((i0, i2, i1))                                  # back (-Z), reversed
    return Mesh(V, F, name=name).drop_degenerate()


# --------------------------------------------------------- 2D outlines ----

def star_outline(r=0.5, points=5, inner=0.45):
    return [((r if i % 2 == 0 else r * inner) * math.cos(math.pi / 2 + i * math.pi / points),
             (r if i % 2 == 0 else r * inner) * math.sin(math.pi / 2 + i * math.pi / points))
            for i in range(points * 2)]


def heart_outline(r=0.5, n=40):
    """Heart outline, evenly resampled."""
    pts = []
    for i in range(400):
        t = i / 400 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x * r / 17, y * r / 17))
    return resample(pts, n)


def circle_outline(r=0.5, n=24):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ------------------------------------------------- extended primitives ----

def uv_sphere(radius=0.5, segments=12, rings=8, name="sphere"):
    """Smooth-lathe sphere with its base at y=0, pivot centred on the vertical axis."""
    prof = [(0.0, -radius)]
    for i in range(1, rings):
        a = -math.pi / 2 + math.pi * i / rings
        prof.append((radius * math.cos(a), radius * math.sin(a)))
    prof.append((0.0, radius))
    return lathe(prof, segments, name).translate(0, radius, 0)


def capsule(radius=0.3, height=1.0, segments=12, cap_rings=3, name="capsule"):
    """Pill shape: cylinder of `height` with hemispherical caps; total height = height + 2*radius."""
    prof = [(0.0, 0.0)]
    for i in range(1, cap_rings + 1):
        a = -math.pi / 2 + (math.pi / 2) * i / cap_rings
        prof.append((radius * math.cos(a), radius + radius * math.sin(a)))
    for i in range(1, cap_rings + 1):
        a = (math.pi / 2) * i / cap_rings
        prof.append((radius * math.cos(a), radius + height + radius * math.sin(a)))
    prof.append((0.0, 2 * radius + height))
    return lathe(prof, segments, name)


def torus(R=0.5, r=0.15, seg_major=16, seg_minor=8, name="torus"):
    """Doughnut lying in the XZ plane (hole axis = Y), centred on the origin."""
    V, F = [], []
    for i in range(seg_major):
        u = 2 * math.pi * i / seg_major
        cu, su = math.cos(u), math.sin(u)
        for j in range(seg_minor):
            v = 2 * math.pi * j / seg_minor
            cv, sv = math.cos(v), math.sin(v)
            V.append(((R + r * cv) * cu, r * sv, (R + r * cv) * su))
    for i in range(seg_major):
        i2 = (i + 1) % seg_major
        for j in range(seg_minor):
            j2 = (j + 1) % seg_minor
            A, B = i * seg_minor + j, i2 * seg_minor + j
            C, D = i * seg_minor + j2, i2 * seg_minor + j2
            F.append((A, C, B))
            F.append((B, C, D))
    return Mesh(V, F, name=name).drop_degenerate()


def tube(path, radius=0.1, segments=8, caps=True, name="tube"):
    """Sweep a circle along a 3D polyline (pipes, handles, branches, ropes, bows, cables)."""
    P = np.asarray(path, float)
    n = len(P)
    if n < 2:
        raise ValueError("tube needs at least 2 points")
    tang = np.zeros_like(P)
    tang[1:-1] = P[2:] - P[:-2]
    tang[0] = P[1] - P[0]
    tang[-1] = P[-1] - P[-2]
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-12)
    t0 = tang[0]
    ref = np.array([0.0, 1.0, 0.0]) if abs(t0[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    nrm = np.cross(t0, ref)
    nrm /= np.linalg.norm(nrm)
    th = np.linspace(0, 2 * math.pi, segments, endpoint=False)
    V = []
    for i in range(n):
        t = tang[i]
        nrm = nrm - t * float(np.dot(nrm, t))
        ln = float(np.linalg.norm(nrm))
        if ln < 1e-9:
            ref = np.array([0.0, 1.0, 0.0]) if abs(t[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
            nrm = np.cross(t, ref)
            ln = float(np.linalg.norm(nrm))
        nrm = nrm / ln
        b = np.cross(t, nrm)
        for a in th:
            V.append(P[i] + radius * (math.cos(a) * nrm + math.sin(a) * b))
    F = []
    for i in range(n - 1):
        for j in range(segments):
            j2 = (j + 1) % segments
            A, B = i * segments + j, i * segments + j2
            C, D = (i + 1) * segments + j, (i + 1) * segments + j2
            F.append((A, B, C))
            F.append((B, D, C))
    if caps:
        V.append(P[0])
        c0 = len(V) - 1
        V.append(P[-1])
        c1 = len(V) - 1
        for j in range(segments):
            j2 = (j + 1) % segments
            F.append((c0, j2, j))
            F.append((c1, (n - 1) * segments + j, (n - 1) * segments + j2))
    return Mesh(V, F, name=name).drop_degenerate()


def catmull(points, samples=6, closed=False):
    """Smooth Catmull-Rom curve through `points` -> dense polyline for tube()/loft()."""
    P = np.asarray(points, float)
    n = len(P)
    if n < 3:
        return P
    out = []
    for i in range(n if closed else n - 1):
        p0 = P[(i - 1) % n] if (closed or i > 0) else 2 * P[0] - P[1]
        p1 = P[i % n]
        p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else 2 * P[-1] - P[-2]
        for k in range(samples):
            t = k / samples
            t2, t3 = t * t, t * t * t
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-1])
    return np.array(out)


def wedge(w=1.0, h=1.0, d=1.0, name="wedge"):
    """Triangular ramp: rises from y=0 at -x to y=h at +x, depth d along Z."""
    return extrude([(-w / 2, 0), (w / 2, 0), (w / 2, h)], d, name=name)


def plane(w=1.0, d=1.0, name="plane"):
    """Flat ground quad in the XZ plane at y=0 facing +Y."""
    a, b, c, e = (-w / 2, 0, -d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, d / 2), (w / 2, 0, d / 2)
    return Mesh([a, b, c, e], [(0, 2, 1), (1, 2, 3)], name=name)


def quad(p0, p1, p2, p3, name="quad"):
    """Single quad from 4 points given counter-clockwise as seen from the front."""
    return Mesh([p0, p1, p2, p3], [(0, 1, 2), (0, 2, 3)], name=name)


def disc(radius=0.5, segments=24, name="disc"):
    """Flat circle in the XZ plane facing +Y, centred on the origin."""
    V = [(radius * math.cos(2 * math.pi * i / segments), 0.0, -radius * math.sin(2 * math.pi * i / segments))
         for i in range(segments)]
    V.append((0.0, 0.0, 0.0))
    F = [(i, (i + 1) % segments, segments) for i in range(segments)]
    return Mesh(V, F, name=name).drop_degenerate()


def stairs(width=1.2, height=1.0, depth=1.4, steps=5, name="stairs"):
    """Solid staircase rising toward +Z (first step at -depth/2, top at +depth/2)."""
    run, rise = depth / steps, height / steps
    parts = []
    for i in range(steps):
        h = rise * (i + 1)
        b = box(width, h, run, name="step")
        b.translate(0, 0, -depth / 2 + run * (i + 0.5))
        parts.append(b)
    return merge(*parts, name=name)


def gear_outline(r=0.5, teeth=10, inner=0.74):
    """2D cog outline (for extrude)."""
    pts = []
    w = 2 * math.pi / teeth
    for i in range(teeth):
        a = i * w
        for ang, rr in ((a - 0.30 * w, r), (a + 0.30 * w, r), (a + 0.50 * w, r * inner), (a + w - 0.50 * w, r * inner)):
            pts.append((rr * math.cos(ang), rr * math.sin(ang)))
    return pts


def rounded_rect_outline(w=1.0, h=1.0, r=0.12, n=4):
    """2D rounded rectangle outline, counter-clockwise, centred on the origin."""
    r = min(r, w / 2, h / 2)
    pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -math.pi / 2), (w / 2 - r, h / 2 - r, 0.0),
                       (-w / 2 + r, h / 2 - r, math.pi / 2), (-w / 2 + r, -h / 2 + r, math.pi)):
        for k in range(n + 1):
            a = a0 + (math.pi / 2) * k / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ngon_outline(r=0.5, n=6, rot=0.0):
    """Regular polygon outline (counter-clockwise)."""
    return [(r * math.cos(2 * math.pi * i / n + rot), r * math.sin(2 * math.pi * i / n + rot)) for i in range(n)]


def leaf_outline(length=1.0, width=0.4, n=10):
    """Pointed leaf outline along +Y (base at origin), for extrude()."""
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((width / 2 * math.sin(math.pi * t) ** 0.8, length * t))
    for i in range(n - 1, 0, -1):
        t = i / n
        pts.append((-width / 2 * math.sin(math.pi * t) ** 0.8, length * t))
    return pts
