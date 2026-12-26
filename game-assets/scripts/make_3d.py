#!/usr/bin/env python3
"""Build 3D game assets from a JSON spec.

Outputs: optimized low-poly models (.glb / .obj + .mtl, with LODs), pre-rendered
sprites, seamless PBR texture sets, procedural skyboxes, cinematic key art
(art/<name>.png) and an optional Unity-ready "GameKit" folder.

    python3 scripts/make_3d.py examples/world3d.json --out out/world3d
    python3 scripts/make_3d.py --list            # every prop, grouped by genre
    python3 scripts/make_3d.py --list cozy       # props of one genre
    python3 scripts/make_3d.py --presets         # cinematic light presets
    python3 scripts/make_3d.py spec.json --only cottage,well --no-art
    python3 scripts/make_3d.py spec.json --style painted   # hand-painted stylized look
    python3 scripts/make_3d.py spec.json --style realistic # realistic PBR textures (albedo, normal, ORM)

See references/spec-format.md, references/cinematic.md and references/unity-guide.md.
"""
import argparse
import difflib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
from gamekit import Palette, export as E2  # noqa: E402
from gamekit3d import catalog as CAT, export3d as X, render as R, textures as T, cinematic as C  # noqa: E402
from gamekit3d import unity as U  # noqa: E402
from gamekit3d import painted as PT  # noqa: E402
from gamekit3d import realistic as RL  # noqa: E402
from gamekit3d import characters as CH  # noqa: E402
from gamekit3d.mesh import merge  # noqa: E402

GENERATOR = "gamekit3d 2.1"
RESERVED = {"prop", "name", "at", "rotate", "scale", "items", "lod", "preview", "style", "atlas", "wonky", "seed_paint"}
REAL_KEYS = {"atlas", "wear", "dirt", "normal_strength", "ao_strength"}
PAINT_KEYS = {"atlas", "bands", "edge_scale", "unlit", "wonky", "saturation", "ground_dark"}
ART_KEYS = {"name", "model", "prop", "items", "preset", "width", "height", "clip", "atlas", "pose", "pose_t"}
CHAR_KEYS = {"archetype", "body", "build", "style", "height", "skin", "hair", "hair_color", "beard", "eye_color",
             "colors", "helmet", "cape", "hood", "held", "quality", "seed", "anims"}


def _prop_fn(name, where=""):
    try:
        return CAT.PROPS[name]
    except KeyError:
        near = difflib.get_close_matches(str(name), list(CAT.PROPS), n=5, cutoff=0.45)
        msg = "unknown prop %r%s" % (name, (" in " + where) if where else "")
        if near:
            msg += " - did you mean: " + ", ".join(near) + "?"
        raise SystemExit(msg + "\nRun 'python scripts/make_3d.py --list' to see all %d props." % len(CAT.PROPS))


def _apply_rot(m, rot):
    if isinstance(rot, (list, tuple)) and len(rot) == 2 and isinstance(rot[0], str):
        m.rotate(rot[0], rot[1])
    elif isinstance(rot, (list, tuple)) and rot and isinstance(rot[0], (list, tuple)):
        for axis, deg in rot:
            m.rotate(axis, deg)
    elif rot is not None:
        m.rotate("y", rot)


def build_model(spec, pal, where=""):
    """Build one model (or a scene of items) from a spec dict."""
    if spec["prop"] == "scene":
        parts = [build_model(it, pal, where) for it in spec.get("items", [])]
        m = merge(*parts, name=spec.get("name", "scene"))
    else:
        fn = _prop_fn(spec["prop"], where or "spec")
        kw = {k: v for k, v in spec.items() if k not in RESERVED}
        m = fn(palette=pal, **kw)
    if "scale" in spec:
        s = spec["scale"]
        m.scale(*(s if isinstance(s, list) else [s]))
    if "rotate" in spec:
        _apply_rot(m, spec["rotate"])
    if "at" in spec:
        m.translate(*spec["at"])
    m.name = spec.get("name", spec.get("prop", "scene"))
    return m


PICKUP_CATEGORIES = {"pickup", "collectible", "powerup", "power-up"}


def _atlas_for(m, ms, opt):
    """Painted atlas size: explicit, or from the triangle count (texel density stays even)."""
    if ms.get("atlas") or opt.get("atlas"):
        return int(ms.get("atlas") or opt.get("atlas"))
    n = int(m.triangle_count())
    return 512 if n <= 900 else 1024 if n <= 4000 else 2048


def _wonk(m, ms, meta, opt, index):
    """Hand-made irregularity before painting; pickups stay crisp and symmetric."""
    pickup = bool(meta.get("spin")) or meta.get("category", "") in PICKUP_CATEGORIES
    wk = ms.get("wonky", 0 if pickup else opt.get("wonky", 0.012))
    if not wk:
        return m
    m = m.copy()
    PT.wonky(m, float(wk), seed=index + 3)
    return m


def _paint(m, ms, meta, opt, index, name):
    """Hand-painted bake of one model (see gamekit3d/painted.py and references/hand-painted.md)."""
    return PT.bake(m, atlas=_atlas_for(m, ms, opt), unlit=bool(opt.get("unlit", True)), bands=int(opt.get("bands", 3)),
                   edge_scale=float(opt.get("edge_scale", 1.0)), saturation=float(opt.get("saturation", 1.0)),
                   ground_dark=float(opt.get("ground_dark", 0.35)), seed=int(ms.get("seed_paint", 7)),
                   name=name + "_painted")


def _real_atlas(m, ms, opt):
    if ms.get("atlas") or opt.get("atlas"):
        return int(ms.get("atlas") or opt.get("atlas"))
    n = int(m.triangle_count())
    return 512 if n <= 300 else 1024 if n <= 2500 else 2048


def _realistic(m, ms, opt, name, atlas=None):
    """Realistic PBR bake of one model (see gamekit3d/realistic.py and references/realistic.md)."""
    return RL.bake(m, atlas=int(atlas or _real_atlas(m, ms, opt)), wear=float(ms.get("wear", opt.get("wear", 1.0))),
                   dirt=float(ms.get("dirt", opt.get("dirt", 1.0))),
                   normal_strength=float(opt.get("normal_strength", 3.0)),
                   ao_strength=float(opt.get("ao_strength", 1.0)), seed=int(ms.get("seed_paint", 7)), name=name + "_pbr",
                   genre=opt.get("_genre"))


def _print_list(genre=None, pal_name=None):
    genres = [genre] if genre else list(CAT.GENRES)
    for g in genres:
        if g not in CAT.GENRES:
            raise SystemExit("unknown genre %r - choose from %s" % (g, ", ".join(CAT.GENRES)))
        info = CAT.GENRES[g]
        rows = [v for v in CAT.CATALOG.values() if v["genre"] == g]
        print("\n== %s - %s (%d props) ==" % (g, info["title"], len(rows)))
        print("   palette '%s'  cinematic preset '%s'  skybox '%s'" % (info["palette"], info["preset"], info["sky"]))
        for v in rows:
            print("   %-18s %-10s %-7s %s" % (v["name"], v["category"], v["budget"], v["desc"]))
    print("\n%d props in %d genres. Use them in a spec: {\"prop\": \"cottage\", \"at\": [0, 0, 0]}" % (
        len(CAT.CATALOG), len(CAT.GENRES)))


def _print_presets():
    print("Cinematic presets (use as \"preset\" in art entries):")
    for g, info in CAT.GENRES.items():
        print("   %-9s %s" % (g, info["preset"]))
    print("\nAll presets: " + ", ".join(C.presets()))
    print("Aliases: " + ", ".join("%s->%s" % kv for kv in sorted(C.ALIASES.items())))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="JSON spec file")
    ap.add_argument("--out", help="output folder (default: spec 'out' or out/3d)")
    ap.add_argument("--list", nargs="?", const="", default=None, metavar="GENRE", help="list props (optionally for one genre) and exit")
    ap.add_argument("--presets", action="store_true", help="list cinematic presets and exit")
    ap.add_argument("--only", help="comma separated model names: build only these (plus art for them)")
    ap.add_argument("--no-art", action="store_true", help="skip cinematic key art")
    ap.add_argument("--no-preview", action="store_true", help="skip contact sheet previews (faster)")
    ap.add_argument("--no-unity", action="store_true", help="skip the Unity GameKit folder even if the spec asks for it")
    ap.add_argument("--style", choices=["flat", "painted", "realistic"],
                    help="override the spec style: flat low-poly, hand-painted or realistic PBR")
    ap.add_argument("--quality", choices=sorted(C.QUALITY), help="image and character quality: draft (fast) .. ultra (best, slow)")
    a = ap.parse_args()
    if a.presets:
        _print_presets()
        return
    if a.list is not None:
        _print_list(a.list or None)
        return
    if not a.spec:
        ap.error("a spec file is required (or use --list / --presets)")

    t_start = time.time()
    spec = json.load(open(a.spec, encoding="utf-8"))
    genre = spec.get("genre", "")
    if genre and genre not in CAT.GENRES:
        raise SystemExit("unknown genre %r - choose from %s" % (genre, ", ".join(CAT.GENRES)))
    gdef = CAT.genre_defaults(genre) if genre else {}
    pal = Palette(spec.get("palette") or gdef.get("palette") or "candy", spec.get("palette_data"))
    out = a.out or spec.get("out", "out/3d")
    fmts = spec.get("format", ["glb", "obj"])
    mode = spec.get("mode", "materials")
    shading = spec.get("shading", "flat")
    optimize = spec.get("optimize", True)
    want_preview = spec.get("preview", True) and not a.no_preview
    want_art = (not a.no_art) and bool(spec.get("art"))
    want_lods = bool(spec.get("lod", False))
    gquality = a.quality or spec.get("quality") or "standard"
    if gquality not in C.QUALITY:
        raise SystemExit("unknown quality %r - choose from %s" % (gquality, ", ".join(C.QUALITY)))
    only = set(x.strip() for x in a.only.split(",") if x.strip()) if a.only else None
    gstyle = a.style or spec.get("style") or gdef.get("style") or "flat"
    paint_opt = spec.get("painted", {})
    real_opt = dict(spec.get("realistic", {}))
    bad_r = set(real_opt) - REAL_KEYS - {"_genre"}
    if bad_r:
        raise SystemExit("unknown \"realistic\" option(s) %s - choose from %s" % (", ".join(sorted(bad_r)), ", ".join(sorted(REAL_KEYS))))
    real_opt["_genre"] = spec.get("genre", "")
    if gstyle not in ("flat", "painted", "realistic"):
        raise SystemExit("unknown style %r - choose from flat, painted, realistic" % gstyle)
    bad = set(paint_opt) - PAINT_KEYS
    if bad:
        raise SystemExit("unknown \"painted\" option(s) %s - choose from %s" % (", ".join(sorted(bad)), ", ".join(sorted(PAINT_KEYS))))
    manifest = {"generator": GENERATOR, "title": spec.get("title", ""), "genre": genre, "palette": pal.name,
                "style": a.style or spec.get("style") or gdef.get("style") or "flat",
                "quality": gquality, "models": [], "characters": [], "sprites": [], "textures": [], "skyboxes": [], "art": []}
    previews, models, kinds, metas, lods_out, model_files = [], {}, {}, {}, {}, {}
    tex_maps, sprite_imgs, sky_imgs = {}, [], {}
    char_kw = {}

    # ------------------------------------------------------------- models --
    for ms in spec.get("models", []):
        name = ms.get("name", ms["prop"])
        if only and name not in only:
            continue
        raw = build_model(ms, pal, "model %r" % name)
        raw_tris = int(raw.triangle_count())
        m = X.clean_mesh(raw) if optimize else raw
        m.name = name
        prop = ms["prop"]
        kinds[name] = prop
        meta = CAT.meta(prop) if prop in CAT.CATALOG else {"collider": "none", "category": "scene", "spin": False, "tags": []}
        metas[name] = meta
        style = ms.get("style", gstyle)
        unbaked = m
        if style == "painted":
            unbaked = _wonk(m, ms, meta, paint_opt, len(models))
            m = _paint(unbaked, ms, meta, paint_opt, len(models), name)
        elif style == "realistic":
            m = _realistic(m, ms, real_opt, name)
        models[name] = m
        files = []
        if "glb" in fmts:
            f = X.write_glb(m, os.path.join(out, "models", name + ".glb"), shading, mode)
            files.append(f)
            model_files.setdefault(name, []).append(f)
        if "obj" in fmts:
            f = X.write_obj(m, os.path.join(out, "models", "obj", name + ".obj"), shading)
            files.append(f)
            model_files.setdefault(name, []).append(f)
        lods_here = []
        if ms.get("lod", want_lods):
            lm_list = X.make_lods(unbaked)
            if style == "painted":         # every LOD gets its own (smaller) painted atlas
                lm_list = [(r, _paint(lm, dict(ms, atlas=max(128, _atlas_for(lm, ms, paint_opt) // 2)),
                                      meta, paint_opt, len(models), name)) for r, lm in lm_list]
            elif style == "realistic":     # ... and its own half-size PBR maps
                lm_list = [(r, _realistic(lm, ms, real_opt, name, atlas=max(256, _real_atlas(lm, ms, real_opt) // 2)))
                           for r, lm in lm_list]
            if lm_list:
                lods_out[name] = lm_list
            for li, (ratio, lm) in enumerate(lm_list):
                lf = os.path.join(out, "models", "lod", "%s_LOD%d.obj" % (name, li + 1))
                X.write_obj(lm, lf, shading)
                files.append(lf)
                lods_here.append({"file": os.path.relpath(lf, out), "ratio": ratio, "triangles": int(lm.triangle_count())})
        lo, hi = m.bounds()
        manifest["models"].append({
            "name": name, "prop": prop, "genre": meta.get("genre", ""), "category": meta.get("category", ""),
            "style": ("realistic" if getattr(m, "tex_maps", None) else "painted") if X.has_texture(m) else "flat",
            "triangles": int(m.triangle_count()), "triangles_raw": raw_tris, "materials": len(m.materials),
            "budget": meta.get("budget", ""), "budget_tris": meta.get("budget_tris"), "collider": meta.get("collider"), "spin": bool(meta.get("spin", False)),
            "size_m": [round(float(x), 3) for x in (hi - lo)], "bounds_min": [round(float(x), 3) for x in lo],
            "bounds_max": [round(float(x), 3) for x in hi], "lods": lods_here,
            "files": [os.path.relpath(f, out) for f in files]})
        if want_preview and ms.get("preview", True):
            previews.append(R.render(m, 320, outline=None if X.has_texture(m) else "#000000"))
        print("  model %-18s %5d tris  %3d mats  %s" % (name, m.triangle_count(), len(m.materials),
                                                        " ".join("LOD%d=%d" % (i + 1, l["triangles"]) for i, l in enumerate(lods_here))))

    # ---------------------------------------------------------- characters --
    for cs in spec.get("characters", []):
        name = cs.get("name", cs.get("archetype", "character"))
        if only and name not in only:
            continue
        bad = set(cs) - CHAR_KEYS - {"name", "sheet", "preview"}
        if bad:
            raise SystemExit("unknown character option(s) %s for %r - choose from %s" % (
                ", ".join(sorted(bad)), name, ", ".join(sorted(CHAR_KEYS | {"name", "sheet", "preview"}))))
        kw = {k: v for k, v in cs.items() if k in CHAR_KEYS}
        kw.setdefault("quality", gquality if gquality != "ultra" else "high")
        if "anims" in kw:
            kw["anims"] = tuple(kw["anims"])
        t0 = time.time()
        m = CH.character(palette=pal, name=name, **kw)
        char_kw[name] = kw
        models[name] = m
        kinds[name] = "character"
        metas[name] = {"collider": "cyl", "category": "character", "spin": False, "tags": ["character", cs.get("archetype", "")]}
        files = []
        if "glb" in fmts:
            f = X.write_glb(m, os.path.join(out, "characters", name + ".glb"), "smooth", mode)
            files.append(f)
        if "obj" in fmts:
            f = X.write_obj(m, os.path.join(out, "characters", "obj", name + ".obj"), "smooth")
            files.append(f)
        sheet = cs.get("sheet")
        if sheet:
            sh = sheet if isinstance(sheet, dict) else {}
            clip_name = sh.get("anim", "walk")
            fr = CH.walk_sheet(m, clip_name, int(sh.get("frames", 8)), int(sh.get("directions", 1)), int(sh.get("size", 128)),
                               outline=sh.get("outline"))
            cols = max(len(r) for r in fr)
            size = int(sh.get("size", 128))
            img = Image.new("RGBA", (cols * size, len(fr) * size), (0, 0, 0, 0))
            for ri, row in enumerate(fr):
                for ci, im in enumerate(row):
                    img.alpha_composite(im, (ci * size, ri * size))
            f = os.path.join(out, "characters", "%s_%s_sheet.png" % (name, clip_name))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            img.save(f, optimize=True)
            files.append(f)
        lo, hi = m.bounds()
        manifest["characters"].append({
            "name": name, "archetype": cs.get("archetype", "adventurer"), "style": kw.get("style", "realistic"),
            "quality": kw["quality"], "triangles": int(m.triangle_count()), "materials": len(m.materials),
            "bones": len(m.skin["bones"]) if getattr(m, "skin", None) else 0,
            "animations": sorted((getattr(m, "anims", None) or {}).keys()),
            "height_m": round(float(hi[1] - lo[1]), 3), "files": [os.path.relpath(f, out) for f in files]})
        if want_preview and cs.get("preview", True):
            previews.append(R.render(CH.pose(m, "idle", 0.0) if "idle" in (m.anims or {}) else m, 320, outline=None))
        print("  char    %-18s %5d tris  %3d mats  %d bones  %.1fs" % (
            name, m.triangle_count(), len(m.materials), len(m.skin["bones"]) if getattr(m, "skin", None) else 0, time.time() - t0))

    # ------------------------------------------------------------- sprites --
    for ss in spec.get("sprites", []):
        if only and ss["model"] not in only:
            continue                      # --only left this model out
        if ss["model"] not in models:
            raise SystemExit("sprite entry references unknown model %r" % ss["model"])
        m = models[ss["model"]]
        size = ss.get("size", 256)
        dirs = ss.get("directions", 1)
        kw = {"outline": ss.get("outline", None if X.has_texture(m) else "#000000"), "shadow": ss.get("shadow", True),
              "toon": ss.get("toon", False)}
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

    # ------------------------------------------------------------ textures --
    for ts in spec.get("textures", []):
        if ts["type"] not in T.TEXTURES:
            raise SystemExit("unknown texture type %r - choose from %s" % (ts["type"], ", ".join(sorted(T.TEXTURES))))
        fn = T.TEXTURES[ts["type"]]
        kw = {k: v for k, v in ts.items() if k not in ("type", "name", "size", "style")}
        maps = fn(ts.get("size", 1024), **kw)
        if ts.get("style", gstyle) == "painted":
            maps = PT.paint_texture(maps, bands=paint_opt.get("bands", 3))
        name = ts.get("name", ts["type"])
        tex_maps[name] = maps
        paths = T.save_set(maps, os.path.join(out, "textures", name), name)
        T.tile_preview(maps["albedo"], 2).resize((512, 512)).save(os.path.join(out, "textures", name, "_tiled_preview.png"))
        manifest["textures"].append({"name": name, "type": ts["type"], "style": ts.get("style", gstyle),
                                     "maps": sorted(maps), "size": ts.get("size", 1024),
                                     "files": [os.path.relpath(p, out) for p in paths]})
        if want_preview:
            previews.append(maps["albedo"].convert("RGBA"))
        print("  texture %-16s %s" % (name, ",".join(sorted(maps))))

    # ------------------------------------------------------------ skyboxes --
    for ks in spec.get("skybox", []):
        preset = ks.get("preset", "day")
        if preset not in T.SKY_PRESETS:
            raise SystemExit("unknown skybox preset %r - choose from %s" % (preset, ", ".join(T.SKY_PRESETS)))
        kw = dict(T.SKY_PRESETS[preset])
        kw.update({k: v for k, v in ks.items() if k not in ("preset", "name", "equirect", "cube")})
        name = ks.get("name", "sky_" + preset)
        d = os.path.join(out, "skybox", name)
        os.makedirs(d, exist_ok=True)
        files = []
        if ks.get("equirect", 2048):
            eq = T.skybox_equirect(ks.get("equirect", 2048), **kw)
            sky_imgs[name] = eq
            eq.save(os.path.join(d, name + "_equirect.png"), optimize=True)
            files.append(name + "_equirect.png")
            if want_preview:
                previews.append(eq.resize((512, 256)).convert("RGBA"))
        if ks.get("cube"):
            for face, im in T.skybox_cube(ks["cube"], **kw).items():
                im.save(os.path.join(d, "%s_%s.png" % (name, face)), optimize=True)
                files.append("%s_%s.png" % (name, face))
        manifest["skyboxes"].append({"name": name, "preset": preset, "files": [os.path.join("skybox", name, f) for f in files]})
        print("  skybox  %-16s %s" % (name, ",".join(files)))

    # ------------------------------------------------------- cinematic art --
    if want_art:
        default_preset = spec.get("art_preset") or gdef.get("preset") or "studio"
        art_dir = os.path.join(out, "art")
        for ae in spec["art"]:
            if not isinstance(ae, dict):
                raise SystemExit("art entries must be objects: {\"model\": \"cottage\", \"preset\": \"golden_hour\"}")
            preset = ae.get("preset", default_preset)
            if "items" in ae:
                scene_spec = {"prop": "scene", "items": ae["items"], "name": ae.get("name", "scene")}
                for k in ("at", "rotate", "scale"):
                    if k in ae:
                        scene_spec[k] = ae[k]
                m = build_model(scene_spec, pal, "art scene")
                ref = ae.get("name", "scene")
            elif "model" in ae:
                key = ae["model"]
                ref = key
                if key in models:
                    m = models[key]
                elif key in CAT.PROPS:
                    ms = {k: v for k, v in ae.items() if k in ("scale", "rotate", "at")}
                    ms["prop"] = key
                    m = X.clean_mesh(build_model(ms, pal, "art"))
                else:
                    raise SystemExit("art entry references unknown model %r (add it to \"models\" or use a prop name)" % key)
            elif "prop" in ae:
                ref = ae["prop"]
                ms = {k: v for k, v in ae.items() if k in ("scale", "rotate", "at")}
                ms["prop"] = ae["prop"]
                m = X.clean_mesh(build_model(ms, pal, "art"))
            else:
                raise SystemExit("art entry needs \"model\", \"prop\" or \"items\": %r" % (ae,))
            if getattr(m, "skin", None) and "idle" in (getattr(m, "anims", None) or {}):
                m = CH.pose(m, ae.get("pose", "idle"), float(ae.get("pose_t", 0.0)))   # relaxed stance, not the A-pose
            if gstyle == "painted" and not X.has_texture(m) and not getattr(m, "skin", None):
                m = X.clean_mesh(m)
                m = _paint(_wonk(m, {}, {}, paint_opt, 1), {"atlas": ae.get("atlas", 2048)}, {}, paint_opt, 1, ref)
            elif gstyle == "realistic" and not X.has_texture(m) and not getattr(m, "skin", None):
                m = _realistic(X.clean_mesh(m), {"atlas": ae.get("atlas", 2048)}, real_opt, ref)
            width, height = int(ae.get("width", 1280)), int(ae.get("height", 720))
            name = str(ae.get("name") or (ref + "_" + preset)).replace(" ", "_")
            if name.lower().endswith(".png"):
                name = name[:-4]
            overrides = {k: v for k, v in ae.items() if k not in ART_KEYS}
            overrides.setdefault("quality", gquality)
            t0 = time.time()
            if ae.get("clip"):
                cl = ae["clip"] if isinstance(ae["clip"], dict) else {"move": str(ae["clip"])}
                cw, chh = int(cl.get("width", min(width, 640))), int(cl.get("height", min(height, 360)))
                ext = ".gif" if str(cl.get("format", "webp")).lower() == "gif" else ".webp"
                ckw = dict(overrides)
                ckw["quality"] = cl.get("quality", "draft" if gquality == "draft" else "standard")
                for k in ("start", "end"):
                    if k in cl:
                        ckw[k] = cl[k]
                cpath = C.clip(m, os.path.join(art_dir, name + ext), cw, chh, preset, move=cl.get("move", "orbit"),
                               frames=int(cl.get("frames", 36)), fps=int(cl.get("fps", 18)),
                               degrees=float(cl.get("degrees", 360)), **ckw)
                manifest["art"].append({"name": name, "file": os.path.relpath(cpath, out), "model": ref, "preset": preset,
                                        "width": cw, "height": chh, "clip": cl.get("move", "orbit")})
                print("  clip    %-28s move=%-10s %dx%d  %.1fs" % (name, cl.get("move", "orbit"), cw, chh, time.time() - t0))
                continue
            path = C.key_art(m, os.path.join(art_dir, name + ".png"), width, height, preset, **overrides)
            manifest["art"].append({"name": name, "file": os.path.relpath(path, out), "model": ref, "preset": preset,
                                    "width": width, "height": height, "quality": overrides["quality"]})
            if want_preview:
                th = Image.open(path).convert("RGBA")
                th.thumbnail((480, 320), Image.LANCZOS)
                previews.append(th)
            print("  art     %-28s preset=%-12s %dx%d  %.1fs" % (name, preset, width, height, time.time() - t0))

    # --------------------------------------------------------------- unity --
    if spec.get("unity") and not a.no_unity:
        uopt = spec["unity"] if isinstance(spec["unity"], dict) else {}
        demo = {"ground_texture": uopt.get("ground_texture"), "sky": uopt.get("sky")}
        # animated flipbook characters: "animated": true (all) or a list of names; "playable" adds its one
        anim_names = uopt.get("animated", False)
        if anim_names is True:
            anim_names = list(char_kw)
        elif not anim_names:
            anim_names = []
        playable = uopt.get("playable")
        if playable is True:
            playable = anim_names[0] if anim_names else None
        if playable and playable not in anim_names and playable in char_kw:
            anim_names = list(anim_names) + [playable]
        animated = {}
        for an in anim_names:
            if an not in char_kw:
                raise SystemExit("unity \"animated\"/\"playable\" names unknown character %r" % an)
            t0 = time.time()
            ckw = dict(char_kw[an], quality="draft")
            game_m = CH.character(palette=pal, name=an, cell=float(uopt.get("anim_cell", 0.036)), **ckw)
            animated[an] = CH.animation_frames(game_m)
            nfr = sum(len(v) for v in animated[an]["clips"].values())
            print("  anim    %-18s %5d tris x %d frames  %.1fs" % (an, game_m.triangle_count(), nfr, time.time() - t0))
        root = U.export_unity(os.path.join(out, "unity"), models, tex_maps, sprite_imgs, sky_imgs, kinds,
                              pixels_per_unit=uopt.get("pixels_per_unit", 100), palette_name=pal.name,
                              glb=uopt.get("glb", False), meta=metas, lods=lods_out, demo=demo,
                              genre=genre, shading=shading, title=spec.get("title", ""),
                              animated=animated, playable=playable)
        manifest["unity"] = os.path.relpath(root, out)
        print("unity folder: %s (drag GameKit into Assets/)" % root)

    # ------------------------------------------------------------- outputs --
    os.makedirs(out, exist_ok=True)
    if previews:
        E2.contact_sheet(previews, os.path.join(out, "_preview.png"), cell=220, cols=5, labels=False)
    manifest["stats"] = {"models": len(manifest["models"]), "characters": len(manifest["characters"]), "triangles": sum(m["triangles"] for m in manifest["models"]),
                         "triangles_raw": sum(m["triangles_raw"] for m in manifest["models"]),
                         "lods": sum(len(m["lods"]) for m in manifest["models"]), "art": len(manifest["art"]),
                         "sprites": len(manifest["sprites"]), "textures": len(manifest["textures"]),
                         "skyboxes": len(manifest["skyboxes"]), "seconds": round(time.time() - t_start, 1)}
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    print("models %d (%d tris), characters %d, art %d, sprites %d, textures %d, skyboxes %d -> %s  [%.1fs]" % (
        len(manifest["models"]), manifest["stats"]["triangles"], len(manifest["characters"]), len(manifest["art"]), len(manifest["sprites"]),
        len(manifest["textures"]), len(manifest["skyboxes"]), out, time.time() - t_start))


if __name__ == "__main__":
    main()
