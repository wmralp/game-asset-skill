"""Tiny numpy software renderer: previews of 3D props and pre-rendered sprites.

Use it to LOOK at every model you make (turntable contact sheet) and to turn
3D props into 2D sprites for isometric or 2.5D games (ortho=True).

Transparency is handled: alpha-blended materials (glass, potions, windows) are
drawn back-to-front over the opaque pass, and additive FX faces (unlit halos,
portals, beams) are accumulated, blurred and added on top, so previews and
sprites match what the engines show.
"""
import math

import numpy as np
from PIL import Image, ImageFilter

from gamekit.palette import rgba
from .export3d import srgb_to_linear


def _lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def _look(eye, target):
    f = target - eye
    f /= np.linalg.norm(f)
    up = np.array([0.0, 1.0, 0.0])
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return r, u, f


def _box_blur(img, r):
    """Separable box blur (edge clamped) for a float (H, W, 3) image."""
    if r < 1:
        return img
    k = 2 * r + 1
    p = np.pad(img, ((r, r), (0, 0), (0, 0)), mode="edge")
    cs = np.cumsum(p, axis=0, dtype=np.float64)
    cs = np.concatenate([np.zeros_like(cs[:1]), cs], axis=0)
    img = ((cs[k:] - cs[:-k]) / k).astype(np.float32)
    p = np.pad(img, ((0, 0), (r, r), (0, 0)), mode="edge")
    cs = np.cumsum(p, axis=1, dtype=np.float64)
    cs = np.concatenate([np.zeros_like(cs[:, :1]), cs], axis=1)
    return ((cs[:, k:] - cs[:, :-k]) / k).astype(np.float32)


def _sample(tex, x, y):
    """Bilinear texture lookup at pixel coordinates (clamped)."""
    h, w = tex.shape[:2]
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    a, b = tex[y0, x0], tex[y0, x0 + 1]
    c, d = tex[y0 + 1, x0], tex[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def render(mesh, size=512, yaw=35, pitch=22, fov=28, ortho=False, ss=2, outline="#000000",
           outline_px=None, shadow=True, light=(-0.5, 0.85, 0.55), bg=None, toon=False, margin=0.12,
           fx=True):
    """Render a Mesh to an RGBA image (transparent background unless bg is given)."""
    W = H = size * ss
    lo, hi = mesh.bounds()
    center = (lo + hi) / 2
    radius = np.linalg.norm(hi - lo) / 2 or 1
    yr, pr = math.radians(yaw), math.radians(pitch)
    dirv = np.array([math.sin(yr) * math.cos(pr), math.sin(pr), math.cos(yr) * math.cos(pr)])
    half = math.tan(math.radians(fov) / 2)
    dist = radius / math.sin(math.radians(fov) / 2) * (1 + margin)
    eye = center + dirv * dist
    r, u, f = _look(eye, center)
    scale_o = radius * (1 + margin)

    def project(P):
        d = P - eye
        x, y, z = d @ r, d @ u, d @ f
        if ortho:
            sx = x / scale_o
            sy = y / scale_o
        else:
            sx = x / (z * half)
            sy = y / (z * half)
        return np.stack([(sx * 0.5 + 0.5) * W, (0.5 - sy * 0.5) * H, z], -1)

    img = np.zeros((H, W, 3), np.float32)
    alpha = np.zeros((H, W), np.float32)       # visibility mask (shadow, geometry, glow)
    zbuf = np.full((H, W), np.inf, np.float32)

    # soft contact shadow on the ground plane
    if shadow:
        rr = max(hi[0] - lo[0], hi[2] - lo[2]) * 0.55
        ang = np.linspace(0, 2 * math.pi, 48)
        ring = np.stack([center[0] + rr * np.cos(ang), np.full_like(ang, lo[1]), center[2] + rr * np.sin(ang)], 1)
        pts = project(ring)[:, :2]
        sh = Image.new("L", (W, H), 0)
        from PIL import ImageDraw
        ImageDraw.Draw(sh).polygon([tuple(p) for p in pts], fill=110)
        sh = np.array(sh.filter(ImageFilter.GaussianBlur(W * 0.02)), np.float32) / 255
        alpha = sh.copy()

    V = project(mesh.v)
    tri = mesh.f
    a, b, c = mesh.v[tri[:, 0]], mesh.v[tri[:, 1]], mesh.v[tri[:, 2]]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    L2 = np.array([0.6, 0.3, -0.7])
    L2 /= np.linalg.norm(L2)
    nm = len(mesh.materials)
    base = np.array([srgb_to_linear(rgba(mesh.materials[k].color)[:3]) for k in range(nm)]).reshape(nm, 3)
    rough = np.array([m.roughness for m in mesh.materials])
    malpha = np.array([float(getattr(m, "alpha", 1.0)) for m in mesh.materials])
    munlit = np.array([bool(getattr(m, "unlit", False)) for m in mesh.materials])
    mdbl = np.array([bool(getattr(m, "double_sided", False)) for m in mesh.materials])
    mstrength = np.array([float(getattr(m, "emissive_strength", 1.0)) if m.emissive else 0.0 for m in mesh.materials])
    diff = np.clip(n @ L, 0, 1)
    if toon:
        diff = np.where(diff > 0.45, 1.0, 0.45)
    fill = np.clip(n @ L2, 0, 1) * 0.25
    hemi = 0.30 + 0.18 * n[:, 1]                       # sky from above, ground bounce below
    view = -f
    hvec = (L + view)
    hvec /= np.linalg.norm(hvec)
    spec = (np.clip(n @ hvec, 0, 1) ** 40) * (1 - rough[mesh.fm]) * 0.6
    rim = (1 - np.clip(n @ view, 0, 1)) ** 3 * 0.15
    col = base[mesh.fm] * (hemi + diff * 0.95 + fill)[:, None] + (spec + rim)[:, None]
    if (mstrength > 0).any():
        col = col + base[mesh.fm] * (mstrength[mesh.fm] * 0.55)[:, None]     # soft self-glow in previews

    textured = getattr(mesh, "texture", None) is not None and getattr(mesh, "uv", None) is not None
    if textured:
        tex_lin = srgb_to_linear(np.asarray(mesh.texture.convert("RGB"), np.float32)).astype(np.float32)
        th, tw = tex_lin.shape[:2]
        tuv = mesh.uv[tri]                                # (M, 3, 2) 0..1, top-left origin
        tpaint = np.array([getattr(mesh.materials[k], "texture", None) in ("painted", "pbr") for k in range(nm)], bool)[mesh.fm]
        if getattr(mesh, "tex_unlit", False):
            tshade = np.ones(len(tri))                    # the paint already holds the light
        else:
            tshade = hemi + diff * 0.95 + fill

    msmooth = np.array([bool(getattr(m, "smooth", False)) for m in mesh.materials], bool)
    fsmooth = (msmooth[mesh.fm] if nm else np.zeros(len(tri), bool)) | bool(getattr(mesh, "smooth", False))
    if fsmooth.any():
        vn = getattr(mesh, "vn", None)
        if vn is None or len(vn) != len(mesh.v):
            from .mesh import vertex_normals
            vn = vertex_normals(mesh)
        vn = np.asarray(vn, np.float64)

    def shade_px(nrm, i):
        """Per-pixel lighting with interpolated normals (smooth faces)."""
        nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        d = np.clip(nrm @ L, 0, 1)
        if toon:
            d = np.where(d > 0.45, 1.0, 0.45)
        fl = np.clip(nrm @ L2, 0, 1) * 0.25
        he = 0.30 + 0.18 * nrm[:, 1]
        sp = (np.clip(nrm @ hvec, 0, 1) ** 40) * (1 - rough[mesh.fm[i]]) * 0.6
        ri = (1 - np.clip(nrm @ view, 0, 1)) ** 3 * 0.15
        c = base[mesh.fm[i]][None, :] * (he + d * 0.95 + fl)[:, None] + (sp + ri)[:, None]
        if mstrength[mesh.fm[i]] > 0:
            c = c + base[mesh.fm[i]][None, :] * mstrength[mesh.fm[i]] * 0.55
        return c

    P = V[tri]                                           # (M, 3, 3)
    facing = ((P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) -
              (P[:, 1, 1] - P[:, 0, 1]) * (P[:, 2, 0] - P[:, 0, 0])) < 0   # CCW in world -> CW in screen (y down)
    fm = mesh.fm
    kind = np.where(munlit[fm], 2, np.where(malpha[fm] < 0.999, 1, 0))
    dbl = mdbl[fm]
    draw = facing | dbl

    def bary(i):
        p = P[i]
        x0, x1 = int(max(0, math.floor(p[:, 0].min()))), int(min(W - 1, math.ceil(p[:, 0].max())))
        y0, y1 = int(max(0, math.floor(p[:, 1].min()))), int(min(H - 1, math.ceil(p[:, 1].max())))
        if x1 < x0 or y1 < y0:
            return None
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            return None
        ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1].astype(np.float32) + 0.5
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not inside.any():
            return None
        z = w0 * az + w1 * bz + w2 * cz
        return x0, x1, y0, y1, inside, z, w0, w1, w2

    # ---- opaque pass (z-buffered)
    for i in np.nonzero(draw & (kind == 0))[0]:
        bb = bary(i)
        if bb is None:
            continue
        x0, x1, y0, y1, inside, z = bb[:6]
        zb = zbuf[y0:y1 + 1, x0:x1 + 1]
        hit = inside & (z < zb)
        zb[hit] = z[hit]
        if textured and tpaint[i]:
            w0, w1, w2 = bb[6][hit], bb[7][hit], bb[8][hit]
            uvc = tuv[i]
            uu = (w0 * uvc[0, 0] + w1 * uvc[1, 0] + w2 * uvc[2, 0]) * tw - 0.5
            vv = (w0 * uvc[0, 1] + w1 * uvc[1, 1] + w2 * uvc[2, 1]) * th - 0.5
            img[y0:y1 + 1, x0:x1 + 1][hit] = _sample(tex_lin, uu, vv) * tshade[i]
        elif fsmooth[i]:
            w0, w1, w2 = bb[6][hit], bb[7][hit], bb[8][hit]
            t = tri[i]
            nrm = w0[:, None] * vn[t[0]] + w1[:, None] * vn[t[1]] + w2[:, None] * vn[t[2]]
            img[y0:y1 + 1, x0:x1 + 1][hit] = shade_px(nrm, i)
        else:
            img[y0:y1 + 1, x0:x1 + 1][hit] = col[i]
        alpha[y0:y1 + 1, x0:x1 + 1][hit] = 1.0

    # ---- transparent pass (alpha blend, back-to-front, single layer depth)
    tsel = np.nonzero(draw & (kind == 1))[0]
    if len(tsel):
        order = tsel[np.argsort(-P[tsel][:, :, 2].mean(1))]
        zt = np.full((H, W), np.inf, np.float32)
        for i in order:
            bb = bary(i)
            if bb is None:
                continue
            x0, x1, y0, y1, inside, z = bb[:6]
            zb = zbuf[y0:y1 + 1, x0:x1 + 1]
            ztb = zt[y0:y1 + 1, x0:x1 + 1]
            hit = inside & (z < zb) & (z < ztb)
            if not hit.any():
                continue
            al = malpha[fm[i]]
            sl = img[y0:y1 + 1, x0:x1 + 1]
            sl[hit] = (col[i] * al + sl[hit] * (1.0 - al)).astype(np.float32)
            ztb[hit] = z[hit]
            alpha[y0:y1 + 1, x0:x1 + 1][hit] = 1.0

    # ---- additive FX pass (unlit glow faces): accumulate, blur, add
    fsel = np.nonzero(draw & (kind == 2))[0] if fx else np.empty(0, np.int64)
    if len(fsel):
        fxb = np.zeros((H, W, 3), np.float32)
        for i in fsel:
            bb = bary(i)
            if bb is None:
                continue
            x0, x1, y0, y1, inside, z = bb[:6]
            zb = zbuf[y0:y1 + 1, x0:x1 + 1]
            hit = inside & (z <= zb + radius * 0.03)
            if not hit.any():
                continue
            k = malpha[fm[i]] * mstrength[fm[i]] * 0.5
            fxb[y0:y1 + 1, x0:x1 + 1][hit] += base[fm[i]] * k
        br = max(1, int(round(W * 0.004)))
        fxb = _box_blur(_box_blur(fxb, br), br)
        img += fxb
        alpha = np.maximum(alpha, np.clip(fxb.max(axis=2) * 1.6, 0, 1))

    obj = np.isfinite(zbuf)
    rgb = _lin2srgb(img)
    if outline:
        # silhouette + creases from depth discontinuities, thickness in final px
        k = outline_px if outline_px is not None else max(1.0, size / 160)
        zz = np.where(obj, zbuf, zbuf[obj].max() * 1.5 if obj.any() else 1)
        gx = np.abs(np.diff(zz, axis=1, append=zz[:, -1:]))
        gy = np.abs(np.diff(zz, axis=0, append=zz[-1:, :]))
        edge = ((gx + gy) > radius * 0.06).astype(np.uint8) * 255
        sil = Image.fromarray((obj * 255).astype(np.uint8))
        grown = sil.filter(ImageFilter.MaxFilter(int(k * ss) * 2 + 1))
        e = Image.fromarray(edge).filter(ImageFilter.MaxFilter(max(1, int(k * ss * 0.6)) * 2 + 1))
        ink = np.array(grown, np.float32) / 255
        crease = (np.array(e, np.float32) / 255) * obj
        oc = np.array(rgba(outline)[:3], np.float32) / 255
        ring = ink * (1 - obj)
        rgb = np.where(ring[..., None] > 0, oc, rgb)
        rgb = rgb * (1 - crease[..., None] * 0.55) + oc * crease[..., None] * 0.55
        alpha = np.maximum(alpha, ring)
    out = np.dstack([rgb * 255, alpha * 255]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    if bg:
        b = Image.new("RGBA", im.size, rgba(bg))
        b.alpha_composite(im)
        im = b
    return im.resize((size, size), Image.LANCZOS)


def turntable(mesh, frames=8, size=256, **kw):
    """Frames rotating around the model (sprite sheet for 8-direction games, or a review sheet)."""
    yaw0 = kw.pop("yaw", 35)
    return [render(mesh, size, yaw=yaw0 + i * 360 / frames, **kw) for i in range(frames)]


def iso_sprite(mesh, size=256, direction=0, **kw):
    """Orthographic true-isometric view (yaw 45 + 90*direction, pitch 30) for 2.5D / isometric tiles."""
    return render(mesh, size, yaw=45 + 90 * direction, pitch=30, ortho=True, **kw)
