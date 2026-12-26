#!/usr/bin/env python3
"""Sinh cac texture tileable + particle cho game (chay bang python3 thuong)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/loopoen/game-3d"
TEX = os.path.join(ROOT, "Assets", "Textures")
os.makedirs(TEX, exist_ok=True)


def pnoise(h, w, cy, cx, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((cy, cx))
    ys = np.linspace(0, cy, h, endpoint=False)
    xs = np.linspace(0, cx, w, endpoint=False)
    y0 = np.floor(ys).astype(int); ty = ys - y0; ty = ty * ty * (3 - 2 * ty); y1 = (y0 + 1) % cy; y0 %= cy
    x0 = np.floor(xs).astype(int); tx = xs - x0; tx = tx * tx * (3 - 2 * tx); x1 = (x0 + 1) % cx; x0 %= cx
    a = g[np.ix_(y0, x0)]; b = g[np.ix_(y0, x1)]; c = g[np.ix_(y1, x0)]; d = g[np.ix_(y1, x1)]
    TX = tx[None, :]; TY = ty[:, None]
    return a * (1 - TX) * (1 - TY) + b * TX * (1 - TY) + c * (1 - TX) * TY + d * TX * TY


def fbm(h, w, base_y, base_x, octs, seed, persist=0.5):
    out = np.zeros((h, w)); amp = 1.0; tot = 0.0
    for i in range(octs):
        out += amp * pnoise(h, w, max(1, base_y * 2 ** i), max(1, base_x * 2 ** i), seed + 17 * i)
        tot += amp; amp *= persist
    return out / tot


def grain(h, w, seed, amount=0.03):
    return np.random.default_rng(seed).normal(0, amount, (h, w)).astype(np.float32)


def norm01(a):
    return (a - a.min()) / max(1e-6, (a.max() - a.min()))


def save(arr, name, size=None):
    arr = np.clip(arr, 0, 1)
    img = Image.fromarray((arr * 255 + 0.5).astype(np.uint8))
    if size is not None and (img.width, img.height) != size:
        img = img.resize(size, Image.LANCZOS)
    img.save(os.path.join(TEX, name))
    print("tex", name, img.size)


def rgba_save(arr, name):
    arr = np.clip(arr, 0, 1)
    img = Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA")
    img.save(os.path.join(TEX, name))
    print("tex", name, img.size)


def blend(base, color, mask):
    c = np.array(color, dtype=np.float32)[None, None, :]
    return base * (1 - mask[..., None]) + c * mask[..., None]


def col(rgb, h, w):
    return np.ones((h, w, 3), dtype=np.float32) * np.array(rgb, dtype=np.float32)[None, None, :]


def concrete():
    h = w = 512
    n1 = fbm(h, w, 4, 4, 5, 1)
    n2 = fbm(h, w, 24, 24, 3, 2)
    base = 0.50 + 0.16 * (n1 - 0.5) + 0.07 * (n2 - 0.5) + grain(h, w, 3, 0.035)
    arr = np.dstack([base, base * 0.99, base * 0.95])
    # vet o vang / reu
    stain = np.clip((fbm(h, w, 5, 5, 4, 7) - 0.56) * 6, 0, 1)
    arr = blend(arr, (0.34, 0.36, 0.25), stain * 0.55)
    # cracks
    rng = np.random.default_rng(11)
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for _ in range(5):
        x = rng.uniform(0, w); y = rng.uniform(0, h)
        pts = [(x, y)]
        for _ in range(14):
            x += rng.uniform(-26, 26); y += rng.uniform(6, 34)
            pts.append((x, y))
        d.line(pts, fill=190, width=2)
    crack = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
    arr *= (1 - 0.55 * crack[..., None])
    save(arr, "tex_concrete.png")


def brick():
    h = w = 512
    rows, cols = 10, 5
    bh = h / rows; bw = w / cols
    rng = np.random.default_rng(5)
    arr = col((0.62, 0.6, 0.55), h, w)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    row = np.floor(yy / bh).astype(int)
    shift = (row % 2) * (bw * 0.5)
    cx = np.floor(((xx + shift) % w) / bw).astype(int)
    idx = row * 13 + cx * 7
    rv = rng.random(rows * 64)
    gv = rng.random(rows * 64)
    fx = (xx + shift) % bw; fy = yy % bh
    mortar = (fx < 5) | (fy < 5)
    tone = rv[np.clip(idx, 0, len(rv) - 1)]
    red = 0.46 + 0.16 * (tone - 0.5) + 0.06 * (gv[np.clip(idx, 0, len(gv) - 1)] - 0.5)
    arr[..., 0] = red; arr[..., 1] = red * 0.48 + 0.03; arr[..., 2] = red * 0.34
    arr[mortar] = np.array([0.58, 0.56, 0.5])
    n = fbm(h, w, 8, 8, 4, 21)
    arr *= (0.82 + 0.36 * n[..., None])
    stain = np.clip((fbm(h, w, 3, 3, 4, 33) - 0.55) * 5, 0, 1)
    arr = blend(arr, (0.2, 0.22, 0.16), stain * 0.45)
    arr += grain(h, w, 4, 0.03)[..., None]
    save(arr, "tex_brick.png")


def roof():
    h = w = 512
    rows, cols = 10, 8
    bh = h / rows; bw = w / cols
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fy = (yy % bh) / bh
    fx = ((xx + (np.floor(yy / bh) % 2) * bw * 0.5) % w) / bw
    rib = np.clip(np.sin(fx * np.pi), 0, 1) ** 0.6
    shade = 0.55 + 0.45 * rib
    shade *= 1 - 0.35 * np.clip((fy - 0.75) * 4, 0, 1)
    shade *= 0.92 + 0.16 * (fy < 0.5)
    rng = np.random.default_rng(8)
    tilevar = rng.random((rows, cols))
    tv = tilevar[np.floor(yy / bh).astype(int) % rows, np.floor(((xx + (np.floor(yy / bh) % 2) * bw * 0.5) % w) / bw).astype(int) % cols]
    base = np.dstack([0.6 * shade, 0.27 * shade, 0.19 * shade]) * (0.82 + 0.36 * tv[..., None])
    n = fbm(h, w, 6, 6, 4, 9)
    base *= (0.78 + 0.44 * n[..., None])
    moss = np.clip((fbm(h, w, 4, 4, 4, 15) - 0.6) * 5, 0, 1)
    base = blend(base, (0.24, 0.28, 0.17), moss * 0.5)
    base += grain(h, w, 6, 0.03)[..., None]
    save(base, "tex_roof.png")


def wood():
    h = w = 512
    planks = 4
    ph = h / planks
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    grain_n = fbm(h, w, 4, 96, 4, 31)
    grain_n2 = fbm(h, w, 48, 4, 2, 32)
    base = 0.42 + 0.3 * (grain_n - 0.5) + 0.1 * (grain_n2 - 0.5)
    arr = np.dstack([base * 1.0, base * 0.68, base * 0.42])
    rng = np.random.default_rng(3)
    pv = rng.random(planks) * 0.16 - 0.08
    pi = np.floor(yy / ph).astype(int) % planks
    arr *= (1 + pv[pi])[..., None]
    gap = ((yy % ph) < 4)
    arr[gap] *= 0.45
    arr += grain(h, w, 7, 0.03)[..., None]
    save(arr, "tex_wood.png")


def wall_room():
    h = w = 512
    n = fbm(h, w, 4, 4, 5, 41)
    base = 0.62 + 0.12 * (n - 0.5)
    arr = np.dstack([base * 0.96, base * 1.0, base * 0.9])
    # soc ke doc lap loang lo
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    stripe = 0.5 + 0.5 * np.sin(xx / w * np.pi * 2 * 16)
    arr *= (1 - 0.03 * stripe[..., None])
    water = np.clip((fbm(h, w, 2, 10, 4, 43) - 0.56) * 6, 0, 1) * (0.4 + 0.6 * fbm(h, w, 6, 6, 3, 44))
    arr = blend(arr, (0.5, 0.44, 0.32), water * 0.5)
    arr += grain(h, w, 8, 0.025)[..., None]
    save(arr, "tex_wall_room.png")


def floor_room():
    h = w = 512
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cs = 128
    ix = np.floor(xx / cs).astype(int); iy = np.floor(yy / cs).astype(int)
    rng = np.random.default_rng(4)
    tv = rng.random((4, 4))
    t = tv[iy % 4, ix % 4]
    fx = xx % cs; fy = yy % cs
    grout = (fx < 4) | (fy < 4)
    base = 0.7 + 0.14 * (t - 0.5)
    arr = np.dstack([base, base * 0.94, base * 0.84])
    arr[grout] = np.array([0.34, 0.32, 0.28])
    n = fbm(h, w, 10, 10, 4, 51)
    arr *= (0.8 + 0.4 * n[..., None])
    dirt = np.clip((fbm(h, w, 3, 3, 4, 52) - 0.5) * 4, 0, 1)
    arr = blend(arr, (0.34, 0.3, 0.24), dirt * 0.4)
    arr += grain(h, w, 9, 0.02)[..., None]
    save(arr, "tex_floor_room.png")


def hosp_floor():
    h = w = 512
    n = fbm(h, w, 3, 3, 5, 61)
    base = 0.5 + 0.14 * (n - 0.5)
    arr = np.dstack([base * 0.92, base * 1.0, base * 0.9])
    rng = np.random.default_rng(6)
    # terrazzo speckles
    for _ in range(2600):
        x = int(rng.integers(0, w)); y = int(rng.integers(0, h))
        r = int(rng.integers(0, 3))
        v = rng.choice([0.72, 0.66, 0.34, 0.3])
        c = np.array([v, v * 1.02, v * 0.92])
        arr[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1] = np.clip(arr[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1] * 0.4 + c * 0.6, 0, 1)
    arr *= (0.86 + 0.28 * fbm(h, w, 8, 8, 3, 63)[..., None])
    arr += grain(h, w, 10, 0.02)[..., None]
    save(arr, "tex_hosp_floor.png")


def hosp_wall():
    h = w = 512
    n = fbm(h, w, 3, 3, 5, 71)
    base = 0.80 + 0.08 * (n - 0.5)
    arr = np.dstack([base, base * 0.97, base * 0.88])
    streak = np.clip((fbm(h, w, 2, 14, 4, 73) - 0.58) * 6, 0, 1)
    arr = blend(arr, (0.58, 0.52, 0.4), streak * 0.35)
    arr += grain(h, w, 11, 0.02)[..., None]
    save(arr, "tex_hosp_wall.png")


def plaster():
    h = w = 512
    n = fbm(h, w, 4, 4, 5, 81)
    base = 0.74 + 0.12 * (n - 0.5)
    arr = np.dstack([base, base * 0.88, base * 0.64])
    streak = np.clip((fbm(h, w, 1, 40, 4, 83) - 0.55) * 5, 0, 1)
    arr = blend(arr, (0.36, 0.34, 0.28), streak * 0.55)
    patch = np.clip((fbm(h, w, 6, 6, 4, 85) - 0.6) * 5, 0, 1)
    arr = blend(arr, (0.55, 0.5, 0.42), patch * 0.6)
    moss = np.clip((fbm(h, w, 3, 3, 4, 87) - 0.63) * 6, 0, 1)
    arr = blend(arr, (0.3, 0.36, 0.22), moss * 0.45)
    arr += grain(h, w, 12, 0.03)[..., None]
    save(arr, "tex_plaster.png")


def rust():
    h = w = 256
    n = fbm(h, w, 4, 4, 5, 91)
    base = 0.32 + 0.2 * (n - 0.5)
    arr = np.dstack([base * 1.1, base * 0.72, base * 0.5])
    m = np.clip((fbm(h, w, 6, 6, 4, 93) - 0.52) * 4, 0, 1)
    arr = blend(arr, (0.6, 0.3, 0.12), m * 0.6)
    d = np.clip((fbm(h, w, 5, 5, 3, 95) - 0.55) * 5, 0, 1)
    arr = blend(arr, (0.16, 0.13, 0.12), d * 0.5)
    arr += grain(h, w, 13, 0.04)[..., None]
    save(arr, "tex_rust.png")


def grass_field():
    h = w = 512
    n = fbm(h, w, 3, 3, 5, 101)
    base = 0.24 + 0.2 * (n - 0.5)
    arr = np.dstack([base * 0.72, base * 1.0, base * 0.42])
    mud = np.clip((fbm(h, w, 5, 5, 4, 103) - 0.56) * 5, 0, 1)
    arr = blend(arr, (0.26, 0.22, 0.13), mud * 0.6)
    # hang lua: cac hang cham
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rowp = 0.5 + 0.5 * np.sin(yy / h * np.pi * 2 * 16)
    rng = np.random.default_rng(14)
    dots = (rng.random((h, w)) > 0.86).astype(np.float32)
    dots *= rowp ** 3 * 2.2
    arr = blend(arr, (0.42, 0.5, 0.2), np.clip(dots, 0, 1) * 0.5)
    arr += grain(h, w, 15, 0.03)[..., None]
    save(arr, "tex_grass_field.png")


def road():
    h = w = 512
    n = fbm(h, w, 4, 4, 5, 111)
    base = 0.47 + 0.14 * (n - 0.5) + grain(h, w, 16, 0.04)
    arr = np.dstack([base, base * 0.99, base * 0.94])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # mep duong ban (truc x la ngang mat duong), khe gian cach ngang (truc y)
    edge = np.clip((np.abs(xx / w - 0.5) - 0.36) * 9, 0, 1)
    arr = blend(arr, (0.3, 0.27, 0.2), edge * 0.65)
    joint = (yy < 5) | (yy > h - 4)
    arr[joint] *= 0.45
    wet = np.clip((fbm(h, w, 4, 4, 4, 113) - 0.55) * 5, 0, 1)
    arr *= (1 - 0.25 * wet[..., None])
    save(arr, "tex_road.png")


def floor_home():
    h = w = 512
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cs = 128
    ix = np.floor(xx / cs).astype(int); iy = np.floor(yy / cs).astype(int)
    fx = xx % cs; fy = yy % cs
    arr = col((0.58, 0.36, 0.25), h, w)
    alt = ((ix + iy) % 2 == 0)
    arr[alt] = np.array([0.66, 0.55, 0.42])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for ty in range(4):
        for tx in range(4):
            ox, oy = tx * cs, ty * cs
            c = (48, 92, 88, 255) if (tx + ty) % 2 == 0 else (118, 66, 48, 255)
            d.polygon([(ox + 64, oy + 22), (ox + 106, oy + 64), (ox + 64, oy + 106), (ox + 22, oy + 64)], outline=c, width=5)
            d.ellipse([ox + 44, oy + 44, ox + 84, oy + 84], outline=c, width=4)
            for (px, py) in [(ox + 14, oy + 14), (ox + 100, oy + 14), (ox + 14, oy + 100), (ox + 100, oy + 100)]:
                d.ellipse([px, py, px + 14, py + 14], fill=c)
    motif = np.asarray(im).astype(np.float32) / 255
    arr = arr * (1 - motif[..., 3:4] * 0.7) + motif[..., :3] * motif[..., 3:4] * 0.7
    grout = (fx < 4) | (fy < 4)
    arr[grout] = np.array([0.25, 0.22, 0.19])
    wear = fbm(h, w, 8, 8, 4, 121)
    arr *= (0.74 + 0.5 * wear[..., None])
    dirt = np.clip((fbm(h, w, 3, 3, 4, 123) - 0.5) * 4, 0, 1)
    arr = blend(arr, (0.28, 0.24, 0.18), dirt * 0.45)
    arr += grain(h, w, 17, 0.025)[..., None]
    save(arr, "tex_floor_home.png")


def particles():
    # mua: vet mua doc RGBA
    h, w = 128, 24
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = (w - 1) / 2
    a = np.exp(-((xx - cx) / 2.6) ** 2) * np.clip(np.sin(np.clip(yy / (h - 1), 0, 1) * np.pi), 0, 1) ** 0.7
    arr = np.dstack([np.ones((h, w)), np.ones((h, w)), np.ones((h, w)), a])
    rgba_save(arr, "tex_rain.png")
    # mem (fog / puffs)
    s = 128
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.sqrt((xx - 63.5) ** 2 + (yy - 63.5) ** 2) / 63.5
    a = np.clip(1 - r, 0, 1) ** 2.2
    rgba_save(np.dstack([np.ones((s, s)), np.ones((s, s)), np.ones((s, s)), a]), "tex_soft.png")
    # bui
    s = 32
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.sqrt((xx - 15.5) ** 2 + (yy - 15.5) ** 2) / 15.5
    a = np.clip(1 - r, 0, 1) ** 1.6
    rgba_save(np.dstack([np.ones((s, s)), np.ones((s, s)), np.ones((s, s)), a]), "tex_dust.png")


if __name__ == "__main__":
    concrete(); brick(); roof(); wood(); wall_room(); floor_room()
    hosp_floor(); hosp_wall(); plaster(); rust(); grass_field(); road(); floor_home(); particles()
    print("DONE textures")
