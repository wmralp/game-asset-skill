"""High-level asset generators. Each returns a PIL RGBA image at final size.

All generators take colours as hex or palette keys (pass palette=Palette(...)).
Sizes are final pixel sizes; draw @1x for your largest target then use
export.scale_set() for smaller ones, or generate each size directly (sharper).
"""
import math
import random

from PIL import Image, ImageDraw

from . import shapes as S
from .draw import (Canvas, styled, glow, text, grow, shrink, blur, shift, m_and, m_sub, m_or,
                   bbox)
from .palette import Palette, rgba, ramp, lighten, darken, mix, resolve, contrast


def _col(c, palette):
    return resolve(c, palette)


# ---------------------------------------------------------------- tiles ----

def block(size=128, color="red", style="glossy", shape="square", pad=None, palette=None,
          radius=0.18, outline=None, glow_color=None):
    """A puzzle block / tile. shape: square | circle | hex | diamond | gem.

    glow_color adds an outer glow (neon looks, power-ups); it needs a larger pad.
    """
    color = _col(color, palette)
    cv = Canvas(size)
    p = (size * (0.16 if glow_color else 0.075)) if pad is None else pad
    box = (p, p, size - p, size - p * 1.3)
    if style == "gem" or shape == "gem":
        return gem_block(size, color, palette=palette, pad=p)
    if shape == "circle":
        m = cv.ellipse(box)
    elif shape == "hex":
        m = S.regular(cv, box, 6, rotation=0, round_=0.12)
    elif shape == "diamond":
        m = S.regular(cv, box, 4, rotation=-90, round_=0.12)
    else:
        m = cv.rrect(box, (box[2] - box[0]) * radius)
    if glow_color:
        glow(cv, m, resolve(glow_color, palette) if glow_color is not True else color, size * 0.07, 0.9)
    styled(cv, m, color, style, outline=outline, shadow=not glow_color)
    return cv.finish()


def gem_block(size=128, color="blue", palette=None, pad=None):
    """Faceted square tile with a cut-stone bevel (four trapezoid facets + table)."""
    color = _col(color, palette)
    r = ramp(color)
    cv = Canvas(size)
    p = size * 0.075 if pad is None else pad
    x0, y0, x1, y1 = p, p, size - p, size - p * 1.3
    body = cv.rrect((x0, y0, x1, y1), (x1 - x0) * 0.12)
    styled(cv, body, color, "flat", depth=0.001)
    b = (x1 - x0) * 0.2
    ix0, iy0, ix1, iy1 = x0 + b, y0 + b, x1 - b, y1 - b
    facets = [([(x0, y0), (x1, y0), (ix1, iy0), (ix0, iy0)], "highlight", 0.85),
              ([(x0, y0), (ix0, iy0), (ix0, iy1), (x0, y1)], "light", 0.9),
              ([(x1, y0), (x1, y1), (ix1, iy1), (ix1, iy0)], "dark", 0.75),
              ([(x0, y1), (ix0, iy1), (ix1, iy1), (x1, y1)], "dark", 1.0)]
    for pts, tone, op in facets:
        cv.paint(m_and(cv.polygon(pts), body), r[tone], opacity=op)
    table = cv.rrect((ix0, iy0, ix1, iy1), (ix1 - ix0) * 0.06)
    cv.paint(table, cv.linear([(0, r["light"]), (1, r["base"])], 90, (ix0, iy0, ix1, iy1)))
    shine = cv.polygon([(ix0, iy0), (ix0 + (ix1 - ix0) * 0.45, iy0), (ix0, iy0 + (iy1 - iy0) * 0.45)])
    cv.paint(shine, (255, 255, 255, 255), opacity=0.35)
    return cv.finish()


def empty_cell(size=128, color="#000000", opacity=0.22, radius=0.18, pad=None):
    """Recessed empty board slot (inner shadow), for grid/board backgrounds."""
    cv = Canvas(size)
    p = size * 0.06 if pad is None else pad
    m = cv.rrect((p, p, size - p, size - p), (size - 2 * p) * radius)
    cv.paint(m, rgba(color), opacity=opacity)
    inner = m_sub(m, shift(m, 0, size * 0.06 * cv.ss))
    cv.paint(blur(inner, size * 0.02 * cv.ss), (0, 0, 0, 255), opacity=0.25)
    lo = m_sub(m, shift(m, 0, -size * 0.03 * cv.ss))
    cv.paint(lo, (255, 255, 255, 255), opacity=0.10)
    return cv.finish()


def board(cols=8, rows=8, cell=64, gap=4, palette=None, frame=None, cell_color=None):
    """A full puzzle board: rounded frame + recessed empty cells."""
    pal = palette or Palette()
    frame = frame or lighten(pal.bg[0], 0.12)
    cell_color = cell_color or darken(pal.bg[1], 0.35)
    border = cell * 0.35
    W = int(cols * cell + (cols - 1) * gap + border * 2)
    H = int(rows * cell + (rows - 1) * gap + border * 2)
    cv = Canvas(W, H, ss=2)
    m = cv.rrect((2, 2, W - 2, H - 4), cell * 0.4)
    cv.paint(shift(m, 0, cell * 0.08 * cv.ss), (0, 0, 0, 255), opacity=0.35)
    cv.paint(grow(m, cell * 0.04 * cv.ss), darken(frame, 0.5))
    cv.paint(m, cv.linear([(0, lighten(frame, 0.08)), (1, frame)], 90))
    rim = m_sub(m, shift(m, 0, cell * 0.05 * cv.ss))
    cv.paint(rim, (255, 255, 255, 255), opacity=0.12)
    tile = empty_cell(cell, cell_color, opacity=0.55, pad=0)
    for j in range(rows):
        for i in range(cols):
            cv.paste_image(tile, (border + i * (cell + gap), border + j * (cell + gap)))
    return cv.finish()


# ---------------------------------------------------------------- icons ----

def icon(name, size=128, color="yellow", style="glossy", palette=None, pad=None, outline=None):
    """Collectible / HUD icon. name: star, heart, coin, gem, bolt, shield, crown, drop, gear, hex, circle."""
    if name == "coin":
        return coin(size, color, palette=palette)
    if name == "gem":
        return gem_icon(size, color, palette=palette)
    color = _col(color, palette)
    cv = Canvas(size)
    p = size * 0.1 if pad is None else pad
    box = (p, p * 0.85, size - p, size - p * 1.25)
    fn = S.SHAPES[name]
    m = fn(cv, box)
    styled(cv, m, color, style, outline=outline)
    return cv.finish()


def coin(size=128, color="yellow", palette=None, mark="star"):
    """Original generic coin: rim + inset face + embossed mark (star by default)."""
    color = _col(color, palette)
    r = ramp(color)
    cv = Canvas(size)
    p = size * 0.08
    box = (p, p * 0.8, size - p, size - p * 1.2)
    outer = cv.ellipse(box)
    styled(cv, outer, color, "glossy")
    k = (box[2] - box[0]) * 0.16
    face_box = (box[0] + k, box[1] + k, box[2] - k, box[3] - k)
    face = cv.ellipse(face_box)
    cv.paint(face, cv.linear([(0, r["dark"]), (1, r["light"])], 90, face_box))
    inner = cv.ellipse((face_box[0] + 1.5, face_box[1] + 1.5, face_box[2] - 1.5, face_box[3] - 1.5))
    cv.paint(inner, cv.linear([(0, r["light"]), (1, r["base"])], 90, face_box))
    kk = (face_box[2] - face_box[0]) * 0.2
    mb = (face_box[0] + kk, face_box[1] + kk, face_box[2] - kk, face_box[3] - kk)
    mm = S.star(cv, mb) if mark == "star" else S.SHAPES.get(mark, S.star)(cv, mb)
    cv.paint(shift(mm, 0, size * 0.015 * cv.ss), r["dark"])
    cv.paint(mm, r["highlight"])
    gl = m_and(cv.ellipse((box[0], box[1] - size * 0.3, box[2], box[1] + (box[3] - box[1]) * 0.45)), face)
    cv.paint(gl, (255, 255, 255, 255), opacity=0.18)
    return cv.finish()


def gem_icon(size=128, color="blue", palette=None):
    color = _col(color, palette)
    r = ramp(color)
    cv = Canvas(size)
    p = size * 0.08
    box = (p, p * 0.8, size - p, size - p * 1.2)
    m = S.gem(cv, box)
    styled(cv, m, color, "flat", depth=0.001)
    for pts, tone in S.gem_facets(box):
        cv.paint(m_and(cv.polygon(pts), m), r[tone], opacity=0.92)
    sp = S.star(cv, (box[0] + size * 0.18, box[1] + size * 0.10, box[0] + size * 0.36, box[1] + size * 0.28),
                points=4, inner=0.25, round_=0.02)
    cv.paint(sp, (255, 255, 255, 255), opacity=0.95)
    return cv.finish()


def glyph(name, size=96, fill="#FFFFFF", ink="#1B1236", pad=None, **kw):
    """A white UI glyph with dark outline (play, pause, check, cross, plus, arrow, home, sound, gear)."""
    cv = Canvas(size)
    p = size * 0.16 if pad is None else pad
    m = S.GLYPHS[name](cv, (p, p, size - p, size - p), **kw)
    ow = size * 0.06
    om = grow(m, ow * cv.ss)
    cv.paint(shift(om, 0, size * 0.04 * cv.ss), (0, 0, 0, 255), opacity=0.3)
    cv.paint(om, rgba(ink))
    cv.paint(m, rgba(fill))
    lo = m_sub(m, shift(m, 0, -size * 0.035 * cv.ss))
    cv.paint(lo, (0, 0, 0, 255), opacity=0.15)
    return cv.finish()


# ------------------------------------------------------------------- UI ----

def button(w=320, h=110, label="PLAY", color="green", palette=None, text_color="#FFFFFF",
           glyph_name=None, radius=None, font=None, style="glossy", pressed=False):
    """Chunky 3D button with a bottom lip. pressed=True pushes the face down onto the lip."""
    color = _col(color, palette)
    r = ramp(color)
    cv = Canvas(w, h)
    ow = h * 0.045
    m = ow + h * 0.05          # outer margin: outline + shadow never clipped
    lip = h * 0.11
    push = lip * 0.75 if pressed else 0
    rad = (h - 2 * m - lip) * 0.42 if radius is None else radius
    x0, x1 = m, w - m
    y0, y1 = ow + h * 0.02, h - m
    base = cv.rrect((x0, y0 + lip, x1, y1), rad)
    face = cv.rrect((x0, y0 + push, x1, y1 - lip + push), rad)
    both = m_or(face, base)
    cv.paint(blur(shift(grow(both, ow * cv.ss), 0, h * 0.025 * cv.ss), 1.2 * cv.ss), (0, 0, 0, 255), opacity=0.3)
    cv.paint(grow(both, ow * cv.ss), r["outline"])
    cv.paint(base, r["dark"])
    styled(cv, face, color, style, outline=0, shadow=False, depth=h * 0.05)
    cy = (y0 + y1 - lip) / 2 + push
    ink = r["outline"]
    if label:
        fs = h * 0.38
        tx = w / 2
        if glyph_name:
            gs = h * 0.5
            gap = h * 0.1
            tw = _text_width(label, fs, font)
            total = gs + gap + tw
            gx = w / 2 - total / 2
            g = glyph(glyph_name, int(gs), fill=text_color, ink=ink, pad=gs * 0.12)
            cv.paste_image(g, (gx, cy - gs / 2 + h * 0.01))
            tx = gx + gs + gap + tw / 2
        text(cv, label, (tx, cy + h * 0.02), fs, fill=text_color, outline=ink,
             outline_w=h * 0.035, font=font)
    elif glyph_name:
        gs = h * 0.6
        g = glyph(glyph_name, int(gs), fill=text_color, ink=ink, pad=gs * 0.1)
        cv.paste_image(g, (w / 2 - gs / 2, cy - gs / 2))
    return cv.finish()


def _text_width(s, size, font=None):
    from PIL import ImageFont
    from .draw import find_font
    p = find_font(font)
    if not p:
        return len(s) * size * 0.6
    f = ImageFont.truetype(p, int(size * 4))
    b = f.getbbox(s)
    return (b[2] - b[0]) / 4


def button_states(w=320, h=110, label="PLAY", color="green", palette=None, **kw):
    """Returns {'normal', 'pressed', 'disabled'} images of the same size."""
    normal = button(w, h, label, color, palette, **kw)
    pressed = button(w, h, label, color, palette, pressed=True, **kw)
    gray = button(w, h, label, "#9AA0B4", None, **kw)
    gray.putalpha(gray.getchannel("A").point(lambda v: int(v * 0.85)))
    return {"normal": normal, "pressed": pressed, "disabled": gray}


def round_button(size=120, glyph_name="pause", color="blue", palette=None):
    color = _col(color, palette)
    r = ramp(color)
    cv = Canvas(size)
    p = size * 0.07
    m = cv.ellipse((p, p, size - p, size - p * 1.5))
    styled(cv, m, color, "glossy")
    gs = size * 0.5
    g = glyph(glyph_name, int(gs), ink=r["outline"], pad=gs * 0.1)
    cv.paste_image(g, (size / 2 - gs / 2, size / 2 - gs / 2 - p * 0.3))
    return cv.finish()


def panel(w=600, h=420, color="#FFF4E6", header=None, header_color="purple", palette=None,
          ink=None, font=None):
    """Dialog / popup panel with optional ribbon header."""
    color = _col(color, palette)
    hc = _col(header_color, palette)
    ink = ink or darken(hc, 0.6)
    top = h * 0.12 if header else 6
    cv = Canvas(w, h, ss=3)
    body = cv.rrect((14, top + 4, w - 14, h - 22), min(w, h) * 0.08)
    cv.paint(blur(shift(body, 0, 8 * cv.ss), 6 * cv.ss), (0, 0, 0, 255), opacity=0.35)
    cv.paint(grow(body, 5 * cv.ss), rgba(ink))
    cv.paint(body, cv.linear([(0, lighten(color, 0.1)), (1, darken(color, 0.06))], 90))
    inset = shrink(body, 14 * cv.ss)
    cv.paint(m_sub(inset, shrink(inset, 3 * cv.ss)), darken(color, 0.12), opacity=0.6)
    if header:
        hh = h * 0.2
        hw = w * 0.7
        hx0 = (w - hw) / 2
        rib = cv.rrect((hx0, 9, hx0 + hw, 9 + hh), hh * 0.35)
        cv.paint(grow(rib, 4 * cv.ss), rgba(ink))
        styled(cv, rib, hc, "glossy", outline=0, shadow=False, depth=hh * 0.1)
        text(cv, header, (w / 2, 9 + hh / 2 + 2), hh * 0.5, outline=ink, outline_w=hh * 0.05,
             font=font)
    return cv.finish()


def progress_bar(w=400, h=48, value=0.6, color="green", track="#000000", palette=None):
    color = _col(color, palette)
    r = ramp(color)
    cv = Canvas(w, h)
    e = h * 0.08 + 2           # edge margin
    tr = cv.rrect((e, e, w - e, h - e), (h - 2 * e) / 2)
    cv.paint(grow(tr, h * 0.05 * cv.ss), r["outline"])
    cv.paint(tr, rgba(track), opacity=0.55)
    pad = h * 0.12
    ih = h - 2 * e - 2 * pad
    fw = max(ih, (w - 2 * e - 2 * pad) * max(0.0, min(1.0, value)))
    if value > 0:
        fill = cv.rrect((e + pad, e + pad, e + pad + fw, h - e - pad), ih / 2)
        styled(cv, fill, color, "glossy", outline=0, shadow=False, depth=h * 0.08)
    return cv.finish()


def toggle(w=140, h=72, on=True, color="green", off_color="#8A8FA3", palette=None):
    c = _col(color if on else off_color, palette)
    r = ramp(c)
    cv = Canvas(w, h)
    e = h * 0.1
    tr = cv.rrect((e, e, w - e, h - e * 1.4), (h - e * 2.4) / 2)
    styled(cv, tr, c, "toon", outline=h * 0.05, depth=h * 0.06)
    k0 = e + h * 0.06
    d = h - e * 1.4 - k0 - h * 0.06
    x = w - k0 - d if on else k0
    k = cv.ellipse((x, k0, x + d, k0 + d))
    styled(cv, k, "#FFFFFF", "glossy", ink=r["outline"], outline=h * 0.03, depth=h * 0.06)
    return cv.finish()


# ---------------------------------------------------------- backgrounds ----

def background(w=1080, h=1920, palette=None, pattern="bokeh", seed=7, top=None, bottom=None,
               intensity=1.0):
    """Full-screen background. pattern: none | dots | stripes | grid | bokeh | confetti | rays.

    Keep backgrounds lower in contrast and saturation than gameplay pieces so
    the pieces always read first.
    """
    pal = palette or Palette()
    c0, c1 = top or pal.bg[0], bottom or pal.bg[1]
    rnd = random.Random(seed)
    ss = 1 if w * h > 1_500_000 else 2
    cv = Canvas(w, h, ss=ss)
    full = Image.new("L", cv.size, 255)
    cv.paint(full, cv.linear([(0, c0), (1, c1)], 90))
    W, H = cv.size
    light = (255, 255, 255, 255)
    if pattern == "dots":
        m = cv.new_mask(); d = ImageDraw.Draw(m)
        step = int(w * 0.06 * ss); r = step * 0.09
        for j, y in enumerate(range(0, H + step, step)):
            for x in range(-step, W + step, step):
                xx = x + (step / 2 if j % 2 else 0)
                d.ellipse([xx - r, y - r, xx + r, y + r], fill=255)
        cv.paint(m, light, opacity=0.06 * intensity)
    elif pattern == "stripes":
        m = cv.new_mask(); d = ImageDraw.Draw(m)
        step = int(w * 0.12 * ss)
        for x in range(-H, W + H, step):
            d.polygon([(x, 0), (x + step / 2, 0), (x + step / 2 + H, H), (x + H, H)], fill=255)
        cv.paint(m, light, opacity=0.045 * intensity)
    elif pattern == "grid":
        m = cv.new_mask(); d = ImageDraw.Draw(m)
        step = int(w * 0.1 * ss); lw = max(1, int(ss * w / 540))
        for x in range(0, W, step):
            d.line([(x, 0), (x, H)], fill=255, width=lw)
        for y in range(0, H, step):
            d.line([(0, y), (W, y)], fill=255, width=lw)
        cv.paint(m, light, opacity=0.07 * intensity)
    elif pattern == "bokeh":
        cols = list(pal.colors.values())
        for _ in range(int(18 * intensity)):
            m = cv.new_mask(); d = ImageDraw.Draw(m)
            x, y = rnd.uniform(0, W), rnd.uniform(0, H)
            r = rnd.uniform(0.04, 0.16) * W
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
            cv.paint(blur(m, r * 0.35), rgba(rnd.choice(cols)), opacity=rnd.uniform(0.05, 0.14))
    elif pattern == "confetti":
        cols = list(pal.colors.values())
        for _ in range(int(70 * intensity)):
            m = cv.new_mask(); d = ImageDraw.Draw(m)
            x, y = rnd.uniform(0, W), rnd.uniform(0, H)
            s = rnd.uniform(0.008, 0.02) * W
            a = rnd.uniform(0, math.pi)
            pts = [(x + s * math.cos(a + k * math.pi / 2) * (1 if k % 2 else 0.45),
                    y + s * math.sin(a + k * math.pi / 2) * (1 if k % 2 else 0.45)) for k in range(4)]
            d.polygon(pts, fill=255)
            cv.paint(m, rgba(rnd.choice(cols)), opacity=0.22)
    elif pattern == "rays":
        m = cv.new_mask(); d = ImageDraw.Draw(m)
        cx, cy, R = W / 2, H * 0.4, max(W, H) * 1.2
        n = 18
        for i in range(n):
            a0 = 2 * math.pi * i / n; a1 = a0 + math.pi / n
            d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)),
                       (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=255)
        cv.paint(m, light, opacity=0.05 * intensity)
    # vignette keeps the eye in the middle
    vig = cv.radial([(0, (0, 0, 0, 0)), (0.65, (0, 0, 0, 0)), (1, (0, 0, 0, 120))],
                    center=(w / 2, h / 2), radius=math.hypot(w, h) / 2)
    cv.paint(full, vig)
    return cv.finish()


# ------------------------------------------------------------ particles ----

def sparkle(size=64, color="#FFFFFF", glow_color=None):
    cv = Canvas(size)
    c = size / 2
    m = S.star(cv, (size * 0.1, size * 0.1 - size * 0.03, size * 0.9, size * 0.9 - size * 0.03),
               points=4, inner=0.22, round_=0.01, rotation=-90)
    glow(cv, m, glow_color or color, size * 0.12, 0.6)
    cv.paint(m, rgba(color))
    return cv.finish()


def orb(size=64, color="#FFFFFF"):
    """Soft glow dot for particle systems (use additive blending in-engine)."""
    cv = Canvas(size, ss=1)
    full = Image.new("L", cv.size, 255)
    c = rgba(color)
    cv.paint(full, cv.radial([(0, c[:3] + (255,)), (0.25, c[:3] + (200,)), (1, c[:3] + (0,))]))
    return cv.finish()


def ring(size=128, color="#FFFFFF", width=0.08):
    cv = Canvas(size)
    e = size * 0.05
    o = cv.ellipse((e, e, size - e, size - e))
    i = cv.ellipse((e + size * width, e + size * width, size - e - size * width, size - e - size * width))
    cv.paint(m_sub(o, i), rgba(color))
    return cv.finish()


def burst_frames(size=128, color="yellow", frames=8, palette=None, seed=3):
    """Explosion / line-clear burst as a list of frames (pack into a sprite sheet)."""
    color = _col(color, palette)
    r = ramp(color)
    rnd = random.Random(seed)
    rays = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.6, 1.0)) for _ in range(10)]
    out = []
    for f in range(frames):
        t = (f + 1) / frames
        e = 1 - (1 - t) ** 3
        cv = Canvas(size)
        c = size / 2
        rr = size * 0.46 * e
        ringm = m_sub(cv.ellipse((c - rr, c - rr, c + rr, c + rr)),
                      cv.ellipse((c - rr * (0.55 + 0.4 * t), c - rr * (0.55 + 0.4 * t),
                                  c + rr * (0.55 + 0.4 * t), c + rr * (0.55 + 0.4 * t))))
        cv.paint(ringm, r["light"], opacity=1 - t * 0.8)
        for a, k in rays:
            d0, d1 = size * 0.12 * e, size * 0.46 * e * k
            m = cv.stroke_path([(c + d0 * math.cos(a), c + d0 * math.sin(a)),
                                (c + d1 * math.cos(a), c + d1 * math.sin(a))], size * 0.05 * (1 - t) + 0.5)
            cv.paint(m, r["highlight"], opacity=1 - t)
        core = size * 0.2 * (1 - t)
        if core > 0.5:
            cm = cv.ellipse((c - core, c - core, c + core, c + core))
            cv.paint(cm, (255, 255, 255, 255))
        out.append(cv.finish())
    return out


def confetti_piece(size=32, color="pink", palette=None):
    color = _col(color, palette)
    cv = Canvas(size)
    m = cv.rrect((size * 0.15, size * 0.32, size * 0.85, size * 0.68), size * 0.08)
    styled(cv, m, color, "toon", outline=0, shadow=False, depth=size * 0.08)
    return cv.finish()


# ------------------------------------------------------------ app icons ----

def app_icon_master(size=1024, palette=None, motif="blocks", color="yellow", style="glossy"):
    """Square store/launcher master. motif: 'blocks' (2x2 tiles) or any icon/shape name.

    Full-bleed square on purpose: Android and iOS apply their own corner masks.
    Keep the important art inside the central ~66% (adaptive icon safe zone).
    """
    pal = palette or Palette()
    out = background(size, size, pal, pattern="rays", intensity=1.2)
    cv = Canvas(size, ss=2)
    cv.paste_image(out.resize((size * 2, size * 2), Image.LANCZOS))
    safe = size * 0.66
    o = (size - safe) / 2
    if motif == "blocks":
        names = pal.names()
        pick = [names[0], names[3 % len(names)], names[5 % len(names)], names[2 % len(names)]]
        t = safe / 2
        for k, cname in enumerate(pick):
            tile = block(int(t), cname, style, palette=pal)
            cv.paste_image(tile, (o + (k % 2) * t, o + (k // 2) * t))
    else:
        art = icon(motif, int(safe), color, style, palette=pal)
        cv.paste_image(art, (o, o))
    return cv.finish()
