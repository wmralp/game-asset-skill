"""Minimal triangle-mesh toolkit for low-poly game props (numpy only).

Conventions (match glTF, Godot, Unity after import, three.js):
  * Y is up, units are metres, a prop's pivot is at the centre of its base.
  * Triangles are counter-clockwise when seen from outside (outward normals).
  * Every face carries a material index into Mesh.materials.
"""
import math

import numpy as np


class Material:
    def __init__(self, name, color, roughness=0.8, metallic=0.0, emissive=None):
        self.name = name
        self.color = color            # sRGB hex or (r, g, b)
        self.roughness = roughness
        self.metallic = metallic
        self.emissive = emissive      # sRGB hex or None

    def __repr__(self):
        return "Material(%s, %s)" % (self.name, self.color)


class Mesh:
    def __init__(self, verts=None, faces=None, mat=0, materials=None, name="mesh"):
        self.v = np.zeros((0, 3), np.float64) if verts is None else np.asarray(verts, np.float64)
        self.f = np.zeros((0, 3), np.int64) if faces is None else np.asarray(faces, np.int64)
        self.fm = np.full(len(self.f), mat, np.int64)
        self.materials = materials or []
        self.name = name

    # ---- transforms (all return self for chaining) -----------------------
    def translate(self, x=0, y=0, z=0):
        self.v = self.v + np.array([x, y, z])
        return self

    def scale(self, sx=1, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self.v = self.v * np.array([sx, sy, sz])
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
        return self

    def set_material(self, index):
        self.fm[:] = index
        return self

    def copy(self):
        m = Mesh(self.v.copy(), self.f.copy(), 0, list(self.materials), self.name)
        m.fm = self.fm.copy()
        return m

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


def merge(*meshes, name="mesh"):
    """Join meshes; materials are concatenated and de-duplicated by name."""
    out = Mesh(name=name)
    mats, index = [], {}
    vs, fs, fms = [], [], []
    off = 0
    for m in meshes:
        remap = []
        for mat in (m.materials or [Material("default", "#CCCCCC")]):
            if mat.name not in index:
                index[mat.name] = len(mats)
                mats.append(mat)
            remap.append(index[mat.name])
        vs.append(m.v)
        fs.append(m.f + off)
        fms.append(np.array(remap)[m.fm] if len(m.fm) else m.fm)
        off += len(m.v)
    out.v = np.vstack(vs)
    out.f = np.vstack(fs)
    out.fm = np.concatenate(fms)
    out.materials = mats
    return out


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
    n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
    n2 /= np.linalg.norm(n2, axis=1, keepdims=True)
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
