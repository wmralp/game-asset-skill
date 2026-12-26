"""Unity-ready export: one "GameKit" folder to drop into Assets/.

    from gamekit3d import unity
    unity.export_unity("out/unity", models={"crate": crate_mesh}, textures={"grass": maps},
                       sprites=[...], skyboxes={"sky_day": equirect_img})

Layout written:
    GameKit/
      gamekit_unity.json          manifest read by the editor script
      Editor/GameKitImporter.cs   import settings + materials + prefabs (auto)
      Runtime/GameKitPickup.cs    spin/bob helper for pickup prefabs
      Runtime/GameKitPulse.cs     emission / light pulse helper for flames and lamps
      Runtime/GameKitSun.cs       directional light that follows the time of day
      Runtime/GameKitGrassBender.cs  put on the player: grass bends where it walks
      Editor/ShaderTemplates/     GameKit/Grass shader for Built-in and URP (installed by the importer)
      Models/<name>.obj (+ .mtl)  and Models/LODs/<name>_LOD1.obj ...
      Models/glTF/<name>.glb      (only when glb=True)
      Textures/<set>/<set>_albedo|normal|roughness|ao|height.png
      Sprites/*.png   Skybox/*.png   README_UNITY.txt

Unity converts the right-handed Y-up OBJ to its left-handed space by itself;
models keep metres, pivot at the base, +Z facing forward. Materials become
lit / emissive (HDR) / transparent / additive FX materials depending on their
flags; FX materials are exported as unlit + BLEND in GLB and tagged in MTL.
"""
import json
import os
import shutil

from gamekit.palette import rgb_to_hex, rgba
from .export3d import write_obj, write_glb, GENERATOR

_HERE = os.path.dirname(os.path.abspath(__file__))
UNITY_SRC = os.path.normpath(os.path.join(_HERE, "..", "..", "assets", "unity"))
RUNTIME_SCRIPTS = ("GameKitPickup.cs", "GameKitPulse.cs", "GameKitSun.cs", "GameKitGrassBender.cs",
                   "GameKitMeshFlipbook.cs", "GameKitPlayerController.cs", "GameKitFollowCamera.cs",
                   "GameKitDemoHUD.cs")

PICKUPS = {"coin", "gem", "star", "heart"}
MESH_COLLIDER = {"rock", "gem", "coin", "star", "heart", "mushroom"}
LIGHT_TAGS = {"light", "fire"}

README = """GameKit for Unity
=================

TR
1. Bu "GameKit" klasorunu Unity projendeki Assets/ klasorunun icine surukle.
2. Unity iceri aktarirken her seyi kendisi ayarlar: malzemeler (Built-in, URP veya HDRP'ye gore;
   opak, emissive/HDR parlayan, seffaf ve additive FX malzemeleri), LOD'lu prefab'lar ve
   carpisma kutulari GameKit/Prefabs icinde hazir olur.
3. Hazir prefab'lari sahneye surukle. Tekrar kurmak icin: Tools > GameKit > Setup Assets.
   Hepsini bir sahnede gormek icin: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material = GameKit/Materials/*_skybox.
   Dokular: GameKit/Materials/<doku>_mat malzemesini zemine ver.
   Isikli prop'lar (kamp atesi, fener, mesale...) prestabinda cocuk Point Light ve
   GameKitPulse (titresim) bileseni ile gelir; FX malzemeleri (alev, hale, portal) additive cizilir.
4. Oynanabilir demo (kitte animasyonlu karakter varsa): Tools > GameKit > Create Playable Demo,
   sonra Play. WASD / ok tuslari yuru, Shift kos, Space zipla, sag fare tusu etrafa bak,
   tekerlek yakinlas, T saati 1 saat ileri al (Shift+T geri), C bulut, P gunu durdur, H yardimi gizle.
   Cimler karakterin gectigi yerde egilir, gunes 4 dakikada bir gunu tamamlar.

EN
1. Drag this "GameKit" folder into your project's Assets/ folder.
2. On import Unity sets everything up: materials for Built-in, URP or HDRP (opaque, HDR emissive,
   transparent and additive FX materials), prefabs with colliders and LODGroups in GameKit/Prefabs,
   texture import settings and skybox materials.
3. Drag prefabs into the scene. Re-run any time: Tools > GameKit > Setup Assets.
   See everything in one scene: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material.
   Light props (campfire, lamps, torches...) come with a child Point Light and a GameKitPulse
   flicker component; FX materials (flames, halos, portals) are drawn additively.
4. Playable demo (when the kit has an animated character): Tools > GameKit > Create Playable Demo,
   then press Play. WASD / arrows walk, Shift runs, Space jumps, right mouse looks around, the
   wheel zooms, T moves the clock 1 hour on (Shift+T back), C toggles clouds, P pauses the day,
   H hides the help. Grass bends where the character walks; the sun runs a 4-minute day.

Notes: 1 unit = 1 metre, pivot at the base, +Z forward. Pickups get a trigger collider and the
GameKitPickup spin/bob script. Models are vertex-deduplicated and carry LOD1/LOD2 meshes
(Models/LODs) wired into a LODGroup on the prefab. Static/environment meshes get lightmap UVs
generated at import. Using glTFast instead? Re-export with glb on and use Models/glTF.
"""


def _clean_name(name):
    clean = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in name)
    return clean if clean.startswith("gk_") else "gk_" + clean


def _unique_materials(models):
    """Give every material a project-wide unique, Unity-safe name; same name + same look = shared.

    Returns manifest records with kind: lit | emissive | glass | fx | painted | pbr | grass.
    """
    seen = {}
    out = []
    for _name, mesh in models.items():
        for m in mesh.materials:
            if getattr(m, "texture", None) == "painted":
                out.append(_painted_record(m, mesh, _name, "Models/%s_painted.png" % _name))
                continue
            if getattr(m, "texture", None) == "pbr":
                out.append(_pbr_record(m, mesh, _name, "Models/%s" % _name))
                continue
            alpha = float(getattr(m, "alpha", 1.0))
            unlit = bool(getattr(m, "unlit", False))
            dbl = bool(getattr(m, "double_sided", False))
            emis = rgb_to_hex(rgba(m.emissive)) if m.emissive else ""
            estr = round(float(getattr(m, "emissive_strength", 1.0)), 3) if m.emissive else 0.0
            col = rgb_to_hex(rgba(m.color))
            key = (col, round(float(m.metallic), 2), round(float(m.roughness), 2), emis,
                   estr if estr > 1.0001 else 1.0, round(alpha, 3), unlit, dbl)
            base = _clean_name(m.name)
            nm, k = base, 2
            while nm in seen and seen[nm] != key:
                nm = "%s_%d" % (base, k)
                k += 1
            if nm not in seen:
                seen[nm] = key
                kind = "fx" if unlit else ("glass" if alpha < 0.999 else ("emissive" if emis else "lit"))
                rec = {"name": nm, "color": col, "metallic": float(m.metallic), "roughness": float(m.roughness),
                       "emissive": emis, "emissive_strength": estr, "alpha": round(alpha, 3),
                       "unlit": unlit, "double_sided": dbl, "kind": kind}
                if base.startswith("gk_grass_blade"):
                    # interactive grass: the importer gives it the GameKit/Grass shader
                    mi = mesh.materials.index(m)
                    fv = mesh.f[mesh.fm == mi]
                    top = float(mesh.v[fv.ravel(), 1].max()) if len(fv) else 0.5
                    rec.update(kind="grass", blade_height=round(max(0.05, top), 3))
                out.append(rec)
            m.name = nm
    return out


def _painted_record(m, mesh, model_name, texture):
    """Hand-painted atlas material: one per model (and per LOD), texture beside the OBJ."""
    m.name = _clean_name(model_name + "_painted")
    return {"name": m.name, "color": "#ffffff", "metallic": 0.0, "roughness": 0.9, "emissive": "",
            "emissive_strength": 0.0, "alpha": 1.0, "unlit": False, "double_sided": bool(getattr(m, "double_sided", False)),
            "kind": "painted", "texture": texture, "paint_unlit": bool(getattr(mesh, "tex_unlit", False))}


def _pbr_record(m, mesh, model_name, stem):
    """Realistic PBR atlas material: albedo, normal and the Unity mask map beside the OBJ."""
    m.name = _clean_name(model_name + "_pbr")
    return {"name": m.name, "color": "#ffffff", "metallic": 1.0, "roughness": 1.0, "emissive": "",
            "emissive_strength": 0.0, "alpha": 1.0, "unlit": False, "double_sided": bool(getattr(m, "double_sided", False)),
            "kind": "pbr", "texture": stem + "_albedo.png", "normal_map": stem + "_normal.png",
            "mask_map": stem + "_unitymask.png"}


def _light_for(name, mesh, meta):
    """Point-light hint for light-emitting props (campfires, lamps, torches, neon...)."""
    meta = meta or {}
    tags = set(meta.get("tags", []))
    cat = meta.get("category", "")
    if not (tags & LIGHT_TAGS or cat == "fx"):
        return None
    emissive = [m for m in mesh.materials if m.emissive and not m.unlit]
    if emissive:
        best = max(emissive, key=lambda m: float(getattr(m, "emissive_strength", 1.0)))
        color = rgb_to_hex(rgba(best.emissive))
        strength = float(getattr(best, "emissive_strength", 1.5))
    else:
        color, strength = "#ffb060", 1.5
    lo, hi = mesh.bounds()
    size = float(max(hi - lo))
    fire = bool(tags & {"fire"}) or cat == "fx"
    rng = round(min(9.0, max(3.5, size * 2.6)), 2)
    return {"color": color, "intensity": round(min(3.0, max(0.9, strength * 0.55)), 2), "range": rng,
            "flicker": bool(fire or tags & {"fire"})}


def export_unity(out_dir, models=None, textures=None, sprites=None, skyboxes=None, kinds=None,
                 pixels_per_unit=100, palette_name="", glb=False, meta=None, lods=None, demo=None,
                 genre="", shading="flat", title="", animated=None, playable=None):
    """Write the GameKit folder.

    kinds   maps model name -> prop kind (classic names drive collider/pickup defaults)
    meta    optional maps model name -> catalog metadata (collider, category, spin, tags, budget)
    lods    optional maps model name -> [(ratio, Mesh), ...] already decimated (LOD1, LOD2)
    demo    optional dict: {"ground_texture": name|None, "sky": name|None}
    animated  optional maps character name -> {"clips": {clip: [Mesh, ...]}, "fps": {clip: float},
              "speed": {clip: m/s}, "height": m}: posed frame meshes (see animation_frames()), written
              as Models/Anim/<name>/<name>_<clip>_NN.obj and turned into a flipbook prefab
              <name>_Animated by the importer (plays in Unity with no extra package)
    playable  optional character name for Tools > GameKit > Create Playable Demo
    """
    models = models or {}
    kinds = kinds or {}
    meta = meta or {}
    lods = lods or {}
    root = os.path.join(out_dir, "GameKit")
    for sub in ("Editor", "Runtime", "Models", "Models/LODs", "Textures", "Sprites", "Skybox"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
    shutil.copy(os.path.join(UNITY_SRC, "GameKitImporter.cs"), os.path.join(root, "Editor"))
    for fn in RUNTIME_SCRIPTS:
        shutil.copy(os.path.join(UNITY_SRC, fn), os.path.join(root, "Runtime"))
    os.makedirs(os.path.join(root, "Editor", "ShaderTemplates"), exist_ok=True)
    for fn in sorted(os.listdir(os.path.join(UNITY_SRC, "shaders"))):
        shutil.copy(os.path.join(UNITY_SRC, "shaders", fn), os.path.join(root, "Editor", "ShaderTemplates"))
    with open(os.path.join(root, "README_UNITY.txt"), "w", encoding="utf-8") as f:
        f.write(README)

    animated = animated or {}
    pool = dict(models)
    for an, ad in animated.items():
        for cl, frames in ad["clips"].items():
            for i, fm in enumerate(frames):
                pool["__anim_%s_%s_%d" % (an, cl, i)] = fm
    mats = _unique_materials(pool)
    man = {"generator": GENERATOR, "title": title, "genre": genre, "palette": palette_name,
           "pixels_per_unit": pixels_per_unit, "materials": mats,
           "models": [], "textures": [], "sprites": [], "skyboxes": [], "demo": {}, "animated": [],
           "playable": ""}
    total_tris = 0
    lod_count = 0
    used_lods_dir = False
    for name, mesh in models.items():
        kind = kinds.get(name, name)
        mt = meta.get(name) or {}
        cat = mt.get("category", "")
        col = mt.get("collider")
        if col is None:
            col = "mesh" if kind in MESH_COLLIDER else "box"
        if col not in ("mesh", "box", "hull", "cyl", "capsule", "none"):
            col = "box"
        spin = bool(mt.get("spin", kind in PICKUPS))
        trigger = bool(spin or cat == "pickup" or kind in PICKUPS)
        write_obj(mesh, os.path.join(root, "Models", name + ".obj"), shading)
        lo, hi = mesh.bounds()
        size = [round(float(x), 3) for x in (hi - lo)]
        ent = {"name": name, "file": "Models/%s.obj" % name, "collider": col, "trigger": trigger, "spin": spin,
               "category": cat or "prop", "triangles": int(mesh.triangle_count()), "height_m": size[1],
               "materials": [m.name for m in mesh.materials], "lods": []}
        for li, item in enumerate(lods.get(name) or []):
            ratio, lm = item
            lf = "Models/LODs/%s_LOD%d.obj" % (name, li + 1)
            for lmat in lm.materials:
                if getattr(lmat, "texture", None) == "painted":       # LOD has its own smaller atlas
                    mats.append(_painted_record(lmat, lm, "%s_LOD%d" % (name, li + 1),
                                                "Models/LODs/%s_LOD%d_painted.png" % (name, li + 1)))
                elif getattr(lmat, "texture", None) == "pbr":
                    mats.append(_pbr_record(lmat, lm, "%s_LOD%d" % (name, li + 1), "Models/LODs/%s_LOD%d" % (name, li + 1)))
            write_obj(lm, os.path.join(root, lf), shading)
            ent["lods"].append({"file": lf, "ratio": ratio, "triangles": int(lm.triangle_count())})
            used_lods_dir = True
            lod_count += 1
        light = _light_for(name, mesh, mt)
        if light:
            ent["light"] = light
        if glb:
            gf = "Models/glTF/%s.glb" % name
            write_glb(mesh, os.path.join(root, gf), shading, "materials")
            ent["glb"] = gf
        man["models"].append(ent)
        total_tris += ent["triangles"]
    if not used_lods_dir:
        try:
            os.rmdir(os.path.join(root, "Models", "LODs"))
        except OSError:
            pass
    for tname, maps in (textures or {}).items():
        d = os.path.join(root, "Textures", tname)
        os.makedirs(d, exist_ok=True)
        for k, im in maps.items():
            im.save(os.path.join(d, "%s_%s.png" % (tname, k)), optimize=True)
        man["textures"].append({"name": tname, "folder": "Textures/" + tname})
    for s in sprites or []:
        fn = s["name"] + ".png"
        s["image"].save(os.path.join(root, "Sprites", fn), optimize=True)
        man["sprites"].append({"name": s["name"], "file": "Sprites/" + fn, "frame_w": s.get("frame_w", 0),
                               "frame_h": s.get("frame_h", 0), "count": s.get("count", 1)})
    for sname, img in (skyboxes or {}).items():
        fn = sname + "_equirect.png"
        img.save(os.path.join(root, "Skybox", fn), optimize=True)
        man["skyboxes"].append({"name": sname, "file": "Skybox/" + fn})
    for an, ad in animated.items():
        adir = os.path.join(root, "Models", "Anim", an)
        os.makedirs(adir, exist_ok=True)
        rec = {"name": an, "height_m": round(float(ad.get("height", 1.75)), 3), "clips": []}
        for cl, frames in ad["clips"].items():
            files = []
            for i, fm in enumerate(frames):
                fn = "%s_%s_%02d.obj" % (an, cl, i)
                write_obj(fm, os.path.join(adir, fn), "smooth")
                files.append("Models/Anim/%s/%s" % (an, fn))
            rec["clips"].append({"name": cl, "fps": round(float(ad.get("fps", {}).get(cl, 12.0)), 3),
                                 "speed": round(float(ad.get("speed", {}).get(cl, 0.0)), 3), "frames": files})
        man["animated"].append(rec)
    if playable:
        man["playable"] = playable if playable in animated else (next(iter(animated)) if animated else "")
    d = dict(demo or {})
    ground = d.get("ground_texture")
    if ground is None and textures:
        ground = next(iter(textures))
    sky = d.get("sky")
    if sky is None and man["skyboxes"]:
        sky = man["skyboxes"][0]["name"]
    man["demo"] = {"ground_texture": ground or "", "sky": sky or ""}
    man["stats"] = {"models": len(man["models"]), "triangles": total_tris, "lods": lod_count, "materials": len(mats),
                    "textures": len(man["textures"]), "skyboxes": len(man["skyboxes"])}
    with open(os.path.join(root, "gamekit_unity.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1)
    return root
