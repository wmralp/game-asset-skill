"""Pixel-art sprites from text grids.

Write the sprite as rows of characters, map each character to a colour, and
let the helpers add an outline and scale it with nearest-neighbour (never
smooth-scale pixel art).

    grid = [
        "..kkkk..",
        ".kyyyyk.",
        "kyywyyyk",
        ...
    ]
    img = pixel.sprite(grid, {"k": "#1B1236", "y": "#FFD23F", "w": "#FFFFFF"}, scale_by=8)
"""
from PIL import Image

from .palette import rgba, darken


def from_grid(grid, colors):
    h = len(grid)
    w = max(len(r) for r in grid)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in colors and colors[ch] is not None:
                px[x, y] = rgba(colors[ch])
    return im


def add_outline(im, color="#000000", diagonal=False):
    """1px outline around opaque pixels (grows the canvas by 1px each side)."""
    w, h = im.size
    out = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    out.paste(im, (1, 1))
    src = out.load()
    res = out.copy()
    dst = res.load()
    c = rgba(color)
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if diagonal:
        nb += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for y in range(h + 2):
        for x in range(w + 2):
            if src[x, y][3] == 0:
                for dx, dy in nb:
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w + 2 and 0 <= yy < h + 2 and src[xx, yy][3] > 0:
                        dst[x, y] = c
                        break
    return res


def auto_shade(im, amount=0.25):
    """Darken pixels whose lower neighbour is empty (cheap bottom-edge shading)."""
    w, h = im.size
    res = im.copy()
    s, d = im.load(), res.load()
    for y in range(h):
        for x in range(w):
            p = s[x, y]
            if p[3] and (y + 1 >= h or s[x, y + 1][3] == 0):
                d[x, y] = darken(p[:3], amount) + (p[3],)
    return res


def scale(im, k):
    return im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)


def pad(im, n=1):
    out = Image.new("RGBA", (im.size[0] + 2 * n, im.size[1] + 2 * n), (0, 0, 0, 0))
    out.paste(im, (n, n))
    return out


def sprite(grid, colors, scale_by=8, outline=None, shade=True, padding=1):
    """Grid -> shaded, outlined, padded, nearest-scaled sprite."""
    im = from_grid(grid, colors)
    if shade:
        im = auto_shade(im)
    if outline:
        im = add_outline(im, outline)
    if padding:
        im = pad(im, padding)
    return scale(im, scale_by)


def sheet(frames, cols=None):
    """Lay equal-size frames into a grid sprite sheet (no padding, for pixel art)."""
    fw, fh = frames[0].size
    cols = cols or len(frames)
    rows = (len(frames) + cols - 1) // cols
    out = Image.new("RGBA", (fw * cols, fh * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(f, ((i % cols) * fw, (i // cols) * fh))
    return out
