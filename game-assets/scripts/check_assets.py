#!/usr/bin/env python3
"""Quality check for a folder of game assets (PNG, GLB, tileable textures).

    python3 scripts/check_assets.py out/puzzle_kit

Flags: clipped art (opaque pixels touching the edge), empty images, dark
halos (black RGB under semi-transparent edge pixels), @2x/@3x files that are
not exact multiples of @1x, non power-of-two atlases, odd sizes, very large
files; broken .glb files, heavy meshes, pivots off the ground, unit mistakes;
visible seams in textures under a textures/ folder. Exit code 1 if any ERROR.
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

FULLBLEED = re.compile(r"(^bg_|background|master|playstore|app_icon|ios|icon-\d+|atlas|_preview|board|textures|skybox)", re.I)


def check(path, root):
    msgs = []
    rel = os.path.relpath(path, root)
    im = Image.open(path)
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
    alpha = a[..., 3]
    if alpha.max() == 0:
        msgs.append(("ERROR", "image is fully transparent"))
        return rel, msgs
    name = os.path.basename(path)
    if not FULLBLEED.search(rel) and "_sheet" not in name:
        sides = {"top": alpha[0], "bottom": alpha[-1], "left": alpha[:, 0], "right": alpha[:, -1]}
        hit = [k for k, v in sides.items() if (v > 40).mean() > 0.02]
        if hit:
            msgs.append(("WARN", "art touches the %s edge (clipped outline/shadow?) - add padding" % "/".join(hit)))
    # unbled edges: fully transparent pixels next to opaque ones still hold black RGB
    op = alpha > 128
    ring = np.zeros_like(op)
    ring[1:] |= op[:-1]; ring[:-1] |= op[1:]; ring[:, 1:] |= op[:, :-1]; ring[:, :-1] |= op[:, 1:]
    ring &= alpha == 0
    tr = alpha == 0
    near_t = np.zeros_like(tr)
    near_t[1:] |= tr[:-1]; near_t[:-1] |= tr[1:]; near_t[:, 1:] |= tr[:, :-1]; near_t[:, :-1] |= tr[:, 1:]
    rim = op & near_t                      # opaque pixels on the outer edge
    if ring.sum() > 20 and rim.any() and a[..., :3][rim].max(1).mean() > 40:
        if (a[..., :3][ring].max(1) == 0).mean() > 0.9:
            msgs.append(("INFO", "transparent edge pixels are black (no colour bleed); may halo with filtering - re-save with gamekit.export.save"))
    if (w % 2 or h % 2) and "@" not in name and not FULLBLEED.search(rel):
        msgs.append(("INFO", "odd size %dx%d (halves badly for @1x/@2x)" % (w, h)))
    m = re.match(r"(.+)@(\d)x\.png$", name)
    if m:
        base = os.path.join(os.path.dirname(path), m.group(1) + ".png")
        if os.path.exists(base):
            bw, bh = Image.open(base).size
            k = int(m.group(2))
            if abs(bw * k - w) > 1 or abs(bh * k - h) > 1:
                msgs.append(("ERROR", "@%dx is %dx%d but @1x is %dx%d" % (k, w, h, bw, bh)))
    if name.startswith("atlas") and (w & (w - 1) or h & (h - 1)):
        msgs.append(("INFO", "atlas is not power-of-two (%dx%d)" % (w, h)))
    if max(w, h) > 4096:
        msgs.append(("WARN", "larger than 4096 px; many mobile GPUs cap textures there"))
    kb = os.path.getsize(path) / 1024
    if kb > 1500:
        msgs.append(("INFO", "%.0f KB file; consider pngquant/oxipng or WebP" % kb))
    return rel, msgs


def check_glb(path, root):
    msgs = []
    rel = os.path.relpath(path, root)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from gamekit3d.export3d import read_glb_summary
        s = read_glb_summary(path)
    except Exception as e:  # noqa: BLE001
        return rel, [("ERROR", "cannot parse GLB: %s" % e)]
    size = np.array(s["bounds_max"]) - np.array(s["bounds_min"])
    if s["triangles"] > 20000:
        msgs.append(("WARN", "%d triangles: heavy for a mobile prop (aim < 5k)" % s["triangles"]))
    elif s["triangles"] > 5000:
        msgs.append(("INFO", "%d triangles" % s["triangles"]))
    if size.max() > 60:
        msgs.append(("WARN", "%.0f m across: units may be centimetres instead of metres" % size.max()))
    if size.max() < 0.02:
        msgs.append(("WARN", "%.3f m across: model is tiny (units?)" % size.max()))
    if abs(s["bounds_min"][1]) > 0.05 * max(size.max(), 1e-6) and "scene" not in rel:
        msgs.append(("INFO", "lowest point at y=%.3f; props usually sit on y=0" % s["bounds_min"][1]))
    if s["primitives"] > 8:
        msgs.append(("INFO", "%d materials/primitives = %d draw calls; consider mode=palette" % (s["primitives"], s["primitives"])))
    return rel, msgs


def check_seam(path, root):
    a = np.array(Image.open(path).convert("RGB")).astype(np.float32)
    inner = (np.abs(np.diff(a, axis=1)).mean() + np.abs(np.diff(a, axis=0)).mean()) / 2
    seam = (np.abs(a[:, 0] - a[:, -1]).mean() + np.abs(a[0] - a[-1]).mean()) / 2
    if seam > inner * 2.5 + 2:
        return [("WARN", "texture edges do not match (seam %.1f vs %.1f inside): not tileable" % (seam, inner))]
    return []


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    errors = warns = n = 0
    for dp, _, files in os.walk(root):
        for f in sorted(files):
            full = os.path.join(dp, f)
            if f.lower().endswith(".glb"):
                n += 1
                rel, msgs = check_glb(full, root)
            elif f.lower().endswith(".png"):
                n += 1
                rel, msgs = check(full, root)
                if os.sep + "textures" + os.sep in full and not f.startswith("_"):
                    msgs += check_seam(full, root)
            else:
                continue
            for lvl, msg in msgs:
                print("%-5s %s: %s" % (lvl, rel, msg))
                errors += lvl == "ERROR"
                warns += lvl == "WARN"
    atlas = os.path.join(root, "atlas.json")
    if os.path.exists(atlas):
        data = json.load(open(atlas, encoding="utf-8"))
        aw, ah = data["meta"]["size"]["w"], data["meta"]["size"]["h"]
        for k, v in data["frames"].items():
            fr = v["frame"]
            if fr["x"] + fr["w"] > aw or fr["y"] + fr["h"] > ah:
                print("ERROR atlas.json: frame %s outside atlas" % k)
                errors += 1
    print("checked %d files: %d error(s), %d warning(s)" % (n, errors, warns))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
