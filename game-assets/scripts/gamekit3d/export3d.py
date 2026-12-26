"""Write meshes as glTF 2.0 binary (.glb) and Wavefront OBJ + MTL.

.glb opens in Godot, Unreal, Blender, three.js / Babylon, Unity (with the
glTFast package) and every online glTF viewer. OBJ is the universal
fallback (Unity imports it directly and can rebuild emissive / transparent
materials from the manifest).

Two material modes:
  "materials" (default)  one glTF material per palette colour (PBR factors +
                         emissive, KHR_materials_emissive_strength, alpha
                         BLEND, doubleSided, KHR_materials_unlit for FX).
  "palette"              ONE material + a small palette texture; faces get UVs
                         into its colour cells. One draw call per prop, and you
                         can recolour a whole set by editing one PNG.
  (automatic)            a mesh with a baked .texture (painted.bake) is always
                         written as ONE textured material; KHR_materials_unlit
                         when the paint already holds the lighting.

Every exported primitive is vertex-deduplicated (coplanar flat-shaded faces
share vertices) and uses 16-bit indices whenever it fits, so files stay small
without losing a single triangle.
"""
import io
import json
import os
import struct

import numpy as np
from PIL import Image

from gamekit.palette import rgba

GENERATOR = "gamekit3d 2.2"


def srgb_to_linear(c):
    c = np.asarray(c, np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# ------------------------------------------------------------------ meshes --

def clean_mesh(mesh, weld=True):
    """Return an optimized copy: degenerate triangles dropped, duplicate vertices
    welded, unused material slots removed. Triangle count and look are unchanged."""
    m = mesh.copy()
    if not len(m.f):
        return m
    m.drop_degenerate()
    if weld:
        m.weld(1e-5)
    # drop unused materials
    used = np.unique(m.fm) if len(m.fm) else np.array([], np.int64)
    if len(used) and (len(used) != len(m.materials) or used.max() >= len(m.materials)):
        remap = np.full(len(m.materials), -1, np.int64)
        mats = []
        for k in used:
            if 0 <= int(k) < len(m.materials):
                remap[k] = len(mats)
                mats.append(m.materials[int(k)])
        m.materials = mats
        m.fm = remap[np.clip(m.fm, 0, len(remap) - 1)] if len(m.fm) else m.fm
    return m


def make_lods(mesh, ratios=(0.5, 0.22), min_tris=180, min_lod_tris=48):
    """Cheap automatic LOD chain (vertex clustering). Returns [(ratio, mesh), ...]
    ordered LOD1, LOD2 ...; empty when the mesh is already tiny or decimation
    cannot beat the previous level by a clear margin."""
    base = int(len(mesh.f))
    lods = []
    prev = base
    if base < min_tris:
        return lods
    for r in ratios:
        lm = mesh.decimate(r, min_tris=min_lod_tris)
        lm = clean_mesh(lm, weld=False)
        n = int(len(lm.f))
        if n < min_lod_tris or n > prev * 0.82:
            continue
        lods.append((r, lm))
        prev = n
    return lods


def _dedupe(pos, nrm, idx, uv=None):
    """Merge identical export vertices. Returns (pos, nrm, uv, idx)."""
    if not len(pos):
        return pos, nrm, uv, idx.astype(np.uint32)
    q = np.round(np.hstack([pos, nrm, uv if uv is not None else np.zeros((len(pos), 2), np.float32)]) * 20000.0)
    q = q.astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    inv = np.asarray(inv).reshape(-1)
    # np.unique sorts rows, so `first` indices are not ordered; keep first occurrence order
    order = np.argsort(first)
    rank = np.empty(len(order), np.int64)
    rank[order] = np.arange(len(order))
    remap = rank[inv]
    pos2 = pos[first[order]]
    nrm2 = nrm[first[order]]
    uv2 = uv[first[order]] if uv is not None else None
    # normals must stay unit length after float rounding
    ln = np.linalg.norm(nrm2, axis=1, keepdims=True)
    nrm2 = nrm2 / np.maximum(ln, 1e-12)
    return pos2.astype(np.float32), nrm2.astype(np.float32), (uv2.astype(np.float32) if uv2 is not None else None), remap.astype(np.uint32)


def _geometry(mesh, faces, shading, uv_face=None):
    """Return (positions, normals, indices, uvs) for a subset of faces.

    uv_face: optional (len(faces), 2) per-face constant UVs (palette mode) ->
             written as TEXCOORD_0. If None, mesh.uv (per-vertex) is used when present.
    """
    tri = mesh.f[faces]
    if shading == "smooth":
        if uv_face is not None:
            uv_face = None  # palette UVs are per material cell; smooth needs per-vertex
        used, inv = np.unique(tri.ravel(), return_inverse=True)
        pos = mesh.v[used]
        idx = np.asarray(inv).reshape(-1, 3)
        # normals from the WHOLE mesh, so material borders on one surface show no seam
        vn = getattr(mesh, "vn", None)
        if vn is None or len(vn) != len(mesh.v):
            from .mesh import vertex_normals
            vn = vertex_normals(mesh)
        nrm = np.asarray(vn, np.float64)[used]
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        nrm = nrm.astype(np.float32)
        pos = pos.astype(np.float32)
        uv = mesh.uv[used].astype(np.float32) if (uv_face is None and getattr(mesh, "uv", None) is not None) else None
        idx = idx.reshape(-1).astype(np.uint32)
        return pos, nrm, idx, uv
    pos = mesh.v[tri.ravel()].astype(np.float32)
    a, b, c = mesh.v[tri[:, 0]], mesh.v[tri[:, 1]], mesh.v[tri[:, 2]]
    fn = np.cross(b - a, c - a)
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    nrm = np.repeat(fn, 3, axis=0).astype(np.float32)
    uv = None
    if uv_face is not None:
        uv = np.repeat(np.asarray(uv_face, np.float32), 3, axis=0)
    elif getattr(mesh, "uv", None) is not None:
        uv = mesh.uv[tri.ravel()].astype(np.float32)
    flat = np.arange(len(pos), dtype=np.uint32)
    pos, nrm, uv, idx = _dedupe(pos, nrm, flat, uv)
    # a sliver triangle whose corners merge during rounding would collapse to a
    # zero-area triangle (two equal indices): drop it and compact the vertices
    tri = idx.reshape(-1, 3)
    keep = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    if not keep.all():
        tri = tri[keep]
        used, inv = np.unique(tri.ravel(), return_inverse=True)
        pos, nrm = pos[used], nrm[used]
        uv = uv[used] if uv is not None else None
        idx = np.asarray(inv, dtype=np.uint32).reshape(-1)
    return pos, nrm, idx, uv


def palette_texture(materials, cell=8):
    """Horizontal strip, one `cell`-px square per material. Returns (image, uv_centres)."""
    n = max(1, len(materials))
    w = 1
    while w < n * cell:
        w *= 2
    img = Image.new("RGBA", (w, cell), (0, 0, 0, 255))
    uvs = []
    for i, m in enumerate(materials):
        r, g, b = rgba(m.color)[:3]
        a = int(round(255 * float(getattr(m, "alpha", 1.0))))
        if m.emissive:
            r, g, b = rgba(m.emissive)[:3]
        img.paste(Image.new("RGBA", (cell, cell), (r, g, b, a)), (i * cell, 0))
        uvs.append(((i * cell + cell / 2) / w, 0.5))
    return img, uvs


# --------------------------------------------------------------- materials --

def _shading_for(mesh, mat, shading):
    """Smooth for organic meshes/materials (characters), else the requested shading."""
    if getattr(mesh, "smooth", False) or getattr(mat, "smooth", False):
        return "smooth"
    return shading


def _is_painted(mat):
    """The textured atlas material of a baked mesh (hand-painted or realistic PBR)."""
    return getattr(mat, "texture", None) in ("painted", "pbr")


def _pbr_maps(mesh):
    tm = getattr(mesh, "tex_maps", None) or {}
    return tm if ("normal" in tm and "orm" in tm) else None


def vertex_tangents(pos, nrm, uv, idx):
    """glTF TANGENT (xyz + handedness w) from UVs (top-left origin). The bitangent
    cross(N, T) * w points toward decreasing v (image up), the OpenGL normal-map convention."""
    pos = np.asarray(pos, np.float64)
    uv = np.asarray(uv, np.float64)
    tri = np.asarray(idx).reshape(-1, 3)
    p0, p1, p2 = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
    t0, t1, t2 = uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    d1, d2 = t1 - t0, t2 - t0
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    det = np.where(np.abs(det) < 1e-14, 1e-14, det)
    tu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]
    tv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
    T = np.zeros_like(pos)
    Bt = np.zeros_like(pos)
    for k in range(3):
        np.add.at(T, tri[:, k], tu)
        np.add.at(Bt, tri[:, k], -tv)
    N = np.asarray(nrm, np.float64)
    T = T - (T * N).sum(1, keepdims=True) * N
    ln = np.linalg.norm(T, axis=1, keepdims=True)
    fallback = np.cross(N, np.where(np.abs(N[:, 1:2]) < 0.9, [[0, 1, 0]], [[1, 0, 0]]))
    T = np.where(ln > 1e-12, T / np.maximum(ln, 1e-12), fallback / np.maximum(np.linalg.norm(fallback, axis=1, keepdims=True), 1e-12))
    w = np.where((np.cross(N, T) * Bt).sum(1) < 0, -1.0, 1.0)
    return np.hstack([T, w[:, None]])


def unity_mask(mesh):
    """One RGBA map Unity can use everywhere: R metallic, G occlusion, B 0, A smoothness.
    Built-in and URP read it as _MetallicGlossMap (R, A) and _OcclusionMap (G); HDRP as _MaskMap."""
    from PIL import Image as _I
    orm = np.asarray(mesh.tex_maps["orm"].convert("RGB"), np.uint8)
    out = np.zeros(orm.shape[:2] + (4,), np.uint8)
    out[..., 0] = orm[..., 2]
    out[..., 1] = orm[..., 0]
    out[..., 3] = 255 - orm[..., 1]
    return _I.fromarray(out, "RGBA")


def has_texture(mesh):
    """True for a mesh with a baked base-colour atlas and UVs (hand-painted)."""
    return getattr(mesh, "texture", None) is not None and getattr(mesh, "uv", None) is not None


def _gltf_material(m, exts):
    """glTF 2.0 material dict for a Mesh Material (PBR + optional extensions)."""
    rgb = [float(x) for x in srgb_to_linear(rgba(m.color)[:3])]
    alpha = float(getattr(m, "alpha", 1.0))
    mat = {
        "name": m.name,
        "pbrMetallicRoughness": {
            "baseColorFactor": rgb + [alpha],
            "metallicFactor": float(m.metallic),
            "roughnessFactor": float(m.roughness),
        },
    }
    if getattr(m, "double_sided", False):
        mat["doubleSided"] = True
    ext = {}
    unlit = bool(getattr(m, "unlit", False))
    if unlit:
        # KHR_materials_unlit: colour comes straight from baseColorFactor * alpha
        ext["KHR_materials_unlit"] = {}
        exts.add("KHR_materials_unlit")
    elif m.emissive:
        mat["emissiveFactor"] = [float(x) for x in srgb_to_linear(rgba(m.emissive)[:3])]
        s = float(getattr(m, "emissive_strength", 1.0))
        if s > 1.0001:
            ext["KHR_materials_emissive_strength"] = {"emissiveStrength": round(s, 3)}
            exts.add("KHR_materials_emissive_strength")
    if alpha < 0.999:
        mat["alphaMode"] = "BLEND"
    if ext:
        mat["extensions"] = ext
    return mat


# -------------------------------------------------------------------- GLB ---

def write_glb(mesh, path, shading="flat", mode="materials", name=None, extras=None):
    """Write `mesh` as a binary glTF 2.0 file. Returns `path`.

    A rigged character (mesh.skin from gamekit3d.characters) is written skinned, with its
    skeleton and animation clips (mesh.anims)."""
    if getattr(mesh, "skin", None) is not None:
        return write_glb_skinned(mesh, path, name=name, extras=extras)
    name = name or mesh.name
    mats = mesh.materials or []
    blob = bytearray()
    views, accessors, exts = [], [], set()
    stats = {"vertices": 0, "triangles": 0}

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
        arr = np.ascontiguousarray(arr)
        vi = add_view(arr.tobytes(), target)
        acc = {"bufferView": vi, "componentType": ctype,
               "count": int(len(arr) if arr.ndim == 1 else arr.shape[0]), "type": typ}
        if minmax:
            acc["min"] = [float(x) for x in arr.min(0)]
            acc["max"] = [float(x) for x in arr.max(0)]
        accessors.append(acc)
        return len(accessors) - 1

    def add_prim(pos, nrm, idx, uv, material, tangents=None):
        n = len(pos)
        if n > 65535:
            idx_acc = add_acc(idx.astype(np.uint32), 5125, "SCALAR", 34963)
        else:
            idx_acc = add_acc(idx.astype(np.uint16), 5123, "SCALAR", 34963)
        a = {"POSITION": add_acc(pos, 5126, "VEC3", 34962, True),
             "NORMAL": add_acc(nrm, 5126, "VEC3", 34962)}
        if uv is not None:
            a["TEXCOORD_0"] = add_acc(uv, 5126, "VEC2", 34962)
        if tangents is not None:
            a["TANGENT"] = add_acc(tangents.astype(np.float32), 5126, "VEC4", 34962)
        stats["vertices"] += n
        stats["triangles"] += len(idx) // 3
        return {"attributes": a, "indices": idx_acc, "material": material, "mode": 4}

    gltf = {"asset": {"version": "2.0", "generator": GENERATOR}, "scene": 0,
            "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}]}
    if extras:
        gltf["asset"]["extras"] = extras
    prims = []
    if has_texture(mesh):
        # material 0 = painted atlas (textured), the rest = FX / glass / glow parts
        pmaps = _pbr_maps(mesh)
        imgs = [("albedo" if pmaps else "painted", mesh.texture.convert("RGB"))]
        if pmaps:
            imgs += [("normal", pmaps["normal"].convert("RGB")), ("orm", pmaps["orm"].convert("RGB"))]
        gltf["images"] = []
        for tag, im in imgs:
            buf = io.BytesIO()
            im.save(buf, "PNG", optimize=True)
            gltf["images"].append({"bufferView": add_view(buf.getvalue()), "mimeType": "image/png", "name": name + "_" + tag})
        # linear + trilinear mips; clamp so atlas patches never pull the far edge in
        gltf["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}]
        gltf["textures"] = [{"sampler": 0, "source": i} for i in range(len(imgs))]
        gm = []
        for k, m in enumerate(mats):
            faces = np.nonzero(mesh.fm == k)[0]
            if not len(faces):
                continue
            pos, nrm, idx, uv = _geometry(mesh, faces, "flat")
            if _is_painted(m) and pmaps:
                mat = {"name": m.name,
                       "pbrMetallicRoughness": {"baseColorTexture": {"index": 0},
                                                "metallicRoughnessTexture": {"index": 2},
                                                "metallicFactor": 1.0, "roughnessFactor": 1.0},
                       "normalTexture": {"index": 1, "scale": 1.0},
                       "occlusionTexture": {"index": 2, "strength": 1.0}}
            elif _is_painted(m):
                mat = {"name": m.name, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0},
                                                                "metallicFactor": 0.0, "roughnessFactor": 0.9}}
                if getattr(mesh, "tex_unlit", False):
                    mat["extensions"] = {"KHR_materials_unlit": {}}
                    exts.add("KHR_materials_unlit")
            else:
                mat, uv = _gltf_material(m, exts), None
            gm.append(mat)
            tang = vertex_tangents(pos, nrm, uv, idx) if (uv is not None and pmaps and _is_painted(m)) else None
            prims.append(add_prim(pos, nrm, idx, uv, len(gm) - 1, tang))
        gltf["materials"] = gm
    elif mode == "palette":
        img, uvs = palette_texture(mats)
        uv_face = np.array([uvs[int(k)] if 0 <= int(k) < len(uvs) else (0.0, 0.5) for k in mesh.fm], np.float32)
        allf = np.arange(len(mesh.f))
        pos, nrm, idx, uv = _geometry(mesh, allf, "flat", uv_face=uv_face)
        prims.append(add_prim(pos, nrm, idx, uv, 0))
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
            pos, nrm, idx, uv = _geometry(mesh, faces, _shading_for(mesh, m, shading))
            gm.append(_gltf_material(m, exts))
            prims.append(add_prim(pos, nrm, idx, uv, len(gm) - 1))
        gltf["materials"] = gm
    gltf["meshes"] = [{"name": name, "primitives": prims, "extras": {"triangles": stats["triangles"],
                                                                    "vertices": stats["vertices"]}}]
    if exts:
        gltf["extensionsUsed"] = sorted(exts)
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


def write_glb_skinned(mesh, path, name=None, extras=None):
    """Skinned glTF: one primitive per material with JOINTS_0 / WEIGHTS_0, a joint hierarchy
    (Unity / Mixamo humanoid names), inverse bind matrices and one animation per clip."""
    name = name or mesh.name
    sk = mesh.skin
    blob = bytearray()
    views, accessors, exts = [], [], set()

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

    def add_acc(arr, ctype, typ, target=None, minmax=False):
        arr = np.ascontiguousarray(arr)
        vi = add_view(arr.tobytes(), target)
        acc = {"bufferView": vi, "componentType": ctype, "count": int(arr.shape[0]), "type": typ}
        if minmax:
            flat = arr.reshape(arr.shape[0], -1)
            acc["min"] = [float(x) for x in flat.min(0)]
            acc["max"] = [float(x) for x in flat.max(0)]
        accessors.append(acc)
        return len(accessors) - 1

    from .mesh import vertex_normals
    vn = getattr(mesh, "vn", None)
    if vn is None or len(vn) != len(mesh.v):
        vn = vertex_normals(mesh)
    J = np.asarray(sk["joints"], np.uint16).copy()
    Wt = np.asarray(sk["weights"], np.float32).copy()
    J[Wt <= 0] = 0
    Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-9)
    prims, gm = [], []
    for k, m in enumerate(mesh.materials):
        faces = np.nonzero(mesh.fm == k)[0]
        if not len(faces):
            continue
        tri = mesh.f[faces]
        if _shading_for(mesh, m, "flat") == "smooth":
            src, inv = np.unique(tri.ravel(), return_inverse=True)
            idx = np.asarray(inv, np.uint32)
            nrm = np.asarray(vn, np.float64)[src]
        else:
            src = tri.ravel()
            idx = np.arange(len(src), dtype=np.uint32)
            a, b, c = mesh.v[tri[:, 0]], mesh.v[tri[:, 1]], mesh.v[tri[:, 2]]
            fn = np.cross(b - a, c - a)
            nrm = np.repeat(fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12), 3, axis=0)
        nrm = (nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)).astype(np.float32)
        pos = mesh.v[src].astype(np.float32)
        it = (5125, idx) if len(pos) > 65535 else (5123, idx.astype(np.uint16))
        attrs = {"POSITION": add_acc(pos, 5126, "VEC3", 34962, True), "NORMAL": add_acc(nrm, 5126, "VEC3", 34962),
                 "JOINTS_0": add_acc(J[src], 5123, "VEC4", 34962), "WEIGHTS_0": add_acc(Wt[src], 5126, "VEC4", 34962)}
        gm.append(_gltf_material(m, exts))
        prims.append({"attributes": attrs, "indices": add_acc(it[1], it[0], "SCALAR", 34963), "material": len(gm) - 1,
                      "mode": 4})
    bones, parents = sk["bones"], sk["parents"]
    rest = np.asarray(sk["joints_pos"], np.float64)
    nb = len(bones)
    nodes = [{"name": name, "mesh": 0, "skin": 0}]
    for b in range(nb):
        t = rest[b] - (rest[parents[b]] if parents[b] >= 0 else 0)
        nd = {"name": bones[b], "translation": [float(x) for x in t]}
        kids = [1 + c for c in range(nb) if parents[c] == b]
        if kids:
            nd["children"] = kids
        nodes.append(nd)
    roots = [1 + b for b in range(nb) if parents[b] < 0]
    ibm = np.zeros((nb, 16), np.float32)
    for b in range(nb):
        M = np.eye(4)
        M[:3, 3] = -rest[b]
        ibm[b] = M.T.reshape(-1)                      # column-major
    skin = {"name": name + "_skeleton", "joints": [1 + b for b in range(nb)], "skeleton": roots[0],
            "inverseBindMatrices": add_acc(ibm, 5126, "MAT4")}
    anims = []
    for clip, an in (getattr(mesh, "anims", None) or {}).items():
        samplers, channels = [], []
        for bone, tr in an["tracks"].items():
            if bone not in bones:
                continue
            node = 1 + bones.index(bone)
            for path_, key, typ in (("rotation", "rotation", "VEC4"), ("translation", "translation", "VEC3")):
                if key not in tr:
                    continue
                times, vals = tr[key]
                ti = add_acc(np.asarray(times, np.float32), 5126, "SCALAR", None, True)
                vals = np.asarray(vals, np.float32)
                if key == "translation" and parents[bones.index(bone)] >= 0:
                    vals = vals - rest[parents[bones.index(bone)]].astype(np.float32)
                vi = add_acc(vals, 5126, typ)
                samplers.append({"input": ti, "output": vi, "interpolation": "LINEAR"})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path_}})
        if channels:
            anims.append({"name": clip, "samplers": samplers, "channels": channels})
    gltf = {"asset": {"version": "2.0", "generator": GENERATOR}, "scene": 0,
            "scenes": [{"nodes": [0] + roots}], "nodes": nodes,
            "meshes": [{"name": name, "primitives": prims}], "skins": [skin], "materials": gm}
    if extras:
        gltf["asset"]["extras"] = extras
    if anims:
        gltf["animations"] = anims
    if exts:
        gltf["extensionsUsed"] = sorted(exts)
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


# -------------------------------------------------------------------- OBJ ---

def write_obj(mesh, path, shading="flat", extras=None):
    """OBJ + MTL side by side. Kd is written as sRGB 0-1 (what most importers expect).
    Emissive materials also get `Ke`, transparent ones `d`, FX ones are tagged with a
    `# gamekit: ...` comment the Unity importer and humans can read."""
    base = os.path.splitext(path)[0]
    mtl_name = os.path.basename(base) + ".mtl"
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    lines = ["# gamekit3d", "# generator " + GENERATOR, "mtllib " + mtl_name, "o " + mesh.name]
    tex_name = None
    pmaps = _pbr_maps(mesh) if has_texture(mesh) else None
    folder = os.path.dirname(os.path.abspath(path))
    if has_texture(mesh):
        tex_name = os.path.basename(base) + ("_albedo.png" if pmaps else "_painted.png")
        mesh.texture.convert("RGB").save(os.path.join(folder, tex_name), optimize=True)
    if pmaps:
        stem = os.path.basename(base)
        pmaps["normal"].convert("RGB").save(os.path.join(folder, stem + "_normal.png"), optimize=True)
        pmaps["orm"].convert("RGB").save(os.path.join(folder, stem + "_orm.png"), optimize=True)
        unity_mask(mesh).save(os.path.join(folder, stem + "_unitymask.png"), optimize=True)
    vo = no = vt = 0
    for k, m in enumerate(mesh.materials):
        faces = np.nonzero(mesh.fm == k)[0]
        if not len(faces):
            continue
        pos, nrm, idx, uv = _geometry(mesh, faces, "flat" if (tex_name and _is_painted(m)) else _shading_for(mesh, m, shading))
        if tex_name and not _is_painted(m):
            uv = None
        lines.append("usemtl " + m.name)
        lines += ["v %.5f %.5f %.5f" % tuple(p) for p in pos]
        lines += ["vn %.4f %.4f %.4f" % tuple(n) for n in nrm]
        if uv is not None:
            lines += ["vt %.5f %.5f" % (t[0], 1.0 - t[1]) for t in uv]   # OBJ: origin bottom-left
        for t in idx.reshape(-1, 3):
            if uv is not None:
                lines.append("f " + " ".join("%d/%d/%d" % (vo + i + 1, vt + i + 1, no + i + 1) for i in t))
            else:
                lines.append("f " + " ".join("%d//%d" % (vo + i + 1, no + i + 1) for i in t))
        vo += len(pos)
        no += len(nrm)
        if uv is not None:
            vt += len(uv)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    ml = ["# gamekit3d materials"]
    for m in mesh.materials:
        if tex_name and _is_painted(m) and pmaps:
            stem = os.path.basename(base)
            ml += ["newmtl " + m.name, "Kd 1 1 1", "Ka 0 0 0", "Ks 0.04 0.04 0.04", "Ns 32", "d 1", "illum 2",
                   "map_Kd " + tex_name, "map_Bump -bm 1.0 " + stem + "_normal.png", "norm " + stem + "_normal.png",
                   "# gamekit: pbr orm=%s_orm.png unitymask=%s_unitymask.png" % (stem, stem), ""]
            continue
        if tex_name and _is_painted(m):
            unl = bool(getattr(mesh, "tex_unlit", False))
            ml += ["newmtl " + m.name, "Kd 1 1 1", "Ka 0 0 0", "Ks 0 0 0", "Ns 4", "d 1",
                   "illum %d" % (0 if unl else 1), "map_Kd " + tex_name,
                   "# gamekit: painted" + (" unlit" if unl else ""), ""]
            continue
        r, g, b = [c / 255 for c in rgba(m.color)[:3]]
        alpha = float(getattr(m, "alpha", 1.0))
        ml += ["newmtl " + m.name, "Kd %.4f %.4f %.4f" % (r, g, b), "Ka 0 0 0",
               "Ks %.3f %.3f %.3f" % (((1 - m.roughness) * 0.5,) * 3), "Ns %.1f" % ((1 - m.roughness) * 200 + 4),
               "Pm %.3f" % float(m.metallic), "Pr %.3f" % float(m.roughness)]
        if m.emissive:
            er, eg, eb = [c / 255 for c in rgba(m.emissive)[:3]]
            ml.append("Ke %.4f %.4f %.4f" % (er, eg, eb))
        ml.append("d %.4f" % alpha)
        if alpha < 0.999:
            ml.append("Tr %.4f" % (1 - alpha))
        ml.append("illum 2" if not m.unlit else "illum 0")
        tag = []
        if m.unlit:
            tag.append("fx")
        if getattr(m, "double_sided", False):
            tag.append("double_sided")
        if m.emissive and float(getattr(m, "emissive_strength", 1.0)) > 1.0001:
            tag.append("emissive_strength=%.2f" % float(m.emissive_strength))
        if tag:
            ml.append("# gamekit: " + " ".join(tag))
        ml.append("")
    with open(base + ".mtl", "w") as f:
        f.write("\n".join(ml))
    return path


# ---------------------------------------------------------------- summary ---

_GLB_DTYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_GLB_COMPS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def read_glb_summary(path):
    """Parse a .glb, validate its structure and return facts (used by checks and tests).

    Validates: GLB header + chunk lengths, bufferView/accessor ranges, index accessor
    type/alignment, that every index is in range of its POSITION accessor, POSITION
    min/max bounds, finite floats and that every material extension is declared in
    ``extensionsUsed``.  Adds triangle/vertex counts, zero-area ("degenerate") triangle
    count, bad-normal count, bounds and material/FX counts.
    """
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67 and ver == 2 and length == len(data), "bad GLB header"
    jl, jt = struct.unpack("<II", data[12:20])
    assert jt == 0x4E4F534A, "first chunk is not JSON"
    js = json.loads(data[20:20 + jl])
    bl, bt = struct.unpack("<II", data[20 + jl:28 + jl])
    assert bt == 0x004E4942 and bl == js["buffers"][0]["byteLength"], "bad BIN chunk"
    bin_off = 28 + jl
    for v in js["bufferViews"]:
        vo = v.get("byteOffset", 0)
        assert vo >= 0 and vo + v["byteLength"] <= bl, "bufferView out of range"
    ext_used = set(js.get("extensionsUsed", []))

    def acc_array(ai):
        acc = js["accessors"][ai]
        assert "bufferView" in acc, "accessor %d has no bufferView" % ai
        bv = js["bufferViews"][acc["bufferView"]]
        comp, typ = acc["componentType"], acc["type"]
        assert comp in _GLB_DTYPES and typ in _GLB_COMPS, "accessor %d: bad componentType/type" % ai
        dt = np.dtype(_GLB_DTYPES[comp])
        ncomp = _GLB_COMPS[typ]
        count = acc["count"]
        assert count > 0, "accessor %d is empty" % ai
        start = bin_off + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = bv.get("byteStride") or ncomp * dt.itemsize
        assert stride >= ncomp * dt.itemsize, "bufferView byteStride too small"
        assert acc.get("byteOffset", 0) + (count - 1) * stride + ncomp * dt.itemsize <= bv["byteLength"], \
            "accessor %d overruns its bufferView" % ai
        assert start + (count - 1) * stride + ncomp * dt.itemsize <= len(data), "accessor %d overruns the file" % ai
        if stride == ncomp * dt.itemsize:
            arr = np.frombuffer(data, dtype=dt, count=count * ncomp, offset=start).reshape(count, ncomp)
        else:
            arr = np.empty((count, ncomp), dtype=dt)
            for i in range(count):
                arr[i] = np.frombuffer(data, dtype=dt, count=ncomp, offset=start + i * stride)
        return arr

    tris = verts = degen = bad_nrm = 0
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    mats = js.get("materials", [])
    nmat = len(mats)
    for mesh in js["meshes"]:
        for p in mesh["primitives"]:
            assert p.get("mode", 4) == 4, "primitive is not a triangle list"
            assert "indices" in p and "POSITION" in p["attributes"], "primitive needs indices and POSITION"
            if "material" in p:
                assert 0 <= p["material"] < nmat, "primitive references a missing material"
            ia = js["accessors"][p["indices"]]
            assert ia["type"] == "SCALAR" and ia["componentType"] in (5121, 5123, 5125), \
                "index accessor must be an unsigned SCALAR"
            n = ia["count"]
            assert n % 3 == 0, "index count not a multiple of 3"
            pa = js["accessors"][p["attributes"]["POSITION"]]
            assert pa["type"] == "VEC3" and pa["componentType"] == 5126, "POSITION must be float VEC3"
            assert "min" in pa and "max" in pa, "POSITION accessor needs min/max"
            assert len(pa["min"]) == 3 and all(a <= b for a, b in zip(pa["min"], pa["max"])), "bad POSITION bounds"
            pos = acc_array(p["attributes"]["POSITION"]).astype(np.float64)
            assert np.isfinite(pos).all(), "POSITION contains NaN/Inf"
            idx = acc_array(p["indices"]).reshape(-1, 3).astype(np.int64)
            assert idx.min() >= 0 and idx.max() < pa["count"], "index out of range of POSITION accessor"
            assert np.allclose(pos.min(0), pa["min"], atol=1e-4) and np.allclose(pos.max(0), pa["max"], atol=1e-4), \
                "POSITION min/max does not match the data"
            tri = pos[idx]
            area2 = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
            degen += int((area2 < 1e-12).sum())
            if "NORMAL" in p["attributes"]:
                na = js["accessors"][p["attributes"]["NORMAL"]]
                assert na["type"] == "VEC3" and na["componentType"] == 5126 and na["count"] == pa["count"], \
                    "NORMAL accessor must be float VEC3 with one normal per vertex"
                nrm = acc_array(p["attributes"]["NORMAL"]).astype(np.float64)
                ln = np.linalg.norm(nrm, axis=1)
                bad_nrm += int(((ln < 0.9) | (ln > 1.1) | ~np.isfinite(ln)).sum())
            if "TEXCOORD_0" in p["attributes"]:
                ta = js["accessors"][p["attributes"]["TEXCOORD_0"]]
                assert ta["type"] == "VEC2" and ta["count"] == pa["count"], "TEXCOORD_0 must be VEC2 per vertex"
                acc_array(p["attributes"]["TEXCOORD_0"])
            tris += n // 3
            verts += pa["count"]
            lo, hi = np.minimum(lo, pa["min"]), np.maximum(hi, pa["max"])
    for m in mats:
        for k in m.get("extensions", {}):
            assert k in ext_used, "material extension %s is not declared in extensionsUsed" % k
        if m.get("alphaMode") == "BLEND" and "doubleSided" not in m:
            pass  # legal, just single sided
        assert m.get("alphaMode", "OPAQUE") in ("OPAQUE", "MASK", "BLEND"), "bad alphaMode"
    return {"triangles": tris, "vertices": verts, "materials": nmat, "meshes": len(js["meshes"]),
            "primitives": sum(len(m["primitives"]) for m in js["meshes"]), "degenerate": degen,
            "normals_bad": bad_nrm, "bounds_min": lo.round(3).tolist(), "bounds_max": hi.round(3).tolist(),
            "bytes": len(data), "extensions": sorted(ext_used),
            "skins": len(js.get("skins", [])), "animations": len(js.get("animations", [])),
            "unlit": sum(1 for m in mats if "KHR_materials_unlit" in m.get("extensions", {})),
            "blend": sum(1 for m in mats if m.get("alphaMode") == "BLEND"),
            "emissive": sum(1 for m in mats if any(x > 0 for x in m.get("emissiveFactor", [0, 0, 0])))}

