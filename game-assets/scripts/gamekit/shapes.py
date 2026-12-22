"""Shape masks for icons and tiles, all drawn inside a logical box (x0, y0, x1, y1).

Each function returns a supersampled 'L' mask. They are generic geometric
shapes: combine and colour them to make original icons.
"""
import math

from PIL import ImageDraw

from .draw import m_or, m_sub, grow, shrink


def _c(box):
    x0, y0, x1, y1 = box
    return (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0), (y1 - y0)


def rounded_poly(cv, pts, radius):
    """Polygon with rounded corners (shrink then grow trick)."""
    m = cv.polygon(pts)
    r = radius * cv.ss
    return grow(shrink(m, r), r)


def star(cv, box, points=5, inner=0.48, round_=0.06, rotation=-90):
    cx, cy, w, h = _c(box)
    R = min(w, h) / 2
    pts = []
    for i in range(points * 2):
        a = math.radians(rotation + i * 180 / points)
        r = R if i % 2 == 0 else R * inner
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) + R * 0.06))
    return rounded_poly(cv, pts, R * round_)


def heart(cv, box):
    cx, cy, w, h = _c(box)
    s = min(w, h) / 34
    pts = []
    for i in range(240):
        t = i / 240 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s, cy - y * s - s * 1.5))
    return cv.polygon(pts)


def circle(cv, box, pad=0):
    x0, y0, x1, y1 = box
    return cv.ellipse((x0 + pad, y0 + pad, x1 - pad, y1 - pad))


def regular(cv, box, n=6, rotation=-90, round_=0.08):
    cx, cy, w, h = _c(box)
    R = min(w, h) / 2
    pts = [(cx + R * math.cos(math.radians(rotation + i * 360 / n)),
            cy + R * math.sin(math.radians(rotation + i * 360 / n))) for i in range(n)]
    return rounded_poly(cv, pts, R * round_)


def gem(cv, box):
    """Cut-gem silhouette: flat top, angled crown, pointed bottom."""
    cx, cy, w, h = _c(box)
    x0, y0, x1, y1 = box
    pts = [(x0 + w * 0.25, y0 + h * 0.12), (x1 - w * 0.25, y0 + h * 0.12),
           (x1, y0 + h * 0.38), (cx, y1 - h * 0.04), (x0, y0 + h * 0.38)]
    return rounded_poly(cv, pts, min(w, h) * 0.04)


def gem_facets(box):
    """Facet polygons (logical coords) matching gem(): returns list of (pts, tone)."""
    cx, cy, w, h = _c(box)
    x0, y0, x1, y1 = box
    tl, tr = (x0 + w * 0.25, y0 + h * 0.12), (x1 - w * 0.25, y0 + h * 0.12)
    l, r, b = (x0, y0 + h * 0.38), (x1, y0 + h * 0.38), (cx, y1 - h * 0.04)
    ml, mr = (x0 + w * 0.34, y0 + h * 0.38), (x1 - w * 0.34, y0 + h * 0.38)
    return [
        ([tl, tr, mr, ml], "highlight"),
        ([tl, ml, l], "light"),
        ([tr, r, mr], "base"),
        ([l, ml, b], "base"),
        ([ml, mr, b], "light"),
        ([mr, r, b], "dark"),
    ]


def bolt(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pts = [(x0 + w * 0.58, y0), (x0 + w * 0.12, y0 + h * 0.58), (x0 + w * 0.45, y0 + h * 0.58),
           (x0 + w * 0.36, y1), (x0 + w * 0.88, y0 + h * 0.40), (x0 + w * 0.55, y0 + h * 0.40),
           (x0 + w * 0.72, y0)]
    return rounded_poly(cv, pts, min(w, h) * 0.035)


def shield(cv, box):
    cx, cy, w, h = _c(box)
    x0, y0, x1, y1 = box
    pts = [(x0 + w * 0.08, y0 + h * 0.14)]
    pts.append((cx, y0))
    pts.append((x1 - w * 0.08, y0 + h * 0.14))
    for i in range(1, 21):
        t = i / 20
        pts.append((x1 - w * 0.08 - (w * 0.42) * (t ** 1.6), y0 + h * 0.14 + (h * 0.86) * t))
    for i in range(20, 0, -1):
        t = i / 20
        pts.append((x0 + w * 0.08 + (w * 0.42) * (t ** 1.6), y0 + h * 0.14 + (h * 0.86) * t))
    return rounded_poly(cv, pts, min(w, h) * 0.05)


def crown(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pts = [(x0 + w * 0.06, y0 + h * 0.25), (x0 + w * 0.30, y0 + h * 0.52), (x0 + w * 0.5, y0 + h * 0.12),
           (x0 + w * 0.70, y0 + h * 0.52), (x1 - w * 0.06, y0 + h * 0.25), (x1 - w * 0.14, y1 - h * 0.1),
           (x0 + w * 0.14, y1 - h * 0.1)]
    return rounded_poly(cv, pts, min(w, h) * 0.05)


def drop(cv, box):
    cx, cy, w, h = _c(box)
    x0, y0, x1, y1 = box
    R = min(w, h) * 0.36
    m = cv.ellipse((cx - R, y1 - 2 * R - h * 0.04, cx + R, y1 - h * 0.04))
    tri = cv.polygon([(cx, y0), (cx + R * 0.93, y1 - R * 1.4 - h * 0.04), (cx - R * 0.93, y1 - R * 1.4 - h * 0.04)])
    return grow(shrink(m_or(m, tri), R * 0.08 * cv.ss), R * 0.08 * cv.ss)


def gear(cv, box, teeth=8):
    cx, cy, w, h = _c(box)
    R = min(w, h) / 2
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        r = R if (i % 4) in (1, 2) else R * 0.78
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    m = rounded_poly(cv, pts, R * 0.05)
    hole = cv.ellipse((cx - R * 0.3, cy - R * 0.3, cx + R * 0.3, cy + R * 0.3))
    return m_sub(m, hole)


# ---- glyphs (for UI buttons; usually filled white with a dark outline) ----

def g_play(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    return rounded_poly(cv, [(x0 + w * 0.22, y0 + h * 0.1), (x1 - w * 0.08, y0 + h * 0.5),
                             (x0 + w * 0.22, y1 - h * 0.1)], min(w, h) * 0.08)


def g_pause(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    r = min(w, h) * 0.07
    return m_or(cv.rrect((x0 + w * 0.18, y0 + h * 0.1, x0 + w * 0.42, y1 - h * 0.1), r),
                cv.rrect((x1 - w * 0.42, y0 + h * 0.1, x1 - w * 0.18, y1 - h * 0.1), r))


def g_check(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    return cv.stroke_path([(x0 + w * 0.12, y0 + h * 0.52), (x0 + w * 0.40, y0 + h * 0.80),
                           (x1 - w * 0.10, y0 + h * 0.20)], min(w, h) * 0.18)


def g_cross(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    k, t = 0.18, min(w, h) * 0.18
    return m_or(cv.stroke_path([(x0 + w * k, y0 + h * k), (x1 - w * k, y1 - h * k)], t),
                cv.stroke_path([(x1 - w * k, y0 + h * k), (x0 + w * k, y1 - h * k)], t))


def g_plus(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    t = min(w, h) * 0.2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return m_or(cv.stroke_path([(cx, y0 + h * 0.14), (cx, y1 - h * 0.14)], t),
                cv.stroke_path([(x0 + w * 0.14, cy), (x1 - w * 0.14, cy)], t))


def g_arrow(cv, box, direction="right"):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pts = [(x0 + w * 0.1, y0 + h * 0.38), (x0 + w * 0.52, y0 + h * 0.38), (x0 + w * 0.52, y0 + h * 0.14),
           (x1 - w * 0.06, y0 + h * 0.5), (x0 + w * 0.52, y1 - h * 0.14), (x0 + w * 0.52, y1 - h * 0.38),
           (x0 + w * 0.1, y1 - h * 0.38)]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rot = {"right": 0, "down": 90, "left": 180, "up": 270}[direction]
    a = math.radians(rot)
    pts = [(cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a),
            cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a)) for px, py in pts]
    return rounded_poly(cv, pts, min(w, h) * 0.05)


def g_home(cv, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    roof = rounded_poly(cv, [(x0 + w * 0.5, y0 + h * 0.08), (x1 - w * 0.04, y0 + h * 0.5),
                             (x0 + w * 0.04, y0 + h * 0.5)], min(w, h) * 0.05)
    body = cv.rrect((x0 + w * 0.18, y0 + h * 0.42, x1 - w * 0.18, y1 - h * 0.08), min(w, h) * 0.06)
    door = cv.rrect((x0 + w * 0.42, y0 + h * 0.62, x1 - w * 0.42, y1 - h * 0.08), min(w, h) * 0.04)
    return m_sub(m_or(roof, body), door)


def g_sound(cv, box, on=True):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    spk = rounded_poly(cv, [(x0 + w * 0.08, y0 + h * 0.36), (x0 + w * 0.28, y0 + h * 0.36),
                            (x0 + w * 0.52, y0 + h * 0.12), (x0 + w * 0.52, y1 - h * 0.12),
                            (x0 + w * 0.28, y1 - h * 0.64 + h * 0.28), (x0 + w * 0.08, y1 - h * 0.36)],
                       min(w, h) * 0.04)
    t = min(w, h) * 0.09
    if on:
        m = spk
        for rr in (0.18, 0.32):
            pts = [(x0 + w * 0.56 + w * rr * math.cos(math.radians(a)), (y0 + y1) / 2 + h * rr * math.sin(math.radians(a)))
                   for a in range(-50, 51, 5)]
            m = m_or(m, cv.stroke_path(pts, t))
        return m
    return m_or(spk, g_cross(cv, (x0 + w * 0.56, y0 + h * 0.3, x1 - w * 0.02, y1 - h * 0.3)))


SHAPES = {
    "star": star, "heart": heart, "circle": circle, "hex": regular, "gem": gem, "bolt": bolt,
    "shield": shield, "crown": crown, "drop": drop, "gear": gear,
}
GLYPHS = {
    "play": g_play, "pause": g_pause, "check": g_check, "cross": g_cross, "plus": g_plus,
    "arrow": g_arrow, "home": g_home, "sound": g_sound, "gear": gear,
}
