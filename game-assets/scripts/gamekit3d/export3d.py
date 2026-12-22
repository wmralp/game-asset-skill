"""Write meshes as glTF 2.0 binary (.glb) and Wavefront OBJ + MTL.

.glb opens in Godot, Unreal, Blender, three.js / Babylon, Unity (with the
glTFast package) and every online glTF viewer. OBJ is the universal
fallback (Unity imports it directly).

Two material modes:
  "materials" (default)  one glTF material per palette colour (PBR factors).
  "palette"              ONE material + a small palette texture; faces get UVs
                         into its colour cells. One draw call per prop, and you
                         can recolour a whole set by editing one PNG.
"""
import io
import json
import os
import struct

import numpy as np
from PIL import Image

from gamekit.palette import rgba


def srgb_to_linear(c):
    c = np.asarray(c, np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _geometry(mesh, faces, shading):
    """Return (positions, normals, indices) for a subset of faces."""
    tri = mesh.f[faces]
    if shading == "smooth":
        used, inv = np.unique(tri.ravel(), return_inverse=True)
        pos = mesh.v[used]
        idx = inv.reshape(-1, 3)
        a, b, c = pos[idx[:, 0]], pos[idx[:, 1]], pos[idx[:, 2]]
        fn = np.cross(b - a, c - a)
        nrm = np.zeros_like(pos)
        for k in range(3):
            np.add.at(nrm, idx[:, k], fn)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        return pos.astype(np.float32), nrm.astype(np.float32), idx.astype(np.uint32).ravel()
    pos = mesh.v[tri.ravel()]
    a, b, c = mesh.v[tri[:, 0]], mesh.v[tri[:, 1]], mesh.v[tri[:, 2]]
    fn = np.cross(b - a, c - a)
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    nrm = np.repeat(fn, 3, axis=0)
    return pos.astype(np.float32), nrm.astype(np.float32), np.arange(len(pos), dtype=np.uint32)


def palette_texture(materials, cell=8):
    """Horizontal strip, one `cell`-px square per material. Returns (image, uv_centres)."""
    n = len(materials)
    w = 1
    while w < n * cell:
        w *= 2
    img = Image.new("RGBA", (w, cell), (0, 0, 0, 255))
    uvs = []
    for i, m in enumerate(materials):
        img.paste(Image.new("RGBA", (cell, cell), rgba(m.color)), (i * cell, 0))
        uvs.append(((i * cell + cell / 2) / w, 0.5))
    return img, uvs


def write_glb(mesh, path, shading="flat", mode="materials", name=None):
    name = name or mesh.name
    mats = mesh.materials or []
    blob = bytearray()
    views, accessors = [], []

    def add_view(data, target=None):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        views.append(v)
        return len(views) - 1

    def add_acc(arr, ctype, typ, target, minmax=False):
        vi = add_view(arr.tobytes(), target)
        acc = {"bufferView": vi, "componentType": ctype, "count": int(len(arr) if arr.ndim == 1 else arr.shape[0]),
               "type": typ}
        if minmax:
            acc["min"] = [float(x) for x in arr.min(0)]
            acc["max"] = [float(x) for x in arr.max(0)]
        accessors.append(acc)
        return len(accessors) - 1

    gltf = {"asset": {"version": "2.0", "generator": "gamekit3d"}, "scene": 0,
            "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}]}
    prims = []
    if mode == "palette":
        img, uvs = palette_texture(mats)
        uv_face = np.array([uvs[k] for k in mesh.fm], np.float32)
        allf = np.arange(len(mesh.f))
        pos, nrm, idx = _geometry(mesh, allf, "flat")
        uv = np.repeat(uv_face, 3, axis=0)
        a = {"POSITION": add_acc(pos, 5126, "VEC3", 34962, True),
             "NORMAL": add_acc(nrm, 5126, "VEC3", 34962),
             "TEXCOORD_0": add_acc(uv, 5126, "VEC2", 34962)}
        prims.append({"attributes": a, "indices": add_acc(idx, 5125, "SCALAR", 34963), "material": 0})
        buf = io.BytesIO()
        img.save(buf, "PNG")
        iv = add_view(buf.getvalue())
        gltf["images"] = [{"bufferView": iv, "mimeType": "image/png", "name": name + "_palette"}]
        gltf["samplers"] = [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}]
        gltf["textures"] = [{"sampler": 0, "source": 0}]
        gltf["materials"] = [{"name": name + "_palette",
                              "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0,
                                                       "roughnessFactor": 0.8}}]
    else:
        gm = []
        for k, m in enumerate(mats):
            faces = np.nonzero(mesh.fm == k)[0]
            if not len(faces):
                continue
            pos, nrm, idx = _geometry(mesh, faces, shading)
            a = {"POSITION": add_acc(pos, 5126, "VEC3", 34962, True), "NORMAL": add_acc(nrm, 5126, "VEC3", 34962)}
            lin = srgb_to_linear(rgba(m.color)[:3]).tolist()
            mat = {"name": m.name, "pbrMetallicRoughness": {"baseColorFactor": lin + [1.0],
                                                            "metallicFactor": float(m.metallic),
                                                            "roughnessFactor": float(m.roughness)}}
            if m.emissive:
                mat["emissiveFactor"] = srgb_to_linear(rgba(m.emissive)[:3]).tolist()
            gm.append(mat)
            prims.append({"attributes": a, "indices": add_acc(idx, 5125, "SCALAR", 34963), "material": len(gm) - 1})
        gltf["materials"] = gm
    gltf["meshes"] = [{"name": name, "primitives": prims}]
    while len(blob) % 4:
        blob.append(0)
    gltf["buffers"] = [{"byteLength": len(blob)}]
    gltf["bufferViews"] = views
    gltf["accessors"] = accessors
    js = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(blob)
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
    return path


def write_obj(mesh, path, shading="flat"):
    """OBJ + MTL side by side (Kd written as sRGB 0-1, which is what most importers expect)."""
    base = os.path.splitext(path)[0]
    mtl_name = os.path.basename(base) + ".mtl"
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    lines = ["# gamekit3d", "mtllib " + mtl_name, "o " + mesh.name]
    vo = no = 0
    for k, m in enumerate(mesh.materials):
        faces = np.nonzero(mesh.fm == k)[0]
        if not len(faces):
            continue
        pos, nrm, idx = _geometry(mesh, faces, shading)
        lines.append("usemtl " + m.name)
        lines += ["v %.5f %.5f %.5f" % tuple(p) for p in pos]
        lines += ["vn %.4f %.4f %.4f" % tuple(n) for n in nrm]
        for t in idx.reshape(-1, 3):
            lines.append("f " + " ".join("%d//%d" % (vo + i + 1, no + i + 1) for i in t))
        vo += len(pos)
        no += len(nrm)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    ml = []
    for m in mesh.materials:
        r, g, b = [c / 255 for c in rgba(m.color)[:3]]
        ml += ["newmtl " + m.name, "Kd %.4f %.4f %.4f" % (r, g, b), "Ka 0 0 0",
               "Ks %.3f %.3f %.3f" % (((1 - m.roughness) * 0.5,) * 3), "Ns %.1f" % ((1 - m.roughness) * 200 + 4),
               "d 1", "illum 2", ""]
    with open(base + ".mtl", "w") as f:
        f.write("\n".join(ml))
    return path


def read_glb_summary(path):
    """Parse a .glb and return basic facts (used by checks and tests)."""
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67 and ver == 2 and length == len(data), "bad GLB header"
    jl, jt = struct.unpack("<II", data[12:20])
    assert jt == 0x4E4F534A
    js = json.loads(data[20:20 + jl])
    bl, bt = struct.unpack("<II", data[20 + jl:28 + jl])
    assert bt == 0x004E4942 and bl == js["buffers"][0]["byteLength"], "bad BIN chunk"
    for v in js["bufferViews"]:
        assert v["byteOffset"] + v["byteLength"] <= bl, "bufferView out of range"
    tris = 0
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for p in js["meshes"][0]["primitives"]:
        tris += js["accessors"][p["indices"]]["count"] // 3
        acc = js["accessors"][p["attributes"]["POSITION"]]
        lo, hi = np.minimum(lo, acc["min"]), np.maximum(hi, acc["max"])
    return {"triangles": tris, "materials": len(js.get("materials", [])),
            "primitives": len(js["meshes"][0]["primitives"]), "bounds_min": lo.round(3).tolist(),
            "bounds_max": hi.round(3).tolist(), "bytes": len(data)}
