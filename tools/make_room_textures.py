#!/usr/bin/env python3
"""Texture PBR cho Canh 1 (phong tro): albedo + normal map, tileable, 1024/512.
Chay: python3 tools/make_room_textures.py"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_textures as T

TEX = T.TEX


def normal_map(h, strength=12.0):
    """h: height 2D (hang = y xuong). Tra ve RGB normal map (OpenGL, +Y len)."""
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength
    ny = dy * strength
    l = np.sqrt(nx * nx + ny * ny + 1.0)
    return np.dstack([nx / l, ny / l, 1.0 / l]) * 0.5 + 0.5


def save_n(n, name):
    T.save(n, name)


def cracks_mask(h, w, seed, n=5, width=2, blur=0.7):
    rng = np.random.default_rng(seed)
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x = rng.uniform(0, w); y = rng.uniform(0, h)
        pts = [(x, y)]
        for _ in range(rng.integers(8, 20)):
            x += rng.uniform(-22, 22); y += rng.uniform(-22, 22)
            pts.append((x, y))
        d.line(pts, fill=int(rng.integers(120, 210)), width=width)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255.0


def room_wall():
    S = 1024
    n1 = T.fbm(S, S, 4, 4, 5, 201)
    n2 = T.fbm(S, S, 48, 48, 3, 202)
    stip = T.fbm(S, S, 160, 160, 2, 203)             # hat son rap (nhe)
    base = np.dstack([0.72 + 0.035 * (n1 - 0.5), 0.70 + 0.035 * (n1 - 0.5), 0.62 + 0.03 * (n1 - 0.5)])
    # o vang / do ban loang (nhe)
    damp = np.clip((T.fbm(S, S, 3, 3, 5, 204) - 0.54) * 3.6, 0, 1) * (0.55 + 0.45 * n2)
    base = T.blend(base, (0.55, 0.49, 0.37), damp * 0.4)
    # vet chay doc tuong (mo)
    streak = np.clip((T.fbm(S, S, 2, 40, 4, 205) - 0.58) * 5, 0, 1)
    base = T.blend(base, (0.52, 0.48, 0.39), streak * 0.3)
    # vet tay ban / xam
    base *= (0.95 + 0.10 * (n2 - 0.5) + 0.03 * (stip - 0.5))[..., None]
    base += T.grain(S, S, 206, 0.007)[..., None]
    # vet nut (mo)
    cr = cracks_mask(S, S, 207, 3, 1, 0.9)
    base *= (1 - 0.3 * cr[..., None])
    T.save(base, "room_wall.png")
    hgt = 0.16 * stip + 0.12 * n2 - 0.35 * cr + T.grain(S, S, 208, 0.012)
    T.save(normal_map(hgt, 7.0), "room_wall_n.png")


def room_wall_low():
    S = 1024
    n1 = T.fbm(S, S, 4, 4, 5, 211)
    n2 = T.fbm(S, S, 64, 64, 3, 212)
    stip = T.fbm(S, S, 128, 128, 2, 213)
    base = np.dstack([0.32 + 0.03 * (n1 - 0.5), 0.47 + 0.04 * (n1 - 0.5), 0.45 + 0.04 * (n1 - 0.5)])
    dirty = np.clip((T.fbm(S, S, 3, 3, 5, 214) - 0.5) * 3.0, 0, 1)
    base = T.blend(base, (0.24, 0.31, 0.29), dirty * 0.45)
    # vet cham xam / tray son (thua thot)
    scuff = np.clip((T.fbm(S, S, 3, 14, 4, 215) - 0.63) * 6, 0, 1)
    base = T.blend(base, (0.50, 0.54, 0.51), scuff * 0.35)
    base *= (0.96 + 0.08 * (n2 - 0.5) + 0.02 * (stip - 0.5))[..., None]
    base += T.grain(S, S, 216, 0.007)[..., None]
    T.save(base, "room_wall_low.png")
    hgt = 0.2 * stip + 0.15 * n2 - 0.3 * scuff + T.grain(S, S, 217, 0.01)
    T.save(normal_map(hgt, 6.0), "room_wall_low_n.png")


def room_floor():
    S = 1024
    cs = 256
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    ix = np.floor(xx / cs).astype(int); iy = np.floor(yy / cs).astype(int)
    fx = xx % cs; fy = yy % cs
    rng = np.random.default_rng(221)
    tv = rng.random((4, 4))
    t = tv[iy, ix]
    # men gach kem + dom
    n1 = T.fbm(S, S, 6, 6, 4, 222)
    speck = T.fbm(S, S, 256, 256, 1, 223)
    base = np.dstack([0.70 + 0.12 * (t - 0.5), 0.66 + 0.11 * (t - 0.5), 0.55 + 0.10 * (t - 0.5)])
    base *= (0.86 + 0.28 * (n1 - 0.5))[..., None]
    base *= (0.94 + 0.12 * (speck - 0.5))[..., None]
    # ron gach
    gw = 5.0
    grout = (fx < gw) | (fy < gw) | (fx > cs - gw) | (fy > cs - gw)
    edge_d = np.minimum(np.minimum(fx, cs - fx), np.minimum(fy, cs - fy))
    bev = np.clip(edge_d / 9.0, 0, 1)                      # 0 o ron -> 1 trong gach
    # gach giam do ban quanh ron
    base *= (0.72 + 0.28 * bev)[..., None]
    dirt = np.clip((T.fbm(S, S, 4, 4, 4, 224) - 0.48) * 3, 0, 1)
    base = T.blend(base, (0.36, 0.31, 0.23), dirt * 0.35 * (1 - 0.5 * bev))
    gc = np.array([0.20, 0.19, 0.17])
    base[grout] = gc * (0.8 + 0.4 * n1[grout, None])
    # mot vien gach nut nhe
    cr = cracks_mask(S, S, 225, 3, 1, 0.5)
    cr *= (1 - grout)
    base *= (1 - 0.45 * cr[..., None])
    base += T.grain(S, S, 226, 0.012)[..., None]
    T.save(np.clip(base, 0, 1), "room_floor.png")
    # height: gach phang hoi luon song, ron lom
    wave = 0.06 * T.fbm(S, S, 10, 10, 2, 227)
    hgt = bev * (0.55 + wave) - 0.9 * cr + 0.05 * (speck - 0.5)
    T.save(normal_map(hgt, 22.0), "room_floor_n.png")


def room_wood():
    S = 1024
    planks = 4
    pw = S // planks
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    # van doc (truc y)
    g1 = T.fbm(S, S, 6, 96, 4, 231)
    g2 = T.fbm(S, S, 3, 24, 3, 232)
    rings = 0.5 + 0.5 * np.sin((xx / pw * 6.0 + g2 * 10.0) * np.pi)
    base = 0.44 + 0.20 * (g1 - 0.5) + 0.09 * (g2 - 0.5) + 0.05 * (rings - 0.5)
    arr = np.dstack([base * 1.0, base * 0.77, base * 0.54])
    rng = np.random.default_rng(233)
    pv = rng.random(planks) * 0.18 - 0.09
    pi = np.floor(xx / pw).astype(int) % planks
    arr *= (1 + pv[pi])[..., None]
    gap = ((xx % pw) < 3)
    arr[gap] *= 0.4
    # vet xay xat ngang nhe
    sc = np.clip((T.fbm(S, S, 24, 2, 2, 234) - 0.62) * 8, 0, 1)
    arr = T.blend(arr, (0.62, 0.47, 0.3), sc * 0.25)
    arr += T.grain(S, S, 235, 0.02)[..., None]
    T.save(np.clip(arr, 0, 1), "room_wood.png")
    hgt = 0.5 * g1 + 0.2 * rings - 1.0 * gap + T.grain(S, S, 236, 0.03)
    T.save(normal_map(hgt, 11.0), "room_wood_n.png")


def room_door():
    S = 512
    n1 = T.fbm(S, S, 4, 4, 4, 241)
    g = T.fbm(S, S, 8, 80, 3, 242)
    brush = T.fbm(S, S, 64, 4, 2, 243)        # net co son doc
    base = 0.35 + 0.08 * (g - 0.5) + 0.05 * (brush - 0.5) + 0.04 * (n1 - 0.5)
    arr = np.dstack([base * 1.0, base * 0.78, base * 0.6])
    sc = np.clip((T.fbm(S, S, 2, 30, 3, 244) - 0.6) * 6, 0, 1)
    arr = T.blend(arr, (0.55, 0.43, 0.3), sc * 0.35)
    arr += T.grain(S, S, 245, 0.018)[..., None]
    T.save(np.clip(arr, 0, 1), "room_door.png")
    hgt = 0.5 * brush + 0.3 * g - 0.6 * sc + T.grain(S, S, 246, 0.02)
    T.save(normal_map(hgt, 10.0), "room_door_n.png")


def room_curtain():
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    weave = 0.5 + 0.25 * np.sin(xx * np.pi * 1.0) + 0.25 * np.sin(yy * np.pi * 1.0)
    n1 = T.fbm(S, S, 4, 4, 4, 251)
    slub = T.fbm(S, S, 40, 3, 2, 252)          # soi doc khong deu
    base = np.dstack([0.72 + 0.04 * (n1 - 0.5), 0.66 + 0.04 * (n1 - 0.5), 0.53 + 0.04 * (n1 - 0.5)])
    base *= (0.94 + 0.08 * (weave - 0.5) + 0.10 * (slub - 0.5))[..., None]
    # hoa van la mo (in chim, tuong phan thap)
    leaf = 0.5 + 0.5 * np.sin(xx / S * np.pi * 2 * 6 + np.sin(yy / S * np.pi * 2 * 3) * 1.6)
    base = T.blend(base, (0.61, 0.55, 0.44), np.clip(leaf - 0.72, 0, 1) * 0.6)
    base += T.grain(S, S, 253, 0.007)[..., None]
    T.save(np.clip(base, 0, 1), "room_curtain.png")
    hgt = 0.15 * weave + 0.25 * slub + T.grain(S, S, 254, 0.012)
    T.save(normal_map(hgt, 6.0), "room_curtain_n.png")


def room_blanket():
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    cells = 4
    u = (xx / S * cells) % 1.0
    v = (yy / S * cells) % 1.0
    puff = np.sin(u * np.pi) * np.sin(v * np.pi)
    stitch = 1 - np.clip(np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * 30, 0, 1)
    # ke ca-ro
    stripe = ((np.floor(xx / 64) % 2) == 0).astype(np.float32)
    stripe2 = ((np.floor(yy / 64) % 2) == 0).astype(np.float32)
    n = T.fbm(S, S, 6, 6, 4, 261)
    base = np.dstack([0.29 + 0.03 * (n - 0.5), 0.36 + 0.03 * (n - 0.5), 0.44 + 0.03 * (n - 0.5)])
    base = T.blend(base, (0.42, 0.50, 0.58), np.clip(stripe + stripe2, 0, 1) * 0.32 * (0.6 + 0.4 * puff))
    base = T.blend(base, (0.72, 0.74, 0.74), np.clip(stripe * stripe2, 0, 1) * 0.35)
    base *= (0.78 + 0.3 * puff)[..., None]
    base = T.blend(base, (0.16, 0.2, 0.26), stitch * 0.45)
    fabric = T.fbm(S, S, 128, 128, 1, 262)
    base *= (0.94 + 0.12 * (fabric - 0.5))[..., None]
    base += T.grain(S, S, 263, 0.015)[..., None]
    T.save(np.clip(base, 0, 1), "room_blanket.png")
    hgt = 1.0 * puff - 0.35 * stitch + 0.08 * (fabric - 0.5)
    T.save(normal_map(hgt, 10.0), "room_blanket_n.png")


def room_sheet():
    S = 512
    n1 = T.fbm(S, S, 5, 5, 4, 271)
    wr = T.fbm(S, S, 3, 8, 3, 272)
    wr2 = T.fbm(S, S, 14, 3, 2, 273)
    base = np.dstack([0.80 + 0.03 * (n1 - 0.5), 0.79 + 0.03 * (n1 - 0.5), 0.73 + 0.03 * (n1 - 0.5)])
    shade = 0.86 + 0.22 * (wr - 0.5) + 0.12 * (wr2 - 0.5)
    base *= shade[..., None]
    base += T.grain(S, S, 274, 0.012)[..., None]
    T.save(np.clip(base, 0, 1), "room_sheet.png")
    hgt = 1.0 * wr + 0.5 * wr2 + 0.3 * n1
    T.save(normal_map(hgt, 12.0), "room_sheet_n.png")


def room_ceiling():
    S = 512
    n1 = T.fbm(S, S, 3, 3, 5, 281)
    st = T.fbm(S, S, 80, 80, 2, 282)
    base = np.dstack([0.74 + 0.03 * (n1 - 0.5), 0.72 + 0.03 * (n1 - 0.5), 0.66 + 0.03 * (n1 - 0.5)])
    damp = np.clip((T.fbm(S, S, 2, 2, 4, 283) - 0.6) * 4, 0, 1)
    base = T.blend(base, (0.58, 0.52, 0.42), damp * 0.35)
    # vong loang nuoc
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    ring = np.exp(-((np.sqrt((xx - 370) ** 2 + (yy - 140) ** 2) - 78) / 7.0) ** 2) * 0.5
    base = T.blend(base, (0.56, 0.50, 0.40), np.clip(ring, 0, 1) * 0.25)
    cr = cracks_mask(S, S, 284, 2, 1, 0.8)
    base *= (1 - 0.3 * cr[..., None])
    base *= (0.96 + 0.08 * (st - 0.5))[..., None]
    base += T.grain(S, S, 285, 0.007)[..., None]
    T.save(np.clip(base, 0, 1), "room_ceiling.png")
    hgt = 0.18 * st + 0.12 * n1 - 0.35 * cr + T.grain(S, S, 286, 0.01)
    T.save(normal_map(hgt, 6.0), "room_ceiling_n.png")


def room_mat():
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    # chieu coi: soi ngang, nan doc
    strip = np.floor(yy / 10.0)
    slit = (yy % 10.0) < 1.6
    n1 = T.fbm(S, S, 4, 4, 4, 291)
    base = np.dstack([0.70 + 0.05 * (n1 - 0.5), 0.58 + 0.05 * (n1 - 0.5), 0.34 + 0.04 * (n1 - 0.5)])
    # doi mau nan chieu
    band = ((strip % 36) < 5)
    base[band] = np.array([0.46, 0.2, 0.15]) * (0.9 + 0.2 * (n1[band, None] - 0.5))
    band2 = ((strip % 36) >= 5) & ((strip % 36) < 7)
    base[band2] = np.array([0.2, 0.34, 0.3])
    # soi doc dan nan
    weft = 0.5 + 0.5 * np.sin(xx / 4.0 * np.pi)
    base *= (0.88 + 0.16 * weft)[..., None]
    base[slit] *= 0.45
    base += T.grain(S, S, 292, 0.02)[..., None]
    T.save(np.clip(base, 0, 1), "room_mat.png")
    hgt = 0.8 * (1 - slit.astype(np.float32)) + 0.25 * weft + 0.3 * n1
    T.save(normal_map(hgt, 10.0), "room_mat_n.png")


def room_glass():
    """Kinh cua so ban dem: lop alpha mo + giot nuoc + vet mua chay doc. RGBA."""
    S = 512
    rng = np.random.default_rng(301)
    alpha = np.full((S, S), 0.10, dtype=np.float32)
    col_rgb = np.ones((S, S, 3), dtype=np.float32) * np.array([0.55, 0.66, 0.8])
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    # vet mua chay doc
    for _ in range(70):
        x = rng.uniform(0, S); y = rng.uniform(0, S)
        ln = rng.uniform(40, 160)
        pts = [(x, y)]
        for k in range(6):
            x += rng.uniform(-5, 5); y += ln / 6
            pts.append((x, y))
        d.line(pts, fill=int(rng.integers(90, 190)), width=int(rng.integers(1, 3)))
    # giot nuoc dong
    for _ in range(130):
        x = rng.uniform(0, S); y = rng.uniform(0, S); r = rng.uniform(1.5, 4.5)
        d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=int(rng.integers(130, 230)))
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255.0
    alpha = np.clip(alpha + 0.5 * m, 0, 0.85)
    # mua mo hai ben (vien duoi, tren)
    arr = np.dstack([col_rgb, alpha])
    arr[..., :3] = np.clip(arr[..., :3] * (0.8 + 0.5 * m[..., None]), 0, 1)
    T.rgba_save(arr, "room_glass.png")


def room_stain():
    """Vet o vang / moc tuong (RGBA de dat sat tuong)."""
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.sqrt((xx - 256) ** 2 + (yy - 256) ** 2) / 256.0
    n = T.fbm(S, S, 4, 4, 5, 311)
    n2 = T.fbm(S, S, 20, 20, 3, 312)
    blot = np.clip((n - 0.42) * 4.0, 0, 1) * np.clip(1.15 - r * 1.15, 0, 1) ** 0.6
    a = np.clip(blot * (0.55 + 0.45 * n2), 0, 1)
    inner = np.clip((n - 0.55) * 6, 0, 1)
    col = np.dstack([0.46 - 0.10 * inner, 0.41 - 0.08 * inner, 0.30 - 0.06 * inner])
    col = col * (0.8 + 0.4 * n2[..., None])
    T.rgba_save(np.dstack([np.clip(col, 0, 1), np.clip(a * 0.55, 0, 1)]), "room_stain.png")


def room_laptop_screen():
    """Man hinh laptop: trang tai lieu sang dong + thanh taskbar. 512x320."""
    w, h = 512, 320
    arr = np.ones((h, w, 3), dtype=np.float32) * np.array([0.16, 0.2, 0.27])
    arr[:24, :] = np.array([0.09, 0.11, 0.15])
    # cua so tai lieu
    arr[40:290, 60:430] = np.array([0.80, 0.84, 0.88])
    arr[40:62, 60:430] = np.array([0.28, 0.4, 0.55])
    rng = np.random.default_rng(321)
    y = 76
    while y < 278:
        x = 76
        ln = int(rng.integers(80, 330))
        arr[y:y + 5, x:x + ln] = np.array([0.36, 0.38, 0.42]) * rng.uniform(0.8, 1.1)
        y += 13
    # sidebar
    arr[62:290, 60:130] = np.array([0.68, 0.72, 0.77])
    for k in range(12):
        arr[76 + k * 16:82 + k * 16, 70:120] = np.array([0.4, 0.44, 0.5])
    # taskbar
    arr[h - 26:, :] = np.array([0.07, 0.09, 0.13])
    for k in range(5):
        arr[h - 20:h - 6, 14 + k * 34: 40 + k * 34] = np.array([0.3, 0.42, 0.55])
    T.save(arr, "room_laptop_screen.png")


def room_alley_glow():
    """Anh sang cua so nha doi dien (hinh chu nhat phat sang) - dung cho quad phat sang."""
    S = 256
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    # then cua + rem
    bar = 0.5 + 0.5 * np.sin(xx / S * np.pi * 2 * 3)
    grad = 0.65 + 0.35 * (1 - yy / S)
    v = grad * (0.78 + 0.22 * bar)
    arr = np.dstack([v, v * 0.86, v * 0.66])
    T.save(arr, "room_window_glow.png")



# ---------------------------------------------------------------- do tren ban / ghe
def _font(name, size):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(os.path.join(T.ROOT, "Assets", "Fonts", name), size)
    except Exception:
        return ImageFont.load_default()


def room_laptop_screen():
    """Man hinh laptop: nen toi, cua so tai lieu sang, thanh taskbar. 512x320."""
    w, h = 512, 320
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (yy / h)
    bg = np.dstack([0.10 + 0.06 * (1 - t), 0.13 + 0.08 * (1 - t), 0.20 + 0.10 * (1 - t)])
    arr = bg.copy()
    # thanh tren
    arr[:20, :] = np.array([0.06, 0.08, 0.12])
    # cua so tai lieu (ben trai)
    x0, y0, x1, y1 = 34, 40, 360, 284
    arr[y0:y1, x0:x1] = np.array([0.84, 0.86, 0.88])
    arr[y0:y0 + 18, x0:x1] = np.array([0.24, 0.38, 0.56])
    arr[y0 + 18:y0 + 19, x0:x1] = np.array([0.18, 0.28, 0.42])
    # cot trai (muc luc)
    arr[y0 + 22:y1, x0:x1 - 250] = np.array([0.72, 0.75, 0.79])
    rng = np.random.default_rng(501)
    y = y0 + 30
    while y < y0 + 90:
        arr[y:y + 4, x0 + 8:x0 + 58] = np.array([0.42, 0.46, 0.52])
        y += 11
    # dong chu
    y = y0 + 30
    while y < y1 - 16:
        ln = int(rng.integers(60, 210))
        arr[y:y + 5, x0 + 84:x0 + 84 + ln] = np.array([0.34, 0.37, 0.42]) * rng.uniform(0.85, 1.1)
        y += 13
    # bang ben phai (anh xem truoc / khung chat)
    x2, y2 = 372, 56
    arr[y2:y2 + 150, x2:x2 + 112] = np.array([0.16, 0.2, 0.28])
    arr[y2 + 6:y2 + 70, x2 + 6:x2 + 106] = np.array([0.32, 0.42, 0.55])
    for k in range(5):
        arr[y2 + 82 + k * 13:y2 + 88 + k * 13, x2 + 8:x2 + 8 + int(rng.integers(40, 96))] = np.array([0.42, 0.48, 0.58])
    # taskbar
    arr[h - 26:, :] = np.array([0.06, 0.08, 0.12])
    cols = [(0.24, 0.48, 0.85), (0.85, 0.38, 0.18), (0.25, 0.65, 0.4), (0.85, 0.72, 0.2), (0.55, 0.4, 0.8)]
    for k, c in enumerate(cols):
        arr[h - 21:h - 5, 14 + k * 32:38 + k * 32] = np.array(c)
    arr[h - 21:h - 5, w - 70:w - 54] = np.array([0.5, 0.54, 0.6])
    arr[h - 21:h - 5, w - 44:w - 28] = np.array([0.5, 0.54, 0.6])
    T.save(np.clip(arr, 0, 1), "room_laptop_screen.png")


def room_phone_screen():
    """Man hinh khoa dien thoai 256x512: 23:32, Thứ Hai 26/12, thong bao Me."""
    w, h = 256, 512
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = yy / h
    arr = np.dstack([0.06 + 0.06 * (1 - t), 0.10 + 0.08 * (1 - t), 0.18 + 0.12 * (1 - t)])
    # anh nen: vung sang mem phia tren
    r = np.sqrt((xx - 128) ** 2 + (yy - 150) ** 2) / 200.0
    arr += (np.clip(1 - r, 0, 1) ** 2)[..., None] * np.array([0.06, 0.10, 0.18])
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    # o khoa
    d.rounded_rectangle([112, 46, 144, 76], radius=5, outline=(220, 226, 240, 230), width=3)
    d.rectangle([118, 34, 138, 50], outline=(220, 226, 240, 230), width=3)
    f_date = _font("Lato-Regular.ttf", 17)
    f_time = _font("Lato-Light.ttf", 86)
    f_small = _font("Lato-Bold.ttf", 15)
    f_msg = _font("Lato-Regular.ttf", 14)
    f_tiny = _font("Lato-Regular.ttf", 12)
    def ctext(y, text, font, fill):
        bb = d.textbbox((0, 0), text, font=font)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], y), text, font=font, fill=fill)
    ctext(84, "Thứ Hai, 26 tháng 12", f_date, (214, 222, 238, 235))
    ctext(104, "23:32", f_time, (240, 244, 252, 250))
    # the thong bao
    d.rounded_rectangle([20, 246, 236, 330], radius=14, fill=(22, 28, 44, 190), outline=(90, 110, 150, 160), width=1)
    d.ellipse([30, 258, 62, 290], fill=(190, 80, 70, 255))
    d.text((40, 264), "M", font=f_small, fill=(255, 255, 255, 255))
    d.text((72, 256), "Mẹ", font=f_small, fill=(236, 240, 248, 255))
    d.text((72, 274), "Ngủ chưa con?", font=f_msg, fill=(210, 218, 232, 250))
    d.text((72, 292), "Mai về sớm nhé.", font=f_msg, fill=(210, 218, 232, 250))
    d.text((214, 256), "23:31", font=f_tiny, fill=(150, 162, 184, 255))
    # thanh truot duoi
    ctext(466, "Trượt lên để mở khóa", f_tiny, (170, 180, 200, 230))
    d.rounded_rectangle([100, 496, 156, 500], radius=2, fill=(200, 208, 222, 220))
    # icon den pin
    d.rounded_rectangle([16, 14, 40, 28], radius=4, fill=(150, 160, 180, 200))
    im.convert("RGB").save(os.path.join(TEX, "room_phone_screen.png"))
    print("tex room_phone_screen.png", im.size)


def room_mug():
    """Men su men trắng: vien xanh, hoa do. Wrap quanh coc. 512x256, v=day->mieng (v=0 duoi)."""
    w, h = 512, 256
    arr = np.ones((h, w, 3), dtype=np.float32) * np.array([0.86, 0.85, 0.80])
    rng = np.random.default_rng(511)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = T.fbm(h, w, 6, 12, 3, 512)
    arr *= (0.94 + 0.12 * (n - 0.5))[..., None]
    # vien mieng mau xanh (hang tren cung cua texture = v cao -> o day v=0 la duoi, ta dat "top" o hang 0)
    arr[0:10, :] = np.array([0.12, 0.26, 0.55])
    arr[10:14, :] = np.array([0.75, 0.2, 0.16])
    arr[176:180, :] = np.array([0.12, 0.26, 0.55])
    # hoa do nho
    for cx in range(40, w, 96):
        cy = 120
        for a in range(5):
            ang = a * 2 * math.pi / 5
            px = cx + 13 * math.cos(ang); py = cy + 13 * math.sin(ang)
            arr[int(py) - 7:int(py) + 7, int(px) - 7:int(px) + 7] = np.array([0.72, 0.17, 0.14])
        arr[cy - 4:cy + 4, cx - 4:cx + 4] = np.array([0.9, 0.72, 0.2])
        arr[cy + 20:cy + 24, cx - 18:cx + 18] = np.array([0.2, 0.42, 0.3])
    # mep men tro (vai cho)
    for _ in range(14):
        px = int(rng.integers(20, w - 20)); py = int(rng.integers(150, 174))
        r_ = int(rng.integers(2, 5))
        arr[py - r_:py + r_, px - r_:px + r_] = np.array([0.36, 0.32, 0.28])
    T.save(np.clip(arr, 0, 1), "room_mug.png")


def room_bowl():
    """Bat su trang ve hoa van xanh; 512x128 (u vong quanh, v=0 day -> v=1 mieng o hang truoc)."""
    w, h = 512, 128
    arr = np.ones((h, w, 3), dtype=np.float32) * np.array([0.88, 0.87, 0.83])
    n = T.fbm(h, w, 6, 12, 3, 521)
    arr *= (0.95 + 0.1 * (n - 0.5))[..., None]
    arr[0:5, :] = np.array([0.16, 0.3, 0.56])
    arr[26:30, :] = np.array([0.16, 0.3, 0.56])
    arr[30:33, :] = np.array([0.62, 0.2, 0.16])
    # hoa van song
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wave = np.abs(((yy - 10) - 5 * np.sin(xx / 16.0)) % 16 - 8) < 1.6
    arr[wave & (yy > 5) & (yy < 25)] = np.array([0.2, 0.36, 0.62])
    dots = (((xx % 32) - 16) ** 2 + ((yy - 18) ** 2)) < 9
    arr[dots] = np.array([0.62, 0.2, 0.16])
    T.save(np.clip(arr, 0, 1), "room_bowl.png")


def room_water_label():
    """Nhan chai nuoc 512x128."""
    w, h = 512, 128
    arr = np.ones((h, w, 3), dtype=np.float32) * np.array([0.90, 0.92, 0.95])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # dai xanh uon song
    cool = (yy > 70 + 10 * np.sin(xx / 40.0))
    arr[cool] = np.array([0.10, 0.36, 0.72])
    arr[70:74, :] = np.array([0.10, 0.36, 0.72])
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f1 = _font("Lato-Bold.ttf", 30)
    f2 = _font("Lato-Regular.ttf", 15)
    d.text((40, 16), "NƯỚC TINH KHIẾT", font=f1, fill=(14, 60, 130))
    d.text((350, 26), "500 ml", font=f2, fill=(14, 60, 130))
    im.save(os.path.join(TEX, "room_water_label.png"))
    print("tex room_water_label.png", im.size)


def room_book_covers():
    """Bia sach (256x360): book_a xanh dam, book_b vang nau."""
    for nm, col, accent, title in [("room_book_a.png", (0.16, 0.30, 0.42), (0.86, 0.80, 0.62), "KỸ NĂNG SỐNG"), ("room_book_b.png", (0.62, 0.48, 0.28), (0.95, 0.9, 0.8), "TIẾNG ANH")]:
        w, h = 256, 360
        arr = np.ones((h, w, 3), dtype=np.float32) * np.array(col)
        n = T.fbm(h, w, 5, 4, 3, 531)
        arr *= (0.9 + 0.2 * (n - 0.5))[..., None]
        im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.rectangle([18, 18, w - 18, h - 18], outline=tuple(int(c * 255) for c in accent), width=3)
        d.rectangle([0, 0, 14, h], fill=tuple(int(c * 0.6 * 255) for c in col))
        f1 = _font("Lato-Bold.ttf", 26)
        f2 = _font("Lato-Regular.ttf", 14)
        bb = d.textbbox((0, 0), title, font=f1)
        d.text(((w - (bb[2] - bb[0])) / 2 + 6, 70), title, font=f1, fill=tuple(int(c * 255) for c in accent))
        for k in range(3):
            d.line([60, 120 + k * 12, w - 60, 120 + k * 12], fill=tuple(int(c * 255) for c in accent), width=2)
        d.text((78, 290), "NHÀ XUẤT BẢN", font=f2, fill=tuple(int(c * 255) for c in accent))
        im.save(os.path.join(TEX, nm))
        print("tex", nm, im.size)


def room_cloth():
    """Vai cho ao quan treo moc + khan mat + dep xop (albedo + normal)."""
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)

    # --- so mi trang soc ngan (plain weave, soc doc mo, nep nhan nhe)
    tx = np.sin(xx / S * 2 * np.pi * 96)
    ty = np.sin(yy / S * 2 * np.pi * 96)
    weave = 0.5 + 0.5 * tx * ty
    n1 = T.fbm(S, S, 4, 4, 4, 611)
    wr = T.fbm(S, S, 3, 6, 3, 612)
    base = np.dstack([0.83 + 0.03 * (n1 - 0.5), 0.82 + 0.03 * (n1 - 0.5), 0.77 + 0.03 * (n1 - 0.5)])
    stripe = np.clip((np.sin(xx / S * 2 * np.pi * 24) - 0.62) * 6, 0, 1)
    base = T.blend(base, (0.58, 0.67, 0.79), stripe * 0.6)
    base *= (0.93 + 0.09 * weave + 0.12 * (wr - 0.5))[..., None]
    base += T.grain(S, S, 613, 0.008)[..., None]
    T.save(np.clip(base, 0, 1), "room_cloth_shirt.png")
    hgt = 0.35 * weave + 1.0 * wr + 0.2 * n1 + T.grain(S, S, 614, 0.01)
    T.save(normal_map(hgt, 7.0), "room_cloth_shirt_n.png")

    # --- ao bo denim xanh (twill cheo, bac mau)
    tw = 0.5 + 0.5 * np.sin((xx + yy) / S * 2 * np.pi * 88)
    ns = T.fbm(S, S, 5, 5, 4, 621)
    fade = np.clip((T.fbm(S, S, 3, 3, 4, 622) - 0.5) * 2.6, 0, 1)
    base = np.dstack([0.20 + 0.04 * (ns - 0.5), 0.30 + 0.05 * (ns - 0.5), 0.45 + 0.06 * (ns - 0.5)])
    base *= (0.82 + 0.30 * tw + 0.16 * (ns - 0.5))[..., None]
    base = T.blend(base, (0.44, 0.56, 0.68), fade * 0.45)
    base += T.grain(S, S, 623, 0.015)[..., None]
    T.save(np.clip(base, 0, 1), "room_cloth_jacket.png")
    hgt = 0.45 * tw + 0.8 * ns + T.grain(S, S, 624, 0.015)
    T.save(normal_map(hgt, 9.0), "room_cloth_jacket_n.png")

    # --- khan mat terry do gach, soc kem o hai dau mui (v=0 va v=1 la hai mep)
    loop = T.fbm(S, S, 128, 128, 2, 631)
    n2 = T.fbm(S, S, 6, 6, 4, 632)
    base = np.dstack([0.60 + 0.05 * (n2 - 0.5), 0.31 + 0.04 * (n2 - 0.5), 0.26 + 0.03 * (n2 - 0.5)])
    base *= (0.78 + 0.44 * loop)[..., None]
    stripe = np.zeros((S, S), dtype=np.float32)
    for y0_, w_ in [(0.055, 0.010), (0.075, 0.004), (0.905, 0.004), (0.925, 0.010)]:
        stripe = np.maximum(stripe, (np.abs(yy / S - y0_) < w_).astype(np.float32))
    band = np.zeros((S, S), dtype=np.float32)
    for y0_, w_ in [(0.095, 0.007), (0.885, 0.007)]:
        band = np.maximum(band, (np.abs(yy / S - y0_) < w_).astype(np.float32))
    base = T.blend(base, (0.86, 0.78, 0.62), stripe * 0.85)
    base = T.blend(base, (0.30, 0.22, 0.20), band * 0.7)
    base += T.grain(S, S, 633, 0.02)[..., None]
    T.save(np.clip(base, 0, 1), "room_cloth_towel.png")
    hgt = 1.0 * loop + 0.5 * n2 + T.grain(S, S, 634, 0.02)
    T.save(normal_map(hgt, 12.0), "room_cloth_towel_n.png")

    # --- dep xop (foam) xanh ngoc: lo xop li ti + vet long ban chan
    S2 = 256
    yy2, xx2 = np.mgrid[0:S2, 0:S2].astype(np.float32)
    pore = T.fbm(S2, S2, 96, 96, 2, 641)
    n3 = T.fbm(S2, S2, 4, 4, 3, 642)
    base = np.dstack([0.19 + 0.04 * (n3 - 0.5), 0.49 + 0.05 * (n3 - 0.5), 0.53 + 0.05 * (n3 - 0.5)])
    base *= (0.86 + 0.28 * pore)[..., None]
    # u=0.25 la mat tren long ban chan -> toi hon o giua
    u = xx2 / S2
    d = np.minimum(np.abs(u - 0.25), 1.0 - np.abs(u - 0.25))
    foot = np.exp(-(d / 0.085) ** 2) * (0.55 + 0.45 * np.sin(np.clip(yy2 / S2, 0, 1) * np.pi))
    base = T.blend(base, (0.10, 0.30, 0.34), foot * 0.55)
    base += T.grain(S2, S2, 643, 0.015)[..., None]
    T.save(np.clip(base, 0, 1), "room_slipper.png")
    hgt = 0.8 * pore + 0.3 * n3 + T.grain(S2, S2, 644, 0.02)
    T.save(normal_map(hgt, 5.0), "room_slipper_n.png")

def room_plate():
    """Bien so phong men xanh trang 'P.102' gan ngoai cua (256x160)."""
    w, h = 256, 160
    arr = np.ones((h, w, 3), dtype=np.float32) * np.array([0.09, 0.22, 0.50])
    n = T.fbm(h, w, 3, 3, 3, 651)
    arr *= (0.88 + 0.22 * (n - 0.5))[..., None]
    # vien trang bo goc
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx0, cy0 = w / 2.0, h / 2.0
    bx = np.abs(xx - cx0) - (w / 2.0 - 14)
    by = np.abs(yy - cy0) - (h / 2.0 - 14)
    sd = np.sqrt(np.maximum(bx, 0) ** 2 + np.maximum(by, 0) ** 2) + np.minimum(np.maximum(bx, by), 0)
    frame = (sd > -9.0) & (sd < 0.0)
    arr[frame] = np.array([0.86, 0.87, 0.84])
    # ghi / gi mang o goc
    rust = np.clip((T.fbm(h, w, 6, 10, 3, 652) - 0.62) * 5, 0, 1)
    arr = T.blend(arr, (0.36, 0.22, 0.14), rust * 0.65)
    arr += T.grain(h, w, 653, 0.012)[..., None]
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f1 = _font("Lato-Bold.ttf", 74)
    txt = "P.102"
    bb = d.textbbox((0, 0), txt, font=f1)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1] - 2), txt, font=f1, fill=(236, 238, 232))
    for (sx_, sy_) in [(16, 16), (w - 16, 16), (16, h - 16), (w - 16, h - 16)]:
        d.ellipse([sx_ - 4, sy_ - 4, sx_ + 4, sy_ + 4], fill=(150, 150, 146))
    im.save(os.path.join(TEX, "room_plate.png"))
    print("tex room_plate.png", im.size)

if __name__ == "__main__":
    room_wall(); room_wall_low(); room_floor(); room_wood(); room_door()
    room_curtain(); room_blanket(); room_sheet(); room_ceiling(); room_mat()
    room_glass(); room_stain(); room_laptop_screen(); room_alley_glow()
    room_phone_screen(); room_mug(); room_bowl(); room_water_label(); room_book_covers()
    room_cloth(); room_plate()
    print("DONE room textures")
