#!/usr/bin/env python3
"""Texture cho ong gia (phien ban Blender tools/blender/build_oldman.py) dua theo anh tham chieu assets/oldman/ref/oldman_ref.png.
Kieu vai: ao ba ba kaki vang ban, quan tham quanh co mieng va, khan quang dau trang nga, da ram tan, gay tre vang.
"""
import os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from glb_kit import TEX_DIR, fbm


def _save(name, arr):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, name))
    print("TEX", name)


def make_all():
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u = xx / S
    v = yy / S

    # 1) om_skin.png - da nguoi gia ram nang, dom do, nep nhan, vet do
    n1 = fbm(S, S, 5, 5, 4, 9101)
    n2 = fbm(S, S, 24, 24, 3, 9102)
    wr = 0.5 + 0.5 * np.sin(yy / S * 2 * np.pi * 15.0 + n1 * 7.0)
    wr2 = 0.5 + 0.5 * np.sin(xx / S * 2 * np.pi * 21.0 + n2 * 6.0 + yy * 0.09)
    base = np.dstack([0.615 + 0.04 * (n1 - 0.5), 0.525 + 0.035 * (n1 - 0.5), 0.445 + 0.03 * (n1 - 0.5)]).astype(np.float32)
    base *= ((0.93 + 0.07 * wr) * (0.95 + 0.05 * wr2 + 0.12 * (n2 - 0.5)))[..., None]
    # vung do sam (mu tai, da chay nang) va vet do sam mau
    red = np.clip((fbm(S, S, 4, 4, 3, 9103) - 0.56) * 5.0, 0.0, 1.0)
    base = base * (1.0 - 0.055 * red[..., None]) + np.array([0.58, 0.44, 0.36])[None, None, :] * (0.055 * red[..., None])
    spots = np.clip((fbm(S, S, 10, 10, 3, 9104) - 0.64) * 8.0, 0.0, 1.0)
    base = base * (1.0 - 0.12 * spots[..., None]) + np.array([0.44, 0.35, 0.28])[None, None, :] * (0.12 * spots[..., None])
    pores = np.clip((fbm(S, S, 70, 70, 2, 9105) - 0.60) * 5.0, 0.0, 1.0)
    base *= (1.0 - 0.12 * pores)[..., None]
    _save("om_skin.png", base)

    # 2) om_jacket.png - ao ba ba vai kaki/linh vang ban: det ngang doc, vet o vang, vet ban dam, nham vai
    weave = 0.5 + 0.5 * np.sin(xx * 1.9) * np.sin(yy * 1.7)
    n3 = fbm(S, S, 4, 4, 5, 9111)
    n4 = fbm(S, S, 14, 14, 3, 9112)
    streak = fbm(S, S, 3, 26, 3, 9113)            # vet ban chay doc
    base = np.dstack([0.550 + 0.055 * (n3 - 0.5), 0.520 + 0.055 * (n3 - 0.5), 0.440 + 0.045 * (n3 - 0.5)]).astype(np.float32)
    base *= (0.93 + 0.10 * (weave - 0.5) + 0.16 * (n4 - 0.5))[..., None]
    stain = np.clip((fbm(S, S, 5, 5, 4, 9114) - 0.52) * 4.0, 0.0, 1.0)
    base = base * (1.0 - 0.30 * stain[..., None]) + np.array([0.42, 0.40, 0.31])[None, None, :] * (0.30 * stain[..., None])
    oil = np.clip((fbm(S, S, 8, 8, 3, 9115) - 0.66) * 7.0, 0.0, 1.0)
    base = base * (1.0 - 0.32 * oil[..., None]) + np.array([0.30, 0.27, 0.21])[None, None, :] * (0.32 * oil[..., None])
    base *= (0.90 + 0.16 * streak)[..., None]
    # vet gap nep vai (vung toi ngang)
    crease = np.clip((fbm(S, S, 22, 5, 3, 9116) - 0.60) * 6.0, 0.0, 1.0)
    base *= (1.0 - 0.20 * crease)[..., None]
    _save("om_jacket.png", base)

    # 3) om_pants.png - quan tham nau san, vai cheo, vet ban
    tw = 0.5 + 0.5 * np.sin((xx + yy) * 1.6) * 0.6 + 0.4 * (0.5 + 0.5 * np.sin((xx - yy) * 1.2))
    n5 = fbm(S, S, 5, 5, 4, 9121)
    n6 = fbm(S, S, 18, 18, 3, 9122)
    base = np.dstack([0.215 + 0.05 * (n5 - 0.5), 0.205 + 0.05 * (n5 - 0.5), 0.175 + 0.04 * (n5 - 0.5)]).astype(np.float32)
    base *= (0.92 + 0.12 * (tw - 0.5) + 0.22 * (n6 - 0.5))[..., None]
    dust = np.clip((fbm(S, S, 4, 4, 4, 9123) - 0.50) * 3.5, 0.0, 1.0)
    base = base * (1.0 - 0.45 * dust[..., None]) + np.array([0.33, 0.30, 0.24])[None, None, :] * (0.45 * dust[..., None])
    _save("om_pants.png", base)

    # 4) om_band.png - khan quang dau vai trang nga ban, nep quấn ngang, o vang, vet ban
    n7 = fbm(S, S, 5, 5, 4, 9131)
    n8 = fbm(S, S, 20, 20, 3, 9132)
    wrap = 0.5 + 0.5 * np.sin(v * 2 * np.pi * 5.0 + n7 * 3.0 + 0.6 * np.sin(u * 6.28 * 2.0))
    weave2 = 0.5 + 0.5 * np.sin(xx * 2.1) * np.sin(yy * 1.8)
    base = np.dstack([0.585 + 0.07 * (n7 - 0.5), 0.555 + 0.065 * (n7 - 0.5), 0.475 + 0.055 * (n7 - 0.5)]).astype(np.float32)
    base *= ((0.84 + 0.18 * wrap) * (0.95 + 0.08 * weave2) * (0.93 + 0.14 * (n8 - 0.5)))[..., None]
    dirt = np.clip((fbm(S, S, 6, 6, 4, 9133) - 0.48) * 3.2, 0.0, 1.0)
    base = base * (1.0 - 0.60 * dirt[..., None]) + np.array([0.37, 0.335, 0.265])[None, None, :] * (0.60 * dirt[..., None])
    _save("om_band.png", base)

    # 5) om_patch.png - mieng va vai xam vang, co duong chi vien va xo mep
    Sp = 256
    yp, xp = np.mgrid[0:Sp, 0:Sp].astype(np.float32)
    n9 = fbm(Sp, Sp, 5, 5, 4, 9141)
    n10 = fbm(Sp, Sp, 22, 22, 3, 9142)
    wv = 0.5 + 0.5 * np.sin(xp * 1.8) * np.sin(yp * 1.9)
    base = np.dstack([0.275 + 0.045 * (n9 - 0.5), 0.262 + 0.045 * (n9 - 0.5), 0.212 + 0.04 * (n9 - 0.5)]).astype(np.float32)
    base *= (0.92 + 0.10 * (wv - 0.5) + 0.2 * (n10 - 0.5))[..., None]
    edge = np.minimum(np.minimum(xp, Sp - 1 - xp), np.minimum(yp, Sp - 1 - yp))
    border = (edge > 9) & (edge < 13)
    stitch = border & ((np.floor((xp + yp) / 7.0) % 2) == 0)
    base[stitch] *= 0.62
    base[edge < 5] *= 0.78
    base = base * (1.0 - 0.25 * np.clip((fbm(Sp, Sp, 4, 4, 3, 9143) - 0.5) * 3.0, 0, 1)[..., None]) + \
        np.array([0.21, 0.20, 0.16])[None, None, :] * (0.25 * np.clip((fbm(Sp, Sp, 4, 4, 3, 9143) - 0.5) * 3.0, 0, 1)[..., None])
    _save("om_patch.png", base)

    # 6) om_cane.png - tre/go vang: van doc, dot ngang dam mau (dot tre duoc them ca o hinh hoc)
    hc, wc = 512, 128
    yc, xc = np.mgrid[0:hc, 0:wc].astype(np.float32)
    n11 = fbm(hc, wc, 3, 14, 4, 9151)
    n12 = fbm(hc, wc, 30, 6, 3, 9152)
    grain = 0.5 + 0.5 * np.sin(xc / wc * 2 * np.pi * 9.0 + n11 * 5.0)
    base = np.dstack([0.55 + 0.08 * (n11 - 0.5), 0.38 + 0.06 * (n11 - 0.5), 0.17 + 0.04 * (n11 - 0.5)]).astype(np.float32)
    base *= (0.84 + 0.22 * grain + 0.16 * (n12 - 0.5))[..., None]
    blot = np.clip((fbm(hc, wc, 5, 5, 3, 9153) - 0.58) * 5.0, 0.0, 1.0)
    base = base * (1.0 - 0.4 * blot[..., None]) + np.array([0.30, 0.21, 0.10])[None, None, :] * (0.4 * blot[..., None])
    _save("om_cane.png", base)

    # 7) om_hair.png - toc bac xo vai soi
    n13 = fbm(S, S, 40, 6, 4, 9161)
    n14 = fbm(S, S, 6, 6, 4, 9162)
    strand = np.clip((n13 - 0.35) * 1.9, 0.0, 1.0)
    base = np.dstack([0.47 + 0.12 * (strand - 0.5) + 0.10 * (n14 - 0.5), 0.462 + 0.12 * (strand - 0.5) + 0.10 * (n14 - 0.5), 0.438 + 0.12 * (strand - 0.5) + 0.10 * (n14 - 0.5)]).astype(np.float32)
    base *= (0.74 + 0.42 * strand)[..., None]
    _save("om_hair.png", base)


if __name__ == "__main__":
    make_all()
