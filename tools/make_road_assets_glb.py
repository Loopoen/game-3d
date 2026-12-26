#!/usr/bin/env python3
"""Sinh bo 3 model 3D nang cap cho Canh 2 (Chuyen xe ve que):
1. Assets/Models/motorbike.glb : Xe may Dream/Wave que ( yem kem, phuoc crôm, dong ho cong-to-met phat sang,
                                  guong chieu hau, bien so) + Bac tai xe xe om (ao khoac gio khaki co nep vai,
                                  co ao, mu bao hiem 3/4 co quai deo).
2. Assets/Models/old_man.glb   : Ong gia bi mu dung ben duong (ao ba ba nau son cu, quan vai den, dep cu,
                                  gay truc/go san sui co dot, guong mat gay hoc hac, chom rau bac, dai vai tho
                                  quan kin hai mat co nut that phia sau).
3. Assets/Models/road.glb      : Duong be tong uon luon co le dat co, muong nuoc phan chieu, cot moc cay so
                                  trang-do, cot dien & day dien vong, cay chuoi xoe tau la, bui tre lang,
                                  cay co thu van vo cay, co lau ven duong, ruong lua khom 3D va 11 ngoi nha
                                  dan doc duong que (co mai ngoi/ton, hien, hang rao, cua so).
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from glb_kit import GLBBuilder, TEX_DIR, MODELS_DIR, fbm

ROAD_A = 9.0
ROAD_K = 65.0


def road_cx(d):
    return ROAD_A * math.sin(d / ROAD_K)


def road_dx(d):
    return (ROAD_A / ROAD_K) * math.cos(d / ROAD_K)


def in_house_estate_zone(d, x):
    """Vung danh rieng cho duong mon dat & khuon vien nha go 3 gian tai d ~ 343.6, phia ben phai (+X)."""
    return (324.0 <= d <= 364.0) and (x > road_cx(d) + 1.50)


def ensure_road_textures():
    rng = np.random.default_rng(808)

    # 1) tex_driver_jacket.png: vai ao khoac gio xe om mau reu khaki co duong may & nep nhan
    h = w = 256
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n1 = fbm(h, w, 6, 6, 4, 811)
    weave = 0.5 + 0.5 * np.sin(xx * 1.4) * np.sin(yy * 1.4)
    fold = 0.5 + 0.5 * np.sin(yy / h * math.pi * 7.0 + n1 * 2.5)
    base = 0.30 + 0.08 * (n1 - 0.5) + 0.03 * (fold - 0.5) + 0.015 * (weave - 0.5)
    arr = np.dstack([base * 0.92, base * 1.06, base * 0.80])
    # Duong chi may vai & song lung ao
    seam = (np.abs(xx - w * 0.5) < 2.0) | (np.abs(yy - h * 0.28) < 2.0)
    arr[seam] *= 0.68
    # Dai phan quang cu mo ngang lung ao
    band = (yy > h * 0.30) & (yy < h * 0.335)
    arr[band] = arr[band] * 0.4 + np.array([0.52, 0.54, 0.48], dtype=np.float32) * 0.6
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, "tex_driver_jacket.png"))

    # 2) tex_old_cloth.png: vai tho nau son cu cua ong gia mu
    n2 = fbm(h, w, 8, 8, 5, 821)
    th = 0.5 + 0.5 * np.sin(xx * 1.9) + 0.5 * np.sin(yy * 1.7)
    b2 = 0.25 + 0.10 * (n2 - 0.5) + 0.025 * (th - 1.0)
    arr2 = np.dstack([b2 * 1.24, b2 * 0.88, b2 * 0.58])
    stain = np.clip((fbm(h, w, 4, 4, 4, 823) - 0.55) * 4.5, 0.0, 1.0)
    arr2 = arr2 * (1.0 - 0.45 * stain[..., None]) + np.array([0.14, 0.11, 0.08])[None, None, :] * (0.45 * stain[..., None])
    Image.fromarray((np.clip(arr2, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, "tex_old_cloth.png"))

    # 3) tex_blindfold.png: dai vai tho trang nga cu quan mat co nep gap
    hb, wb = 128, 256
    yb, xb = np.mgrid[0:hb, 0:wb].astype(np.float32)
    nb = fbm(hb, wb, 5, 10, 4, 831)
    pleat = 0.5 + 0.5 * np.sin(yb / hb * math.pi * 5.0 + nb * 1.8)
    bb = 0.72 + 0.12 * (nb - 0.5) + 0.09 * (pleat - 0.5)
    arr_b = np.dstack([bb * 1.02, bb * 0.97, bb * 0.86])
    edge_d = np.clip(1.0 - np.minimum(yb, hb - 1 - yb) / 14.0, 0.0, 1.0)
    arr_b *= (1.0 - 0.28 * edge_d[..., None])
    Image.fromarray((np.clip(arr_b, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, "tex_blindfold.png"))

    # 4) tex_bark.png: vo cay co thu san sui
    nk1 = fbm(h, w, 4, 28, 5, 841)
    nk2 = fbm(h, w, 16, 8, 3, 842)
    ridge = 0.5 + 0.5 * np.sin(xx / w * math.pi * 22.0 + nk1 * 5.0)
    bk = 0.19 + 0.10 * (nk1 - 0.5) + 0.06 * (ridge - 0.5) + 0.04 * (nk2 - 0.5)
    arr_k = np.dstack([bk * 1.15, bk * 0.92, bk * 0.70])
    moss = np.clip((fbm(h, w, 5, 5, 4, 845) - 0.60) * 5.0, 0.0, 1.0)
    arr_k = arr_k * (1.0 - 0.4 * moss[..., None]) + np.array([0.14, 0.22, 0.11])[None, None, :] * (0.4 * moss[..., None])
    Image.fromarray((np.clip(arr_k, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, "tex_bark.png"))

    # 5) tex_speedo.png: mat dong ho cong-to-met xe may phat sang diu ban dem
    im_s = Image.new("RGB", (128, 128), (14, 20, 18))
    dr = ImageDraw.Draw(im_s)
    dr.ellipse([8, 8, 120, 120], fill=(22, 38, 32), outline=(170, 180, 175), width=4)
    for ang_d in range(210, -35, -30):
        ar = math.radians(ang_d)
        x1, y1 = 64 + 38 * math.cos(ar), 64 - 38 * math.sin(ar)
        x2, y2 = 64 + 48 * math.cos(ar), 64 - 48 * math.sin(ar)
        dr.line([x1, y1, x2, y2], fill=(210, 235, 190), width=2)
    # Kim dong ho do cam chi ~35 km/h + den bao so xanh
    dr.line([64, 64, 42, 38], fill=(255, 95, 55), width=3)
    dr.ellipse([59, 59, 69, 69], fill=(200, 200, 200))
    dr.ellipse([58, 86, 70, 98], fill=(90, 235, 120))
    im_s.save(os.path.join(TEX_DIR, "tex_speedo.png"))


# =====================================================================
# 1. MOTORBIKE + DRIVER (Assets/Models/motorbike.glb)
#    Huong tien cua xe: -Z, +Y len tren, +X sang phai.
# =====================================================================
def build_motorbike_glb():
    B = GLBBuilder()
    B.add_mat("bk_maroon", (0.42, 0.08, 0.07), rough=0.28, metal=0.25)
    B.add_mat("bk_cream", (0.84, 0.81, 0.72), rough=0.36)
    B.add_mat("bk_black", (0.06, 0.06, 0.07), rough=0.55)
    B.add_mat("bk_rubber", (0.04, 0.04, 0.045), rough=0.88)
    B.add_mat("bk_chrome", (0.76, 0.78, 0.80), rough=0.18, metal=0.92)
    B.add_mat("bk_mirror", (0.75, 0.82, 0.88), rough=0.05, metal=0.96)
    B.add_mat("bk_seat", (0.09, 0.08, 0.075), rough=0.62)
    B.add_mat("bk_headlight", (1.0, 0.96, 0.84), rough=0.15, emit=(1.0, 0.92, 0.72))
    B.add_mat("bk_taillight", (0.92, 0.10, 0.08), rough=0.25, emit=(1.0, 0.12, 0.08))
    B.add_mat("bk_amber", (0.95, 0.52, 0.08), rough=0.28, emit=(0.45, 0.22, 0.02))
    B.add_mat("bk_speedo", (1.0, 1.0, 1.0), rough=0.22, tex_file="tex_speedo.png", emit=(0.75, 0.92, 0.78))
    B.add_mat("bk_plate", (0.86, 0.86, 0.82), rough=0.52)

    B.add_mat("dr_jacket", (1.0, 1.0, 1.0), rough=0.82, tex_file="tex_driver_jacket.png")
    B.add_mat("dr_collar", (0.20, 0.24, 0.18), rough=0.86)
    B.add_mat("dr_pants", (0.13, 0.15, 0.20), rough=0.88)
    B.add_mat("dr_skin", (0.64, 0.49, 0.37), rough=0.80)
    B.add_mat("dr_hair", (0.12, 0.11, 0.10), rough=0.88)
    B.add_mat("dr_helmet", (0.16, 0.24, 0.36), rough=0.28, metal=0.12)
    B.add_mat("dr_strap", (0.08, 0.08, 0.09), rough=0.75)
    B.add_mat("dr_shoe", (0.10, 0.08, 0.07), rough=0.76)

    BK = B.new_group("Bike", origin=(0.0, 0.0, 0.0))
    half_pi = math.pi * 0.5

    # Banh truoc (z=-0.66) & Banh sau (z=+0.62) co lop torus, vanh crôm, may-o va nan hoa
    for wz in (-0.66, 0.62):
        BK.torus("bk_rubber", 0.235, 0.056, (0.0, 0.295, wz), rot=(0.0, 0.0, half_pi), major_segs=24, minor_segs=12)
        BK.torus("bk_chrome", 0.182, 0.018, (0.0, 0.295, wz), rot=(0.0, 0.0, half_pi), major_segs=20, minor_segs=8)
        BK.cyl("bk_chrome", 0.075, 0.075, 0.09, (0.0, 0.295, wz), rot=(0.0, 0.0, half_pi), segs=14)
        for sp in range(8):
            ang = sp * math.pi / 4.0
            p1 = (0.0, 0.295 + 0.18 * math.cos(ang), wz + 0.18 * math.sin(ang))
            p2 = (0.0, 0.295 - 0.18 * math.cos(ang), wz - 0.18 * math.sin(ang))
            BK.limb("bk_chrome", p1, p2, 0.005, segs=6, caps=False)

    # Phuoc truoc, phuoc lo xo sau, gap sau & hop xich
    for sx in (-0.095, 0.095):
        BK.limb("bk_chrome", (sx, 0.295, -0.66), (sx * 0.95, 0.88, -0.44), 0.022, segs=10)
        BK.limb("bk_chrome", (sx * 1.15, 0.30, 0.62), (sx * 1.10, 0.68, 0.44), 0.024, segs=10)
        BK.limb("bk_black", (sx * 1.10, 0.295, 0.62), (sx * 1.05, 0.34, 0.12), 0.022, segs=8)
    BK.box("bk_black", (0.055, 0.12, 0.56), (-0.115, 0.31, 0.36))  # hop xich

    # De chan bun truoc, yem xe mau kem co dien (Honda Dream), suon & cop sau do man
    BK.box("bk_maroon", (0.17, 0.08, 0.38), (0.0, 0.56, -0.62), rot=(0.24, 0.0, 0.0))
    BK.box("bk_cream", (0.42, 0.54, 0.07), (0.0, 0.60, -0.41), rot=(-0.22, 0.0, 0.0))  # yem xe trang kem
    BK.box("bk_maroon", (0.24, 0.30, 0.16), (0.0, 0.88, -0.48), rot=(-0.20, 0.0, 0.0)) # mat na truoc
    BK.box("bk_black", (0.24, 0.18, 0.48), (0.0, 0.42, -0.14))
    BK.box("bk_maroon", (0.31, 0.25, 0.84), (0.0, 0.58, 0.24))
    BK.box("bk_cream", (0.325, 0.06, 0.58), (0.0, 0.60, 0.22))  # tem suon trang kem

    # Yen xe hai tang + baga crôm + den hau + xi-nhan + bien so
    BK.box("bk_seat", (0.31, 0.11, 0.74), (0.0, 0.78, 0.24))
    BK.box("bk_seat", (0.29, 0.08, 0.28), (0.0, 0.81, 0.58))
    BK.torus("bk_chrome", 0.13, 0.013, (0.0, 0.81, 0.76), major_segs=14, minor_segs=8)
    BK.box("bk_taillight", (0.13, 0.065, 0.04), (0.0, 0.73, 0.86))
    for sx in (-0.11, 0.11):
        BK.box("bk_amber", (0.045, 0.045, 0.035), (sx, 0.73, 0.85))
    BK.box("bk_black", (0.17, 0.28, 0.04), (0.0, 0.56, 0.83), rot=(-0.32, 0.0, 0.0))
    BK.box("bk_plate", (0.17, 0.11, 0.015), (0.0, 0.57, 0.87), rot=(-0.24, 0.0, 0.0))

    # Dau den, ghi-dong, mat dong ho cong-to-met phat sang, tay nam, guong chieu hau & po crôm
    BK.box("bk_maroon", (0.34, 0.13, 0.18), (0.0, 1.02, -0.40))
    BK.box("bk_headlight", (0.18, 0.10, 0.03), (0.0, 1.01, -0.50))
    for sx in (-0.13, 0.13):
        BK.box("bk_amber", (0.055, 0.075, 0.03), (sx, 1.01, -0.49))
    # Mat dong ho cong-to-met nghieng ve phia nguoi ngoi
    BK.cyl("bk_speedo", 0.068, 0.068, 0.02, (0.0, 1.075, -0.37), rot=(1.05, 0.0, 0.0), segs=16)
    BK.limb("bk_chrome", (-0.31, 1.03, -0.34), (0.31, 1.03, -0.34), 0.016, segs=10)
    for sx in (-1.0, 1.0):
        BK.limb("bk_rubber", (sx * 0.21, 1.03, -0.34), (sx * 0.33, 1.025, -0.32), 0.026, segs=10)
        # Chan guong & mat guong chieu hau phan chieu
        BK.limb("bk_chrome", (sx * 0.22, 1.05, -0.35), (sx * 0.33, 1.23, -0.36), 0.007, segs=8)
        BK.box("bk_black", (0.11, 0.07, 0.022), (sx * 0.35, 1.24, -0.36), rot=(0.0, sx * 0.18, 0.0))
        BK.box("bk_mirror", (0.096, 0.058, 0.025), (sx * 0.35, 1.24, -0.356), rot=(0.0, sx * 0.18, 0.0))
        # Gac chan truoc & sau
        BK.box("bk_rubber", (0.09, 0.025, 0.04), (sx * 0.20, 0.30, -0.18))
        BK.box("bk_rubber", (0.08, 0.022, 0.035), (sx * 0.18, 0.36, 0.32))
    # Po xe ma crôm ben phai (+X)
    BK.limb("bk_chrome", (0.14, 0.28, -0.05), (0.18, 0.34, 0.66), 0.034, 0.044, segs=12)

    # --- BAC TAI XE XE OM (Node rieng 'Driver' voi tam xoay tai hong de nghieng theo cua) ---
    DR = B.new_group("Driver", origin=(0.0, 0.86, 0.04))
    # Hong, lung ao khoac gio hoi khom ve truoc, vai & co ao
    DR.ellipsoid("dr_pants", (0.175, 0.11, 0.145), (0.0, 0.88, 0.04), segs=14, rings=8)
    DR.limb("dr_jacket", (0.0, 0.89, 0.04), (0.0, 1.37, -0.06), 0.168, 0.185, segs=16, tile=0.55)
    DR.ellipsoid("dr_jacket", (0.225, 0.095, 0.13), (0.0, 1.37, -0.06), segs=16, rings=8, tile=0.6)
    DR.cyl("dr_collar", 0.082, 0.076, 0.075, (0.0, 1.43, -0.08), rot=(-0.15, 0.0, 0.0), segs=14)
    DR.cyl("dr_skin", 0.054, 0.050, 0.10, (0.0, 1.47, -0.09), rot=(-0.12, 0.0, 0.0), segs=12)

    # Hai chan & giay dat tren gac chan, hai tay nam ghi-dong
    for sx in (-1.0, 1.0):
        hip = (sx * 0.115, 0.87, 0.03)
        knee = (sx * 0.165, 0.69, -0.22)
        ankle = (sx * 0.175, 0.34, -0.19)
        DR.limb("dr_pants", hip, knee, 0.076, 0.064, segs=12)
        DR.limb("dr_pants", knee, ankle, 0.062, 0.048, segs=12)
        DR.box("dr_shoe", (0.095, 0.07, 0.22), (sx * 0.175, 0.32, -0.24))

        sh = (sx * 0.20, 1.36, -0.06)
        elb = (sx * 0.26, 1.15, -0.18)
        hand = (sx * 0.265, 1.035, -0.325)
        DR.limb("dr_jacket", sh, elb, 0.060, 0.052, segs=12, tile=0.45)
        DR.limb("dr_jacket", elb, hand, 0.050, 0.040, segs=12, tile=0.45)
        DR.ellipsoid("dr_skin", (0.042, 0.035, 0.048), hand, segs=10, rings=6)

    # Dau, toc gay, tai & Mu bao hiem 3/4 co vien cao su + quai deo
    DR.ellipsoid("dr_skin", (0.096, 0.115, 0.104), (0.0, 1.57, -0.11), segs=16, rings=10)
    DR.ellipsoid("dr_hair", (0.098, 0.085, 0.102), (0.0, 1.56, -0.08), segs=14, rings=8)
    for sx in (-1.0, 1.0):
        DR.ellipsoid("dr_skin", (0.018, 0.034, 0.024), (sx * 0.096, 1.56, -0.10), segs=8, rings=6)
        DR.limb("dr_strap", (sx * 0.092, 1.55, -0.11), (sx * 0.045, 1.46, -0.13), 0.006, segs=6)
    DR.ellipsoid("dr_helmet", (0.126, 0.122, 0.136), (0.0, 1.615, -0.105), segs=18, rings=12)
    DR.torus("bk_black", 0.122, 0.010, (0.0, 1.565, -0.105), rot=(0.14, 0.0, 0.0), major_segs=18, minor_segs=6)
    DR.box("bk_black", (0.19, 0.018, 0.08), (0.0, 1.635, -0.225), rot=(0.18, 0.0, 0.0))  # luoi trai mu
    DR.box("bk_plate", (0.065, 0.024, 0.008), (0.0, 1.585, 0.028))  # tem phan quang sau mu

    B.add_marker("MARK_Seat", (-0.14, 1.56, 0.86))
    B.add_marker("MARK_Headlight", (0.0, 0.93, -0.66))
    B.export(os.path.join(MODELS_DIR, "motorbike.glb"))


# =====================================================================
# 2. BLINDFOLDED OLD MAN (Assets/Models/old_man.glb)
#    Mat huong -Z, +Y len tren, tay phai (+X) chong gay truc/go.
# =====================================================================
def build_old_man_glb():
    B = GLBBuilder()
    B.add_mat("om_skin", (0.58, 0.48, 0.39), rough=0.86)
    B.add_mat("om_skin_dark", (0.44, 0.35, 0.28), rough=0.90)
    B.add_mat("om_shirt", (1.0, 1.0, 1.0), rough=0.92, tex_file="tex_old_cloth.png")
    B.add_mat("om_pants", (0.13, 0.12, 0.11), rough=0.94)
    B.add_mat("om_blindfold", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_blindfold.png")
    B.add_mat("om_hair", (0.66, 0.65, 0.62), rough=0.88)
    B.add_mat("om_cane", (0.34, 0.23, 0.12), rough=0.68, tex_file="tex_dark_wood.png")
    B.add_mat("om_cane_node", (0.22, 0.15, 0.08), rough=0.75)
    B.add_mat("om_sandal", (0.16, 0.14, 0.12), rough=0.85)

    BD = B.new_group("Body", origin=(0.0, 0.0, 0.0))

    # Dep cu, ban chan gay, ong quan vai den rong & lung hoi cong
    for sx in (-1.0, 1.0):
        BD.box("om_sandal", (0.10, 0.024, 0.25), (sx * 0.105, 0.012, -0.04))
        BD.box("om_sandal", (0.104, 0.018, 0.07), (sx * 0.105, 0.036, -0.08))
        BD.ellipsoid("om_skin", (0.042, 0.028, 0.095), (sx * 0.105, 0.036, -0.04), segs=10, rings=6)
        BD.limb("om_skin", (sx * 0.105, 0.04, -0.01), (sx * 0.105, 0.16, -0.005), 0.034, 0.038, segs=10)
        BD.limb("om_pants", (sx * 0.105, 0.14, -0.005), (sx * 0.102, 0.50, -0.015), 0.076, 0.070, segs=12)
        BD.limb("om_pants", (sx * 0.102, 0.50, -0.015), (sx * 0.095, 0.86, 0.01), 0.074, 0.082, segs=12)

    BD.ellipsoid("om_pants", (0.17, 0.11, 0.125), (0.0, 0.87, 0.01), segs=14, rings=8)
    # Than ao ba ba nau son cu (co ta ao xoe nhe phia duoi + hang khuy giua nguc)
    BD.cyl("om_shirt", 0.195, 0.165, 0.24, (0.0, 0.88, 0.005), segs=16, tile=0.45)  # vat ao ba ba
    BD.limb("om_shirt", (0.0, 0.94, 0.01), (0.0, 1.38, -0.025), 0.162, 0.172, segs=16, tile=0.50)
    BD.ellipsoid("om_shirt", (0.215, 0.085, 0.115), (0.0, 1.37, -0.025), segs=16, rings=8, tile=0.45)
    BD.cyl("om_shirt", 0.064, 0.060, 0.055, (0.0, 1.43, -0.022), segs=12, tile=0.3)
    for ky in (0.94, 1.05, 1.16, 1.27, 1.37):
        BD.ellipsoid("om_cane_node", (0.009, 0.009, 0.008), (0.0, ky, -0.175), segs=6, rings=4)
    BD.limb("om_skin", (0.0, 1.41, -0.018), (0.0, 1.49, -0.015), 0.044, 0.040, segs=12)

    # Tay trai (-X) buong thong gay guoc; Tay phai (+X) dua ra chong gay go
    BD.limb("om_shirt", (-0.195, 1.36, -0.02), (-0.225, 1.09, -0.03), 0.054, 0.048, segs=12, tile=0.4)
    BD.limb("om_shirt", (-0.225, 1.09, -0.03), (-0.215, 0.85, -0.065), 0.046, 0.040, segs=12, tile=0.4)
    BD.ellipsoid("om_skin", (0.032, 0.058, 0.038), (-0.215, 0.81, -0.072), segs=10, rings=6)

    BD.limb("om_shirt", (0.195, 1.36, -0.02), (0.245, 1.10, -0.06), 0.054, 0.048, segs=12, tile=0.4)
    BD.limb("om_shirt", (0.245, 1.10, -0.06), (0.255, 0.94, -0.175), 0.046, 0.040, segs=12, tile=0.4)
    BD.ellipsoid("om_skin", (0.040, 0.042, 0.048), (0.258, 0.92, -0.185), segs=10, rings=6)

    # Gay truc / go gia co dot mau san sui & tay cam cong
    cane_pts = [
        (0.275, 0.0, -0.205),
        (0.270, 0.25, -0.198),
        (0.264, 0.50, -0.192),
        (0.262, 0.74, -0.188),
        (0.258, 0.96, -0.185),
    ]
    for i in range(len(cane_pts) - 1):
        BD.limb("om_cane", cane_pts[i], cane_pts[i + 1], 0.020, 0.019, segs=10, tile=0.35)
        if i > 0:
            BD.torus("om_cane_node", 0.020, 0.0045, cane_pts[i], major_segs=12, minor_segs=6)
    BD.limb("om_cane", (0.258, 0.96, -0.185), (0.255, 0.985, -0.115), 0.020, 0.018, segs=10)

    # --- DAU ONG GIA (Node rieng 'Head' xoay quanh co tai (0.0, 1.45, -0.015)) ---
    hpiv = (0.0, 1.45, -0.015)
    HD = B.new_group("Head", origin=hpiv)
    hx, hy, hz = 0.0, 1.565, -0.030
    HD.ellipsoid("om_skin", (0.094, 0.118, 0.104), (hx, hy, hz), segs=18, rings=12)
    # Go ma cao, ham gay, cam, mui, hoc mieng & nep nhan
    for sx in (-1.0, 1.0):
        HD.ellipsoid("om_skin", (0.032, 0.026, 0.034), (sx * 0.064, hy - 0.022, hz - 0.072), segs=10, rings=6)
        HD.ellipsoid("om_skin_dark", (0.024, 0.028, 0.020), (sx * 0.056, hy - 0.055, hz - 0.065), segs=8, rings=6)
        HD.ellipsoid("om_skin", (0.016, 0.038, 0.026), (sx * 0.096, hy - 0.01, hz + 0.005), segs=8, rings=6)
    HD.ellipsoid("om_skin", (0.018, 0.028, 0.026), (hx, hy - 0.024, hz - 0.102), segs=10, rings=6)  # mui
    HD.ellipsoid("om_skin", (0.036, 0.028, 0.034), (hx, hy - 0.088, hz - 0.072), segs=10, rings=6)  # cam
    HD.box("om_skin_dark", (0.046, 0.008, 0.012), (hx, hy - 0.064, hz - 0.090))                     # mieng
    # Toc bac thua phia sau & chom rau bac duoi cam
    HD.ellipsoid("om_hair", (0.097, 0.096, 0.098), (hx, hy + 0.024, hz + 0.016), segs=14, rings=10)
    HD.cyl("om_hair", 0.006, 0.024, 0.065, (hx, hy - 0.125, hz - 0.078), rot=(0.15, 0.0, 0.0), segs=8)

    # Dai vai tho cu quan kin hai mat (2 lop cheo nhe + nut that & duoi vai sau gay)
    HD.cyl("om_blindfold", 0.102, 0.100, 0.058, (hx, hy + 0.012, hz - 0.002), segs=20, tile=0.35)
    HD.cyl("om_blindfold", 0.104, 0.103, 0.032, (hx, hy + 0.010, hz - 0.002), rot=(0.0, 0.0, 0.10), segs=20, tile=0.35)
    HD.ellipsoid("om_blindfold", (0.034, 0.026, 0.026), (hx, hy + 0.008, hz + 0.104), segs=10, rings=6)
    HD.box("om_blindfold", (0.028, 0.12, 0.010), (hx + 0.018, hy - 0.045, hz + 0.112), rot=(-0.24, 0.0, 0.14), tile=0.25)
    HD.box("om_blindfold", (0.024, 0.10, 0.010), (hx - 0.016, hy - 0.038, hz + 0.110), rot=(-0.20, 0.0, -0.16), tile=0.25)

    B.add_marker("MARK_HeadPivot", hpiv)
    B.add_marker("MARK_HeadTop", (0.0, 1.75, -0.03))
    B.export(os.path.join(MODELS_DIR, "old_man.glb"))


# =====================================================================
# 3. COUNTRY ROAD ENVIRONMENT (Assets/Models/road.glb)
#    Toa do Godot Y-up: duong chay doc theo -Z (d = -40 .. 420 -> z = -d, x = 9*sin(d/65)).
# =====================================================================
def _add_banana_tree(G, px, pz, scale, rng):
    """Cay chuoi ven duong que voi than gia & 7 tau la chuoi xoe cong bat anh den xe."""
    h_stem = 2.05 * scale
    G.cyl("banana_stem", 0.13 * scale, 0.095 * scale, h_stem, (px, h_stem * 0.5, pz), segs=10)
    n_leaves = 7
    base_az = float(rng.uniform(0, 2 * math.pi))
    for k in range(n_leaves):
        az = base_az + k * (2.0 * math.pi / n_leaves) + float(rng.uniform(-0.22, 0.22))
        ca, sa = math.cos(az), math.sin(az)
        nx_p, nz_p = -sa, ca
        L1, L2 = 0.85 * scale, 1.72 * scale
        w1, w2 = 0.22 * scale, 0.27 * scale
        y0 = h_stem - 0.08 * scale
        y1 = h_stem + float(rng.uniform(0.32, 0.62)) * scale
        y2 = h_stem - float(rng.uniform(0.18, 0.55)) * scale
        m_lf = "banana_leaf" if k % 3 != 0 else "banana_leaf_old"
        # Doan cuong xoe len
        G.quad_world(
            m_lf,
            (px - nx_p * w1 * 0.4, y0, pz - nz_p * w1 * 0.4),
            (px + nx_p * w1 * 0.4, y0, pz + nz_p * w1 * 0.4),
            (px + ca * L1 + nx_p * w2, y1, pz + sa * L1 + nz_p * w2),
            (px + ca * L1 - nx_p * w2, y1, pz + sa * L1 - nz_p * w2),
        )
        # Doan ngon la cong ru xuong tu nhien
        G.quad_world(
            m_lf,
            (px + ca * L1 - nx_p * w2, y1, pz + sa * L1 - nz_p * w2),
            (px + ca * L1 + nx_p * w2, y1, pz + sa * L1 + nz_p * w2),
            (px + ca * L2 + nx_p * w1 * 0.6, y2, pz + sa * L2 + nz_p * w1 * 0.6),
            (px + ca * L2 - nx_p * w1 * 0.6, y2, pz + sa * L2 - nz_p * w1 * 0.6),
        )


def _add_bamboo_clump(G, px, pz, rng):
    """Bui tre lang gom nhieu than tre cao uon cong ve phia duong va tan la tre."""
    n_culms = int(rng.integers(5, 8))
    for _ in range(n_culms):
        ox = float(rng.uniform(-0.45, 0.45))
        oz = float(rng.uniform(-0.45, 0.45))
        h_b = float(rng.uniform(5.2, 7.6))
        lean_ang = float(rng.uniform(0, 2 * math.pi))
        lean_r = float(rng.uniform(0.6, 1.5))
        p0 = (px + ox, 0.0, pz + oz)
        p1 = (px + ox + 0.35 * lean_r * math.cos(lean_ang), h_b * 0.52, pz + oz + 0.35 * lean_r * math.sin(lean_ang))
        p2 = (px + ox + lean_r * math.cos(lean_ang), h_b, pz + oz + lean_r * math.sin(lean_ang))
        G.limb("bamboo_culm", p0, p1, 0.055, 0.045, segs=7, caps=False)
        G.limb("bamboo_culm", p1, p2, 0.045, 0.024, segs=7, caps=False)
        # Tan la tre tren ngon
        for _ in range(2):
            lx = p2[0] + float(rng.uniform(-0.55, 0.55))
            ly = p2[1] + float(rng.uniform(-0.65, 0.35))
            lz = p2[2] + float(rng.uniform(-0.55, 0.55))
            G.ellipsoid("leaf_bamboo", (0.85, 0.48, 0.85), (lx, ly, lz), segs=8, rings=5)


def _add_rural_house(H, hx, hz, yaw, style, lit, rng):
    """Nha dan doc duong que Viet Nam: co hien, mai ngoi/ton doc, cua go, cua so, bep phu & hang rao."""
    cy_r, sy_r = math.cos(yaw), math.sin(yaw)

    def pt(lx, ly, lz):
        return (hx + lx * cy_r + lz * sy_r, ly, hz - lx * sy_r + lz * cy_r)

    w = float(rng.uniform(6.2, 8.6))
    d = float(rng.uniform(4.6, 5.8))
    h = float(rng.uniform(2.8, 3.3))
    m_wall = "h_plaster" if style % 2 == 0 else "h_brick"
    m_roof = "h_roof_tile" if style % 3 != 2 else "h_roof_tin"

    # Nen nha + than nha chinh + hien truoc (huong ve phia +Z cuc bo cua ngoi nha, xoay ve duong)
    H.box("rd_stone", (w + 0.4, 0.24, d + 1.5), pt(0.0, 0.12, 0.55), rot=(0.0, yaw, 0.0), tile=1.5)
    H.box(m_wall, (w, h, d), pt(0.0, 0.24 + h * 0.5, 0.0), rot=(0.0, yaw, 0.0), tile=1.8)

    # 3 cot hien truoc nha
    for cx_p in (-w * 0.44, 0.0, w * 0.44):
        H.box("h_wood", (0.14, h - 0.15, 0.14), pt(cx_p, 0.24 + (h - 0.15) * 0.5, d * 0.5 + 1.05), rot=(0.0, yaw, 0.0))

    # Mai doc 2 chieu co ria mai vuon che hien + tam giac dau hoi
    ridge_y = 0.24 + h + 1.45
    eave_f_y = 0.24 + h - 0.22
    eave_b_y = 0.24 + h - 0.08
    hw = w * 0.5 + 0.42
    zf = d * 0.5 + 1.32
    zb = -d * 0.5 - 0.42
    H.quad_world(m_roof, pt(-hw, eave_f_y, zf), pt(hw, eave_f_y, zf), pt(hw, ridge_y, 0.1), pt(-hw, ridge_y, 0.1), (0, 2.5), (4.5, 2.5), (4.5, 0), (0, 0))
    H.quad_world(m_roof, pt(hw, eave_b_y, zb), pt(-hw, eave_b_y, zb), pt(-hw, ridge_y, 0.1), pt(hw, ridge_y, 0.1), (0, 2.2), (4.5, 2.2), (4.5, 0), (0, 0))
    for sx in (-1.0, 1.0):
        gx = sx * (w * 0.5 - 0.02)
        H.tri_world(m_wall, pt(gx, 0.24 + h, d * 0.5), pt(gx, 0.24 + h, -d * 0.5), pt(gx, ridge_y - 0.04, 0.1))

    # Cua chinh go & 2 cua so mat tien (1 so nha con sang den vang diu, so khac da tat den ngu)
    H.box("h_wood", (1.25, 2.05, 0.08), pt(0.0, 0.24 + 1.025, d * 0.5 + 0.02), rot=(0.0, yaw, 0.0))
    m_win = "h_win_lit" if lit else "h_wood"
    for sx in (-1.0, 1.0):
        H.box("h_wood", (1.02, 1.02, 0.07), pt(sx * w * 0.29, 0.24 + 1.48, d * 0.5 + 0.02), rot=(0.0, yaw, 0.0))
        H.box(m_win, (0.86, 0.86, 0.09), pt(sx * w * 0.29, 0.24 + 1.48, d * 0.5 + 0.02), rot=(0.0, yaw, 0.0))
    if lit:
        # Bong den hien nho
        H.ellipsoid("h_win_lit", (0.06, 0.07, 0.06), pt(0.0, 0.24 + h - 0.25, d * 0.5 + 0.55), segs=8, rings=6)

    # Gian bep phu nho sat hong + hang rao thap truoc san
    side_k = 1.0 if style % 2 == 0 else -1.0
    kw = 2.6
    H.box(m_wall, (kw, h * 0.76, d * 0.78), pt(side_k * (w * 0.5 + kw * 0.5 - 0.05), 0.20 + h * 0.38, -0.2), rot=(0.0, yaw, 0.0), tile=1.5)
    H.box(m_roof, (kw + 0.4, 0.08, d * 0.88), pt(side_k * (w * 0.5 + kw * 0.5), 0.24 + h * 0.78, -0.2), rot=(0.14, yaw, -side_k * 0.16), tile=1.5)
    # Tuong rao gach thap co cong nho truoc san
    fz = d * 0.5 + 3.4
    for sx in (-1.0, 1.0):
        H.box("h_brick", (w * 0.42, 0.95, 0.18), pt(sx * (w * 0.32 + 0.65), 0.475, fz), rot=(0.0, yaw, 0.0), tile=1.3)
        H.box("h_plaster", (0.34, 1.25, 0.34), pt(sx * 0.85, 0.625, fz), rot=(0.0, yaw, 0.0))


def build_road_glb():
    B = GLBBuilder()
    B.add_mat("rd_road", (1.0, 1.0, 1.0), rough=0.58, tex_file="tex_road.png")
    B.add_mat("rd_shoulder", (0.34, 0.28, 0.20), rough=0.94, tex_file="tex_dirt_path.png")
    B.add_mat("rd_ground", (1.0, 1.0, 1.0), rough=0.95, tex_file="tex_grass_field.png")
    B.add_mat("rd_ditch_water", (0.07, 0.10, 0.10), rough=0.14, metal=0.06)
    B.add_mat("rd_bund", (0.21, 0.18, 0.12), rough=0.95)
    B.add_mat("rd_stone", (0.48, 0.49, 0.48), rough=0.82, tex_file="tex_concrete.png")
    B.add_mat("rd_mile_white", (0.86, 0.86, 0.83), rough=0.72)
    B.add_mat("rd_mile_red", (0.68, 0.16, 0.14), rough=0.68)

    B.add_mat("tuft_rice_a", (0.19, 0.33, 0.10), rough=0.86, double_sided=True)
    B.add_mat("tuft_rice_b", (0.28, 0.37, 0.12), rough=0.86, double_sided=True)
    B.add_mat("wild_grass", (0.15, 0.27, 0.09), rough=0.88, double_sided=True)
    B.add_mat("bush_dark", (0.08, 0.16, 0.07), rough=0.92, double_sided=True)
    B.add_mat("bush_mid", (0.12, 0.22, 0.09), rough=0.90, double_sided=True)
    B.add_mat("tree_bark", (1.0, 1.0, 1.0), rough=0.92, tex_file="tex_bark.png")
    B.add_mat("leaf_a", (0.07, 0.15, 0.06), rough=0.92)
    B.add_mat("leaf_b", (0.10, 0.19, 0.08), rough=0.92)
    B.add_mat("leaf_dark", (0.04, 0.09, 0.05), rough=0.94)
    B.add_mat("banana_stem", (0.24, 0.32, 0.15), rough=0.78)
    B.add_mat("banana_leaf", (0.16, 0.34, 0.11), rough=0.68, double_sided=True)
    B.add_mat("banana_leaf_old", (0.30, 0.32, 0.12), rough=0.78, double_sided=True)
    B.add_mat("bamboo_culm", (0.22, 0.33, 0.14), rough=0.58)
    B.add_mat("leaf_bamboo", (0.11, 0.23, 0.09), rough=0.86)

    B.add_mat("rd_pole", (0.46, 0.46, 0.44), rough=0.88, tex_file="tex_concrete.png")
    B.add_mat("rd_wire", (0.04, 0.04, 0.045), rough=0.55)
    B.add_mat("h_plaster", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_plaster.png")
    B.add_mat("h_brick", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_brick.png")
    B.add_mat("h_roof_tile", (1.0, 1.0, 1.0), rough=0.84, tex_file="tex_roof.png", double_sided=True)
    B.add_mat("h_roof_tin", (0.34, 0.37, 0.39), rough=0.52, metal=0.45, double_sided=True)
    B.add_mat("h_wood", (0.28, 0.20, 0.13), rough=0.72, tex_file="tex_dark_wood.png")
    B.add_mat("h_win_lit", (1.0, 0.78, 0.42), rough=0.35, emit=(0.92, 0.66, 0.30))

    D0, D1 = -40.0, 420.0
    HALF_W = 1.72
    SH_W = 2.45
    rng = np.random.default_rng(2026)

    # 1) Mat dat ruong rong
    GR = B.new_group("Ground")
    GR.quad_world("rd_ground", (-80.0, 0.0, 40.0), (80.0, 0.0, 40.0), (80.0, 0.0, -440.0), (-80.0, 0.0, -440.0),
                  (0.0, 0.0), (50.0, 0.0), (50.0, 150.0), (0.0, 150.0))

    # 2) Mat duong be tong + 2 le duong dat co + cot moc cay so trang-do
    RD = B.new_group("Road")
    ds = np.arange(D0, D1 + 0.01, 3.0)
    prev = None
    for d in ds:
        dx = road_dx(float(d))
        L = math.hypot(dx, 1.0)
        # Khi nhin ve -Z (d tang), ben trai (-X) la (-1/L, 0, -dx/L), ben phai (+X) la (+1/L, 0, +dx/L)
        rx_n, rz_n = 1.0 / L, dx / L
        cx_p, cz_p = road_cx(float(d)), -float(d)
        pl = (cx_p - rx_n * HALF_W, 0.045, cz_p - rz_n * HALF_W)
        pr = (cx_p + rx_n * HALF_W, 0.045, cz_p + rz_n * HALF_W)
        sl = (cx_p - rx_n * SH_W, 0.006, cz_p - rz_n * SH_W)
        sr = (cx_p + rx_n * SH_W, 0.006, cz_p + rz_n * SH_W)
        vv = float(d) / 3.4
        if prev is not None:
            ppl, ppr, psl, psr, pvv = prev
            RD.quad_world("rd_road", ppl, ppr, pr, pl, (0.0, pvv), (1.0, pvv), (1.0, vv), (0.0, vv))
            RD.quad_world("rd_shoulder", psl, ppl, pl, sl, (0.0, pvv), (0.45, pvv), (0.45, vv), (0.0, vv))
            RD.quad_world("rd_shoulder", ppr, psr, sr, pr, (0.55, pvv), (1.0, pvv), (1.0, vv), (0.55, vv))
        prev = (pl, pr, sl, sr, vv)

    # Cot moc cay so be tong trang-do ven duong (rat bat den pha xe may ban dem!)
    for dm in (22.0, 92.0, 168.0, 238.0, 308.0):
        mx = road_cx(dm) + 2.05
        mz = -dm
        RD.box("rd_mile_white", (0.18, 0.46, 0.18), (mx, 0.23, mz))
        RD.box("rd_mile_red", (0.185, 0.15, 0.185), (mx, 0.52, mz))

    # 3) Muong nuoc, bo ruong & khom lua 3D doc hai ben duong
    FL = B.new_group("Fields")
    for side in (-1.0, 1.0):
        # Muong nuoc nho phan chieu anh trang doc ven duong
        for d in np.arange(-20.0, 405.0, 10.0):
            dm = float(d + 5.0)
            wx = road_cx(dm) + side * 3.35
            if in_house_estate_zone(dm, wx):
                continue
            ang = -math.atan(road_dx(dm))
            FL.box("rd_ditch_water", (1.05, 0.02, 10.2), (wx, 0.012, -dm), rot=(0.0, ang, 0.0))
        for off in (7.5, 15.0, 24.0, 35.0):
            for d in np.arange(D0, D1, 8.0):
                dm = float(d + 4.0)
                wx = road_cx(dm) + side * off
                if in_house_estate_zone(dm, wx):
                    continue
                ang = -math.atan(road_dx(dm))
                FL.box("rd_bund", (0.46, 0.18, 8.3), (wx, 0.07, -dm), rot=(0.0, ang, 0.0))

    # Khom lua 2 la cheo 3D + Co dai ven le duong
    for _ in range(950):
        d = float(rng.uniform(D0, D1))
        side = float(rng.choice([-1.0, 1.0]))
        off = float(rng.uniform(4.1, 13.5) if rng.random() < 0.74 else rng.uniform(13.5, 28.0))
        wx = road_cx(d) + side * off
        if in_house_estate_zone(d, wx):
            continue
        wz = -d
        hs = float(rng.uniform(0.36, 0.56))
        mr = "tuft_rice_a" if rng.random() < 0.55 else "tuft_rice_b"
        for ang in (0.3, 1.85):
            ar = ang + float(rng.uniform(-0.3, 0.3))
            dx, dz = 0.15 * math.cos(ar), 0.15 * math.sin(ar)
            FL.quad_world(mr, (wx - dx, 0.0, wz - dz), (wx + dx, 0.0, wz + dz),
                          (wx + dx * 1.4, hs, wz + dz * 1.4), (wx - dx * 1.4, hs, wz - dz * 1.4))

    # Co lau & co dai moc sat hai mep le duong be tong (tao chieu sau can canh khi den xe quet qua)
    for d in np.arange(-25.0, 410.0, 1.15):
        for side in (-1.0, 1.0):
            if rng.random() < 0.28:
                continue
            # Chua thoang cho ong gia dung tai d=150 (+X) va loi re nha 3 gian
            if side > 0 and 146.5 <= d <= 153.5:
                continue
            off = float(rng.uniform(1.88, 2.75))
            wx = road_cx(float(d)) + side * off
            if in_house_estate_zone(float(d), wx):
                continue
            wz = -float(d + rng.uniform(-0.4, 0.4))
            hg = float(rng.uniform(0.28, 0.62))
            for ang in (0.4, 1.9):
                ar = ang + float(rng.uniform(-0.3, 0.3))
                dx, dz = 0.14 * math.cos(ar), 0.14 * math.sin(ar)
                FL.quad_world("wild_grass", (wx - dx, 0.0, wz - dz), (wx + dx, 0.0, wz + dz),
                              (wx + dx * 1.45, hg, wz + dz * 1.45), (wx - dx * 1.45, hg, wz - dz * 1.45))

    # 4) Bui cay ven duong (ket hop khoi la mem + nhanh la cheo)
    BU = B.new_group("Bushes")
    for _ in range(165):
        d = float(rng.uniform(D0, D1))
        side = float(rng.choice([-1.0, 1.0]))
        if side > 0 and 145.5 <= d <= 154.5:
            continue
        off = float(rng.uniform(2.5, 6.2))
        wx = road_cx(d) + side * off
        if in_house_estate_zone(d, wx):
            continue
        wz = -d
        r = float(rng.uniform(0.45, 0.98))
        mb = "bush_dark" if rng.random() < 0.52 else "bush_mid"
        BU.ellipsoid(mb, (r, r * 0.68, r * float(rng.uniform(0.9, 1.45))), (wx, r * 0.46, wz), segs=9, rings=6)
        if rng.random() < 0.65:
            BU.ellipsoid("bush_mid", (r * 0.68, r * 0.52, r * 0.72),
                         (wx + float(rng.uniform(-0.45, 0.45)), r * 0.42, wz + float(rng.uniform(-0.45, 0.45))), segs=8, rings=5)

    # 5) Cay chuoi que, Bui tre lang & Cay co thu co canh nhanh
    TR = B.new_group("Trees")
    # 36 cay chuoi ven duong
    for i in range(36):
        d = float(-15.0 + i * (415.0 / 36.0) + rng.uniform(-3.5, 3.5))
        side = float(rng.choice([-1.0, 1.0]))
        if side > 0 and 144.0 <= d <= 156.0:
            side = -1.0
        off = float(rng.uniform(3.2, 7.2))
        wx = road_cx(d) + side * off
        if in_house_estate_zone(d, wx):
            continue
        _add_banana_tree(TR, wx, -d, float(rng.uniform(0.85, 1.22)), rng)

    # 18 bui tre lang
    for i in range(18):
        d = float(-5.0 + i * (405.0 / 18.0) + rng.uniform(-5.0, 5.0))
        side = float(rng.choice([-1.0, 1.0]))
        if side > 0 and 143.0 <= d <= 157.0:
            side = -1.0
        off = float(rng.uniform(5.2, 11.5))
        wx = road_cx(d) + side * off
        if in_house_estate_zone(d, wx):
            continue
        _add_bamboo_clump(TR, wx, -d, rng)

    # 44 cay than go co canh nhanh & tan la da tang
    for i in range(44):
        d = float(D0 + i * (D1 - D0) / 44.0 + rng.uniform(-4.0, 4.0))
        side = float(rng.choice([-1.0, 1.0]))
        if side > 0 and 144.0 <= d <= 156.0:
            side = -1.0
        off = float(rng.uniform(4.8, 16.5))
        wx = road_cx(d) + side * off
        if in_house_estate_zone(d, wx):
            continue
        wz = -d
        ht = float(rng.uniform(2.8, 4.8))
        TR.limb("tree_bark", (wx, 0.0, wz), (wx + float(rng.uniform(-0.2, 0.2)), ht * 0.72, wz), 0.21, 0.13, segs=8, tile=0.9)
        for k in range(3):
            ba = k * (2.0 * math.pi / 3.0) + float(rng.uniform(-0.4, 0.4))
            bx = wx + math.cos(ba) * float(rng.uniform(0.8, 1.35))
            bz = wz + math.sin(ba) * float(rng.uniform(0.8, 1.35))
            by = ht + float(rng.uniform(-0.2, 0.75))
            TR.limb("tree_bark", (wx, ht * 0.62, wz), (bx, by, bz), 0.10, 0.05, segs=6, tile=0.7)
            rl = float(rng.uniform(1.15, 1.85))
            ml = str(rng.choice(["leaf_a", "leaf_b", "leaf_dark"]))
            TR.ellipsoid(ml, (rl * 1.15, rl * 0.78, rl * 1.15), (bx, by + 0.25, bz), segs=9, rings=6)

    # 6) Cot dien be tong, xa su & day dien vong tu nhien
    PL = B.new_group("Poles")
    pole_pts = []
    for i in range(12):
        d = -14.0 + i * 38.0
        wx = road_cx(d) + 4.4
        # Tranh dat cot dien chan ngay loi re duong mon tai d ~ 343.6 (dich nhe ve 328 va 366)
        if 334.0 <= d <= 354.0:
            d = 358.0
            wx = road_cx(d) + 4.4
        wz = -d
        PL.cyl("rd_pole", 0.13, 0.09, 7.2, (wx, 3.6, wz), segs=8, tile=1.5)
        PL.box("rd_pole", (1.65, 0.09, 0.09), (wx, 6.72, wz))
        PL.box("rd_pole", (1.15, 0.08, 0.08), (wx, 6.30, wz))
        for sx in (-0.72, -0.28, 0.28, 0.72):
            PL.cyl("rd_mile_white", 0.042, 0.048, 0.13, (wx + sx, 6.83, wz), segs=6)
        pole_pts.append((wx, wz))

    for i in range(len(pole_pts) - 1):
        x1, z1 = pole_pts[i]
        x2, z2 = pole_pts[i + 1]
        for sx in (-0.72, 0.72):
            # Chia 4 doan tao do vong (sag) tu nhien cho day dien
            segs_w = 4
            for s_i in range(segs_w):
                u0, u1 = s_i / segs_w, (s_i + 1) / segs_w
                sag0 = 0.42 * (4.0 * u0 * (1.0 - u0))
                sag1 = 0.42 * (4.0 * u1 * (1.0 - u1))
                p_a = (x1 + (x2 - x1) * u0 + sx, 6.88 - sag0, z1 + (z2 - z1) * u0)
                p_b = (x1 + (x2 - x1) * u1 + sx, 6.88 - sag1, z1 + (z2 - z1) * u1)
                PL.limb("rd_wire", p_a, p_b, 0.014, segs=5, caps=False)

    # 7) Cac ngoi nha dan doc duong que (co hien, mai ngoi/ton, hang rao, bep phu)
    HS = B.new_group("Houses")
    house_specs = [
        (28.0, -1, 17.5, True, 0),
        (58.0, 1, 19.0, False, 1),
        (92.0, -1, 21.0, True, 2),
        (124.0, 1, 23.0, False, 0),
        (178.0, -1, 18.5, False, 1),
        (208.0, 1, 20.5, True, 2),
        (242.0, -1, 19.5, False, 0),
        (276.0, 1, 22.0, False, 1),
        (306.0, -1, 17.5, True, 2),
        (340.0, -1, 21.0, False, 0),  # ben TRAI duong doi dien xa khu nha Hanh
        (384.0, 1, 22.0, False, 1),
    ]
    for hd, side, off, lit, st in house_specs:
        hx = road_cx(hd) + side * off
        hz = -hd
        # Xoay mat tien (+Z cuc bo cua ngoi nha) huong ve phia con duong
        road_ang = -math.atan(road_dx(hd))
        yaw = road_ang + (-math.pi * 0.5 if side > 0 else math.pi * 0.5)
        _add_rural_house(HS, hx, hz, yaw, st, lit, rng)

    B.add_marker("MARK_RideStart", (road_cx(-12.0), 0.0, 12.0))
    B.add_marker("MARK_RideEnd", (road_cx(345.0), 0.0, -345.0))
    B.add_marker("MARK_OldMan", (road_cx(150.0) + 2.9, 0.0, -150.0))
    B.export(os.path.join(MODELS_DIR, "road.glb"))


if __name__ == "__main__":
    ensure_road_textures()
    build_motorbike_glb()
    build_old_man_glb()
    build_road_glb()
    print("DONE road assets")
