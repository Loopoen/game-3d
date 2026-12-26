import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_docs import Cv, SANS, SANS_B, SANS_M, SANS_I, HAND, TEX, save
c = Cv(512, 680, bg=(246, 244, 236), seed=21)
c.text((256, 44), "BÁO CÁO TIẾN ĐỘ CÔNG VIỆC", 23, SANS_B, fill=(35, 40, 55), anchor="mm")
c.text((256, 74), "Tháng 12/2026  –  Bộ phận hành chính", 14, SANS_M, fill=(90, 95, 110), anchor="mm")
c.line([(44, 96), (468, 96)], (60, 65, 80), 2)
items = [("[x]  Tổng hợp hồ sơ hợp đồng tháng 12", 0), ("[x]  Kiểm tra bảng chấm công", 0),
         ("[ ]  Báo cáo tổng kết năm (hạn: 05/01)", 1), ("[ ]  Đối chiếu công nợ khách hàng", 1),
         ("[ ]  Chuẩn bị hồ sơ thanh toán quý IV", 1), ("[ ]  In và đóng dấu biên bản bàn giao", 1)]
y = 124
for s, done in items:
    c.text((48, y), s, 16.5, SANS_M if not done else SANS, fill=(45, 50, 65))
    y += 40
c.line([(44, y + 6), (468, y + 6)], (170, 172, 180), 1)
c.text((48, y + 22), "Ghi chú:", 15, SANS_B, fill=(90, 95, 110))
c.stamp((282, y + 62), "Mai ơi phần này mình làm nốt", 23, fill=(40, 52, 125), angle=-2, font=HAND, alpha=225)
c.stamp((300, y + 98), "chiều mai nhé?", 23, fill=(40, 52, 125), angle=-2, font=HAND, alpha=225)
c.text((48, 610), "Người lập: Trần Thị Hạnh", 14, SANS, fill=(60, 65, 80))
c.stamp((400, 604), "chưa xong", 30, fill=(190, 35, 30), angle=10, outline=True)
save(c.finish(grain=0.015), "doc_work.png")
