"""Colour helpers and palette loading.

Every asset in a set should take its colours from ONE palette so the set reads
as a family. Shades are derived in HSL space (not by mixing with black/white),
which keeps colours saturated instead of muddy.
"""
import colorsys
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
PALETTE_FILE = os.path.normpath(os.path.join(_HERE, "..", "..", "references", "palettes.json"))


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(c)))) for c in rgb[:3])


def rgba(color, alpha=255):
    """Accept '#RRGGBB', '#RRGGBBAA', (r,g,b) or (r,g,b,a) and return an RGBA tuple."""
    if isinstance(color, str):
        c = color.lstrip("#")
        if len(c) == 8:
            return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4, 6))
        return hex_to_rgb(color) + (alpha,)
    if len(color) == 4:
        return tuple(int(v) for v in color)
    return tuple(int(v) for v in color) + (alpha,)


def _hls(color):
    r, g, b = [v / 255 for v in rgba(color)[:3]]
    return colorsys.rgb_to_hls(r, g, b)


def _from_hls(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0, min(1, l)), max(0, min(1, s)))
    return (int(r * 255), int(g * 255), int(b * 255))


def lighten(color, amount=0.15, hue_shift=0.0):
    """Lighter shade. Light shades lean slightly warm (hue_shift>0 toward yellow)."""
    h, l, s = _hls(color)
    return _from_hls(h + hue_shift, l + amount * (1 - l) * 1.6, s * (1 - amount * 0.25))


def darken(color, amount=0.2, hue_shift=0.0):
    """Darker shade. Shadows lean slightly cool and keep saturation (hue shifting)."""
    h, l, s = _hls(color)
    return _from_hls(h + hue_shift, l * (1 - amount), min(1, s * (1 + amount * 0.35)))


def mix(c1, c2, t):
    a, b = rgba(c1), rgba(c2)
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))


def luminance(color):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgba(color)[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(c1, c2):
    l1, l2 = sorted((luminance(c1), luminance(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def ramp(color):
    """The shade ramp used by every styled shape: highlight, light, base, dark, outline."""
    return {
        "highlight": lighten(color, 0.55, hue_shift=0.015),
        "light": lighten(color, 0.25, hue_shift=0.01),
        "base": rgba(color)[:3],
        "dark": darken(color, 0.28, hue_shift=-0.015),
        "outline": darken(color, 0.62, hue_shift=-0.03),
    }


def load_palettes(path=PALETTE_FILE):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for k, v in data.items() if not k.startswith("_")}


class Palette:
    """A named palette. p['red'] -> hex, p.ramp('red') -> shades, p.ink, p.bg, p.ui."""

    def __init__(self, name="candy", data=None):
        pals = load_palettes() if data is None else {name: data}
        if name not in pals:
            raise KeyError("Unknown palette %r. Available: %s" % (name, ", ".join(pals)))
        d = pals[name]
        self.name = name
        self.colors = d["colors"]
        self.bg = d.get("bg", ["#222244", "#111122"])
        self.ui = d.get("ui", {})
        self.ink = d.get("ink", "#111111")
        self.mood = d.get("mood", "")

    def __getitem__(self, key):
        if key in self.colors:
            return self.colors[key]
        if key in self.ui:
            return self.ui[key]
        if isinstance(key, str) and key.startswith("#"):
            return key
        raise KeyError(key)

    def ramp(self, key):
        return ramp(self[key])

    def names(self):
        return list(self.colors)


def resolve(color, palette=None):
    """Turn a palette key or hex into a hex/RGB value."""
    if palette is not None and isinstance(color, str) and not color.startswith("#"):
        return palette[color]
    return color
