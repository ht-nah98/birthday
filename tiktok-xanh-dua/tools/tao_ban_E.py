#!/usr/bin/env python3
"""Bản E — "1 CỤC GẠCH = 6–7 LÍT ĐẤT SẠCH" (kiểu lướt ảnh, chữ dẫn chuyện, không giọng đọc).

Nhạc Việt: Anh Nói Hay Em Nói (DJ SS & DJ AM Remix) — Ánh Sáng AZA, 140 BPM.
Đoạn cắt bắt đầu ở giây 13.9 của bài. Lưới nhịp theo kick: nhịp k = 0.232 + k·0.4286 s.
Drop 1 = nhịp 6 (2.803 s), drop 2 = nhịp 44 (19.089 s), cách nhau 38 nhịp.
Chạy:  python3 tools/tao_ban_E.py && python3 tools/dung_luot.py tools/ban_E.json
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = 60 / 140.0
D1 = 0.232 + 6 * P


def the(ds, **kw):
    """ds = [(src, giây, nhịp_rơi, nguyên?)] → đoạn chồng ảnh."""
    anh = []
    for x in ds:
        src, t, b = x[:3]
        a = dict(src=src, t=t, luc=round(b * P, 4))
        if len(x) > 3 and x[3]:
            a['nguyen'] = True
        anh.append(a)
    return dict(kieu='the', anh=anh, **kw)


def chu(dong, tu=0, den=None, **kw):
    c = dict(dong=dong, tu_nhip=tu, **kw)
    if den is not None:
        c['den_nhip'] = den
    return c


DEM = [chu([f'*{k} LÍT*'], k - 1, k, y=0.13, co=190) for k in range(1, 7)]

DOAN = [
    # HOOK (bass tắt trước drop): ảnh thật tay cầm viên trong vườn
    dict(the([('that01', 0, 0), ('that06', 0, 1.25 / P)], hat=5, huong='duoi'), dai=D1,
         chu=[chu(['1 CỤC GẠCH NÀY...'], 0, 1.25 / P, y=0.14),
              chu(['BẰNG BAO NHIÊU', '*LÍT ĐẤT?*'], 1.25 / P, y=0.14)]),
    # DROP 1: đếm 1 → 6 lít theo nhịp, mỗi nhịp một ảnh viên nở; nhịp 6: "6–7 LÍT!" + infographic
    dict(the([('c16', 4.2, 0), ('c48', 6.5, 1), ('c35', 6.0, 2), ('c25', 6.0, 3), ('c16', 7.0, 4),
              ('vthat02', 7.6, 5), ('ig09', 0, 6, True)], hat=13),
         beats=9, chuyen='fadewhite',
         chu=DEM + [chu(['*6–7 LÍT!*'], 6, y=0.10, co=200)]),
    # 4 BƯỚC: clip vuốt/trượt mỗi 2 nhịp
    dict(src='c13', vao=4.4, beats=2, chuyen='slideup', fx=['day-vao'],
         chu=[chu(['BƯỚC 1: CHUẨN BỊ', '*1 VIÊN 500G*'], y=0.20)]),
    dict(src='c20', vao=1.4, toc=1.3, beats=2, chuyen='smoothleft',
         chu=[chu(['BƯỚC 2: THÊM', '*~3 LÍT NƯỚC*'], y=0.20)]),
    dict(src='c16', vao=3.6, toc=3.5, beats=2, chuyen='slideleft',
         chu=[chu(['BƯỚC 3: CHỜ', '*10–15 PHÚT*'], y=0.20)]),
    dict(src='c28', vao=6.6, toc=1.2, beats=2, chuyen='slideup', fx=['rung-nhe'],
         chu=[chu(['BƯỚC 4: LÀM TƠI', '*LÀ DÙNG!*'], y=0.20)]),
    # DÙNG CHO GÌ: lướt ảnh mỗi nhịp, ảnh thật xen clip
    dict(the([('ig05', 0, 0, True), ('that03', 0, 2), ('c00', 36.0, 3), ('c38', 4.0, 4), ('that04', 0, 5),
              ('c15', 8.5, 6), ('c42', 1.0, 7), ('that05', 0, 8)], hat=17),
         beats=10, chuyen='fadewhite',
         chu=[chu(['MỘT LOẠI', '*NHIỀU CÁCH DÙNG*'], 0, 2, y=0.12),
              chu(['*TRỒNG RAU*'], 2, 4, y=0.12), chu(['*HOA – CÂY CẢNH*'], 4, 6, y=0.12),
              chu(['*ƯƠM HẠT – GIÂM CÀNH*'], 6, 8, y=0.12), chu(['*PHỐI TRỘN GIÁ THỂ*'], 8, y=0.12)]),
    # BREAK: "đất bị bí?" → chia đôi trước / sau
    dict(the([('ai01', 0, 0)], hat=2, huong='duoi'), beats=3, chuyen='slideup',
         chu=[chu(['ĐẤT BỊ BÍ?'], y=0.10)]),
    dict(kieu='doi', beats=4, chuyen='hblur',
         tren=dict(src='that07', loc='xam-toi', fx=['day-vao']), duoi=dict(src='that03', fx=['day-vao']),
         chu=[chu(['ĐẤT THƯỜNG'], y=0.08), chu(['*XƠ DỪA NÉN*'], y=0.58)]),
    dict(kieu='doi', beats=4, chuyen='wipeup',
         tren=dict(src='c41', vao=5.0, loc='xam-toi'), duoi=dict(src='c15', vao=3.0, loc='tuoi'),
         chu=[chu(['NỨT – BÍ RỄ'], y=0.08), chu(['*TƠI – THOÁNG*'], y=0.58)]),
    # DROP 2: combo 5 = 30–35 lít
    dict(the([('ig08', 0, 0, True), ('ig14', 0, 2, True), ('c37', 8.6, 4), ('c18', 1.0, 5)], hat=29),
         beats=6, chuyen='circleopen',
         chu=[chu(['*COMBO 5 VIÊN*'], 0, 2, y=0.10, co=150),
              chu(['COMBO 5 VIÊN', '*= 30–35 LÍT ĐẤT*'], 2, y=0.10)]),
    dict(src='c30', vao=2.5, beats=4, chuyen='slideleft', fx=['zoom-giat'],
         chu=[chu(['1 VIÊN 500G', '*CHỈ TỪ 15K*'], y=0.22)]),
    # KẾT: chồng ảnh thật thành quả, rồi thẻ cuối đứng lại
    dict(the([('that03', 0, 0), ('c38', 9.0, 1), ('that04', 0, 2), ('c00', 36.0, 3), ('that05', 0, 4),
              ('c42', 5.0, 5), ('that02', 0, 6), ('c21', 9.0, 7), ('c36', 6.0, 8), ('c19', 8.5, 9),
              ('c22', 4.4, 11)], hat=31),
         beats=17, chuyen='slideup',
         chu=[chu(['BẤM GIỎ HÀNG', '*ĐẶT NGAY!*'], 0, 11, y=0.12, giu=True),
              chu(['*XANH DỪA*', 'GIÁ THỂ XƠ DỪA NÉN'], 11, y=0.12)]),
]

cfg = dict(ten='XanhDua_E_7-lit_v01', toi_da=30.0, nhip=dict(chu_ky=P),
           nhac=dict(file='nhac/E1_nghe-thu__Anh-Noi-Hay-Em-Noi-Remix__drop-2.5s-18.8s.m4a', tre=0.0, vol=1.0),
           giong=[], doan=DOAN)
p = os.path.join(ROOT, 'tools', 'ban_E.json')
json.dump(cfg, open(p, 'w'), ensure_ascii=False, indent=1)
moc, b = [], 0
for d in DOAN[1:]:
    moc.append(b)
    b += d['beats']
assert 38 in moc, 'drop 2 (nhịp 38 sau drop 1) phải rơi đúng đầu một đoạn'
print(p, f'đầu các đoạn (nhịp sau drop 1): {moc}; tổng ≈ {D1 + b * P:.2f}s')
