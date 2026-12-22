"""Unity-ready export: one "GameKit" folder to drop into Assets/.

    from gamekit3d import unity
    unity.export_unity("out/unity", models={"crate": crate_mesh}, textures={"grass": maps},
                       sprites=[...], skyboxes={"sky_day": equirect_img})

Layout written:
    GameKit/
      gamekit_unity.json        manifest read by the editor script
      Editor/GameKitImporter.cs import settings + materials + prefabs (auto)
      Runtime/GameKitPickup.cs  spin/bob helper for pickup prefabs
      Models/<name>.obj (+ .mtl) and <name>.glb (for glTFast users)
      Textures/<set>/<set>_albedo|normal|roughness|ao|height.png
      Sprites/*.png   Skybox/*.png   README_UNITY.txt

Unity converts the right-handed Y-up OBJ to its left-handed space by itself;
models keep metres, pivot at the base, +Z facing forward.
"""
import json
import os
import shutil

from gamekit.palette import rgb_to_hex, rgba
from .export3d import write_obj, write_glb

_HERE = os.path.dirname(os.path.abspath(__file__))
UNITY_SRC = os.path.normpath(os.path.join(_HERE, "..", "..", "assets", "unity"))

PICKUPS = {"coin", "gem", "star", "heart"}
MESH_COLLIDER = {"rock", "gem", "coin", "star", "heart", "mushroom"}

README = """GameKit for Unity
=================

TR
1. Bu "GameKit" klasorunu Unity projendeki Assets/ klasorunun icine surukle.
2. Unity iceri aktarirken her seyi kendisi ayarlar: malzemeler (Built-in, URP veya HDRP'ye gore),
   prefab'lar ve carpisma kutulari GameKit/Prefabs icinde hazir olur.
3. Hazir prefab'lari sahneye surukle. Tekrar kurmak icin: Tools > GameKit > Setup Assets.
   Hepsini bir sahnede gormek icin: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material = GameKit/Materials/*_skybox.
   Dokular: GameKit/Materials/<doku>_mat malzemesini zemine ver.

EN
1. Drag this "GameKit" folder into your project's Assets/ folder.
2. On import Unity sets everything up: materials for Built-in, URP or HDRP, prefabs with colliders
   in GameKit/Prefabs, texture import settings, a skybox material.
3. Drag prefabs into the scene. Re-run any time: Tools > GameKit > Setup Assets.
   See everything in one scene: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material.

Notes: 1 unit = 1 metre, pivot at the base. Pickups (coin, gem, star, heart) get a trigger collider
and the GameKitPickup spin/bob script. Using glTFast instead? Export with glb on and use Models/glTF.
"""


def _unique_materials(models):
    """Give every material a project-wide unique, Unity-safe name; same name + same look = shared."""
    seen = {}
    out = []
    for name, mesh in models.items():
        for m in mesh.materials:
            key = (rgb_to_hex(rgba(m.color)), round(m.metallic, 2), round(m.roughness, 2), m.emissive)
            clean = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in m.name)
            base = clean if clean.startswith("gk_") else "gk_" + clean
            nm, k = base, 2
            while nm in seen and seen[nm] != key:
                nm = "%s_%d" % (base, k)
                k += 1
            if nm not in seen:
                seen[nm] = key
                out.append({"name": nm, "color": key[0], "metallic": float(m.metallic),
                            "roughness": float(m.roughness),
                            "emissive": rgb_to_hex(rgba(m.emissive)) if m.emissive else ""})
            m.name = nm
    return out


def export_unity(out_dir, models=None, textures=None, sprites=None, skyboxes=None, kinds=None,
                 pixels_per_unit=100, palette_name="", glb=False):
    """Write the GameKit folder. kinds maps model name -> prop kind (sets collider/pickup)."""
    models = models or {}
    kinds = kinds or {}
    root = os.path.join(out_dir, "GameKit")
    for sub in ("Editor", "Runtime", "Models", "Textures", "Sprites", "Skybox"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
    shutil.copy(os.path.join(UNITY_SRC, "GameKitImporter.cs"), os.path.join(root, "Editor"))
    shutil.copy(os.path.join(UNITY_SRC, "GameKitPickup.cs"), os.path.join(root, "Runtime"))
    with open(os.path.join(root, "README_UNITY.txt"), "w", encoding="utf-8") as f:
        f.write(README)

    mats = _unique_materials(models)
    man = {"palette": palette_name, "pixels_per_unit": pixels_per_unit, "materials": mats,
           "models": [], "textures": [], "sprites": [], "skyboxes": []}
    for name, mesh in models.items():
        kind = kinds.get(name, name)
        write_obj(mesh, os.path.join(root, "Models", name + ".obj"))
        if glb:
            write_glb(mesh, os.path.join(root, "Models", "glTF", name + ".glb"))
        man["models"].append({"name": name, "file": "Models/%s.obj" % name,
                              "collider": "mesh" if kind in MESH_COLLIDER else "box",
                              "trigger": kind in PICKUPS, "spin": kind in PICKUPS,
                              "materials": [m.name for m in mesh.materials]})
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
    with open(os.path.join(root, "gamekit_unity.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1)
    return root
