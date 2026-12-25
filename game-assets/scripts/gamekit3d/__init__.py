"""gamekit3d: original low-poly 3D props, PBR textures, skyboxes and cinematic key art.

Pure numpy + Pillow, no GPU and no external tools.

    from gamekit import Palette
    from gamekit3d import catalog, export3d, render, cinematic
    pal = Palette("cozy")
    m = catalog.PROPS["cottage"](palette=pal)          # 160 props in 9 genres
    export3d.write_glb(m, "out/cottage.glb")           # optimized GLB (unlit/emissive FX kept)
    render.render(m, 512).save("out/cottage_preview.png")
    cinematic.key_art(m, "out/cottage_art.png", 1280, 720, "golden_hour")

Modules
    mesh       Primitive + Material + Mesh (merge, weld, decimate) + outlines
    props      Kit helpers, 14 classic props, shared semantic colour names
    props_*    Genre prop libraries: cozy, fps, rpg, moba, horror, puzzle, rhythm, party
    catalog    CATALOG / PROPS / GENRES metadata (collider, spin, budget, palette, preset)
    export3d   clean_mesh, make_lods, write_glb, write_obj, read_glb_summary
    render     Software preview renderer (flat/smooth, sprites, turntables)
    textures   16 tileable PBR texture sets + procedural skyboxes
    cinematic  Key-art renderer (shadow map, GGX, fog, additive FX, bloom, DOF, grading)
    painted    Hand-painted stylized bake (painterly atlas, painted textures)
    unity      Unity "GameKit" folder exporter (materials, prefabs, LODs, demo scene)
"""
from . import mesh, props, catalog, export3d, render, textures, cinematic, painted, unity

__version__ = "2.1.0"
__all__ = ["mesh", "props", "catalog", "export3d", "render", "textures", "cinematic", "painted", "unity",
           "__version__"]
