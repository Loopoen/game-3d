#!/usr/bin/env python3
"""Tao model 3D glTF 2.0 Binary (Assets/Models/house_3gian.glb) bang pure Python (glb_kit):
Khuon vien nha go 3 gian voi hanh lang 3 phong ngu theo dung thu tu:
  1) Phong ngu cua ba me (tam khoa o Chuong 1, co o khoa dong)
  2) Phong ngu cua minh - Hanh (mo/dong tu do, co ke hanh ly, non bao hiem, dien thoai, vi tien)
  3) Phong ngu cua anh trai - anh Quy (bi khoa chot sat ngoai)
+ Gian Phong Khach & Ban Tho Gia Tien
+ Gian Bep & Phong An (co cho rua chen khep kin khong thieu goc, ban an, long ban, bep cui, chan bat)
+ Nha Ve Sinh khep kin
+ Cong san 2 canh ban le mo/dong duoc (DoorGateL, DoorGateR, GateLatch).
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from glb_kit import GLBBuilder, TEX_DIR, MODELS_DIR, fbm

OUT_GLB = os.path.join(MODELS_DIR, "house_3gian.glb")


def ensure_custom_textures():
    h = w = 512
    rng = np.random.default_rng(403)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    p_dirt = os.path.join(TEX_DIR, "tex_dirt_path.png")
    if not os.path.exists(p_dirt):
        n1 = fbm(h, w, 6, 6, 5, 401)
        n2 = fbm(h, w, 24, 24, 3, 402)
        gr = rng.normal(0, 0.03, (h, w)).astype(np.float32)
        u = xx / w
        base = 0.42 + 0.16 * (n1 - 0.5) + 0.08 * (n2 - 0.5) + gr
        soil = np.dstack([base * 1.05, base * 0.80, base * 0.52])
        rut = np.exp(-((u - 0.36) / 0.10) ** 2) + np.exp(-((u - 0.64) / 0.10) ** 2)
        soil = soil * (1.0 - 0.12 * rut[..., None]) + np.array([0.48, 0.37, 0.24])[None, None, :] * (0.14 * rut[..., None])
        edge = np.clip((np.abs(u - 0.5) - 0.34) / 0.16, 0.0, 1.0)
        grass_mask = np.clip(edge * (0.65 + 0.7 * fbm(h, w, 10, 10, 4, 405)), 0.0, 1.0)
        grass_col = np.array([0.16, 0.24, 0.10], dtype=np.float32)[None, None, :]
        arr = soil * (1.0 - grass_mask[..., None]) + grass_col * grass_mask[..., None]
        Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p_dirt)

    p_dwood = os.path.join(TEX_DIR, "tex_dark_wood.png")
    if not os.path.exists(p_dwood):
        g1 = fbm(h, w, 3, 72, 5, 501)
        g2 = fbm(h, w, 32, 6, 3, 502)
        ring = 0.5 + 0.5 * np.sin((xx / w * 14.0 + g1 * 4.5) * np.pi)
        base_w = 0.24 + 0.11 * (g1 - 0.5) + 0.05 * (ring - 0.5) + 0.03 * (g2 - 0.5)
        planks = 6
        pw = w / planks
        pi = np.floor(xx / pw).astype(int) % planks
        pv = rng.uniform(-0.025, 0.025, planks).astype(np.float32)
        arr_w = np.dstack([base_w * 1.18, base_w * 0.66, base_w * 0.38]) * (1.0 + pv[pi])[..., None]
        arr_w[(xx % pw) < 2.5] *= 0.55
        Image.fromarray((np.clip(arr_w, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p_dwood)

    p_ctile = os.path.join(TEX_DIR, "tex_courtyard_tile.png")
    if not os.path.exists(p_ctile):
        cs = 64
        ix, iy = np.floor(xx / cs).astype(int), np.floor(yy / cs).astype(int)
        fx, fy = xx % cs, yy % cs
        tv = rng.uniform(-0.06, 0.06, (8, 8)).astype(np.float32)
        tone = 0.52 + tv[iy % 8, ix % 8] + 0.10 * (fbm(h, w, 10, 10, 4, 601) - 0.5)
        arr_c = np.dstack([tone * 1.12, tone * 0.52, tone * 0.36])
        arr_c[(fx < 3.0) | (fy < 3.0)] = np.array([0.24, 0.25, 0.19], dtype=np.float32)
        moss = np.clip((fbm(h, w, 5, 5, 4, 605) - 0.58) * 5.0, 0.0, 1.0)
        arr_c = arr_c * (1.0 - 0.42 * moss[..., None]) + np.array([0.20, 0.27, 0.15])[None, None, :] * (0.42 * moss[..., None])
        Image.fromarray((np.clip(arr_c, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p_ctile)

    p_hp = os.path.join(TEX_DIR, "tex_hoanh_phi.png")
    if not os.path.exists(p_hp):
        im = Image.new("RGB", (512, 192), (96, 16, 14))
        dr = ImageDraw.Draw(im)
        dr.rectangle([6, 6, 505, 185], outline=(212, 168, 62), width=8)
        dr.rectangle([18, 18, 493, 173], outline=(180, 138, 44), width=3)
        for cx_p in (136, 256, 376):
            dr.ellipse([cx_p - 42, 54, cx_p + 42, 138], outline=(226, 182, 74), width=4)
            dr.rectangle([cx_p - 22, 74, cx_p + 22, 118], outline=(235, 195, 88), width=4)
            dr.line([cx_p, 62, cx_p, 130], fill=(235, 195, 88), width=4)
            dr.line([cx_p - 28, 96, cx_p + 28, 96], fill=(235, 195, 88), width=4)
        im.save(p_hp)


def _y_main_roof(x):
    if x <= 37.30:
        return 3.49 + (6.05 - 3.49) * (x - 31.20) / (37.30 - 31.20)
    return 6.05 - (6.05 - 3.89) * (x - 37.30) / (42.45 - 37.30)


def _y_kit_roof(x):
    if x <= 37.55:
        return 3.22 + (4.76 - 3.22) * (x - 31.35) / (37.55 - 31.35)
    return 4.76 - (4.76 - 3.59) * (x - 37.55) / (42.40 - 37.55)


def _gable_segment(E, mat, zc, thick, x0, yb0, yt0, x1, yb1, yt1, tile=1.6):
    """Vach go tam giac / hinh thang 2 mat day du (-Z va +Z) khop khit duoi mai ngoi, khong ho goc."""
    if x1 - x0 < 1e-4:
        return
    yt0 = max(yt0, yb0)
    yt1 = max(yt1, yb1)
    if (yt0 - yb0) < 1e-4 and (yt1 - yb1) < 1e-4:
        return
    hz = thick * 0.5
    pr = E.prim(mat)
    for sz, nz in ((hz, 1.0), (-hz, -1.0)):
        z = zc + sz
        p0 = E._to_local((x0, yb0, z))
        p1 = E._to_local((x1, yb1, z))
        p2 = E._to_local((x1, yt1, z))
        p3 = E._to_local((x0, yt0, z))
        uv0 = (x0 / tile, -yb0 / tile)
        uv1 = (x1 / tile, -yb1 / tile)
        uv2 = (x1 / tile, -yt1 / tile)
        uv3 = (x0 / tile, -yt0 / tile)
        nrm = (0.0, 0.0, nz)
        if (yt0 - yb0) < 1e-4:
            pr.add_tri(p0, p1, p2, uv0, uv1, uv2, nrm)
        elif (yt1 - yb1) < 1e-4:
            pr.add_tri(p0, p1, p3, uv0, uv1, uv3, nrm)
        else:
            pr.add_quad(p0, p1, p2, p3, uv0, uv1, uv2, uv3, nrm)
    E.quad_world(mat, (x0, yt0, zc + hz), (x1, yt1, zc + hz), (x1, yt1, zc - hz), (x0, yt0, zc - hz))
    E.quad_world(mat, (x0, yb0, zc - hz), (x1, yb1, zc - hz), (x1, yb1, zc + hz), (x0, yb0, zc + hz))


def _wall_AlongZ_sloped(E, mat, xc, thick, z0, z1, yb, roof_fn=_y_main_roof, tile=1.6):
    """Vach go chay doc theo truc Z tai X = xc co dinh om khit tran mai nghieng."""
    yt = roof_fn(xc)
    h = max(0.05, yt - yb)
    E.box(mat, (thick, h, abs(z1 - z0)), (xc, yb + h * 0.5, 0.5 * (z0 + z1)), tile=tile)


def path_y(x):
    if x <= 0.0:
        return 0.04
    if x < 4.0:
        u = x / 4.0
        return 0.04 + (0.50 - 0.04) * (u * u * (3.0 - 2.0 * u))
    return 0.50


def build_house_scene():
    ensure_custom_textures()
    B = GLBBuilder()

    # --- Vat lieu PBR (thong nhat Canh 1 & Canh 2) ---
    B.add_mat("dirt_path", (1.0, 1.0, 1.0), rough=0.92, tex_file="tex_dirt_path.png")
    B.add_mat("earth_bank", (0.28, 0.22, 0.14), rough=0.96)
    B.add_mat("paddy_water", (0.08, 0.11, 0.10), rough=0.14, metal=0.06)
    B.add_mat("paddy_mud", (0.22, 0.19, 0.12), rough=0.92)
    B.add_mat("rice_leaf_a", (0.20, 0.35, 0.11), rough=0.84, double_sided=True)
    B.add_mat("rice_leaf_b", (0.31, 0.40, 0.13), rough=0.84, double_sided=True)
    B.add_mat("courtyard_tile", (1.0, 1.0, 1.0), rough=0.82, tex_file="tex_courtyard_tile.png")
    B.add_mat("brick_wall", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_brick.png")
    B.add_mat("plaster_wall", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_plaster.png")
    B.add_mat("stone_blue", (0.44, 0.46, 0.48), rough=0.72, tex_file="tex_concrete.png")
    B.add_mat("roof_tile", (1.0, 1.0, 1.0), rough=0.84, tex_file="tex_roof.png", double_sided=True)
    B.add_mat("floor_home", (1.0, 1.0, 1.0), rough=0.42, tex_file="tex_floor_home.png")
    B.add_mat("floor_wc", (0.76, 0.80, 0.78), rough=0.35, tex_file="tex_floor_room.png")
    B.add_mat("tile_sink", (0.82, 0.86, 0.84), rough=0.28, tex_file="tex_floor_room.png")
    B.add_mat("wood_lim", (1.0, 1.0, 1.0), rough=0.36, tex_file="tex_dark_wood.png")
    B.add_mat("wood_carved", (0.80, 0.64, 0.50), rough=0.42, tex_file="tex_dark_wood.png")
    B.add_mat("wood_warm", (0.90, 0.78, 0.64), rough=0.50, tex_file="tex_wood.png")
    B.add_mat("iron_gate", (0.14, 0.16, 0.15), rough=0.48, metal=0.78)
    B.add_mat("chrome_metal", (0.76, 0.78, 0.80), rough=0.18, metal=0.92)
    B.add_mat("steel_sink", (0.64, 0.67, 0.70), rough=0.24, metal=0.88)
    B.add_mat("mirror_glass", (0.72, 0.78, 0.82), rough=0.05, metal=0.95)
    B.add_mat("palm_trunk", (0.38, 0.36, 0.30), rough=0.88)
    B.add_mat("palm_leaf", (0.12, 0.27, 0.10), rough=0.80, double_sided=True)
    B.add_mat("red_lacquer", (0.46, 0.08, 0.07), rough=0.34)
    B.add_mat("gold_gilt", (0.86, 0.68, 0.24), rough=0.28, metal=0.82)
    B.add_mat("hoanh_phi", (1.0, 1.0, 1.0), rough=0.36, tex_file="tex_hoanh_phi.png")
    B.add_mat("brass", (0.78, 0.62, 0.26), rough=0.26, metal=0.88)
    B.add_mat("porcelain", (0.88, 0.89, 0.90), rough=0.18)
    B.add_mat("porcelain_blue", (0.28, 0.40, 0.58), rough=0.22)
    B.add_mat("bed_mat", (1.0, 1.0, 1.0), rough=0.86, tex_file="room_mat.png")
    B.add_mat("bed_quilt_tex", (1.0, 1.0, 1.0), rough=0.90, tex_file="room_blanket.png")
    B.add_mat("bed_sheet", (0.86, 0.83, 0.76), rough=0.90)
    B.add_mat("pillow_cloth", (0.84, 0.78, 0.70), rough=0.88)
    B.add_mat("book_a", (1.0, 1.0, 1.0), rough=0.78, tex_file="room_book_a.png")
    B.add_mat("book_b", (1.0, 1.0, 1.0), rough=0.78, tex_file="room_book_b.png")
    B.add_mat("cloth_shirt", (1.0, 1.0, 1.0), rough=0.88, tex_file="room_cloth_shirt.png")
    B.add_mat("cloth_towel", (1.0, 1.0, 1.0), rough=0.90, tex_file="room_cloth_towel.png")
    B.add_mat("slipper_tex", (1.0, 1.0, 1.0), rough=0.85, tex_file="room_slipper.png")
    B.add_mat("photo_family", (1.0, 1.0, 1.0), rough=0.45, tex_file="doc_photo_family.png")
    B.add_mat("doc_calendar", (1.0, 1.0, 1.0), rough=0.65, tex_file="doc_calendar.png")
    B.add_mat("backpack_navy", (0.11, 0.14, 0.22), rough=0.84)
    B.add_mat("backpack_strap", (0.06, 0.07, 0.09), rough=0.88)
    B.add_mat("tote_canvas", (0.54, 0.48, 0.38), rough=0.88)
    B.add_mat("rice_white", (0.94, 0.93, 0.89), rough=0.72)
    B.add_mat("braised_fish", (0.38, 0.16, 0.06), rough=0.32)
    B.add_mat("veg_soup", (0.18, 0.36, 0.14), rough=0.25)
    B.add_mat("soap_green", (0.18, 0.56, 0.26), rough=0.30)
    B.add_mat("sponge_yellow", (0.90, 0.76, 0.18), rough=0.90)
    B.add_mat("helmet_cream", (0.86, 0.82, 0.72), rough=0.26, metal=0.10)
    B.add_mat("helmet_stripe", (0.52, 0.14, 0.12), rough=0.30)
    B.add_mat("phone_body", (0.08, 0.09, 0.11), rough=0.22, metal=0.40)
    B.add_mat("phone_screen", (0.14, 0.22, 0.34), rough=0.12, emit=(0.12, 0.20, 0.32))
    B.add_mat("wallet_leather", (0.34, 0.17, 0.09), rough=0.62)
    B.add_mat("cast_iron", (0.16, 0.16, 0.17), rough=0.62, metal=0.65)
    B.add_mat("ember_glow", (1.0, 0.32, 0.08), rough=0.40, emit=(1.0, 0.26, 0.05))
    B.add_mat("altar_lamp", (1.0, 0.35, 0.15), rough=0.30, emit=(1.0, 0.28, 0.08))
    B.add_mat("warm_bulb", (1.0, 0.90, 0.68), rough=0.20, emit=(1.0, 0.82, 0.48))
    B.add_mat("bulb_off", (0.72, 0.70, 0.66), rough=0.35)
    B.add_mat("switch_white", (0.90, 0.89, 0.86), rough=0.32)
    B.add_mat("switch_led", (1.0, 0.26, 0.10), rough=0.20, emit=(1.0, 0.22, 0.06))

    E = B.new_group("Estate")
    rng = np.random.default_rng(20261226)

    # -----------------------------------------------------------------
    # A. DUONG MON DAT & HAI BEN CANH RUONG LUA (X = -0.3 .. 24.2 m)
    # -----------------------------------------------------------------
    xs = np.linspace(-0.3, 24.2, 36)
    half_top, half_bot = 1.22, 2.05
    for i in range(len(xs) - 1):
        x0, x1 = float(xs[i]), float(xs[i + 1])
        y0, y1 = path_y(x0), path_y(x1)
        yb0, yb1 = max(0.0, y0 - 0.22), max(0.0, y1 - 0.22)
        v0, v1 = x0 / 2.6, x1 / 2.6
        E.quad_world("dirt_path", (x0, y0, -half_top), (x0, y0, half_top), (x1, y1, half_top), (x1, y1, -half_top),
                     (0.0, v0), (1.0, v0), (1.0, v1), (0.0, v1))
        E.quad_world("earth_bank", (x0, yb0, -half_bot), (x0, y0, -half_top), (x1, y1, -half_top), (x1, yb1, -half_bot),
                     (0.0, v0), (1.0, v0), (1.0, v1), (0.0, v1))
        E.quad_world("earth_bank", (x0, y0, half_top), (x0, yb0, half_bot), (x1, yb1, half_bot), (x1, y1, half_top),
                     (0.0, v0), (1.0, v0), (1.0, v1), (0.0, v1))

    water_y = 0.31
    for side in (-1.0, 1.0):
        z_min, z_max = min(side * 2.0, side * 16.5), max(side * 2.0, side * 16.5)
        E.quad_world("paddy_water", (1.0, water_y, z_min), (1.0, water_y, z_max), (24.0, water_y, z_max), (24.0, water_y, z_min),
                     (0.0, 0.0), (5.0, 0.0), (5.0, 8.0), (0.0, 8.0))
        for bx in (1.2, 8.8, 16.4, 23.8):
            E.box("paddy_mud", (0.48, 0.22, 14.6), (bx, 0.38, side * 9.25))
        for bz in (2.05, 8.8, 16.3):
            E.box("paddy_mud", (22.8, 0.22, 0.48), (12.5, 0.38, side * bz))

        for rx in np.arange(1.85, 23.4, 0.82):
            if abs(rx - 8.8) < 0.42 or abs(rx - 16.4) < 0.42:
                continue
            for rz in np.arange(2.55, 15.6, 0.78):
                if abs(rz - 8.8) < 0.42:
                    continue
                if rz > 10.5 and rng.random() < 0.45:
                    continue
                px = float(rx + rng.uniform(-0.14, 0.14))
                pz = float(side * (rz + rng.uniform(-0.14, 0.14)))
                h_stalk = float(rng.uniform(0.46, 0.66))
                m_rice = "rice_leaf_a" if rng.random() < 0.55 else "rice_leaf_b"
                for ang in (0.35, 1.92):
                    ang_r = ang + float(rng.uniform(-0.25, 0.25))
                    dx, dz = 0.16 * math.cos(ang_r), 0.16 * math.sin(ang_r)
                    lx_lean, lz_lean = float(rng.uniform(-0.05, 0.05)), float(rng.uniform(-0.05, 0.05))
                    E.quad_world(m_rice,
                                 (px - dx, water_y - 0.02, pz - dz), (px + dx, water_y - 0.02, pz + dz),
                                 (px + dx * 1.45 + lx_lean, water_y + h_stalk, pz + dz * 1.45 + lz_lean),
                                 (px - dx * 1.45 + lx_lean, water_y + h_stalk, pz - dz * 1.45 + lz_lean))

    for gx in np.arange(0.8, 23.6, 0.65):
        gy = path_y(float(gx))
        for side in (-1.0, 1.0):
            if rng.random() < 0.25:
                continue
            gz = side * float(rng.uniform(1.12, 1.45))
            gh = float(rng.uniform(0.22, 0.38))
            ang_r = float(rng.uniform(0, math.pi))
            dx, dz = 0.12 * math.cos(ang_r), 0.12 * math.sin(ang_r)
            E.quad_world("rice_leaf_a",
                         (gx - dx, gy - 0.03, gz - dz), (gx + dx, gy - 0.03, gz + dz),
                         (gx + dx * 1.3, gy + gh, gz + dz * 1.3 + side * 0.06),
                         (gx - dx * 1.3, gy + gh, gz - dz * 1.3 + side * 0.06))

    # -----------------------------------------------------------------
    # B. CONG GACH MAI NGOI (2 CANH MO/DONG DUOC), TUONG RAO & SAN GACH DO (Z = -15.2 .. +13.6)
    # -----------------------------------------------------------------
    cy_y = 0.52
    E.box("courtyard_tile", (19.2, 0.24, 28.8), (33.6, cy_y - 0.12, -0.80), tile=1.6)
    gate_x = 24.20
    for sz in (-1.62, 1.62):
        E.box("brick_wall", (0.56, 2.35, 0.56), (gate_x, cy_y + 1.175, sz), tile=1.1)
        E.box("stone_blue", (0.68, 0.14, 0.68), (gate_x, cy_y + 0.07, sz), tile=1.0)
        E.box("plaster_wall", (0.66, 0.14, 0.66), (gate_x, cy_y + 2.38, sz), tile=1.0)
    E.box("wood_lim", (0.42, 0.20, 3.95), (gate_x, cy_y + 2.52, 0.0), tile=1.2)
    E.box("roof_tile", (1.15, 0.10, 4.35), (gate_x - 0.24, cy_y + 2.74, 0.0), rot=(0.0, 0.0, 0.36), tile=1.2)
    E.box("roof_tile", (1.15, 0.10, 4.35), (gate_x + 0.24, cy_y + 2.74, 0.0), rot=(0.0, 0.0, -0.36), tile=1.2)
    E.box("plaster_wall", (0.18, 0.14, 4.40), (gate_x, cy_y + 2.94, 0.0), tile=1.0)

    # Hai canh cong sat ban le (DoorGateL, DoorGateR) + Chot cong sat (GateLatch)
    for gname, side in [("DoorGateL", -1.0), ("DoorGateR", 1.0)]:
        hz_g = side * 1.32
        DG = B.new_group(gname, origin=(gate_x, cy_y, hz_g))
        gw = 1.30
        zc_g = hz_g - side * (gw * 0.5)
        # Khung ngoai canh cong
        DG.box("iron_gate", (0.055, 1.78, 0.055), (gate_x, cy_y + 0.94, hz_g - side * 0.03))
        DG.box("iron_gate", (0.055, 1.78, 0.055), (gate_x, cy_y + 0.94, hz_g - side * (gw - 0.03)))
        for gy_r in (0.10, 0.96, 1.80):
            DG.box("iron_gate", (0.055, 0.055, gw), (gate_x, cy_y + gy_r, zc_g))
        # Tam thep kin nua duoi + song sat doc nua tren
        DG.box("iron_gate", (0.025, 0.80, gw - 0.08), (gate_x, cy_y + 0.52, zc_g))
        for k_bar in range(6):
            bz_bar = hz_g - side * (0.18 + k_bar * 0.19)
            DG.cyl("iron_gate", 0.014, 0.014, 1.70, (gate_x, cy_y + 0.95, bz_bar), segs=8)
            DG.cyl("brass", 0.018, 0.005, 0.07, (gate_x, cy_y + 1.84, bz_bar), segs=8)
        # Tay nam cong
        hnd_gz = hz_g - side * (gw - 0.12)
        DG.box("brass", (0.10, 0.16, 0.04), (gate_x, cy_y + 0.98, hnd_gz))
    # Khoa xich sat quan quanh 2 canh cong + O khoa treo (GateLatch)
    GLatch = B.new_group("GateLatch", origin=(gate_x, cy_y + 0.96, 0.0))
    # Day xich sat quan vong quanh 2 thanh khung giua canh cong
    for ci in range(7):
        ang_c = ci * (2.0 * math.pi / 7.0)
        cx_l = gate_x + 0.055 * math.cos(ang_c)
        cz_l = 0.085 * math.sin(ang_c)
        GLatch.torus("chrome_metal", 0.022, 0.0065, (cx_l, cy_y + 0.98 + (0.006 if ci % 2 == 0 else -0.006), cz_l),
                     rot=(0.0 if ci % 2 == 0 else math.pi * 0.5, ang_c, 0.0), major_segs=10, minor_segs=6)
    # 2 mat xich ru xuong giu o khoa
    GLatch.torus("chrome_metal", 0.020, 0.006, (gate_x - 0.065, cy_y + 0.94, 0.0), rot=(0.0, math.pi * 0.5, 0.0), major_segs=10, minor_segs=6)
    GLatch.torus("chrome_metal", 0.020, 0.006, (gate_x + 0.065, cy_y + 0.94, 0.0), rot=(0.0, math.pi * 0.5, 0.0), major_segs=10, minor_segs=6)
    # O khoa dong + cong thep chong cat treo o giua xich
    GLatch.box("brass", (0.044, 0.082, 0.062), (gate_x - 0.072, cy_y + 0.855, 0.0))
    GLatch.torus("chrome_metal", 0.025, 0.0065, (gate_x - 0.072, cy_y + 0.915, 0.0), rot=(0.0, math.pi * 0.5, 0.0), major_segs=12, minor_segs=6)
    GLatch.box("iron_gate", (0.008, 0.022, 0.010), (gate_x - 0.095, cy_y + 0.848, 0.0))  # lo tra chia khoa

    # Tuong rao truoc trai (-15.2..-1.9) & truoc phai (+1.9..+13.6) + hong + hau (X=43.2)
    E.box("brick_wall", (0.24, 1.25, 13.35), (gate_x, cy_y + 0.625, -8.55), tile=1.3)
    E.box("plaster_wall", (0.30, 0.08, 13.40), (gate_x, cy_y + 1.28, -8.55), tile=1.5)
    E.box("brick_wall", (0.24, 1.25, 11.75), (gate_x, cy_y + 0.625, 7.75), tile=1.3)
    E.box("plaster_wall", (0.30, 0.08, 11.80), (gate_x, cy_y + 1.28, 7.75), tile=1.5)
    E.box("brick_wall", (19.1, 1.35, 0.24), (33.65, cy_y + 0.675, -15.20), tile=1.3)
    E.box("brick_wall", (19.1, 1.35, 0.24), (33.65, cy_y + 0.675, 13.60), tile=1.3)
    E.box("brick_wall", (0.24, 1.45, 29.0), (43.20, cy_y + 0.725, -0.80), tile=1.3)

    # Hang cau kieng truoc san + be nuoc mua
    for z_palm in (-13.65, 11.65):
        for px in (25.6, 27.6, 29.6):
            E.box("brick_wall", (0.85, 0.24, 0.85), (px, cy_y + 0.12, z_palm), tile=0.8)
            E.cyl("palm_trunk", 0.095, 0.062, 5.4, (px, cy_y + 2.8, z_palm), segs=12, tile=1.0)
            top_y = cy_y + 5.45
            for k in range(7):
                az = k * (2.0 * math.pi / 7.0) + (0.3 if z_palm > 0 else 0.0)
                ca, sa = math.cos(az), math.sin(az)
                E.quad_world("palm_leaf",
                             (px - 0.14 * sa, top_y, z_palm + 0.14 * ca),
                             (px + 0.14 * sa, top_y, z_palm - 0.14 * ca),
                             (px + 1.35 * ca + 0.20 * sa, top_y - 0.38, z_palm + 1.35 * sa - 0.20 * ca),
                             (px + 1.35 * ca - 0.20 * sa, top_y - 0.38, z_palm + 1.35 * sa + 0.20 * ca))
    E.box("plaster_wall", (1.45, 1.05, 1.85), (30.4, cy_y + 0.525, 11.5), tile=1.2)
    E.box("stone_blue", (1.55, 0.08, 1.95), (30.4, cy_y + 1.08, 11.5), tile=1.2)
    for side in (-1.0, 1.0):
        E.cyl("porcelain_blue", 0.20, 0.27, 0.38, (30.1, cy_y + 0.19, side * 2.85), segs=12)
        E.cyl("palm_leaf", 0.30, 0.12, 0.48, (30.1, cy_y + 0.58, side * 2.85), segs=10)

    # -----------------------------------------------------------------
    # C. NEN NHA CHINH (3 PHONG NGU + PHONG KHACH) + NHA NGANG BEP & WC
    # -----------------------------------------------------------------
    ver_y = 0.97
    flr_y = 1.00
    # De da xanh toan khoi (Z = -13.92 .. +12.42, len = 26.34, center = -0.75)
    E.box("stone_blue", (10.25, ver_y - cy_y + 0.08, 26.34), (36.82, (cy_y + ver_y) * 0.5 - 0.04, -0.75), tile=1.4)
    # Mat hien truoc (X = 31.70 .. 33.62, Z = -13.85 .. +12.35, len = 26.20, center = -0.75)
    E.box("courtyard_tile", (1.94, 0.06, 26.20), (32.66, ver_y - 0.02, -0.75), tile=1.2)
    # San gach bong co lien mach cho toan bo nha chinh & bep (X = 33.62 .. 41.84, Z = -13.84 .. +12.34)
    E.box("floor_home", (8.22, 0.08, 26.18), (37.73, flr_y - 0.03, -0.75), tile=1.35)
    # San gach men chong tron rieng cho Nha Ve Sinh (X = 38.75 .. 41.80, Z = +9.80 .. +12.30)
    E.box("floor_wc", (3.04, 0.085, 2.48), (40.27, flr_y - 0.024, 11.05), tile=0.9)

    # Bac tam cap da xanh chinh (Z = -2.45 .. +2.45)
    for sx_p, sy_top in [(30.70, cy_y + 0.15), (31.10, cy_y + 0.30), (31.50, cy_y + 0.45)]:
        hs = sy_top - cy_y
        E.box("stone_blue", (0.42, hs, 4.90), (sx_p, cy_y + hs * 0.5, 0.0), tile=1.2)
    for side in (-1.0, 1.0):
        E.box("stone_blue", (1.45, 0.24, 0.20), (31.12, cy_y + 0.32, side * 2.52), rot=(0.0, 0.0, 0.34), tile=1.0)

    # -----------------------------------------------------------------
    # D. KHUNG COT GO LIM, VI KEO CHONG RUONG & MAI NGOI
    # -----------------------------------------------------------------
    main_bay_z = [-13.80, -10.00, -6.20, -2.40, 2.80]
    for zc in main_bay_z:
        # Cot truoc hien, mat tien, cot giua (sat vach hanh lang 35.45 hoac mep vom 36.15), cot hau
        mid_x = 36.15 if abs(zc - 2.80) < 0.05 else 35.45
        cols = [
            (31.95, ver_y, 0.135),
            (33.62, flr_y, 0.145),
            (mid_x, flr_y, 0.160),
            (39.15, flr_y, 0.165),
            (41.80, flr_y, 0.145),
        ]
        for xc, yb, rad in cols:
            ch_use = (_y_main_roof(xc) - yb)
            E.cyl("stone_blue", rad * 1.40, rad * 1.15, 0.13, (xc, yb + 0.065, zc), segs=16, tile=0.8)
            E.cyl("wood_lim", rad, rad * 0.90, ch_use - 0.13, (xc, yb + 0.13 + (ch_use - 0.13) * 0.5, zc), segs=18, tile=1.4)
        E.box("wood_lim", (3.60, 0.22, 0.18), (37.55, flr_y + 4.18, zc), tile=1.5)
        E.box("wood_carved", (1.75, 0.18, 0.16), (37.30, flr_y + 4.62, zc), tile=1.2)
        E.cyl("wood_lim", 0.11, 0.10, 0.68, (37.30, flr_y + 4.65, zc), segs=14)

    # Cot go cho Gian Bep & WC (Z = +6.20, +9.25, +12.26)
    for zc in [6.20, 9.25, 12.26]:
        for xc, yb, rad in [(31.95, ver_y, 0.125), (33.62, flr_y, 0.135), (41.80, flr_y, 0.135)]:
            ch_k = _y_kit_roof(xc) - yb
            E.cyl("stone_blue", rad * 1.38, rad * 1.14, 0.12, (xc, yb + 0.06, zc), segs=14)
            E.cyl("wood_lim", rad, rad * 0.90, ch_k - 0.12, (xc, yb + 0.12 + (ch_k - 0.12) * 0.5, zc), segs=16, tile=1.4)
        if zc == 12.26:
            ch_k = _y_kit_roof(37.55) - flr_y
            E.cyl("stone_blue", 0.20, 0.17, 0.12, (37.55, flr_y + 0.06, zc), segs=14)
            E.cyl("wood_lim", 0.15, 0.135, ch_k - 0.12, (37.55, flr_y + 0.12 + (ch_k - 0.12) * 0.5, zc), segs=16, tile=1.4)

    # Xa ngang & thuong luong nha chinh (Z = -13.95 .. +2.90, len = 16.85, center = -5.525)
    for xb in (31.95, 33.62, 37.30, 41.80):
        E.box("wood_lim", (0.18, 0.20, 16.85), (xb, _y_main_roof(xb) - 0.08, -5.525), tile=2.0)

    # Xa ngang & thuong luong gian bep (Z = +2.82 .. +12.40, len = 9.58, center = 7.61)
    for xb in (31.95, 33.62, 37.55, 41.80):
        E.box("wood_lim", (0.16, 0.18, 9.58), (xb, _y_kit_roof(xb) - 0.08, 7.61), tile=1.8)

    # Lan can con tien go o hien (hai ben tam cap: -13.78..-2.48 va +2.48..+12.20)
    for z0, z1 in [(-13.78, -2.48), (2.48, 12.20)]:
        zm, zl = 0.5 * (z0 + z1), abs(z1 - z0)
        E.box("wood_lim", (0.10, 0.08, zl), (31.95, ver_y + 0.82, zm), tile=1.2)
        E.box("wood_lim", (0.10, 0.08, zl), (31.95, ver_y + 0.12, zm), tile=1.2)
        n_sp = int(zl / 0.34)
        for bz in np.linspace(z0 + 0.18, z1 - 0.18, n_sp):
            E.cyl("wood_carved", 0.028, 0.028, 0.66, (31.95, ver_y + 0.47, float(bz)), segs=10)

    # Mai ngoi Nha Chinh (Z = -14.35 .. +3.15)
    z_m0, z_m1 = -14.35, 3.15
    zm_c, zm_w = 0.5 * (z_m0 + z_m1), (z_m1 - z_m0)
    for t_r in np.linspace(0.08, 0.96, 8):
        xr = 37.30 + (31.20 - 37.30) * t_r
        E.box("wood_lim", (0.09, 0.09, zm_w * 0.98), (xr, _y_main_roof(xr) - 0.04, zm_c), tile=2.0)
    for t_r in np.linspace(0.10, 0.95, 7):
        xr = 37.30 + (42.45 - 37.30) * t_r
        E.box("wood_lim", (0.09, 0.09, zm_w * 0.98), (xr, _y_main_roof(xr) - 0.04, zm_c), tile=2.0)
    E.quad_world("roof_tile", (31.20, 3.55, z_m0), (31.20, 3.55, z_m1), (37.30, 6.13, z_m1), (37.30, 6.13, z_m0), (0, 4.4), (11.5, 4.4), (11.5, 0), (0, 0))
    E.quad_world("wood_warm", (31.20, 3.49, z_m1), (31.20, 3.49, z_m0), (37.30, 6.05, z_m0), (37.30, 6.05, z_m1), (0, 4.2), (11.5, 4.2), (11.5, 0), (0, 0))
    E.quad_world("roof_tile", (37.30, 6.13, z_m0), (37.30, 6.13, z_m1), (42.45, 3.95, z_m1), (42.45, 3.95, z_m0), (0, 0), (11.5, 0), (11.5, 3.6), (0, 3.6))
    E.quad_world("wood_warm", (37.30, 6.05, z_m1), (37.30, 6.05, z_m0), (42.45, 3.89, z_m0), (42.45, 3.89, z_m1), (0, 0), (11.5, 0), (11.5, 3.4), (0, 3.4))
    E.box("plaster_wall", (0.28, 0.22, zm_w + 0.08), (37.30, 6.18, zm_c), tile=1.5)
    E.box("wood_lim", (0.08, 0.14, zm_w), (31.22, 3.48, zm_c), tile=1.6)
    E.box("wood_lim", (0.08, 0.14, zm_w), (42.43, 3.88, zm_c), tile=1.6)

    # Mai ngoi Gian Bep & WC (Z = +2.85 .. +12.75, khop sat vach Z=+2.80 khong xuyen sang nha chinh)
    z_k0, z_k1 = 2.85, 12.75
    zk_c, zk_w = 0.5 * (z_k0 + z_k1), (z_k1 - z_k0)
    for t_r in np.linspace(0.12, 0.94, 6):
        xr1 = 37.55 + (31.35 - 37.55) * t_r
        xr2 = 37.55 + (42.40 - 37.55) * t_r
        E.box("wood_lim", (0.08, 0.08, zk_w * 0.98), (xr1, _y_kit_roof(xr1) - 0.04, zk_c), tile=1.8)
        E.box("wood_lim", (0.08, 0.08, zk_w * 0.98), (xr2, _y_kit_roof(xr2) - 0.04, zk_c), tile=1.8)
    E.quad_world("roof_tile", (31.35, 3.28, z_k0), (31.35, 3.28, z_k1), (37.55, 4.84, z_k1), (37.55, 4.84, z_k0), (0, 3.6), (7.5, 3.6), (7.5, 0), (0, 0))
    E.quad_world("wood_warm", (31.35, 3.22, z_k1), (31.35, 3.22, z_k0), (37.55, 4.76, z_k0), (37.55, 4.76, z_k1), (0, 3.6), (7.5, 3.6), (7.5, 0), (0, 0))
    E.quad_world("roof_tile", (37.55, 4.84, z_k0), (37.55, 4.84, z_k1), (42.40, 3.65, z_k1), (42.40, 3.65, z_k0), (0, 0), (7.5, 0), (7.5, 3.0), (0, 3.0))
    E.quad_world("wood_warm", (37.55, 4.76, z_k1), (37.55, 4.76, z_k0), (42.40, 3.59, z_k0), (42.40, 3.59, z_k1), (0, 0), (7.5, 0), (7.5, 3.0), (0, 3.0))
    E.box("plaster_wall", (0.24, 0.20, zk_w + 0.04), (37.55, 4.88, zk_c), tile=1.5)
    E.box("wood_lim", (0.08, 0.13, zk_w), (31.37, 3.21, zk_c), tile=1.6)
    E.box("wood_lim", (0.08, 0.13, zk_w), (42.38, 3.58, zk_c), tile=1.6)

    # -----------------------------------------------------------------
    # E. VACH GO BAO QUANH, COT GOC, PHAO CHAN TUONG & VACH NGAN 6 PHONG (KHONG THIEU GOC!)
    # -----------------------------------------------------------------
    fx, rx_back = 33.62, 41.80
    zw_l, zw_r = -13.80, 12.30

    # 1) Vach hau X = 41.80:
    # - 3 Phong ngu (-13.80 .. -2.40): moi phong co 1 cua so song go nhin ra vuon sau
    for z_a, z_b in [(-13.80, -10.00), (-10.00, -6.20), (-6.20, -2.40)]:
        zc_w = 0.5 * (z_a + z_b)
        zw_len = z_b - z_a
        win_w = 1.48
        side_len = (zw_len - win_w) * 0.5
        E.box("wood_warm", (0.13, 1.05, zw_len + 0.04), (rx_back, flr_y + 0.525, zc_w), tile=1.5)
        E.box("wood_warm", (0.13, 1.01, zw_len + 0.04), (rx_back, flr_y + 2.655, zc_w), tile=1.5)
        E.box("wood_warm", (0.13, 1.10, side_len + 0.02), (rx_back, flr_y + 1.60, z_a + side_len * 0.5), tile=1.3)
        E.box("wood_warm", (0.13, 1.10, side_len + 0.02), (rx_back, flr_y + 1.60, z_b - side_len * 0.5), tile=1.3)
        E.box("wood_lim", (0.18, 0.08, win_w + 0.10), (rx_back, flr_y + 1.05, zc_w))
        E.box("wood_lim", (0.18, 0.08, win_w + 0.10), (rx_back, flr_y + 2.15, zc_w))
        for wz_b in np.linspace(zc_w - win_w * 0.42, zc_w + win_w * 0.42, 7):
            E.cyl("wood_carved", 0.022, 0.022, 1.06, (rx_back, flr_y + 1.60, float(wz_b)), segs=8)
    # - Gian Tho (-2.40 .. +2.80, kin cao 3.16m)
    E.box("wood_warm", (0.13, 3.16, 5.24), (rx_back, flr_y + 1.58, 0.20), tile=1.8)
    E.box("wood_lim", (0.17, 0.09, 5.26), (rx_back, flr_y + 1.05, 0.20), tile=1.8)
    # - Gian Bep & WC (+2.80 .. +12.30, kin cao 2.73m khop mai bep)
    E.box("wood_warm", (0.13, 2.73, 9.54), (rx_back, flr_y + 1.365, 7.55), tile=1.6)

    # 2) Vach dau hoi Trai (Phong ngu Anh Trai Z = -13.80) + bit doc 2 mat kin sat mai
    E.box("wood_warm", (8.22, 1.08, 0.13), (37.71, flr_y + 0.54, zw_l), tile=1.6)
    E.box("wood_warm", (8.22, 0.98, 0.13), (37.71, flr_y + 2.67, zw_l), tile=1.6)
    E.box("wood_warm", (3.62, 1.10, 0.13), (35.41, flr_y + 1.63, zw_l), tile=1.5)
    E.box("wood_warm", (3.00, 1.10, 0.13), (40.32, flr_y + 1.63, zw_l), tile=1.5)
    E.box("wood_lim", (1.68, 0.08, 0.18), (38.02, flr_y + 1.08, zw_l))
    E.box("wood_lim", (1.68, 0.08, 0.18), (38.02, flr_y + 2.18, zw_l))
    for wx in np.linspace(37.30, 38.74, 7):
        E.cyl("wood_carved", 0.022, 0.022, 1.06, (float(wx), flr_y + 1.63, zw_l), segs=8)
    E.box("wood_warm", (1.70, 2.83, 0.13), (32.78, ver_y + 1.415, zw_l), tile=1.5)
    _gable_segment(E, "wood_warm", zw_l, 0.13, 31.93, ver_y + 2.82, _y_main_roof(31.93), 33.63, ver_y + 2.82, _y_main_roof(33.63))
    _gable_segment(E, "wood_warm", zw_l, 0.13, 33.60, flr_y + 3.16, _y_main_roof(33.60), 37.30, flr_y + 3.16, _y_main_roof(37.30))
    _gable_segment(E, "wood_warm", zw_l, 0.13, 37.30, flr_y + 3.16, _y_main_roof(37.30), 41.82, flr_y + 3.16, _y_main_roof(41.82))

    # 3) Vach dau hoi Phai (Gian Bep & WC Z = +12.30) + bit doc 2 mat kin sat mai bep
    E.box("wood_warm", (8.22, 2.73, 0.13), (37.71, flr_y + 1.365, zw_r), tile=1.6)
    E.box("wood_warm", (1.70, 2.39, 0.13), (32.78, ver_y + 1.195, zw_r), tile=1.5)
    _gable_segment(E, "wood_warm", zw_r, 0.13, 31.93, ver_y + 2.38, _y_kit_roof(31.93), 33.63, ver_y + 2.38, _y_kit_roof(33.63))
    _gable_segment(E, "wood_warm", zw_r, 0.13, 33.60, flr_y + 2.73, _y_kit_roof(33.60), 37.55, flr_y + 2.73, _y_kit_roof(37.55))
    _gable_segment(E, "wood_warm", zw_r, 0.13, 37.55, flr_y + 2.73, _y_kit_roof(37.55), 41.82, flr_y + 2.73, _y_kit_roof(41.82))

    # 4) Mat tien go X = 33.62 (Hanh lang 3 phong ngu + Cua buc ban Phong Khach + Gian Bep)
    E.box("wood_lim", (0.18, 0.04, 2.68), (fx, flr_y + 0.02, 0.0), tile=1.2)
    E.box("wood_lim", (0.18, 0.14, 5.22), (fx, flr_y + 2.44, 0.20), tile=1.5)
    E.box("wood_warm", (0.12, 1.02, 5.22), (fx, flr_y + 3.01, 0.20), tile=1.4)
    # Hai canh che co dinh hai ben cua buc ban chinh (-2.40..-1.34 va +1.34..+2.80)
    E.box("wood_carved", (0.11, 2.38, 1.06), (fx, flr_y + 1.19, -1.87), tile=1.1)
    E.box("wood_carved", (0.11, 2.38, 1.46), (fx, flr_y + 1.19, 2.07), tile=1.1)
    for side in (-1.0, 1.0):
        E.box("wood_lim", (0.16, 2.42, 0.12), (fx, flr_y + 1.21, side * 1.34), tile=1.2)
        cx_pan = -1.87 if side < 0 else 2.07
        pw_pan = 0.78 if side < 0 else 1.10
        for oy, oh in [(0.46, 0.62), (1.36, 0.82), (2.08, 0.34)]:
            E.box("wood_lim", (0.14, oh, pw_pan), (fx, flr_y + oy, cx_pan), tile=0.9)

    # Cua so song go mat tien cho Hanh lang 3 phong ngu + 2 o cua so gian bep
    front_win_spans = [
        (-13.78, -10.02, 3.50, 1.56),
        (-9.98, -6.22, 3.50, 1.56),
        (-6.18, -2.42, 3.50, 1.56),
        (2.82, 7.60, 2.78, 1.80),
        (7.60, 12.28, 2.78, 1.72),
    ]
    for z_a, z_b, win_h_top, win_w in front_win_spans:
        zc_w, zw_len = 0.5 * (z_a + z_b), abs(z_b - z_a)
        side_len = (zw_len - win_w) * 0.5
        E.box("wood_warm", (0.13, 1.05, zw_len + 0.04), (fx, flr_y + 0.525, zc_w), tile=1.5)
        E.box("wood_warm", (0.13, win_h_top - 2.18, zw_len + 0.04), (fx, flr_y + 2.18 + (win_h_top - 2.18) * 0.5, zc_w), tile=1.5)
        E.box("wood_carved", (0.13, 1.13, side_len + 0.02), (fx, flr_y + 1.615, z_a + side_len * 0.5), tile=1.2)
        E.box("wood_carved", (0.13, 1.13, side_len + 0.02), (fx, flr_y + 1.615, z_b - side_len * 0.5), tile=1.2)
        E.box("wood_lim", (0.17, 0.08, win_w + 0.10), (fx, flr_y + 1.05, zc_w))
        E.box("wood_lim", (0.17, 0.08, win_w + 0.10), (fx, flr_y + 2.18, zc_w))
        for wz in np.linspace(zc_w - win_w * 0.42, zc_w + win_w * 0.42, 7):
            E.cyl("wood_carved", 0.022, 0.022, 1.08, (fx, flr_y + 1.615, float(wz)), segs=8)

    # 5) VACH NGAN PHONG KHACH & DAY 3 PHONG NGU (Z = -2.40; vom mo rong vao hanh lang tai X = 33.90 .. 35.18)
    E.box("wood_warm", (0.30, 3.16, 0.12), (33.76, flr_y + 1.58, -2.40), tile=1.2)
    E.box("wood_warm", (6.64, 3.16, 0.12), (38.50, flr_y + 1.58, -2.40), tile=1.6)
    E.box("wood_warm", (1.32, 0.90, 0.12), (34.54, flr_y + 2.71, -2.40), tile=1.3)
    E.box("wood_lim", (1.38, 0.11, 0.18), (34.54, flr_y + 2.26, -2.40))
    E.box("wood_lim", (0.09, 2.26, 0.18), (33.89, flr_y + 1.13, -2.40))
    E.box("wood_lim", (0.09, 2.26, 0.18), (35.19, flr_y + 1.13, -2.40))
    _gable_segment(E, "wood_warm", -2.40, 0.12, 33.62, flr_y + 3.16, _y_main_roof(33.62), 37.30, flr_y + 3.16, _y_main_roof(37.30))
    _gable_segment(E, "wood_warm", -2.40, 0.12, 37.30, flr_y + 3.16, _y_main_roof(37.30), 41.80, flr_y + 3.16, _y_main_roof(41.80))

    # 6) VACH HANH LANG X = 35.45 (Z = -13.80 .. -2.40) voi 3 cua: Ba Me (-4.30), Hanh (-8.10), Anh Trai (-11.90)
    cor_x = 35.45
    solid_spans_cor = [
        (-13.80, -12.34),
        (-11.46, -8.54),
        (-7.66, -4.74),
        (-3.86, -2.40),
    ]
    for za, zb in solid_spans_cor:
        _wall_AlongZ_sloped(E, "wood_warm", cor_x, 0.12, za, zb, flr_y, tile=1.4)
    for d_z0, d_z1 in [(-12.34, -11.46), (-8.54, -7.66), (-4.74, -3.86)]:
        dm_z = 0.5 * (d_z0 + d_z1)
        _wall_AlongZ_sloped(E, "wood_warm", cor_x, 0.12, d_z0 - 0.02, d_z1 + 0.02, flr_y + 2.10, tile=1.2)
        E.box("wood_lim", (0.17, 0.09, 1.02), (cor_x, flr_y + 2.11, dm_z))
        E.box("wood_lim", (0.17, 2.12, 0.08), (cor_x, flr_y + 1.06, d_z0 - 0.02))
        E.box("wood_lim", (0.17, 2.12, 0.08), (cor_x, flr_y + 1.06, d_z1 + 0.02))

    # 7) VACH NGAN GIUA 3 PHONG NGU (Z = -6.20 va Z = -10.00, X = 35.45 .. 41.80) + bit doc sat mai
    for z_div in (-6.20, -10.00):
        E.box("wood_warm", (6.36, 3.16, 0.12), (38.625, flr_y + 1.58, z_div), tile=1.6)
        _gable_segment(E, "wood_warm", z_div, 0.12, 35.45, flr_y + 3.16, _y_main_roof(35.45), 37.30, flr_y + 3.16, _y_main_roof(37.30))
        _gable_segment(E, "wood_warm", z_div, 0.12, 37.30, flr_y + 3.16, _y_main_roof(37.30), 41.80, flr_y + 3.16, _y_main_roof(41.80))

    # 8) VACH NGAN PHONG KHACH & GIAN BEP (Z = +2.80, X = 33.62 .. 41.80; vom cua sang bep tai X = 34.15 .. 35.95)
    E.box("wood_warm", (0.55, 3.10, 0.12), (33.89, flr_y + 1.55, 2.80), tile=1.3)
    E.box("wood_warm", (5.86, 3.10, 0.12), (38.88, flr_y + 1.55, 2.80), tile=1.6)
    E.box("wood_warm", (1.84, 0.84, 0.12), (35.05, flr_y + 2.68, 2.80), tile=1.4)
    E.box("wood_lim", (1.92, 0.12, 0.18), (35.05, flr_y + 2.26, 2.80))
    E.box("wood_lim", (0.10, 2.26, 0.18), (34.15, flr_y + 1.13, 2.80))
    E.box("wood_lim", (0.10, 2.26, 0.18), (35.95, flr_y + 1.13, 2.80))
    _gable_segment(E, "wood_warm", 2.80, 0.12, 31.36, _y_kit_roof(31.36), _y_main_roof(31.36), 33.62, _y_kit_roof(33.62), _y_main_roof(33.62))
    _gable_segment(E, "wood_warm", 2.80, 0.12, 33.62, flr_y + 3.10, _y_main_roof(33.62), 37.30, flr_y + 3.10, _y_main_roof(37.30))
    _gable_segment(E, "wood_warm", 2.80, 0.12, 37.30, flr_y + 3.10, _y_main_roof(37.30), 41.82, flr_y + 3.10, _y_main_roof(41.82))
    _gable_segment(E, "wood_warm", 2.80, 0.12, 41.80, _y_kit_roof(41.80), _y_main_roof(41.80), 42.42, _y_kit_roof(42.42), _y_main_roof(42.42))

    # 9) VACH GO KHEP KIN NHA VE SINH (X = 38.75..41.80, Z = +9.80..+12.30; cua WC tai X = 38.75, Z = 10.16..11.04)
    E.box("wood_warm", (3.06, 2.73, 0.11), (40.27, flr_y + 1.365, 9.80), tile=1.4)
    E.box("wood_warm", (0.11, 2.73, 0.36), (38.75, flr_y + 1.365, 9.98), tile=1.0)
    E.box("wood_warm", (0.11, 2.73, 1.26), (38.75, flr_y + 1.365, 11.67), tile=1.2)
    E.box("wood_warm", (0.11, 0.67, 0.90), (38.75, flr_y + 2.395, 10.60), tile=1.0)
    E.box("wood_lim", (0.16, 0.08, 0.96), (38.75, flr_y + 2.06, 10.60))
    E.box("wood_lim", (0.16, 2.06, 0.08), (38.75, flr_y + 1.03, 10.14))
    E.box("wood_lim", (0.16, 2.06, 0.08), (38.75, flr_y + 1.03, 11.06))
    E.box("wood_warm", (3.06, 0.08, 2.50), (40.27, flr_y + 2.72, 11.05), tile=1.4)

    # 10) COT GOC VUONG & PHAO LEN CHAN TUONG CHO MOI GOC PHONG (100% KHONG THIEU GOC!)
    corner_posts = [
        (33.62, -13.80, 3.48), (35.45, -13.80, 4.26), (41.80, -13.80, 3.16),
        (35.45, -10.00, 4.26), (41.80, -10.00, 3.16),
        (35.45, -6.20, 4.26), (41.80, -6.20, 3.16),
        (33.62, -2.40, 3.48), (35.45, -2.40, 4.26), (41.80, -2.40, 3.16),
        (33.62, 2.80, 3.48), (41.80, 2.80, 3.16),
        (33.62, 12.30, 2.76), (41.80, 12.30, 2.73),
        (38.75, 9.80, 2.73), (38.75, 12.30, 2.73), (41.80, 9.80, 2.73),
    ]
    for cx_p, cz_p, ch_p in corner_posts:
        E.box("wood_lim", (0.17, ch_p, 0.17), (cx_p, flr_y + ch_p * 0.5, cz_p), tile=1.2)
    # Len chan tuong go lim
    E.box("wood_lim", (8.18, 0.09, 0.16), (37.71, flr_y + 0.045, zw_l))
    E.box("wood_lim", (8.18, 0.09, 0.16), (37.71, flr_y + 0.045, zw_r))
    E.box("wood_lim", (0.16, 0.09, 26.10), (rx_back, flr_y + 0.045, -0.75))
    E.box("wood_lim", (6.35, 0.09, 0.15), (38.625, flr_y + 0.045, -10.00))
    E.box("wood_lim", (6.35, 0.09, 0.15), (38.625, flr_y + 0.045, -6.20))
    E.box("wood_lim", (6.35, 0.09, 0.15), (38.625, flr_y + 0.045, -2.40))
    E.box("wood_lim", (5.85, 0.09, 0.15), (38.88, flr_y + 0.045, 2.80))

    # -----------------------------------------------------------------
    # F. CAC CANH CUA GO XOAY BAN LE & VAT THE DONG (Node rieng cho Godot!)
    # -----------------------------------------------------------------
    # Ham dung o khoa tay gat hien dai (mat op inox, tay gat 2 mat, o chia khoa & chot van trong)
    def _add_modern_lock(grp, x_d, y_d, z_d, handle_dir_z=1.0):
        # Mat op khoa inox 2 mat cua (X- va X+)
        for sx_f in (-1.0, 1.0):
            xf = x_d + sx_f * 0.044
            grp.box("chrome_metal", (0.012, 0.21, 0.056), (xf, y_d, z_d))
            # Truc tay gat + thanh tay gat hien dai
            grp.cyl("chrome_metal", 0.014, 0.014, 0.045, (xf + sx_f * 0.022, y_d + 0.036, z_d), rot=(0.0, 0.0, math.pi * 0.5), segs=10)
            grp.box("chrome_metal", (0.016, 0.022, 0.125), (xf + sx_f * 0.044, y_d + 0.036, z_d + handle_dir_z * 0.052))
            # O chia khoa hinh tru ben duoi tay gat
            grp.cyl("steel_sink", 0.016, 0.016, 0.014, (xf + sx_f * 0.008, y_d - 0.042, z_d), rot=(0.0, 0.0, math.pi * 0.5), segs=10)
            grp.box("iron_gate", (0.006, 0.016, 0.005), (xf + sx_f * 0.016, y_d - 0.042, z_d))

    # 1) Hai canh cua buc ban chinh + O khoa tay gat hien dai + Chot khoa an toan (DoorLatch)
    for dname, side in [("DoorHouseL", -1.0), ("DoorHouseR", 1.0)]:
        hz = side * 1.30
        D = B.new_group(dname, origin=(fx, flr_y, hz))
        lw = 1.29
        zc_l = -side * (lw * 0.5)
        D.box("wood_carved", (0.075, 2.34, lw), (fx, flr_y + 1.19, hz + zc_l), tile=1.1)
        for oy, oh in [(0.45, 0.60), (1.35, 0.84), (2.08, 0.34)]:
            D.box("wood_lim", (0.105, oh, lw - 0.24), (fx, flr_y + oy, hz + zc_l), tile=0.8)
        hnd_z = hz - side * (lw - 0.12)
        _add_modern_lock(D, fx, flr_y + 1.06, hnd_z, handle_dir_z=side)
    DLatch = B.new_group("DoorLatch", origin=(fx + 0.055, flr_y + 1.22, 0.0))
    DLatch.box("chrome_metal", (0.024, 0.058, 0.18), (fx + 0.052, flr_y + 1.22, 0.0))
    DLatch.cyl("steel_sink", 0.012, 0.012, 0.14, (fx + 0.068, flr_y + 1.22, 0.0), rot=(math.pi * 0.5, 0.0, 0.0), segs=10)
    DLatch.box("brass", (0.022, 0.042, 0.026), (fx + 0.076, flr_y + 1.22, 0.06))

    # 2) Cua Phong 1 - Ba Me (DoorParents) + O khoa hien dai & o khoa phu (LockParents)
    DPar = B.new_group("DoorParents", origin=(cor_x, flr_y, -4.74))
    DPar.box("wood_carved", (0.055, 2.04, 0.88), (cor_x, flr_y + 1.03, -4.30), tile=1.0)
    DPar.box("wood_lim", (0.078, 0.76, 0.66), (cor_x, flr_y + 1.47, -4.30), tile=0.8)
    DPar.box("wood_lim", (0.078, 0.64, 0.66), (cor_x, flr_y + 0.57, -4.30), tile=0.8)
    _add_modern_lock(DPar, cor_x, flr_y + 1.02, -3.96, handle_dir_z=-1.0)
    LPar = B.new_group("LockParents", origin=(cor_x - 0.05, flr_y + 1.20, -3.94))
    LPar.cyl("chrome_metal", 0.032, 0.032, 0.022, (cor_x - 0.045, flr_y + 1.20, -3.94), rot=(0.0, 0.0, math.pi * 0.5), segs=12)
    LPar.box("brass", (0.014, 0.024, 0.010), (cor_x - 0.058, flr_y + 1.20, -3.94))

    # 3) Cua Phong 2 - Minh / Hanh (DoorHanh) + O khoa tay gat hien dai
    DHanh = B.new_group("DoorHanh", origin=(cor_x, flr_y, -8.54))
    DHanh.box("wood_carved", (0.055, 2.04, 0.88), (cor_x, flr_y + 1.03, -8.10), tile=1.0)
    DHanh.box("wood_lim", (0.078, 0.76, 0.66), (cor_x, flr_y + 1.47, -8.10), tile=0.8)
    DHanh.box("wood_lim", (0.078, 0.64, 0.66), (cor_x, flr_y + 0.57, -8.10), tile=0.8)
    _add_modern_lock(DHanh, cor_x, flr_y + 1.02, -7.76, handle_dir_z=-1.0)

    # 4) Cua Phong 3 - Anh Trai / Anh Quy (DoorBrother) + O khoa tay gat hien dai & chot khoa ngoai (BoltBrother)
    DBro = B.new_group("DoorBrother", origin=(cor_x, flr_y, -12.34))
    DBro.box("wood_carved", (0.055, 2.04, 0.88), (cor_x, flr_y + 1.03, -11.90), tile=1.0)
    DBro.box("wood_lim", (0.078, 0.76, 0.66), (cor_x, flr_y + 1.47, -11.90), tile=0.8)
    DBro.box("wood_lim", (0.078, 0.64, 0.66), (cor_x, flr_y + 0.57, -11.90), tile=0.8)
    _add_modern_lock(DBro, cor_x, flr_y + 1.02, -11.56, handle_dir_z=-1.0)
    BBro = B.new_group("BoltBrother", origin=(cor_x - 0.06, flr_y + 1.20, -11.54))
    BBro.box("chrome_metal", (0.022, 0.056, 0.24), (cor_x - 0.050, flr_y + 1.20, -11.54))
    BBro.cyl("steel_sink", 0.012, 0.012, 0.20, (cor_x - 0.064, flr_y + 1.20, -11.54), rot=(math.pi * 0.5, 0.0, 0.0), segs=10)
    BBro.box("brass", (0.036, 0.072, 0.054), (cor_x - 0.068, flr_y + 1.11, -11.52))
    BBro.torus("chrome_metal", 0.022, 0.0055, (cor_x - 0.068, flr_y + 1.17, -11.52), rot=(0.0, math.pi * 0.5, 0.0), major_segs=10, minor_segs=6)

    # 5) Cua Nha Ve Sinh (DoorWC) + O khoa tay gat inox hien dai
    DWc = B.new_group("DoorWC", origin=(38.75, flr_y, 10.16))
    DWc.box("wood_carved", (0.055, 2.02, 0.86), (38.75, flr_y + 1.02, 10.59), tile=1.0)
    DWc.box("wood_lim", (0.075, 0.72, 0.64), (38.75, flr_y + 1.44, 10.59), tile=0.8)
    DWc.box("wood_lim", (0.075, 0.62, 0.64), (38.75, flr_y + 0.56, 10.59), tile=0.8)
    _add_modern_lock(DWc, 38.75, flr_y + 1.00, 10.91, handle_dir_z=-1.0)

    # 6) Hanh ly cua Hanh tren ke go trong phong Hanh (HanhLuggage: X=38.25, Z=-6.58)
    lug_x, lug_y, lug_z = 38.25, flr_y + 0.34, -6.58
    HLug = B.new_group("HanhLuggage", origin=(lug_x, lug_y, lug_z))
    HLug.box("backpack_navy", (0.31, 0.41, 0.22), (lug_x - 0.12, lug_y + 0.205, lug_z), rot=(0.10, 0.14, 0.0))
    HLug.ellipsoid("backpack_navy", (0.155, 0.07, 0.11), (lug_x - 0.12, lug_y + 0.40, lug_z - 0.02), rot=(0.0, 0.14, 0.0), segs=12, rings=6)
    HLug.box("backpack_navy", (0.23, 0.19, 0.06), (lug_x - 0.11, lug_y + 0.14, lug_z + 0.12), rot=(0.10, 0.14, 0.0))
    for sx_st in (-0.08, 0.08):
        HLug.box("backpack_strap", (0.04, 0.32, 0.025), (lug_x - 0.12 + sx_st, lug_y + 0.21, lug_z - 0.11))
        HLug.box("brass", (0.028, 0.022, 0.015), (lug_x - 0.11 + sx_st, lug_y + 0.22, lug_z + 0.15))
    HLug.torus("backpack_strap", 0.042, 0.010, (lug_x - 0.12, lug_y + 0.45, lug_z - 0.02), rot=(math.pi * 0.5, 0.0, 0.0), major_segs=10, minor_segs=6)
    HLug.ellipsoid("tote_canvas", (0.15, 0.13, 0.12), (lug_x + 0.19, lug_y + 0.12, lug_z + 0.02), segs=12, rings=8)
    HLug.torus("backpack_strap", 0.065, 0.010, (lug_x + 0.19, lug_y + 0.24, lug_z + 0.02), rot=(math.pi * 0.5, 0.2, 0.0), major_segs=10, minor_segs=6)

    # 7) 3 vat dung sang 5h trong phong Hanh: Non bao hiem (dat ban dem tren ban hoc), Dien thoai & Vi tien (tren tu dau giuong)
    hm_x, hm_y, hm_z = 40.48, flr_y + 0.77, -6.54
    MHel = B.new_group("MorningHelmet", origin=(hm_x, hm_y, hm_z))
    MHel.ellipsoid("helmet_cream", (0.125, 0.105, 0.145), (hm_x, hm_y + 0.105, hm_z), segs=16, rings=10)
    MHel.box("helmet_stripe", (0.036, 0.022, 0.25), (hm_x, hm_y + 0.202, hm_z))
    MHel.torus("iron_gate", 0.126, 0.011, (hm_x, hm_y + 0.022, hm_z), major_segs=16, minor_segs=6)
    MHel.box("iron_gate", (0.16, 0.014, 0.075), (hm_x, hm_y + 0.075, hm_z + 0.135), rot=(0.24, 0.0, 0.0))  # luoi trai
    MHel.box("backpack_strap", (0.022, 0.012, 0.11), (hm_x - 0.11, hm_y + 0.010, hm_z + 0.04), rot=(0.0, 0.35, 0.0))

    ph_x, ph_y, ph_z = 41.12, flr_y + 0.61, -7.96
    MPh = B.new_group("MorningPhone", origin=(ph_x, ph_y, ph_z))
    MPh.box("phone_body", (0.082, 0.012, 0.162), (ph_x, ph_y + 0.006, ph_z), rot=(0.0, 0.22, 0.0))
    MPh.box("phone_screen", (0.072, 0.014, 0.146), (ph_x, ph_y + 0.007, ph_z), rot=(0.0, 0.22, 0.0))

    wl_x, wl_y, wl_z = 41.12, flr_y + 0.61, -8.24
    MWl = B.new_group("MorningWallet", origin=(wl_x, wl_y, wl_z))
    MWl.box("wallet_leather", (0.115, 0.026, 0.185), (wl_x, wl_y + 0.013, wl_z), rot=(0.0, -0.18, 0.0))
    MWl.box("brass", (0.022, 0.028, 0.028), (wl_x - 0.042, wl_y + 0.015, wl_z), rot=(0.0, -0.18, 0.0))

    # 8) Long ban (FoodCover), Bat dia tren ban (TableDishes) & Do an (MealFood) tai ban an gian bep (X=36.25, Z=+6.15)
    bx_r, bz_r = 36.25, 6.15
    FCov = B.new_group("FoodCover", origin=(bx_r, flr_y + 0.78, bz_r))
    FCov.cyl("wood_lim", 0.335, 0.325, 0.025, (bx_r, flr_y + 0.792, bz_r), segs=18)
    FCov.cyl("wood_warm", 0.325, 0.255, 0.11, (bx_r, flr_y + 0.86, bz_r), segs=18)
    FCov.cyl("wood_warm", 0.255, 0.075, 0.09, (bx_r, flr_y + 0.96, bz_r), segs=18)
    FCov.torus("wood_lim", 0.038, 0.009, (bx_r, flr_y + 1.015, bz_r), rot=(0.0, 0.0, math.pi * 0.5), major_segs=12, minor_segs=6)

    TDishes = B.new_group("TableDishes", origin=(bx_r, flr_y + 0.78, bz_r))
    TDishes.cyl("porcelain", 0.040, 0.064, 0.055, (bx_r - 0.10, flr_y + 0.815, bz_r + 0.08), segs=14)
    TDishes.cyl("porcelain", 0.085, 0.098, 0.022, (bx_r + 0.09, flr_y + 0.798, bz_r + 0.06), segs=14)
    TDishes.cyl("porcelain_blue", 0.058, 0.086, 0.065, (bx_r - 0.01, flr_y + 0.820, bz_r - 0.10), segs=14)
    for dz_cp in (0.175, 0.192):
        TDishes.limb("wood_warm", (bx_r - 0.13, flr_y + 0.793, bz_r + dz_cp), (bx_r + 0.11, flr_y + 0.793, bz_r + dz_cp), 0.004, 0.003, segs=6)

    MFood = B.new_group("MealFood", origin=(bx_r, flr_y + 0.78, bz_r))
    MFood.ellipsoid("rice_white", (0.056, 0.028, 0.056), (bx_r - 0.10, flr_y + 0.842, bz_r + 0.08), segs=12, rings=6)
    MFood.ellipsoid("braised_fish", (0.072, 0.020, 0.052), (bx_r + 0.09, flr_y + 0.816, bz_r + 0.06), segs=12, rings=6)
    MFood.cyl("veg_soup", 0.078, 0.078, 0.015, (bx_r - 0.01, flr_y + 0.848, bz_r - 0.10), segs=14)

    # 9) Bat dia ban trong bon rua (DirtyDishesInSink) & Bat dia sach up tren ke (WashedDishesOnRack)
    sk_x, sk_z = 41.18, 7.85
    DSink = B.new_group("DirtyDishesInSink", origin=(sk_x, flr_y + 0.70, sk_z))
    DSink.cyl("porcelain", 0.085, 0.098, 0.022, (sk_x - 0.02, flr_y + 0.712, sk_z - 0.08), segs=14)
    DSink.cyl("porcelain", 0.042, 0.065, 0.055, (sk_x + 0.04, flr_y + 0.740, sk_z + 0.10), segs=14)
    DSink.cyl("porcelain_blue", 0.058, 0.086, 0.065, (sk_x - 0.06, flr_y + 0.745, sk_z + 0.14), segs=14)
    for dz_cp in (-0.16, -0.14):
        DSink.limb("wood_warm", (sk_x - 0.14, flr_y + 0.725, sk_z + dz_cp), (sk_x + 0.10, flr_y + 0.735, sk_z + dz_cp + 0.06), 0.004, 0.003, segs=6)

    rk_x, rk_z = 41.22, 9.05
    WRack = B.new_group("WashedDishesOnRack", origin=(rk_x, flr_y + 0.92, rk_z))
    WRack.cyl("porcelain", 0.095, 0.095, 0.018, (rk_x, flr_y + 1.01, rk_z - 0.16), rot=(math.pi * 0.42, 0.0, 0.0), segs=14)
    WRack.cyl("porcelain", 0.062, 0.042, 0.055, (rk_x, flr_y + 0.955, rk_z + 0.04), segs=14)
    WRack.cyl("porcelain_blue", 0.084, 0.056, 0.064, (rk_x, flr_y + 0.960, rk_z + 0.22), segs=14)

    # Bong den treo: Hien luon sang, cac phong trong nha tach node rieng de bat/tat theo cong tac!
    # Den hien (luon sang)
    E.cyl("iron_gate", 0.008, 0.008, 0.36, (32.75, ver_y + 2.74, 0.0), segs=6)
    E.cyl("iron_gate", 0.14, 0.04, 0.07, (32.75, ver_y + 2.58, 0.0), segs=12)
    E.cyl("warm_bulb", 0.040, 0.030, 0.07, (32.75, ver_y + 2.53, 0.0), segs=10)

    # Chao den co dinh + bong den bat/tat rieng cho tung phong
    room_bulbs = [
        ("BulbLiving", [(36.80, flr_y + 3.65, 0.20)]),
        ("BulbCorridor", [(34.55, flr_y + 3.35, -6.20), (34.55, flr_y + 3.35, -11.50)]),
        ("BulbHanh", [(38.60, flr_y + 3.45, -8.10)]),
        ("BulbKitchen", [(37.20, flr_y + 3.15, 6.40)]),
        ("BulbWC", [(40.20, flr_y + 2.58, 11.05)]),
    ]
    for bname, pts in room_bulbs:
        BG = B.new_group(bname, origin=pts[0])
        for lx_b, ly_b, lz_b in pts:
            E.cyl("iron_gate", 0.008, 0.008, 0.36, (lx_b, ly_b + 0.19, lz_b), segs=6)
            E.cyl("iron_gate", 0.14, 0.04, 0.07, (lx_b, ly_b + 0.03, lz_b), segs=12)
            E.cyl("bulb_off", 0.038, 0.028, 0.068, (lx_b, ly_b - 0.02, lz_b), segs=10)
            BG.cyl("warm_bulb", 0.042, 0.032, 0.072, (lx_b, ly_b - 0.02, lz_b), segs=10)
    # Chao den trang tri trong phong Ba Me & phong Anh Trai (tat san)
    for lx_b, ly_b, lz_b in [(38.60, flr_y + 3.45, -4.30), (38.60, flr_y + 3.45, -11.90)]:
        E.cyl("iron_gate", 0.008, 0.008, 0.36, (lx_b, ly_b + 0.19, lz_b), segs=6)
        E.cyl("iron_gate", 0.14, 0.04, 0.07, (lx_b, ly_b + 0.03, lz_b), segs=12)
        E.cyl("bulb_off", 0.038, 0.028, 0.068, (lx_b, ly_b - 0.02, lz_b), segs=10)

    # 10) CONG TAC BAT DEN HIEN DAI CO DEN BAO DO NHO CHO MOI PHONG (dat ngay canh cua ra vao!)
    def _add_wall_switch(sx, sy, sz, normal_axis):
        # normal_axis: "+X", "-X", "+Z", "-Z"
        if normal_axis in ("+X", "-X"):
            sgn = 1.0 if normal_axis == "+X" else -1.0
            E.box("switch_white", (0.022, 0.125, 0.088), (sx, sy, sz))
            E.box("porcelain", (0.026, 0.056, 0.036), (sx + sgn * 0.007, sy, sz))
            E.box("switch_led", (0.028, 0.010, 0.010), (sx + sgn * 0.008, sy + 0.042, sz))
        else:
            sgn = 1.0 if normal_axis == "+Z" else -1.0
            E.box("switch_white", (0.088, 0.125, 0.022), (sx, sy, sz))
            E.box("porcelain", (0.036, 0.056, 0.026), (sx, sy, sz + sgn * 0.007))
            E.box("switch_led", (0.010, 0.010, 0.028), (sx, sy + 0.042, sz + sgn * 0.008))

    _add_wall_switch(33.71, flr_y + 1.28, 1.62, "+X")    # Cong tac den Phong Khach (ngay canh cua chinh)
    _add_wall_switch(35.37, flr_y + 1.28, -2.76, "-X")   # Cong tac den Hanh Lang 3 phong ngu (tranh cot Z=-2.40)
    _add_wall_switch(35.53, flr_y + 1.28, -7.32, "+X")   # Cong tac den Phong Ngu cua Hanh
    _add_wall_switch(36.52, flr_y + 1.28, 2.89, "+Z")    # Cong tac den Gian Bep (tranh cot X=36.15!)
    _add_wall_switch(38.67, flr_y + 1.28, 11.34, "-X")   # Cong tac den Nha Ve Sinh (ngay ngoai cua WC)
    _add_wall_switch(35.53, flr_y + 1.28, -3.55, "+X")   # Cong tac den Phong Ba Me (cho chuong sau)
    _add_wall_switch(35.53, flr_y + 1.28, -11.15, "+X")  # Cong tac den Phong Anh Trai (cho chuong sau)

    # -----------------------------------------------------------------
    # G. NOI THAT CHI TIET 6 KHONG GIAN TRONG NHA
    # -----------------------------------------------------------------
    # === 1. GIAN PHONG KHACH & BAN THO GIA TIEN (Z = -2.40 .. +2.80) ===
    ax = 40.80
    E.box("wood_lim", (0.95, 0.09, 2.18), (ax, flr_y + 1.26, 0.0), tile=1.0)
    E.box("red_lacquer", (0.86, 0.28, 2.04), (ax, flr_y + 1.08, 0.0))
    E.box("gold_gilt", (0.89, 0.05, 2.08), (ax, flr_y + 0.94, 0.0))
    E.box("gold_gilt", (0.89, 0.04, 1.88), (ax, flr_y + 1.10, 0.0))
    for sx_a in (-0.38, 0.38):
        for sz_a in (-0.96, 0.96):
            E.box("wood_lim", (0.11, 1.24, 0.11), (ax + sx_a, flr_y + 0.62, sz_a))
    E.box("wood_lim", (0.66, 0.05, 1.16), (ax - 0.06, flr_y + 0.56, 0.0), tile=0.8)
    E.box("red_lacquer", (0.60, 0.10, 1.08), (ax - 0.06, flr_y + 0.49, 0.0))
    for sx_sa in (-0.27, 0.27):
        for sz_sa in (-0.50, 0.50):
            E.box("wood_lim", (0.065, 0.54, 0.065), (ax - 0.06 + sx_sa, flr_y + 0.27, sz_sa))
    E.cyl("porcelain_blue", 0.15, 0.10, 0.04, (ax - 0.09, flr_y + 0.605, 0.0), segs=14)
    ay = flr_y + 1.31
    E.box("red_lacquer", (0.34, 0.16, 0.90), (ax + 0.22, ay + 0.08, 0.0))
    E.cyl("brass", 0.13, 0.16, 0.32, (ax + 0.20, ay + 0.32, 0.0), segs=14)
    E.cyl("brass", 0.10, 0.03, 0.16, (ax + 0.20, ay + 0.56, 0.0), segs=12)
    for sz_c in (-0.52, 0.52):
        E.cyl("brass", 0.08, 0.04, 0.38, (ax + 0.12, ay + 0.19, sz_c), segs=12)
    for sz_l in (-0.84, 0.84):
        E.cyl("brass", 0.06, 0.04, 0.18, (ax - 0.12, ay + 0.09, sz_l), segs=10)
        E.cyl("altar_lamp", 0.048, 0.032, 0.11, (ax - 0.12, ay + 0.23, sz_l), segs=10)
    E.cyl("porcelain_blue", 0.095, 0.105, 0.15, (ax - 0.16, ay + 0.075, 0.0), segs=14)
    for iz in (-0.025, 0.0, 0.025):
        E.cyl("red_lacquer", 0.004, 0.004, 0.24, (ax - 0.16, ay + 0.24, iz), segs=6)
    E.box("hoanh_phi", (0.08, 0.68, 1.95), (39.10, flr_y + 3.15, 0.0), rot=(0.0, 0.0, -0.14), tile=1.95)
    E.box("gold_gilt", (0.06, 0.74, 2.02), (39.14, flr_y + 3.15, 0.0), rot=(0.0, 0.0, -0.14))
    for side in (-1.0, 1.0):
        E.box("red_lacquer", (0.04, 2.08, 0.28), (41.68, flr_y + 2.02, side * 1.52))
        E.box("gold_gilt", (0.03, 2.14, 0.32), (41.70, flr_y + 2.02, side * 1.52))

    # Lich thang 12 (map full UV 0..1 khong bi cat mat cot CN!) & Anh gia dinh treo tai phong khach / dau hanh lang
    cal_x, cal_y, cal_z = 35.85, flr_y + 1.68, -2.33
    E.box("wood_lim", (0.38, 0.48, 0.016), (cal_x, cal_y, cal_z - 0.008))
    E.quad_world("doc_calendar",
                 (cal_x - 0.17, cal_y - 0.22, cal_z + 0.004), (cal_x + 0.17, cal_y - 0.22, cal_z + 0.004),
                 (cal_x + 0.17, cal_y + 0.22, cal_z + 0.004), (cal_x - 0.17, cal_y + 0.22, cal_z + 0.004),
                 (0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0))
    E.box("wood_lim", (0.04, 0.46, 0.58), (35.37, flr_y + 1.66, -3.10))
    E.quad_world("photo_family",
                 (35.345, flr_y + 1.47, -3.35), (35.345, flr_y + 1.47, -2.85),
                 (35.345, flr_y + 1.85, -2.85), (35.345, flr_y + 1.85, -3.35),
                 (0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0))

    # Bo Truong Ky & Ban Tra Phong Khach (X = 36.45, Z = 0.0)
    tk_x = 36.45
    E.box("wood_lim", (1.38, 0.06, 0.70), (tk_x, flr_y + 0.68, 0.0), tile=0.9)
    E.box("wood_carved", (1.28, 0.10, 0.60), (tk_x, flr_y + 0.60, 0.0), tile=0.8)
    for lx_t in (-0.61, 0.61):
        for lz_t in (-0.28, 0.28):
            E.box("wood_lim", (0.065, 0.66, 0.065), (tk_x + lx_t, flr_y + 0.33, lz_t))
    E.box("wood_carved", (0.42, 0.025, 0.28), (tk_x, flr_y + 0.72, 0.0))
    E.cyl("porcelain", 0.055, 0.042, 0.10, (tk_x - 0.08, flr_y + 0.78, 0.0), segs=12)
    for cx_c, cz_c in [(0.06, -0.06), (0.06, 0.06), (0.14, -0.06), (0.14, 0.06)]:
        E.cyl("porcelain", 0.022, 0.026, 0.038, (tk_x + cx_c, flr_y + 0.75, cz_c), segs=10)
    for side in (-1.0, 1.0):
        gz_b = side * 0.85
        E.box("wood_lim", (1.80, 0.06, 0.54), (tk_x, flr_y + 0.46, gz_b), tile=1.0)
        E.box("wood_carved", (1.78, 0.52, 0.06), (tk_x, flr_y + 0.75, gz_b + side * 0.24), tile=0.9)
        E.box("wood_lim", (1.84, 0.07, 0.08), (tk_x, flr_y + 1.02, gz_b + side * 0.24))
        for ex_b in (-0.87, 0.87):
            E.box("wood_lim", (0.07, 0.26, 0.52), (tk_x + ex_b, flr_y + 0.62, gz_b))
        for lx_b in (-0.82, 0.82):
            for lz_b in (-0.22, 0.22):
                E.box("wood_lim", (0.07, 0.45, 0.07), (tk_x + lx_b, flr_y + 0.225, gz_b + lz_b))

    # Tu che go kham + Dong ho qua lac dat sat vach Z = +2.80 (X = 39.05, Z = +2.42)
    tc_x, tc_z = 39.05, 2.42
    E.box("wood_lim", (1.86, 0.84, 0.54), (tc_x, flr_y + 0.74, tc_z), tile=1.0)
    E.box("wood_lim", (1.92, 0.05, 0.58), (tc_x, flr_y + 1.17, tc_z), tile=1.0)
    E.box("wood_carved", (1.82, 0.18, 0.57), (tc_x, flr_y + 0.25, tc_z), tile=0.9)
    for lx_tc in (-0.84, 0.84):
        for sz_tc in (-0.22, 0.22):
            E.box("wood_lim", (0.09, 0.32, 0.09), (tc_x + lx_tc, flr_y + 0.16, tc_z + sz_tc))
    for dx_tc in (-0.54, 0.0, 0.54):
        E.box("wood_carved", (0.48, 0.64, 0.03), (tc_x + dx_tc, flr_y + 0.74, tc_z - 0.28), tile=0.7)
        E.box("mirror_glass", (0.36, 0.48, 0.035), (tc_x + dx_tc, flr_y + 0.76, tc_z - 0.28))
    E.cyl("porcelain_blue", 0.09, 0.12, 0.38, (tc_x - 0.58, flr_y + 1.38, tc_z), segs=12)
    E.cyl("porcelain", 0.11, 0.07, 0.30, (tc_x + 0.58, flr_y + 1.34, tc_z), segs=12)
    E.box("wood_lim", (0.34, 0.78, 0.14), (tc_x, flr_y + 2.18, 2.66))
    E.cyl("porcelain", 0.11, 0.11, 0.03, (tc_x, flr_y + 2.34, 2.58), rot=(math.pi * 0.5, 0.0, 0.0), segs=14)
    E.cyl("brass", 0.045, 0.045, 0.02, (tc_x, flr_y + 1.98, 2.59), rot=(math.pi * 0.5, 0.0, 0.0), segs=12)

    # Bo 4 buc tranh go Tu Quy treo tren vach Z = -2.40
    for x_pic in (36.4, 37.3, 38.2, 39.1):
        E.box("wood_lim", (0.38, 0.96, 0.04), (x_pic, flr_y + 1.88, -2.33))
        E.box("wood_carved", (0.30, 0.84, 0.05), (x_pic, flr_y + 1.88, -2.325), tile=0.6)
        E.box("gold_gilt", (0.12, 0.54, 0.058), (x_pic, flr_y + 1.86, -2.32))

    # === 2. PHONG 1: PHONG NGU CUA BA ME (Z = -6.20 .. -2.40, X = 35.45 .. 41.80) ===
    bx_bed, bz_bed = 39.55, -4.85
    E.box("wood_lim", (2.12, 0.18, 1.74), (bx_bed, flr_y + 0.36, bz_bed), tile=1.1)
    E.box("wood_carved", (0.09, 1.08, 1.76), (bx_bed + 1.04, flr_y + 0.59, bz_bed), tile=0.9)
    E.box("wood_carved", (0.08, 0.66, 1.76), (bx_bed - 1.04, flr_y + 0.38, bz_bed), tile=0.9)
    for sx_b in (-1.02, 1.02):
        for sz_b in (-0.83, 0.83):
            E.box("wood_lim", (0.10, 1.86, 0.10), (bx_bed + sx_b, flr_y + 0.93, bz_bed + sz_b))
    for sz_b in (-0.83, 0.83):
        E.box("wood_lim", (2.10, 0.04, 0.04), (bx_bed, flr_y + 1.85, bz_bed + sz_b))
    for sx_b in (-1.02, 1.02):
        E.box("wood_lim", (0.04, 0.04, 1.70), (bx_bed + sx_b, flr_y + 1.85, bz_bed))
    E.box("bed_mat", (1.98, 0.05, 1.64), (bx_bed, flr_y + 0.47, bz_bed), tile=1.6)
    E.box("bed_quilt_tex", (0.95, 0.09, 1.58), (bx_bed - 0.45, flr_y + 0.53, bz_bed), tile=1.2)
    for pz_pil in (-0.42, 0.42):
        E.ellipsoid("pillow_cloth", (0.20, 0.08, 0.33), (bx_bed + 0.72, flr_y + 0.55, bz_bed + pz_pil), segs=12, rings=8)
    for sz_sl in (-0.09, 0.09):
        E.box("slipper_tex", (0.24, 0.03, 0.10), (bx_bed - 0.15, flr_y + 0.02, bz_bed + 1.02 + sz_sl), rot=(0.0, 0.12, 0.0), tile=0.3)

    nt_x, nt_z = 41.20, -3.15
    E.box("wood_lim", (0.52, 0.56, 0.62), (nt_x, flr_y + 0.36, nt_z), tile=0.8)
    E.box("wood_carved", (0.54, 0.22, 0.52), (nt_x - 0.01, flr_y + 0.42, nt_z), tile=0.6)
    for sx_nt in (-0.22, 0.22):
        for sz_nt in (-0.26, 0.26):
            E.box("wood_lim", (0.06, 0.12, 0.06), (nt_x + sx_nt, flr_y + 0.06, nt_z + sz_nt))
    E.cyl("wood_carved", 0.07, 0.045, 0.16, (nt_x + 0.05, flr_y + 0.72, nt_z - 0.16), segs=10)
    E.cyl("warm_bulb", 0.13, 0.085, 0.16, (nt_x + 0.05, flr_y + 0.87, nt_z - 0.16), segs=12)
    E.cyl("red_lacquer", 0.068, 0.068, 0.28, (nt_x + 0.08, flr_y + 0.78, nt_z + 0.16), segs=14)
    E.cyl("porcelain", 0.055, 0.062, 0.07, (nt_x + 0.08, flr_y + 0.95, nt_z + 0.16), segs=12)
    E.box("wood_carved", (0.20, 0.018, 0.22), (nt_x - 0.11, flr_y + 0.65, nt_z + 0.08))
    E.cyl("porcelain", 0.030, 0.026, 0.075, (nt_x - 0.12, flr_y + 0.695, nt_z + 0.13), segs=10)

    # Tu quan ao ba me (sat vach Z = -2.40) + Ruong go cu & dai radio (sat vach Z = -6.20)
    E.box("wood_lim", (1.44, 2.04, 0.62), (37.10, flr_y + 1.06, -2.82), tile=1.2)
    E.box("wood_lim", (1.50, 0.08, 0.68), (37.10, flr_y + 2.11, -2.82), tile=1.0)
    for dx_pw in (-0.34, 0.34):
        E.box("wood_carved", (0.64, 1.80, 0.04), (37.10 + dx_pw, flr_y + 1.08, -3.14), tile=0.9)
    E.box("wood_lim", (0.86, 0.48, 0.50), (37.00, flr_y + 0.26, -5.82), tile=0.8)
    E.box("wood_carved", (0.90, 0.07, 0.54), (37.00, flr_y + 0.52, -5.82), tile=0.8)
    E.box("brass", (0.08, 0.10, 0.03), (37.00, flr_y + 0.46, -5.54))
    E.box("cast_iron", (0.26, 0.15, 0.10), (37.00, flr_y + 0.63, -5.82))
    E.cyl("chrome_metal", 0.004, 0.003, 0.28, (37.11, flr_y + 0.78, -5.84), rot=(0.0, 0.0, -0.25), segs=6)

    # === 3. PHONG 2: PHONG NGU CUA MINH - HANH (Z = -10.00 .. -6.20, X = 35.45 .. 41.80) ===
    hx_bed, hz_bed = 39.55, -9.18
    E.box("wood_warm", (1.98, 0.16, 1.24), (hx_bed, flr_y + 0.35, hz_bed), tile=1.0)
    E.box("wood_carved", (0.08, 0.92, 1.26), (hx_bed + 0.98, flr_y + 0.52, hz_bed), tile=0.8)
    E.box("wood_carved", (0.07, 0.56, 1.26), (hx_bed - 0.98, flr_y + 0.34, hz_bed), tile=0.8)
    for sx_hb in (-0.95, 0.95):
        for sz_hb in (-0.58, 0.58):
            E.box("wood_lim", (0.085, 0.56, 0.085), (hx_bed + sx_hb, flr_y + 0.28, hz_bed + sz_hb))
    E.box("bed_mat", (1.86, 0.05, 1.16), (hx_bed, flr_y + 0.45, hz_bed), tile=1.4)
    E.box("bed_sheet", (1.84, 0.06, 1.14), (hx_bed, flr_y + 0.49, hz_bed))
    E.box("bed_quilt_tex", (0.92, 0.08, 1.12), (hx_bed - 0.40, flr_y + 0.54, hz_bed), tile=1.1)
    E.ellipsoid("pillow_cloth", (0.20, 0.08, 0.34), (hx_bed + 0.66, flr_y + 0.56, hz_bed), segs=12, rings=8)
    for sx_sl in (-0.09, 0.09):
        E.box("slipper_tex", (0.10, 0.03, 0.23), (hx_bed + 0.15 + sx_sl, flr_y + 0.02, hz_bed + 0.78), tile=0.3)

    # Tu dau giuong & den ngu trong phong Hanh (X = 41.20, Z = -8.10; dat MorningPhone & MorningWallet o tren!)
    E.box("wood_warm", (0.50, 0.52, 0.58), (41.20, flr_y + 0.34, -8.10), tile=0.8)
    for sx_hn in (-0.21, 0.21):
        for sz_hn in (-0.24, 0.24):
            E.box("wood_lim", (0.055, 0.12, 0.055), (41.20 + sx_hn, flr_y + 0.06, -8.10 + sz_hn))
    E.cyl("wood_carved", 0.065, 0.045, 0.16, (41.32, flr_y + 0.68, -8.10), segs=10)
    E.cyl("warm_bulb", 0.12, 0.08, 0.16, (41.32, flr_y + 0.83, -8.10), segs=12)

    # Tu quan ao Hanh (X = 36.85, Z = -6.60)
    E.box("wood_warm", (1.24, 1.92, 0.54), (36.85, flr_y + 1.00, -6.60), tile=1.1)
    E.box("wood_lim", (1.30, 0.07, 0.58), (36.85, flr_y + 1.99, -6.60), tile=1.0)
    E.box("wood_lim", (1.28, 0.08, 0.56), (36.85, flr_y + 0.04, -6.60), tile=1.0)
    for dx_hw in (-0.30, 0.30):
        E.box("wood_carved", (0.56, 1.72, 0.035), (36.85 + dx_hw, flr_y + 1.02, -6.88), tile=0.8)
    for hx_hd in (-0.06, 0.06):
        E.box("brass", (0.028, 0.13, 0.03), (36.85 + hx_hd, flr_y + 1.02, -6.91))
    # Moc treo ao canh cua phong Hanh
    E.box("wood_lim", (0.03, 0.07, 0.52), (35.53, flr_y + 1.62, -7.15))
    E.box("cloth_shirt", (0.06, 0.52, 0.28), (35.56, flr_y + 1.34, -7.18), tile=0.6)

    # Ke go thap de hanh ly cua Hanh (X = 38.25, Z = -6.58)
    lr_x, lr_z = 38.25, -6.58
    for sx_lr in (-0.36, 0.36):
        for sz_lr in (-0.19, 0.19):
            E.box("wood_lim", (0.05, 0.32, 0.05), (lr_x + sx_lr, flr_y + 0.16, lr_z + sz_lr))
    for sz_slat in np.linspace(-0.18, 0.18, 5):
        E.box("wood_warm", (0.80, 0.03, 0.055), (lr_x, flr_y + 0.325, lr_z + float(sz_slat)), tile=0.7)

    # Ban hoc cu & ke sach treo tuong cua Hanh (X = 40.15, Z = -6.58; dat MorningHelmet o goc phai ban!)
    dk_x, dk_z = 40.15, -6.58
    E.box("wood_warm", (1.36, 0.05, 0.56), (dk_x, flr_y + 0.74, dk_z), tile=0.9)
    E.box("wood_carved", (1.26, 0.11, 0.48), (dk_x, flr_y + 0.66, dk_z), tile=0.8)
    for lx_d in (-0.61, 0.61):
        for lz_d in (-0.23, 0.23):
            E.box("wood_lim", (0.055, 0.72, 0.055), (dk_x + lx_d, flr_y + 0.36, dk_z + lz_d))
    E.box("book_a", (0.20, 0.035, 0.26), (dk_x - 0.42, flr_y + 0.782, dk_z + 0.04), rot=(0.0, 0.08, 0.0), tile=0.3)
    E.box("book_b", (0.19, 0.030, 0.25), (dk_x - 0.41, flr_y + 0.815, dk_z + 0.04), rot=(0.0, -0.05, 0.0), tile=0.3)
    E.cyl("porcelain_blue", 0.038, 0.034, 0.10, (dk_x - 0.15, flr_y + 0.815, dk_z + 0.12), segs=10)
    E.box("wood_lim", (0.22, 0.28, 0.025), (dk_x - 0.02, flr_y + 0.91, dk_z + 0.16), rot=(0.16, 0.0, 0.0))
    E.box("mirror_glass", (0.18, 0.24, 0.028), (dk_x - 0.02, flr_y + 0.91, dk_z + 0.158), rot=(0.16, 0.0, 0.0))
    # Ke sach treo tuong
    E.box("wood_lim", (1.20, 0.035, 0.24), (dk_x, flr_y + 1.44, -6.38), tile=0.9)
    E.box("wood_lim", (0.035, 0.24, 0.23), (dk_x - 0.58, flr_y + 1.56, -6.38))
    E.box("wood_lim", (0.035, 0.24, 0.23), (dk_x + 0.58, flr_y + 1.56, -6.38))
    for bi, bx_bk in enumerate(np.linspace(dk_x - 0.48, dk_x + 0.12, 9)):
        mbk = "book_a" if bi % 2 == 0 else "book_b"
        bh_k = 0.20 + (bi % 3) * 0.025
        E.box(mbk, (0.042, bh_k, 0.18), (float(bx_bk), flr_y + 1.46 + bh_k * 0.5, -6.39), tile=0.25)
    # Ghe hoc go
    ch_z = -7.14
    E.box("wood_lim", (0.42, 0.045, 0.40), (dk_x - 0.10, flr_y + 0.44, ch_z), tile=0.7)
    E.box("wood_carved", (0.40, 0.42, 0.04), (dk_x - 0.10, flr_y + 0.67, ch_z - 0.18), tile=0.7)
    for lx_s in (-0.17, 0.17):
        for lz_s in (-0.16, 0.16):
            E.box("wood_lim", (0.045, 0.42, 0.045), (dk_x - 0.10 + lx_s, flr_y + 0.21, ch_z + lz_s))

    # === 4. PHONG 3: PHONG NGU ANH TRAI - ANH QUY (Z = -13.80 .. -10.00, X = 35.45 .. 41.80) ===
    q_bx, q_bz = 39.55, -12.90
    E.box("wood_lim", (2.00, 0.17, 1.30), (q_bx, flr_y + 0.35, q_bz), tile=1.0)
    E.box("wood_carved", (0.08, 0.90, 1.32), (q_bx + 0.98, flr_y + 0.50, q_bz), tile=0.8)
    E.box("wood_carved", (0.07, 0.55, 1.32), (q_bx - 0.98, flr_y + 0.33, q_bz), tile=0.8)
    for sx_qb in (-0.95, 0.95):
        for sz_qb in (-0.61, 0.61):
            E.box("wood_lim", (0.085, 0.56, 0.085), (q_bx + sx_qb, flr_y + 0.28, q_bz + sz_qb))
    E.box("bed_mat", (1.88, 0.05, 1.22), (q_bx, flr_y + 0.45, q_bz), tile=1.4)
    E.box("bed_quilt_tex", (0.72, 0.11, 1.12), (q_bx - 0.48, flr_y + 0.53, q_bz), tile=1.0)
    E.ellipsoid("pillow_cloth", (0.20, 0.08, 0.34), (q_bx + 0.66, flr_y + 0.54, q_bz), segs=12, rings=8)
    # Tu quan ao & ban so sach trai bo cua anh Quy + thung go cu
    E.box("wood_lim", (1.26, 1.96, 0.56), (36.85, flr_y + 1.02, -10.42), tile=1.1)
    E.box("wood_lim", (1.32, 0.07, 0.60), (36.85, flr_y + 2.02, -10.42), tile=1.0)
    for dx_qw in (-0.30, 0.30):
        E.box("wood_carved", (0.56, 1.74, 0.035), (36.85 + dx_qw, flr_y + 1.04, -10.71), tile=0.8)
    E.box("wood_lim", (1.24, 0.05, 0.56), (40.15, flr_y + 0.74, -10.42), tile=0.9)
    for lx_qd in (-0.56, 0.56):
        for lz_qd in (-0.23, 0.23):
            E.box("wood_lim", (0.055, 0.72, 0.055), (40.15 + lx_qd, flr_y + 0.36, -10.42 + lz_qd))
    E.box("book_a", (0.24, 0.04, 0.30), (39.85, flr_y + 0.785, -10.42), rot=(0.0, 0.14, 0.0), tile=0.3)
    E.box("book_b", (0.22, 0.035, 0.28), (40.32, flr_y + 0.782, -10.40), rot=(0.0, -0.10, 0.0), tile=0.3)
    E.box("wood_lim", (0.42, 0.045, 0.40), (40.15, flr_y + 0.44, -10.98), tile=0.7)
    for lx_qs in (-0.17, 0.17):
        for lz_qs in (-0.16, 0.16):
            E.box("wood_lim", (0.045, 0.42, 0.045), (40.15 + lx_qs, flr_y + 0.21, -10.98 + lz_qs))
    E.box("wood_warm", (0.76, 0.52, 0.54), (36.85, flr_y + 0.26, -13.30), tile=0.8)

    # === 5. GIAN BEP & PHONG AN BANG GO (Z = +2.80 .. +12.30, X = 33.62 .. 41.80) ===
    # Ban an tron + 4 ghe tua + mam dong (X = 36.25, Z = +6.15)
    E.cyl("wood_lim", 0.70, 0.70, 0.06, (bx_r, flr_y + 0.74, bz_r), segs=22, tile=1.1)
    E.cyl("wood_lim", 0.11, 0.14, 0.68, (bx_r, flr_y + 0.38, bz_r), segs=14)
    E.cyl("wood_lim", 0.38, 0.42, 0.06, (bx_r, flr_y + 0.03, bz_r), segs=14)
    E.cyl("brass", 0.34, 0.32, 0.018, (bx_r, flr_y + 0.778, bz_r), segs=18)
    for ca_i in range(4):
        ang_c = ca_i * math.pi * 0.5 + 0.38
        cx_ch, cz_ch = bx_r + 0.94 * math.cos(ang_c), bz_r + 0.94 * math.sin(ang_c)
        E.box("wood_lim", (0.42, 0.045, 0.42), (cx_ch, flr_y + 0.45, cz_ch), rot=(0.0, -ang_c, 0.0))
        E.box("wood_carved", (0.045, 0.46, 0.40), (cx_ch + 0.18 * math.cos(ang_c), flr_y + 0.70, cz_ch + 0.18 * math.sin(ang_c)), rot=(0.0, -ang_c, 0.0))
        for sx_c in (-0.17, 0.17):
            for sz_c in (-0.17, 0.17):
                lx_w = cx_ch + sx_c * math.cos(ang_c) - sz_c * math.sin(ang_c)
                lz_w = cz_ch + sx_c * math.sin(ang_c) + sz_c * math.cos(ang_c)
                E.box("wood_lim", (0.045, 0.44, 0.045), (lx_w, flr_y + 0.22, lz_w))

    # Be bep go mat gach do + Lo cui & noi gang + am inox (X = 41.15, Z = 3.05 .. 6.15)
    st_x = 41.18
    E.box("wood_warm", (0.96, 0.82, 3.12), (st_x, flr_y + 0.41, 4.60), tile=1.2)
    E.box("courtyard_tile", (1.02, 0.06, 3.16), (st_x, flr_y + 0.84, 4.60), tile=0.9)
    E.box("brick_wall", (0.10, 0.22, 0.92), (st_x + 0.25, flr_y + 0.98, 4.10), tile=0.6)
    for bz_w in (3.67, 4.10, 4.53):
        E.box("brick_wall", (0.58, 0.22, 0.08), (st_x - 0.03, flr_y + 0.98, bz_w), tile=0.6)
    for bz_f in (3.88, 4.32):
        E.cyl("ember_glow", 0.13, 0.14, 0.035, (st_x - 0.07, flr_y + 0.89, bz_f), segs=12)
        E.limb("wood_lim", (st_x - 0.37, flr_y + 0.89, bz_f - 0.04), (st_x - 0.03, flr_y + 0.90, bz_f + 0.03), 0.022, 0.018, segs=8)
        E.torus("cast_iron", 0.135, 0.012, (st_x - 0.07, flr_y + 1.095, bz_f), major_segs=14, minor_segs=6)
    E.cyl("cast_iron", 0.155, 0.145, 0.18, (st_x - 0.07, flr_y + 1.19, 3.88), segs=16)
    E.cyl("cast_iron", 0.17, 0.05, 0.035, (st_x - 0.07, flr_y + 1.295, 3.88), segs=16)
    E.cyl("wood_lim", 0.024, 0.020, 0.03, (st_x - 0.07, flr_y + 1.32, 3.88), segs=10)
    E.cyl("chrome_metal", 0.125, 0.105, 0.15, (st_x - 0.07, flr_y + 1.175, 4.32), segs=14)
    E.cyl("chrome_metal", 0.075, 0.075, 0.02, (st_x - 0.07, flr_y + 1.255, 4.32), segs=12)
    E.limb("chrome_metal", (st_x - 0.17, flr_y + 1.15, 4.32), (st_x - 0.25, flr_y + 1.25, 4.32), 0.018, 0.012, segs=8)
    E.torus("cast_iron", 0.085, 0.010, (st_x - 0.07, flr_y + 1.27, 4.32), rot=(math.pi * 0.5, 0.0, 0.0), major_segs=12, minor_segs=6)
    E.cyl("wood_warm", 0.16, 0.16, 0.04, (st_x - 0.10, flr_y + 0.89, 5.15), segs=16)
    for jz in (5.55, 5.77, 5.99):
        E.cyl("porcelain", 0.046, 0.046, 0.13, (st_x + 0.03, flr_y + 0.935, jz), segs=12)
        E.cyl("wood_lim", 0.049, 0.044, 0.022, (st_x + 0.03, flr_y + 1.01, jz), segs=12)

    # === CHO RUA CHEN KHEP KIN KHONG THIEU GOC (X = 40.68 .. 41.74, Z = 6.18 .. 9.75) ===
    # Ap sat vach hau X=41.80 va vach WC Z=9.80, co tu go duoi, mat da/gach, bon inox lom, voi cong, nuoc rua chen & ke up chen
    # 1) Tu duoi bon rua kin 4 mat + chan de (khong ho gam, khong thieu goc)
    E.box("wood_lim", (0.98, 0.66, 3.56), (41.22, flr_y + 0.33, 7.97), tile=1.1)
    # 3 canh tu go cham phia truoc tu rua chen
    for dz_sc in (6.80, 7.95, 9.10):
        E.box("wood_carved", (0.035, 0.62, 0.96), (40.71, flr_y + 0.42, dz_sc), tile=0.7)
        E.box("brass", (0.028, 0.11, 0.025), (40.68, flr_y + 0.56, dz_sc - 0.36))
    # 2) Khung bao quanh bon rua (mat ban op da/gach tu Y=0.66..0.87, chua khoang lom tai Z=7.35..8.35, X=40.82..41.58)
    # Phan trai bon rua (Z = 6.18 .. 7.35)
    E.box("wood_lim", (0.98, 0.16, 1.18), (41.22, flr_y + 0.74, 6.77), tile=0.9)
    E.box("stone_blue", (1.04, 0.055, 1.19), (41.21, flr_y + 0.845, 6.77), tile=0.8)
    # Phan phai bon rua / khu up chen (Z = 8.35 .. 9.75)
    E.box("wood_lim", (0.98, 0.16, 1.40), (41.22, flr_y + 0.74, 9.05), tile=0.9)
    E.box("stone_blue", (1.04, 0.055, 1.41), (41.21, flr_y + 0.845, 9.05), tile=0.8)
    # Mep truoc & mep sau bon rua (Z = 7.35 .. 8.35)
    E.box("stone_blue", (0.16, 0.21, 1.04), (40.76, flr_y + 0.765, 7.85), tile=0.6)
    E.box("stone_blue", (0.20, 0.21, 1.04), (41.63, flr_y + 0.765, 7.85), tile=0.6)
    # 3) Long bon rua inox lom 5 mat day du (day + 4 thanh inox ben trong + lo thoat nuoc)
    E.box("steel_sink", (0.72, 0.03, 1.00), (41.18, flr_y + 0.675, 7.85))
    E.box("steel_sink", (0.03, 0.19, 1.00), (40.84, flr_y + 0.77, 7.85))
    E.box("steel_sink", (0.03, 0.19, 1.00), (41.52, flr_y + 0.77, 7.85))
    E.box("steel_sink", (0.70, 0.19, 0.03), (41.18, flr_y + 0.77, 7.36))
    E.box("steel_sink", (0.70, 0.19, 0.03), (41.18, flr_y + 0.77, 8.34))
    E.cyl("iron_gate", 0.042, 0.042, 0.012, (41.22, flr_y + 0.692, 7.85), segs=12)  # lo loc rac
    # 4) Vach gach men chong ban op kin tuong sau & tuong hong WC (khong khe ho!)
    E.box("tile_sink", (0.06, 0.76, 3.58), (41.71, flr_y + 1.24, 7.97), tile=0.65)
    E.box("tile_sink", (1.04, 0.76, 0.06), (41.22, flr_y + 1.24, 9.73), tile=0.65)
    E.box("wood_lim", (0.09, 0.05, 3.60), (41.70, flr_y + 1.63, 7.97), tile=1.0)
    E.box("wood_lim", (1.06, 0.05, 0.09), (41.21, flr_y + 1.63, 9.72), tile=1.0)
    # 5) Voi nuoc inox co ngong cong + van gat
    E.cyl("chrome_metal", 0.022, 0.022, 0.24, (41.58, flr_y + 0.99, 7.85), segs=10)
    E.limb("chrome_metal", (41.58, flr_y + 1.11, 7.85), (41.48, flr_y + 1.18, 7.85), 0.016, 0.015, segs=8)
    E.limb("chrome_metal", (41.48, flr_y + 1.18, 7.85), (41.36, flr_y + 1.13, 7.85), 0.015, 0.014, segs=8)
    E.cyl("chrome_metal", 0.014, 0.014, 0.055, (41.36, flr_y + 1.10, 7.85), segs=8)
    E.limb("chrome_metal", (41.56, flr_y + 0.92, 7.85), (41.50, flr_y + 0.95, 7.95), 0.008, 0.007, segs=6)
    # 6) Chai nuoc rua chen mau xanh + mieng rua chen vang ben trai bon rua
    E.cyl("soap_green", 0.036, 0.032, 0.16, (41.38, flr_y + 0.955, 7.12), segs=12)
    E.cyl("porcelain", 0.016, 0.012, 0.04, (41.38, flr_y + 1.055, 7.12), segs=10)
    E.box("sponge_yellow", (0.095, 0.032, 0.068), (41.18, flr_y + 0.89, 7.18), rot=(0.0, 0.25, 0.0))
    # 7) Ke up chen 2 tang co khay hung nuoc ben phai bon rua (Z = 8.60 .. 9.50)
    E.box("steel_sink", (0.44, 0.02, 0.82), (rk_x, flr_y + 0.885, rk_z))
    for sx_rk in (-0.20, 0.20):
        for sz_rk in (-0.38, 0.38):
            E.cyl("chrome_metal", 0.009, 0.009, 0.42, (rk_x + sx_rk, flr_y + 1.09, rk_z + sz_rk), segs=8)
    for ry_rk in (0.93, 1.24):
        for dz_rk in np.linspace(-0.34, 0.34, 9):
            E.cyl("chrome_metal", 0.005, 0.005, 0.40, (rk_x, flr_y + ry_rk, rk_z + float(dz_rk)), rot=(0.0, 0.0, math.pi * 0.5), segs=6)

    # Chan bat go song con tien & Chum nuoc gom (X = 34.25, Z = +10.15)
    cb_x, cb_z = 34.25, 10.15
    for sx_cb in (-0.25, 0.25):
        for sz_cb in (-0.71, 0.71):
            E.box("wood_lim", (0.06, 1.60, 0.06), (cb_x + sx_cb, flr_y + 0.80, cb_z + sz_cb))
    E.box("wood_warm", (0.50, 0.70, 1.40), (cb_x - 0.02, flr_y + 0.47, cb_z), tile=1.0)
    for sz_cd in (-0.34, 0.34):
        E.box("wood_carved", (0.03, 0.62, 0.64), (cb_x + 0.24, flr_y + 0.47, cb_z + sz_cd), tile=0.7)
    for sy_sh in (0.84, 1.22, 1.58):
        E.box("wood_lim", (0.56, 0.045, 1.48), (cb_x, flr_y + sy_sh, cb_z), tile=0.9)
    for bz_sp in np.linspace(cb_z - 0.62, cb_z + 0.62, 9):
        E.cyl("wood_carved", 0.012, 0.012, 0.72, (cb_x - 0.24, flr_y + 1.21, float(bz_sp)), segs=6)
    for bz_st in (cb_z - 0.46, cb_z - 0.16, cb_z + 0.14, cb_z + 0.44):
        E.cyl("porcelain", 0.055, 0.082, 0.11, (cb_x + 0.04, flr_y + 0.92, bz_st), segs=12)
        E.cyl("porcelain_blue", 0.084, 0.086, 0.018, (cb_x + 0.04, flr_y + 0.985, bz_st), segs=12)
    for bz_pl in (cb_z - 0.38, cb_z - 0.05, cb_z + 0.28):
        E.cyl("porcelain", 0.095, 0.105, 0.045, (cb_x + 0.03, flr_y + 1.27, bz_pl), segs=12)
    E.ellipsoid("red_lacquer", (0.34, 0.44, 0.34), (34.35, flr_y + 0.44, 11.62), segs=14, rings=10)
    E.cyl("wood_warm", 0.24, 0.24, 0.04, (34.35, flr_y + 0.88, 11.62), segs=12)

    # === 6. NHA VE SINH BANG GO KHEP KIN (X = 38.75 .. 41.80, Z = +9.80 .. +12.30) ===
    E.box("porcelain", (0.24, 0.40, 0.40), (41.48, flr_y + 0.62, 11.65))
    E.box("porcelain", (0.26, 0.04, 0.42), (41.48, flr_y + 0.83, 11.65))
    E.cyl("chrome_metal", 0.024, 0.024, 0.02, (41.48, flr_y + 0.86, 11.65), segs=10)
    E.cyl("porcelain", 0.17, 0.22, 0.40, (41.12, flr_y + 0.20, 11.65), segs=16)
    E.ellipsoid("porcelain", (0.25, 0.055, 0.20), (41.10, flr_y + 0.41, 11.65), segs=16, rings=8)

    sx_b0, sz_b0 = 39.95, 11.92
    E.box("wood_lim", (0.76, 0.78, 0.48), (sx_b0, flr_y + 0.39, sz_b0 + 0.02), tile=0.8)
    for sc_z in (-0.18, 0.18):
        E.box("wood_carved", (0.34, 0.64, 0.03), (sx_b0 + sc_z, flr_y + 0.39, sz_b0 - 0.23), tile=0.6)
    E.box("porcelain", (0.58, 0.04, 0.42), (sx_b0, flr_y + 0.80, sz_b0))
    E.box("porcelain", (0.58, 0.11, 0.055), (sx_b0, flr_y + 0.855, sz_b0 - 0.182))
    E.box("porcelain", (0.58, 0.11, 0.075), (sx_b0, flr_y + 0.855, sz_b0 + 0.172))
    E.box("porcelain", (0.055, 0.11, 0.30), (sx_b0 - 0.262, flr_y + 0.855, sz_b0))
    E.box("porcelain", (0.055, 0.11, 0.30), (sx_b0 + 0.262, flr_y + 0.855, sz_b0))
    E.cyl("chrome_metal", 0.025, 0.025, 0.01, (sx_b0, flr_y + 0.822, sz_b0 - 0.01), segs=10)
    E.cyl("chrome_metal", 0.018, 0.018, 0.15, (sx_b0, flr_y + 0.96, sz_b0 + 0.16), segs=10)
    E.limb("chrome_metal", (sx_b0, flr_y + 1.02, sz_b0 + 0.16), (sx_b0, flr_y + 1.00, sz_b0 + 0.05), 0.014, 0.012, segs=8)
    E.box("wood_lim", (0.64, 0.84, 0.04), (sx_b0, flr_y + 1.56, 12.20))
    E.box("mirror_glass", (0.54, 0.74, 0.05), (sx_b0, flr_y + 1.56, 12.19))

    tx_w, tz_w = 41.22, 10.32
    tw_x, tw_z, tw_h, tw_t = 0.82, 0.78, 0.68, 0.075
    E.box("floor_wc", (tw_x, 0.06, tw_z), (tx_w, flr_y + 0.03, tz_w), tile=0.6)
    E.box("floor_wc", (tw_x, tw_h, tw_t), (tx_w, flr_y + tw_h * 0.5, tz_w - (tw_z - tw_t) * 0.5), tile=0.6)
    E.box("floor_wc", (tw_x, tw_h, tw_t), (tx_w, flr_y + tw_h * 0.5, tz_w + (tw_z - tw_t) * 0.5), tile=0.6)
    E.box("floor_wc", (tw_t, tw_h, tw_z - 2 * tw_t), (tx_w - (tw_x - tw_t) * 0.5, flr_y + tw_h * 0.5, tz_w), tile=0.6)
    E.box("floor_wc", (tw_t, tw_h, tw_z - 2 * tw_t), (tx_w + (tw_x - tw_t) * 0.5, flr_y + tw_h * 0.5, tz_w), tile=0.6)
    E.box("paddy_water", (tw_x - 2 * tw_t + 0.01, 0.04, tw_z - 2 * tw_t + 0.01), (tx_w, flr_y + 0.53, tz_w))
    E.cyl("chrome_metal", 0.02, 0.02, 0.18, (41.56, flr_y + 0.90, tz_w), rot=(0.0, 0.0, math.pi * 0.5), segs=8)
    E.cyl("chrome_metal", 0.016, 0.014, 0.06, (41.48, flr_y + 0.87, tz_w), segs=8)
    E.cyl("red_lacquer", 0.075, 0.095, 0.10, (tx_w - 0.10, flr_y + 0.58, tz_w - 0.02), segs=12, caps=False)
    E.cyl("red_lacquer", 0.075, 0.075, 0.012, (tx_w - 0.10, flr_y + 0.535, tz_w - 0.02), segs=12)
    E.box("red_lacquer", (0.12, 0.018, 0.026), (tx_w - 0.22, flr_y + 0.62, tz_w - 0.02), rot=(0.0, 0.0, 0.15))
    E.cyl("wood_lim", 0.016, 0.016, 0.65, (39.55, flr_y + 1.38, 9.90), rot=(0.0, 0.0, math.pi * 0.5), segs=8)
    E.box("cloth_towel", (0.36, 0.48, 0.04), (39.55, flr_y + 1.15, 9.92), tile=0.5)

    # --- Markers ---
    B.add_marker("MARK_PathStart", (0.2, 0.05, 0.0))
    B.add_marker("MARK_Gate", (24.2, cy_y, 0.0))
    B.add_marker("MARK_Courtyard", (27.8, cy_y, 0.0))
    B.add_marker("MARK_Porch", (32.5, ver_y, 0.0))
    B.add_marker("MARK_DoorCenter", (33.62, flr_y, 0.0))
    B.add_marker("MARK_LivingRoom", (36.2, flr_y, 0.0))
    B.add_marker("MARK_ParentsRoom", (38.2, flr_y, -4.3))
    B.add_marker("MARK_HanhRoom", (38.2, flr_y, -8.1))
    B.add_marker("MARK_BrotherRoom", (38.2, flr_y, -11.9))
    B.add_marker("MARK_Kitchen", (36.3, flr_y, 6.2))
    B.add_marker("MARK_Sink", (40.5, flr_y, 7.85))
    B.add_marker("MARK_Bathroom", (40.0, flr_y, 10.9))

    B.export(OUT_GLB)


if __name__ == "__main__":
    build_house_scene()
