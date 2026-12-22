"""Saving, multi-resolution sets, app icons, sprite atlases and preview sheets."""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .draw import find_font

# Android density buckets relative to mdpi (1x)
ANDROID_DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
ANDROID_LAUNCHER = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
IOS_ICON_SIZES = [1024, 180, 167, 152, 120, 87, 80, 76, 60, 58, 40, 29, 20]


def bleed(im, passes=8):
    """Copy edge colours into fully transparent pixels.

    Engines that filter textures (bilinear/mipmaps) sample RGB from transparent
    neighbours; if those are black you get dark halos. Alpha stays unchanged.
    """
    a = np.array(im.convert("RGBA")).astype(np.float32)
    alpha = a[..., 3].copy()
    rgb = a[..., :3] * (alpha[..., None] > 0)
    known = (alpha > 0).astype(np.float32)
    for _ in range(passes):
        if known.all():
            break
        acc = np.zeros_like(rgb)
        cnt = np.zeros_like(known)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            acc += np.roll(np.roll(rgb * known[..., None], dy, 0), dx, 1)
            cnt += np.roll(np.roll(known, dy, 0), dx, 1)
        new = (known == 0) & (cnt > 0)
        rgb[new] = acc[new] / cnt[new][:, None]
        known = np.maximum(known, new.astype(np.float32))
    out = np.dstack([rgb, alpha]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def save(im, path, do_bleed=True, optimize=True):
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    if do_bleed and im.mode == "RGBA":
        im = bleed(im)
    im.save(path, optimize=optimize)
    return path


def resize(im, w, h=None, pixel_art=False):
    h = h or round(im.size[1] * w / im.size[0])
    if pixel_art:
        return im.resize((w, h), Image.NEAREST)
    # step down in halves for large reductions: keeps detail without ringing
    cur = im
    while cur.size[0] / 2 >= w and cur.size[1] / 2 >= h:
        cur = cur.resize((cur.size[0] // 2, cur.size[1] // 2), Image.LANCZOS)
    return cur.resize((w, h), Image.LANCZOS)


def scale_set(im, out_dir, name, base_scale=3, scales=(1, 2, 3), pixel_art=False):
    """Write name.png, name@2x.png, name@3x.png from an image drawn at base_scale."""
    paths = []
    for s in scales:
        w = max(1, round(im.size[0] * s / base_scale))
        h = max(1, round(im.size[1] * s / base_scale))
        suffix = "" if s == 1 else "@%dx" % s
        paths.append(save(resize(im, w, h, pixel_art), os.path.join(out_dir, "%s%s.png" % (name, suffix))))
    return paths


def android_set(im, res_dir, name, base_density="xxxhdpi", kind="drawable", pixel_art=False):
    """Write res/drawable-<density>/name.png for every density."""
    base = ANDROID_DENSITIES[base_density]
    paths = []
    for dens, k in ANDROID_DENSITIES.items():
        w = max(1, round(im.size[0] * k / base))
        h = max(1, round(im.size[1] * k / base))
        paths.append(save(resize(im, w, h, pixel_art), os.path.join(res_dir, "%s-%s" % (kind, dens), name + ".png")))
    return paths


def app_icons(im, out_dir, bg=None):
    """Store and launcher icons from one square master (>= 1024 px recommended).

    Writes Play Store 512, Android legacy launcher mipmaps, adaptive foreground
    (108 dp canvas with the art inside the 72 dp safe zone), and iOS sizes
    (iOS icons must be opaque, so `bg` is composited under them).
    """
    paths = []
    sq = im.convert("RGBA")
    opaque = Image.new("RGBA", sq.size, bg or (255, 255, 255, 255))
    opaque.alpha_composite(sq)
    paths.append(save(resize(opaque, 512, 512), os.path.join(out_dir, "playstore-512.png"), do_bleed=False))
    for dens, px in ANDROID_LAUNCHER.items():
        paths.append(save(resize(sq, px, px), os.path.join(out_dir, "android", "mipmap-%s" % dens, "ic_launcher.png")))
        fg_px = round(px * 108 / 48)
        fg = Image.new("RGBA", (fg_px, fg_px), (0, 0, 0, 0))
        art = resize(sq, round(fg_px * 66 / 108), round(fg_px * 66 / 108))
        fg.alpha_composite(art, ((fg_px - art.size[0]) // 2, (fg_px - art.size[1]) // 2))
        paths.append(save(fg, os.path.join(out_dir, "android", "mipmap-%s" % dens, "ic_launcher_foreground.png")))
    for px in IOS_ICON_SIZES:
        paths.append(save(resize(opaque, px, px).convert("RGB"), os.path.join(out_dir, "ios", "icon-%d.png" % px), do_bleed=False))
    return paths


# ------------------------------------------------------------- atlases ----

def pack(images, max_width=None, padding=2, extrude=1, power_of_two=True):
    """Shelf-pack {name: image} into one atlas. Returns (atlas, frames).

    max_width  atlas width limit; default picks a near-square power of two
    padding    empty pixels between sprites
    extrude    repeat each sprite's edge pixels outward (stops seams in tilemaps)
    """
    items = sorted(images.items(), key=lambda kv: (-kv[1].size[1], -kv[1].size[0]))
    if max_width is None:
        area = sum((im.size[0] + 2 * extrude + padding) * (im.size[1] + 2 * extrude + padding) for _, im in items)
        widest = max(im.size[0] + 2 * extrude for _, im in items)
        target = max(widest, int((area ** 0.5) * 1.15))
        max_width = 1 << (target - 1).bit_length()
    x = y = shelf_h = 0
    pos = {}
    used_w = 0
    for name, im in items:
        w, h = im.size[0] + 2 * extrude, im.size[1] + 2 * extrude
        if x + w > max_width:
            x, y, shelf_h = 0, y + shelf_h + padding, 0
        pos[name] = (x, y)
        x += w + padding
        shelf_h = max(shelf_h, h)
        used_w = max(used_w, x - padding)
    W, H = used_w, y + shelf_h
    if power_of_two:
        p = lambda v: 1 << (int(v) - 1).bit_length()
        W, H = p(W), p(H)
    atlas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frames = {}
    for name, im in items:
        ax, ay = pos[name]
        w, h = im.size
        for dy in range(-extrude, extrude + 1):
            for dx in range(-extrude, extrude + 1):
                if dx or dy:
                    atlas.paste(im, (ax + extrude + dx, ay + extrude + dy))
        atlas.paste(im, (ax + extrude, ay + extrude))
        frames[name] = {"frame": {"x": ax + extrude, "y": ay + extrude, "w": w, "h": h},
                        "rotated": False, "trimmed": False,
                        "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h},
                        "sourceSize": {"w": w, "h": h}}
    return atlas, frames


def save_atlas(images, out_dir, name="atlas", **kw):
    """Writes name.png + name.json (TexturePacker 'JSON Hash': Phaser, PixiJS, Cocos, libGDX importers)."""
    atlas, frames = pack(images, **kw)
    png = save(atlas, os.path.join(out_dir, name + ".png"))
    meta = {"frames": frames, "meta": {"app": "gamekit", "version": "1.0", "image": name + ".png",
                                         "format": "RGBA8888", "size": {"w": atlas.size[0], "h": atlas.size[1]},
                                         "scale": "1"}}
    js = os.path.join(out_dir, name + ".json")
    with open(js, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
    return png, js


def grid_sheet(frames, out_path, cols=None, padding=0):
    """Equal-cell sprite sheet for animations (Unity 'Grid By Cell Size', Godot hframes/vframes)."""
    fw, fh = frames[0].size
    cols = cols or len(frames)
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * (fw + padding) - padding, rows * (fh + padding) - padding), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, ((i % cols) * (fw + padding), (i // cols) * (fh + padding)))
    save(sheet, out_path)
    return {"path": out_path, "frame_w": fw, "frame_h": fh, "cols": cols, "rows": rows, "count": len(frames)}


# ------------------------------------------------------------- previews ----

def contact_sheet(paths_or_images, out_path, cell=180, cols=6, bg=("#2B1E5C", "#F4F1EA"), labels=True):
    """Preview grid on dark AND light checker halves, so halos and low contrast show up."""
    items = []
    for p in paths_or_images:
        if isinstance(p, Image.Image):
            items.append(("", p))
        else:
            items.append((os.path.splitext(os.path.basename(p))[0], Image.open(p).convert("RGBA")))
    rows = (len(items) + cols - 1) // cols
    lab = 22 if labels else 0
    W, H = cols * cell, rows * (cell + lab)
    sheet = Image.new("RGBA", (W, H * 2 + 8), (40, 40, 40, 255))
    fp = find_font()
    font = ImageFont.truetype(fp, 13) if fp else ImageFont.load_default()
    for half, color in enumerate(bg):
        oy = half * (H + 8)
        ImageDraw.Draw(sheet).rectangle([0, oy, W, oy + H], fill=color)
        for i, (name, im) in enumerate(items):
            cx, cy = (i % cols) * cell, oy + (i // cols) * (cell + lab)
            t = im.copy()
            t.thumbnail((cell - 20, cell - 20), Image.NEAREST if max(im.size) < 64 else Image.LANCZOS)
            sheet.alpha_composite(t, (cx + (cell - t.size[0]) // 2, cy + (cell - t.size[1]) // 2))
            if labels and name:
                d = ImageDraw.Draw(sheet)
                d.text((cx + cell / 2, cy + cell + 8), name[:24], fill=(150, 150, 150, 255), font=font, anchor="mm")
    sheet.convert("RGB").save(out_path)
    return out_path
