#!/usr/bin/env python3
"""Build 3D game assets from a JSON spec: low-poly models (.glb/.obj),
pre-rendered sprites, seamless PBR texture sets and skyboxes.

    python3 scripts/make_3d.py examples/world3d.json --out out/world3d

See references/3d-guide.md for every option.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
from gamekit import Palette, export as E2  # noqa: E402
from gamekit3d import props as P, export3d as X, render as R, textures as T  # noqa: E402
from gamekit3d.mesh import merge  # noqa: E402
from gamekit3d import unity as U  # noqa: E402

RESERVED = {"prop", "name", "at", "rotate", "scale", "items"}


def build_model(spec, pal):
    if spec["prop"] == "scene":
        parts = []
        for it in spec["items"]:
            parts.append(build_model(it, pal))
        return merge(*parts, name=spec.get("name", "scene"))
    fn = P.PROPS[spec["prop"]]
    kw = {k: v for k, v in spec.items() if k not in RESERVED}
    m = fn(palette=pal, **kw)
    if "scale" in spec:
        s = spec["scale"]
        m.scale(*(s if isinstance(s, list) else [s]))
    if "rotate" in spec:
        m.rotate("y", spec["rotate"])
    if "at" in spec:
        m.translate(*spec["at"])
    m.name = spec.get("name", spec["prop"])
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    pal = Palette(spec.get("palette", "candy"), spec.get("palette_data"))
    out = a.out or spec.get("out", "out/3d")
    fmts = spec.get("format", ["glb", "obj"])
    mode = spec.get("mode", "materials")
    shading = spec.get("shading", "flat")
    manifest = {"palette": pal.name, "models": [], "sprites": [], "textures": [], "skyboxes": []}
    previews, models, kinds = [], {}, {}
    tex_maps, sprite_imgs, sky_imgs = {}, [], {}

    for ms in spec.get("models", []):
        m = build_model(ms, pal)
        name = ms.get("name", ms["prop"])
        models[name] = m
        kinds[name] = ms["prop"]
        files = []
        if "glb" in fmts:
            files.append(X.write_glb(m, os.path.join(out, "models", name + ".glb"), shading, mode))
        if "obj" in fmts:
            files.append(X.write_obj(m, os.path.join(out, "models", "obj", name + ".obj"), shading))
        lo, hi = m.bounds()
        manifest["models"].append({"name": name, "triangles": m.triangle_count(), "materials": len(m.materials),
                                   "size_m": [round(float(x), 3) for x in (hi - lo)],
                                   "files": [os.path.relpath(f, out) for f in files]})
        if spec.get("preview", True):
            previews.append(R.render(m, 320))

    for ss in spec.get("sprites", []):
        m = models[ss["model"]]
        size = ss.get("size", 256)
        dirs = ss.get("directions", 1)
        kw = {"outline": ss.get("outline", "#000000"), "shadow": ss.get("shadow", True), "toon": ss.get("toon", False)}
        if ss.get("iso", False):
            frames = [R.iso_sprite(m, size, d, **kw) for d in range(dirs)]
        else:
            frames = R.turntable(m, dirs, size, yaw=ss.get("yaw", 35), pitch=ss.get("pitch", 22), **kw)
        name = ss.get("name", ss["model"] + ("_iso" if ss.get("iso") else "_sprite"))
        if dirs == 1:
            sprite_imgs.append({"name": name, "image": frames[0]})
            p = E2.save(frames[0], os.path.join(out, "sprites", name + ".png"))
            manifest["sprites"].append({"name": name, "file": os.path.relpath(p, out)})
        else:
            info = E2.grid_sheet(frames, os.path.join(out, "sprites", name + "_sheet.png"))
            sprite_imgs.append({"name": name + "_sheet", "image": Image.open(info["path"]).convert("RGBA"),
                                "frame_w": info["frame_w"], "frame_h": info["frame_h"], "count": info["count"]})
            info["path"] = os.path.relpath(info["path"], out)
            manifest["sprites"].append({"name": name, **info})

    for ts in spec.get("textures", []):
        fn = T.TEXTURES[ts["type"]]
        kw = {k: v for k, v in ts.items() if k not in ("type", "name", "size")}
        maps = fn(ts.get("size", 1024), **kw)
        name = ts.get("name", ts["type"])
        tex_maps[name] = maps
        paths = T.save_set(maps, os.path.join(out, "textures", name), name)
        T.tile_preview(maps["albedo"], 2).resize((512, 512)).save(os.path.join(out, "textures", name, "_tiled_preview.png"))
        manifest["textures"].append({"name": name, "maps": sorted(maps), "size": ts.get("size", 1024),
                                     "files": [os.path.relpath(p, out) for p in paths]})
        previews.append(maps["albedo"].convert("RGBA"))

    for ks in spec.get("skybox", []):
        kw = dict(T.SKY_PRESETS[ks.get("preset", "day")])
        kw.update({k: v for k, v in ks.items() if k not in ("preset", "name", "equirect", "cube")})
        name = ks.get("name", "sky_" + ks.get("preset", "day"))
        d = os.path.join(out, "skybox", name)
        os.makedirs(d, exist_ok=True)
        files = []
        if ks.get("equirect", 2048):
            eq = T.skybox_equirect(ks.get("equirect", 2048), **kw)
            sky_imgs[name] = eq
            eq.save(os.path.join(d, name + "_equirect.png"), optimize=True)
            files.append(name + "_equirect.png")
            previews.append(eq.resize((512, 256)).convert("RGBA"))
        if ks.get("cube"):
            for face, im in T.skybox_cube(ks["cube"], **kw).items():
                im.save(os.path.join(d, "%s_%s.png" % (name, face)), optimize=True)
                files.append("%s_%s.png" % (name, face))
        manifest["skyboxes"].append({"name": name, "files": [os.path.join("skybox", name, f) for f in files]})

    os.makedirs(out, exist_ok=True)
    if spec.get("unity"):
        uopt = spec["unity"] if isinstance(spec["unity"], dict) else {}
        root = U.export_unity(os.path.join(out, "unity"), models, tex_maps, sprite_imgs, sky_imgs, kinds,
                              pixels_per_unit=uopt.get("pixels_per_unit", 100), palette_name=pal.name,
                              glb=uopt.get("glb", True))
        manifest["unity"] = os.path.relpath(root, out)
        print("unity folder: %s (drag GameKit into Assets/)" % root)
    if previews:
        E2.contact_sheet(previews, os.path.join(out, "_preview.png"), cell=220, cols=5, labels=False)
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    print("models %d, sprites %d, textures %d, skyboxes %d -> %s" % (
        len(manifest["models"]), len(manifest["sprites"]), len(manifest["textures"]), len(manifest["skyboxes"]), out))


if __name__ == "__main__":
    main()
