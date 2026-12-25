"""Cinematic key-art renderer: numpy only, no GPU, no external binaries.

Turns any `Mesh` (one prop, or a merged scene) into a finished 16:9 / 4:5 /
square key-art frame: perspective camera, soft shadow-mapped key light, GGX
specular, hemisphere ambient, rim light, exponential fog, a procedural studio
floor that catches shadows, additive FX pass for halos / flames / portals,
floating dust / embers / bokeh, bloom, ACES filmic tonemap, depth of field,
chromatic aberration, colour grade, vignette, film grain and letterbox.

    from gamekit3d import cinematic
    img = cinematic.render_cinematic(mesh, 1280, 720, preset="golden_hour")
    img.save("art/cottage_golden_hour.png")

Presets are tuned per genre (see PRESETS) and accept per-shot overrides:
yaw, pitch, fov, margin, shadows, floor, dof, ss, exposure, vignette,
letterbox, bloom, seed.
"""
import math

import numpy as np
from PIL import Image

from gamekit.palette import rgba
from .export3d import srgb_to_linear
from .render import _lin2srgb, _look

PI = math.pi


# ============================================================== presets ====

def _p(sky, key, fill, rim, amb, fog, floor, bloom, grade, fx, cam, sun=None, stars=0.0, particles=None, dof=0.0,
       shadows=True):
    return {"sky": sky, "key": key, "fill": fill, "rim": rim, "amb": amb, "fog": fog, "floor": floor, "bloom": bloom,
            "grade": grade, "fx": fx, "cam": cam, "sun": sun, "stars": stars, "particles": particles, "dof": dof,
            "shadows": shadows}


PRESETS = {
    # ---- neutral product shot: soft studio key, cool fill, glassy dark floor ----
    "studio": _p(
        sky={"top": "#171c2b", "horizon": "#3c4560", "bottom": "#11131c"},
        key={"az": -38, "el": 46, "color": "#fff2e0", "int": 3.0},
        fill={"az": 58, "el": 22, "color": "#9fb8ff", "int": 0.7},
        rim={"color": "#dbe7ff", "int": 1.5, "pow": 3.0},
        amb={"sky": "#8c9cc0", "ground": "#2d3040", "int": 0.55},
        fog={"color": "#262c3c", "density": 0.018},
        floor={"a": "#3d4358", "b": "#343a4e", "checker": 0.9, "rough": 0.55, "metal": 0.05},
        bloom={"threshold": 1.1, "strength": 0.20, "radius": 0.02},
        grade={"exposure": 1.0, "contrast": 1.06, "saturation": 1.06, "vignette": 0.35, "grain": 0.022, "chroma": 0.0012,
               "letterbox": 0.0},
        fx={"ambient": 1.0}, cam={"yaw": 34, "pitch": 20, "fov": 26, "margin": 0.14},
        particles={"kind": "dust", "count": 30, "colors": ["#cfe0ff"], "size": 0.0045, "strength": 0.35}),

    # ---- golden hour: low warm sun, long shadows, peach horizon ----
    "golden_hour": _p(
        sky={"top": "#2f4a8c", "horizon": "#ffb070", "bottom": "#4a3244", "horizon_t": 0.57},
        key={"az": 62, "el": 20, "color": "#ffd29a", "int": 3.5},
        fill={"az": -70, "el": 26, "color": "#86a0ee", "int": 0.9},
        rim={"color": "#ffe0b0", "int": 1.7, "pow": 2.8},
        amb={"sky": "#c8d2e6", "ground": "#46503c", "int": 0.62},
        fog={"color": "#e8ae92", "density": 0.008},
        floor={"a": "#4a8a52", "b": "#3f7c46", "checker": 0.9, "rough": 0.88, "metal": 0.0},
        bloom={"threshold": 0.95, "strength": 0.28, "radius": 0.028},
        grade={"exposure": 1.04, "contrast": 1.1, "saturation": 1.1, "vignette": 0.4, "grain": 0.028, "chroma": 0.0014,
               "letterbox": 0.0},
        fx={"ambient": 1.05}, cam={"yaw": 38, "pitch": 12, "fov": 26, "margin": 0.13},
        sun={"x": 0.74, "y": 0.4, "size": 0.16, "int": 0.5, "color": "#ffd8a0"},
        particles={"kind": "dust", "count": 30, "colors": ["#fff0cc"], "size": 0.0028, "strength": 0.32}),

    # ---- neon: magenta key, cyan fill, violet rim, glossy dark floor, bokeh ----
    "neon": _p(
        sky={"top": "#080616", "horizon": "#1b0f3a", "bottom": "#05040a", "horizon_t": 0.64},
        key={"az": -30, "el": 36, "color": "#ff4fd8", "int": 2.7},
        fill={"az": 62, "el": 20, "color": "#22e6ff", "int": 1.45},
        rim={"color": "#7a5cff", "int": 2.5, "pow": 2.6},
        amb={"sky": "#2a2350", "ground": "#0d0c1a", "int": 0.7},
        fog={"color": "#1a1240", "density": 0.026},
        floor={"a": "#16122a", "b": "#1e183c", "checker": 0.8, "rough": 0.24, "metal": 0.4},
        bloom={"threshold": 0.8, "strength": 0.5, "radius": 0.036},
        grade={"exposure": 1.05, "contrast": 1.1, "saturation": 1.18, "vignette": 0.45, "grain": 0.035, "chroma": 0.0022,
               "letterbox": 0.055},
        fx={"ambient": 1.15}, cam={"yaw": 33, "pitch": 13, "fov": 25, "margin": 0.13},
        stars=0.55, dof=0.55,
        particles={"kind": "bokeh", "count": 34, "colors": ["#ff4fd8", "#22e6ff", "#7a5cff"], "size": 0.022, "strength": 0.32}),

    # ---- horror: cold moon key, green kicker, heavy fog, deep vignette ----
    "horror": _p(
        sky={"top": "#060a14", "horizon": "#22344a", "bottom": "#070a10", "horizon_t": 0.57},
        key={"az": -52, "el": 40, "color": "#b4c8e8", "int": 2.9},
        fill={"az": 70, "el": 18, "color": "#4d8460", "int": 0.85},
        rim={"color": "#c6ee84", "int": 2.3, "pow": 2.6},
        amb={"sky": "#2e3c52", "ground": "#12161c", "int": 0.8},
        fog={"color": "#182838", "density": 0.034},
        floor={"a": "#3a434c", "b": "#2e363e", "checker": 0.9, "rough": 0.88, "metal": 0.0},
        bloom={"threshold": 0.9, "strength": 0.34, "radius": 0.03},
        grade={"exposure": 1.06, "contrast": 1.1, "saturation": 0.94, "vignette": 0.5, "grain": 0.045, "chroma": 0.0016,
               "letterbox": 0.075},
        fx={"ambient": 1.15}, cam={"yaw": 34, "pitch": 10, "fov": 25, "margin": 0.14},
        sun={"x": 0.8, "y": 0.2, "size": 0.07, "int": 0.7, "color": "#cfdcf2"}, stars=0.5, dof=0.35,
        particles={"kind": "dust", "count": 26, "colors": ["#b8ccd8"], "size": 0.003, "strength": 0.26}),

    # ---- epic: sunset sky with a magical purple kicker, embers ----
    "epic": _p(
        sky={"top": "#2a2a6e", "horizon": "#ff8a5c", "bottom": "#3a1f3a", "horizon_t": 0.60},
        key={"az": 55, "el": 22, "color": "#ffd08a", "int": 4.3},
        fill={"az": -65, "el": 30, "color": "#6f7de0", "int": 0.75},
        rim={"color": "#c58bff", "int": 2.2, "pow": 2.6},
        amb={"sky": "#9a8ad8", "ground": "#3a3048", "int": 0.55},
        fog={"color": "#7a6490", "density": 0.010},
        floor={"a": "#4a5a80", "b": "#405074", "checker": 0.9, "rough": 0.56, "metal": 0.12},
        bloom={"threshold": 0.95, "strength": 0.36, "radius": 0.032},
        grade={"exposure": 1.05, "contrast": 1.1, "saturation": 1.14, "vignette": 0.42, "grain": 0.028, "chroma": 0.0018,
               "letterbox": 0.065},
        fx={"ambient": 1.15}, cam={"yaw": 36, "pitch": 15, "fov": 26, "margin": 0.14},
        sun={"x": 0.68, "y": 0.44, "size": 0.26, "int": 0.65, "color": "#ffe0a8"}, stars=0.2, dof=0.35,
        particles={"kind": "embers", "count": 36, "colors": ["#ffb860", "#ff7a3a"], "size": 0.005, "strength": 0.8}),

    # ---- cozy: soft warm morning, honey light, pastel sky, lifted blacks ----
    "cozy": _p(
        sky={"top": "#6fb3e8", "horizon": "#ffd9b0", "bottom": "#c79a7a", "horizon_t": 0.60},
        key={"az": -42, "el": 31, "color": "#ffe0ae", "int": 3.4},
        fill={"az": 56, "el": 22, "color": "#ffb9a0", "int": 0.85},
        rim={"color": "#fff0c8", "int": 1.5, "pow": 2.8},
        amb={"sky": "#cfe2ff", "ground": "#c79a7a", "int": 0.78},
        fog={"color": "#ffd9b8", "density": 0.014},
        floor={"a": "#a8c48c", "b": "#94b47c", "checker": 0.9, "rough": 0.9, "metal": 0.0},
        bloom={"threshold": 1.05, "strength": 0.26, "radius": 0.028},
        grade={"exposure": 1.03, "contrast": 1.04, "saturation": 1.1, "vignette": 0.3, "grain": 0.02, "chroma": 0.001,
               "letterbox": 0.0},
        fx={"ambient": 1.05}, cam={"yaw": 38, "pitch": 20, "fov": 27, "margin": 0.13},
        sun={"x": 0.26, "y": 0.34, "size": 0.28, "int": 0.45, "color": "#fff0c8"},
        particles={"kind": "dust", "count": 36, "colors": ["#fff1d0"], "size": 0.005, "strength": 0.42}),

    # ---- puzzle_clean: bright, crisp, soft studio daylight on blue slate ----
    "puzzle_clean": _p(
        sky={"top": "#5d7fd6", "horizon": "#a9d4ff", "bottom": "#6d86c4", "horizon_t": 0.62},
        key={"az": -35, "el": 52, "color": "#ffffff", "int": 2.9},
        fill={"az": 60, "el": 28, "color": "#cfe8ff", "int": 0.8},
        rim={"color": "#ffffff", "int": 1.3, "pow": 3.0},
        amb={"sky": "#d6e4ff", "ground": "#6c7898", "int": 0.62},
        fog={"color": "#9cc0f0", "density": 0.007},
        floor={"a": "#4e6cab", "b": "#4562a2", "checker": 0.9, "rough": 0.5, "metal": 0.1},
        bloom={"threshold": 1.1, "strength": 0.2, "radius": 0.022},
        grade={"exposure": 1.0, "contrast": 1.09, "saturation": 1.12, "vignette": 0.25, "grain": 0.015, "chroma": 0.0008,
               "letterbox": 0.0},
        fx={"ambient": 1.05}, cam={"yaw": 35, "pitch": 26, "fov": 26, "margin": 0.14},
        particles={"kind": "dust", "count": 24, "colors": ["#ffffff"], "size": 0.0045, "strength": 0.28}),

    # ---- party_bright: saturated candy gradient, confetti, punchy colour ----
    "party_bright": _p(
        sky={"top": "#7a4fd8", "horizon": "#ff8fc8", "bottom": "#ffb870", "horizon_t": 0.58},
        key={"az": -40, "el": 44, "color": "#ffffff", "int": 3.2},
        fill={"az": 60, "el": 24, "color": "#ffd0e8", "int": 0.9},
        rim={"color": "#ffe27a", "int": 1.6, "pow": 2.8},
        amb={"sky": "#ffe6f4", "ground": "#5a4a8a", "int": 0.56},
        fog={"color": "#f09cd0", "density": 0.0045},
        floor={"a": "#2c9a96", "b": "#268c88", "checker": 0.85, "rough": 0.6, "metal": 0.02},
        bloom={"threshold": 1.0, "strength": 0.3, "radius": 0.028},
        grade={"exposure": 1.0, "contrast": 1.1, "saturation": 1.16, "vignette": 0.3, "grain": 0.02, "chroma": 0.0014,
               "letterbox": 0.0},
        fx={"ambient": 1.08}, cam={"yaw": 36, "pitch": 17, "fov": 27, "margin": 0.13},
        sun={"x": 0.5, "y": 0.28, "size": 0.3, "int": 0.4, "color": "#fff0b0"},
        particles={"kind": "confetti", "count": 40, "colors": ["#ff3c8c", "#22d6ff", "#ffd23c", "#9b5cff", "#5ce07a"],
                   "size": 0.007, "strength": 0.8}),

    # ---- moba_arena: high sun for top-down readability, green field ----
    "moba_arena": _p(
        sky={"top": "#4f8fe0", "horizon": "#bfe6ff", "bottom": "#6a9a6a", "horizon_t": 0.64},
        key={"az": -32, "el": 58, "color": "#fff6e0", "int": 3.4},
        fill={"az": 70, "el": 25, "color": "#bfe0ff", "int": 0.7},
        rim={"color": "#ffffff", "int": 1.1, "pow": 3.0},
        amb={"sky": "#c4dcff", "ground": "#5a7a4a", "int": 0.66},
        fog={"color": "#b4dcf0", "density": 0.007},
        floor={"a": "#5f9650", "b": "#548a46", "checker": 0.9, "rough": 0.9, "metal": 0.0},
        bloom={"threshold": 1.1, "strength": 0.22, "radius": 0.024},
        grade={"exposure": 1.0, "contrast": 1.09, "saturation": 1.12, "vignette": 0.28, "grain": 0.015, "chroma": 0.001,
               "letterbox": 0.0},
        fx={"ambient": 1.08}, cam={"yaw": 40, "pitch": 34, "fov": 26, "margin": 0.14},
        particles={"kind": "dust", "count": 22, "colors": ["#ffffff"], "size": 0.0045, "strength": 0.22}),

    # ---- noon_tactical: harsh midday, dusty tan ground, gritty grade ----
    "noon_tactical": _p(
        sky={"top": "#4a76b8", "horizon": "#d8d2c0", "bottom": "#8a7a5e", "horizon_t": 0.62},
        key={"az": -36, "el": 55, "color": "#fff2dc", "int": 3.3},
        fill={"az": 65, "el": 22, "color": "#a9c2e8", "int": 0.65},
        rim={"color": "#ffe8c0", "int": 1.2, "pow": 3.0},
        amb={"sky": "#b0c0da", "ground": "#5e5642", "int": 0.6},
        fog={"color": "#c8c0a8", "density": 0.009},
        floor={"a": "#9a865e", "b": "#8a7852", "checker": 0.9, "rough": 0.92, "metal": 0.0},
        bloom={"threshold": 1.15, "strength": 0.18, "radius": 0.022},
        grade={"exposure": 1.0, "contrast": 1.12, "saturation": 0.95, "vignette": 0.32, "grain": 0.03, "chroma": 0.0012,
               "letterbox": 0.0},
        fx={"ambient": 1.05}, cam={"yaw": 32, "pitch": 16, "fov": 26, "margin": 0.14},
        particles={"kind": "dust", "count": 32, "colors": ["#e8dcc0"], "size": 0.005, "strength": 0.32}),

    # ---- dusk: violet twilight, pink rim, first fireflies ----
    "dusk": _p(
        sky={"top": "#141a4a", "horizon": "#ff7a6a", "bottom": "#2a2048", "horizon_t": 0.60},
        key={"az": 50, "el": 15, "color": "#ff9e70", "int": 3.7},
        fill={"az": -60, "el": 28, "color": "#6a7ad8", "int": 0.95},
        rim={"color": "#ff9ae0", "int": 1.9, "pow": 2.7},
        amb={"sky": "#5f6ec8", "ground": "#2c2648", "int": 0.66},
        fog={"color": "#453a72", "density": 0.012},
        floor={"a": "#3a4480", "b": "#323c72", "checker": 0.9, "rough": 0.62, "metal": 0.08},
        bloom={"threshold": 0.95, "strength": 0.36, "radius": 0.03},
        grade={"exposure": 1.02, "contrast": 1.09, "saturation": 1.06, "vignette": 0.42, "grain": 0.03, "chroma": 0.0016,
               "letterbox": 0.05},
        fx={"ambient": 1.1}, cam={"yaw": 36, "pitch": 10, "fov": 26, "margin": 0.14},
        sun={"x": 0.7, "y": 0.52, "size": 0.2, "int": 0.45, "color": "#ffb080"}, stars=0.35, dof=0.3,
        particles={"kind": "fireflies", "count": 26, "colors": ["#ffe08a"], "size": 0.006, "strength": 1.1}),

    # ---- moonlight: blue hour, full moon, cool rim ----
    "moonlight": _p(
        sky={"top": "#050a1c", "horizon": "#1f3a6a", "bottom": "#050814", "horizon_t": 0.58},
        key={"az": -45, "el": 40, "color": "#b9d0ff", "int": 2.3},
        fill={"az": 65, "el": 22, "color": "#40558a", "int": 0.6},
        rim={"color": "#dbe8ff", "int": 1.9, "pow": 2.8},
        amb={"sky": "#3a4a7a", "ground": "#10141f", "int": 0.65},
        fog={"color": "#14223c", "density": 0.04},
        floor={"a": "#3a4a6a", "b": "#2f3d5c", "checker": 0.9, "rough": 0.65, "metal": 0.05},
        bloom={"threshold": 0.95, "strength": 0.33, "radius": 0.028},
        grade={"exposure": 1.0, "contrast": 1.08, "saturation": 0.95, "vignette": 0.45, "grain": 0.035, "chroma": 0.0014,
               "letterbox": 0.05},
        fx={"ambient": 1.1}, cam={"yaw": 36, "pitch": 16, "fov": 26, "margin": 0.14},
        sun={"x": 0.72, "y": 0.25, "size": 0.085, "int": 0.95, "color": "#dfe9ff"}, stars=0.9, dof=0.3,
        particles={"kind": "dust", "count": 36, "colors": ["#b9d0ff"], "size": 0.005, "strength": 0.35}),

    # ---- night_city: rhythm-game skyline mood, cyan key + magenta fill, bokeh ----
    "night_city": _p(
        sky={"top": "#05051a", "horizon": "#3a1a7a", "bottom": "#08061a", "horizon_t": 0.64},
        key={"az": -28, "el": 36, "color": "#2ee8ff", "int": 2.6},
        fill={"az": 62, "el": 20, "color": "#ff3fd0", "int": 1.5},
        rim={"color": "#b05cff", "int": 2.7, "pow": 2.6},
        amb={"sky": "#2a2a66", "ground": "#0c0a1a", "int": 0.75},
        fog={"color": "#24145c", "density": 0.026},
        floor={"a": "#1a1636", "b": "#221c44", "checker": 0.8, "rough": 0.22, "metal": 0.4},
        bloom={"threshold": 0.8, "strength": 0.52, "radius": 0.036},
        grade={"exposure": 1.05, "contrast": 1.1, "saturation": 1.2, "vignette": 0.45, "grain": 0.035, "chroma": 0.0024,
               "letterbox": 0.055},
        fx={"ambient": 1.2}, cam={"yaw": 35, "pitch": 13, "fov": 25, "margin": 0.13},
        stars=0.8, dof=0.55,
        particles={"kind": "bokeh", "count": 40, "colors": ["#2ee8ff", "#ff3fd0", "#b05cff", "#ffe27a"], "size": 0.024,
                   "strength": 0.34}),

    # ---- toybox: candy-coloured bright studio for the classic set ----
    "toybox": _p(
        sky={"top": "#3f9ef0", "horizon": "#ffc8ea", "bottom": "#7f98e0", "horizon_t": 0.6},
        key={"az": -38, "el": 50, "color": "#fffaf2", "int": 3.0},
        fill={"az": 56, "el": 24, "color": "#b4dcff", "int": 0.8},
        rim={"color": "#ffe0f0", "int": 1.5, "pow": 2.8},
        amb={"sky": "#f4e8ff", "ground": "#8a6e8c", "int": 0.58},
        fog={"color": "#ffccec", "density": 0.0045},
        floor={"a": "#e0a870", "b": "#d49c64", "checker": 0.85, "rough": 0.55, "metal": 0.03},
        bloom={"threshold": 1.05, "strength": 0.24, "radius": 0.026},
        grade={"exposure": 1.0, "contrast": 1.1, "saturation": 1.14, "vignette": 0.28, "grain": 0.018, "chroma": 0.001,
               "letterbox": 0.0},
        fx={"ambient": 1.05}, cam={"yaw": 35, "pitch": 18, "fov": 26, "margin": 0.14},
        particles={"kind": "dust", "count": 28, "colors": ["#ffffff"], "size": 0.0045, "strength": 0.28}),
}

ALIASES = {"daylight": "puzzle_clean", "party": "party_bright", "cozy": "cozy", "moba": "moba_arena", "night": "moonlight",
           "sunset": "golden_hour", "tactical": "noon_tactical"}


def presets():
    return sorted(PRESETS)


def get_preset(name="studio", **overrides):
    """Return a copy of a preset dict with flat per-shot overrides applied."""
    name = ALIASES.get(name, name)
    if name not in PRESETS:
        raise KeyError("unknown cinematic preset %r - choose from %s" % (name, ", ".join(presets())))
    P = {k: (dict(v) if isinstance(v, dict) else v) for k, v in PRESETS[name].items()}
    P["name"] = name
    for k, v in overrides.items():
        if v is None:
            continue
        if k in ("yaw", "pitch"):
            P["cam"][k] = float(v)
        elif k == "fov":
            P["cam"]["fov"] = float(v)
        elif k == "margin":
            P["cam"]["margin"] = float(v)
        elif k in ("exposure", "contrast", "saturation", "vignette", "grain", "chroma", "letterbox"):
            P["grade"][k] = float(v)
        elif k == "bloom":
            if isinstance(v, dict):
                P["bloom"].update(v)
            elif v is False:
                P["bloom"]["strength"] = 0.0
            else:
                P["bloom"]["strength"] = float(v)
        elif k == "floor":
            if isinstance(v, dict):
                P["floor"].update(v)
            elif not v:
                P["floor"] = None
        elif k == "shadows":
            P["shadows"] = bool(v)
        elif k == "dof":
            P["dof"] = float(v)
        elif k in ("ss", "seed", "focus", "shadow_res"):
            P[k] = v
        elif k == "fx":
            P["fx"].update(v)
    return P


# ============================================================ small utils ====

def _lin(c):
    if isinstance(c, str):
        return srgb_to_linear(np.array(rgba(c)[:3], np.float64))
    return np.array(c, np.float64)


def _n(v, axis=-1):
    return v / np.maximum(np.linalg.norm(v, axis=axis, keepdims=True), 1e-12)


def _smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def _gauss_blur(a, sigma):
    """Separable Gaussian through FFT (reflect padded), works on (H, W) or (H, W, C)."""
    if sigma is None or sigma < 0.3:
        return a
    H, W = a.shape[:2]
    pad = int(min(max(2, sigma * 2.5), (min(H, W) - 1) // 2))
    ap = np.pad(a, [(pad, pad), (pad, pad)] + [(0, 0)] * (a.ndim - 2), mode="reflect")
    fy = np.fft.fftfreq(ap.shape[0])[:, None]
    fx = np.fft.rfftfreq(ap.shape[1])[None, :]
    k = np.exp(-2 * (PI * sigma) ** 2 * (fx ** 2 + fy ** 2))
    if a.ndim == 2:
        return np.fft.irfft2(np.fft.rfft2(ap) * k, s=ap.shape[:2])[pad:-pad, pad:-pad]
    out = np.empty_like(ap)
    for c in range(a.shape[2]):
        out[..., c] = np.fft.irfft2(np.fft.rfft2(ap[..., c]) * k, s=ap.shape[:2])
    return out[pad:-pad, pad:-pad]


def _resize(a, ow, oh):
    """Bilinear resize of a float (H, W, C) or (H, W) array."""
    H, W = a.shape[:2]
    ys = np.clip((np.arange(oh) + 0.5) * H / oh - 0.5, 0, H - 1)
    xs = np.clip((np.arange(ow) + 0.5) * W / ow - 0.5, 0, W - 1)
    y0 = np.floor(ys).astype(int)
    x0 = np.floor(xs).astype(int)
    y1 = np.minimum(y0 + 1, H - 1)
    x1 = np.minimum(x0 + 1, W - 1)
    wy = (ys - y0)[:, None]
    wx = (xs - x0)[None, :]
    if a.ndim == 3:
        wy = wy[..., None]
        wx = wx[..., None]
    return (a[y0][:, x0] * (1 - wx) + a[y0][:, x1] * wx) * (1 - wy) + (a[y1][:, x0] * (1 - wx) + a[y1][:, x1] * wx) * wy


def _aces(c):
    return np.clip((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0, 1)


def _bilinear(a, x, y):
    H, W = a.shape[:2]
    x = np.clip(x, 0, W - 1.001)
    y = np.clip(y, 0, H - 1.001)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    wx = x - x0
    wy = y - y0
    return (a[y0, x0] * (1 - wx) + a[y0, x0 + 1] * wx) * (1 - wy) + (a[y0 + 1, x0] * (1 - wx) + a[y0 + 1, x0 + 1] * wx) * wy


def _bilinear3(a, x, y):
    """Bilinear lookup in an (H, W, C) image for many points -> (N, C)."""
    H, W = a.shape[:2]
    x = np.clip(x, 0, W - 1.001)
    y = np.clip(y, 0, H - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    wx, wy = (x - x0)[:, None], (y - y0)[:, None]
    return (a[y0, x0] * (1 - wx) + a[y0, x0 + 1] * wx) * (1 - wy) + (a[y0 + 1, x0] * (1 - wx) + a[y0 + 1, x0 + 1] * wx) * wy


def _splat(buf, px, py, radius, color, strength, hard=False):
    """Additively splat one soft gaussian dot into an HDR buffer (H, W, 3)."""
    H, W = buf.shape[:2]
    r = max(radius, 0.8)
    x0, x1 = int(max(0, math.floor(px - r * 2.6))), int(min(W, math.ceil(px + r * 2.6) + 1))
    y0, y1 = int(max(0, math.floor(py - r * 2.6))), int(min(H, math.ceil(py + r * 2.6) + 1))
    if x1 <= x0 or y1 <= y0:
        return
    ys = np.arange(y0, y1, dtype=np.float32)[:, None] + 0.5 - py
    xs = np.arange(x0, x1, dtype=np.float32)[None, :] + 0.5 - px
    d2 = (xs * xs + ys * ys) / (r * r)
    if hard:
        g = _smoothstep(1.0, 0.72, np.sqrt(d2)).astype(np.float32)
        g *= 0.75 + 0.25 * np.clip(1 - d2, 0, 1)
    else:
        g = np.exp(-d2 * 1.6).astype(np.float32)
    buf[y0:y1, x0:x1] += g[..., None] * (np.asarray(color, np.float32) * strength)


# ============================================================ rasteriser ====

class _GBuf:
    __slots__ = ("fid", "b0", "b1", "z")

    def __init__(self, fid, b0, b1, z):
        self.fid, self.b0, self.b1, self.z = fid, b0, b1, z


def _gbuffer(Ps, fids, W, H, zinit=None, cull=True, bias=0.0, persp=True):
    """Rasterise triangles (screen coords Ps: (K,3,3)) into a small G-buffer.

    fid: face id per pixel (-1 empty), b0/b1: perspective-correct barycentrics, z: view depth.
    With persp=False depth and barycentrics interpolate linearly (orthographic shadow maps).
    """
    zbuf = np.full((H, W), np.inf, np.float32) if zinit is None else zinit.astype(np.float32).copy()
    fidbuf = np.full((H, W), -1, np.int32)
    b0buf = np.zeros((H, W), np.float32)
    b1buf = np.zeros((H, W), np.float32)
    if len(Ps) == 0:
        return _GBuf(fidbuf, b0buf, b1buf, zbuf)
    # float64 throughout: clipped triangles can reach ~1e5 px at the near plane, where
    # float32 products lose enough precision to flip the edge tests of thin slivers.
    P2 = Ps[..., :2].astype(np.float64)
    Z = Ps[..., 2].astype(np.float64)
    area = (P2[:, 1, 0] - P2[:, 0, 0]) * (P2[:, 2, 1] - P2[:, 0, 1]) - (P2[:, 2, 0] - P2[:, 0, 0]) * (P2[:, 1, 1] - P2[:, 0, 1])
    ok = (Z.min(1) > 0.02) & (np.abs(area) > 1e-7)
    if cull:
        ok &= area < 0
    xmin = np.floor(P2[..., 0].min(1))
    xmax = np.ceil(P2[..., 0].max(1))
    ymin = np.floor(P2[..., 1].min(1))
    ymax = np.ceil(P2[..., 1].max(1))
    for i in np.nonzero(ok)[0]:
        x0, x1 = int(max(0, xmin[i])), int(min(W - 1, xmax[i]))
        y0, y1 = int(max(0, ymin[i])), int(min(H - 1, ymax[i]))
        if x1 < x0 or y1 < y0:
            continue
        ys = np.arange(y0, y1 + 1, dtype=np.float64)[:, None] + 0.5
        xs = np.arange(x0, x1 + 1, dtype=np.float64)[None, :] + 0.5
        ax, ay = P2[i, 0]
        bx, by = P2[i, 1]
        cx, cy = P2[i, 2]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not inside.any():
            continue
        z0, z1, z2 = Z[i]
        if persp:
            iz = w0 / z0 + w1 / z1 + w2 / z2
            z = 1.0 / np.maximum(iz, 1e-6)
            pb0, pb1 = (w0 / z0) * z, (w1 / z1) * z
        else:
            z = w0 * z0 + w1 * z1 + w2 * z2
            pb0, pb1 = w0, w1
        sz = zbuf[y0:y1 + 1, x0:x1 + 1]
        hit = inside & (z < sz + bias) & (z > 0)
        if not hit.any():
            continue
        sz[hit] = z[hit].astype(np.float32)
        fidbuf[y0:y1 + 1, x0:x1 + 1][hit] = fids[i]
        b0buf[y0:y1 + 1, x0:x1 + 1][hit] = pb0[hit].astype(np.float32)
        b1buf[y0:y1 + 1, x0:x1 + 1][hit] = pb1[hit].astype(np.float32)
    return _GBuf(fidbuf, b0buf, b1buf, zbuf)


# ============================================================ main render ====

def render_cinematic(mesh, width=1280, height=720, preset="studio", **overrides):
    """Render a finished key-art frame of `mesh` and return a PIL RGB image."""
    P = get_preset(preset, **overrides)
    seed = int(P.get("seed", 7))
    rng = np.random.default_rng(seed)
    ss = int(P.get("ss", 2) or 2)
    while ss > 1 and width * height * ss * ss > 5_200_000:
        ss -= 1
    W, H = int(width * ss), int(height * ss)
    aspect = W / H

    v = np.asarray(mesh.v, np.float64)
    if len(v) == 0 or len(mesh.f) == 0:
        raise ValueError("mesh has no geometry")
    faces = np.asarray(mesh.f, np.int64)
    fm = np.asarray(mesh.fm, np.int64)
    lo, hi = v.min(0), v.max(0)
    center = (lo + hi) / 2
    R = float(np.linalg.norm(hi - lo) / 2) or 1.0

    # ---------------------------------------------------------------- camera --
    cam = P["cam"]
    yaw, pitch, fov, margin = cam["yaw"], cam["pitch"], cam["fov"], cam["margin"]
    yr, pr = math.radians(yaw), math.radians(pitch)
    dirv = np.array([math.sin(yr) * math.cos(pr), math.sin(pr), math.cos(yr) * math.cos(pr)])
    half = math.tan(math.radians(fov) / 2)
    dist = R / math.sin(math.radians(fov) / 2) * (1 + margin)
    eye = center + dirv * dist
    cr, cu, cf = _look(eye, center)

    def project(pts):
        d = pts - eye
        x, y, z = d @ cr, d @ cu, d @ cf
        zz = np.maximum(z, 1e-6)
        sx = (x / (zz * half) * 0.5 + 0.5) * W
        sy = (0.5 - y / (zz * half) * 0.5) * H
        return np.stack([sx, sy, z], -1)

    # ------------------------------------------------------------- materials --
    mats = mesh.materials
    nm = len(mats)
    base = np.array([_lin(m.color) for m in mats], np.float64).reshape(nm, 3)
    rough = np.array([float(m.roughness) for m in mats], np.float64)
    metal = np.array([float(m.metallic) for m in mats], np.float64)
    emis = np.array([_lin(m.emissive) if m.emissive else np.zeros(3) for m in mats], np.float64).reshape(nm, 3)
    estr = np.array([float(m.emissive_strength) if m.emissive else 0.0 for m in mats], np.float64)
    alpha = np.array([float(m.alpha) for m in mats], np.float64)
    unlit = np.array([bool(m.unlit) for m in mats])
    dbl = np.array([bool(m.double_sided) for m in mats])

    # ----------------------------------------------------------------- floor --
    verts = [v]
    faces_l = [faces]
    fm_l = [fm]
    floor_cfg = P.get("floor")
    use_floor = bool(floor_cfg)
    floor_y = float(lo[1]) - max(0.002, 0.004 * R)
    if use_floor:
        S = max(R * 16.0, 14.0)
        ncell = 32
        cx, cz = float(center[0]), float(center[2])
        xs = np.linspace(cx - S, cx + S, ncell + 1)
        zs = np.linspace(cz - S, cz + S, ncell + 1)
        fv = []
        for z in zs:
            for x in xs:
                fv.append((x, floor_y, z))
        fv = np.array(fv, np.float64)
        off = len(v)                      # floor vertex indices are offset into the combined array
        ff = []
        for j in range(ncell):
            for i in range(ncell):
                a = off + j * (ncell + 1) + i
                b = a + 1
                c = a + (ncell + 1) + 1
                d = a + (ncell + 1)
                ff.append((a, c, b))
                ff.append((a, d, c))
        verts.append(fv)
        faces_l.append(np.array(ff, np.int64))
        fm_l.append(np.full(len(ff), nm, np.int64))
        base = np.vstack([base, _lin(floor_cfg["a"])[None, :]])
        rough = np.append(rough, float(floor_cfg.get("rough", 0.7)))
        metal = np.append(metal, float(floor_cfg.get("metal", 0.0)))
        emis = np.vstack([emis, np.zeros((1, 3))])
        estr = np.append(estr, 0.0)
        alpha = np.append(alpha, 1.0)
        unlit = np.append(unlit, False)
        dbl = np.append(dbl, False)

    allv = np.vstack(verts)
    F = np.vstack(faces_l)
    FM = np.concatenate(fm_l)
    A, B, C = allv[F[:, 0]], allv[F[:, 1]], allv[F[:, 2]]
    Nrm = _n(np.cross(B - A, C - A))
    deg = np.linalg.norm(np.cross(B - A, C - A), axis=1) < 1e-12
    Nrm[deg] = (0.0, 1.0, 0.0)
    is_floor = FM == nm if use_floor else np.zeros(len(F), bool)

    # classify faces
    f_unlit = unlit[FM]
    f_trans = (~f_unlit) & (alpha[FM] < 0.999)
    f_opaque = (~f_unlit) & (~f_trans)
    f_dbl = dbl[FM]

    # ------------------------------------------------------------- lighting ---
    Lk = P["key"]
    laz, lel = math.radians(yaw + Lk["az"]), math.radians(Lk["el"])
    Ldir = np.array([math.sin(laz) * math.cos(lel), math.sin(lel), math.cos(laz) * math.cos(lel)])
    key_col = _lin(Lk["color"]) * float(Lk["int"])
    Fk = P["fill"]
    faz, fel = math.radians(yaw + Fk["az"]), math.radians(Fk["el"])
    Fdir = np.array([math.sin(faz) * math.cos(fel), math.sin(fel), math.cos(faz) * math.cos(fel)])
    fill_col = _lin(Fk["color"]) * float(Fk["int"])
    rim_col = _lin(P["rim"]["color"]) * float(P["rim"]["int"])
    rim_pow = float(P["rim"]["pow"])
    amb_sky = _lin(P["amb"]["sky"]) * float(P["amb"]["int"])
    amb_gnd = _lin(P["amb"]["ground"]) * float(P["amb"]["int"])
    fog_col = _lin(P["fog"]["color"])
    fog_den = float(P["fog"]["density"]) * (ss ** 0.0)
    fx_amb = float(P["fx"].get("ambient", 1.0))
    shadows_on = bool(P["shadows"])
    floor_a = _lin(floor_cfg["a"]) if use_floor else None
    floor_b = _lin(floor_cfg["b"]) if use_floor else None
    floor_mid = (floor_a + floor_b) * 0.5 if use_floor else None
    floor_chk = min(0.46, max(0.18, R * 0.105)) if use_floor else 1.0
    floor_ctr = 0.05 + 0.42 * max(0.05, float(floor_cfg.get("checker", 0.9))) if use_floor else 0.0
    floor_gain = float(floor_cfg.get("gain", 0.82)) if use_floor else 1.0

    # shadow map (orthographic from the key light)
    sm = None
    if shadows_on:
        SR = int(P.get("shadow_res", 1024 if W >= 1024 else 768))
        dist_l = R * 2.2 + 1.0
        light_eye = center + Ldir * dist_l
        lr, lu, lf = _look(light_eye, center)
        lscale = R * 1.55
        d = allv - light_eye
        lx = (d @ lr) / lscale * 0.5 + 0.5
        ly = (d @ lu) / lscale * 0.5 + 0.5
        lz = d @ lf
        sxy = np.stack([lx * SR, (1 - ly) * SR, lz], -1)
        sel = np.nonzero(f_opaque)[0]
        smz = _gbuffer(sxy[F[sel]], sel, SR, SR, cull=False, persp=False).z
        smz[smz > 1e5] = np.inf
        sm = {"z": smz.astype(np.float32), "res": SR, "lr": lr, "lu": lu, "lf": lf, "eye": light_eye, "scale": lscale, "R": R}

    def shadow_factor(world, N, L):
        d = world - sm["eye"]
        u = (d @ sm["lr"]) / sm["scale"] * 0.5 + 0.5
        v = (d @ sm["lu"]) / sm["scale"] * 0.5 + 0.5
        z = d @ sm["lf"]
        ndl_r = np.clip(N @ L, 0, 1)
        bias = (0.0015 + 0.006 * (1 - ndl_r)) * (2 * R)
        sr = sm["res"]
        fx_ = u * sr - 0.5
        fy_ = (1 - v) * sr - 0.5
        ix = np.floor(fx_).astype(np.int32)
        iy = np.floor(fy_).astype(np.int32)
        inside = (u > 0.002) & (u < 0.998) & (v > 0.002) & (v < 0.998)
        acc = np.zeros(len(world), np.float32)
        zz = (z - bias).astype(np.float32)
        smz = sm["z"]
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                px = np.clip(ix + ox, 0, sr - 1)
                py = np.clip(iy + oy, 0, sr - 1)
                acc += (zz <= smz[py, px]).astype(np.float32)
        f = acc / 9.0
        return np.where(inside, f, 1.0).astype(np.float64)

    # ----------------------------------------------------------- background ----
    yn = (np.arange(H, dtype=np.float32) + 0.5) / H
    xn = (np.arange(W, dtype=np.float32) + 0.5) / W
    sky = P["sky"]
    hor = float(sky.get("horizon_t", 0.6))
    top_c, hor_c, bot_c = _lin(sky["top"]), _lin(sky["horizon"]), _lin(sky["bottom"])
    t_top = (np.clip(1 - yn / hor, 0, 1) ** 0.85)[:, None, None]
    t_bot = (np.clip((yn - hor) / max(1 - hor, 1e-3), 0, 1) ** 0.9)[:, None, None]
    bg = np.where((yn < hor)[:, None, None], hor_c + (top_c - hor_c) * t_top, hor_c + (bot_c - hor_c) * t_bot)
    bg = np.ascontiguousarray(np.broadcast_to(bg, (H, W, 3)).astype(np.float32))
    # stars (above horizon only)
    stars = float(P.get("stars", 0.0))
    if stars > 0:
        n_st = int(220 * stars)
        sxs = rng.random(n_st) * W
        sys_ = rng.random(n_st) * H * (hor - 0.02)
        sbr = (rng.random(n_st) ** 2.2) * stars
        scol = np.array([0.85, 0.9, 1.0])
        for sx_, sy_, sb in zip(sxs, sys_, sbr):
            _splat(bg, sx_, sy_, 0.55 * ss + 0.35, scol, 1.6 * sb)
    # sun / moon disc + glow
    sun = P.get("sun")
    if sun:
        dx = (xn[None, :] - sun["x"]) * aspect
        dy = yn[:, None] - sun["y"]
        dd = np.sqrt(dx * dx + dy * dy) / max(float(sun["size"]), 1e-3)
        sc = _lin(sun["color"]) * float(sun["int"])
        glow = np.exp(-dd * dd * 1.4) * 1.0 + np.exp(-dd * 1.5) * 0.38 + (dd < 0.24).astype(np.float32) * 1.6
        bg += (glow * (yn[:, None] < hor + 0.08))[..., None].astype(np.float32) * sc[None, None, :].astype(np.float32)
    hdr = bg.astype(np.float32)

    # ------------------------------------------------------ world-space tris --
    # Camera-space vertices: x right, y up, z forward depth (positive in front of the eye).
    cam_v = np.stack([(allv - eye) @ cr, (allv - eye) @ cu, (allv - eye) @ cf], -1)
    ZNEAR = 0.06

    def clip_near(fids):
        """Clip the faces `fids` against the near plane. Returns camera-space triangles (K,3,3),
        world-space triangles (K,3,3) and the source face id of every clipped triangle."""
        if len(fids) == 0:
            e = np.zeros((0, 3, 3))
            return e, e, np.zeros(0, np.int64)
        ca, cb, cc = cam_v[F[fids, 0]], cam_v[F[fids, 1]], cam_v[F[fids, 2]]
        z0, z1, z2 = ca[:, 2], cb[:, 2], cc[:, 2]
        inside = (z0 >= ZNEAR) & (z1 >= ZNEAR) & (z2 >= ZNEAR)
        outside = (z0 < ZNEAR) & (z1 < ZNEAR) & (z2 < ZNEAR)
        tris, ids = [], []
        if inside.any():
            tris.append(np.stack([ca[inside], cb[inside], cc[inside]], 1))
            ids.append(fids[inside])
        for k in np.nonzero(~inside & ~outside)[0]:
            poly = []
            for P, Q in ((ca[k], cb[k]), (cb[k], cc[k]), (cc[k], ca[k])):
                pin, qin = P[2] >= ZNEAR, Q[2] >= ZNEAR
                if pin:
                    poly.append(P)
                if pin != qin:
                    t = (ZNEAR - P[2]) / (Q[2] - P[2])
                    poly.append(P + (Q - P) * t)
            for j in range(1, len(poly) - 1):
                tris.append(np.array([[poly[0], poly[j], poly[j + 1]]]))
                ids.append(fids[k:k + 1])
        if not tris:
            e = np.zeros((0, 3, 3))
            return e, e, np.zeros(0, np.int64)
        tc = np.concatenate(tris, 0)
        tw = eye + tc[..., 0:1] * cr + tc[..., 1:2] * cu + tc[..., 2:3] * cf
        return tc, tw, np.concatenate(ids, 0)

    def proj_cam(tc):
        """Project clipped camera-space triangles (K,3,3) to screen x, y and view depth."""
        zz = tc[..., 2]
        sx = (tc[..., 0] / (zz * half) * 0.5 + 0.5) * W
        sy = (0.5 - tc[..., 1] / (zz * half) * 0.5) * H
        return np.stack([sx, sy, zz], -1)

    # opaque G-buffer: single-sided faces are back-face culled, double-sided keep both windings
    sel = np.nonzero(f_opaque)[0]
    tc, tw, fid = clip_near(sel)
    Ps = proj_cam(tc)
    P2 = Ps[..., :2]
    area = (P2[:, 1, 0] - P2[:, 0, 0]) * (P2[:, 2, 1] - P2[:, 0, 1]) - (P2[:, 2, 0] - P2[:, 0, 0]) * (P2[:, 1, 1] - P2[:, 0, 1])
    keep = (area < -1e-7) | f_dbl[fid]
    gb = _gbuffer(Ps[keep], np.nonzero(keep)[0], W, H, cull=False)
    oA, oB, oC, oF = tw[:, 0], tw[:, 1], tw[:, 2], fid

    f0_all = np.where(metal[:, None] > 0, metal[:, None] * base + (1 - metal[:, None]) * 0.04, 0.04)

    def shade_block(world, N, matid, shadow, fog_depth, base_override=None, rough_override=None, metal_override=None,
                    rim_mul=None):
        base_c = base[matid] if base_override is None else base_override
        rgh = np.clip(rough[matid] if rough_override is None else rough_override, 0.04, 1.0)
        mtl = metal[matid] if metal_override is None else metal_override
        em = emis[matid]
        es = estr[matid]
        V = _n(eye - world)
        ndv = np.clip((N * V).sum(1), 1e-3, 1.0)
        f0 = mtl[:, None] * base_c + (1 - mtl[:, None]) * 0.04
        # ---- key light (GGX) + shadow
        L = Ldir
        nl_raw = N @ L
        nl = np.clip(nl_raw, 0, 1)
        vis = nl * shadow
        Hh = _n(L[None, :] + V)
        ndh = np.clip((N * Hh).sum(1), 0, 1)
        vdh = np.clip((V * Hh).sum(1), 0, 1)
        a = np.maximum(rgh, 0.06) ** 2
        a2 = a * a
        D = a2 / (PI * (ndh * ndh * (a2 - 1) + 1) ** 2 + 1e-7)
        F = f0 + (1 - f0) * ((1 - vdh) ** 5)[:, None]
        kk = (rgh + 1) ** 2 / 8.0
        G = (nl / (nl * (1 - kk) + kk + 1e-7)) * (ndv / (ndv * (1 - kk) + kk))
        spec = np.minimum(D * G / (4 * nl * ndv + 1e-3), 30.0)
        col = (base_c * (1 - mtl[:, None]) * (vis / PI)[:, None] + spec[:, None] * F * vis[:, None]) * key_col
        # ---- fill light (diffuse + soft wrap)
        nf = np.clip(N @ Fdir, 0, 1)
        col += base_c * (1 - mtl[:, None]) * (nf / PI)[:, None] * fill_col
        # ---- hemisphere ambient with shadow-aware AO
        hemi = 0.5 + 0.5 * N[:, 1]
        amb = amb_gnd[None, :] + (amb_sky - amb_gnd)[None, :] * hemi[:, None]
        ao = (0.42 + 0.58 * shadow)[:, None] if shadows_on else 1.0
        col += base_c * (1 - mtl[:, None]) * amb * ao
        # ---- environment specular for metals / glossy surfaces
        Rv = 2.0 * ((N * V).sum(1))[:, None] * N - V
        env = amb_gnd[None, :] + (amb_sky - amb_gnd)[None, :] * np.clip(0.5 + 0.5 * Rv[:, 1], 0, 1)[:, None]
        env = env + key_col[None, :] * 0.12 * (np.clip(Rv @ L, 0, 1) ** 8)[:, None]
        Fenv = f0 + (1 - f0) * ((1 - ndv) ** 5 * (1 - rgh))[:, None]
        col += env * Fenv * ao * (0.3 + 0.7 * (1 - rgh))[:, None] * float(P["fx"].get("env", 1.0))
        # ---- rim light
        rim = ((1 - ndv) ** rim_pow)[:, None] * rim_col[None, :] * (0.35 + 0.65 * base_c)
        col += rim * 0.45 * (1.0 if rim_mul is None else np.asarray(rim_mul).reshape(-1, 1))
        # ---- emissive
        col += em * es[:, None]
        # ---- fog
        fg = (1 - np.exp(-fog_den * fog_depth))[:, None]
        col = col * (1 - fg) + fog_col[None, :] * fg
        return np.maximum(col, 0.0)

    # hand-painted meshes (painted.bake): the colour comes from the baked atlas
    painted = getattr(mesh, "texture", None) is not None and getattr(mesh, "uv", None) is not None
    if painted:
        ptex = srgb_to_linear(np.asarray(mesh.texture.convert("RGB"), np.float64))
        pth, ptw = ptex.shape[:2]
        puv = np.asarray(mesh.uv, np.float64)[faces]              # (Mf, 3, 2)
        p_unlit = bool(getattr(mesh, "tex_unlit", False))
        n_mesh_f = len(faces)
        p_face = np.array([getattr(mm, "texture", None) == "painted" for mm in mats], bool)[fm]
        # light level the painting was made for: warm key in front, sky fill behind
        p_gain = float(P.get("paint_gain", 1.0)) * (0.45 + 0.35 * float(np.clip(np.max(key_col) / 3.0, 0.3, 1.2)))

    def painted_color(world, f, shadow):
        Af, Bf, Cf = A[f], B[f], C[f]
        e0, e1, e2 = Bf - Af, Cf - Af, world - Af
        d00, d01, d11 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1)
        d20, d21 = (e2 * e0).sum(1), (e2 * e1).sum(1)
        den = d00 * d11 - d01 * d01
        den = np.where(np.abs(den) < 1e-18, 1e-18, den)
        bv = (d11 * d20 - d01 * d21) / den
        bw = (d00 * d21 - d01 * d20) / den
        bu = 1 - bv - bw
        t = puv[f]
        u = (bu * t[:, 0, 0] + bv * t[:, 1, 0] + bw * t[:, 2, 0]) * ptw - 0.5
        v = (bu * t[:, 0, 1] + bv * t[:, 1, 1] + bw * t[:, 2, 1]) * pth - 0.5
        alb = _bilinear3(ptex, u, v)
        if not p_unlit:
            return None, alb
        tint = key_col / max(float(np.max(key_col)), 1e-6)
        light = (0.60 + 0.40 * shadow)[:, None] * (0.80 + 0.20 * tint[None, :]) + amb_sky[None, :] * 0.10
        return alb * light * p_gain, alb

    # ---- opaque pass (chunked to bound peak memory)
    opaque_mask = gb.fid >= 0
    idx = np.nonzero(opaque_mask.ravel())[0]
    CH = 350_000
    for s0 in range(0, len(idx), CH):
        ii = idx[s0:s0 + CH]
        k = gb.fid.ravel()[ii].astype(np.int64)
        f = oF[k]
        w0 = gb.b0.ravel()[ii].astype(np.float64)
        w1 = gb.b1.ravel()[ii].astype(np.float64)
        world = w0[:, None] * oA[k] + w1[:, None] * oB[k] + (1 - w0 - w1)[:, None] * oC[k]
        N = Nrm[f].copy()
        fl = is_floor[f]
        Vv = _n(eye - world)
        # double-sided faces: flip normals that face away
        flip = (N * Vv).sum(1) < 0
        N[flip] *= -1.0
        depth = (world - eye) @ cf
        matid = FM[f]
        shadow = shadow_factor(world, N, Ldir) if shadows_on else np.ones(len(ii))
        pm = pc = alb = None
        if painted:
            pm = f < n_mesh_f
            pm[pm] = p_face[f[pm]]
            if pm.any():
                pc, alb = painted_color(world[pm], f[pm], shadow[pm])
            else:
                pm = None
        if use_floor and fl.any():
            # procedural checker on floor pixels
            bx = np.floor((world[:, 0] - cx) / floor_chk).astype(np.int64)
            bz = np.floor((world[:, 2] - cz) / floor_chk).astype(np.int64)
            chk = ((bx + bz) & 1).astype(np.float64)
            # anti-alias the far checker with distance
            fade = np.clip((depth - (dist + R * 0.25)) / (R * 3.0), 0, 1)
            chk = chk * (1 - fade) + 0.5 * fade
            diag = 0.5 + 0.5 * np.sin((world[:, 0] + world[:, 2]) * 1.3 / max(R, 1.0))
            fb_mix = floor_a[None, :] * (1 - chk[:, None]) + floor_b[None, :] * chk[:, None]
            fb = (floor_mid[None, :] + (fb_mix - floor_mid[None, :]) * floor_ctr) * floor_gain * (0.97 + 0.03 * diag[:, None])
            base_c = base[matid].copy()
            base_c[fl] = fb[fl]
            if pm is not None:
                base_c[pm] = alb
            rgh_o = np.where(fl, rough[matid], rough[matid])
            rim_m = np.where(fl, 0.10, 1.0)
            col = shade_block(world, N, matid, shadow, depth, base_override=base_c, rough_override=rgh_o, rim_mul=rim_m)
        else:
            bo = None
            if pm is not None:
                bo = base[matid].copy()
                bo[pm] = alb
            col = shade_block(world, N, matid, shadow, depth, base_override=bo)
        if pm is not None and pc is not None:     # unlit paint: keep the painted light, add only fog
            fg = (1 - np.exp(-fog_den * depth[pm]))[:, None]
            col[pm] = pc * (1 - fg) + fog_col[None, :] * fg
        hdr.reshape(-1, 3)[ii] = col.astype(np.float32)

    # ---- transparent pass (alpha blend, single nearest layer)
    tsel = np.nonzero(f_trans)[0]
    if len(tsel):
        ttc, ttw, tfid = clip_near(tsel)
        gbt = _gbuffer(proj_cam(ttc), np.arange(len(tfid)), W, H, zinit=gb.z, cull=False)
        tmask = gbt.fid >= 0
        tidx = np.nonzero(tmask.ravel())[0]
        for s0 in range(0, len(tidx), CH):
            ii = tidx[s0:s0 + CH]
            k = gbt.fid.ravel()[ii].astype(np.int64)
            f = tfid[k]
            w0 = gbt.b0.ravel()[ii].astype(np.float64)
            w1 = gbt.b1.ravel()[ii].astype(np.float64)
            world = w0[:, None] * ttw[k, 0] + w1[:, None] * ttw[k, 1] + (1 - w0 - w1)[:, None] * ttw[k, 2]
            N = Nrm[f].copy()
            Vv = _n(eye - world)
            flip = (N * Vv).sum(1) < 0
            N[flip] *= -1.0
            depth = (world - eye) @ cf
            matid = FM[f]
            shadow = shadow_factor(world, N, Ldir) if shadows_on else np.ones(len(ii))
            col = shade_block(world, N, matid, shadow, depth)
            al = alpha[matid][:, None]
            hdr.reshape(-1, 3)[ii] = (hdr.reshape(-1, 3)[ii] * (1 - al) + col * al).astype(np.float32)
        gb.z = np.minimum(gb.z, gbt.z)

    # ---- additive FX pass: rasterise nearest FX surface, shade unlit, blur, add
    usel = np.nonzero(f_unlit)[0]
    if len(usel):
        zinit_fx = gb.z.copy()
        ftc, ftw, ffid = clip_near(usel)
        gbf = _gbuffer(proj_cam(ftc), np.arange(len(ffid)), W, H, zinit=zinit_fx, cull=False)
        fmask = gbf.fid >= 0
        fidx = np.nonzero(fmask.ravel())[0]
        if len(fidx):
            fxbuf = np.zeros((H, W, 3), np.float32)
            for s0 in range(0, len(fidx), CH):
                ii = fidx[s0:s0 + CH]
                k = gbf.fid.ravel()[ii].astype(np.int64)
                f = ffid[k]
                matid = FM[f]
                col = emis[matid] * estr[matid][:, None] * alpha[matid][:, None] * fx_amb
                fxbuf.reshape(-1, 3)[ii] = np.maximum(col, 0).astype(np.float32)
            fxbuf = _gauss_blur(fxbuf, max(1.0, 0.006 * H))
            hdr += fxbuf

    # ---- particles (floating dust, embers, fireflies, confetti, bokeh)
    part = P.get("particles")
    if part and part.get("count", 0) > 0:
        n = int(part["count"])
        cols = [_lin(c) for c in part.get("colors", ["#ffffff"])]
        kind = part.get("kind", "dust")
        size = float(part.get("size", 0.005))
        strength = float(part.get("strength", 0.4))
        # positions: a loose box around the subject
        px_ = center[0] + (rng.random(n) * 2 - 1) * R * 1.25
        pz_ = center[2] + (rng.random(n) * 2 - 1) * R * 1.25
        py_ = floor_y + (0.12 + rng.random(n) * 1.95) * R * 1.1
        if kind == "confetti":
            py_ = floor_y + (0.4 + rng.random(n) * 1.9) * R * 1.15
        ppos = np.stack([px_, py_, pz_], -1)
        s = project(ppos)
        behind = s[:, 2] < dist * 0.35
        for i in range(n):
            if behind[i]:
                continue
            sx_, sy_, sz_ = s[i]
            if not (-40 < sx_ < W + 40 and -40 < sy_ < H + 40):
                continue
            scale = dist / max(sz_, 1e-3)
            col = cols[int(rng.integers(len(cols)))]
            if kind == "embers":
                r = size * H * 0.55 * scale * (0.5 + rng.random() * 0.8)
                bright = strength * (0.5 + rng.random() * 1.1)
                _splat(hdr, sx_, sy_, r, col * np.array([1.0, 0.8, 0.5]), bright)
            elif kind == "bokeh":
                r = size * H * scale * (0.45 + rng.random() * 0.9)
                bright = strength * (0.25 + rng.random() * 0.55)
                _splat(hdr, sx_, sy_ + rng.normal(0, H * 0.12), r, col, bright, hard=True)
                _splat(hdr, sx_, sy_ + rng.normal(0, H * 0.12), r * 2.6, col, bright * 0.12)
            elif kind == "confetti":
                r = size * H * scale * (0.7 + rng.random() * 0.8)
                bright = strength * (0.45 + rng.random() * 0.7)
                _splat(hdr, sx_, sy_, r, col, bright, hard=True)
            elif kind == "fireflies":
                r = size * H * scale * (0.55 + rng.random() * 0.6)
                bright = strength * (0.35 + rng.random() * 0.9)
                _splat(hdr, sx_, sy_, r, col, bright)
                _splat(hdr, sx_, sy_, r * 3.5, col, bright * 0.18)
            else:  # dust: small soft motes, never look like snow
                r = size * H * scale * 0.55 * (0.55 + rng.random() * 0.9)
                bright = strength * (0.22 + rng.random() * 0.7)
                _splat(hdr, sx_, sy_, r, col, bright)

    # ================================================================ post ====
    gr = P["grade"]
    # ---- bloom (quarter-res bright pass + wide gaussian)
    bl = P["bloom"]
    if bl.get("strength", 0) > 0:
        sl = max(1, int(round(4 * ss / 2)))
        lum = hdr.max(2, keepdims=True)
        thr = float(bl["threshold"])
        knee = np.clip((lum - thr) / np.maximum(lum, 1e-4), 0, 1)
        bright = np.minimum(hdr * knee, 24.0)
        small = _resize(bright, max(8, W // sl), max(8, H // sl))
        sig = max(1.0, float(bl["radius"]) * (W // sl))
        b1 = _gauss_blur(small, sig)
        b2 = _gauss_blur(small, sig * 2.8)
        blo = _resize((b1 * 0.62 + b2 * 0.38).astype(np.float32), W, H)
        hdr = hdr + blo * float(bl["strength"])

    # ---- depth of field (CoC from view depth)
    dof = float(P.get("dof", 0.0) or 0.0)
    if dof > 0.01:
        zf = gb.z.copy()
        zf[~np.isfinite(zf)] = dist * 1.25
        zf[zf > dist * 4] = dist * 4
        focus = dist + float(P.get("focus", 0.0) or 0.0) * R
        coc = np.clip(np.abs(zf - focus) / (R * 1.7), 0, 1) ** 1.15 * dof
        # never blur the subject centre too hard: scale by distance from the screen centre
        coc *= 0.35 + 0.65 * np.clip(np.abs(zf - focus) / (R * 1.2), 0, 1)
        blurred = _gauss_blur(hdr, 0.013 * W)
        hdr = hdr * (1 - coc[..., None]) + blurred * coc[..., None]

    # ---- exposure, tonemap, gamma
    hdr = hdr * float(gr.get("exposure", 1.0))
    hdr = np.nan_to_num(hdr, nan=0.0, posinf=40.0, neginf=0.0)
    ldr = _lin2srgb(_aces(np.clip(hdr, 0, 60))).astype(np.float32)

    # ---- chromatic aberration (radial, in sRGB space)
    ch = float(gr.get("chroma", 0.0))
    if ch > 1e-5:
        cxp, cyp = W / 2.0, H / 2.0
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dxr, dyr = xx - cxp, yy - cyp
        rs = _bilinear(ldr[..., 0], cxp + dxr / (1 + ch), cyp + dyr / (1 + ch))
        bs = _bilinear(ldr[..., 2], cxp + dxr / (1 - ch), cyp + dyr / (1 - ch))
        ldr[..., 0] = rs
        ldr[..., 2] = bs

    # ---- colour grade: contrast + saturation
    con = float(gr.get("contrast", 1.0))
    ldr = np.clip((ldr - 0.5) * con + 0.5, 0, 1)
    sat = float(gr.get("saturation", 1.0))
    if abs(sat - 1.0) > 1e-3:
        lum2 = (ldr * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
        ldr = np.clip(lum2 + (ldr - lum2) * sat, 0, 1)

    # ---- vignette
    vig = float(gr.get("vignette", 0.0))
    if vig > 0:
        dyv = (yn[:, None] - 0.5) * 2
        dxv = (xn[None, :] - 0.5) * 2
        rr = np.clip((dxv * dxv * 0.85 + dyv * dyv) * 0.62, 0, 1)[..., None]
        ldr = ldr * (1 - vig * rr ** 1.25)

    # ---- film grain
    grain = float(gr.get("grain", 0.0))
    if grain > 0:
        noise = rng.normal(0.0, 1.0, (H, W, 1)).astype(np.float32)
        lum3 = ldr.mean(2, keepdims=True)
        ldr = ldr + noise * grain * (0.55 + 0.45 * (1 - lum3)) * 0.5

    # ---- letterbox
    lb = float(gr.get("letterbox", 0.0))
    if lb > 0:
        bar = int(round(H * lb))
        ldr[:bar] = 0.0
        ldr[H - bar:] = 0.0

    ldr = (np.clip(ldr, 0, 1) * 255.0 + 0.5).astype(np.uint8)
    im = Image.fromarray(ldr, "RGB")
    if ss > 1:
        im = im.resize((int(width), int(height)), Image.LANCZOS)
    return im


def key_art(mesh, path, width=1280, height=720, preset="studio", **kw):
    """Render and save a cinematic frame (PNG or JPEG by extension). Returns the path."""
    import os
    im = render_cinematic(mesh, width, height, preset, **kw)
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    if path.lower().endswith((".jpg", ".jpeg")):
        im.save(path, quality=92)
    else:
        im.save(path, optimize=True)
    return path
