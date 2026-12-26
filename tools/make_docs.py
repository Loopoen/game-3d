#!/usr/bin/env python3
"""Sinh cac texture giay to / anh / bien hieu / man hinh cho game."""
import os
import math
import random
import datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_textures import pnoise, fbm, TEX

FONTS = "/home/loopoen/game-3d/Assets/Fonts"
SANS = "Lato-Regular.ttf"
SANS_B = "Lato-Bold.ttf"
SANS_M = "Lato-Medium.ttf"
SANS_I = "Lato-Italic.ttf"
SANS_L = "Lato-Light.ttf"
SERIF = "Yrsa-Medium.ttf"
SERIF_B = "Yrsa-Bold.ttf"
HAND = "Yrsa-LightItalic.ttf"
TITLE = "Rasa-SemiBold.ttf"


def F(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), max(6, int(size)))


class Cv:
    def __init__(self, w, h, bg=(246, 242, 230), paper=True, seed=0, scale=2):
        self.w, self.h, self.k = w, h, scale
        W, H = w * scale, h * scale
        if paper:
            base = np.array(bg, dtype=np.float32) / 255.0
            n = fbm(H, W, 4, 4, 4, 100 + seed)
            fib = np.random.default_rng(seed).normal(0, 0.012, (H, W))
            arr = np.clip(base[None, None, :] * (0.94 + 0.1 * n[..., None]) + fib[..., None], 0, 1)
            self.im = Image.fromarray((arr * 255).astype(np.uint8))
        else:
            self.im = Image.new("RGB", (W, H), bg)
        self.d = ImageDraw.Draw(self.im)

    def text(self, xy, s, size, font=SANS, fill=(30, 30, 35), anchor="la", spacing=6, align="left", stroke=0, stroke_fill=None):
        f = F(font, size * self.k)
        self.d.multiline_text((xy[0] * self.k, xy[1] * self.k), s, font=f, fill=fill, anchor=anchor,
                              spacing=spacing * self.k, align=align, stroke_width=int(stroke * self.k), stroke_fill=stroke_fill)

    def rect(self, box, fill=None, outline=None, width=1, radius=0):
        b = [v * self.k for v in box]
        if radius > 0:
            self.d.rounded_rectangle(b, radius=radius * self.k, fill=fill, outline=outline, width=int(width * self.k))
        else:
            self.d.rectangle(b, fill=fill, outline=outline, width=int(width * self.k))

    def line(self, pts, fill=(30, 30, 30), width=2):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=fill, width=max(1, int(width * self.k)))

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse([v * self.k for v in box], fill=fill, outline=outline, width=int(width * self.k))

    def poly(self, pts, fill=None, outline=None):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=fill, outline=outline)

    def paste_layer(self, layer, x, y):
        self.im.paste(layer, (int(x * self.k), int(y * self.k)), layer)

    def stamp(self, xy, s, size, fill=(190, 35, 30), angle=0.0, font=SANS_B, alpha=235, outline=None):
        """Dong dau / chu xoay tren anh (toa do theo pixel goc, khong nhan k)."""
        k = self.k
        f = ImageFont.truetype(os.path.join(FONTS, font), int(size * k))
        tmp = Image.new("RGBA", (10, 10))
        bb = ImageDraw.Draw(tmp).multiline_textbbox((0, 0), s, font=f, align="center")
        w = int(bb[2] - bb[0] + 30 * k)
        h = int(bb[3] - bb[1] + 24 * k)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        if outline is not None:
            d.rounded_rectangle([4, 4, w - 5, h - 5], radius=8 * k, outline=fill + (alpha,), width=int(3 * k))
        d.multiline_text((w / 2, h / 2), s, font=f, fill=fill + (alpha,), anchor="mm", align="center")
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.im.paste(layer, (int(xy[0] * k - layer.width / 2), int(xy[1] * k - layer.height / 2)), layer)

    def finish(self, grain=0.018, blur=0.0, photo=False, vignette=0.0, sepia=0.0, contrast=1.0, brightness=1.0, warm=0.0):
        im = self.im.resize((self.w, self.h), Image.LANCZOS)
        if blur > 0:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        arr = np.asarray(im).astype(np.float32) / 255.0
        if contrast != 1.0:
            arr = (arr - 0.5) * contrast + 0.5
        if brightness != 1.0:
            arr = arr * brightness
        if sepia > 0:
            g = (arr[..., 0] * 0.3 + arr[..., 1] * 0.59 + arr[..., 2] * 0.11)[..., None]
            sep = np.concatenate([g * 1.07, g * 0.95, g * 0.8], axis=-1)
            arr = arr * (1 - sepia) + sep * sepia
        if warm > 0:
            arr = arr * np.array([1 + warm, 1 + warm * 0.4, 1 - warm * 0.6])[None, None, :]
        if vignette > 0:
            h, w = arr.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
            arr = arr * (1 - vignette * np.clip(r * 1.6, 0, 1) ** 2.2)[..., None]
        if grain > 0:
            rng = np.random.default_rng(7)
            arr = arr + rng.normal(0, grain, arr.shape[:2])[..., None]
        arr = np.clip(arr, 0, 1)
        return Image.fromarray((arr * 255 + 0.5).astype(np.uint8))


def save(im, name):
    p = os.path.join(TEX, name)
    im.save(p)
    print("doc", name, im.size)


# ---------------------------------------------------------------- hoa don
def doc_bill():
    c = Cv(512, 680, bg=(247, 245, 238), seed=1)
    c.text((256, 44), "HÓA ĐƠN TIỀN PHÒNG", 27, SANS_B, fill=(35, 35, 45), anchor="mm")
    c.text((256, 82), "KỲ THANH TOÁN: THÁNG 12/2026", 15, SANS_M, fill=(90, 90, 100), anchor="mm")
    c.line([(40, 104), (472, 104)], (60, 60, 70), 2)
    c.text((44, 122), "Khu trọ Hòa Bình  –  Phòng 4B", 19, SANS_B, fill=(35, 35, 45))
    c.text((44, 154), "Người thuê: Trần Thị Hạnh", 17, SANS, fill=(45, 45, 55))
    c.text((44, 180), "Địa chỉ: 17/4 Nguyễn Văn Cừ, Quận 5", 14.5, SANS, fill=(100, 100, 110))
    rows = [("Tiền phòng", "1.500.000 đ"), ("Tiền điện (65 kWh)", "180.000 đ"), ("Tiền nước", "60.000 đ"), ("Phí rác", "20.000 đ")]
    y = 238
    for name, val in rows:
        c.text((48, y), name, 17, SANS, fill=(40, 40, 50))
        c.text((464, y), val, 17, SANS_M, fill=(40, 40, 50), anchor="ra")
        c.line([(48, y + 27), (464, y + 27)], (185, 185, 185), 1)
        y += 38
    c.line([(48, y + 4), (464, y + 4)], (60, 60, 70), 2)
    c.text((48, y + 14), "Tổng cộng", 20, SANS_B, fill=(35, 35, 45))
    c.text((464, y + 14), "1.760.000 đ", 21, SANS_B, fill=(150, 30, 30), anchor="ra")
    c.text((48, y + 58), "Hạn thanh toán: trước ngày 30/12/2026", 15.5, SANS_I, fill=(80, 80, 90))
    c.stamp((350, 520), "QUÁ HẠN", 46, fill=(190, 35, 30), angle=12, outline=True)
    c.stamp((150, 606), "Chưa đóng thì cuối tuần dọn ra nhé.", 25, fill=(40, 52, 125), angle=-3, font=HAND, alpha=225)
    c.text((44, 648), "Chủ nhà: Cô Bảy", 13, SANS_I, fill=(120, 120, 125))
    save(c.finish(grain=0.015), "doc_bill.png")


def doc_notice():
    c = Cv(512, 680, bg=(244, 240, 228), seed=2)
    c.text((256, 62), "THÔNG BÁO", 36, SANS_B, fill=(150, 30, 30), anchor="mm")
    c.line([(120, 94), (392, 94)], (150, 30, 30), 2)
    body = ("Kính gửi: Khách thuê phòng 4B\n\n"
            "Do gia đình có việc riêng, chủ nhà đề nghị\n"
            "khách thuê bàn giao phòng trước ngày 31/12.\n\n"
            "Mọi đồ đạc cá nhân xin mang theo đầy đủ.\n"
            "Mọi chi phí phát sinh (nếu có)\n"
            "khách thuê tự chi trả.\n\n"
            "Trân trọng thông báo.")
    c.text((256, 130), body, 18.5, SANS, fill=(40, 40, 48), anchor="ma", spacing=11, align="center")
    c.text((470, 520), "Ngày 26 tháng 12 năm 2026", 15, SANS_I, fill=(70, 70, 80), anchor="ra")
    c.text((430, 548), "Chủ nhà", 16, SANS_B, fill=(50, 50, 60), anchor="ma")
    c.stamp((430, 612), "Cô Bảy", 34, fill=(40, 52, 125), angle=-6, font=HAND, alpha=230)
    c.stamp((330, 380), "THU HỒI PHÒNG", 34, fill=(190, 35, 30), angle=-14, outline=True)
    save(c.finish(grain=0.015), "doc_notice.png")


def doc_cash():
    c = Cv(640, 360, bg=(70, 60, 50), paper=False)
    notes = [(30, 70, (196, 150, 80), "200.000", (120, 70, 30)), (110, 52, (150, 110, 170), "100.000", (70, 40, 90)), (190, 40, (170, 90, 80), "50.000", (90, 35, 30))]
    for (x, y, colr, val, dark) in notes:
        c.rect((x, y, x + 380, y + 168), fill=colr, outline=dark, width=3, radius=8)
        c.rect((x + 12, y + 12, x + 368, y + 156), outline=dark, width=2, radius=4)
        c.text((x + 24, y + 26), "NGÂN HÀNG NHÀ NƯỚC VIỆT NAM", 12, SANS_B, fill=dark)
        c.text((x + 24, y + 62), val, 40, SANS_B, fill=dark)
        c.text((x + 26, y + 112), "VIỆT NAM", 20, SANS_B, fill=dark)
        c.ellipse((x + 280, y + 50, x + 350, y + 120), outline=dark, width=3)
        c.text((x + 317, y + 82), "VN", 15, SANS_B, fill=dark, anchor="mm")
        c.text((x + 30, y + 132), "Số tiền bằng chữ: ...", 10, SANS_I, fill=dark)
    save(c.finish(grain=0.02, vignette=0.3), "doc_cash.png")


def doc_id_card():
    c = Cv(512, 330, bg=(214, 228, 236), paper=False)
    # nen guilloche
    for i in range(0, 512, 14):
        c.line([(i, 0), (i + 60, 330)], (196, 214, 226), 1)
    for i in range(0, 700, 26):
        c.ellipse((i - 200, 40, i + 120, 320), outline=(206, 220, 232), width=1)
    c.rect((0, 0, 512, 330), outline=(120, 140, 160), width=3)
    c.text((256, 20), "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 13.5, SANS_B, fill=(35, 45, 70), anchor="mm")
    c.text((256, 40), "Độc lập – Tự do – Hạnh phúc", 12, SANS_M, fill=(35, 45, 70), anchor="mm")
    c.line([(60, 52), (452, 52)], (35, 45, 70), 1.5)
    c.text((256, 76), "CĂN CƯỚC CÔNG DÂN", 25, SANS_B, fill=(140, 30, 35), anchor="mm")
    # chan dung
    c.rect((30, 102, 150, 272), fill=(120, 150, 185), outline=(80, 100, 130), width=2)
    c.ellipse((62, 122, 118, 184), fill=(224, 190, 160))
    c.poly([(56, 140), (66, 116), (92, 108), (116, 120), (124, 148), (110, 134), (90, 126), (70, 130)], fill=(30, 24, 22))
    c.ellipse((76, 152, 84, 158), fill=(35, 30, 30))
    c.ellipse((98, 152, 106, 158), fill=(35, 30, 30))
    c.line([(86, 170), (96, 170)], (150, 80, 70), 1.5)
    c.poly([(40, 272), (58, 224), (84, 210), (104, 210), (128, 224), (142, 272)], fill=(236, 234, 228))
    c.poly([(86, 210), (96, 210), (104, 240), (86, 256), (78, 240)], fill=(190, 60, 60))
    # thong tin
    c.text((164, 100), "Họ và tên: TRẦN THỊ HẠNH", 15.5, SANS_B, fill=(30, 35, 50))
    c.text((164, 128), "Ngày sinh: 12/03/1998", 13.5, SANS, fill=(35, 40, 55))
    c.text((164, 150), "Giới tính: Nữ          Quốc tịch: Việt Nam", 12.5, SANS, fill=(35, 40, 55))
    c.text((164, 172), "Quê quán: Xã An Phú, Huyện Tân Thành", 12.5, SANS, fill=(35, 40, 55))
    c.text((164, 194), "Nơi thường trú: 17/4 Nguyễn Văn Cừ,", 12.5, SANS, fill=(35, 40, 55))
    c.text((164, 212), "Quận 5, TP. Hồ Chí Minh", 12.5, SANS, fill=(35, 40, 55))
    c.text((164, 242), "Có giá trị đến: 12/03/2038", 12.5, SANS_M, fill=(35, 40, 55))
    c.text((30, 288), "Số: 079198012345", 12.5, SANS_B, fill=(35, 40, 55))
    c.text((512 - 16, 316), "Bộ Công an cấp", 10, SANS_I, fill=(90, 100, 115), anchor="rd")
    save(c.finish(grain=0.012, blur=0.3), "doc_id_card.png")


def doc_deed_cover():
    c = Cv(512, 700, bg=(150, 30, 28), paper=True, seed=5)
    gold = (226, 190, 96)
    c.rect((16, 16, 496, 684), outline=gold, width=3)
    c.rect((26, 26, 486, 674), outline=gold, width=1.5)
    # quoc huy
    c.ellipse((216, 50, 296, 130), fill=(178, 38, 32), outline=gold, width=3)
    star = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = 30 if i % 2 == 0 else 12
        star.append((256 + r * math.cos(ang), 90 + r * math.sin(ang)))
    c.poly(star, fill=gold)
    c.text((256, 168), "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 17.5, SANS_B, fill=gold, anchor="mm")
    c.text((256, 194), "Độc lập – Tự do – Hạnh phúc", 14, SANS_M, fill=gold, anchor="mm")
    c.line([(170, 212), (342, 212)], gold, 1.5)
    c.text((256, 290), "GIẤY CHỨNG NHẬN", 42, SERIF_B, fill=gold, anchor="mm")
    c.text((256, 344), "QUYỀN SỬ DỤNG ĐẤT", 28, SERIF_B, fill=gold, anchor="mm")
    c.text((256, 384), "QUYỀN SỞ HỮU NHÀ Ở VÀ TÀI SẢN KHÁC", 14.5, SANS_M, fill=gold, anchor="mm")
    c.text((256, 404), "GẮN LIỀN VỚI ĐẤT", 14.5, SANS_M, fill=gold, anchor="mm")
    c.rect((130, 500, 382, 548), outline=gold, width=1.5)
    c.text((256, 524), "Số: AB 123456", 21, SANS_M, fill=gold, anchor="mm")
    c.text((256, 590), "Cấp ngày 15 tháng 08 năm 2003", 15, SANS_M, fill=gold, anchor="mm")
    c.text((256, 636), "ỦY BAN NHÂN DÂN HUYỆN TÂN THÀNH", 13.5, SANS_B, fill=gold, anchor="mm")
    save(c.finish(grain=0.03, vignette=0.45), "doc_deed_cover.png")


def doc_deed_page():
    c = Cv(512, 700, bg=(240, 232, 208), seed=6)
    ink = (45, 40, 40)
    c.text((256, 44), "GIẤY CHỨNG NHẬN", 24, SERIF_B, fill=(140, 30, 30), anchor="mm")
    c.text((256, 72), "Số phát hành: AB 123456", 13.5, SANS_M, fill=ink, anchor="mm")
    c.line([(60, 92), (452, 92)], ink, 1.5)
    rows = [("THỬA ĐẤT SỐ", "27"), ("TỜ BẢN ĐỒ SỐ", "04"), ("DIỆN TÍCH", "320 m²"),
            ("HÌNH THỨC SỬ DỤNG", "Sử dụng riêng"), ("MỤC ĐÍCH SỬ DỤNG", "Đất ở"),
            ("THỜI HẠN SỬ DỤNG", "Lâu dài"), ("NGUỒN GỐC SỬ DỤNG", "Đất của cha mẹ để lại")]
    y = 112
    for k, v in rows:
        c.text((52, y), k, 12.5, SANS_B, fill=(90, 80, 70))
        c.text((52, y + 18), v, 19, SANS_M, fill=ink)
        c.line([(52, y + 46), (460, y + 46)], (150, 140, 120), 1)
        y += 56
    c.text((52, y + 2), "NGƯỜI SỬ DỤNG ĐẤT", 12.5, SANS_B, fill=(90, 80, 70))
    c.text((52, y + 20), "Ông TRẦN VĂN PHÁT   –   Năm sinh: 1961", 18, SANS_M, fill=ink)
    c.text((52, y + 48), "Địa chỉ: Xã An Phú, Huyện Tân Thành", 15, SANS, fill=ink)
    c.text((52, y + 74), "Ngày vào sổ: 15/08/2003", 14, SANS, fill=ink)
    # con dau tron do
    c.ellipse((322, 556, 462, 696), outline=(190, 40, 34), width=4)
    c.ellipse((334, 568, 450, 684), outline=(190, 40, 34), width=2)
    c.text((392, 626), "ỦY BAN NHÂN DÂN\nHUYỆN TÂN THÀNH", 11, SANS_B, fill=(190, 40, 34), anchor="mm", align="center")
    c.stamp((392, 660), "ĐÃ CẤP", 13, fill=(190, 40, 34), angle=-8)
    c.stamp((90, 640), "Phát", 34, fill=(40, 50, 115), angle=-8, font=HAND, alpha=220)
    save(c.finish(grain=0.02, warm=0.04), "doc_deed_page.png")


def doc_sign_paper():
    c = Cv(512, 700, bg=(243, 236, 216), seed=7)
    ink = (42, 38, 38)
    c.text((256, 46), "GIẤY THỎA THUẬN SANG TÊN", 25, SANS_B, fill=ink, anchor="mm")
    c.text((256, 74), "(Bản dùng để ký nhận)", 13, SANS_I, fill=(100, 95, 90), anchor="mm")
    c.line([(50, 94), (462, 94)], ink, 1.5)
    c.text((50, 110), "Hôm nay, ngày 29 tháng 12 năm 2026, tại xã An Phú, huyện Tân Thành.", 13.5, SANS, fill=ink)
    blocks = [
        ("BÊN CHUYỂN NHƯỢNG (BÊN A):", "Ông TRẦN VĂN PHÁT"),
        ("BÊN NHẬN CHUYỂN NHƯỢNG (BÊN B):", "Bà TRẦN THỊ HẠNH"),
    ]
    y = 146
    for k, v in blocks:
        c.text((50, y), k, 12.5, SANS_B, fill=(85, 78, 72))
        c.text((50, y + 17), v, 17.5, SANS_M, fill=ink)
        y += 56
    para = ("Bên A đồng ý chuyển nhượng cho Bên B quyền sử dụng thửa đất số 27,\n"
            "tờ bản đồ số 04, diện tích 320 m², mục đích sử dụng: Đất ở,\n"
            "tại xã An Phú, huyện Tân Thành.\n\n"
            "Bên B đã nhận đủ giấy tờ và đồng ý ký tên dưới đây.")
    c.text((50, y + 4), para, 14, SANS, fill=ink, spacing=9)
    c.text((50, 520), "Bên chuyển nhượng", 13, SANS_I, fill=(90, 85, 80))
    c.text((50, 540), "(Đã điểm chỉ)", 12, SANS_I, fill=(90, 85, 80))
    c.text((462, 520), "Người nhận (ký, ghi rõ họ tên)", 13, SANS_I, fill=(90, 85, 80), anchor="ra")
    c.line([(292, 654), (474, 654)], (90, 85, 80), 1.5)
    c.text((383, 668), "(TRẦN THỊ HẠNH)", 12, SANS_M, fill=(90, 85, 80), anchor="mm")
    save(c.finish(grain=0.018, warm=0.03), "doc_sign_paper.png")


def doc_sign_ink():
    """Lop muc do chu ky (RGBA) de phu len doc_sign_paper. Vung chu ky: x 292..474, y 588..652."""
    W, H = 512, 700
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    red = (176, 22, 26, 235)
    # net chu H cach dieu
    d.line([(300, 640), (312, 566), (326, 636)], fill=red, width=7, joint="curve")
    d.line([(306, 606), (332, 598)], fill=red, width=6)
    # net luot but
    pts = []
    for i in range(0, 61):
        t = i / 60.0
        x = 320 + t * 150
        y = 620 - 20 * math.sin(t * math.pi * 2.6) - 8 * math.sin(t * math.pi * 7.5) * (1 - 0.5 * t) - 6 * t
        pts.append((x, y))
    d.line(pts, fill=red, width=6, joint="curve")
    # net gach chan
    pts2 = [(296 + t * 5 * 34, 648 + 5 * math.sin(t * 5 * math.pi * 1.25)) for t in [i / 40.0 for i in range(41)]]
    d.line(pts2[:len(pts2)], fill=(176, 22, 26, 215), width=4, joint="curve")
    # van tay
    cx, cy = 424, 608
    for k, rx in enumerate([26, 21, 16, 11, 6]):
        d.arc([cx - rx, cy - rx * 1.3, cx + rx, cy + rx * 1.3], start=200 + k * 10, end=520 - k * 20, fill=(176, 22, 26, 150), width=3)
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    arr = np.asarray(layer).astype(np.float32) / 255.0
    rng = np.random.default_rng(3)
    blot = (fbm(H, W, 40, 40, 2, 5) > 0.32).astype(np.float32)
    arr[..., 3] *= (0.55 + 0.45 * blot)
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(TEX, "doc_sign_ink.png"))
    print("doc doc_sign_ink.png")


def doc_calendar():
    c = Cv(512, 660, bg=(250, 248, 242), seed=8)
    c.rect((0, 0, 512, 120), fill=(168, 32, 30))
    c.ellipse((18, 14, 108, 104), fill=(230, 226, 214), outline=(120, 20, 20), width=3)
    c.text((63, 46), "12", 40, SANS_B, fill=(168, 32, 30), anchor="mm")
    c.text((36, 78), "THÁNG", 14, SANS_B, fill=(168, 32, 30), anchor="lm")
    c.text((330, 58), "THÁNG 12", 46, SANS_B, fill=(250, 246, 236), anchor="mm")
    c.text((470, 96), "2026", 20, SANS_M, fill=(250, 226, 190), anchor="rm")
    days = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
    x0, y0, cw, ch = 20, 140, 67.4, 68
    for i, dd in enumerate(days):
        col = (170, 40, 36) if i == 6 else (70, 70, 80)
        c.text((x0 + i * cw + cw / 2, y0 + 16), dd, 16, SANS_B, fill=col, anchor="mm")
    c.line([(20, y0 + 34), (492, y0 + 34)], (120, 120, 125), 1.5)
    first = datetime.date(2026, 12, 1).weekday()  # 0 = T2
    for day in range(1, 32):
        idx = first + day - 1
        col_i = idx % 7
        row = idx // 7
        cx = x0 + col_i * cw + cw / 2
        cy = y0 + 34 + row * ch + 26
        col = (170, 40, 36) if col_i == 6 else (50, 50, 60)
        c.text((cx, cy), str(day), 22, SANS_M, fill=col, anchor="mm")
        if day == 30:
            c.ellipse((cx - 25, cy - 24, cx + 25, cy + 24), outline=(190, 35, 30), width=3)
    c.stamp((433, y0 + 34 + 4 * ch + 62), "hạn đóng tiền", 20, fill=(40, 52, 125), angle=-7, font=HAND, alpha=230)
    c.text((256, 632), "UỐNG NƯỚC NHỚ NGUỒN", 14, SANS_I, fill=(120, 115, 110), anchor="mm")
    save(c.finish(grain=0.02), "doc_calendar.png")


def poster_wash():
    c = Cv(512, 680, bg=(214, 232, 238), seed=9, paper=False)
    c.rect((0, 0, 512, 128), fill=(28, 92, 108))
    c.text((256, 52), "RỬA TAY BẰNG XÀ PHÒNG", 31, SANS_B, fill=(245, 250, 250), anchor="mm")
    c.text((256, 94), "PHÒNG NGỪA DỊCH BỆNH", 19, SANS_M, fill=(210, 235, 240), anchor="mm")
    lines = ["Rửa tay trước khi ăn", "Rửa tay sau khi đi vệ sinh", "Rửa tay sau khi tiếp xúc người bệnh", "Rửa tay sau khi ho, hắt hơi", "Rửa tay bằng xà phòng và nước sạch"]
    y = 170
    for ln in lines:
        c.ellipse((44, y + 4, 66, y + 26), fill=(28, 92, 108))
        c.text((84, y), ln, 21, SANS_M, fill=(30, 55, 65))
        y += 62
    rng = random.Random(4)
    for _ in range(26):
        bx = rng.randint(30, 480); by = rng.randint(500, 620); r = rng.randint(6, 26)
        c.ellipse((bx - r, by - r, bx + r, by + r), outline=(150, 196, 214), width=2)
    c.rect((0, 630, 512, 680), fill=(28, 92, 108))
    c.text((256, 655), "VÌ SỨC KHỎE CỘNG ĐỒNG", 20, SANS_B, fill=(245, 250, 250), anchor="mm")
    save(c.finish(grain=0.015), "poster_wash.png")


def signs():
    # bien benh vien
    c = Cv(1024, 256, bg=(22, 70, 104), paper=False)
    c.rect((10, 10, 1014, 246), outline=(230, 236, 240), width=5)
    c.text((512, 96), "BỆNH VIỆN ĐA KHOA HUYỆN", 76, SANS_B, fill=(245, 248, 250), anchor="mm")
    c.text((512, 192), "KHOA NỘI TRÚ", 44, SANS_M, fill=(200, 224, 236), anchor="mm")
    save(c.finish(grain=0.01, blur=0.3), "sign_hospital.png")
    for num in ["101", "102", "103"]:
        c = Cv(256, 256, bg=(240, 242, 240), paper=False)
        c.rect((4, 4, 252, 252), outline=(24, 74, 120), width=10, radius=14)
        c.text((128, 50), "PHÒNG", 30, SANS_B, fill=(70, 90, 110), anchor="mm")
        c.text((128, 150), num, 118, SANS_B, fill=(22, 66, 110), anchor="mm")
        save(c.finish(grain=0.02, vignette=0.2), "sign_room%s.png" % num)
    c = Cv(256, 256, bg=(26, 92, 130), paper=False)
    c.rect((4, 4, 252, 252), outline=(240, 244, 246), width=8, radius=12)
    c.text((128, 100), "WC", 92, SANS_B, fill=(245, 248, 250), anchor="mm")
    c.text((128, 190), "NHÀ VỆ SINH", 24, SANS_M, fill=(215, 232, 240), anchor="mm")
    save(c.finish(grain=0.02, vignette=0.2), "sign_wc.png")
    c = Cv(512, 160, bg=(28, 96, 110), paper=False)
    c.rect((6, 6, 506, 154), outline=(235, 242, 240), width=5, radius=8)
    c.text((256, 80), "Y TÁ TRỰC", 66, SANS_B, fill=(246, 250, 248), anchor="mm")
    save(c.finish(grain=0.02, vignette=0.2), "sign_reception.png")
    c = Cv(512, 160, bg=(26, 120, 70), paper=False)
    c.rect((6, 6, 506, 154), outline=(236, 244, 238), width=5, radius=8)
    c.text((236, 80), "LỐI RA", 66, SANS_B, fill=(246, 250, 246), anchor="mm")
    c.poly([(380, 52), (470, 80), (380, 108)], fill=(246, 250, 246))
    c.rect((340, 72, 392, 88), fill=(246, 250, 246))
    save(c.finish(grain=0.02, vignette=0.2), "sign_exit.png")
    c = Cv(768, 200, bg=(236, 238, 234), seed=14)
    c.rect((0, 0, 768, 200), outline=(120, 124, 120), width=6)
    c.text((384, 66), "GIỜ THĂM BỆNH", 44, SANS_B, fill=(40, 70, 100), anchor="mm")
    c.text((384, 130), "Sáng: 06:00 – 07:00   ·   Chiều: 16:00 – 17:30", 24, SANS_M, fill=(60, 70, 80), anchor="mm")
    c.text((384, 170), "Hết giờ thăm bệnh, người nhà vui lòng ra khỏi khu điều trị.", 17, SANS_I, fill=(110, 110, 115), anchor="mm")
    save(c.finish(grain=0.02, vignette=0.25), "sign_hours.png")


def altar():
    gold = (232, 196, 104)
    c = Cv(768, 256, bg=(132, 22, 20), paper=False)
    c.rect((8, 8, 760, 248), outline=gold, width=5)
    c.rect((20, 20, 748, 236), outline=gold, width=2)
    c.text((384, 128), "GIA TIÊN", 150, SERIF_B, fill=gold, anchor="mm")
    save(c.finish(grain=0.025, vignette=0.35), "altar_banner.png")
    for name, text in [("altar_couplet_l.png", "TỔTIÊNCÔNGĐỨCTHIÊNTHUTẠI"), ("altar_couplet_r.png", "CONCHÁUTÔNTHỜVẠNĐẠIHƯƠNG")]:
        c = Cv(128, 640, bg=(132, 22, 20), paper=False)
        c.rect((4, 4, 124, 636), outline=gold, width=4)
        c.rect((11, 11, 117, 629), outline=gold, width=1)
        # tach tu (ghep am tiet tieng Viet)
        if name.endswith("_l.png"):
            syl = ["TỔ", "TIÊN", "CÔNG", "ĐỨC", "THIÊN", "THU", "TẠI"]
        else:
            syl = ["CON", "CHÁU", "TÔN", "THỜ", "VẠN", "ĐẠI", "HƯƠNG"]
        for i, s in enumerate(syl):
            c.text((64, 62 + i * 86), s, 54, SERIF_B, fill=gold, anchor="mm")
        save(c.finish(grain=0.025, vignette=0.3), name)
    # chan dung cu ong (den trang nga vang)
    c = Cv(384, 480, bg=(92, 82, 70), seed=12)
    # phong nen gradient
    for i in range(480):
        v = 92 + int(40 * (1 - abs(i - 170) / 300.0))
        c.rect((0, i, 384, i + 1), fill=(v, v - 10, v - 22))
    # vai + ao
    c.poly([(30, 480), (70, 360), (140, 322), (192, 340), (244, 322), (314, 360), (354, 480)], fill=(48, 42, 38))
    c.poly([(170, 332), (214, 332), (192, 372)], fill=(70, 62, 54))
    # co
    c.rect((168, 292, 216, 340), fill=(160, 134, 108))
    # dau
    c.ellipse((118, 92, 266, 316), fill=(178, 152, 124))
    c.ellipse((104, 160, 136, 226), fill=(160, 136, 110))
    c.ellipse((248, 160, 280, 226), fill=(160, 136, 110))
    # toc bac
    c.poly([(110, 170), (116, 112), (150, 78), (196, 68), (242, 78), (272, 112), (276, 170), (262, 130), (232, 104), (192, 96), (152, 104), (124, 130)], fill=(196, 192, 184))
    c.ellipse((126, 150, 160, 180), fill=(176, 150, 122))
    # long may, mat
    c.line([(138, 180), (180, 172)], (170, 168, 160), 5)
    c.line([(204, 172), (246, 180)], (170, 168, 160), 5)
    c.ellipse((146, 190, 174, 204), fill=(40, 34, 30))
    c.ellipse((210, 190, 238, 204), fill=(40, 34, 30))
    c.line([(150, 214), (172, 220)], (130, 104, 86), 2)
    c.line([(212, 220), (234, 214)], (130, 104, 86), 2)
    c.line([(192, 196), (186, 242), (200, 246)], (140, 112, 92), 3)
    c.line([(166, 266), (192, 262), (220, 266)], (120, 84, 74), 4)
    c.line([(156, 240), (170, 262)], (138, 112, 92), 2)
    c.line([(228, 240), (214, 262)], (138, 112, 92), 2)
    c.line([(150, 250), (162, 280)], (132, 106, 88), 2)
    c.line([(234, 250), (222, 280)], (132, 106, 88), 2)
    c.rect((0, 0, 384, 480), outline=(40, 34, 30), width=1)
    save(c.finish(grain=0.045, blur=0.7, sepia=0.55, vignette=0.5, contrast=0.95, brightness=0.96), "altar_photo.png")


def _figure(d, cx, base, h, skin, hair, top, bottom, style="short", skirt=False, sleeve="long"):
    k = 1.0
    sk = tuple(int(v * 255) for v in skin)
    hr = tuple(int(v * 255) for v in hair)
    tp = tuple(int(v * 255) for v in top)
    bt = tuple(int(v * 255) for v in bottom)
    head_rx = h * 0.072
    head_ry = h * 0.088
    head_cy = base - h * 0.895
    sh_y = base - h * 0.775
    hip_y = base - h * 0.47
    sh_w = h * 0.125
    wa_w = h * 0.098
    # chan / vay
    if skirt:
        d.polygon([(cx - wa_w, hip_y), (cx + wa_w, hip_y), (cx + wa_w * 1.35, base - h * 0.26), (cx - wa_w * 1.35, base - h * 0.26)], fill=bt)
        for s in (-1, 1):
            d.rounded_rectangle([cx + s * h * 0.04 - h * 0.032, base - h * 0.27, cx + s * h * 0.04 + h * 0.032, base - h * 0.02], radius=h * 0.02, fill=sk)
            d.rounded_rectangle([cx + s * h * 0.04 - h * 0.036, base - h * 0.04, cx + s * h * 0.04 + h * 0.036, base + h * 0.005], radius=h * 0.015, fill=(40, 34, 34))
    else:
        for s in (-1, 1):
            d.rounded_rectangle([cx + s * h * 0.05 - h * 0.045, hip_y - h * 0.01, cx + s * h * 0.05 + h * 0.045, base - h * 0.03], radius=h * 0.025, fill=bt)
            d.rounded_rectangle([cx + s * h * 0.05 - h * 0.05, base - h * 0.05, cx + s * h * 0.05 + h * 0.05, base + h * 0.005], radius=h * 0.018, fill=(40, 34, 34))
    # than
    d.polygon([(cx - sh_w, sh_y), (cx + sh_w, sh_y), (cx + wa_w, hip_y), (cx - wa_w, hip_y)], fill=tp)
    d.ellipse([cx - sh_w, sh_y - h * 0.035, cx + sh_w, sh_y + h * 0.05], fill=tp)
    d.rectangle([cx - wa_w, hip_y - h * 0.03, cx + wa_w, hip_y + h * 0.02], fill=tp)
    # tay
    for s in (-1, 1):
        ax = cx + s * (sh_w + h * 0.022)
        if sleeve == "long":
            d.rounded_rectangle([ax - h * 0.038, sh_y + h * 0.0, ax + h * 0.038, base - h * 0.46], radius=h * 0.035, fill=tp)
            d.ellipse([ax - h * 0.035, base - h * 0.485, ax + h * 0.035, base - h * 0.41], fill=sk)
        else:
            d.rounded_rectangle([ax - h * 0.038, sh_y + h * 0.0, ax + h * 0.038, sh_y + h * 0.12], radius=h * 0.03, fill=tp)
            d.rounded_rectangle([ax - h * 0.03, sh_y + h * 0.09, ax + h * 0.03, base - h * 0.46], radius=h * 0.03, fill=sk)
    # co
    d.rectangle([cx - h * 0.03, head_cy + head_ry * 0.7, cx + h * 0.03, sh_y + h * 0.01], fill=sk)
    # dau
    d.ellipse([cx - head_rx, head_cy - head_ry, cx + head_rx, head_cy + head_ry], fill=sk)
    # toc
    if style == "short":
        d.pieslice([cx - head_rx * 1.12, head_cy - head_ry * 1.16, cx + head_rx * 1.12, head_cy + head_ry * 0.6], 180, 360, fill=hr)
        d.ellipse([cx - head_rx * 1.1, head_cy - head_ry * 1.1, cx - head_rx * 0.55, head_cy + head_ry * 0.05], fill=hr)
        d.ellipse([cx + head_rx * 0.55, head_cy - head_ry * 1.1, cx + head_rx * 1.1, head_cy + head_ry * 0.05], fill=hr)
    elif style == "bun":
        d.ellipse([cx - head_rx * 1.15, head_cy - head_ry * 1.2, cx + head_rx * 1.15, head_cy + head_ry * 0.35], fill=hr)
        d.ellipse([cx - head_rx * 0.6, head_cy - head_ry * 1.75, cx + head_rx * 0.6, head_cy - head_ry * 0.95], fill=hr)
        d.ellipse([cx - head_rx * 1.2, head_cy - head_ry * 0.3, cx - head_rx * 0.8, head_cy + head_ry * 0.55], fill=hr)
        d.ellipse([cx + head_rx * 0.8, head_cy - head_ry * 0.3, cx + head_rx * 1.2, head_cy + head_ry * 0.55], fill=hr)
    elif style == "bob":
        d.ellipse([cx - head_rx * 1.22, head_cy - head_ry * 1.2, cx + head_rx * 1.22, head_cy + head_ry * 0.75], fill=hr)
        d.ellipse([cx - head_rx * 0.92, head_cy - head_ry * 0.62, cx + head_rx * 0.92, head_cy + head_ry * 0.98], fill=sk)
        d.pieslice([cx - head_rx * 0.98, head_cy - head_ry * 1.12, cx + head_rx * 0.98, head_cy + head_ry * 0.25], 180, 360, fill=hr)
        d.ellipse([cx - head_rx * 1.32, head_cy - head_ry * 0.2, cx - head_rx * 0.95, head_cy + head_ry * 0.85], fill=hr)
        d.ellipse([cx + head_rx * 0.95, head_cy - head_ry * 0.2, cx + head_rx * 1.32, head_cy + head_ry * 0.85], fill=hr)
    # mat, mui, mieng
    ey = head_cy + head_ry * 0.02
    er = head_rx * 0.13
    for s in (-1, 1):
        d.ellipse([cx + s * head_rx * 0.38 - er, ey - er * 0.75, cx + s * head_rx * 0.38 + er, ey + er * 0.75], fill=(38, 30, 28))
        d.line([(cx + s * head_rx * 0.38 - er * 1.6, ey - er * 2.2), (cx + s * head_rx * 0.38 + er * 1.6, ey - er * 2.6)], fill=tuple(int(v * 0.55) for v in hr), width=max(1, int(h * 0.012)))
    d.line([(cx, ey + er), (cx - head_rx * 0.08, head_cy + head_ry * 0.36)], fill=tuple(int(v * 0.78) for v in sk), width=max(1, int(h * 0.01)))
    d.arc([cx - head_rx * 0.3, head_cy + head_ry * 0.36, cx + head_rx * 0.3, head_cy + head_ry * 0.68], 20, 160, fill=(128, 70, 64), width=max(1, int(h * 0.014)))


def doc_photo_family():
    W, H = 640, 480
    k = 2
    im = Image.new("RGB", (W * k, H * k), (176, 160, 130))
    d = ImageDraw.Draw(im)
    # tuong + san
    for y in range(0, 372):
        v = 196 - int(30 * y / 372)
        d.line([(0, y * k), (W * k, y * k)], fill=(v, v - 14, v - 40))
    d.rectangle([0, 372 * k, W * k, H * k], fill=(118, 92, 68))
    d.line([(0, 372 * k), (W * k, 372 * k)], fill=(90, 70, 52), width=4)
    # 4 nguoi: bo, me, con trai, con gai nho dung ngoai ria
    _figure(d, 128 * k, 452 * k, 310 * k, (0.80, 0.62, 0.48), (0.14, 0.12, 0.11), (0.27, 0.33, 0.46), (0.2, 0.2, 0.23), style="short")
    _figure(d, 252 * k, 452 * k, 278 * k, (0.85, 0.68, 0.54), (0.12, 0.09, 0.08), (0.6, 0.3, 0.28), (0.3, 0.25, 0.2), style="bun", skirt=True)
    _figure(d, 372 * k, 452 * k, 296 * k, (0.82, 0.64, 0.5), (0.12, 0.11, 0.1), (0.5, 0.53, 0.52), (0.22, 0.27, 0.38), style="short", sleeve="short")
    _figure(d, 618 * k, 452 * k, 168 * k, (0.86, 0.7, 0.56), (0.12, 0.1, 0.09), (0.9, 0.88, 0.84), (0.24, 0.27, 0.36), style="bob", skirt=True)
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
    arr = np.asarray(im).astype(np.float32) / 255.0
    g = (arr[..., 0] * 0.3 + arr[..., 1] * 0.59 + arr[..., 2] * 0.11)[..., None]
    sep = np.concatenate([g * 1.05, g * 0.94, g * 0.78], axis=-1)
    arr = arr * 0.6 + sep * 0.4
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
    arr = arr * (1 - 0.5 * np.clip(r * 1.5, 0, 1) ** 2.4)[..., None]
    arr = (arr - 0.5) * 0.94 + 0.5
    arr += np.random.default_rng(5).normal(0, 0.03, (H, W))[..., None]
    # vet cu: xước doc + om goc
    arr[40:44, 100:180] *= 0.82
    arr[380:420, 500:504] *= 0.8
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, "doc_photo_family.png"))
    print("doc doc_photo_family.png")


def doc_photo_back():
    c = Cv(640, 480, bg=(226, 218, 196), seed=9)
    # vet om
    c.ellipse((20, 20, 150, 120), fill=(212, 200, 172))
    c.ellipse((500, 380, 640, 480), fill=(210, 198, 170))
    c.stamp((320, 200), "Ngày giỗ ông nội: 18 tháng 6", 50, fill=(42, 54, 118), angle=-4, font=HAND, alpha=235)
    c.stamp((320, 268), "_____________________", 30, fill=(42, 54, 118), angle=-4, font=HAND, alpha=200)
    c.stamp((512, 74), "Ảnh cũ của ông", 26, fill=(60, 60, 70), angle=3, font=HAND, alpha=190)
    save(c.finish(grain=0.02, warm=0.03), "doc_photo_back.png")


def doc_house_photos():
    """Anh can nha trong dien thoai (minh hoa don gian neu chua co anh render)."""
    for idx, (sky, sun) in enumerate([((150, 190, 220), (70, -50)), ((232, 170, 110), (-60, -40))]):
        c = Cv(640, 400, bg=sky, paper=False)
        c.rect((0, 300, 640, 400), fill=(120, 150, 80))
        c.rect((0, 318, 640, 400), fill=(150, 140, 118))
        # nha
        c.rect((170, 170, 470, 320), fill=(214, 198, 160))
        c.poly([(150, 172), (320, 80), (490, 172)], fill=(150, 62, 44))
        c.rect((300, 220, 350, 320), fill=(92, 62, 38))
        c.rect((210, 210, 260, 260), fill=(70, 80, 90))
        c.rect((390, 210, 440, 260), fill=(70, 80, 90))
        # cay xoai
        c.rect((72, 190, 96, 330), fill=(90, 64, 44))
        c.ellipse((20, 90, 150, 220), fill=(56, 104, 56))
        c.ellipse((60, 70, 170, 180), fill=(66, 118, 60))
        for (fx, fy) in [(70, 150), (110, 120), (96, 176)]:
            c.ellipse((fx, fy, fx + 14, fy + 20), fill=(226, 170, 60))
        c.ellipse((sun[0] - 40, sun[1], sun[0] + 40, sun[1] + 80), fill=(250, 240, 200))
        save(c.finish(grain=0.03, vignette=0.35), "doc_house_photo_%d.png" % (idx + 1))


if __name__ == "__main__":
    doc_bill(); doc_notice(); doc_cash(); doc_id_card(); doc_deed_cover(); doc_deed_page()
    doc_sign_paper(); doc_sign_ink(); doc_calendar(); poster_wash(); signs(); altar()
    doc_photo_family(); doc_photo_back(); doc_house_photos()
    print("DONE docs")
