#!/usr/bin/env python3
"""Build a whole asset set from a JSON spec.

    python3 scripts/make_assets.py examples/puzzle_kit.json
    python3 scripts/make_assets.py spec.json --out build/assets

Spec keys: palette, out, scales (e.g. [1,2,3]), atlas (bool), preview (bool),
assets: list of {type, name, ...}. See references/spec-format.md.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gamekit import Palette, assets as A, export as E, pixel as P  # noqa: E402

SCALABLE = {"block", "gem_block", "icon", "coin", "glyph", "button", "round_button", "panel",
            "progress", "toggle", "sparkle", "orb", "ring", "confetti", "empty_cell", "board"}


def build_one(spec, pal, k):
    t = spec["type"]
    g = lambda key, d=None: spec.get(key, d)
    sz = lambda key="size", d=64: int(round(g(key, d) * k))
    if t == "block":
        return A.block(sz(), g("color", "red"), g("style", "glossy"), g("shape", "square"), palette=pal,
                       glow_color=g("glow"))
    if t == "gem_block":
        return A.gem_block(sz(), g("color", "blue"), palette=pal)
    if t == "empty_cell":
        return A.empty_cell(sz(), g("color", pal.ink))
    if t == "board":
        return A.board(g("cols", 8), g("rows", 8), sz("cell", 40), int(g("gap", 3) * k), palette=pal,
                       frame=g("frame", pal.ink), cell_color=g("cell_color", pal.ink))
    if t == "icon":
        return A.icon(g("shape", "star"), sz(), g("color", "yellow"), g("style", "glossy"), palette=pal)
    if t == "coin":
        return A.coin(sz(), g("color", "yellow"), palette=pal, mark=g("mark", "star"))
    if t == "glyph":
        kw = {"direction": g("direction")} if g("glyph") == "arrow" and g("direction") else {}
        if g("glyph") == "sound" and g("on") is not None:
            kw = {"on": g("on")}
        return A.glyph(g("glyph", "play"), sz(d=48), fill=g("fill", "#FFFFFF"), ink=g("ink", pal.ink), **kw)
    if t == "button":
        return A.button(sz("w", 220), sz("h", 76), g("label", ""), g("color", "primary"), palette=pal,
                        glyph_name=g("glyph"), font=g("font"))
    if t == "button_states":
        return A.button_states(sz("w", 220), sz("h", 76), g("label", ""), g("color", "primary"), palette=pal,
                               glyph_name=g("glyph"), font=g("font"))
    if t == "round_button":
        return A.round_button(sz(d=72), g("glyph", "pause"), g("color", "secondary"), palette=pal)
    if t == "panel":
        return A.panel(sz("w", 360), sz("h", 260), g("color", "panel"), g("header"), g("header_color", "secondary"),
                       palette=pal, ink=g("ink"), font=g("font"))
    if t == "progress":
        return A.progress_bar(sz("w", 260), sz("h", 30), g("value", 0.6), g("color", "primary"), palette=pal)
    if t == "toggle":
        return A.toggle(sz("w", 90), sz("h", 46), g("on", True), g("color", "primary"), palette=pal)
    if t == "background":
        return A.background(g("w", 1080), g("h", 1920), pal, g("pattern", "bokeh"), g("seed", 7),
                            intensity=g("intensity", 1.0))
    if t == "sparkle":
        return A.sparkle(sz(d=32), g("color", "#FFFFFF"))
    if t == "orb":
        return A.orb(sz(d=32), g("color", "#FFFFFF"))
    if t == "ring":
        return A.ring(sz(d=64), g("color", "#FFFFFF"))
    if t == "confetti":
        return A.confetti_piece(sz(d=16), g("color", "pink"), palette=pal)
    if t == "burst":
        return A.burst_frames(sz(d=96), g("color", "yellow"), g("frames", 8), palette=pal)
    if t == "pixel":
        return P.sprite(g("grid"), g("map"), g("scale", 8), outline=g("outline"), shade=g("shade", True))
    if t == "app_icon":
        return A.app_icon_master(g("size", 1024), pal, g("motif", "blocks"), g("color", "yellow"))
    raise ValueError("unknown asset type %r" % t)


def expand(specs):
    for s in specs:
        if "colors" in s:
            for c in s["colors"]:
                d = dict(s); d.pop("colors"); d["color"] = c
                d["name"] = s.get("name", s["type"] + "_{color}").format(color=c)
                yield d
        else:
            yield s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out")
    args = ap.parse_args()
    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    pal = Palette(spec.get("palette", "candy"), spec.get("palette_data"))
    out = args.out or spec.get("out", "out")
    scales = spec.get("scales", [1])
    top = max(scales)
    os.makedirs(out, exist_ok=True)
    manifest, atlas_imgs, previews = [], {}, []
    for s in expand(spec["assets"]):
        name, t = s["name"], s["type"]
        scalable = t in SCALABLE or t in ("burst", "button_states")
        k = top if scalable else 1
        res = build_one(s, pal, k)
        if t == "burst":
            big = os.path.join(out, name + "_sheet%s.png" % ("@%dx" % top if top > 1 else ""))
            info = E.grid_sheet(res, big)
            for sc in scales:
                if sc != top:
                    small = [E.resize(f, round(f.size[0] * sc / top)) for f in res]
                    E.grid_sheet(small, os.path.join(out, name + "_sheet%s.png" % ("@%dx" % sc if sc > 1 else "")))
            info["path"] = os.path.relpath(big, out)
            manifest.append({"name": name, "type": t, **info})
            previews.append(big)
            continue
        if t == "app_icon":
            paths = E.app_icons(res, os.path.join(out, "app_icon"))
            E.save(res, os.path.join(out, "app_icon", "master-1024.png"))
            manifest.append({"name": name, "type": t, "files": len(paths) + 1})
            previews.append(os.path.join(out, "app_icon", "master-1024.png"))
            continue
        variants = res if isinstance(res, dict) else {"": res}
        for vname, im in variants.items():
            nm = name + ("_" + vname if vname else "")
            if scalable and top > 1:
                paths = E.scale_set(im, out, nm, base_scale=top, scales=scales, pixel_art=(t == "pixel"))
            else:
                paths = [E.save(im, os.path.join(out, nm + ".png"))]
            one = paths[0]
            from PIL import Image
            sz1 = Image.open(one).size
            manifest.append({"name": nm, "type": t, "size": list(sz1), "files": [os.path.relpath(p, out) for p in paths]})
            previews.append(paths[-1])
            if spec.get("atlas") and t not in ("background",):
                atlas_imgs[nm] = Image.open(one).convert("RGBA")
    if atlas_imgs:
        E.save_atlas(atlas_imgs, out, "atlas")
    if spec.get("preview", True):
        E.contact_sheet(previews, os.path.join(out, "_preview.png"))
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"palette": pal.name, "scales": scales, "assets": manifest}, f, indent=1, ensure_ascii=False)
    print("wrote %d assets to %s" % (len(manifest), out))
    print("preview: %s" % os.path.join(out, "_preview.png"))


if __name__ == "__main__":
    main()
