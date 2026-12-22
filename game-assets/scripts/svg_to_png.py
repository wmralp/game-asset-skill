#!/usr/bin/env python3
"""Rasterise hand-written SVG assets to PNG at one or more sizes.

    python3 scripts/svg_to_png.py icon.svg --sizes 64 128 256 --out out/icons

Tries, in order: cairosvg (pip install cairosvg), rsvg-convert, inkscape,
then ImageMagick. Prints which backend it used. ImageMagick's built-in SVG
renderer is low quality; prefer the others.
"""
import argparse
import os
import shutil
import subprocess
import sys


def render(svg, png, size):
    try:
        import cairosvg
        cairosvg.svg2png(url=svg, write_to=png, output_width=size, output_height=size)
        return "cairosvg"
    except ImportError:
        pass
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), svg, "-o", png], check=True)
        return "rsvg-convert"
    if shutil.which("inkscape"):
        subprocess.run(["inkscape", svg, "--export-type=png", "--export-filename=" + png,
                        "-w", str(size), "-h", str(size)], check=True, capture_output=True)
        return "inkscape"
    for exe in ("magick", "convert"):
        if shutil.which(exe):
            r = subprocess.run([exe, "-background", "none", "-density", "384", svg, "-resize",
                                "%dx%d" % (size, size), png], capture_output=True)
            if r.returncode == 0 and os.path.exists(png):
                return exe + " (low quality)"
    sys.exit("No working SVG renderer found. Install one: pip install cairosvg "
             "(needs the cairo library), or install librsvg (rsvg-convert) or Inkscape.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg", nargs="+")
    ap.add_argument("--sizes", nargs="+", type=int, default=[128])
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for svg in a.svg:
        stem = os.path.splitext(os.path.basename(svg))[0]
        for s in a.sizes:
            png = os.path.join(a.out, "%s_%d.png" % (stem, s))
            backend = render(svg, png, s)
            try:  # bleed edge colours so engines don't show dark halos
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                from gamekit import export
                from PIL import Image
                export.save(Image.open(png).convert("RGBA"), png)
            except Exception as e:  # keep the raw render if gamekit can't load
                print("  (bleed skipped: %s)" % e)
            print(backend, "->", png)


if __name__ == "__main__":
    main()
