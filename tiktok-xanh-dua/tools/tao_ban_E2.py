#!/usr/bin/env python3
"""Bản E — "LED SHOW đêm neon": 1 cục gạch nở 4–5 kg giá thể; combo 10 = 50–60 lít.

Khác hẳn bản D/E1: clip tràn màn hình màu đêm, chữ neon bật nhấp nháy + đèn LED chạy viền,
thanh đo LED 7 ô, chớp sáng theo nhịp, vòng sóng neon + tách màu ở drop, chia 3 dải dọc,
khung kính có vệt sáng quét, glitch ở đoạn "đất xấu", hộp LED + mũi tên neon ở kết.

Nhạc Việt: Anh Nói Hay Em Nói (DJ SS & DJ AM Remix), 140 BPM; lưới kick nhịp k = 0.232 + k·P,
drop 1 = nhịp 6, drop 2 = nhịp 44 (= 38 nhịp sau drop 1).
Chạy:  python3 tools/tao_ban_E2.py && python3 tools/dung_led.py tools/ban_E2.json
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = 60 / 140.0
PHA = 0.232
D1 = PHA + 6 * P


def B(n):            # thời điểm nhịp thứ n sau drop 1
    return round(D1 + n * P, 4)


def fr(s):
    return round(s * 30) / 30


DEM = 'dem'
H1 = 1.40
DOAN = [
    # HOOK — ảnh/clip thật, màu đêm
    dict(src='vthat01', vao=0.5, dai=H1, loc=DEM, fx=['day-vao']),
    dict(src='that06', dai=fr(D1) - fr(H1), loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    # DROP 1 — đếm lít: mỗi nhịp một cảnh viên nở, tràn màn hình
    dict(src='c16', vao=4.0, toc=2.0, beats=1, loc=DEM, fx=['zoom-giat']),
    dict(src='c48', vao=6.0, toc=2.0, beats=1, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='c35', vao=5.5, toc=2.0, beats=1, loc=DEM, fx=['zoom-giat']),
    dict(src='c25', vao=5.0, toc=2.0, beats=1, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='c39', vao=5.5, toc=2.0, beats=1, loc=DEM, fx=['zoom-giat']),
    dict(src='vthat02', vao=11.0, toc=2.0, beats=1, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='vthat02', vao=12.3, toc=1.0, beats=3, loc=DEM, fx=['zoom-giat', 'day-vao']),
    # 4 BƯỚC — 2 nhịp/bước
    dict(src='c13', vao=4.4, beats=2, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='c20', vao=1.4, toc=1.3, beats=2, loc=DEM, fx=['zoom-giat']),
    dict(src='c16', vao=3.6, toc=3.5, beats=2, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='c28', vao=6.6, toc=1.2, beats=2, loc=DEM, fx=['zoom-giat', 'rung-nhe']),
    # DÙNG CHO GÌ — chia 3 dải dọc, mỗi dải bật vào một nhịp
    dict(kieu='ba', beats=5, chuyen='fadewhite',
         ba=[dict(src='that03', luc=0, loc=DEM), dict(src='c38', vao=4.0, luc=1, loc=DEM),
             dict(src='c15', vao=8.0, luc=2, loc=DEM)]),
    dict(kieu='ba', beats=5,
         ba=[dict(src='that04', luc=0, loc=DEM), dict(src='c42', vao=1.0, luc=1, loc=DEM),
             dict(src='that05', luc=2, loc=DEM)]),
    # BREAK — đất xấu: rút màu, glitch, dồn nhịp
    dict(src='that07', beats=3, loc='dem-xam', fx=['day-vao']),
    dict(src='c41', vao=5.0, beats=2, loc='dem-xam', fx=['rung']),
    dict(kieu='kinh', src='ai01', beats=3, y=0.58),
    dict(src='c40', vao=5.5, beats=3, loc='dem-xam', fx=['rung']),
    # DROP 2 — combo: khung kính infographic + vệt sáng quét
    dict(kieu='kinh', src='ig01', beats=3, y=0.60, chuyen='circleopen'),
    dict(kieu='kinh', src='ig12', beats=3, y=0.60),
    dict(src='c30', vao=2.5, beats=4, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    # KẾT — mỗi nhịp một ảnh thật, rồi cảnh cuối
    dict(src='that03', beats=1, loc=DEM, fx=['zoom-giat']),
    dict(src='c38', vao=9.0, beats=1, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='that02', beats=1, loc=DEM, fx=['zoom-giat']),
    dict(src='vthat02', vao=36.0, beats=1, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='that04', beats=1, loc=DEM, fx=['zoom-giat']),
    dict(src='c21', vao=9.0, beats=1, loc=DEM, fx=['xoay-vao', 'zoom-giat']),
    dict(src='c22', vao=3.0, beats=11, loc=DEM, fx=['zoom-giat', 'day-vao']),
]


def chu(dong, tu, den, **kw):
    return dict(dong=dong, tu=tu, den=den, **kw)


CHU = [
    chu(['1 CỤC GẠCH NÀY...'], 0.12, H1, y=0.20, co=120, quang='xanh'),
    chu(['NỞ RA BAO NHIÊU', '*ĐẤT TRỒNG?*'], H1, D1, y=0.20, co=130, quang='vang', led=True),
]
CHU += [chu([f'*{k} KG*'], B(k - 1), B(k), y=0.42, co=300, quang='vang', bat=False) for k in range(1, 5)]
CHU += [chu(['*4–5 KG*', 'GIÁ THỂ!'], B(4), B(9), y=0.40, co=220, quang='xanh', led=True)]
BUOC = [('CHUẨN BỊ', '*1 VIÊN 500G*'), ('THÊM', '*~3 LÍT NƯỚC*'), ('CHỜ', '*10–15 PHÚT*'), ('LÀM TƠI', '*LÀ DÙNG!*')]
for i, (a, b) in enumerate(BUOC):
    t0, t1 = B(9 + 2 * i), B(11 + 2 * i)
    CHU += [chu([str(i + 1)], t0, t1, y=0.17, x=-330, co=130, vong=True, quang='xanh'),
            chu([a, b], t0, t1, y=0.17, x=110, co=100, quang='xanh')]
NHAN = [('RAU SẠCH', 'HOA – CÂY', 'ƯƠM HẠT'), ('TRỒNG CÂY', 'BAN CÔNG', 'PHỐI TRỘN')]
for g, nhan in enumerate(NHAN):
    for j, s in enumerate(nhan):
        CHU.append(chu([s], B(17 + 5 * g + j), B(22 + 5 * g), y=0.86, x=(j - 1) * 360, co=64, quang='vang'))
CHU += [
    chu(['MỘT LOẠI', '*NHIỀU CÁCH DÙNG*'], B(17), B(22), y=0.15, co=110, quang='xanh', led=True),
    chu(['*TƠI – SẠCH – GIỮ ẨM*'], B(22), B(27), y=0.15, co=100, quang='xanh', led=True),
    chu(['ĐẤT BỊ BÍ?'], B(27), B(32), y=0.16, co=150, quang='hong'),
    chu(['*THÊM XƠ DỪA!*'], B(32), B(35), y=0.16, co=130, quang='xanh', led=True),
    chu(['ĐẤT BAO:', '*NẶNG – BẨN NHÀ*'], B(35), B(38), y=0.16, co=120, quang='hong'),
    chu(['COMBO 10 VIÊN', '*= 50–60 LÍT ĐẤT*'], B(38), B(44), y=0.15, co=130, quang='vang', led=True),
    chu(['CHỈ TỪ', '*8K MỖI VIÊN*'], B(44), B(48), y=0.20, co=130, quang='vang', led=True),
    chu(['BẤM GIỎ XEM', '*GIÁ SALE HÔM NAY*'], B(48), B(56), y=0.24, co=135, quang='hong', led=True),
    chu(['*XANH DỪA*', 'GIÁ THỂ XƠ DỪA NÉN'], B(56), 30.0, y=0.22, co=130, quang='xanh', led=True),
]

FX = dict(
    chu=CHU,
    do_lit=[dict(tu=1.8, den=B(9), x0=40, dv='KG', moc=[B(k) for k in range(5)])],
    nhip=[dict(tu=1.8, den=D1, luc=0.12, day=True), dict(tu=D1, den=B(35), luc=0.08),
          dict(tu=B(35), den=B(38), luc=0.16, day=True), dict(tu=B(38), den=30.0, luc=0.08)],
    drop=[dict(luc=D1, y=0.45), dict(luc=B(38), y=0.5)],
    leak=[dict(tu=0, den=B(27), luc=0.22), dict(tu=B(38), den=30.0, luc=0.25)],
    quet=[dict(tu=B(9.2), dai=0.6), dict(tu=B(38.6), dai=0.7), dict(tu=B(41.4), dai=0.7),
          dict(tu=B(44.5), dai=0.7)],
    hat=[dict(tu=B(17), den=B(27)), dict(tu=B(48), den=30.0)],
    glitch=[dict(tu=B(27), den=B(32), xs=0.4), dict(tu=B(35), den=B(38), xs=0.5)],
    mui_ten=[dict(tu=B(50), den=30.0, x=190, y=1500)],
)

cfg = dict(ten='XanhDua_E_led-show_v04', toi_da=30.0, nhip=dict(chu_ky=P, pha=PHA),
           nhac=dict(file='nhac/E1_nghe-thu__Anh-Noi-Hay-Em-Noi-Remix__drop-2.5s-18.8s.m4a', tre=0.0, vol=1.0),
           giong=[], doan=DOAN, fx=FX)
p = os.path.join(ROOT, 'tools', 'ban_E2.json')
json.dump(cfg, open(p, 'w'), ensure_ascii=False, indent=1)
moc, b = [], 0
for d in DOAN[2:]:
    moc.append(b)
    b += d['beats']
assert 38 in moc, f'drop 2 phải rơi đúng đầu một đoạn: {moc}'
print(p, f'tổng ≈ {D1 + b * P:.2f}s, {len(CHU)} lớp chữ neon')
