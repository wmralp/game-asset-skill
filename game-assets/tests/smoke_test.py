#!/usr/bin/env python3
"""Quick self-test of the skill (about a minute, Pillow + numpy only).

    python3 tests/smoke_test.py            # from the game-assets folder
    python3 tests/smoke_test.py --keep     # keep the output folder to look at

Builds a small 2D set and a small 3D set (flat + hand-painted models with LODs,
a painted texture, a skybox, a sprite, a key-art frame and the Unity folder),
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
    "unity": {"pixels_per_unit": 100, "ground_texture": "cobblestone", "sky": "sky_day"},
    "models": [
        {"prop": "crate"},
        {"prop": "coin"},
        {"prop": "campfire", "style": "painted"},
        {"prop": "barrel", "style": "painted"},
        {"prop": "cottage", "style": "painted"},
    ],
    "sprites": [{"model": "barrel", "iso": True, "size": 128}],
    "textures": [{"type": "cobblestone", "size": 256, "style": "painted"}],
    "skybox": [{"preset": "day", "name": "sky_day", "equirect": 256}],
    "art": [{"model": "barrel", "preset": "studio", "width": 320, "height": 180}],
}


def run(cmd):
    print("$ " + " ".join(cmd))
    r = subprocess.run(cmd, cwd=SKILL, capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
    for line in tail:
        print("    " + line)
    return r.returncode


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
            if g == "campfire.glb" and s["emissive"] == 0:
                failures.append("campfire.glb: flames lost their glow")
        man = json.load(open(os.path.join(out, "3d", "manifest.json"), encoding="utf-8"))
        styles = {m["name"]: m.get("style") for m in man["models"]}
        if styles.get("barrel") != "painted" or styles.get("crate") != "flat":
            failures.append("manifest styles wrong: %r" % styles)
        um = json.load(open(os.path.join(out, "3d", "unity", "GameKit", "gamekit_unity.json"), encoding="utf-8"))
        kinds = [m["kind"] for m in um["materials"]]
        if "painted" not in kinds or "fx" not in kinds:
            failures.append("unity manifest misses painted or fx materials: %r" % sorted(set(kinds)))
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
