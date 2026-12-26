#!/usr/bin/env python3
"""Quick self-test of the skill (about a minute, Pillow + numpy only).

    python3 tests/smoke_test.py            # from the game-assets folder
    python3 tests/smoke_test.py --keep     # keep the output folder to look at

Builds a small 2D set and a small 3D set (flat, hand-painted and realistic PBR models with LODs,
grass, a draft character with a walk sheet, a painted texture, a skybox, a sprite,
key art with a time-of-day sun and effects, a short clip and the Unity folder),
then runs check_assets.py and validates every GLB. Exit code 1 on any failure.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SCRIPTS = os.path.join(SKILL, "scripts")
sys.path.insert(0, SCRIPTS)

SPEC_3D = {
    "title": "Smoke test", "genre": "cozy", "lod": True,
    "unity": {"pixels_per_unit": 100, "ground_texture": "cobblestone", "sky": "sky_day", "playable": "hero"},
    "models": [
        {"prop": "crate"},
        {"prop": "coin"},
        {"prop": "campfire", "style": "painted"},
        {"prop": "barrel", "style": "painted"},
        {"prop": "cottage", "style": "painted"},
        {"prop": "grass_patch", "size": 1.0},
        {"prop": "bench", "style": "realistic", "atlas": 256, "lod": False},
    ],
    "characters": [{"name": "hero", "archetype": "adventurer", "quality": "draft",
                    "sheet": {"anim": "walk", "frames": 4, "size": 64}}],
    "sprites": [{"model": "barrel", "iso": True, "size": 128}],
    "textures": [{"type": "cobblestone", "size": 256, "style": "painted"}],
    "skybox": [{"preset": "day", "name": "sky_day", "equirect": 256}],
    "art": [{"model": "barrel", "preset": "studio", "width": 320, "height": 180},
            {"model": "cottage", "preset": "golden_hour", "width": 320, "height": 180, "quality": "draft",
             "time_of_day": 17.5, "rays": 0.6, "mist": 0.2, "look": "warm"},
            {"model": "hero", "preset": "studio", "width": 240, "height": 240, "quality": "draft",
             "clip": {"move": "orbit", "frames": 4, "width": 160, "height": 120, "quality": "draft"}}],
}


def run(cmd):
    print("$ " + " ".join(cmd))
    r = subprocess.run(cmd, cwd=SKILL, capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
    for line in tail:
        print("    " + line)
    return r.returncode


def _glb_json(path):
    import struct
    with open(path, "rb") as fh:
        data = fh.read()
    n = struct.unpack_from("<I", data, 12)[0]
    return data[20:20 + n].decode("utf-8")


def main():
    keep = "--keep" in sys.argv
    out = tempfile.mkdtemp(prefix="gamekit_smoke_")
    failures = []
    try:
        # ---- 2D
        if run([sys.executable, "scripts/make_assets.py", "examples/puzzle_kit.json", "--out", os.path.join(out, "2d")]):
            failures.append("2D build failed")
        # ---- 3D
        spec = os.path.join(out, "smoke3d.json")
        with open(spec, "w", encoding="utf-8") as f:
            json.dump(SPEC_3D, f)
        if run([sys.executable, "scripts/make_3d.py", spec, "--out", os.path.join(out, "3d")]):
            failures.append("3D build failed")
        # ---- checker
        for sub in ("2d", "3d"):
            if os.path.isdir(os.path.join(out, sub)) and run(
                    [sys.executable, "scripts/check_assets.py", os.path.join(out, sub), "--quiet"]):
                failures.append("check_assets reported errors in %s" % sub)
        # ---- GLB structure + painted specifics
        from gamekit3d.export3d import read_glb_summary
        mdir = os.path.join(out, "3d", "models")
        glbs = sorted(f for f in os.listdir(mdir) if f.endswith(".glb")) if os.path.isdir(mdir) else []
        if len(glbs) != len(SPEC_3D["models"]):
            failures.append("expected %d GLBs, found %d" % (len(SPEC_3D["models"]), len(glbs)))
        for g in glbs:
            try:
                s = read_glb_summary(os.path.join(mdir, g))
            except AssertionError as e:
                failures.append("%s: %s" % (g, e))
                continue
            painted = g[:-4] in ("campfire", "barrel", "cottage")
            if painted and "KHR_materials_unlit" not in s["extensions"]:
                failures.append("%s: painted model is not unlit" % g)
            if g == "bench.glb":
                gl = json.loads(_glb_json(os.path.join(mdir, g)))
                pm = gl["materials"][0]
                if "normalTexture" not in pm or "occlusionTexture" not in pm \
                        or "metallicRoughnessTexture" not in pm.get("pbrMetallicRoughness", {}):
                    failures.append("bench.glb: realistic model misses its PBR maps")
                if "TANGENT" not in gl["meshes"][0]["primitives"][0]["attributes"]:
                    failures.append("bench.glb: realistic model has no tangents")
            if g == "campfire.glb" and s["emissive"] == 0:
                failures.append("campfire.glb: flames lost their glow")
        man = json.load(open(os.path.join(out, "3d", "manifest.json"), encoding="utf-8"))
        styles = {m["name"]: m.get("style") for m in man["models"]}
        if styles.get("barrel") != "painted" or styles.get("crate") != "flat" or styles.get("bench") != "realistic":
            failures.append("manifest styles wrong: %r" % styles)
        um = json.load(open(os.path.join(out, "3d", "unity", "GameKit", "gamekit_unity.json"), encoding="utf-8"))
        kinds = [m["kind"] for m in um["materials"]]
        if "painted" not in kinds or "fx" not in kinds or "grass" not in kinds or "pbr" not in kinds:
            failures.append("unity manifest misses painted, pbr, fx or grass materials: %r" % sorted(set(kinds)))
        for mrec in um["materials"]:
            if mrec["kind"] == "pbr":
                for key in ("texture", "normal_map", "mask_map"):
                    if not os.path.isfile(os.path.join(out, "3d", "unity", "GameKit", mrec[key])):
                        failures.append("unity pbr map missing: " + mrec[key])
        an = um.get("animated") or []
        if um.get("playable") != "hero" or not an or {c["name"] for c in an[0]["clips"]} != {"idle", "walk", "run"}:
            failures.append("unity manifest misses the playable hero flipbook")
        else:
            for c in an[0]["clips"]:
                for fr in c["frames"]:
                    if not os.path.isfile(os.path.join(out, "3d", "unity", "GameKit", fr)):
                        failures.append("missing flipbook frame " + fr)
                        break
        for f in ("Runtime/GameKitSun.cs", "Runtime/GameKitGrassBender.cs", "Runtime/GameKitMeshFlipbook.cs",
                  "Runtime/GameKitPlayerController.cs", "Runtime/GameKitFollowCamera.cs", "Runtime/GameKitDemoHUD.cs",
                  "Editor/ShaderTemplates/GameKitGrass_URP.shader.txt", "Editor/ShaderTemplates/GameKitGrass_BuiltIn.shader.txt"):
            if not os.path.isfile(os.path.join(out, "3d", "unity", "GameKit", f)):
                failures.append("unity folder misses " + f)
        # ---- character: skinned GLB with 3 clips, sheet, art clip
        chars = man.get("characters", [])
        if len(chars) != 1 or chars[0].get("bones", 0) < 20 or len(chars[0].get("animations", [])) != 3:
            failures.append("character manifest wrong: %r" % chars)
        cg = os.path.join(out, "3d", "characters", "hero.glb")
        if os.path.isfile(cg):
            import struct
            with open(cg, "rb") as fh:
                fh.read(12)
                ln, _t = struct.unpack("<II", fh.read(8))
                gj = json.loads(fh.read(ln))
            if not gj.get("skins") or len(gj.get("animations", [])) != 3:
                failures.append("hero.glb has no skin or not 3 animations")
        else:
            failures.append("hero.glb missing")
        if not os.path.isfile(os.path.join(out, "3d", "characters", "hero_walk_sheet.png")):
            failures.append("hero walk sheet missing")
        clips = [a for a in man.get("art", []) if a.get("clip")]
        if not clips or not os.path.isfile(os.path.join(out, "3d", clips[0]["file"])):
            failures.append("art clip missing")
    finally:
        if keep:
            print("output kept in " + out)
        else:
            shutil.rmtree(out, ignore_errors=True)
    if failures:
        print("\nFAILED:\n  " + "\n  ".join(failures))
        sys.exit(1)
    print("\nsmoke test passed")


if __name__ == "__main__":
    main()
