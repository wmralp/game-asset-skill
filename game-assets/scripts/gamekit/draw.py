"""Supersampled drawing core.

Everything is drawn at `ss` times the target size and downsampled with LANCZOS
at the end, which gives clean anti-aliased edges without any extra dependency
(Pillow + numpy only).

Coordinates passed to Canvas methods are in *logical* pixels (final size).
Masks are 8-bit 'L' images at the supersampled size.
"""
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from .palette import rgba, ramp, lighten, darken

DEFAULT_SS = 4

FONT_CANDIDATES = [
    os.environ.get("GAMEKIT_FONT", ""),
    "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
]


def find_font(path=None):
    for p in ([path] if path else []) + FONT_CANDIDATES:
        if p and os.path.exists(p):
            return p
    return None


class Canvas:
    def __init__(self, w, h=None, ss=DEFAULT_SS):
        h = w if h is None else h
        self.w, self.h, self.ss = int(w), int(h), int(ss)
        self.img = Image.new("RGBA", (self.w * self.ss, self.h * self.ss), (0, 0, 0, 0))

    # ---- geometry helpers -------------------------------------------------
    @property
    def size(self):
        return self.img.size

    def s(self, v):
        return v * self.ss

    def box(self, box):
        return [int(round(v * self.ss)) for v in box]

    def new_mask(self):
        return Image.new("L", self.size, 0)

    def rrect(self, box, r):
        m = self.new_mask()
        b = self.box(box)
        ImageDraw.Draw(m).rounded_rectangle(b, radius=max(0, int(r * self.ss)), fill=255)
        return m

    def ellipse(self, box):
        m = self.new_mask()
        ImageDraw.Draw(m).ellipse(self.box(box), fill=255)
        return m

    def polygon(self, pts):
        m = self.new_mask()
        ImageDraw.Draw(m).polygon([(x * self.ss, y * self.ss) for x, y in pts], fill=255)
        return m

    def stroke_path(self, pts, width, closed=False, round_caps=True):
        """Thick polyline mask (for check marks, arrows, lightning, etc.)."""
        m = self.new_mask()
        d = ImageDraw.Draw(m)
        P = [(x * self.ss, y * self.ss) for x, y in pts]
        if closed:
            P = P + [P[0]]
        wpx = int(width * self.ss)
        d.line(P, fill=255, width=wpx, joint="curve")
        if round_caps:
            r = wpx / 2
            for x, y in P:
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return m

    # ---- painting --------------------------------------------------------
    def paint(self, mask, fill, opacity=1.0):
        """Composite `fill` (colour or RGBA image) through `mask` onto the canvas."""
        if not isinstance(fill, Image.Image):
            fill = Image.new("RGBA", self.size, rgba(fill))
        layer = fill.copy()
        a = ImageChops.multiply(layer.getchannel("A"), mask)
        if opacity < 1:
            a = a.point(lambda v: int(v * opacity))
        layer.putalpha(a)
        self.img = Image.alpha_composite(self.img, layer)

    def paste_image(self, im, xy=(0, 0)):
        """Paste a logical-size or supersampled RGBA image at logical xy."""
        if im.size != self.size and im.size[0] * self.ss <= self.size[0] * 4:
            im = im.resize((im.size[0] * self.ss, im.size[1] * self.ss), Image.LANCZOS)
        layer = Image.new("RGBA", self.size, (0, 0, 0, 0))
        layer.paste(im, (int(xy[0] * self.ss), int(xy[1] * self.ss)), im)
        self.img = Image.alpha_composite(self.img, layer)

    def finish(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)

    # ---- gradients -------------------------------------------------------
    def linear(self, stops, angle=90, box=None):
        """Linear gradient image. angle=90 runs top->bottom. stops=[(t, colour), ...]."""
        W, H = self.size
        x0, y0, x1, y1 = self.box(box) if box else (0, 0, W, H)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = math.radians(angle)
        dx, dy = math.cos(a), math.sin(a)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        half = abs((x1 - x0) / 2 * dx) + abs((y1 - y0) / 2 * dy) or 1
        t = (((xx - cx) * dx + (yy - cy) * dy) / (2 * half) + 0.5).clip(0, 1)
        return self._stops(t, stops)

    def radial(self, stops, center=None, radius=None):
        W, H = self.size
        cx, cy = (center[0] * self.ss, center[1] * self.ss) if center else (W / 2, H / 2)
        r = (radius * self.ss) if radius else max(W, H) / 2
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        t = (np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r).clip(0, 1)
        return self._stops(t, stops)

    def _stops(self, t, stops):
        stops = sorted([(float(p), rgba(c)) for p, c in stops])
        out = np.zeros(t.shape + (4,), np.float32)
        ps = [p for p, _ in stops]
        for ch in range(4):
            out[..., ch] = np.interp(t, ps, [c[ch] for _, c in stops])
        return Image.fromarray(out.astype(np.uint8), "RGBA")


# ---- mask operations (work on supersampled masks) -------------------------

def m_and(a, b):
    return ImageChops.multiply(a, b)


def m_or(a, b):
    return ImageChops.lighter(a, b)


def m_sub(a, b):
    return ImageChops.subtract(a, b)


def m_invert(a):
    return ImageChops.invert(a)


def shift(mask, dx, dy):
    out = Image.new(mask.mode, mask.size, 0)
    out.paste(mask, (int(dx), int(dy)))
    return out


def grow(mask, r):
    """Dilate by r supersampled px (blur + threshold is fast and smooth)."""
    if r <= 0:
        return mask
    b = mask.filter(ImageFilter.GaussianBlur(r / 2))
    return b.point(lambda v: 255 if v > 6 else int(v * 255 / 6))


def shrink(mask, r):
    if r <= 0:
        return mask
    return m_invert(grow(m_invert(mask), r))


def blur(mask, r):
    return mask.filter(ImageFilter.GaussianBlur(r)) if r > 0 else mask


def bbox(mask):
    return mask.getbbox() or (0, 0, 1, 1)


# ---- the house style ------------------------------------------------------

STYLES = ("glossy", "flat", "jelly", "soft", "toon")


def styled(cv, mask, color, style="glossy", outline=None, shadow=True, ink=None,
           light=None, depth=None):
    """Render one shape in a consistent game style.

    cv      Canvas
    mask    supersampled L mask of the shape
    color   base colour (hex or rgb)
    style   glossy | flat | jelly | soft | toon
    outline outline width in logical px (default ~4% of shape size, 0 = none)
    ink     outline colour (default: a deep shade of `color`)
    depth   bevel thickness in logical px (default ~7% of shape size)

    Light always comes from the top (slightly left). Keep it that way across a
    set: mixed light directions are the fastest way to make assets look
    unrelated.
    """
    style = style if style in STYLES else "glossy"
    r = ramp(color)
    x0, y0, x1, y1 = bbox(mask)
    size = max(x1 - x0, y1 - y0) / cv.ss  # logical
    ow = (0.045 * size if style != "soft" else 0) if outline is None else outline
    dp = (0.075 * size) if depth is None else depth
    ink_c = rgba(ink) if ink else r["outline"]
    S = cv.ss

    body = mask
    outer = grow(mask, ow * S) if ow > 0 else mask

    # 1. drop shadow (soft, short, straight down)
    if shadow:
        sh = shift(outer, 0, max(1, dp * 0.6) * S)
        if style == "soft":
            sh = blur(shift(mask, 0, dp * 0.5 * S), dp * 0.55 * S)
            cv.paint(sh, (0, 0, 0, 255), opacity=0.30)
        else:
            cv.paint(blur(sh, 0.5 * S), (0, 0, 0, 255), opacity=0.30)

    # 2. outline
    if ow > 0:
        cv.paint(outer, ink_c)

    # 3. body gradient
    if style == "flat":
        cv.paint(body, r["base"])
    elif style == "toon":
        cv.paint(body, r["base"])
        lower = m_sub(body, shift(body, 0, -dp * 1.6 * S))
        cv.paint(lower, r["dark"])
    else:
        box = (x0 / S, y0 / S, x1 / S, y1 / S)
        top = r["light"] if style != "soft" else lighten(color, 0.12)
        bot = r["dark"] if style != "soft" else darken(color, 0.12)
        cv.paint(body, cv.linear([(0, top), (0.55, r["base"]), (1, bot)], 90, box))

    if style in ("glossy", "jelly", "flat"):
        # 4. bottom bevel (inner lower rim) gives the shape thickness
        rim_lo = m_sub(body, shift(body, 0, -dp * S))
        cv.paint(blur(rim_lo, 0.3 * S), r["dark"], opacity=0.95 if style != "flat" else 0.8)
        # 5. top rim highlight
        rim_hi = m_sub(body, shift(body, 0, dp * 0.55 * S))
        cv.paint(blur(rim_hi, 0.3 * S), r["highlight"], opacity=0.75 if style != "flat" else 0.5)

    if style in ("glossy", "jelly"):
        # 6. gloss: upper ellipse clipped to a shrunken body, fading downward
        inner = shrink(body, dp * 0.9 * S)
        bx0, by0, bx1, by1 = bbox(inner)
        h = (by1 - by0)
        gl = Image.new("L", cv.size, 0)
        k = 0.50 if style == "glossy" else 0.62
        ImageDraw.Draw(gl).ellipse([bx0 - (bx1 - bx0) * 0.25, by0 - h * 0.6,
                                    bx1 + (bx1 - bx0) * 0.05, by0 + h * k], fill=255)
        gl = m_and(gl, inner)
        fade = cv.linear([(0, (255, 255, 255, 255)), (1, (255, 255, 255, 0))], 90,
                         (bx0 / S, by0 / S, bx1 / S, (by0 + h * k) / S))
        cv.paint(gl, fade, opacity=0.38 if style == "glossy" else 0.55)
        # 7. specular dot, top-left
        sx, sy = bx0 + min(bx1 - bx0, h) * 0.2, by0 + h * 0.16
        small = min(x1 - x0, y1 - y0) / S
        sr = max(1.2 * S, small * S * (0.06 if style == "glossy" else 0.08))
        dot = Image.new("L", cv.size, 0)
        ImageDraw.Draw(dot).ellipse([sx - sr, sy - sr * 0.75, sx + sr, sy + sr * 0.75], fill=255)
        cv.paint(m_and(blur(dot, sr * 0.15), inner), (255, 255, 255, 255), opacity=0.9)

    if style == "soft":
        rim_hi = m_sub(body, shift(body, 0, dp * 0.35 * S))
        cv.paint(blur(rim_hi, 0.5 * S), (255, 255, 255, 255), opacity=0.35)
    return cv


def glow(cv, mask, color, radius, strength=1.0):
    """Outer glow (neon, power-ups, selected state)."""
    g = blur(grow(mask, radius * 0.3 * cv.ss), radius * cv.ss)
    cv.paint(g, rgba(color), opacity=min(1.0, strength))


def text(cv, s, center, size, fill="#FFFFFF", font=None, outline=None, outline_w=None,
         shadow=True, anchor="mm"):
    """Bold game text with outline and drop shadow. size/center in logical px."""
    path = find_font(font)
    S = cv.ss
    f = ImageFont.truetype(path, int(size * S)) if path else ImageFont.load_default()
    ow = int((outline_w if outline_w is not None else size * 0.12) * S)
    pos = (center[0] * S, center[1] * S)
    m = cv.new_mask()
    ImageDraw.Draw(m).text(pos, s, font=f, fill=255, anchor=anchor)
    if outline:
        om = cv.new_mask()
        ImageDraw.Draw(om).text(pos, s, font=f, fill=255, anchor=anchor,
                                stroke_width=ow, stroke_fill=255)
        if shadow:
            cv.paint(shift(om, 0, size * 0.10 * S), (0, 0, 0, 255), opacity=0.35)
        cv.paint(om, rgba(outline))
    elif shadow:
        cv.paint(shift(m, 0, size * 0.08 * S), (0, 0, 0, 255), opacity=0.35)
    cv.paint(m, rgba(fill))
    return m
