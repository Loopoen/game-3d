#!/usr/bin/env python3
"""Thu vien dung hinh 3D va xuat glTF 2.0 Binary (.glb) dung chung (pure Python: numpy + PIL)."""
import json
import math
import os
import struct
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX_DIR = os.path.join(ROOT, "Assets", "Textures")
MODELS_DIR = os.path.join(ROOT, "Assets", "Models")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


def pnoise(h, w, cy, cx, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((cy, cx), dtype=np.float32)
    ys = np.linspace(0, cy, h, endpoint=False, dtype=np.float32)
    xs = np.linspace(0, cx, w, endpoint=False, dtype=np.float32)
    y0 = np.floor(ys).astype(int)
    ty = ys - y0
    ty = ty * ty * (3 - 2 * ty)
    y1 = (y0 + 1) % cy
    y0 %= cy
    x0 = np.floor(xs).astype(int)
    tx = xs - x0
    tx = tx * tx * (3 - 2 * tx)
    x1 = (x0 + 1) % cx
    x0 %= cx
    a = g[np.ix_(y0, x0)]
    b = g[np.ix_(y0, x1)]
    c = g[np.ix_(y1, x0)]
    d = g[np.ix_(y1, x1)]
    TX = tx[None, :]
    TY = ty[:, None]
    return a * (1 - TX) * (1 - TY) + b * TX * (1 - TY) + c * (1 - TX) * TY + d * TX * TY


def fbm(h, w, by, bx, octs, seed, persist=0.5):
    out = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    tot = 0.0
    for i in range(octs):
        out += amp * pnoise(h, w, max(1, by * (2 ** i)), max(1, bx * (2 ** i)), seed + 19 * i)
        tot += amp
        amp *= persist
    return out / tot


def rot_matrix(rx=0.0, ry=0.0, rz=0.0):
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float64)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float64)
    return Ry @ Rx @ Rz


def basis_from_y_axis(d):
    """Tao ma tran xoay 3x3 dua truc +Y cuc bo trung voi vector d."""
    y_ax = np.asarray(d, dtype=np.float64)
    ln = np.linalg.norm(y_ax)
    if ln < 1e-9:
        return np.eye(3, dtype=np.float64)
    y_ax /= ln
    up = np.array([0.0, 0.0, 1.0]) if abs(y_ax[1]) > 0.92 else np.array([0.0, 1.0, 0.0])
    x_ax = np.cross(up, y_ax)
    x_ax /= (np.linalg.norm(x_ax) + 1e-12)
    z_ax = np.cross(x_ax, y_ax)
    return np.column_stack([x_ax, y_ax, z_ax])


class PrimAccumulator:
    def __init__(self):
        self.pos = []
        self.nrm = []
        self.uv = []
        self.idx = []
        self.vcount = 0

    def add_quad(self, p0, p1, p2, p3, uv0=(0, 1), uv1=(1, 1), uv2=(1, 0), uv3=(0, 0), normal=None):
        p0 = np.asarray(p0, dtype=np.float64)
        p1 = np.asarray(p1, dtype=np.float64)
        p2 = np.asarray(p2, dtype=np.float64)
        p3 = np.asarray(p3, dtype=np.float64)
        if normal is None:
            n = np.cross(p1 - p0, p2 - p0)
            ln = np.linalg.norm(n)
            n = n / ln if ln > 1e-12 else np.array([0.0, 1.0, 0.0])
        else:
            n = np.asarray(normal, dtype=np.float64)
            n = n / (np.linalg.norm(n) + 1e-12)
        if np.dot(np.cross(p1 - p0, p2 - p0), n) < 0:
            p1, p3 = p3, p1
            uv1, uv3 = uv3, uv1
        b = self.vcount
        self.pos.extend([p0, p1, p2, p3])
        self.nrm.extend([n, n, n, n])
        self.uv.extend([uv0, uv1, uv2, uv3])
        self.idx.extend([b, b + 1, b + 2, b, b + 2, b + 3])
        self.vcount += 4

    def add_tri(self, p0, p1, p2, uv0=(0, 1), uv1=(1, 1), uv2=(0.5, 0), normal=None):
        p0 = np.asarray(p0, dtype=np.float64)
        p1 = np.asarray(p1, dtype=np.float64)
        p2 = np.asarray(p2, dtype=np.float64)
        if normal is None:
            n = np.cross(p1 - p0, p2 - p0)
            ln = np.linalg.norm(n)
            n = n / ln if ln > 1e-12 else np.array([0.0, 1.0, 0.0])
        else:
            n = np.asarray(normal, dtype=np.float64)
            n = n / (np.linalg.norm(n) + 1e-12)
        if np.dot(np.cross(p1 - p0, p2 - p0), n) < 0:
            p1, p2 = p2, p1
            uv1, uv2 = uv2, uv1
        b = self.vcount
        self.pos.extend([p0, p1, p2])
        self.nrm.extend([n, n, n])
        self.uv.extend([uv0, uv1, uv2])
        self.idx.extend([b, b + 1, b + 2])
        self.vcount += 3

    def add_raw(self, positions, normals, uvs, indices):
        b = self.vcount
        self.pos.extend(positions)
        self.nrm.extend(normals)
        self.uv.extend(uvs)
        self.idx.extend([b + int(i) for i in indices])
        self.vcount += len(positions)


class MeshGroup:
    def __init__(self, name, origin=(0.0, 0.0, 0.0)):
        self.name = name
        self.origin = np.asarray(origin, dtype=np.float64)
        self.prims = {}

    def prim(self, mat_name) -> PrimAccumulator:
        if mat_name not in self.prims:
            self.prims[mat_name] = PrimAccumulator()
        return self.prims[mat_name]

    def _to_local(self, p):
        return np.asarray(p, dtype=np.float64) - self.origin

    def box(self, mat, size, pos, rot=(0.0, 0.0, 0.0), tile=1.5, R_override=None):
        sx, sy, sz = size
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        R = R_override if R_override is not None else rot_matrix(*rot)
        c = np.asarray(pos, dtype=np.float64) - self.origin
        pr = self.prim(mat)
        faces = [
            ((0, 0, 1), [(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], sx, sy),
            ((0, 0, -1), [(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)], sx, sy),
            ((1, 0, 0), [(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)], sz, sy),
            ((-1, 0, 0), [(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)], sz, sy),
            ((0, 1, 0), [(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)], sx, sz),
            ((0, -1, 0), [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], sx, sz),
        ]
        t = max(tile, 1e-4)
        for n_loc, pts, uw, uh in faces:
            n_w = R @ np.asarray(n_loc, dtype=np.float64)
            wpts = [c + R @ np.asarray(p, dtype=np.float64) for p in pts]
            u1, v1 = uw / t, uh / t
            pr.add_quad(wpts[0], wpts[1], wpts[2], wpts[3], (0.0, v1), (u1, v1), (u1, 0.0), (0.0, 0.0), n_w)

    def cyl(self, mat, r_bot, r_top, height, pos, rot=(0.0, 0.0, 0.0), segs=16, tile=1.0, caps=True, R_override=None):
        R = R_override if R_override is not None else rot_matrix(*rot)
        c = np.asarray(pos, dtype=np.float64) - self.origin
        hy = height * 0.5
        pr = self.prim(mat)
        positions, normals, uvs, indices = [], [], [], []
        slope_y = (r_bot - r_top) / max(height, 1e-6)
        circ = 2.0 * math.pi * max(0.5 * (r_bot + r_top), 0.05)
        for i in range(segs + 1):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            nl = np.array([ca, slope_y, sa], dtype=np.float64)
            nl /= (np.linalg.norm(nl) + 1e-12)
            nw = R @ nl
            p_b = c + R @ np.array([r_bot * ca, -hy, r_bot * sa], dtype=np.float64)
            p_t = c + R @ np.array([r_top * ca, hy, r_top * sa], dtype=np.float64)
            u = (i / segs) * (circ / max(tile, 1e-4))
            v = height / max(tile, 1e-4)
            positions.extend([p_b, p_t])
            normals.extend([nw, nw])
            uvs.extend([(u, v), (u, 0.0)])
        for i in range(segs):
            b0, b1 = 2 * i, 2 * (i + 1)
            indices.extend([b0, b0 + 1, b1 + 1, b0, b1 + 1, b1])
        pr.add_raw(positions, normals, uvs, indices)

        if caps:
            if r_top > 1e-5:
                nt = R @ np.array([0.0, 1.0, 0.0])
                ct = c + R @ np.array([0.0, hy, 0.0])
                for i in range(segs):
                    a0, a1 = 2.0 * math.pi * i / segs, 2.0 * math.pi * (i + 1) / segs
                    p1 = c + R @ np.array([r_top * math.cos(a0), hy, r_top * math.sin(a0)])
                    p2 = c + R @ np.array([r_top * math.cos(a1), hy, r_top * math.sin(a1)])
                    pr.add_tri(ct, p2, p1, (0.5, 0.5), (0.5 + 0.5 * math.cos(a1), 0.5 + 0.5 * math.sin(a1)),
                               (0.5 + 0.5 * math.cos(a0), 0.5 + 0.5 * math.sin(a0)), nt)
            if r_bot > 1e-5:
                nb = R @ np.array([0.0, -1.0, 0.0])
                cb = c + R @ np.array([0.0, -hy, 0.0])
                for i in range(segs):
                    a0, a1 = 2.0 * math.pi * i / segs, 2.0 * math.pi * (i + 1) / segs
                    p1 = c + R @ np.array([r_bot * math.cos(a0), -hy, r_bot * math.sin(a0)])
                    p2 = c + R @ np.array([r_bot * math.cos(a1), -hy, r_bot * math.sin(a1)])
                    pr.add_tri(cb, p1, p2, (0.5, 0.5), (0.5 + 0.5 * math.cos(a0), 0.5 + 0.5 * math.sin(a0)),
                               (0.5 + 0.5 * math.cos(a1), 0.5 + 0.5 * math.sin(a1)), nb)

    def limb(self, mat, p1, p2, r1, r2=None, segs=12, tile=0.6, caps=True):
        """Ong tru/non noi tu diem p1 den p2."""
        a = np.asarray(p1, dtype=np.float64)
        b = np.asarray(p2, dtype=np.float64)
        d = b - a
        L = float(np.linalg.norm(d))
        if L < 1e-6:
            return
        R = basis_from_y_axis(d)
        self.cyl(mat, r1, r1 if r2 is None else r2, L, 0.5 * (a + b), segs=segs, tile=tile, caps=caps, R_override=R)

    def ellipsoid(self, mat, radii, pos, rot=(0.0, 0.0, 0.0), segs=16, rings=10, tile=1.0, v_max=1.0):
        """Khoi cau / elip tron muot."""
        rx_s, ry_s, rz_s = radii
        R = rot_matrix(*rot)
        c = np.asarray(pos, dtype=np.float64) - self.origin
        pr = self.prim(mat)
        positions, normals, uvs, indices = [], [], [], []
        inv_r2 = np.array([1.0 / max(rx_s * rx_s, 1e-8), 1.0 / max(ry_s * ry_s, 1e-8), 1.0 / max(rz_s * rz_s, 1e-8)])
        for j in range(rings + 1):
            v = j / rings
            phi = math.pi * v * v_max  # 0 (dinh +Y) -> pi*v_max (v_max<1 = nua cau ho day)
            sp, cp = math.sin(phi), math.cos(phi)
            for i in range(segs + 1):
                u = i / segs
                th = 2.0 * math.pi * u
                ct, st = math.cos(th), math.sin(th)
                pl = np.array([rx_s * sp * ct, ry_s * cp, rz_s * sp * st], dtype=np.float64)
                nl = pl * inv_r2
                nl_norm = np.linalg.norm(nl)
                nl = nl / nl_norm if nl_norm > 1e-9 else np.array([0.0, 1.0, 0.0])
                positions.append(c + R @ pl)
                normals.append(R @ nl)
                uvs.append((u / max(tile, 1e-4), v / max(tile, 1e-4)))
        stride = segs + 1
        for j in range(rings):
            for i in range(segs):
                a = j * stride + i
                b = a + 1
                c0 = a + stride
                d0 = c0 + 1
                indices.extend([a, b, d0, a, d0, c0])
        pr.add_raw(positions, normals, uvs, indices)

    def torus(self, mat, major_r, minor_r, pos, rot=(0.0, 0.0, 0.0), major_segs=20, minor_segs=10, tile=0.5):
        """Vong xuyen (banh xe, vanh, tay nam) nam trong mat phang XZ cuc bo (truc Y)."""
        R = rot_matrix(*rot)
        c = np.asarray(pos, dtype=np.float64) - self.origin
        pr = self.prim(mat)
        positions, normals, uvs, indices = [], [], [], []
        for i in range(major_segs + 1):
            u = i / major_segs
            a = 2.0 * math.pi * u
            ca, sa = math.cos(a), math.sin(a)
            for j in range(minor_segs + 1):
                v = j / minor_segs
                b = 2.0 * math.pi * v
                cb, sb = math.cos(b), math.sin(b)
                rr = major_r + minor_r * cb
                pl = np.array([rr * ca, minor_r * sb, rr * sa], dtype=np.float64)
                nl = np.array([cb * ca, sb, cb * sa], dtype=np.float64)
                positions.append(c + R @ pl)
                normals.append(R @ nl)
                uvs.append((u * 2.0 * math.pi * major_r / max(tile, 1e-4), v * 2.0 * math.pi * minor_r / max(tile, 1e-4)))
        stride = minor_segs + 1
        for i in range(major_segs):
            for j in range(minor_segs):
                p0 = i * stride + j
                p1 = (i + 1) * stride + j
                p2 = p1 + 1
                p3 = p0 + 1
                indices.extend([p0, p3, p2, p0, p2, p1])
        pr.add_raw(positions, normals, uvs, indices)

    def quad_world(self, mat, p0, p1, p2, p3, uv0=(0, 1), uv1=(1, 1), uv2=(1, 0), uv3=(0, 0)):
        self.prim(mat).add_quad(
            self._to_local(p0), self._to_local(p1), self._to_local(p2), self._to_local(p3),
            uv0, uv1, uv2, uv3
        )

    def tri_world(self, mat, p0, p1, p2, uv0=(0, 1), uv1=(1, 1), uv2=(0.5, 0)):
        self.prim(mat).add_tri(self._to_local(p0), self._to_local(p1), self._to_local(p2), uv0, uv1, uv2)


class GLBBuilder:
    def __init__(self):
        self.materials = {}
        self.mat_order = []
        self.groups = []
        self.markers = []

    def add_mat(self, name, color=(1.0, 1.0, 1.0, 1.0), rough=0.85, metal=0.0, tex_file=None, emit=None, double_sided=False,
                alpha_mode=None, alpha_cutoff=0.5):
        if name not in self.materials:
            self.mat_order.append(name)
        self.materials[name] = {
            "name": name,
            "color": list(color) if len(color) == 4 else [color[0], color[1], color[2], 1.0],
            "rough": float(rough),
            "metal": float(metal),
            "tex_file": tex_file,
            "emit": list(emit) if emit is not None else None,
            "double_sided": bool(double_sided),
            "alpha_mode": alpha_mode,
            "alpha_cutoff": float(alpha_cutoff),
        }

    def new_group(self, name, origin=(0.0, 0.0, 0.0)) -> MeshGroup:
        g = MeshGroup(name, origin)
        self.groups.append(g)
        return g

    def add_marker(self, name, pos):
        self.markers.append((name, [float(pos[0]), float(pos[1]), float(pos[2])]))

    def export(self, filepath):
        bin_parts = []
        bin_len = 0

        def append_bin(raw_bytes):
            nonlocal bin_len
            pad = (4 - (len(raw_bytes) % 4)) % 4
            chunk = raw_bytes + (b"\x00" * pad)
            off = bin_len
            bin_parts.append(chunk)
            bin_len += len(chunk)
            return off, len(raw_bytes)

        buffer_views, accessors, images, textures, gltf_mats = [], [], [], [], []
        tex_cache = {}
        samplers = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]

        for mname in self.mat_order:
            md = self.materials[mname]
            pbr = {
                "baseColorFactor": md["color"],
                "metallicFactor": md["metal"],
                "roughnessFactor": md["rough"],
            }
            if md["tex_file"] is not None:
                tf = md["tex_file"]
                if tf not in tex_cache:
                    tpath = tf if os.path.isabs(tf) else os.path.join(TEX_DIR, tf)
                    with open(tpath, "rb") as f:
                        png_bytes = f.read()
                    boff, blen = append_bin(png_bytes)
                    bv_idx = len(buffer_views)
                    buffer_views.append({"buffer": 0, "byteOffset": boff, "byteLength": blen})
                    im_idx = len(images)
                    images.append({"bufferView": bv_idx, "mimeType": "image/png", "name": os.path.splitext(os.path.basename(tf))[0]})
                    tx_idx = len(textures)
                    textures.append({"sampler": 0, "source": im_idx})
                    tex_cache[tf] = tx_idx
                pbr["baseColorTexture"] = {"index": tex_cache[tf]}
            gm = {
                "name": mname,
                "pbrMetallicRoughness": pbr,
                "doubleSided": md["double_sided"],
            }
            if md["emit"] is not None:
                gm["emissiveFactor"] = md["emit"]
            if md.get("alpha_mode"):
                gm["alphaMode"] = md["alpha_mode"]
                gm["alphaCutoff"] = md["alpha_cutoff"]
            gltf_mats.append(gm)

        mat_index = {nm: i for i, nm in enumerate(self.mat_order)}
        meshes, nodes = [], []

        for g in self.groups:
            g_prims = []
            for mname, pa in g.prims.items():
                if pa.vcount == 0:
                    continue
                pos_arr = np.asarray(pa.pos, dtype="<f4")
                nrm_arr = np.asarray(pa.nrm, dtype="<f4")
                uv_arr = np.asarray(pa.uv, dtype="<f4")
                idx_arr = np.asarray(pa.idx, dtype="<u4")

                p_off, p_len = append_bin(pos_arr.tobytes())
                p_bv = len(buffer_views)
                buffer_views.append({"buffer": 0, "byteOffset": p_off, "byteLength": p_len, "target": 34962})
                p_acc = len(accessors)
                accessors.append({
                    "bufferView": p_bv, "componentType": 5126, "count": len(pos_arr), "type": "VEC3",
                    "min": pos_arr.min(axis=0).astype(float).tolist(),
                    "max": pos_arr.max(axis=0).astype(float).tolist(),
                })

                n_off, n_len = append_bin(nrm_arr.tobytes())
                n_bv = len(buffer_views)
                buffer_views.append({"buffer": 0, "byteOffset": n_off, "byteLength": n_len, "target": 34962})
                n_acc = len(accessors)
                accessors.append({"bufferView": n_bv, "componentType": 5126, "count": len(nrm_arr), "type": "VEC3"})

                u_off, u_len = append_bin(uv_arr.tobytes())
                u_bv = len(buffer_views)
                buffer_views.append({"buffer": 0, "byteOffset": u_off, "byteLength": u_len, "target": 34962})
                u_acc = len(accessors)
                accessors.append({"bufferView": u_bv, "componentType": 5126, "count": len(uv_arr), "type": "VEC2"})

                i_off, i_len = append_bin(idx_arr.tobytes())
                i_bv = len(buffer_views)
                buffer_views.append({"buffer": 0, "byteOffset": i_off, "byteLength": i_len, "target": 34963})
                i_acc = len(accessors)
                accessors.append({"bufferView": i_bv, "componentType": 5125, "count": len(idx_arr), "type": "SCALAR"})

                g_prims.append({
                    "attributes": {"POSITION": p_acc, "NORMAL": n_acc, "TEXCOORD_0": u_acc},
                    "indices": i_acc,
                    "material": mat_index[mname],
                })
            if not g_prims:
                continue
            m_idx = len(meshes)
            meshes.append({"name": g.name, "primitives": g_prims})
            nd = {"name": g.name, "mesh": m_idx}
            if np.linalg.norm(g.origin) > 1e-7:
                nd["translation"] = g.origin.astype(float).tolist()
            nodes.append(nd)

        for mk_name, mk_pos in self.markers:
            nodes.append({"name": mk_name, "translation": mk_pos})

        gltf = {
            "asset": {"version": "2.0", "generator": "glb_kit.py"},
            "scene": 0,
            "scenes": [{"name": "Scene", "nodes": list(range(len(nodes)))}],
            "nodes": nodes,
            "meshes": meshes,
            "materials": gltf_mats,
            "accessors": accessors,
            "bufferViews": buffer_views,
            "buffers": [{"byteLength": bin_len}],
        }
        if textures:
            gltf["samplers"] = samplers
            gltf["images"] = images
            gltf["textures"] = textures

        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        j_pad = (4 - (len(json_bytes) % 4)) % 4
        json_chunk = json_bytes + (b" " * j_pad)
        bin_chunk = b"".join(bin_parts)

        total_len = 12 + 8 + len(json_chunk) + 8 + len(bin_chunk)
        with open(filepath, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total_len))
            f.write(struct.pack("<II", len(json_chunk), 0x4E4F534A))
            f.write(json_chunk)
            f.write(struct.pack("<II", len(bin_chunk), 0x004E4942))
            f.write(bin_chunk)
        print(f"EXPORTED {filepath} ({total_len / 1024:.1f} KB, {len(nodes)} nodes, {len(meshes)} meshes)")
