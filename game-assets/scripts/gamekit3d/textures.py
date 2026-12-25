"""Seamless (tileable) PBR texture sets and procedural skyboxes.

Every generator returns a dict of PIL images:
  albedo     sRGB colour, no lighting baked in
  normal     tangent-space normal map (OpenGL / +Y up: Godot, Blender, Unity
             with "OpenGL" convention). Use flip_green=True for DirectX / Unreal.
  roughness  grey, white = rough
  ao         ambient occlusion, white = open
  height     grey, white = high (for parallax / displacement)

All maps tile seamlessly because every noise is periodic over the image.
"""
import math

import numpy as np
from PIL import Image

from gamekit.palette import rgba, darken, lighten


# ------------------------------------------------------------- noise ----

def fbm(size, beta=2.0, seed=0, lowcut=1.0):
    """Periodic fractal noise by spectral synthesis, normalised to 0..1."""
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(size)[:, None] * size
    fx = np.fft.rfftfreq(size)[None, :] * size
    f = np.sqrt(fx ** 2 + fy ** 2)
    f[0, 0] = 1
    amp = 1 / np.maximum(f, lowcut) ** (beta / 2 + 0.5)
    amp[0, 0] = 0
    spec = amp * np.exp(2j * np.pi * rng.random(amp.shape))
    n = np.fft.irfft2(spec, s=(size, size))
    n -= n.min()
    return n / max(n.max(), 1e-9)


def stretch_noise(size, seed=0, sx=1, sy=12):
    """Anisotropic periodic noise (wood grain, grass blades)."""
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(size)[:, None] * size
    fx = np.fft.rfftfreq(size)[None, :] * size
    f = np.sqrt((fx * sx) ** 2 + (fy / sy * 4) ** 2)
    f[0, 0] = 1
    amp = 1 / f ** 1.6
    amp[0, 0] = 0
    n = np.fft.irfft2(amp * np.exp(2j * np.pi * rng.random(amp.shape)), s=(size, size))
    n -= n.min()
    return n / max(n.max(), 1e-9)


def voronoi(size, cells=8, seed=0, jitter=0.85):
    """Periodic Voronoi: returns (F1 distance, F2-F1 edge distance, cell id), distances in cell units."""
    rng = np.random.default_rng(seed)
    g = cells
    off = 0.5 + (rng.random((g, g, 2)) - 0.5) * jitter      # feature point inside each cell
    ys, xs = np.mgrid[0:size, 0:size] / size * g
    ix, iy = np.floor(xs).astype(int), np.floor(ys).astype(int)
    f1 = np.full(xs.shape, np.inf)
    f2 = np.full(xs.shape, np.inf)
    cid = np.zeros(xs.shape, np.int64)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = (ix + dx) % g, (iy + dy) % g
            px = ix + dx + off[cx, cy, 0]
            py = iy + dy + off[cx, cy, 1]
            d = np.hypot(xs - px, ys - py)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            cid = np.where(closer, cx * g + cy, cid)
            f1 = np.where(closer, d, f1)
    return f1, f2 - f1, cid


def _blur_wrap(a, r):
    if r <= 0:
        return a
    k = int(r * 3) | 1
    x = np.arange(k) - k // 2
    w = np.exp(-x ** 2 / (2 * r * r))
    w /= w.sum()
    out = a
    for axis in (0, 1):
        out = sum(np.roll(out, int(s), axis) * wi for s, wi in zip(x, w))
    return out


def _ramp(t, colors):
    """Map 0..1 to a list of sRGB colours."""
    cs = np.array([rgba(c)[:3] for c in colors], np.float32)
    xs = np.linspace(0, 1, len(cs))
    return np.stack([np.interp(t, xs, cs[:, k]) for k in range(3)], -1)


# ------------------------------------------------------------- maps ----

def normal_from_height(h, strength=4.0, flip_green=False):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength * h.shape[0] / 256
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength * h.shape[0] / 256
    n = np.dstack([-dx, dy if not flip_green else -dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8), "RGB")


def ao_from_height(h, radius=6, strength=2.5):
    cav = np.clip((h - _blur_wrap(h, radius)) * strength + 1, 0, 1)
    return cav ** 1.5


def _pack(albedo, height, rough, ao=None, strength=4.0, flip_green=False):
    ao = ao_from_height(height) if ao is None else ao
    alb = np.clip(albedo * (0.55 + 0.45 * ao[..., None]), 0, 255)
    g = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L")
    return {"albedo": Image.fromarray(alb.astype(np.uint8), "RGB"),
            "normal": normal_from_height(height, strength, flip_green),
            "roughness": g(rough), "ao": g(ao), "height": g(height)}


def grass(size=512, seed=1, colors=("#2F6B33", "#4E9A45", "#7CC15A", "#A9D96E"), **kw):
    base = fbm(size, 2.2, seed)
    blades = stretch_noise(size, seed + 1, sx=2.5, sy=3)
    fine = fbm(size, 0.8, seed + 2)
    h = 0.45 * blades + 0.35 * base + 0.2 * fine
    alb = _ramp(np.clip(h * 1.15 - 0.05, 0, 1), colors)
    return _pack(alb, h, 0.85 - 0.15 * fine, **kw)


def sand(size=512, seed=2, colors=("#C9A66B", "#E2C48A", "#F1DDAE"), **kw):
    base = fbm(size, 2.4, seed)
    ys = np.mgrid[0:size, 0:size][0] / size
    rip = 0.5 + 0.5 * np.sin(2 * np.pi * (ys * 10 + base * 2.0))
    grain = fbm(size, 0.3, seed + 1)
    h = 0.35 * rip + 0.45 * base + 0.2 * grain
    alb = _ramp(0.6 * base + 0.25 * rip + 0.15 * grain, colors)
    return _pack(alb, h, 0.9 - 0.1 * grain, strength=2.5, **kw)


def dirt(size=512, seed=3, colors=("#4A3424", "#6E4E34", "#8E6A48"), **kw):
    base = fbm(size, 2.0, seed)
    _, edge, cid = voronoi(size, 12, seed)
    pebbles = np.clip(edge * 3, 0, 1) * (np.random.default_rng(seed).random(cid.max() + 1)[cid] > 0.7)
    h = 0.6 * base + 0.4 * pebbles
    alb = _ramp(np.clip(0.75 * base + 0.35 * pebbles, 0, 1), colors)
    return _pack(alb, h, 0.95 - 0.2 * pebbles, **kw)


def cobblestone(size=512, seed=4, cells=7, stone=("#6E7480", "#8D939E", "#AEB3BC"), mortar="#3F3A36", **kw):
    f1, edge, cid = voronoi(size, cells, seed)
    rng = np.random.default_rng(seed)
    tone = rng.random(cid.max() + 1)[cid]
    noise = fbm(size, 1.8, seed + 1)
    dome = np.clip(edge * 2.2, 0, 1) ** 0.6
    gap = edge < 0.06
    h = np.where(gap, 0, dome * (0.75 + 0.25 * noise))
    alb = _ramp(np.clip(0.55 * tone + 0.45 * noise, 0, 1), stone)
    alb[gap] = rgba(mortar)[:3]
    return _pack(alb, h, np.where(gap, 1.0, 0.75 - 0.2 * noise), **kw)


def bricks(size=512, seed=5, rows=8, cols=4, brick=("#8E3B2E", "#A84B36", "#C2654A"), mortar="#CBBFAF",
           mortar_w=0.06, **kw):
    ys, xs = np.mgrid[0:size, 0:size] / size
    r = np.floor(ys * rows)
    xo = xs * cols + (r % 2) * 0.5
    c = np.floor(xo) % cols
    fx, fy = xo % 1, (ys * rows) % 1
    ex = np.minimum(fx, 1 - fx) / cols * rows
    ey = np.minimum(fy, 1 - fy)
    e = np.minimum(ex, ey)
    rng = np.random.default_rng(seed)
    tone = rng.random((rows, cols))[r.astype(int), c.astype(int)]
    noise = fbm(size, 1.6, seed + 1)
    gap = e < mortar_w
    bevel = np.clip((e - mortar_w) / 0.08, 0, 1) ** 0.5
    h = np.where(gap, 0.0, 0.6 + 0.3 * bevel + 0.1 * noise)
    alb = _ramp(np.clip(0.6 * tone + 0.4 * noise, 0, 1), brick)
    alb[gap] = (np.array(rgba(mortar)[:3]) * (0.85 + 0.15 * noise[gap][:, None]))
    return _pack(alb, h, np.where(gap, 0.95, 0.8 - 0.1 * noise), **kw)


def planks(size=512, seed=6, boards=5, wood=("#7A4E2A", "#9C6A3C", "#BF8C56"), **kw):
    ys, xs = np.mgrid[0:size, 0:size] / size
    b = np.floor(xs * boards)
    fx = (xs * boards) % 1
    rng = np.random.default_rng(seed)
    offs = rng.random(boards)[b.astype(int)]
    grain = stretch_noise(size, seed, sx=1, sy=14)
    grain = np.roll(grain, 0, 0)
    tone = rng.random(boards)[b.astype(int)]
    rings = 0.5 + 0.5 * np.sin((grain * 9 + xs * boards * 3 + offs * 6) * np.pi)
    edge = np.minimum(fx, 1 - fx)
    gap = edge < 0.025
    # board ends (seams) at a random height per board
    seam_y = (ys + offs) % 1
    seam = (np.abs(seam_y - 0.5) < 0.006)
    gap |= seam
    h = np.where(gap, 0, 0.7 + 0.2 * rings * 0.5 + 0.1 * np.clip(edge * 10, 0, 1))
    alb = _ramp(np.clip(0.45 * tone + 0.35 * rings + 0.2 * grain, 0, 1), wood)
    alb[gap] = np.array(rgba(darken(wood[0], 0.5))[:3])
    return _pack(alb, h, np.where(gap, 1.0, 0.7 - 0.15 * rings), **kw)


def _scratches(size, seed, count=160):
    """Thin random scratches, drawn with wrap-around so the map still tiles."""
    from PIL import ImageDraw
    rng = np.random.default_rng(seed)
    big = Image.new("L", (size * 3, size * 3), 0)
    d = ImageDraw.Draw(big)
    for _ in range(count):
        x, y = rng.random(2) * size
        a = rng.normal(0.3, 0.5)
        ln = rng.uniform(0.03, 0.15) * size
        val = int(rng.uniform(60, 200))
        for ox in (0, size, 2 * size):
            for oy in (0, size, 2 * size):
                d.line([(x + ox, y + oy), (x + ox + ln * math.cos(a), y + oy + ln * math.sin(a))], fill=val, width=1)
    arr = np.array(big, np.float32)[size:2 * size, size:2 * size] / 255
    # fold the overflow from neighbouring tiles back in
    for ox in (0, 2):
        for oy in (0, 1, 2):
            arr = np.maximum(arr, np.array(big, np.float32)[oy * size:(oy + 1) * size, ox * size:(ox + 1) * size] / 255)
    for oy in (0, 2):
        arr = np.maximum(arr, np.array(big, np.float32)[oy * size:(oy + 1) * size, size:2 * size] / 255)
    return arr


def metal_plate(size=512, seed=7, panels=2, color="#8C939E", **kw):
    ys, xs = np.mgrid[0:size, 0:size] / size
    fx, fy = (xs * panels) % 1, (ys * panels) % 1
    e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    seam = e < 0.008
    rx = np.minimum(np.abs(fx - 0.06), np.abs(fx - 0.94))
    ry = np.minimum(np.abs(fy - 0.06), np.abs(fy - 0.94))
    rivet = np.clip(1 - np.hypot(rx, ry) / 0.022, 0, 1)
    scratches = _scratches(size, seed)
    noise = fbm(size, 1.4, seed + 1)
    h = np.where(seam, 0, 0.6 + 0.12 * np.clip(e * 20, 0, 1)) + rivet * 0.3 - scratches * 0.05
    base = np.array(rgba(color)[:3], np.float32)
    alb = base * (0.85 + 0.15 * noise[..., None]) + scratches[..., None] * 45
    alb[seam] = base * 0.45
    rough = np.clip(0.45 + 0.25 * noise - 0.3 * scratches, 0, 1)
    out = _pack(alb, h, rough, strength=3, **kw)
    out["metallic"] = Image.fromarray(np.where(seam, 80, 230).astype(np.uint8), "L")
    return out


def floor_tiles(size=512, seed=8, tiles=4, colors=("#D9D4C7", "#E8E3D6"), grout="#8A847A", **kw):
    ys, xs = np.mgrid[0:size, 0:size] / size
    tx, ty = np.floor(xs * tiles), np.floor(ys * tiles)
    fx, fy = (xs * tiles) % 1, (ys * tiles) % 1
    e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    checker = ((tx + ty) % 2).astype(np.float32)
    noise = fbm(size, 1.2, seed)
    gap = e < 0.025
    h = np.where(gap, 0, 0.8 + 0.2 * np.clip(e * 15, 0, 1))
    alb = _ramp(np.clip(checker * 0.8 + noise * 0.2, 0, 1), colors)
    alb[gap] = rgba(grout)[:3]
    return _pack(alb, h, np.where(gap, 0.9, 0.25 + 0.15 * noise), **kw)


def roof_tiles(size=512, seed=11, rows=8, cols=8, colors=("#8E3F2A", "#B4552F", "#C96A3A"), **kw):
    """Barrel clay roof tiles in overlapping staggered rows (rows/cols shifted by half a tile so the
    texture border falls mid-tile, and rounded to even counts so the stagger wraps)."""
    rows = max(2, int(rows) + int(rows) % 2)
    cols = max(2, int(cols) + int(cols) % 2)
    ys, xs = np.mgrid[0:size, 0:size] / size
    ry = ys * rows + 0.5
    row = np.floor(ry)
    xo = xs * cols + (row % 2) * 0.5 + 0.5
    fx = xo % 1
    fy = ry % 1
    rng = np.random.default_rng(seed)
    tone = rng.random((rows, cols))[row.astype(int) % rows, np.floor(xo).astype(int) % cols]
    barrel = np.sin(fx * np.pi) ** 0.7
    lap = np.clip(fy * 1.15, 0, 1)
    edge = np.minimum(fx, 1 - fx)
    gap = edge < 0.035
    noise = fbm(size, 1.5, seed + 1)
    h = np.where(gap, 0.12, 0.3 + 0.55 * barrel * (0.55 + 0.45 * lap)) + 0.08 * noise
    lip = fy > 0.87
    alb = _ramp(np.clip(0.42 * tone + 0.28 * barrel + 0.3 * noise, 0, 1), colors)
    alb = alb * np.where(lip, 0.7, 1.0)[..., None] * np.where(gap, 0.55, 1.0)[..., None]
    rough = np.clip(0.82 - 0.15 * barrel + 0.1 * noise, 0, 1)
    return _pack(alb, h, rough, **kw)


def bark(size=512, seed=12, colors=("#3A2A1E", "#573E2C", "#775A3E"), **kw):
    """Vertical furrowed tree bark with cracked plates."""
    furrow = stretch_noise(size, seed, sx=1, sy=16)
    plates = voronoi(size, 10, seed + 1)[1]
    fine = fbm(size, 1.2, seed + 2)
    cracks = np.clip(plates * 5, 0, 1)
    h = 0.45 * cracks + 0.35 * furrow + 0.2 * fine
    alb = _ramp(np.clip(0.5 * cracks + 0.35 * furrow + 0.15 * fine, 0, 1), colors)
    alb = alb * (0.62 + 0.38 * cracks)[..., None]
    return _pack(alb, h, 0.92 - 0.15 * fine, strength=5, **kw)


def moss_stone(size=512, seed=13, cells=6, stone=("#5E6660", "#7E8880", "#9AA398"), moss="#3F6B2E", moss2="#6A9A3C",
               **kw):
    """Old stone blocks with moss creeping out of the crevices."""
    f1, edge, cid = voronoi(size, cells, seed)
    rng = np.random.default_rng(seed)
    tone = rng.random(cid.max() + 1)[cid]
    noise = fbm(size, 1.7, seed + 1)
    dome = np.clip(edge * 2.4, 0, 1) ** 0.55
    gap = edge < 0.05
    h = np.where(gap, 0.05, 0.35 + 0.55 * dome * (0.8 + 0.2 * noise))
    alb = _ramp(np.clip(0.55 * tone + 0.45 * noise, 0, 1), stone)
    alb[gap] = rgba("#2E332E")[:3]
    m = fbm(size, 2.2, seed + 2)
    mask = np.clip((1 - edge * 2.2) * 0.9 + (m - 0.55) * 2.2, 0, 1)
    moss_c = _ramp(np.clip(m * 0.9 + noise * 0.2, 0, 1), [moss, moss2])
    alb = alb * (1 - mask[..., None] * 0.85) + moss_c * mask[..., None] * 0.85
    h = h + mask * 0.12 * m
    rough = np.clip(0.8 - 0.15 * noise + 0.15 * mask, 0, 1)
    return _pack(alb, h, rough, **kw)


def concrete(size=512, seed=14, color="#9A9A94", panels=(2, 2), **kw):
    """Cast concrete panels with seams, pores and rain stains."""
    ys, xs = np.mgrid[0:size, 0:size] / size
    a, b = panels
    fx, fy = (xs * a) % 1, (ys * b) % 1
    ej = np.minimum(np.minimum(fx, 1 - fx) / a, np.minimum(fy, 1 - fy) / b)
    seam = ej < 0.008
    base = fbm(size, 2.0, seed)
    fine = fbm(size, 0.7, seed + 1)
    p1 = fbm(size, 0.2, seed + 2)
    p2 = fbm(size, 0.2, seed + 3)
    pores = ((p1 > 0.78) & (p2 > 0.5)).astype(np.float32)
    pore_soft = _blur_wrap(pores, 0.8)
    c = np.array(rgba(color)[:3], np.float32)
    stain = fbm(size, 2.8, seed + 4)
    k = 0.86 + 0.16 * base + 0.08 * (fine - 0.5) - 0.22 * np.clip(stain - 0.55, 0, 1) * 2
    alb = c[None, None, :] * k[..., None] - pore_soft[..., None] * 55
    alb[seam] = c * 0.42
    h = 0.55 + 0.12 * base + 0.05 * fine - 0.35 * np.clip(pore_soft * 2.5, 0, 1)
    h = np.where(seam, 0.1, h)
    rough = np.clip(0.78 + 0.15 * fine - 0.1 * base, 0, 1)
    return _pack(alb, h, rough, strength=2.5, **kw)


def rust(size=512, seed=15, colors=("#4A2416", "#8A3E1C", "#C0662A", "#E29A4A"), **kw):
    """Flaking rust over metal (writes a metallic mask: rusty areas are non-metal)."""
    base = fbm(size, 1.9, seed)
    blot = fbm(size, 2.8, seed + 1)
    pitting = fbm(size, 0.6, seed + 2)
    h = 0.45 * base + 0.35 * blot + 0.2 * pitting
    alb = _ramp(np.clip(0.45 * base + 0.4 * blot + 0.15 * pitting, 0, 1), colors)
    flake = np.clip((pitting - 0.62) * 6, 0, 1)
    alb = alb * (1 - 0.25 * flake[..., None])
    rough = np.clip(0.72 + 0.25 * pitting - 0.1 * blot, 0, 1)
    out = _pack(alb, h, rough, strength=4, **kw)
    out["metallic"] = Image.fromarray((np.clip((blot - 0.35) * 1.2, 0, 1) * 140).astype(np.uint8), "L")
    return out


def fabric(size=512, seed=16, color="#3F6E8C", threads=32, **kw):
    """Plain-weave cloth (tents, banners, sofas, awnings)."""
    ys, xs = np.mgrid[0:size, 0:size] / size
    # quarter-thread offset: the texture border wraps mid-thread (no visible seam line)
    tx = xs * threads + 0.25
    ty = ys * threads + 0.25
    wx = 0.5 + 0.5 * np.sin(tx * 2 * np.pi)
    wy = 0.5 + 0.5 * np.sin(ty * 2 * np.pi)
    plain = np.where(((np.floor(tx) + np.floor(ty)) % 2) == 0, wx, wy)
    noise = fbm(size, 1.8, seed)
    fine = fbm(size, 0.5, seed + 1)
    h = 0.55 * plain + 0.3 * noise + 0.15 * fine
    c = np.array(rgba(color)[:3], np.float32)
    k = 0.72 + 0.34 * plain + 0.1 * (noise - 0.5)
    alb = c[None, None, :] * k[..., None]
    return _pack(alb, h, np.clip(0.9 - 0.1 * plain, 0, 1), strength=2.2, **kw)


def hex_floor(size=512, seed=17, cols=6, colors=("#232838", "#2E3550", "#3A4A6A"), grout="#0B0D16",
              glow="#39E6FF", glow_w=0.09, **kw):
    """Staggered hexagonal sci-fi floor panels with glowing seams (cols must be even to tile)."""
    cols = int(cols) + (int(cols) % 2)
    rows = cols
    ys, xs = np.mgrid[0:size, 0:size] / size
    # half-cell offset so the wrap border passes through hex centres, not the glowing seams
    v = ys * rows + 0.5
    r0 = np.floor(v)
    fy = v - r0
    xo = xs * cols + 0.5 * (r0 % 2) + 0.5
    c0 = np.floor(xo)
    fx = xo - c0
    dx = fx - 0.5
    dy = fy - 0.5
    sy = 2.0 / math.sqrt(3.0)
    cand = []
    for ox in (-1.0, 0.0, 1.0):
        for oy in (-1.0, 0.0, 1.0):
            if ox == 0 and oy == 0:
                continue
            # centres of the staggered lattice relative to this cell's centre
            cx = ox * 0.5 if abs(oy) == 1 else ox
            cy = oy * 1.0
            cand.append(np.hypot(dx - cx, (dy - cy) * sy))
    d0 = np.hypot(dx, dy * sy)
    d1 = np.minimum.reduce(cand)
    edge = np.abs(d1 - d0)
    rng = np.random.default_rng(seed)
    ri = r0.astype(int) % rows
    ci = np.floor(xo).astype(int) % cols
    tone = rng.random((rows, cols))[ri, ci]
    noise = fbm(size, 1.5, seed + 1)
    gap = edge < 0.07
    h = np.where(gap, 0.08, 0.55 + 0.25 * np.clip(edge * 3, 0, 1) + 0.1 * noise)
    alb = _ramp(np.clip(0.45 * tone + 0.35 * noise + 0.2 * np.clip(edge * 2, 0, 1), 0, 1), colors)
    alb[gap] = rgba(grout)[:3]
    gcol = np.array(rgba(glow)[:3], np.float32)
    line = np.clip(1 - np.abs(edge - glow_w) / 0.022, 0, 1)
    alb = alb * (1 - line[..., None]) + gcol[None, None, :] * line[..., None]
    rough = np.clip(np.where(gap, 0.6, 0.35 + 0.2 * noise), 0, 1)
    out = _pack(alb, h, rough, **kw)
    return out


def asphalt(size=512, seed=18, color="#3A3D42", **kw):
    """Gritty asphalt with aggregate speckles and hairline cracks."""
    base = fbm(size, 1.6, seed)
    grit = fbm(size, 0.25, seed + 1)
    _, edge, cid = voronoi(size, 26, seed + 2)
    rng = np.random.default_rng(seed)
    stones = rng.random(cid.max() + 1)[cid]
    speck = np.clip((grit - 0.55) * 3, 0, 1) * stones
    c = np.array(rgba(color)[:3], np.float32)
    k = 0.78 + 0.22 * base + 0.35 * speck - 0.1 * np.clip((0.4 - grit) * 3, 0, 1)
    alb = c[None, None, :] * k[..., None]
    crack = np.clip(1 - edge * 26, 0, 1) * (fbm(size, 2.4, seed + 3) > 0.52)
    alb = alb * (1 - 0.55 * crack[..., None])
    h = 0.5 * base + 0.3 * grit + 0.2 * speck - 0.4 * crack
    rough = np.clip(0.88 - 0.2 * speck + 0.1 * base, 0, 1)
    return _pack(alb, h, rough, strength=2.6, **kw)


TEXTURES = {"grass": grass, "sand": sand, "dirt": dirt, "cobblestone": cobblestone, "bricks": bricks,
            "planks": planks, "metal_plate": metal_plate, "floor_tiles": floor_tiles,
            "roof_tiles": roof_tiles, "bark": bark, "moss_stone": moss_stone, "concrete": concrete,
            "rust": rust, "fabric": fabric, "hex_floor": hex_floor, "asphalt": asphalt}


def save_set(maps, out_dir, name):
    import os
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for k, im in maps.items():
        p = os.path.join(out_dir, "%s_%s.png" % (name, k))
        im.save(p, optimize=True)
        paths.append(p)
    return paths


def tile_preview(img, n=2):
    """n x n repeat of a texture, to check seams."""
    w, h = img.size
    out = Image.new(img.mode, (w * n, h * n))
    for i in range(n):
        for j in range(n):
            out.paste(img, (i * w, j * h))
    return out


# ------------------------------------------------------------- skybox ----

def sky_color(dirs, zenith="#3D7BD9", horizon="#BFE3FF", ground="#6B7F8C", sun_dir=(0.4, 0.35, -0.85),
              sun="#FFF4D6", clouds=0.5, cloud_color="#FFFFFF", seed=9, night=False,
              glow="#FF4FD8", glow_amount=0.0):
    """Linear-ish colour for unit view directions (..., 3), Y up.

    glow / glow_amount: optional neon horizon glow band (city lights, aurora, magic skies).
    """
    d = dirs / np.linalg.norm(dirs, axis=-1, keepdims=True)
    y = d[..., 1]
    z_c, h_c, g_c = (np.array(rgba(c)[:3], np.float32) for c in (zenith, horizon, ground))
    up = np.clip(y, 0, 1) ** 0.55
    col = h_c * (1 - up[..., None]) + z_c * up[..., None]
    dn = np.clip(-y * 4, 0, 1)[..., None]
    col = col * (1 - dn) + g_c * dn
    s = np.array(sun_dir, float)
    s /= np.linalg.norm(s)
    cosang = np.clip((d * s).sum(-1), -1, 1)
    sc = np.array(rgba(sun)[:3], np.float32)
    disc = np.clip((cosang - 0.9993) / 0.0004, 0, 1)
    sun_glow = np.clip(cosang, 0, 1) ** 64 * 0.6 + np.clip(cosang, 0, 1) ** 8 * 0.15
    col = col + (sc - col) * np.clip(sun_glow, 0, 1)[..., None]
    if clouds > 0:
        N = 256
        cn = fbm(N, 2.6, seed)
        safe = np.where(y > 0.02, y, 0.02)
        u = (d[..., 0] / safe * 0.25) % 1
        v = (d[..., 2] / safe * 0.25) % 1
        val = cn[(v * N).astype(int) % N, (u * N).astype(int) % N]
        cov = np.clip((val - (1 - clouds * 0.75)) * 4, 0, 1) * np.clip((y - 0.03) * 4, 0, 1)
        cc = np.array(rgba(cloud_color)[:3], np.float32)
        col = col * (1 - cov[..., None] * 0.85) + cc * cov[..., None] * 0.85
    col = col + (sc - col) * disc[..., None]
    if glow_amount > 0:
        gc = np.array(rgba(glow)[:3], np.float32)
        band = np.exp(-((y - 0.035) / 0.085) ** 2)
        ripple = 0.55 + 0.45 * np.clip(0.5 + 0.5 * np.sin(d[..., 0] * 11.0 + d[..., 2] * 6.0 + fbm_dir(d, seed)), 0, 1)
        col = col + gc[None, None, :] * (band * ripple * float(glow_amount))[..., None]
    if night:
        rng = np.random.default_rng(seed)
        st = (rng.random(y.shape) > 0.9985) & (y > 0.05)
        col[st] = 255
    return np.clip(col, 0, 255)


def fbm_dir(d, seed=0):
    """Cheap smooth angular noise for directions (..., 3) -> roughly 0..1."""
    v = np.sin(d[..., 0] * 4.1 + seed * 1.7) * np.cos(d[..., 2] * 3.3 - seed * 0.9) + np.sin(d[..., 1] * 5.0 + d[..., 0] * 2.0)
    return np.clip(0.5 + 0.5 * v, 0, 1)


def skybox_equirect(width=2048, **kw):
    """2:1 latitude-longitude panorama (Godot PanoramaSky, Unity Skybox/Panoramic, three.js)."""
    h = width // 2
    lon = (np.arange(width) + 0.5) / width * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
    LON, LAT = np.meshgrid(lon, lat)
    d = np.stack([np.cos(LAT) * np.sin(LON), np.sin(LAT), -np.cos(LAT) * np.cos(LON)], -1)
    return Image.fromarray(sky_color(d, **kw).astype(np.uint8), "RGB")


CUBE_FACES = {  # name: (forward, right, up) - OpenGL cubemap convention
    "px": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "nx": ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "py": ((0, 1, 0), (1, 0, 0), (0, 0, -1)), "ny": ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    "pz": ((0, 0, 1), (1, 0, 0), (0, 1, 0)), "nz": ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
}


def skybox_cube(size=1024, **kw):
    """Six faces {px, nx, py, ny, pz, nz} (Unity 6-sided: Right=px Left=nx Up=py Down=ny Front=pz Back=nz)."""
    t = (np.arange(size) + 0.5) / size * 2 - 1
    U, V = np.meshgrid(t, -t)
    out = {}
    for name, (f, r, u) in CUBE_FACES.items():
        f, r, u = map(np.array, (f, r, u))
        d = f[None, None] + U[..., None] * r[None, None] + V[..., None] * u[None, None]
        out[name] = Image.fromarray(sky_color(d, **kw).astype(np.uint8), "RGB")
    return out


SKY_PRESETS = {
    "day": {},
    "sunset": {"zenith": "#3B4C8C", "horizon": "#FFB27A", "ground": "#4A3B47", "sun": "#FFE0A8",
               "sun_dir": (0.6, 0.06, -0.8), "clouds": 0.45, "cloud_color": "#FFC9A8"},
    "night": {"zenith": "#070B22", "horizon": "#1D2A55", "ground": "#0B0E1A", "sun": "#DDE6FF",
              "sun_dir": (-0.3, 0.5, -0.8), "clouds": 0.25, "cloud_color": "#2E3A66", "night": True},
    "candy": {"zenith": "#7F6BFF", "horizon": "#FFC1E3", "ground": "#6A4C93", "sun": "#FFF6C9",
              "clouds": 0.55, "cloud_color": "#FFFFFF"},
    "dusk": {"zenith": "#1B1F5A", "horizon": "#FF8A6E", "ground": "#2A2040", "sun": "#FFC08A",
             "sun_dir": (0.7, 0.02, -0.7), "clouds": 0.5, "cloud_color": "#C88AA8"},
    "horror": {"zenith": "#05070F", "horizon": "#26384C", "ground": "#0A0D12", "sun": "#D8E4FF",
               "sun_dir": (-0.45, 0.35, -0.8), "clouds": 0.6, "cloud_color": "#3A4A58", "night": True},
    "night_city": {"zenith": "#070520", "horizon": "#3A167A", "ground": "#090616", "sun": "#FFE0F0",
                   "sun_dir": (0.2, 0.3, -0.9), "clouds": 0.35, "cloud_color": "#3A2A6A", "night": True,
                   "glow": "#FF4FD8", "glow_amount": 0.55},
    "neon": {"zenith": "#06041A", "horizon": "#2A0F5E", "ground": "#05030C", "sun": "#9BF2FF",
             "sun_dir": (0.3, 0.45, -0.85), "clouds": 0.3, "cloud_color": "#3A1E7A", "night": True,
             "glow": "#22E6FF", "glow_amount": 0.45},
    "cozy": {"zenith": "#5FA8E8", "horizon": "#FFE2BC", "ground": "#C89A78", "sun": "#FFF2CC",
             "sun_dir": (-0.3, 0.22, -0.9), "clouds": 0.6, "cloud_color": "#FFFFFF"},
}
