#!/usr/bin/env python3
"""Tao model 3D glTF 2.0 Binary (Assets/Models/hospital_room.glb) bang pure Python (glb_kit):
Hanh lang Benh vien Huyen + Quay truc Y ta + Phong benh 102 khep kin 100% khong thieu goc:
- Hanh lang benh vien (Z = -9.5 .. -2.5, X = -2.2 .. +5.8): san gach terrazzo, tuong son xanh nhat,
  bang ten PHONG 102, ghe cho, quay truc & nhan vat Y ta (Nurse).
- Phong benh 102 (Z = -2.5 .. +4.5, X = -2.2 .. +5.8): cua mo/dong (DoorRoom102), cua so sang som
  co rem vai, giuong benh inox, cay truyen dich IV, may theo doi nhip tim, tu dau giuong,
  ghe ngoi tham benh, nhan vat Ong Phat nam tren giuong (FatherHead xoay duoc, FatherHand dua ra nam tay),
  nhan vat Me (Mother) dung canh giuong, so do (RedDeed) & cay but (SignPen).
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from glb_kit import GLBBuilder, TEX_DIR, MODELS_DIR, fbm

OUT_GLB = os.path.join(MODELS_DIR, "hospital_room.glb")


def ensure_hospital_textures():
    h = w = 512
    rng = np.random.default_rng(707)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # 1) San gach terrazzo benh vien
    p_flr = os.path.join(TEX_DIR, "tex_hosp_floor.png")
    if not os.path.exists(p_flr):
        cs = 128
        ix, iy = np.floor(xx / cs).astype(int), np.floor(yy / cs).astype(int)
        fx, fy = xx % cs, yy % cs
        tv = rng.uniform(-0.025, 0.025, (4, 4)).astype(np.float32)
        speck = rng.normal(0.0, 0.028, (h, w)).astype(np.float32)
        base = 0.72 + tv[iy % 4, ix % 4] + 0.04 * (fbm(h, w, 12, 12, 3, 701) - 0.5) + speck
        arr = np.dstack([base * 0.96, base * 0.98, base * 0.95])
        arr[(fx < 2.5) | (fy < 2.5)] = np.array([0.46, 0.49, 0.47], dtype=np.float32)
        Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p_flr)

    # 2) Tuong son benh vien (xanh bac ha nhat nua duoi, kem sang nua tren)
    p_wall = os.path.join(TEX_DIR, "tex_hosp_wall.png")
    if not os.path.exists(p_wall):
        n = fbm(h, w, 8, 8, 4, 702)
        v = yy / h
        top_c = np.array([0.84, 0.85, 0.80], dtype=np.float32)
        bot_c = np.array([0.58, 0.72, 0.66], dtype=np.float32)
        mask = (v > 0.55).astype(np.float32)[..., None]
        arr = top_c * (1.0 - mask) + bot_c * mask
        arr *= (0.94 + 0.10 * n[..., None])
        arr[(v > 0.542) & (v < 0.556)] = np.array([0.42, 0.55, 0.50], dtype=np.float32)
        Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p_wall)

    # 3) Bien ten PHONG 102
    p_sign = os.path.join(TEX_DIR, "tex_room_102.png")
    if not os.path.exists(p_sign):
        im = Image.new("RGB", (256, 96), (26, 78, 122))
        dr = ImageDraw.Draw(im)
        dr.rectangle([4, 4, 251, 91], outline=(230, 236, 240), width=4)
        # Ve so "102" ro net bang hinh hoc
        # So 1
        dr.rectangle([58, 22, 70, 74], fill=(242, 245, 248))
        dr.rectangle([48, 26, 62, 34], fill=(242, 245, 248))
        # So 0
        dr.rectangle([104, 22, 152, 74], outline=(242, 245, 248), width=10)
        # So 2
        dr.rectangle([176, 22, 218, 32], fill=(242, 245, 248))
        dr.rectangle([208, 22, 218, 52], fill=(242, 245, 248))
        dr.rectangle([176, 44, 218, 54], fill=(242, 245, 248))
        dr.rectangle([176, 44, 186, 74], fill=(242, 245, 248))
        dr.rectangle([176, 64, 218, 74], fill=(242, 245, 248))
        im.save(p_sign)


def _s2l(r, g, b):
    def c(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(r), c(g), c(b))


def build_hospital_scene():
    ensure_hospital_textures()
    B = GLBBuilder()

    # Vat lieu benh vien
    B.add_mat("hosp_floor", (1.0, 1.0, 1.0), rough=0.38, tex_file="tex_hosp_floor.png")
    B.add_mat("hosp_wall", (1.0, 1.0, 1.0), rough=0.86, tex_file="tex_hosp_wall.png")
    B.add_mat("hosp_ceil", _s2l(0.86, 0.87, 0.85), rough=0.90)
    B.add_mat("hosp_trim", _s2l(0.32, 0.44, 0.40), rough=0.65)
    B.add_mat("door_wood", _s2l(0.46, 0.34, 0.24), rough=0.52, tex_file="tex_wood.png")
    B.add_mat("steel", _s2l(0.76, 0.79, 0.82), rough=0.22, metal=0.88)
    B.add_mat("white_metal", _s2l(0.86, 0.88, 0.87), rough=0.38, metal=0.20)
    B.add_mat("sheet_white", _s2l(0.90, 0.92, 0.91), rough=0.88)
    B.add_mat("blanket_blue", _s2l(0.50, 0.64, 0.74), rough=0.90)
    B.add_mat("curtain_pale", _s2l(0.74, 0.82, 0.80), rough=0.86, double_sided=True)
    B.add_mat("glass_win", _s2l(0.70, 0.82, 0.90), rough=0.12, emit=(0.28, 0.36, 0.44))
    B.add_mat("fluoro_tube", (1.0, 1.0, 1.0), rough=0.15, emit=(0.95, 0.98, 1.0))
    B.add_mat("ecg_screen", _s2l(0.10, 0.26, 0.16), rough=0.20, emit=(0.14, 0.75, 0.36))
    B.add_mat("monitor_body", _s2l(0.18, 0.20, 0.22), rough=0.45)
    B.add_mat("room_sign", (1.0, 1.0, 1.0), rough=0.35, tex_file="tex_room_102.png")
    B.add_mat("deed_red", _s2l(0.66, 0.11, 0.10), rough=0.40)
    B.add_mat("gold_gilt", _s2l(0.86, 0.68, 0.24), rough=0.28, metal=0.82)
    B.add_mat("pen_blue", _s2l(0.12, 0.22, 0.48), rough=0.30)
    B.add_mat("plastic_blue", _s2l(0.22, 0.46, 0.70), rough=0.42)
    B.add_mat("thermos_red", _s2l(0.58, 0.12, 0.10), rough=0.34)
    B.add_mat("iv_bag", _s2l(0.84, 0.92, 0.96), rough=0.18)
    B.add_mat("paper_white", _s2l(0.92, 0.91, 0.87), rough=0.80)
    # Nhan vat
    B.add_mat("skin_pale", _s2l(0.72, 0.61, 0.50), rough=0.78)
    B.add_mat("skin_warm", _s2l(0.76, 0.60, 0.48), rough=0.76)
    B.add_mat("skin_dark", _s2l(0.50, 0.38, 0.30), rough=0.82)
    B.add_mat("eye_white", _s2l(0.93, 0.92, 0.90), rough=0.30)
    B.add_mat("black_dark", _s2l(0.08, 0.08, 0.09), rough=0.75)
    B.add_mat("hair_gray", _s2l(0.46, 0.46, 0.47), rough=0.88)
    B.add_mat("hair_dark", _s2l(0.12, 0.11, 0.11), rough=0.86)
    B.add_mat("pajama_stripe", _s2l(0.68, 0.78, 0.84), rough=0.88)
    B.add_mat("nurse_coat", _s2l(0.92, 0.94, 0.96), rough=0.78)
    B.add_mat("mom_shirt", _s2l(0.44, 0.32, 0.36), rough=0.86)
    B.add_mat("mom_pants", _s2l(0.16, 0.17, 0.21), rough=0.88)

    H = B.new_group("Hospital")
    ceil_h = 3.20

    # =================================================================
    # 1. KET CAU SAN, TRAN & TUONG (X = -2.2 .. +5.8, Z = -9.5 .. +4.5)
    # =================================================================
    # San & Tran lien mach 100% khong ho goc
    H.box("hosp_floor", (8.20, 0.12, 14.20), (1.80, -0.06, -2.50), tile=2.0)
    H.box("hosp_ceil", (8.20, 0.12, 14.20), (1.80, ceil_h + 0.06, -2.50), tile=2.0)

    # Tuong ngoai 4 phia:
    # - Tuong Trai X = -2.20 (Z = -9.5 .. +4.5)
    H.box("hosp_wall", (0.16, ceil_h, 14.16), (-2.20, ceil_h * 0.5, -2.50), tile=3.2)
    # - Tuong Dau Hanh Lang Z = -9.50 (X = -2.2 .. +5.8)
    H.box("hosp_wall", (8.16, ceil_h, 0.16), (1.80, ceil_h * 0.5, -9.50), tile=3.2)
    # - Tuong Cuoi Phong 102 Z = +4.50 (X = -2.2 .. +5.8)
    H.box("hosp_wall", (8.16, ceil_h, 0.16), (1.80, ceil_h * 0.5, 4.50), tile=3.2)
    # - Tuong Phai X = +5.80:
    #   + Doan Hanh Lang (-9.5 .. -2.5): kin
    H.box("hosp_wall", (0.16, ceil_h, 7.08), (5.80, ceil_h * 0.5, -6.00), tile=3.2)
    #   + Doan Phong 102 (-2.5 .. +4.5): co CUA SO BENH VIEN rong (Z = -0.30 .. +2.50, Y = 1.00 .. 2.45)
    H.box("hosp_wall", (0.16, 1.00, 7.08), (5.80, 0.50, 1.00), tile=2.5)
    H.box("hosp_wall", (0.16, ceil_h - 2.45, 7.08), (5.80, 2.45 + (ceil_h - 2.45) * 0.5, 1.00), tile=2.5)
    H.box("hosp_wall", (0.16, 1.48, 2.24), (5.80, 1.725, -1.40), tile=2.0)
    H.box("hosp_wall", (0.16, 1.48, 2.04), (5.80, 1.725, 3.50), tile=2.0)
    # Khung cua so + kinh sang som + song sat ngang/doc + rem vai
    H.box("white_metal", (0.20, 0.08, 2.86), (5.80, 1.00, 1.10))
    H.box("white_metal", (0.20, 0.08, 2.86), (5.80, 2.45, 1.10))
    H.box("glass_win", (0.04, 1.40, 2.78), (5.84, 1.725, 1.10))
    for wz in np.linspace(-0.10, 2.30, 8):
        H.cyl("white_metal", 0.012, 0.012, 1.40, (5.76, 1.725, float(wz)), segs=8)
    H.cyl("steel", 0.012, 0.012, 3.20, (5.64, 2.58, 1.10), rot=(math.pi * 0.5, 0.0, 0.0), segs=8)
    for cz_cur in (-0.25, 2.45):
        H.box("curtain_pale", (0.04, 1.75, 0.56), (5.62, 1.68, cz_cur))

    # Vach ngan Hanh Lang & Phong 102 tai Z = -2.50 (Cua DoorRoom102 tai X = -0.50 .. +0.55)
    H.box("hosp_wall", (1.72, ceil_h, 0.16), (-1.36, ceil_h * 0.5, -2.50), tile=2.6)
    H.box("hosp_wall", (5.28, ceil_h, 0.16), (3.19, ceil_h * 0.5, -2.50), tile=3.2)
    H.box("hosp_wall", (1.10, ceil_h - 2.18, 0.16), (0.025, 2.18 + (ceil_h - 2.18) * 0.5, -2.50), tile=2.0)
    # Khung cua Phong 102 & Bien ten PHONG 102
    H.box("hosp_trim", (1.16, 0.09, 0.20), (0.025, 2.19, -2.50))
    H.box("hosp_trim", (0.09, 2.20, 0.20), (-0.52, 1.10, -2.50))
    H.box("hosp_trim", (0.09, 2.20, 0.20), (0.57, 1.10, -2.50))
    H.box("room_sign", (0.48, 0.18, 0.025), (0.025, 2.46, -2.59), tile=0.48)

    # Len chan tuong & cot goc vuong kin khit moi goc
    for cx_p, cz_p in [(-2.14, -9.44), (5.74, -9.44), (-2.14, -2.50), (5.74, -2.50), (-2.14, 4.44), (5.74, 4.44)]:
        H.box("hosp_trim", (0.14, ceil_h, 0.14), (cx_p, ceil_h * 0.5, cz_p))
    H.box("hosp_trim", (0.06, 0.10, 14.0), (-2.12, 0.05, -2.50))
    H.box("hosp_trim", (0.06, 0.10, 14.0), (5.72, 0.05, -2.50))
    H.box("hosp_trim", (8.0, 0.10, 0.06), (1.80, 0.05, -9.42))
    H.box("hosp_trim", (8.0, 0.10, 0.06), (1.80, 0.05, 4.42))

    # Den tuyp huynh quang tren tran hanh lang & phong benh
    for lx, lz in [(1.4, -7.0), (1.4, -4.0), (1.8, 0.9)]:
        H.box("white_metal", (1.30, 0.05, 0.14), (lx, ceil_h - 0.03, lz))
        H.cyl("fluoro_tube", 0.018, 0.018, 1.22, (lx, ceil_h - 0.07, lz), rot=(0.0, 0.0, math.pi * 0.5), segs=10)

    # =================================================================
    # 2. CANH CUA PHONG 102 (Node DoorRoom102 xoay ban le)
    # =================================================================
    DR102 = B.new_group("DoorRoom102", origin=(-0.48, 0.0, -2.50))
    DR102.box("door_wood", (1.00, 2.14, 0.055), (0.02, 1.07, -2.50), tile=1.0)
    DR102.box("glass_win", (0.34, 0.56, 0.065), (0.14, 1.56, -2.50))  # o kinh nho tren cua benh vien
    # Tay gat inox hien dai 2 mat
    for sz_h in (-1.0, 1.0):
        DR102.box("steel", (0.055, 0.20, 0.012), (0.40, 1.02, -2.50 + sz_h * 0.038))
        DR102.box("steel", (0.12, 0.022, 0.018), (0.35, 1.05, -2.50 + sz_h * 0.070))

    # =================================================================
    # 3. HANH LANG BENH VIEN: QUAY TRUC Y TA, GHE CHO & NHAN VAT Y TA
    # =================================================================
    # Quay truc Y ta (X = 3.20 .. 5.50, Z = -6.80 .. -4.90)
    H.box("white_metal", (2.20, 1.05, 0.72), (4.45, 0.525, -5.85))
    H.box("hosp_trim", (2.28, 0.06, 0.80), (4.45, 1.07, -5.85))
    H.box("monitor_body", (0.44, 0.30, 0.04), (4.20, 1.32, -5.90), rot=(0.0, 0.25, 0.0))
    H.box("paper_white", (0.28, 0.02, 0.36), (3.70, 1.11, -5.72), rot=(0.0, -0.15, 0.0))
    # Ghe cho benh nhan doc tuong trai hanh lang (X = -1.75)
    for bz in (-7.2, -5.0):
        H.box("plastic_blue", (0.46, 0.05, 1.55), (-1.75, 0.44, bz))
        H.box("plastic_blue", (0.05, 0.44, 1.55), (-1.96, 0.68, bz))
        for lz_b in (-0.64, 0.64):
            H.box("steel", (0.42, 0.42, 0.04), (-1.75, 0.21, bz + lz_b))

    # Nhan vat Y Ta (Nurse) dung sau quay truc (X = 4.35, Z = -6.55, quay mat ve phia -X/-Z)
    N = B.new_group("Nurse", origin=(4.35, 0.0, -6.55))
    nx, nz = 4.35, -6.55
    for sx in (-0.09, 0.09):
        N.cyl("mom_pants", 0.055, 0.045, 0.78, (nx + sx, 0.40, nz), segs=10)
    N.cyl("nurse_coat", 0.16, 0.14, 0.74, (nx, 1.06, nz), segs=14)
    N.ellipsoid("nurse_coat", (0.19, 0.075, 0.11), (nx, 1.38, nz), segs=14, rings=8)
    for sx in (-0.19, 0.19):
        N.limb("nurse_coat", (nx + sx, 1.36, nz), (nx + sx * 0.9, 1.10, nz + 0.18), 0.044, 0.036, segs=10)
        N.ellipsoid("skin_warm", (0.032, 0.028, 0.038), (nx + sx * 0.9, 1.08, nz + 0.20), segs=8, rings=6)
    N.cyl("skin_warm", 0.042, 0.040, 0.09, (nx, 1.46, nz), segs=10)
    N.ellipsoid("skin_warm", (0.088, 0.105, 0.095), (nx, 1.56, nz), segs=14, rings=10)
    N.ellipsoid("hair_dark", (0.094, 0.092, 0.096), (nx, 1.59, nz - 0.025), segs=14, rings=8)
    N.ellipsoid("hair_dark", (0.055, 0.055, 0.055), (nx, 1.55, nz - 0.11), segs=10, rings=6)  # bui toc sau
    N.box("nurse_coat", (0.12, 0.045, 0.07), (nx, 1.68, nz - 0.01))  # mu y ta
    # Mat mui y ta (huong +Z ra phia quay truc)
    for sx in (-0.030, 0.030):
        N.ellipsoid("eye_white", (0.014, 0.009, 0.008), (nx + sx, 1.572, nz + 0.088), segs=8, rings=6)
        N.ellipsoid("black_dark", (0.007, 0.007, 0.006), (nx + sx, 1.572, nz + 0.094), segs=8, rings=6)
        N.box("hair_dark", (0.026, 0.006, 0.008), (nx + sx, 1.590, nz + 0.089))
    N.ellipsoid("skin_dark", (0.016, 0.005, 0.008), (nx, 1.522, nz + 0.090), segs=8, rings=4)

    # =================================================================
    # 4. NOI THAT PHONG BENH 102 (Z = -2.5 .. +4.5, X = -2.2 .. +5.8)
    # =================================================================
    # Giuong benh inox cua Ong Phat (X = 3.55, Z = 1.25; dau giuong sat tuong +Z hay +X? Dat dau giuong huong +Z=2.65 de cua so X=+5.8 o ben trai ong!)
    # Dau giuong tai Z = 2.65, chan giuong tai Z = 0.55 -> Ong Phat nam nhin ve -Z, cua so X=+5.8 o ben phai ong!
    bed_x, bed_z = 3.45, 1.60
    # Khung giuong inox & 4 chan banh xe
    H.box("white_metal", (1.08, 0.12, 2.08), (bed_x, 0.52, bed_z))
    for sx_b in (-0.50, 0.50):
        for sz_b in (-0.98, 0.98):
            H.cyl("steel", 0.024, 0.024, 0.50, (bed_x + sx_b, 0.25, bed_z + sz_b), segs=10)
            H.cyl("black_dark", 0.042, 0.042, 0.028, (bed_x + sx_b, 0.042, bed_z + sz_b), rot=(0.0, 0.0, math.pi * 0.5), segs=10)
    # Thanh chan dau giuong (Z = +2.64) & chan giuong (Z = +0.56) + thanh chan 2 ben
    H.box("steel", (1.08, 0.54, 0.045), (bed_x, 0.85, bed_z + 1.02))
    H.box("steel", (1.08, 0.36, 0.045), (bed_x, 0.76, bed_z - 1.02))
    H.box("paper_white", (0.28, 0.34, 0.02), (bed_x, 0.82, bed_z - 1.06))  # bang ho so benh an treo chan giuong!
    for sx_r in (-0.54, 0.54):
        H.cyl("steel", 0.015, 0.015, 1.25, (bed_x + sx_r, 0.84, bed_z + 0.15), rot=(math.pi * 0.5, 0.0, 0.0), segs=8)
    # Nem trang, goi dau & chan xanh benh vien
    H.box("sheet_white", (1.02, 0.15, 1.98), (bed_x, 0.655, bed_z))
    H.ellipsoid("sheet_white", (0.36, 0.10, 0.22), (bed_x, 0.79, bed_z + 0.72), segs=14, rings=8)
    H.box("blanket_blue", (1.04, 0.12, 1.32), (bed_x, 0.76, bed_z - 0.22))

    # Cay truyen dich IV (X = 4.22, Z = 2.48)
    iv_x, iv_z = 4.22, 2.48
    H.cyl("steel", 0.22, 0.26, 0.04, (iv_x, 0.04, iv_z), segs=12)
    H.cyl("steel", 0.014, 0.014, 2.02, (iv_x, 1.05, iv_z), segs=10)
    H.box("steel", (0.32, 0.016, 0.016), (iv_x, 2.04, iv_z))
    H.cyl("iv_bag", 0.048, 0.042, 0.18, (iv_x - 0.11, 1.88, iv_z), segs=12)
    H.limb("iv_bag", (iv_x - 0.11, 1.79, iv_z), (bed_x + 0.28, 0.86, bed_z + 0.18), 0.005, 0.005, segs=6)

    # May theo doi nhip tim (ECG Monitor) tren ke ben phai giuong (X = 4.45, Z = 1.85)
    H.box("white_metal", (0.44, 0.88, 0.44), (4.45, 0.44, 1.85))
    H.box("monitor_body", (0.32, 0.26, 0.22), (4.42, 1.02, 1.85), rot=(0.0, -0.35, 0.0))
    H.box("ecg_screen", (0.02, 0.20, 0.24), (4.26, 1.02, 1.82), rot=(0.0, -0.35, 0.0))

    # Tu dau giuong ben trai Ong Phat (X = 2.42, Z = 2.38) - dat phich nuoc, thuoc, ly nuoc
    H.box("white_metal", (0.50, 0.78, 0.50), (2.42, 0.39, 2.38))
    H.box("hosp_trim", (0.54, 0.04, 0.54), (2.42, 0.80, 2.38))
    H.cyl("thermos_red", 0.064, 0.064, 0.27, (2.52, 0.955, 2.48), segs=12)
    H.cyl("paper_white", 0.052, 0.058, 0.06, (2.52, 1.12, 2.48), segs=10)
    H.cyl("iv_bag", 0.032, 0.028, 0.09, (2.32, 0.865, 2.34), segs=10)
    for dz_m in (-0.08, 0.02):
        H.cyl("plastic_blue", 0.020, 0.020, 0.065, (2.34, 0.855, 2.22 + dz_m), segs=8)

    # Ghe ngoi tham benh cho Hanh canh giuong (X = 2.22, Z = 1.45)
    H.box("plastic_blue", (0.42, 0.045, 0.42), (2.22, 0.45, 1.45))
    H.box("plastic_blue", (0.045, 0.42, 0.40), (2.02, 0.68, 1.45))
    for sx_c in (-0.17, 0.17):
        for sz_c in (-0.17, 0.17):
            H.cyl("steel", 0.015, 0.015, 0.44, (2.22 + sx_c, 0.22, 1.45 + sz_c), segs=8)

    # Ban nho & ke do goc trai phong (X = -1.55, Z = 2.80)
    H.box("white_metal", (0.95, 0.76, 0.56), (-1.55, 0.38, 2.80))
    H.box("hosp_trim", (1.00, 0.04, 0.60), (-1.55, 0.78, 2.80))
    H.box("plastic_blue", (0.44, 0.045, 0.44), (-0.85, 0.45, 2.80))
    for sx_c in (-0.18, 0.18):
        for sz_c in (-0.18, 0.18):
            H.cyl("steel", 0.015, 0.015, 0.44, (-0.85 + sx_c, 0.22, 2.80 + sz_c), segs=8)

    # =================================================================
    # 5. NHAN VAT ONG PHAT NAM TREN GIUONG (FatherBody, FatherHead, FatherHand, RedDeed)
    # =================================================================
    FB = B.new_group("FatherBody", origin=(bed_x, 0.80, bed_z))
    # Than tren mac ao benh nhan ke soc nhat + chan dap chan
    FB.ellipsoid("pajama_stripe", (0.21, 0.11, 0.34), (bed_x, 0.82, bed_z + 0.28), segs=14, rings=8)
    FB.ellipsoid("blanket_blue", (0.26, 0.13, 0.58), (bed_x, 0.83, bed_z - 0.22), segs=14, rings=8)
    # Tay phai (phia cua so +X) nam yen tren nem co day truyen dich
    FB.limb("pajama_stripe", (bed_x + 0.20, 0.83, bed_z + 0.44), (bed_x + 0.28, 0.82, bed_z + 0.12), 0.052, 0.042, segs=10)
    FB.ellipsoid("skin_pale", (0.042, 0.028, 0.058), (bed_x + 0.28, 0.82, bed_z + 0.04), segs=10, rings=6)

    # Dau Ong Phat (Node rieng FatherHead de xoay nhin ra cua so / nhin Hanh!)
    fh_x, fh_y, fh_z = bed_x, 0.90, bed_z + 0.68
    FH = B.new_group("FatherHead", origin=(fh_x, fh_y, fh_z))
    FH.cyl("skin_pale", 0.048, 0.052, 0.09, (fh_x, fh_y - 0.04, fh_z - 0.06), rot=(1.1, 0.0, 0.0), segs=10)
    FH.ellipsoid("skin_pale", (0.096, 0.106, 0.116), (fh_x, fh_y + 0.02, fh_z + 0.02), segs=16, rings=10)
    FH.ellipsoid("hair_gray", (0.100, 0.092, 0.100), (fh_x, fh_y + 0.04, fh_z + 0.06), segs=14, rings=8)
    # Khuon mat Ong Phat (nam ngua, mat huong len +Y va hoi ve -Z)
    for sx in (-0.035, 0.035):
        FH.ellipsoid("skin_dark", (0.018, 0.010, 0.010), (fh_x + sx, fh_y + 0.115, fh_z + 0.02), segs=8, rings=6)
        FH.ellipsoid("eye_white", (0.014, 0.008, 0.009), (fh_x + sx, fh_y + 0.118, fh_z + 0.015), segs=8, rings=6)
        FH.ellipsoid("black_dark", (0.007, 0.006, 0.007), (fh_x + sx, fh_y + 0.123, fh_z + 0.013), segs=8, rings=6)
        FH.box("hair_gray", (0.030, 0.008, 0.009), (fh_x + sx, fh_y + 0.120, fh_z + 0.044))
    FH.limb("skin_pale", (fh_x, fh_y + 0.122, fh_z + 0.022), (fh_x, fh_y + 0.140, fh_z - 0.015), 0.010, 0.013, segs=8)
    FH.ellipsoid("skin_dark", (0.022, 0.007, 0.008), (fh_x, fh_y + 0.112, fh_z - 0.045), segs=8, rings=4)

    # Tay trai Ong Phat (Node rieng FatherHand de dua ra nam tay Hanh & dua So do!)
    fhd_x, fhd_y, fhd_z = bed_x - 0.21, 0.84, bed_z + 0.42
    FHand = B.new_group("FatherHand", origin=(fhd_x, fhd_y, fhd_z))
    FHand.limb("pajama_stripe", (fhd_x, fhd_y, fhd_z), (fhd_x - 0.14, fhd_y + 0.02, fhd_z - 0.26), 0.050, 0.040, segs=10)
    FHand.ellipsoid("skin_pale", (0.042, 0.026, 0.062), (fhd_x - 0.18, fhd_y + 0.03, fhd_z - 0.34), segs=10, rings=6)

    # Cuon So Do (RedDeed) & Cay but (SignPen) tren tu dau giuong / giuong
    rd_x, rd_y, rd_z = 2.40, 0.83, 2.24
    RDeed = B.new_group("RedDeed", origin=(rd_x, rd_y, rd_z))
    RDeed.box("deed_red", (0.24, 0.018, 0.32), (rd_x, rd_y + 0.009, rd_z), rot=(0.0, 0.18, 0.0))
    RDeed.box("gold_gilt", (0.12, 0.020, 0.08), (rd_x, rd_y + 0.011, rd_z + 0.04), rot=(0.0, 0.18, 0.0))
    RDeed.cyl("pen_blue", 0.006, 0.005, 0.16, (rd_x + 0.08, rd_y + 0.024, rd_z - 0.02), rot=(math.pi * 0.5, 0.35, 0.0), segs=8)

    # =================================================================
    # 6. NHAN VAT ME - BA LAN (Node Mother dung gan cua phong 102 don Hanh)
    # =================================================================
    mx, mz = 1.45, -0.55
    MO = B.new_group("Mother", origin=(mx, 0.0, mz))
    for sx in (-0.085, 0.085):
        MO.cyl("mom_pants", 0.055, 0.045, 0.76, (mx + sx, 0.39, mz), segs=10)
    MO.cyl("mom_shirt", 0.155, 0.135, 0.72, (mx, 1.04, mz), segs=14)
    MO.ellipsoid("mom_shirt", (0.185, 0.072, 0.105), (mx, 1.35, mz), segs=14, rings=8)
    for sx in (-0.185, 0.185):
        MO.limb("mom_shirt", (mx + sx, 1.33, mz), (mx + sx * 0.85, 1.00, mz - 0.08), 0.042, 0.034, segs=10)
        MO.ellipsoid("skin_warm", (0.032, 0.028, 0.036), (mx + sx * 0.85, 0.96, mz - 0.10), segs=8, rings=6)
    MO.cyl("skin_warm", 0.040, 0.038, 0.085, (mx, 1.43, mz), segs=10)
    MO.ellipsoid("skin_warm", (0.086, 0.102, 0.092), (mx, 1.53, mz), segs=14, rings=10)
    MO.ellipsoid("hair_dark", (0.092, 0.088, 0.094), (mx, 1.56, mz + 0.025), segs=14, rings=8)
    MO.ellipsoid("hair_dark", (0.055, 0.052, 0.052), (mx, 1.52, mz + 0.11), segs=10, rings=6)
    # Mat mui Me (huong -Z ra phia cua phong don Hanh)
    for sx in (-0.030, 0.030):
        MO.ellipsoid("eye_white", (0.014, 0.009, 0.008), (mx + sx, 1.542, mz - 0.086), segs=8, rings=6)
        MO.ellipsoid("black_dark", (0.007, 0.007, 0.006), (mx + sx, 1.542, mz - 0.092), segs=8, rings=6)
        MO.box("hair_dark", (0.026, 0.006, 0.008), (mx + sx, 1.560, mz - 0.087))
    MO.ellipsoid("skin_dark", (0.016, 0.005, 0.008), (mx, 1.494, mz - 0.088), segs=8, rings=4)

    # --- Markers ---
    B.add_marker("MARK_Start", (1.20, 0.0, -8.20))
    B.add_marker("MARK_Nurse", (3.10, 0.0, -5.85))
    B.add_marker("MARK_Door102", (0.02, 0.0, -2.50))
    B.add_marker("MARK_VisitorSeat", (2.22, 0.0, 1.45))
    B.add_marker("MARK_Father", (bed_x, 0.90, bed_z + 0.55))

    B.export(OUT_GLB)


if __name__ == "__main__":
    build_hospital_scene()
