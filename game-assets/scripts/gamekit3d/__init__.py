"""gamekit3d: original low-poly 3D props, PBR textures and skyboxes (numpy + Pillow).

    from gamekit import Palette
    from gamekit3d import props, export3d, render
    pal = Palette("candy")
    m = props.crate(palette=pal)
    export3d.write_glb(m, "out/crate.glb")
    render.render(m, 512).save("out/crate_preview.png")
"""
from . import mesh, props, export3d, render
__all__ = ["mesh", "props", "export3d", "render"]
