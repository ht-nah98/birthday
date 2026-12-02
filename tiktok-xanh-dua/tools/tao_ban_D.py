#!/usr/bin/env python3
"""Bản D — kiểu "lướt ảnh": chồng ảnh rơi theo nhịp, vuốt/trượt chuyển cảnh, chia đôi trước/sau.

Nhạc Việt: Nhớ Người Hay Nhớ (Special Remix) — Châu Đăng Khoa, 135 BPM.
Đoạn cắt bắt đầu ở giây 13.7 của bài → drop 1 ở 2.6s, drop 2 ở ~16.8s.
Chạy:  python3 tools/tao_ban_D.py && python3 tools/dung_luot.py tools/ban_D.json
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = 60 / 135.0
DROP = 2.6
GIONG = 'giong/voice1_hook_ABC.mp3'


def the(ds, beats_moi=1, **kw):
    """ds = [(src, giây)] → đoạn chồng ảnh, mỗi ảnh rơi vào sau `beats_moi` nhịp."""
    return dict(kieu='the', anh=[dict(src=s, t=t, luc=round(k * beats_moi * P, 4)) for k, (s, t) in enumerate(ds)], **kw)


def chu(dong, tu=0, den=None, **kw):
    c = dict(dong=dong, tu_nhip=tu, **kw)
    if den is not None:
        c['den_nhip'] = den
    return c


DOAN = [
    # 0 → 2.6s  HOOK: 2 thẻ ảnh, giọng "Đổ nước vào cục gạch siêu rẻ… và nhìn này"
    dict(kieu='the', dai=DROP, hat=3, huong='duoi',
         anh=[dict(src='img_bao', t=0, luc=0.0), dict(src='c13', t=6.0, luc=1.25)],
         chu=[chu(['CỤC GẠCH', '*SIÊU RẺ NÀY...*'], 0, 1.25 / P, y=0.16),
              chu(['...ĐỔ NƯỚC VÀO', '*VÀ NHÌN NÀY!*'], 1.25 / P, y=0.16)]),
    # DROP → 12 nhịp: photo dump, mỗi nhịp một ảnh viên nở
    dict(the([('c14', 2.5), ('c16', 4.2), ('c16', 7.0), ('c48', 7.5), ('c35', 5.2), ('c35', 8.5),
              ('c25', 6.5), ('c00', 7.6), ('c28', 8.3), ('c34', 9.5), ('c12', 8.5), ('c39', 7.0)], hat=11),
         beats=12, chuyen='fadewhite',
         chu=[chu(['ĐỔ NƯỚC VÀO', '*LÀ NỞ!*'], 0, 4, y=0.14), chu(['*NỞ BUNG*', 'CẢ CHẬU'], 4, 8, y=0.14),
              chu(['*TƠI XỐP – SẠCH*'], 8, y=0.14)]),
    # 14 nhịp: clip lướt — trượt/vuốt đổi cảnh mỗi 2 nhịp; giọng "siêu rẻ, siêu nhẹ, siêu tiện lợi"
    dict(src='c16', vao=3.6, toc=3.5, beats=2, chuyen='slideup', fx=['day-vao'],
         chu=[chu(['*SIÊU RẺ*'])]),
    dict(src='c00', vao=3.0, toc=4.5, beats=2, chuyen='smoothleft', chu=[chu(['*SIÊU NHẸ*'])]),
    dict(src='c35', vao=3.8, toc=4.5, beats=2, chuyen='slideleft', chu=[chu(['*SIÊU TIỆN LỢI*'])]),
    dict(src='c28', vao=6.6, toc=1.2, beats=2, chuyen='slideup', fx=['rung-nhe'], chu=[chu(['*TƠI XỐP*'])]),
    dict(src='c15', vao=2.5, toc=2.0, beats=2, chuyen='smoothleft', loc='tuoi', chu=[chu(['*ƯƠM HẠT*', 'GIÂM CÀNH'])]),
    dict(src='c38', vao=2.0, toc=1.5, beats=2, chuyen='slideleft', loc='tuoi', fx=['day-vao'],
         chu=[chu(['*LÊN XANH MƯỚT*'])]),
    dict(src='c00', vao=34.5, toc=2.0, beats=2, chuyen='slideup', loc='tuoi', chu=[chu(['*LÊN XANH MƯỚT*'], giu=True)]),
    # 6 nhịp (đoạn lặng bass của nhạc): chia đôi TRƯỚC / SAU, đổi cặp mỗi 2 nhịp
    dict(kieu='doi', beats=2, chuyen='hblur',
         tren=dict(src='img_dat', loc='xam-toi', fx=['day-vao']), duoi=dict(src='c28', vao=6.6, loc='tuoi'),
         chu=[chu(['ĐẤT THƯỜNG'], y=0.08), chu(['*XƠ DỪA NÉN*'], y=0.58)]),
    dict(kieu='doi', beats=2, chuyen='wipeup',
         tren=dict(src='c41', vao=5.0, loc='xam-toi'), duoi=dict(src='c15', vao=3.0, loc='tuoi'),
         chu=[chu(['NỨT NẺ'], y=0.08), chu(['*TƠI – GIỮ ẨM*'], y=0.58)]),
    dict(kieu='doi', beats=2, chuyen='wipeup',
         tren=dict(src='c40', vao=5.5, loc='xam-toi'), duoi=dict(src='c38', vao=2.5, loc='tuoi'),
         chu=[chu(['NẶNG – BẨN'], y=0.08), chu(['*SẠCH – XANH*'], y=0.58)]),
    # DROP 2 → giá: mở tròn, trượt
    dict(src='c30', vao=2.5, beats=4, chuyen='circleopen', fx=['zoom-giat'],
         chu=[chu(['COMBO 10 VIÊN', '*CHỈ TỪ 8K/VIÊN*'], y=0.22)]),
    dict(src='c37', vao=7.8, beats=2, chuyen='slideleft', fx=['zoom-giat'],
         chu=[chu(['*COMBO 10*', 'BÁN CHẠY NHẤT'], y=0.22)]),
    dict(src='c18', vao=0.5, toc=1.3, beats=4, chuyen='smoothup',
         chu=[chu(['*50–60 LÍT ĐẤT*', 'CHỈ TỪ 80K'], y=0.22)]),
    # KẾT: chồng ảnh "thành quả" mỗi nhịp một ảnh, rồi thẻ cuối đứng lại
    dict(the([('c13', 7.0), ('c38', 4.0), ('c00', 36.0), ('c15', 8.5), ('c16', 8.0), ('c42', 1.0),
              ('c21', 9.0), ('c32', 9.4), ('c38', 9.0), ('c00', 30.0), ('c26', 7.0), ('c19', 8.5),
              ('c42', 5.0), ('c36', 6.0), ('c21', 6.0), ('c22', 4.4)], hat=21),
         beats=20, chuyen='slideup',
         chu=[chu(['BẤM GIỎ XEM', '*GIÁ SALE HÔM NAY*'], 0, 15, y=0.14, giu=True),
              chu(['*XANH DỪA*', 'GIÁ THỂ XƠ DỪA NÉN'], 15, y=0.14)]),
]

# mốc đầu đoạn tơi xốp/lướt clip để đặt câu "siêu rẻ…"
t_luot = DROP + 12 * P
cfg = dict(
    ten='XanhDua_D_luot-anh_v03', toi_da=30.0, nhip=dict(chu_ky=P),
    nhac=dict(file='nhac/D_luot-anh__Nho-Nguoi-Hay-Nho-Remix__drop-2.6s-16.8s.m4a', tre=0.0, vol=1.0),
    giong=[dict(file=GIONG, tu=0.0, den=2.58, luc=0.05),
           dict(file=GIONG, tu=8.55, den=10.95, luc=round(t_luot + 0.05, 3))],
    doan=DOAN)
p = os.path.join(ROOT, 'tools', 'ban_D.json')
json.dump(cfg, open(p, 'w'), ensure_ascii=False, indent=1)
tong = DROP + sum(d.get('beats', 0) * P for d in DOAN[1:])
print(p, f'dài {tong:.2f}s')
