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

    ensure_scare_textures()


def ensure_scare_textures():
    """Texture cho ong gia (da nhan, quan vai, khan bit mat co vet) va co cay/la alpha."""
    S = 256
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)

    # --- tex_old_skin.png: da vai vang xam, dom dong tuoi gia, nep nhan ngang
    n1 = fbm(S, S, 5, 5, 4, 851)
    n2 = fbm(S, S, 26, 26, 3, 852)
    wr = 0.5 + 0.5 * np.sin(yy / S * 2 * np.pi * 16.0 + n1 * 7.0)
    wr2 = 0.5 + 0.5 * np.sin(xx / S * 2 * np.pi * 22.0 + n2 * 6.0 + yy * 0.08)
    base = np.dstack([0.47 + 0.05 * (n1 - 0.5), 0.41 + 0.05 * (n1 - 0.5), 0.35 + 0.04 * (n1 - 0.5)]).astype(np.float32)
    base *= ((0.84 + 0.16 * wr) * (0.90 + 0.10 * wr2 + 0.14 * (n2 - 0.5)))[..., None]
    spots = np.clip((fbm(S, S, 9, 9, 3, 853) - 0.63) * 7.0, 0.0, 1.0)
    base = base * (1.0 - 0.55 * spots[..., None]) + np.array([0.34, 0.26, 0.20])[None, None, :] * (0.55 * spots[..., None])
    veins = np.clip((fbm(S, S, 3, 30, 3, 854) - 0.66) * 8.0, 0.0, 1.0)
    base = base * (1.0 - 0.25 * veins[..., None]) + np.array([0.36, 0.33, 0.40])[None, None, :] * (0.25 * veins[..., None])
    Image.fromarray((np.clip(base, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, "tex_old_skin.png"))

    # --- tex_old_pants.png: vai tham cu, mieng va, vet dat set mau dam
    n3 = fbm(S, S, 7, 7, 4, 861)
    th = 0.5 + 0.5 * np.sin(xx * 1.7) * np.sin(yy * 1.5)
    b3 = 0.10 + 0.04 * (n3 - 0.5) + 0.010 * (th - 0.5)
    arr3 = np.dstack([b3 * 1.05, b3 * 1.0, b3 * 0.96])
    mud = np.clip((fbm(S, S, 4, 4, 4, 862) - 0.56) * 4.5, 0.0, 1.0)
    arr3 = arr3 * (1.0 - 0.6 * mud[..., None]) + np.array([0.20, 0.16, 0.11])[None, None, :] * (0.6 * mud[..., None])
    Image.fromarray((np.clip(arr3, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, "tex_old_pants.png"))

    # --- tex_blindfold.png: dai vai trang nga ban, nep gap, vet o vang + vet kho (do sam) truoc mat
    hb, wb = 128, 256
    yb, xb = np.mgrid[0:hb, 0:wb].astype(np.float32)
    nb = fbm(hb, wb, 5, 10, 4, 831)
    pleat = 0.5 + 0.5 * np.sin(yb / hb * math.pi * 6.0 + nb * 1.8)
    bb = 0.70 + 0.12 * (nb - 0.5) + 0.10 * (pleat - 0.5)
    arr_b = np.dstack([bb * 1.02, bb * 0.95, bb * 0.82])
    edge_d = np.clip(1.0 - np.minimum(yb, hb - 1 - yb) / 14.0, 0.0, 1.0)
    arr_b *= (1.0 - 0.34 * edge_d[..., None])
    grime = np.clip((fbm(hb, wb, 6, 6, 4, 863) - 0.5) * 3.2, 0.0, 1.0)
    arr_b = arr_b * (1.0 - 0.45 * grime[..., None]) + np.array([0.33, 0.27, 0.19])[None, None, :] * (0.45 * grime[..., None])
    # vet do sam kho (nhu mau kho) loang o vung truoc mat (giua chieu ngang)
    blood = np.exp(-(((xb - wb * 0.47) / (wb * 0.15)) ** 2 + ((yb - hb * 0.52) / (hb * 0.34)) ** 2))
    blood = np.clip(blood * (0.75 + 0.6 * fbm(hb, wb, 8, 14, 3, 864)) * 1.5, 0.0, 1.0)
    arr_b = arr_b * (1.0 - 0.8 * blood[..., None]) + np.array([0.24, 0.07, 0.05])[None, None, :] * (0.8 * blood[..., None])
    Image.fromarray((np.clip(arr_b, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, "tex_blindfold.png"))

    # --- co / la alpha (MASK)
    rng = np.random.default_rng(870)

    def tuft(name, palette, n_blades, h_lo, h_hi, sway, droop, seed_):
        r_ = np.random.default_rng(seed_)
        SS = 2 * S
        im = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
        d_ = ImageDraw.Draw(im)
        for i_ in range(n_blades):
            bx = float(r_.uniform(0.08, 0.92)) * SS
            h = float(r_.uniform(h_lo, h_hi)) * SS * 0.92
            sw = float(r_.uniform(-1.0, 1.0)) * sway * h
            dr_x = float(r_.uniform(0.3, 1.0)) * droop * h * float(r_.choice([-1.0, 1.0]))
            w0 = float(r_.uniform(3.6, 6.0))
            col = palette[int(r_.integers(0, len(palette)))]
            k_ = float(r_.uniform(0.72, 1.16))
            c = (int(min(1.0, col[0] * k_) * 255), int(min(1.0, col[1] * k_) * 255), int(min(1.0, col[2] * k_) * 255), 255)
            left, right = [], []
            for j in range(13):
                t = j / 12.0
                x = bx + sw * t + dr_x * (t ** 3.2)
                y = SS - h * (t - 0.10 * t ** 4)
                w = (w0 * (1.0 - t) ** 0.8 + 0.35) if t < 0.999 else 0.2
                left.append((x - w, y))
                right.append((x + w, y))
            d_.polygon(left + right[::-1], fill=c)
        im.resize((S, S), Image.LANCZOS).save(os.path.join(TEX_DIR, name))

    tuft("tex_grass_tuft.png", [(0.15, 0.25, 0.09), (0.20, 0.30, 0.11), (0.11, 0.20, 0.07), (0.26, 0.32, 0.12)],
         44, 0.30, 0.92, 0.34, 0.42, 871)
    tuft("tex_rice_tuft.png", [(0.20, 0.32, 0.11), (0.28, 0.38, 0.13), (0.37, 0.42, 0.16), (0.44, 0.42, 0.18), (0.24, 0.35, 0.10)],
         36, 0.45, 1.0, 0.20, 0.34, 872)

    # cum la (tileable): nhieu la hinh thon xep chong, trong alpha
    def leaf_cluster(name, palette, n_leaf, seed_, lmin=12, lmax=30):
        r_ = np.random.default_rng(seed_)
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d_ = ImageDraw.Draw(im)
        for i_ in range(n_leaf):
            cx = float(r_.uniform(0, S))
            cy = float(r_.uniform(0, S))
            ang = float(r_.uniform(0, 2 * math.pi))
            ln = float(r_.uniform(lmin, lmax))
            wd = ln * float(r_.uniform(0.32, 0.52))
            col = palette[int(r_.integers(0, len(palette)))]
            k_ = float(r_.uniform(0.55, 1.25))
            c = (int(min(1.0, col[0] * k_) * 255), int(min(1.0, col[1] * k_) * 255), int(min(1.0, col[2] * k_) * 255), 255)
            ca, sa = math.cos(ang), math.sin(ang)
            poly = []
            for j in range(11):
                t = j / 10.0
                w = wd * (math.sin(math.pi * (t ** 0.85)) ** 0.75)
                px = (t - 0.5) * ln
                poly.append((px * ca - w * sa, px * sa + w * ca))
            for j in range(10, -1, -1):
                t = j / 10.0
                w = wd * (math.sin(math.pi * (t ** 0.85)) ** 0.75)
                px = (t - 0.5) * ln
                poly.append((px * ca + w * sa, px * sa - w * ca))
            for ox in (-S, 0, S):
                for oy in (-S, 0, S):
                    d_.polygon([(cx + x_ + ox, cy + y_ + oy) for x_, y_ in poly], fill=c)
        im.save(os.path.join(TEX_DIR, name))

    leaf_cluster("tex_leaf_cluster.png", [(0.05, 0.10, 0.045), (0.08, 0.15, 0.06), (0.04, 0.08, 0.04), (0.11, 0.19, 0.07),
                                          (0.07, 0.13, 0.05), (0.13, 0.21, 0.08)], 420, 873, 10, 24)
    leaf_cluster("tex_leaf_cluster_light.png", [(0.09, 0.17, 0.07), (0.12, 0.22, 0.08), (0.07, 0.13, 0.06), (0.16, 0.25, 0.09),
                                                (0.10, 0.19, 0.07)], 320, 874, 9, 22)

    # la chuoi (RGBA, phu kin quad: cuong o v=0 -> ngon o v=1), gan giua + van doc + vet rach
    def banana_leaf(name, c_base, c_rib, c_blot, seed_, torn, blotch):
        r_ = np.random.default_rng(seed_)
        W, H = 160, 512
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        v = yy / (H - 1)
        u = (xx - (W * 0.5 + 4.0 * np.sin(v * 5.2))) / (W * 0.5)
        prof = np.clip(np.sin(np.pi * (0.045 + 0.955 * v) ** 0.62), 0.0, None) ** 0.38
        half = 0.93 * prof + 0.035 * np.sin(v * 23.0) * np.sin(v * 5.3)
        inside = (np.abs(u) < half) & (v > 0.01) & (v < 0.985)
        rib = (np.abs(u) < 0.045) & inside
        veins = 0.5 + 0.5 * np.sin(u * 46.0 + 0.9 * np.sin(v * 8.0))
        n = fbm(H, W, 8, 4, 4, seed_ + 1)
        n2 = fbm(H, W, 5, 3, 4, seed_ + 2)
        edge = np.abs(u) / np.maximum(half, 1e-3)
        shade = 0.80 + 0.20 * veins + 0.26 * (n - 0.5) - 0.20 * edge ** 2 - 0.10 * v
        col = np.array(c_base, dtype=np.float32)[None, None, :] * shade[..., None]
        col[rib] = np.array(c_rib, dtype=np.float32) * (0.85 + 0.3 * n[rib][:, None])
        bl = (n2 > (1.0 - blotch)).astype(np.float32)[..., None] * inside[..., None]
        col = col * (1.0 - bl * 0.75) + np.array(c_blot, dtype=np.float32)[None, None, :] * (bl * 0.75)
        alpha = inside.astype(np.float32)
        for _ in range(int(torn * 12)):
            ty = int(r_.uniform(0.06, 0.94) * H)
            side = float(r_.choice([-1.0, 1.0]))
            hh = int(r_.uniform(0.8, 2.0))
            dd = float(r_.uniform(0.18, 0.7))
            y0_, y1_ = max(0, ty - hh), min(H, ty + hh + 1)
            cut = (side * u[y0_:y1_]) > (half[y0_:y1_] * (1.0 - dd))
            alpha[y0_:y1_] = np.where(cut, 0.0, alpha[y0_:y1_])
        arr = np.dstack([np.clip(col, 0, 1), alpha])
        Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(TEX_DIR, name))

    banana_leaf("tex_banana_leaf.png", (0.17, 0.33, 0.11), (0.34, 0.46, 0.20), (0.36, 0.34, 0.14), 881, 0.35, 0.80)
    banana_leaf("tex_banana_leaf_old.png", (0.33, 0.33, 0.13), (0.48, 0.44, 0.22), (0.42, 0.26, 0.10), 882, 0.95, 0.62)


# =====================================================================
# 1. MOTORBIKE + DRIVER (Assets/Models/motorbike.glb)
#    Huong tien cua xe: -Z, +Y len tren, +X sang phai.
# =====================================================================
def build_motorbike_glb():
    B = GLBBuilder()
    B.add_mat("bk_maroon", _s2l(0.42, 0.08, 0.07), rough=0.28, metal=0.25)
    B.add_mat("bk_cream", _s2l(0.84, 0.81, 0.72), rough=0.36)
    B.add_mat("bk_black", _s2l(0.06, 0.06, 0.07), rough=0.55)
    B.add_mat("bk_rubber", _s2l(0.04, 0.04, 0.045), rough=0.88)
    B.add_mat("bk_chrome", _s2l(0.76, 0.78, 0.80), rough=0.18, metal=0.92)
    B.add_mat("bk_mirror", _s2l(0.75, 0.82, 0.88), rough=0.05, metal=0.96)
    B.add_mat("bk_seat", _s2l(0.09, 0.08, 0.075), rough=0.62)
    B.add_mat("bk_headlight", _s2l(1.0, 0.96, 0.84), rough=0.15, emit=(1.0, 0.92, 0.72))
    B.add_mat("bk_taillight", _s2l(0.92, 0.10, 0.08), rough=0.25, emit=(1.0, 0.12, 0.08))
    B.add_mat("bk_amber", _s2l(0.95, 0.52, 0.08), rough=0.28, emit=(0.45, 0.22, 0.02))
    B.add_mat("bk_speedo", _s2l(1.0, 1.0, 1.0), rough=0.22, tex_file="tex_speedo.png", emit=(0.75, 0.92, 0.78))
    B.add_mat("bk_plate", _s2l(0.86, 0.86, 0.82), rough=0.52)

    B.add_mat("dr_jacket", _s2l(1.0, 1.0, 1.0), rough=0.82, tex_file="tex_driver_jacket.png")
    B.add_mat("dr_collar", _s2l(0.20, 0.24, 0.18), rough=0.86)
    B.add_mat("dr_pants", _s2l(0.13, 0.15, 0.20), rough=0.88)
    B.add_mat("dr_skin", _s2l(0.66, 0.50, 0.38), rough=0.78)
    B.add_mat("dr_skin_dark", _s2l(0.48, 0.34, 0.24), rough=0.82)
    B.add_mat("dr_lip", _s2l(0.54, 0.30, 0.26), rough=0.72)
    B.add_mat("dr_eye_white", _s2l(0.92, 0.91, 0.88), rough=0.35)
    B.add_mat("dr_hair", _s2l(0.12, 0.11, 0.10), rough=0.88)
    B.add_mat("dr_helmet", _s2l(0.16, 0.24, 0.36), rough=0.28, metal=0.12)
    B.add_mat("dr_strap", _s2l(0.08, 0.08, 0.09), rough=0.75)
    B.add_mat("dr_shoe", _s2l(0.10, 0.08, 0.07), rough=0.76)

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
    BK.box("bk_maroon", (0.25, 0.11, 0.22), (0.0, 0.705, 0.75), rot=(-0.06, 0.0, 0.0))  # op duoi xe noi toi den hau
    BK.box("bk_cream", (0.325, 0.06, 0.58), (0.0, 0.60, 0.22))  # tem suon trang kem

    # Yen xe hai tang day dan om khit than xe + baga crôm + den hau + xi-nhan + bien so
    BK.box("bk_seat", (0.31, 0.13, 0.84), (0.0, 0.765, 0.28))
    BK.box("bk_seat", (0.30, 0.095, 0.44), (0.0, 0.805, 0.50))
    BK.ellipsoid("bk_seat", (0.150, 0.028, 0.23), (0.0, 0.830, 0.08), segs=16, rings=8)
    BK.ellipsoid("bk_seat", (0.146, 0.030, 0.22), (0.0, 0.852, 0.50), segs=16, rings=8)
    BK.torus("bk_chrome", 0.13, 0.013, (0.0, 0.82, 0.77), major_segs=14, minor_segs=8)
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

    # Dau, khuon mat chi tiet (mat, long may, mui, ria mep, moi, cam), toc gay, tai & Mu bao hiem 3/4
    DR.ellipsoid("dr_skin", (0.095, 0.114, 0.104), (0.0, 1.572, -0.112), segs=18, rings=12)
    DR.ellipsoid("dr_skin", (0.064, 0.044, 0.068), (0.0, 1.494, -0.126), segs=14, rings=8)  # ham & cam thon gon
    DR.ellipsoid("dr_hair", (0.098, 0.088, 0.096), (0.0, 1.574, -0.074), segs=14, rings=8)  # toc gay & hai ben
    for sx in (-1.0, 1.0):
        # Tai, mai toc & quai deo mu
        DR.ellipsoid("dr_skin", (0.018, 0.034, 0.024), (sx * 0.096, 1.565, -0.102), segs=8, rings=6)
        DR.box("dr_hair", (0.016, 0.042, 0.028), (sx * 0.090, 1.584, -0.122))
        DR.limb("dr_strap", (sx * 0.092, 1.560, -0.112), (sx * 0.038, 1.462, -0.145), 0.006, segs=6)
        # Mat (mi tren, long trang, con nguoi) & long may
        DR.ellipsoid("dr_skin_dark", (0.021, 0.009, 0.012), (sx * 0.035, 1.589, -0.200), segs=10, rings=6)
        DR.ellipsoid("dr_eye_white", (0.017, 0.010, 0.011), (sx * 0.035, 1.581, -0.202), segs=10, rings=6)
        DR.ellipsoid("bk_black", (0.009, 0.009, 0.008), (sx * 0.035, 1.581, -0.209), segs=10, rings=6)
        DR.box("dr_hair", (0.034, 0.0085, 0.012), (sx * 0.036, 1.604, -0.204), rot=(0.0, sx * -0.12, sx * -0.08))
        # Canh mui & ria mep bac trung nien
        DR.ellipsoid("dr_skin_dark", (0.007, 0.005, 0.007), (sx * 0.010, 1.545, -0.220), segs=8, rings=4)
        DR.ellipsoid("dr_hair", (0.022, 0.007, 0.010), (sx * 0.015, 1.531, -0.213), rot=(0.0, sx * -0.20, sx * -0.14), segs=10, rings=6)
    # Song mui, dau mui & moi
    DR.limb("dr_skin", (0.0, 1.588, -0.207), (0.0, 1.552, -0.224), 0.011, 0.014, segs=10)
    DR.ellipsoid("dr_skin", (0.015, 0.011, 0.013), (0.0, 1.550, -0.223), segs=10, rings=6)
    DR.ellipsoid("dr_lip", (0.022, 0.0065, 0.010), (0.0, 1.519, -0.208), segs=10, rings=6)
    DR.ellipsoid("dr_lip", (0.019, 0.0065, 0.009), (0.0, 1.512, -0.206), segs=10, rings=6)
    DR.box("dr_skin_dark", (0.034, 0.003, 0.006), (0.0, 1.515, -0.214))
    DR.box("dr_strap", (0.072, 0.012, 0.016), (0.0, 1.460, -0.148))  # khoa quai duoi cam
    # Mu bao hiem 3/4 om gon tren tran & sau gay (khong che long may & mat)
    DR.ellipsoid("dr_helmet", (0.116, 0.084, 0.120), (0.0, 1.662, -0.098), rot=(0.14, 0.0, 0.0), segs=18, rings=12)
    DR.ellipsoid("dr_helmet", (0.114, 0.096, 0.086), (0.0, 1.594, -0.056), segs=16, rings=10)
    DR.torus("bk_black", 0.114, 0.0085, (0.0, 1.638, -0.098), rot=(0.16, 0.0, 0.0), major_segs=18, minor_segs=6)
    DR.box("bk_black", (0.165, 0.013, 0.068), (0.0, 1.646, -0.222), rot=(0.18, 0.0, 0.0))  # luoi trai mu
    DR.box("bk_plate", (0.065, 0.024, 0.008), (0.0, 1.596, 0.032))  # tem phan quang sau mu

    B.add_marker("MARK_Seat", (-0.23, 1.68, 0.64))
    B.add_marker("MARK_Headlight", (0.0, 0.93, -0.66))
    B.export(os.path.join(MODELS_DIR, "motorbike.glb"))


# =====================================================================
# 2. BLINDFOLDED OLD MAN (Assets/Models/old_man.glb)
#    Mat huong -Z, +Y len tren, tay phai (+X) chong gay truc/go.
# =====================================================================
def _s2l(r, g, b):
    """Mau sRGB (0..1) -> linear cho baseColorFactor cua glTF."""
    def c(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(r), c(g), c(b))


def build_old_man_glb():
    """Ong gia bi mu dung ben duong: lung khom, gay guoc, ao ba ba nau rach, quan vai, chan tran,
    khan bit mat co vet do sam lo mot hoc mat den ngau, mieng he ho thieu rang, chom rau bac."""
    B = GLBBuilder()
    B.add_mat("om_skin", (1.0, 1.0, 1.0), rough=0.86, tex_file="tex_old_skin.png")
    B.add_mat("om_skin_dark", _s2l(0.30, 0.24, 0.19), rough=0.92)
    B.add_mat("om_socket", _s2l(0.025, 0.02, 0.018), rough=0.55)
    B.add_mat("om_mouth", _s2l(0.10, 0.035, 0.035), rough=0.55)
    B.add_mat("om_teeth", _s2l(0.60, 0.52, 0.33), rough=0.45)
    B.add_mat("om_shirt", (1.0, 1.0, 1.0), rough=0.93, tex_file="tex_old_cloth.png")
    B.add_mat("om_shirt_dark", _s2l(0.17, 0.13, 0.09), rough=0.95)
    B.add_mat("om_patch", _s2l(0.30, 0.27, 0.21), rough=0.96)
    B.add_mat("om_pants", (1.0, 1.0, 1.0), rough=0.95, tex_file="tex_old_pants.png")
    B.add_mat("om_blindfold", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_blindfold.png")
    B.add_mat("om_hair", _s2l(0.46, 0.45, 0.43), rough=0.9)
    B.add_mat("om_cane", (1.0, 1.0, 1.0), rough=0.66, tex_file="tex_dark_wood.png")
    B.add_mat("om_cane_node", _s2l(0.24, 0.16, 0.09), rough=0.75)

    BD = B.new_group("Body", origin=(0.0, 0.0, 0.0))
    rng = np.random.default_rng(77)

    # ---------------- chan tran + ong quan vai den
    for sx in (-1.0, 1.0):
        # ban chan gay, got chan, mu chan
        BD.ellipsoid("om_skin", (0.043, 0.030, 0.100), (sx * 0.108, 0.032, -0.030), segs=12, rings=7, tile=0.45)
        BD.ellipsoid("om_skin", (0.040, 0.044, 0.048), (sx * 0.108, 0.042, 0.042), segs=12, rings=7, tile=0.45)
        BD.limb("om_skin", (sx * 0.106, 0.072, 0.020), (sx * 0.106, 0.036, -0.068), 0.036, 0.030, segs=10, tile=0.35)
        # 5 ngon chan (ngon cai phia trong)
        for ti in range(5):
            tx = sx * (0.108 - 0.034 + ti * 0.0165)
            tz = -0.128 - (0.012 if ti == 0 else 0.004 * (4 - ti))
            r_t = 0.0125 - ti * 0.0013
            BD.ellipsoid("om_skin", (r_t, r_t * 0.9, r_t * 1.75), (tx, 0.016, tz), segs=8, rings=5, tile=0.25)
            BD.ellipsoid("om_skin_dark", (r_t * 0.7, r_t * 0.28, r_t * 0.8), (tx, 0.027, tz - 0.002), segs=6, rings=3)
        # mat ca, ong chan co xuong, bap chuoi
        BD.ellipsoid("om_skin", (0.014, 0.018, 0.016), (sx * 0.074, 0.085, 0.012), segs=8, rings=5)
        BD.ellipsoid("om_skin", (0.014, 0.018, 0.016), (sx * 0.142, 0.080, 0.012), segs=8, rings=5)
        BD.limb("om_skin", (sx * 0.106, 0.070, 0.012), (sx * 0.100, 0.32, 0.000), 0.034, 0.044, segs=10, tile=0.35)
        BD.limb("om_skin", (sx * 0.100, 0.32, 0.000), (sx * 0.098, 0.50, -0.020), 0.046, 0.056, segs=10, tile=0.35)
        BD.ellipsoid("om_skin", (0.040, 0.085, 0.046), (sx * 0.102, 0.36, 0.034), segs=10, rings=6, tile=0.35)
        BD.limb("om_skin", (sx * 0.106, 0.09, -0.020), (sx * 0.098, 0.47, -0.052), 0.013, 0.016, segs=6, tile=0.3)
        # quan vai den rong, ong xan toi tren mat ca, mep vai rach
        BD.limb("om_pants", (sx * 0.105, 0.89, 0.015), (sx * 0.104, 0.50, -0.012), 0.100, 0.092, segs=12, tile=0.55)
        BD.limb("om_pants", (sx * 0.104, 0.52, -0.012), (sx * 0.106, 0.235, 0.004), 0.090, 0.082, segs=12, tile=0.55)
        BD.ellipsoid("om_pants", (0.080, 0.085, 0.085), (sx * 0.100, 0.48, -0.030), segs=10, rings=6, tile=0.5)
        for k in range(6):
            a = 2 * math.pi * k / 6.0 + 0.4
            BD.box("om_pants", (0.042, 0.070, 0.024),
                   (sx * 0.106 + 0.062 * math.cos(a), 0.205 + float(rng.uniform(-0.02, 0.02)), 0.004 + 0.058 * math.sin(a)),
                   rot=(0.0, -a, float(rng.uniform(-0.25, 0.25))), tile=0.4)
        # mieng va tren ong quan
        BD.box("om_patch", (0.062, 0.076, 0.012), (sx * 0.106 + 0.004, 0.690, -0.091), rot=(-0.06, 0.0, float(rng.uniform(-0.2, 0.2))), tile=0.3)
        if sx > 0:
            BD.box("om_patch", (0.055, 0.070, 0.012), (0.086, 0.420, -0.083), rot=(0.04, 0.0, 0.15), tile=0.3)

    # ---------------- hong, ao ba ba (vat xoe phu mong, lung khom, vai rui)
    BD.ellipsoid("om_pants", (0.165, 0.115, 0.125), (0.0, 0.885, 0.015), segs=14, rings=8, tile=0.5)
    BD.cyl("om_shirt", 0.188, 0.158, 0.235, (0.0, 0.832, 0.012), segs=18, tile=0.55)        # vat ao ba ba xoe phu mong
    BD.limb("om_shirt", (0.0, 0.94, 0.012), (0.0, 1.17, -0.012), 0.158, 0.160, segs=16, tile=0.55)
    BD.limb("om_shirt", (0.0, 1.07, -0.008), (0.0, 1.36, 0.040), 0.150, 0.128, segs=16, tile=0.55)
    BD.ellipsoid("om_shirt", (0.112, 0.112, 0.100), (0.0, 1.355, 0.072), segs=12, rings=7, tile=0.5)
    BD.ellipsoid("om_shirt", (0.156, 0.080, 0.094), (0.0, 1.350, 0.010), segs=14, rings=8, tile=0.5)
    for sx in (-1.0, 1.0):
        BD.ellipsoid("om_shirt", (0.056, 0.054, 0.068), (sx * 0.152, 1.345, 0.008), segs=12, rings=7, tile=0.45)
    # co ao ba ba + khuy ao truoc nguc
    BD.cyl("om_shirt_dark", 0.072, 0.060, 0.045, (0.0, 1.428, 0.004), rot=(-0.18, 0.0, 0.0), segs=14, tile=0.3)
    BD.box("om_shirt_dark", (0.013, 0.11, 0.008), (-0.026, 1.382, -0.112), rot=(0.38, 0.30, 0.0), tile=0.3)
    BD.box("om_shirt_dark", (0.013, 0.11, 0.008), (0.026, 1.382, -0.112), rot=(0.38, -0.30, 0.0), tile=0.3)
    front_pts = [(1.34, -0.108), (1.26, -0.152), (1.16, -0.164), (1.06, -0.160), (0.96, -0.152), (0.86, -0.140)]
    for i_ in range(len(front_pts) - 1):
        BD.limb("om_shirt_dark", (0.0, front_pts[i_][0], front_pts[i_][1] - 0.004),
                (0.0, front_pts[i_ + 1][0], front_pts[i_ + 1][1] - 0.004), 0.0045, segs=5, tile=0.3)
    for by, bz in front_pts[:5]:
        BD.ellipsoid("om_cane_node", (0.010, 0.010, 0.008), (0.0, by, bz - 0.006), segs=6, rings=4)

    # ---------------- tay phai (+X) chong gay; tay trai (-X) buong thong, ngon dai gay guoc
    BD.limb("om_shirt", (0.152, 1.345, 0.010), (0.242, 1.105, -0.045), 0.056, 0.050, segs=12, tile=0.45)
    BD.ellipsoid("om_shirt", (0.054, 0.054, 0.054), (0.242, 1.105, -0.045), segs=10, rings=6, tile=0.4)
    BD.limb("om_shirt", (0.242, 1.105, -0.045), (0.266, 0.955, -0.150), 0.050, 0.044, segs=12, tile=0.45)
    BD.cyl("om_shirt_dark", 0.046, 0.044, 0.014, (0.267, 0.948, -0.155), rot=(-0.95, 0.0, 0.0), segs=12)
    BD.ellipsoid("om_skin", (0.034, 0.040, 0.046), (0.270, 0.928, -0.168), segs=10, rings=7, tile=0.3)
    for fi in range(4):
        fx = 0.270 + (fi - 1.5) * 0.016
        BD.limb("om_skin", (fx, 0.925, -0.190), (fx - 0.004, 0.882, -0.216), 0.0085, 0.0065, segs=6, tile=0.2)
        BD.limb("om_skin", (fx - 0.004, 0.882, -0.216), (fx + 0.004, 0.905, -0.200), 0.0065, 0.0055, segs=6, tile=0.2)
    BD.limb("om_skin", (0.248, 0.935, -0.160), (0.238, 0.905, -0.186), 0.010, 0.008, segs=6, tile=0.2)

    BD.limb("om_shirt", (-0.152, 1.345, 0.010), (-0.226, 1.085, -0.025), 0.056, 0.050, segs=12, tile=0.45)
    BD.ellipsoid("om_shirt", (0.052, 0.052, 0.052), (-0.226, 1.085, -0.025), segs=10, rings=6, tile=0.4)
    BD.limb("om_shirt", (-0.226, 1.085, -0.025), (-0.214, 0.845, -0.080), 0.048, 0.042, segs=12, tile=0.45)
    BD.cyl("om_shirt_dark", 0.044, 0.042, 0.014, (-0.214, 0.838, -0.084), rot=(-0.12, 0.0, 0.0), segs=12)
    BD.ellipsoid("om_skin", (0.030, 0.052, 0.040), (-0.217, 0.790, -0.092), segs=10, rings=7, tile=0.3)
    for fi in range(4):
        fx = -0.214 + (fi - 1.5) * 0.014
        BD.limb("om_skin", (fx, 0.748, -0.100), (fx + 0.002, 0.706, -0.118), 0.0080, 0.0062, segs=6, tile=0.2)
        BD.limb("om_skin", (fx + 0.002, 0.706, -0.118), (fx + 0.006, 0.688, -0.108), 0.0062, 0.005, segs=6, tile=0.2)
    BD.limb("om_skin", (-0.192, 0.790, -0.100), (-0.182, 0.752, -0.120), 0.010, 0.008, segs=6, tile=0.2)

    # ---------------- gay truc go gia co dot + tay cam cong
    cane_pts = [(0.292, 0.0, -0.232), (0.284, 0.24, -0.222), (0.274, 0.48, -0.208), (0.268, 0.70, -0.196),
                (0.263, 0.93, -0.180), (0.258, 1.02, -0.170)]
    for i in range(len(cane_pts) - 1):
        BD.limb("om_cane", cane_pts[i], cane_pts[i + 1], 0.021, 0.0195, segs=10, tile=0.32)
        if i > 0:
            BD.torus("om_cane_node", 0.0205, 0.005, cane_pts[i], major_segs=12, minor_segs=6)
    BD.limb("om_cane", (0.258, 1.02, -0.170), (0.252, 1.062, -0.120), 0.020, 0.017, segs=10, tile=0.3)
    BD.ellipsoid("om_cane_node", (0.024, 0.024, 0.024), (0.250, 1.068, -0.112), segs=10, rings=6)

    # ---------------- co gay, gan noi, cuon hong
    BD.limb("om_skin", (0.0, 1.405, 0.005), (0.0, 1.475, -0.008), 0.046, 0.040, segs=12, tile=0.3)
    BD.limb("om_skin", (-0.030, 1.415, 0.010), (0.0, 1.470, -0.040), 0.010, 0.009, segs=6, tile=0.2)
    BD.limb("om_skin", (0.030, 1.415, 0.010), (0.0, 1.470, -0.040), 0.010, 0.009, segs=6, tile=0.2)
    BD.ellipsoid("om_skin", (0.014, 0.018, 0.012), (0.0, 1.445, -0.045), segs=8, rings=5)

    # ---------------- DAU ONG GIA (Node rieng 'Head' xoay quanh co)
    hpiv = (0.0, 1.44, -0.018)
    HD = B.new_group("Head", origin=hpiv)
    # so dong, mat dai hom, go ma, ma hom
    HD.ellipsoid("om_skin", (0.094, 0.104, 0.106), (0.0, 1.585, -0.030), segs=20, rings=12, tile=0.45)
    HD.ellipsoid("om_skin", (0.079, 0.116, 0.076), (0.0, 1.552, -0.062), segs=20, rings=12, tile=0.4)
    HD.ellipsoid("om_skin", (0.070, 0.020, 0.026), (0.0, 1.602, -0.112), segs=12, rings=6, tile=0.3)
    for sx in (-1.0, 1.0):
        HD.ellipsoid("om_skin", (0.031, 0.024, 0.030), (sx * 0.056, 1.566, -0.104), segs=10, rings=6, tile=0.3)
        HD.ellipsoid("om_skin_dark", (0.016, 0.042, 0.026), (sx * 0.050, 1.530, -0.110), segs=10, rings=6)
        # hoc mat den sau (truoc mat may, hai mat deu la ho den)
        HD.ellipsoid("om_socket", (0.023, 0.016, 0.012), (sx * 0.035, 1.578, -0.128), segs=10, rings=6)
        HD.ellipsoid("om_skin_dark", (0.026, 0.006, 0.012), (sx * 0.035, 1.589, -0.129), segs=8, rings=4)
    # mui & lo mui
    HD.limb("om_skin", (0.0, 1.598, -0.128), (0.0, 1.560, -0.162), 0.012, 0.016, segs=8, tile=0.25)
    HD.ellipsoid("om_skin", (0.019, 0.018, 0.024), (0.0, 1.548, -0.170), segs=10, rings=6, tile=0.3)
    for sx in (-1.0, 1.0):
        HD.ellipsoid("om_socket", (0.007, 0.005, 0.007), (sx * 0.011, 1.539, -0.166), segs=6, rings=4)
        HD.limb("om_skin_dark", (sx * 0.016, 1.552, -0.148), (sx * 0.032, 1.503, -0.124), 0.004, 0.003, segs=6)
    # mieng he ho thieu rang
    HD.ellipsoid("om_mouth", (0.027, 0.018, 0.014), (0.0, 1.506, -0.132), segs=10, rings=6)
    HD.ellipsoid("om_skin_dark", (0.031, 0.008, 0.012), (0.0, 1.520, -0.136), segs=10, rings=5)
    HD.ellipsoid("om_skin_dark", (0.027, 0.009, 0.012), (0.0, 1.491, -0.133), segs=10, rings=5)
    for tx_, ty_, th_, tr_ in [(-0.015, 1.512, 0.011, 0.10), (-0.004, 1.512, 0.013, -0.05), (0.016, 1.511, 0.008, 0.18)]:
        HD.box("om_teeth", (0.008, th_, 0.004), (tx_, ty_, -0.1435), rot=(0.0, 0.0, tr_))
    # cam, xuong ham, nep nhan
    HD.ellipsoid("om_skin", (0.026, 0.030, 0.026), (0.0, 1.466, -0.120), segs=10, rings=6, tile=0.3)
    for sx in (-1.0, 1.0):
        HD.limb("om_skin", (sx * 0.068, 1.540, -0.078), (sx * 0.020, 1.468, -0.116), 0.016, 0.013, segs=8, tile=0.3)
    for wi, wy_ in enumerate((1.628, 1.641, 1.654)):
        HD.limb("om_skin_dark", (-0.050, wy_ - 0.006, -0.100), (0.0, wy_, -0.127 + wi * 0.005), 0.0032, segs=5)
        HD.limb("om_skin_dark", (0.0, wy_, -0.127 + wi * 0.005), (0.050, wy_ - 0.006, -0.100), 0.0032, segs=5)
    # tai
    for sx in (-1.0, 1.0):
        HD.ellipsoid("om_skin", (0.010, 0.034, 0.022), (sx * 0.097, 1.568, -0.040), rot=(0.0, 0.0, sx * 0.15), segs=10, rings=6, tile=0.3)
        HD.ellipsoid("om_skin_dark", (0.006, 0.020, 0.012), (sx * 0.102, 1.566, -0.044), segs=8, rings=5)
    # toc bac thua: vai soi dai sau goc + soi mai toc
    for p0, p1, r0, r1 in [
        ((-0.070, 1.640, -0.020), (-0.094, 1.520, 0.000), 0.006, 0.004),
        ((0.072, 1.640, -0.018), (0.096, 1.530, 0.002), 0.006, 0.004),
        ((-0.030, 1.660, 0.030), (-0.048, 1.535, 0.066), 0.009, 0.006),
        ((0.030, 1.660, 0.032), (0.050, 1.525, 0.068), 0.009, 0.006),
        ((0.000, 1.665, 0.040), (0.008, 1.505, 0.074), 0.010, 0.006),
        ((-0.056, 1.610, 0.045), (-0.078, 1.520, 0.062), 0.008, 0.005),
        ((0.058, 1.605, 0.045), (0.082, 1.515, 0.064), 0.008, 0.005),
        ((-0.050, 1.660, -0.030), (-0.100, 1.560, -0.020), 0.0045, 0.0025),
        ((0.055, 1.660, -0.030), (0.103, 1.565, -0.018), 0.0045, 0.0025),
        ((-0.015, 1.676, -0.020), (-0.030, 1.630, -0.090), 0.004, 0.002),
        ((0.025, 1.672, -0.025), (0.055, 1.628, -0.090), 0.004, 0.002),
    ]:
        HD.limb("om_hair", p0, p1, r0, r1, segs=6, tile=0.2)
    # chom rau bac duoi cam + toc bac phu sau goc
    HD.ellipsoid("om_hair", (0.026, 0.040, 0.016), (0.0, 1.448, -0.124), segs=10, rings=6, tile=0.3)
    for bx_, bz_, by_, br_ in [(-0.012, -0.126, 1.408, 0.0050), (0.002, -0.130, 1.398, 0.0055), (0.014, -0.124, 1.414, 0.0042)]:
        HD.limb("om_hair", (bx_, 1.458, bz_ + 0.004), (bx_ * 0.8, by_, bz_ + 0.016), br_, 0.0022, segs=6, tile=0.2)
    HD.ellipsoid("om_hair", (0.092, 0.070, 0.070), (0.0, 1.598, 0.018), segs=14, rings=8, tile=0.35)
    # dai vai tho cu quan mat: 2 lop cheo (lech nhau, lo mot phan hoc mat), nut that + duoi dai sau gay
    HD.cyl("om_blindfold", 0.0995, 0.0975, 0.076, (0.0, 1.5990, -0.044), rot=(0.05, 0.0, -0.22), segs=24, tile=0.36, caps=False)
    HD.cyl("om_blindfold", 0.1030, 0.1010, 0.034, (0.0, 1.6130, -0.044), rot=(-0.05, 0.0, -0.32), segs=24, tile=0.36, caps=False)
    HD.ellipsoid("om_blindfold", (0.034, 0.028, 0.030), (0.0, 1.594, 0.064), segs=10, rings=6, tile=0.2)
    HD.box("om_blindfold", (0.030, 0.150, 0.010), (0.016, 1.515, 0.084), rot=(-0.14, 0.0, 0.22), tile=0.22)
    HD.box("om_blindfold", (0.026, 0.120, 0.010), (-0.020, 1.535, 0.086), rot=(-0.10, 0.0, -0.20), tile=0.22)

    B.add_marker("MARK_HeadPivot", hpiv)
    B.add_marker("MARK_HeadTop", (0.0, 1.75, -0.03))
    B.export(os.path.join(MODELS_DIR, "old_man.glb"))


# =====================================================================
# 3. COUNTRY ROAD ENVIRONMENT (Assets/Models/road.glb)
#    Toa do Godot Y-up: duong chay doc theo -Z (d = -40 .. 420 -> z = -d, x = 9*sin(d/65)).
# =====================================================================
def _leaf_ball(G, mat, center, radii, rng, core_scale=0.6, tile=0.62):
    """Tan la: vo elip texture cum la alpha (MASK) boc quanh loi la toi dac (khong xuyen thay)."""
    rot = (0.0, float(rng.uniform(0.0, 6.283)), 0.0)
    G.ellipsoid(mat, radii, center, rot=rot, segs=12, rings=8, tile=tile)
    if core_scale > 0.0:
        G.ellipsoid("leaf_dark", (radii[0] * core_scale, radii[1] * core_scale, radii[2] * core_scale), center, segs=8, rings=5)


def _add_banana_tree(G, px, pz, scale, rng):
    """Cay chuoi ven duong que: than gia co be la kho, 7-8 tau la chuoi rong (texture alpha) xoe cong bat den."""
    h_stem = 2.05 * scale
    G.cyl("banana_stem", 0.135 * scale, 0.092 * scale, h_stem, (px, h_stem * 0.5, pz), segs=10, tile=0.6)
    # be la kho xep quanh ngon than
    for k in range(3):
        a = k * 2.1 + float(rng.uniform(-0.3, 0.3))
        yb = h_stem * (0.86 + 0.06 * k)
        G.quad_world("banana_leaf_old",
                     (px - 0.07 * scale * math.cos(a), yb - 0.35 * scale, pz - 0.07 * scale * math.sin(a)),
                     (px + 0.07 * scale * math.cos(a), yb - 0.35 * scale, pz + 0.07 * scale * math.sin(a)),
                     (px + 0.16 * scale * math.cos(a), yb + 0.25 * scale, pz + 0.16 * scale * math.sin(a)),
                     (px - 0.16 * scale * math.cos(a), yb + 0.25 * scale, pz - 0.16 * scale * math.sin(a)))
    n_leaves = int(rng.integers(6, 9))
    base_az = float(rng.uniform(0, 2 * math.pi))
    for k in range(n_leaves):
        az = base_az + k * (2.0 * math.pi / n_leaves) + float(rng.uniform(-0.26, 0.26))
        ca, sa = math.cos(az), math.sin(az)
        nx_p, nz_p = -sa, ca
        L1, L2 = 0.80 * scale, 1.75 * scale
        w1, w2 = 0.085 * scale, 0.21 * scale
        y0 = h_stem - 0.06 * scale
        y1 = h_stem + float(rng.uniform(0.34, 0.66)) * scale
        y2 = h_stem - float(rng.uniform(0.22, 0.62)) * scale
        m_lf = "banana_leaf" if not (k % 5 == 0) else "banana_leaf_old"
        # Doan cuong xoe len
        G.quad_world(
            m_lf,
            (px - nx_p * w1, y0, pz - nz_p * w1),
            (px + nx_p * w1, y0, pz + nz_p * w1),
            (px + ca * L1 + nx_p * w2, y1, pz + sa * L1 + nz_p * w2),
            (px + ca * L1 - nx_p * w2, y1, pz + sa * L1 - nz_p * w2),
            (0.0, 1.0), (1.0, 1.0), (1.0, 0.42), (0.0, 0.42),
        )
        # Doan ngon la cong ru xuong tu nhien
        G.quad_world(
            m_lf,
            (px + ca * L1 - nx_p * w2, y1, pz + sa * L1 - nz_p * w2),
            (px + ca * L1 + nx_p * w2, y1, pz + sa * L1 + nz_p * w2),
            (px + ca * L2 + nx_p * w1 * 1.1, y2, pz + sa * L2 + nz_p * w1 * 1.1),
            (px + ca * L2 - nx_p * w1 * 1.1, y2, pz + sa * L2 - nz_p * w1 * 1.1),
            (0.0, 0.42), (1.0, 0.42), (1.0, 0.0), (0.0, 0.0),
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
        # Tan la tre tren ngon (cum la alpha + loi toi)
        for _ in range(3):
            lx = p2[0] + float(rng.uniform(-0.65, 0.65))
            ly = p2[1] + float(rng.uniform(-0.75, 0.30))
            lz = p2[2] + float(rng.uniform(-0.65, 0.65))
            rr_ = float(rng.uniform(0.62, 0.95))
            G.ellipsoid("leaf_bamboo", (rr_, rr_ * 0.55, rr_), (lx, ly, lz), rot=(0.0, float(rng.uniform(0, 6.28)), 0.0), segs=10, rings=6, tile=0.22)
            G.ellipsoid("leaf_dark", (rr_ * 0.5, rr_ * 0.3, rr_ * 0.5), (lx, ly, lz), segs=7, rings=4)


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
    L = _s2l
    B.add_mat("rd_road", (1.0, 1.0, 1.0), rough=0.46, tex_file="tex_road.png")
    B.add_mat("rd_shoulder", L(0.78, 0.70, 0.56), rough=0.96, tex_file="tex_dirt_path.png")
    B.add_mat("rd_ground", (0.50, 0.56, 0.48), rough=0.96, tex_file="tex_grass_field.png")
    B.add_mat("rd_ditch_water", L(0.055, 0.075, 0.085), rough=0.07, metal=0.25)
    B.add_mat("rd_bund", L(0.72, 0.66, 0.52), rough=0.95, tex_file="tex_dirt_path.png")
    B.add_mat("rd_stone", (1.0, 1.0, 1.0), rough=0.82, tex_file="tex_concrete.png")
    B.add_mat("rd_mile_white", L(0.86, 0.86, 0.83), rough=0.72)
    B.add_mat("rd_mile_red", L(0.68, 0.16, 0.14), rough=0.68)

    MASK = "MASK"
    B.add_mat("tuft_rice_a", (1.0, 1.0, 1.0), rough=0.86, tex_file="tex_rice_tuft.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.38)
    B.add_mat("tuft_rice_b", (0.86, 0.92, 0.80), rough=0.86, tex_file="tex_rice_tuft.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.38)
    B.add_mat("wild_grass", (1.0, 1.0, 1.0), rough=0.88, tex_file="tex_grass_tuft.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.36)
    B.add_mat("bush_dark", (0.80, 0.86, 0.80), rough=0.92, tex_file="tex_leaf_cluster.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.42)
    B.add_mat("bush_mid", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_leaf_cluster_light.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.42)
    B.add_mat("tree_bark", (1.0, 1.0, 1.0), rough=0.92, tex_file="tex_bark.png")
    B.add_mat("leaf_a", (0.88, 0.94, 0.84), rough=0.92, tex_file="tex_leaf_cluster.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.42)
    B.add_mat("leaf_b", (1.0, 1.0, 1.0), rough=0.92, tex_file="tex_leaf_cluster_light.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.42)
    B.add_mat("leaf_dark", L(0.045, 0.085, 0.050), rough=0.95)
    B.add_mat("banana_stem", L(0.34, 0.38, 0.22), rough=0.78)
    B.add_mat("banana_leaf", (1.0, 1.0, 1.0), rough=0.52, tex_file="tex_banana_leaf.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.4)
    B.add_mat("banana_leaf_old", (1.0, 1.0, 1.0), rough=0.74, tex_file="tex_banana_leaf_old.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.4)
    B.add_mat("bamboo_culm", L(0.38, 0.44, 0.24), rough=0.55)
    B.add_mat("leaf_bamboo", (0.92, 0.96, 0.86), rough=0.86, tex_file="tex_leaf_cluster_light.png", double_sided=True, alpha_mode=MASK, alpha_cutoff=0.42)
    B.add_mat("hill_dark", L(0.060, 0.080, 0.105), rough=1.0)

    B.add_mat("rd_pole", (1.0, 1.0, 1.0), rough=0.88, tex_file="tex_concrete.png")
    B.add_mat("rd_wire", L(0.05, 0.05, 0.055), rough=0.55)
    B.add_mat("h_plaster", (1.0, 1.0, 1.0), rough=0.90, tex_file="tex_plaster.png")
    B.add_mat("h_brick", (0.82, 0.82, 0.82), rough=0.90, tex_file="tex_brick.png")
    B.add_mat("h_roof_tile", (0.86, 0.86, 0.86), rough=0.84, tex_file="tex_roof.png", double_sided=True)
    B.add_mat("h_roof_tin", L(0.36, 0.39, 0.42), rough=0.48, metal=0.5, double_sided=True)
    B.add_mat("h_wood", (0.80, 0.80, 0.80), rough=0.72, tex_file="tex_dark_wood.png")
    B.add_mat("h_win_lit", L(1.0, 0.82, 0.55), rough=0.35, emit=(1.0, 0.56, 0.22))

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

    # Khom lua (the la alpha 3 la cheo) + co lau ven le duong
    for _ in range(1250):
        d = float(rng.uniform(D0, D1))
        side = float(rng.choice([-1.0, 1.0]))
        off = float(rng.uniform(4.0, 13.5) if rng.random() < 0.74 else rng.uniform(13.5, 28.0))
        wx = road_cx(d) + side * off
        if in_house_estate_zone(d, wx):
            continue
        wz = -d
        hs = float(rng.uniform(0.50, 0.86))
        wq = hs * float(rng.uniform(0.62, 0.80))
        mr = "tuft_rice_a" if rng.random() < 0.55 else "tuft_rice_b"
        a0 = float(rng.uniform(0, math.pi))
        for k in range(3):
            ar = a0 + k * (math.pi / 3.0) + float(rng.uniform(-0.2, 0.2))
            dx, dz = wq * math.cos(ar), wq * math.sin(ar)
            FL.quad_world(mr, (wx - dx, 0.0, wz - dz), (wx + dx, 0.0, wz + dz),
                          (wx + dx, hs, wz + dz), (wx - dx, hs, wz - dz))

    # Co lau & co dai moc sat hai mep le duong be tong (tao chieu sau can canh khi den xe quet qua)
    for d in np.arange(-25.0, 410.0, 1.05):
        for side in (-1.0, 1.0):
            if rng.random() < 0.22:
                continue
            # Chua thoang cho ong gia dung tai d=150 (+X) va loi re nha 3 gian
            if side > 0 and 146.5 <= d <= 153.5:
                continue
            off = float(rng.uniform(1.90, 2.95))
            wx = road_cx(float(d)) + side * off
            if in_house_estate_zone(float(d), wx):
                continue
            wz = -float(d + rng.uniform(-0.4, 0.4))
            hg = float(rng.uniform(0.36, 0.80))
            wq = hg * float(rng.uniform(0.75, 1.05))
            a0 = float(rng.uniform(0, math.pi))
            for k in range(2):
                ar = a0 + k * (math.pi / 2.0) + float(rng.uniform(-0.25, 0.25))
                dx, dz = wq * math.cos(ar), wq * math.sin(ar)
                FL.quad_world("wild_grass", (wx - dx, 0.0, wz - dz), (wx + dx, 0.0, wz + dz),
                              (wx + dx, hg, wz + dz), (wx - dx, hg, wz - dz))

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
        asp = float(rng.uniform(0.9, 1.45))
        _leaf_ball(BU, mb, (wx, r * 0.52, wz), (r * 1.05, r * 0.74, r * 1.05 * asp), rng, 0.58)
        if rng.random() < 0.7:
            _leaf_ball(BU, "bush_mid", (wx + float(rng.uniform(-0.55, 0.55)), r * 0.42, wz + float(rng.uniform(-0.55, 0.55))),
                       (r * 0.72, r * 0.55, r * 0.78), rng, 0.62)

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
        tx_ = wx + float(rng.uniform(-0.2, 0.2))
        TR.limb("tree_bark", (wx, 0.0, wz), (tx_, ht * 0.72, wz), 0.21, 0.13, segs=8, tile=0.9)
        TR.limb("tree_bark", (tx_, ht * 0.66, wz), (tx_ + float(rng.uniform(-0.15, 0.15)), ht * 0.98, wz), 0.13, 0.08, segs=7, tile=0.8)
        for k in range(3):
            ba = k * (2.0 * math.pi / 3.0) + float(rng.uniform(-0.4, 0.4))
            bx = wx + math.cos(ba) * float(rng.uniform(0.8, 1.35))
            bz = wz + math.sin(ba) * float(rng.uniform(0.8, 1.35))
            by = ht + float(rng.uniform(-0.2, 0.75))
            TR.limb("tree_bark", (wx, ht * 0.62, wz), (bx, by, bz), 0.10, 0.05, segs=6, tile=0.7)
            rl = float(rng.uniform(1.10, 1.75))
            ml = "leaf_a" if rng.random() < 0.5 else "leaf_b"
            _leaf_ball(TR, ml, (bx, by + 0.28, bz), (rl * 1.18, rl * 0.80, rl * 1.18), rng, 0.60, tile=0.26)
        rl = float(rng.uniform(1.05, 1.55))
        _leaf_ball(TR, str(rng.choice(["leaf_a", "leaf_b"])), (tx_, ht + float(rng.uniform(0.35, 0.7)), wz), (rl * 1.1, rl * 0.82, rl * 1.1), rng, 0.60, tile=0.26)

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
