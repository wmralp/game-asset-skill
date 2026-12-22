#!/usr/bin/env python3
"""Compose a mock game screen from generated parts to judge the set together.

    python3 examples/demo_scene.py out/demo_scene.png

Always look at assets IN CONTEXT (on the real background, at real size)
before calling a set done: this is where clashing colours, weak contrast
and inconsistent outlines show up.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from PIL import Image  # noqa: E402
from gamekit import Palette, assets as A  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "out/demo_scene.png"
pal = Palette(sys.argv[2] if len(sys.argv) > 2 else "candy")
W, H = 540, 960
scene = A.background(W, H, pal, "bokeh")
cell, gap = 52, 4
board = A.board(8, 8, cell, gap, palette=pal)
bx, by = (W - board.width) // 2, 230
scene.alpha_composite(board, (bx, by))
rnd = random.Random(4)
border = int(cell * 0.35)
tiles = {c: A.block(cell, c, "glossy", palette=pal) for c in pal.names()}
for j in range(8):
    for i in range(8):
        if j >= 4 and rnd.random() < 0.55:
            c = rnd.choice(pal.names())
            scene.alpha_composite(tiles[c], (bx + border + i * (cell + gap), by + border + j * (cell + gap)))
# HUD
scene.alpha_composite(A.coin(48, palette=pal), (24, 40))
scene.alpha_composite(A.round_button(64, "pause", "secondary", palette=pal), (W - 88, 34))
scene.alpha_composite(A.progress_bar(250, 30, 0.62, "primary", palette=pal), ((W - 250) // 2, 52))
scene.alpha_composite(A.icon("star", 44, "yellow", palette=pal), ((W - 250) // 2 + 220, 44))
# next pieces
tray_y = by + board.height + 40
for k, (c, shape) in enumerate([("red", [(0, 0), (1, 0), (0, 1)]), ("blue", [(0, 0), (1, 0), (2, 0)]),
                                 ("green", [(0, 0), (1, 1), (0, 1), (1, 0)])]):
    s = 34
    t = A.block(s, c, "glossy", palette=pal)
    ox = 60 + k * 160
    for (x, y) in shape:
        scene.alpha_composite(t, (ox + x * (s + 2), tray_y + y * (s + 2)))
scene.alpha_composite(A.button(260, 84, "OYNA", "primary", palette=pal, glyph_name="play"), ((W - 260) // 2, H - 120))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
scene.convert("RGB").save(out)
print(out)
