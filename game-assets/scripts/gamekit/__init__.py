"""gamekit: original 2D game asset generation with Pillow + numpy.

    from gamekit import Palette, assets, export, pixel
    pal = Palette("candy")
    img = assets.block(128, "red", "glossy", palette=pal)
    export.save(img, "out/block_red.png")
"""
from .palette import Palette, ramp, lighten, darken, mix, contrast, rgba, load_palettes
from . import draw, shapes, assets, pixel, export

__all__ = ["Palette", "ramp", "lighten", "darken", "mix", "contrast", "rgba", "load_palettes",
           "draw", "shapes", "assets", "pixel", "export"]
__version__ = "1.0.0"
