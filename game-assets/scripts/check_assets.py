#!/usr/bin/env python3
"""Quality check for a folder of game assets (PNG, GLB, tileable textures, manifests).

    python3 scripts/check_assets.py out/world3d
    python3 scripts/check_assets.py out/cozy --quiet      # only problems

Flags: clipped art (opaque pixels touching the edge), empty images, dark
halos (black RGB under semi-transparent edge pixels), @2x/@3x files that are
not exact multiples of @1x, non power-of-two atlases, odd sizes, very large
files; broken .glb files (header, chunks, accessor ranges, index bounds,
POSITION min/max, NaN, undeclared extensions), zero-area triangles, non-unit
normals, duplicate-vertex bloat, heavy meshes, pivots off the ground, unit
mistakes; visible seams in textures under a textures/ folder; manifest.json
and gamekit_unity.json consistency: missing files, triangle totals, LOD order
(LOD1 must have fewer triangles than the base, LOD2 fewer than LOD1), triangle
budgets, models without a genre/palette, Unity material references.  Exit
code 1 if any ERROR.
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

FULLBLEED = re.compile(r"(^bg_|background|master|playstore|app_icon|ios|icon-\d+|atlas|_preview|board|textures|skybox|art|_painted|_albedo|_normal|_orm|_unitymask)", re.I)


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
        return rel, [("ERROR", "cannot parse GLB: %s" % e)], None
    size = np.array(s["bounds_max"]) - np.array(s["bounds_min"])
    tris = max(1, s["triangles"])
    skinned = bool(s.get("skins"))
    if skinned:
        # rigged characters: PC/console heroes are fine up to ~80k, mobile wants draft quality (<30k)
        if s["triangles"] > 80000:
            msgs.append(("WARN", "%d triangles: heavy even for a hero character (aim < 80k, mobile < 30k)" % s["triangles"]))
        elif s["triangles"] > 30000:
            msgs.append(("INFO", "%d triangles: character for PC/console; use quality \"draft\" for mobile" % s["triangles"]))
    elif s["triangles"] > 20000:
        msgs.append(("WARN", "%d triangles: heavy for a mobile prop (aim < 5k)" % s["triangles"]))
    elif s["triangles"] > 5000 and not skinned:
        msgs.append(("INFO", "%d triangles" % s["triangles"]))
    if s["degenerate"] > 0:
        msgs.append(("WARN", "%d zero-area triangles (%d%% of the mesh): degenerate - remove them" % (
            s["degenerate"], round(100.0 * s["degenerate"] / tris))))
    if s["normals_bad"] > 0.05 * max(1, s["vertices"]):
        msgs.append(("WARN", "%d vertices with non-unit normals: shading will look wrong" % s["normals_bad"]))
    if s["vertices"] > 6 * tris + 400:
        msgs.append(("WARN", "%d vertices for %d triangles (%.1fx): duplicate vertices, weld before export" % (
            s["vertices"], s["triangles"], s["vertices"] / tris)))
    if s.get("meshes", 1) > 1:
        msgs.append(("INFO", "%d mesh nodes in one GLB: some engines import only the first" % s["meshes"]))
    if size.max() > 60:
        msgs.append(("WARN", "%.0f m across: units may be centimetres instead of metres" % size.max()))
    if size.max() < 0.02:
        msgs.append(("WARN", "%.3f m across: model is tiny (units?)" % size.max()))
    if abs(s["bounds_min"][1]) > 0.05 * max(size.max(), 1e-6) and "scene" not in rel:
        msgs.append(("INFO", "lowest point at y=%.3f; props usually sit on y=0" % s["bounds_min"][1]))
    if s["primitives"] > 8:
        msgs.append(("INFO", "%d materials/primitives = %d draw calls; consider mode=palette" % (s["primitives"], s["primitives"])))
    return rel, msgs, s


def check_seam(path, root):
    """Wrap-around edge vs. the inside of the texture. A seam only counts when it is
    rougher than the average step AND than the biggest steps between neighbouring
    rows/columns (bricks and planks have strong but legitimate inner edges)."""
    a = np.array(Image.open(path).convert("RGB")).astype(np.float32)
    msgs = []
    for axis, label in ((0, "top/bottom"), (1, "left/right")):
        steps = np.abs(np.diff(a, axis=axis)).mean(axis=(1, 2) if axis == 0 else (0, 2))
        seam = np.abs(np.take(a, 0, axis=axis) - np.take(a, -1, axis=axis)).mean()
        limit = max(steps.mean() * 2.5 + 2, np.percentile(steps, 99) * 1.3 + 2)
        if seam > limit:
            msgs.append(("WARN", "texture %s edges do not match (seam %.1f, inside up to %.1f): not tileable" % (
                label, seam, limit)))
    return msgs


def _exists(root, rel):
    return os.path.exists(os.path.join(root, rel.replace("/", os.sep)))


def check_manifest(root, path):
    """Consistency checks for a make_3d.py manifest.json."""
    msgs = []
    rel = os.path.relpath(path, root)
    try:
        man = json.load(open(path, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return [("ERROR", "%s: cannot parse: %s" % (rel, e))]
    base = os.path.dirname(path)
    models = man.get("models", [])
    seen = set()
    total = 0
    for m in models:
        name = m.get("name", "?")
        if name in seen:
            msgs.append(("ERROR", "manifest: duplicate model name %r" % name))
        seen.add(name)
        total += int(m.get("triangles", 0))
        if not m.get("files"):
            msgs.append(("WARN", "manifest: model %r has no exported files" % name))
        for f in m.get("files", []):
            if not _exists(base, f):
                msgs.append(("ERROR", "manifest: model %r file missing: %s" % (name, f)))
        budget = m.get("budget_tris")
        if budget and m.get("triangles", 0) > budget:
            msgs.append(("WARN", "manifest: %r uses %d tris, over its '%s' budget of %d" % (
                name, m["triangles"], m.get("budget", "?"), budget)))
        prev = int(m.get("triangles", 0))
        prev_ratio = 0.0
        for i, l in enumerate(m.get("lods", []) or []):
            if not _exists(base, l.get("file", "")):
                msgs.append(("ERROR", "manifest: %r LOD%d file missing: %s" % (name, i + 1, l.get("file"))))
            t = int(l.get("triangles", 0))
            if t >= prev:
                msgs.append(("ERROR", "manifest: %r LOD%d has %d tris but the previous level has %d (LODs must get lighter)" % (
                    name, i + 1, t, prev)))
            if t < 8:
                msgs.append(("WARN", "manifest: %r LOD%d has only %d triangles - too coarse" % (name, i + 1, t)))
            r = float(l.get("ratio", 0))
            if r >= prev_ratio and i > 0:
                msgs.append(("WARN", "manifest: %r LOD ratios are not decreasing" % name))
            prev, prev_ratio = t, r
    for key in ("sprites", "textures", "skyboxes", "art"):
        for e in man.get(key, []):
            files = e.get("files") or ([e["file"]] if e.get("file") else [])
            for f in files:
                if not _exists(base, f):
                    msgs.append(("ERROR", "manifest: %s entry %r file missing: %s" % (key[:-1], e.get("name"), f)))
    st = man.get("stats", {})
    if st:
        if st.get("models") != len(models):
            msgs.append(("ERROR", "manifest: stats.models=%s but %d models listed" % (st.get("models"), len(models))))
        if st.get("triangles") != total:
            msgs.append(("ERROR", "manifest: stats.triangles=%s but models sum to %d" % (st.get("triangles"), total)))
        if st.get("lods") != sum(len(m.get("lods", []) or []) for m in models):
            msgs.append(("ERROR", "manifest: stats.lods does not match the model LOD lists"))
        if st.get("art") is not None and st.get("art") != len(man.get("art", [])):
            msgs.append(("ERROR", "manifest: stats.art does not match the art list"))
    if man.get("art") and not man.get("genre"):
        msgs.append(("INFO", "manifest: art was rendered without a 'genre' (choose one for matching light/palette defaults)"))
    if st.get("triangles_raw") and total > st["triangles_raw"]:
        msgs.append(("ERROR", "manifest: optimized triangles exceed raw triangles"))
    return msgs


def check_unity_manifest(root, path):
    """Consistency checks for gamekit_unity.json written by export_unity()."""
    msgs = []
    rel = os.path.relpath(path, root)
    try:
        man = json.load(open(path, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return [("ERROR", "%s: cannot parse: %s" % (rel, e))]
    base = os.path.dirname(path)
    mats = {m["name"] for m in man.get("materials", [])}
    if not mats and man.get("models"):
        msgs.append(("ERROR", "unity manifest: no materials listed"))
    for mat in man.get("materials", []):
        if mat.get("kind") == "painted" and not _exists(os.path.dirname(path), mat.get("texture") or "?"):
            msgs.append(("ERROR", "unity manifest: painted material %r misses its texture %s" % (mat.get("name"), mat.get("texture"))))
        if mat.get("kind") not in ("lit", "emissive", "glass", "fx", "painted", "grass", "pbr"):
            msgs.append(("ERROR", "unity manifest: material %r has unknown kind %r" % (mat.get("name"), mat.get("kind"))))
        if mat.get("kind") == "fx" and not mat.get("unlit"):
            msgs.append(("ERROR", "unity manifest: fx material %r is not unlit" % mat.get("name")))
    used = set()
    for m in man.get("models", []):
        for key in ("file",):
            if not _exists(base, m.get(key, "")):
                msgs.append(("ERROR", "unity manifest: model %r missing %s" % (m.get("name"), m.get(key))))
        prev_t = int(m.get("triangles", 0))
        for i, l in enumerate(m.get("lods", []) or []):
            if not _exists(base, l.get("file", "")):
                msgs.append(("ERROR", "unity manifest: %r LOD%d missing %s" % (m.get("name"), i + 1, l.get("file"))))
            if int(l.get("triangles", 0)) >= prev_t:
                msgs.append(("ERROR", "unity manifest: %r LOD%d (%d tris) is not lighter than level above (%d)" % (
                    m.get("name"), i + 1, l.get("triangles", 0), prev_t)))
            prev_t = int(l.get("triangles", 0))
        for mn in m.get("materials", []):
            used.add(mn)
            if mn not in mats:
                msgs.append(("ERROR", "unity manifest: model %r references unknown material %r" % (m.get("name"), mn)))
        if m.get("glb") and not _exists(base, m["glb"]):
            msgs.append(("ERROR", "unity manifest: %r glb missing %s" % (m.get("name"), m["glb"])))
        if m.get("collider") not in ("box", "mesh", "hull", "cyl", "capsule", "none"):
            msgs.append(("ERROR", "unity manifest: %r has bad collider %r" % (m.get("name"), m.get("collider"))))
    unused = mats - used
    if unused and len(unused) > 3:
        msgs.append(("INFO", "unity manifest: %d unused materials" % len(unused)))
    for t in man.get("textures", []):
        for suffix in ("albedo", "normal", "roughness"):
            f = "%s/%s_%s.png" % (t.get("folder"), t.get("name"), suffix)
            if not _exists(base, f):
                msgs.append(("WARN", "unity manifest: texture %r missing %s" % (t.get("name"), f)))
    for s in man.get("sprites", []):
        if not _exists(base, s.get("file", "")):
            msgs.append(("ERROR", "unity manifest: sprite missing %s" % s.get("file")))
    for s in man.get("skyboxes", []):
        if not _exists(base, s.get("file", "")):
            msgs.append(("ERROR", "unity manifest: skybox missing %s" % s.get("file")))
    d = man.get("demo") or {}
    if d.get("ground_texture"):
        if not os.path.exists(os.path.join(base, "Materials", d["ground_texture"] + "_mat.mat")) and not any(
                t.get("name") == d["ground_texture"] for t in man.get("textures", [])):
            msgs.append(("WARN", "unity manifest: demo ground texture %r is not among the exported textures" % d["ground_texture"]))
    if d.get("sky") and not any(s.get("name") == d["sky"] for s in man.get("skyboxes", [])):
        msgs.append(("WARN", "unity manifest: demo sky %r is not among the exported skyboxes" % d["sky"]))
    for need in ("Editor/GameKitImporter.cs", "Runtime/GameKitPickup.cs", "Runtime/GameKitPulse.cs"):
        if not _exists(base, need):
            msgs.append(("ERROR", "unity manifest: missing script %s" % need))
    st = man.get("stats", {})
    if st:
        real_tris = sum(int(m.get("triangles", 0)) for m in man.get("models", []))
        if st.get("triangles") != real_tris:
            msgs.append(("ERROR", "unity manifest: stats.triangles=%s but models sum to %d" % (st.get("triangles"), real_tris)))
        if st.get("models") != len(man.get("models", [])):
            msgs.append(("ERROR", "unity manifest: stats.models mismatch"))
    return msgs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    quiet = "--quiet" in sys.argv[1:] or "-q" in sys.argv[1:]
    root = args[0] if args else "."
    errors = warns = n = 0
    summaries = {}
    man_files, unity_files = [], []

    def report(rel, msgs):
        nonlocal errors, warns
        for lvl, msg in msgs:
            if quiet and lvl == "INFO":
                continue
            print("%-5s %s: %s" % (lvl, rel, msg))
            errors += lvl == "ERROR"
            warns += lvl == "WARN"

    for dp, _, files in os.walk(root):
        for f in sorted(files):
            full = os.path.join(dp, f)
            low = f.lower()
            if low.endswith(".glb"):
                n += 1
                rel, msgs, summary = check_glb(full, root)
                if summary:
                    summaries[rel] = summary
                report(rel, msgs)
            elif low.endswith(".png"):
                n += 1
                rel, msgs = check(full, root)
                if os.sep + "textures" + os.sep in full and not f.startswith("_"):
                    msgs += check_seam(full, root)
                report(rel, msgs)
            elif f == "manifest.json":
                man_files.append(full)
            elif f == "gamekit_unity.json":
                unity_files.append(full)
    for mf in man_files:
        report(os.path.relpath(mf, root), check_manifest(os.path.dirname(mf), mf))
    for uf in unity_files:
        report(os.path.relpath(uf, root), check_unity_manifest(os.path.dirname(uf), uf))
    atlas = os.path.join(root, "atlas.json")
    if os.path.exists(atlas):
        data = json.load(open(atlas, encoding="utf-8"))
        aw, ah = data["meta"]["size"]["w"], data["meta"]["size"]["h"]
        for k, v in data["frames"].items():
            fr = v["frame"]
            if fr["x"] + fr["w"] > aw or fr["y"] + fr["h"] > ah:
                print("ERROR atlas.json: frame %s outside atlas" % k)
                errors += 1
    if summaries and not quiet:
        tot_t = sum(s["triangles"] for s in summaries.values())
        tot_v = sum(s["vertices"] for s in summaries.values())
        tot_d = sum(s["degenerate"] for s in summaries.values())
        ext = sorted({e for s in summaries.values() for e in s["extensions"]})
        print("glb: %d files, %d triangles, %d vertices, %d degenerate, extensions: %s" % (
            len(summaries), tot_t, tot_v, tot_d, ", ".join(ext) or "none"))
    print("checked %d files: %d error(s), %d warning(s)" % (n, errors, warns))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
