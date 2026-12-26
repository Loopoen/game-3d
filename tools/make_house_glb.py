#!/usr/bin/env python3
"""Tao model 3D glTF 2.0 Binary (Assets/Models/house_3gian.glb) bang pure Python (glb_kit):
Khuon vien nha go 3 gian kha gia + nha ngang bep go & nha ve sinh noi lien:
1. Duong mon dat dap cao di giua hai canh ruong lua ban dem
2. Cong gach mai ngoi, tuong rao gach, san gach do Bat Trang, hang cau truoc san, be nuoc mua
3. Bac tam cap da xanh, hien nha cot go lim, lan can con tien go
4. Nha Chinh 3 Gian Bang Go + Nha Ngang Bep & WC Bang Go (tat ca di lai kham pha duoc):
   - GIAN PHONG KHACH & GIAN THO (Z = -2.4 .. +5.4, X = 33.62 .. 40.36):
     Ban tho gia tien son son thep vang, hoanh phi cau doi, bo truong ky salon go gu, am chen tra,
     tu che / tu trung bay go kham, dong ho qua lac go, tranh go tu quy.
   - PHONG NGU BANG GO (Gian trai Z = -6.9 .. -2.4, X = 33.62 .. 40.36):
     Vach ngan go rieng biet co khung cua & canh cua go xoay ban le (DoorBedroom),
     giuong go cham lon (nem, chan gap, 2 goi, khung coc man go), tu dau giuong + den ngu am,
     tu quan ao go 2 canh, ban go & guong soi.
   - GIAN BEP BANG GO (Nha ngang noi lien phia phai Z = +5.4 .. +11.6, X = 33.62 .. 41.20):
     Thong truc tiep tu Phong Khach qua khung vom go rong (X = 35.2 .. 37.2, Z = +5.4),
     co ban an tron go 4 ghe, chan bat go song con tien xep bat dia su, be bep go mat gach + bep nau
     (noi gang, am nuoc, thot go, lo gia vi, than hong am), chum nuoc gom, cua so song go.
   - NHA VE SINH BANG GO (Khep kin cuoi gian bep Z = +9.1 .. +11.6, X = 38.1 .. 41.20):
     Vach go kin, cua go xoay ban le (DoorWC), san gach chong tron, bon cau su, bon rua mat + ke go
     + guong soi khung go, voi nuoc + be nuoc nho & gao muc, thanh treo khan, den tran nho.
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

    # 1) tex_dirt_path.png
    p_dirt = os.path.join(TEX_DIR, "tex_dirt_path.png")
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

    # 2) tex_dark_wood.png
    p_dwood = os.path.join(TEX_DIR, "tex_dark_wood.png")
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

    # 3) tex_courtyard_tile.png
    p_ctile = os.path.join(TEX_DIR, "tex_courtyard_tile.png")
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

    # 4) tex_hoanh_phi.png
    p_hp = os.path.join(TEX_DIR, "tex_hoanh_phi.png")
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

    # --- Vat lieu PBR ---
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
    B.add_mat("wood_lim", (1.0, 1.0, 1.0), rough=0.36, tex_file="tex_dark_wood.png")
    B.add_mat("wood_carved", (0.80, 0.64, 0.50), rough=0.42, tex_file="tex_dark_wood.png")
    B.add_mat("wood_warm", (0.90, 0.78, 0.64), rough=0.50, tex_file="tex_wood.png")
    B.add_mat("iron_gate", (0.14, 0.16, 0.15), rough=0.48, metal=0.78)
    B.add_mat("chrome_metal", (0.76, 0.78, 0.80), rough=0.18, metal=0.92)
    B.add_mat("mirror_glass", (0.72, 0.78, 0.82), rough=0.05, metal=0.95)
    B.add_mat("palm_trunk", (0.38, 0.36, 0.30), rough=0.88)
    B.add_mat("palm_leaf", (0.12, 0.27, 0.10), rough=0.80, double_sided=True)
    B.add_mat("red_lacquer", (0.46, 0.08, 0.07), rough=0.34)
    B.add_mat("gold_gilt", (0.86, 0.68, 0.24), rough=0.28, metal=0.82)
    B.add_mat("hoanh_phi", (1.0, 1.0, 1.0), rough=0.36, tex_file="tex_hoanh_phi.png")
    B.add_mat("brass", (0.78, 0.62, 0.26), rough=0.26, metal=0.88)
    B.add_mat("porcelain", (0.88, 0.89, 0.90), rough=0.18)
    B.add_mat("porcelain_blue", (0.28, 0.40, 0.58), rough=0.22)
    B.add_mat("bed_sheet", (0.86, 0.83, 0.76), rough=0.90)
    B.add_mat("bed_quilt", (0.22, 0.30, 0.42), rough=0.92)
    B.add_mat("pillow_cloth", (0.82, 0.76, 0.68), rough=0.88)
    B.add_mat("cast_iron", (0.16, 0.16, 0.17), rough=0.62, metal=0.65)
    B.add_mat("ember_glow", (1.0, 0.32, 0.08), rough=0.40, emit=(1.0, 0.26, 0.05))
    B.add_mat("altar_lamp", (1.0, 0.35, 0.15), rough=0.30, emit=(1.0, 0.28, 0.08))
    B.add_mat("warm_bulb", (1.0, 0.90, 0.68), rough=0.20, emit=(1.0, 0.82, 0.48))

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
    # B. CONG GACH MAI NGOI, TUONG RAO & SAN GACH DO MO RONG (Z = -9.0 .. +12.6)
    # -----------------------------------------------------------------
    cy_y = 0.52
    # San gach do mo rong sang phia phai de bao trum mat truoc gian bep go
    E.box("courtyard_tile", (8.6, 0.24, 21.6), (28.2, cy_y - 0.12, 1.8), tile=1.6)
    gate_x = 24.2
    for sz in (-1.62, 1.62):
        E.box("brick_wall", (0.56, 2.35, 0.56), (gate_x, cy_y + 1.175, sz), tile=1.1)
        E.box("stone_blue", (0.68, 0.14, 0.68), (gate_x, cy_y + 0.07, sz), tile=1.0)
        E.box("plaster_wall", (0.66, 0.14, 0.66), (gate_x, cy_y + 2.38, sz), tile=1.0)
    E.box("wood_lim", (0.42, 0.20, 3.95), (gate_x, cy_y + 2.52, 0.0), tile=1.2)
    E.box("roof_tile", (1.15, 0.10, 4.35), (gate_x - 0.24, cy_y + 2.74, 0.0), rot=(0.0, 0.0, 0.36), tile=1.2)
    E.box("roof_tile", (1.15, 0.10, 4.35), (gate_x + 0.24, cy_y + 2.74, 0.0), rot=(0.0, 0.0, -0.36), tile=1.2)
    E.box("plaster_wall", (0.18, 0.14, 4.40), (gate_x, cy_y + 2.94, 0.0), tile=1.0)
    for side in (-1.0, 1.0):
        E.box("iron_gate", (1.15, 1.72, 0.05), (gate_x + 0.62, cy_y + 0.94, side * 1.30), rot=(0.0, side * 0.12, 0.0))

    # Tuong rao truoc trai (-9.0..-1.9) va truoc phai (+1.9..+12.6)
    E.box("brick_wall", (0.24, 1.25, 7.15), (gate_x, cy_y + 0.625, -5.48), tile=1.3)
    E.box("plaster_wall", (0.30, 0.08, 7.20), (gate_x, cy_y + 1.28, -5.48), tile=1.5)
    E.box("brick_wall", (0.24, 1.25, 10.75), (gate_x, cy_y + 0.625, 7.28), tile=1.3)
    E.box("plaster_wall", (0.30, 0.08, 10.80), (gate_x, cy_y + 1.28, 7.28), tile=1.5)
    # Tuong bao hong trai (Z=-9.0), hong phai (Z=+12.6) va tuong hau (X=42.2)
    E.box("brick_wall", (18.2, 1.35, 0.24), (33.2, cy_y + 0.675, -9.0), tile=1.3)
    E.box("brick_wall", (18.2, 1.35, 0.24), (33.2, cy_y + 0.675, 12.6), tile=1.3)
    E.box("brick_wall", (0.24, 1.45, 21.8), (42.2, cy_y + 0.725, 1.8), tile=1.3)

    # Hang cau kieng truoc san + be nuoc mua
    for z_palm in (-7.55, 10.85):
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
    E.box("plaster_wall", (1.45, 1.05, 1.85), (30.4, cy_y + 0.525, 10.8), tile=1.2)
    E.box("stone_blue", (1.55, 0.08, 1.95), (30.4, cy_y + 1.08, 10.8), tile=1.2)
    for side in (-1.0, 1.0):
        E.cyl("porcelain_blue", 0.20, 0.27, 0.38, (30.1, cy_y + 0.19, side * 2.85), segs=12)
        E.cyl("palm_leaf", 0.30, 0.12, 0.48, (30.1, cy_y + 0.58, side * 2.85), segs=10)

    # -----------------------------------------------------------------
    # C. NEN NHA CHINH 3 GIAN + NHA NGANG BEP & NHA VE SINH
    # -----------------------------------------------------------------
    ver_y = 0.97
    flr_y = 1.00
    # De da xanh toan khoi (Z = -7.2 .. +11.8, X = 31.7 .. 41.3)
    E.box("stone_blue", (9.65, ver_y - cy_y + 0.08, 19.1), (36.50, (cy_y + ver_y) * 0.5 - 0.04, 2.30), tile=1.4)
    # Mat hien truoc (X = 31.7 .. 33.62, Z = -7.0 .. +11.6)
    E.box("courtyard_tile", (1.95, 0.06, 18.7), (32.65, ver_y - 0.02, 2.30), tile=1.2)
    # San gach bong co cho Nha chinh (Phong ngu + Phong khach) & Gian Bep (Z = -7.0 .. +11.6, X = 33.62 .. 41.2)
    E.box("floor_home", (7.55, 0.08, 18.6), (37.40, flr_y - 0.03, 2.30), tile=1.35)
    # San gach men chong tron rieng cho Nha Ve Sinh (X = 38.15 .. 41.15, Z = +9.10 .. +11.55)
    E.box("floor_wc", (2.98, 0.085, 2.44), (39.65, flr_y - 0.025, 10.32), tile=0.9)

    # Bac tam cap da xanh chinh (Z = -2.45 .. +2.45)
    for sx_p, sy_top in [(30.70, cy_y + 0.15), (31.10, cy_y + 0.30), (31.50, cy_y + 0.45)]:
        hs = sy_top - cy_y
        E.box("stone_blue", (0.42, hs, 4.90), (sx_p, cy_y + hs * 0.5, 0.0), tile=1.2)
    for side in (-1.0, 1.0):
        E.box("stone_blue", (1.45, 0.24, 0.20), (31.12, cy_y + 0.32, side * 2.52), rot=(0.0, 0.0, 0.34), tile=1.0)

    # -----------------------------------------------------------------
    # D. KHUNG COT GO LIM, VI KEO CHONG RUONG & MAI NGOI (NHA CHINH + GIAN BEP)
    # -----------------------------------------------------------------
    # Cot nha chinh 3 gian (Z = -6.85, -2.40, +2.40, +5.40) + Gian bep (Z = +8.50, +11.55)
    main_bay_z = [-6.85, -2.40, 2.40, 5.40]
    col_specs = [
        (31.95, ver_y, 2.85, 0.135),
        (33.62, flr_y, 3.35, 0.145),
        (35.55, flr_y, 4.18, 0.175),
        (38.45, flr_y, 4.18, 0.175),
        (40.36, flr_y, 3.35, 0.145),
    ]
    for zc in main_bay_z:
        for xc, yb, ch, rad in col_specs:
            # Khong dat cot giua cua thong sang bep (Z=5.40, X=35.55 va 38.45 van o 2 ben hoac sat vach)
            E.cyl("stone_blue", rad * 1.45, rad * 1.16, 0.14, (xc, yb + 0.07, zc), segs=16, tile=0.8)
            E.cyl("wood_lim", rad, rad * 0.90, ch - 0.14, (xc, yb + 0.14 + (ch - 0.14) * 0.5, zc), segs=18, tile=1.4)
        E.box("wood_lim", (3.10, 0.22, 0.18), (37.00, flr_y + 4.10, zc), tile=1.5)
        E.box("wood_lim", (2.15, 0.18, 0.16), (34.58, flr_y + 3.72, zc), rot=(0.0, 0.0, 0.39), tile=1.4)
        E.box("wood_lim", (2.15, 0.18, 0.16), (39.42, flr_y + 3.72, zc), rot=(0.0, 0.0, -0.39), tile=1.4)
        E.box("wood_lim", (1.95, 0.16, 0.15), (32.78, flr_y + 3.10, zc), rot=(0.0, 0.0, 0.28), tile=1.4)
        E.box("wood_carved", (1.65, 0.18, 0.16), (37.00, flr_y + 4.52, zc), tile=1.2)
        E.cyl("wood_lim", 0.11, 0.10, 0.72, (37.00, flr_y + 4.50, zc), segs=14)

    # Cot go cho Gian Bep & WC (Z = +8.50, +11.55; mai bep thap hon nha chinh mot chut, dung kieu nha ngang go)
    kit_col_specs = [
        (31.95, ver_y, 2.55, 0.125),
        (33.62, flr_y, 2.95, 0.135),
        (37.40, flr_y, 3.65, 0.150),
        (41.15, flr_y, 2.95, 0.135),
    ]
    for zc in [8.50, 11.55]:
        for xc, yb, ch, rad in kit_col_specs:
            if zc == 8.50 and xc == 37.40:
                continue  # de thoang giua gian bep
            E.cyl("stone_blue", rad * 1.4, rad * 1.15, 0.13, (xc, yb + 0.065, zc), segs=14)
            E.cyl("wood_lim", rad, rad * 0.90, ch - 0.13, (xc, yb + 0.13 + (ch - 0.13) * 0.5, zc), segs=16, tile=1.4)
        E.box("wood_lim", (4.0, 0.18, 0.15), (35.50, flr_y + 3.28, zc), rot=(0.0, 0.0, 0.18), tile=1.4)
        E.box("wood_lim", (4.0, 0.18, 0.15), (39.30, flr_y + 3.28, zc), rot=(0.0, 0.0, -0.18), tile=1.4)

    # Xa ngang & thuong luong nha chinh (Z = -7.0 .. +5.55)
    for xb, yb, szb in [
        (31.95, ver_y + 2.82, (0.18, 0.20)),
        (33.62, flr_y + 3.32, (0.18, 0.22)),
        (35.55, flr_y + 4.12, (0.20, 0.24)),
        (38.45, flr_y + 4.12, (0.20, 0.24)),
        (40.36, flr_y + 3.32, (0.18, 0.22)),
        (37.00, flr_y + 4.92, (0.22, 0.24)),
    ]:
        E.box("wood_lim", (szb[0], szb[1], 12.65), (xb, yb, -0.72), tile=2.0)

    # Xa ngang & thuong luong gian bep (Z = +5.35 .. +11.65)
    for xb, yb in [(31.95, ver_y + 2.52), (33.62, flr_y + 2.92), (37.40, flr_y + 3.65), (41.15, flr_y + 2.92)]:
        E.box("wood_lim", (0.16, 0.18, 6.40), (xb, yb, 8.50), tile=1.8)

    # Lan can con tien go o hien (gian trai -6.85..-2.45, va phia truoc gian khach phai + bep +2.45..+11.5)
    for z0, z1 in [(-6.80, -2.48), (2.48, 11.48)]:
        zm, zl = 0.5 * (z0 + z1), abs(z1 - z0)
        E.box("wood_lim", (0.10, 0.08, zl), (31.95, ver_y + 0.82, zm), tile=1.2)
        E.box("wood_lim", (0.10, 0.08, zl), (31.95, ver_y + 0.12, zm), tile=1.2)
        n_sp = int(zl / 0.33)
        for bz in np.linspace(z0 + 0.18, z1 - 0.18, n_sp):
            E.cyl("wood_carved", 0.028, 0.028, 0.66, (31.95, ver_y + 0.47, float(bz)), segs=10)

    # Mai ngoi Nha Chinh (Z = -7.45 .. +5.75)
    z_m0, z_m1 = -7.45, 5.75
    zm_c, zm_w = 0.5 * (z_m0 + z_m1), (z_m1 - z_m0)
    for t_r in np.linspace(0.08, 0.96, 8):
        E.box("wood_lim", (0.09, 0.09, zm_w * 0.98), (37.0 + (31.35 - 37.0) * t_r, 5.96 + (3.50 - 5.96) * t_r, zm_c), tile=2.0)
    for t_r in np.linspace(0.12, 0.95, 6):
        E.box("wood_lim", (0.09, 0.09, zm_w * 0.98), (37.0 + (40.95 - 37.0) * t_r, 5.96 + (3.90 - 5.96) * t_r, zm_c), tile=2.0)
    E.quad_world("roof_tile", (31.20, 3.55, z_m0), (31.20, 3.55, z_m1), (37.00, 6.08, z_m1), (37.00, 6.08, z_m0), (0, 4.2), (8.8, 4.2), (8.8, 0), (0, 0))
    E.quad_world("wood_warm", (31.22, 3.49, z_m1), (31.22, 3.49, z_m0), (37.00, 6.00, z_m0), (37.00, 6.00, z_m1), (0, 4.0), (8.8, 4.0), (8.8, 0), (0, 0))
    E.quad_world("roof_tile", (37.00, 6.08, z_m0), (37.00, 6.08, z_m1), (41.05, 3.95, z_m1), (41.05, 3.95, z_m0), (0, 0), (8.8, 0), (8.8, 3.2), (0, 3.2))
    E.quad_world("wood_warm", (37.00, 6.00, z_m1), (37.00, 6.00, z_m0), (41.03, 3.89, z_m0), (41.03, 3.89, z_m1), (0, 0), (8.8, 0), (8.8, 3.0), (0, 3.0))
    E.box("plaster_wall", (0.28, 0.24, zm_w + 0.1), (37.00, 6.14, zm_c), tile=1.5)

    # Mai ngoi Gian Bep & WC (Z = +5.30 .. +12.00, dinh noc tai X=37.40, Y=4.78)
    z_k0, z_k1 = 5.30, 12.00
    zk_c, zk_w = 0.5 * (z_k0 + z_k1), (z_k1 - z_k0)
    for t_r in np.linspace(0.12, 0.94, 6):
        E.box("wood_lim", (0.08, 0.08, zk_w * 0.98), (37.4 + (31.40 - 37.4) * t_r, 4.70 + (3.25 - 4.70) * t_r, zk_c), tile=1.8)
        E.box("wood_lim", (0.08, 0.08, zk_w * 0.98), (37.4 + (41.70 - 37.4) * t_r, 4.70 + (3.62 - 4.70) * t_r, zk_c), tile=1.8)
    E.quad_world("roof_tile", (31.35, 3.28, z_k0), (31.35, 3.28, z_k1), (37.40, 4.80, z_k1), (37.40, 4.80, z_k0), (0, 3.5), (5.0, 3.5), (5.0, 0), (0, 0))
    E.quad_world("wood_warm", (31.37, 3.22, z_k1), (31.37, 3.22, z_k0), (37.40, 4.72, z_k0), (37.40, 4.72, z_k1), (0, 3.5), (5.0, 3.5), (5.0, 0), (0, 0))
    E.quad_world("roof_tile", (37.40, 4.80, z_k0), (37.40, 4.80, z_k1), (41.75, 3.65, z_k1), (41.75, 3.65, z_k0), (0, 0), (5.0, 0), (5.0, 2.8), (0, 2.8))
    E.quad_world("wood_warm", (37.40, 4.72, z_k1), (37.40, 4.72, z_k0), (41.73, 3.59, z_k0), (41.73, 3.59, z_k1), (0, 0), (5.0, 0), (5.0, 2.8), (0, 2.8))
    E.box("plaster_wall", (0.24, 0.20, zk_w + 0.1), (37.40, 4.86, zk_c), tile=1.5)

    # -----------------------------------------------------------------
    # E. VACH GO BAO QUANH & VACH NGAN CAC PHONG (TAT CA BANG GO!)
    # -----------------------------------------------------------------
    # 1) Vach hau Nha Chinh (X = 40.36, Z = -6.90 .. +5.40) + Vach hau Gian Bep & WC (X = 41.18, Z = +5.40 .. +11.60)
    E.box("wood_warm", (0.12, 3.34, 12.35), (40.36, flr_y + 1.67, -0.72), tile=1.8)
    E.box("wood_lim", (0.16, 0.10, 12.40), (40.36, flr_y + 1.05, -0.72), tile=1.8)
    E.box("wood_warm", (0.12, 2.96, 6.25), (41.18, flr_y + 1.48, 8.50), tile=1.6)
    E.box("wood_warm", (0.85, 3.10, 0.12), (40.77, flr_y + 1.55, 5.40), tile=1.2)  # noi vach hau 40.36 -> 41.18

    # 2) Vach dau hoi Trai (Phong ngu Z = -6.90) & Vach dau hoi Phai (Bep/WC Z = +11.58)
    # Hoi trai (co cua so song go cho phong ngu)
    zw_l = -6.90
    E.box("wood_warm", (6.80, 1.10, 0.12), (37.00, flr_y + 0.55, zw_l), tile=1.6)
    E.box("wood_warm", (6.80, 1.14, 0.12), (37.00, flr_y + 2.77, zw_l), tile=1.6)
    E.box("wood_warm", (2.50, 1.10, 0.12), (34.85, flr_y + 1.65, zw_l), tile=1.6)
    E.box("wood_warm", (2.50, 1.10, 0.12), (39.15, flr_y + 1.65, zw_l), tile=1.6)
    for wx in np.linspace(36.22, 37.78, 8):
        E.cyl("wood_carved", 0.022, 0.022, 1.08, (float(wx), flr_y + 1.65, zw_l), segs=8)
    E.tri_world("wood_warm", (31.55, ver_y + 2.84, zw_l), (40.75, flr_y + 3.20, zw_l), (37.00, flr_y + 5.05, zw_l))
    E.box("wood_warm", (1.70, 2.95, 0.12), (32.78, ver_y + 1.475, zw_l), tile=1.5)

    # Hoi phai gian bep & WC (Z = +11.58, X = 33.62 .. 41.20) + bit doc
    zw_r = 11.58
    E.box("wood_warm", (7.60, 2.96, 0.12), (37.40, flr_y + 1.48, zw_r), tile=1.6)
    E.tri_world("wood_warm", (31.40, ver_y + 2.50, zw_r), (41.70, flr_y + 2.86, zw_r), (37.40, flr_y + 3.78, zw_r))
    E.box("wood_warm", (1.70, 2.60, 0.12), (32.78, ver_y + 1.30, zw_r), tile=1.5)
    # Tam giac bit doc nha chinh phia tren mai bep (Z = +5.40)
    E.tri_world("wood_warm", (31.55, ver_y + 2.84, 5.40), (40.75, flr_y + 3.20, 5.40), (37.00, flr_y + 5.05, 5.40))

    # 3) Mat tien go X = 33.62 (Phong ngu + Cua buc ban Phong khach + Mat tien Gian bep)
    fx = 33.62
    E.box("wood_lim", (0.18, 0.04, 2.68), (fx, flr_y + 0.02, 0.0), tile=1.2)
    E.box("wood_lim", (0.18, 0.14, 4.80), (fx, flr_y + 2.44, 0.0), tile=1.5)
    E.box("wood_warm", (0.10, 0.80, 4.70), (fx, flr_y + 2.90, 0.0), tile=1.4)
    for side in (-1.0, 1.0):
        E.box("wood_carved", (0.10, 2.38, 0.98), (fx, flr_y + 1.19, side * 1.83), tile=1.1)
        E.box("wood_lim", (0.15, 2.42, 0.12), (fx, flr_y + 1.21, side * 1.34), tile=1.2)
        for oy, oh in [(0.46, 0.62), (1.36, 0.82), (2.08, 0.34)]:
            E.box("wood_lim", (0.13, oh, 0.72), (fx, flr_y + oy, side * 1.83), tile=0.9)

    # Mat tien Phong Ngu (Z = -6.85 .. -2.45) & Mat tien Phong Khach Phai (Z = +2.45 .. +5.35) & Gian Bep (+5.45 .. +11.55)
    for z_a, z_b, win_h_top in [(-6.85, -2.45, 3.32), (2.45, 5.35, 3.32), (5.45, 11.52, 2.95)]:
        zc_w, zw_len = 0.5 * (z_a + z_b), abs(z_b - z_a)
        win_w = min(1.80, zw_len * 0.45)
        side_len = (zw_len - win_w) * 0.5
        E.box("wood_warm", (0.12, 1.05, zw_len), (fx, flr_y + 0.525, zc_w), tile=1.5)
        E.box("wood_warm", (0.12, win_h_top - 2.18, zw_len), (fx, flr_y + 2.18 + (win_h_top - 2.18) * 0.5, zc_w), tile=1.5)
        E.box("wood_carved", (0.12, 1.13, side_len), (fx, flr_y + 1.615, z_a + side_len * 0.5), tile=1.2)
        E.box("wood_carved", (0.12, 1.13, side_len), (fx, flr_y + 1.615, z_b - side_len * 0.5), tile=1.2)
        E.box("wood_lim", (0.16, 0.08, win_w + 0.1), (fx, flr_y + 1.05, zc_w))
        E.box("wood_lim", (0.16, 0.08, win_w + 0.1), (fx, flr_y + 2.18, zc_w))
        for wz in np.linspace(zc_w - win_w * 0.42, zc_w + win_w * 0.42, 7):
            E.cyl("wood_carved", 0.022, 0.022, 1.08, (fx, flr_y + 1.615, float(wz)), segs=8)

    # 4) VACH NGAN PHONG NGU BANG GO (Z = -2.40, X = 33.62 .. 40.36; cua phong ngu tai X = 34.55 .. 35.50)
    E.box("wood_warm", (0.92, 3.30, 0.10), (34.08, flr_y + 1.65, -2.40), tile=1.4)
    E.box("wood_warm", (4.84, 3.30, 0.10), (37.94, flr_y + 1.65, -2.40), tile=1.6)
    E.box("wood_warm", (0.96, 1.18, 0.10), (35.02, flr_y + 2.71, -2.40), tile=1.2)  # mang tren cua phong ngu
    E.box("wood_lim", (1.04, 0.09, 0.15), (35.02, flr_y + 2.12, -2.40))             # khung mi cua phong ngu
    E.box("wood_lim", (0.08, 2.12, 0.15), (34.55, flr_y + 1.06, -2.40))
    E.box("wood_lim", (0.08, 2.12, 0.15), (35.50, flr_y + 1.06, -2.40))

    # 5) VACH NGAN THONG SANG GIAN BEP BANG GO (Z = +5.40, X = 33.62 .. 40.36; vom cua rong X = 35.20 .. 37.30)
    E.box("wood_warm", (1.56, 3.10, 0.11), (34.40, flr_y + 1.55, 5.40), tile=1.4)
    E.box("wood_warm", (3.04, 3.10, 0.11), (38.84, flr_y + 1.55, 5.40), tile=1.5)
    E.box("wood_warm", (2.12, 0.85, 0.11), (36.25, flr_y + 2.68, 5.40), tile=1.4)
    E.box("wood_lim", (2.20, 0.12, 0.17), (36.25, flr_y + 2.24, 5.40))
    E.box("wood_lim", (0.10, 2.24, 0.17), (35.20, flr_y + 1.12, 5.40))
    E.box("wood_lim", (0.10, 2.24, 0.17), (37.30, flr_y + 1.12, 5.40))

    # 6) VACH GO KHEP KIN NHA VE SINH (X = 38.15..41.18, Z = +9.10..+11.58; cua WC tai X = 38.15, Z = 9.45..10.35)
    E.box("wood_warm", (3.02, 2.85, 0.10), (39.66, flr_y + 1.425, 9.10), tile=1.4)  # vach hong WC
    E.box("wood_warm", (0.10, 2.85, 0.35), (38.15, flr_y + 1.425, 9.27), tile=1.0)
    E.box("wood_warm", (0.10, 2.85, 1.22), (38.15, flr_y + 1.425, 10.96), tile=1.2)
    E.box("wood_warm", (0.10, 0.78, 0.92), (38.15, flr_y + 2.46, 9.90), tile=1.0)
    E.box("wood_lim", (0.15, 0.08, 0.98), (38.15, flr_y + 2.06, 9.90))
    E.box("wood_lim", (0.15, 2.06, 0.08), (38.15, flr_y + 1.03, 9.44))
    E.box("wood_lim", (0.15, 2.06, 0.08), (38.15, flr_y + 1.03, 10.36))
    E.box("wood_warm", (3.02, 0.08, 2.48), (39.66, flr_y + 2.86, 10.34), tile=1.4)  # tran go rieng cho WC kin dao

    # -----------------------------------------------------------------
    # F. CAC CANH CUA GO XOAY BAN LE (Tach Node rieng cho Godot!)
    # -----------------------------------------------------------------
    # 1) Hai canh cua buc ban chinh vao Phong Khach
    for dname, side in [("DoorHouseL", -1.0), ("DoorHouseR", 1.0)]:
        hz = side * 1.30
        D = B.new_group(dname, origin=(fx, flr_y, hz))
        lw = 1.29
        zc_l = -side * (lw * 0.5)
        D.box("wood_carved", (0.075, 2.34, lw), (fx, flr_y + 1.19, hz + zc_l), tile=1.1)
        for oy, oh in [(0.45, 0.60), (1.35, 0.84), (2.08, 0.34)]:
            D.box("wood_lim", (0.105, oh, lw - 0.24), (fx, flr_y + oy, hz + zc_l), tile=0.8)
        hnd_z = hz - side * (lw - 0.14)
        D.box("brass", (0.12, 0.18, 0.06), (fx, flr_y + 1.12, hnd_z))
        D.cyl("brass", 0.045, 0.045, 0.03, (fx - 0.07, flr_y + 1.08, hnd_z), rot=(0.0, 0.0, math.pi * 0.5), segs=12)

    # 2) Canh cua go Phong Ngu (DoorBedroom, ban le tai X=34.58, Z=-2.40, rong 0.88m doc theo +X)
    DBed = B.new_group("DoorBedroom", origin=(34.58, flr_y, -2.40))
    DBed.box("wood_carved", (0.88, 2.06, 0.055), (34.58 + 0.44, flr_y + 1.04, -2.40), tile=1.0)
    DBed.box("wood_lim", (0.66, 0.76, 0.075), (34.58 + 0.44, flr_y + 1.48, -2.40), tile=0.8)
    DBed.box("wood_lim", (0.66, 0.64, 0.075), (34.58 + 0.44, flr_y + 0.58, -2.40), tile=0.8)
    DBed.cyl("brass", 0.025, 0.025, 0.11, (34.58 + 0.78, flr_y + 1.02, -2.40), rot=(math.pi * 0.5, 0.0, 0.0), segs=10)

    # 3) Canh cua go Nha Ve Sinh (DoorWC, ban le tai X=38.15, Z=9.46, rong 0.86m doc theo +Z)
    DWc = B.new_group("DoorWC", origin=(38.15, flr_y, 9.46))
    DWc.box("wood_carved", (0.055, 2.02, 0.86), (38.15, flr_y + 1.02, 9.46 + 0.43), tile=1.0)
    DWc.box("wood_lim", (0.075, 0.72, 0.64), (38.15, flr_y + 1.44, 9.46 + 0.43), tile=0.8)
    DWc.box("wood_lim", (0.075, 0.62, 0.64), (38.15, flr_y + 0.56, 9.46 + 0.43), tile=0.8)
    DWc.cyl("chrome_metal", 0.024, 0.024, 0.11, (38.15, flr_y + 1.00, 9.46 + 0.75), rot=(0.0, 0.0, math.pi * 0.5), segs=10)

    # Bong den treo cac gian
    for lx_b, ly_b, lz_b in [
        (32.75, ver_y + 2.55, 0.0),     # den hien
        (36.80, flr_y + 3.65, 0.0),     # den phong khach
        (37.00, flr_y + 3.45, -4.65),   # den phong ngu
        (36.40, flr_y + 3.15, 7.60),    # den gian bep
        (39.55, flr_y + 2.68, 10.30),   # den nha ve sinh
    ]:
        E.cyl("iron_gate", 0.008, 0.008, 0.36, (lx_b, ly_b + 0.19, lz_b), segs=6)
        E.cyl("iron_gate", 0.14, 0.04, 0.07, (lx_b, ly_b + 0.03, lz_b), segs=12)
        E.cyl("warm_bulb", 0.040, 0.030, 0.07, (lx_b, ly_b - 0.02, lz_b), segs=10)

    # -----------------------------------------------------------------
    # G. NOI THAT CHI TIET 4 KHONG GIAN: PHONG KHACH - PHONG NGU - BEP - WC
    # -----------------------------------------------------------------
    # === 1. GIAN PHONG KHACH & BAN THO GIA TIEN (Z = -2.4 .. +5.4) ===
    ax = 39.45
    E.box("wood_lim", (0.95, 0.09, 2.18), (ax, flr_y + 1.26, 0.0), tile=1.0)
    E.box("red_lacquer", (0.86, 0.28, 2.04), (ax, flr_y + 1.08, 0.0))
    E.box("gold_gilt", (0.89, 0.05, 2.08), (ax, flr_y + 0.94, 0.0))
    E.box("gold_gilt", (0.89, 0.04, 1.88), (ax, flr_y + 1.10, 0.0))
    for sx_a in (-0.38, 0.38):
        for sz_a in (-0.96, 0.96):
            E.box("wood_lim", (0.11, 1.24, 0.11), (ax + sx_a, flr_y + 0.62, sz_a))
    E.box("wood_lim", (0.62, 0.56, 1.10), (ax - 0.05, flr_y + 0.28, 0.0), tile=0.9)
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
    E.box("hoanh_phi", (0.08, 0.68, 1.95), (38.35, flr_y + 3.15, 0.0), rot=(0.0, 0.0, -0.14), tile=1.95)
    E.box("gold_gilt", (0.10, 0.74, 2.02), (38.38, flr_y + 3.15, 0.0), rot=(0.0, 0.0, -0.14))
    for side in (-1.0, 1.0):
        E.box("red_lacquer", (0.06, 2.15, 0.28), (38.24, flr_y + 2.05, side * 2.40))
        E.box("gold_gilt", (0.05, 2.21, 0.32), (38.26, flr_y + 2.05, side * 2.40))

    # Bo Truong Ky & Ban Tra Phong Khach (X = 36.25, Z = 0.0)
    tk_x = 36.25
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

    # Tu che go kham + Dong ho qua lac + Tranh go tu quy o khu phai Phong Khach (Z = +3.85)
    E.box("wood_lim", (0.54, 0.84, 1.86), (39.72, flr_y + 0.73, 3.85), tile=1.0)
    E.box("wood_carved", (0.58, 0.22, 1.82), (39.72, flr_y + 0.22, 3.85), tile=0.9)
    for lz_tc in (-0.84, 0.84):
        E.box("wood_lim", (0.10, 0.32, 0.10), (39.52, flr_y + 0.16, 3.85 + lz_tc))
    E.cyl("porcelain_blue", 0.09, 0.12, 0.38, (39.72, flr_y + 1.34, 3.25), segs=12)
    E.cyl("porcelain", 0.11, 0.07, 0.30, (39.72, flr_y + 1.30, 4.45), segs=12)
    # Dong ho qua lac go treo phia tren tu che
    E.box("wood_lim", (0.14, 0.78, 0.34), (40.22, flr_y + 2.22, 3.85))
    E.cyl("porcelain", 0.11, 0.11, 0.03, (40.14, flr_y + 2.38, 3.85), rot=(0.0, 0.0, math.pi * 0.5), segs=14)
    E.cyl("brass", 0.045, 0.045, 0.02, (40.15, flr_y + 2.02, 3.85), rot=(0.0, 0.0, math.pi * 0.5), segs=12)
    # Bo 4 buc tranh go Tu Quy treo tren vach ngan phong ngu (nhin tu phong khach)
    for idx_q, x_pic in enumerate([36.3, 37.2, 38.1, 39.0]):
        E.box("wood_lim", (0.38, 0.96, 0.04), (x_pic, flr_y + 1.88, -2.33))
        E.box("gold_gilt", (0.28, 0.82, 0.05), (x_pic, flr_y + 1.88, -2.32))

    # === 2. PHONG NGU BANG GO (Gian trai Z = -6.85 .. -2.45, X = 33.7 .. 40.3) ===
    # Giuong go cham lon (X = 38.25, Z = -5.25, kich thuoc 2.10 x 1.72 m)
    bx_bed, bz_bed = 38.25, -5.25
    E.box("wood_lim", (2.12, 0.18, 1.74), (bx_bed, flr_y + 0.36, bz_bed), tile=1.1)
    E.box("wood_carved", (0.09, 1.05, 1.76), (bx_bed + 1.04, flr_y + 0.58, bz_bed), tile=0.9)  # dau giuong cham
    E.box("wood_carved", (0.08, 0.66, 1.76), (bx_bed - 1.04, flr_y + 0.38, bz_bed), tile=0.9)  # duoi giuong
    # 4 chan giuong + 4 coc man go thanh manh
    for sx_b in (-1.02, 1.02):
        for sz_b in (-0.83, 0.83):
            E.box("wood_lim", (0.10, 1.85, 0.10), (bx_bed + sx_b, flr_y + 0.925, bz_bed + sz_b))
    E.box("wood_lim", (2.10, 0.04, 0.04), (bx_bed, flr_y + 1.84, bz_bed - 0.83))
    E.box("wood_lim", (2.10, 0.04, 0.04), (bx_bed, flr_y + 1.84, bz_bed + 0.83))
    # Nem, chan gap & 2 goi
    E.box("bed_sheet", (1.98, 0.14, 1.62), (bx_bed, flr_y + 0.50, bz_bed))
    E.box("bed_quilt", (1.18, 0.07, 1.64), (bx_bed - 0.36, flr_y + 0.59, bz_bed))
    for pz_pil in (-0.42, 0.42):
        E.ellipsoid("pillow_cloth", (0.20, 0.08, 0.32), (bx_bed + 0.70, flr_y + 0.62, bz_bed + pz_pil), segs=12, rings=8)

    # Tu dau giuong + Den ngu am (X = 39.85, Z = -3.65)
    E.box("wood_lim", (0.48, 0.62, 0.52), (39.85, flr_y + 0.31, -3.65), tile=0.8)
    E.cyl("wood_carved", 0.08, 0.05, 0.18, (39.85, flr_y + 0.71, -3.65), segs=10)
    E.cyl("warm_bulb", 0.14, 0.09, 0.18, (39.85, flr_y + 0.88, -3.65), segs=12)

    # Tu quan ao go 2 canh lon trong Phong Ngu (X = 34.35, Z = -5.55)
    E.box("wood_lim", (0.64, 2.08, 1.56), (34.35, flr_y + 1.04, -5.55), tile=1.2)
    E.box("wood_carved", (0.68, 1.82, 0.72), (34.35, flr_y + 1.06, -5.93), tile=0.9)
    E.box("wood_carved", (0.68, 1.82, 0.72), (34.35, flr_y + 1.06, -5.17), tile=0.9)
    E.box("brass", (0.70, 0.14, 0.08), (34.35, flr_y + 1.06, -5.55))

    # Ban trang diem / ban viet go nho + guong soi duoi cua so hong phong ngu (X = 36.2, Z = -6.42)
    E.box("wood_lim", (1.05, 0.05, 0.52), (36.20, flr_y + 0.74, -6.42), tile=0.9)
    for lx_d in (-0.46, 0.46):
        for lz_d in (-0.20, 0.20):
            E.box("wood_lim", (0.055, 0.72, 0.055), (36.20 + lx_d, flr_y + 0.36, -6.42 + lz_d))
    E.box("wood_lim", (0.42, 0.36, 0.36), (36.20, flr_y + 0.42, -5.78), tile=0.7)  # ghe dau go

    # === 3. GIAN BEP & PHONG AN BANG GO (Z = +5.45 .. +11.50, X = 33.7 .. 41.1) ===
    # Ban an tron go + 4 ghe tua go + long ban & bat dua (X = 35.85, Z = +7.35)
    bx_r, bz_r = 35.85, 7.35
    E.cyl("wood_lim", 0.68, 0.68, 0.06, (bx_r, flr_y + 0.74, bz_r), segs=20, tile=1.1)
    E.cyl("wood_lim", 0.11, 0.14, 0.68, (bx_r, flr_y + 0.38, bz_r), segs=14)
    E.cyl("wood_lim", 0.38, 0.42, 0.06, (bx_r, flr_y + 0.04, bz_r), segs=14)
    E.ellipsoid("wood_warm", (0.28, 0.18, 0.28), (bx_r, flr_y + 0.82, bz_r), segs=14, rings=8)  # long ban may tre
    for ca_i in range(4):
        ang_c = ca_i * math.pi * 0.5 + 0.35
        cx_ch, cz_ch = bx_r + 0.92 * math.cos(ang_c), bz_r + 0.92 * math.sin(ang_c)
        E.box("wood_lim", (0.42, 0.045, 0.42), (cx_ch, flr_y + 0.45, cz_ch), rot=(0.0, -ang_c, 0.0))
        E.box("wood_carved", (0.045, 0.46, 0.40), (cx_ch + 0.18 * math.cos(ang_c), flr_y + 0.70, cz_ch + 0.18 * math.sin(ang_c)), rot=(0.0, -ang_c, 0.0))
        for sx_c in (-0.17, 0.17):
            for sz_c in (-0.17, 0.17):
                lx_w = cx_ch + sx_c * math.cos(ang_c) - sz_c * math.sin(ang_c)
                lz_w = cz_ch + sx_c * math.sin(ang_c) + sz_c * math.cos(ang_c)
                E.box("wood_lim", (0.045, 0.44, 0.045), (lx_w, flr_y + 0.22, lz_w))

    # Be bep go mat gach do + Bep nau, noi gang, am đun nuoc, thot go (doc vach hau gian bep X = 40.45, Z = 6.0 .. 8.85)
    E.box("wood_warm", (0.92, 0.82, 2.85), (40.55, flr_y + 0.41, 7.42), tile=1.2)
    E.box("courtyard_tile", (0.98, 0.06, 2.90), (40.55, flr_y + 0.84, 7.42), tile=0.9)
    # Bep kieng / bep nau co than hong am + Noi gang + Am nuoc inox
    E.box("brick_wall", (0.58, 0.22, 0.86), (40.52, flr_y + 0.96, 6.75), tile=0.7)
    E.cyl("ember_glow", 0.12, 0.12, 0.04, (40.48, flr_y + 1.07, 6.55), segs=10)
    E.cyl("cast_iron", 0.17, 0.15, 0.20, (40.48, flr_y + 1.18, 6.55), segs=14)       # noi gang
    E.cyl("cast_iron", 0.18, 0.04, 0.04, (40.48, flr_y + 1.30, 6.55), segs=14)       # vung noi
    E.cyl("chrome_metal", 0.12, 0.10, 0.16, (40.48, flr_y + 1.15, 7.00), segs=12)    # am dun nuoc
    E.cyl("wood_warm", 0.16, 0.16, 0.04, (40.45, flr_y + 0.89, 7.75), segs=14)       # thot go tron
    for jz in (8.20, 8.42, 8.64):
        E.cyl("porcelain", 0.045, 0.045, 0.13, (40.62, flr_y + 0.93, jz), segs=10)   # hu gia vi su

    # Chan bat go truyen thong (X = 34.25, Z = +9.45) + Chum nuoc gom (X = 34.35, Z = +10.90)
    E.box("wood_warm", (0.56, 1.58, 1.48), (34.25, flr_y + 0.79, 9.45), tile=1.1)
    E.box("wood_lim", (0.60, 0.06, 1.54), (34.25, flr_y + 0.86, 9.45))
    E.box("wood_lim", (0.60, 0.06, 1.54), (34.25, flr_y + 1.58, 9.45))
    # Chong bat su trang trong chan bat
    for bz_st in (9.05, 9.35, 9.65):
        E.cyl("porcelain", 0.07, 0.09, 0.14, (34.30, flr_y + 0.96, bz_st), segs=10)
    E.ellipsoid("red_lacquer", (0.34, 0.44, 0.34), (34.35, flr_y + 0.44, 10.92), segs=14, rings=10)
    E.cyl("wood_warm", 0.24, 0.24, 0.04, (34.35, flr_y + 0.88, 10.92), segs=12)

    # === 4. NHA VE SINH BANG GO KHEP KIN (X = 38.20 .. 41.15, Z = +9.15 .. +11.52) ===
    # Bon cau su trang (X = 40.55, Z = +10.95)
    E.box("porcelain", (0.24, 0.42, 0.40), (40.88, flr_y + 0.62, 10.95))             # ket nuoc su
    E.cyl("porcelain", 0.19, 0.22, 0.40, (40.52, flr_y + 0.20, 10.95), segs=14)      # be ngoi su
    E.ellipsoid("porcelain", (0.25, 0.05, 0.21), (40.50, flr_y + 0.41, 10.95), segs=14, rings=6)

    # Bon rua mat su tren ke go + Voi inox + Guong soi khung go (X = 39.45, Z = +11.18)
    E.box("wood_lim", (0.76, 0.78, 0.48), (39.40, flr_y + 0.39, 11.22), tile=0.8)
    E.box("porcelain", (0.58, 0.12, 0.42), (39.40, flr_y + 0.82, 11.20))
    E.cyl("chrome_metal", 0.018, 0.018, 0.16, (39.40, flr_y + 0.94, 11.36), segs=8)
    # Guong soi khung go lim treo tren vach go
    E.box("wood_lim", (0.64, 0.84, 0.04), (39.40, flr_y + 1.56, 11.48))
    E.box("mirror_glass", (0.54, 0.74, 0.05), (39.40, flr_y + 1.56, 11.47))

    # Be nuoc tam nho op gach + voi nuoc + gao muc do + thanh treo khan (X = 40.55, Z = +9.62)
    E.box("floor_wc", (0.82, 0.68, 0.78), (40.62, flr_y + 0.34, 9.62), tile=0.6)
    E.cyl("chrome_metal", 0.02, 0.02, 0.18, (40.96, flr_y + 0.92, 9.62), rot=(0.0, 0.0, math.pi * 0.5), segs=8)
    E.cyl("red_lacquer", 0.09, 0.11, 0.12, (40.42, flr_y + 0.74, 9.62), segs=10)     # gao nhua do
    E.cyl("wood_lim", 0.016, 0.016, 0.65, (38.95, flr_y + 1.38, 9.20), rot=(0.0, 0.0, math.pi * 0.5), segs=8)
    E.box("bed_sheet", (0.36, 0.48, 0.04), (38.95, flr_y + 1.15, 9.22))              # khan tam treo

    # --- Markers ---
    B.add_marker("MARK_PathStart", (0.2, 0.05, 0.0))
    B.add_marker("MARK_Gate", (24.2, cy_y, 0.0))
    B.add_marker("MARK_Courtyard", (27.8, cy_y, 0.0))
    B.add_marker("MARK_Porch", (32.5, ver_y, 0.0))
    B.add_marker("MARK_DoorCenter", (33.62, flr_y, 0.0))
    B.add_marker("MARK_LivingRoom", (36.2, flr_y, 0.0))
    B.add_marker("MARK_Bedroom", (36.8, flr_y, -4.6))
    B.add_marker("MARK_Kitchen", (36.5, flr_y, 7.5))
    B.add_marker("MARK_Bathroom", (39.3, flr_y, 10.2))

    B.export(OUT_GLB)


if __name__ == "__main__":
    build_house_scene()
