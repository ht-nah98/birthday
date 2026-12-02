#!/usr/bin/env python3
"""Bản F (v05) — ĐỐ VUI + CẮT DÁN GIẤY STOP-MOTION. Nhạc: Nhân Duyên Trời Ban (138.7 BPM).

  python3 tools/ban_F.py            dựng video → out/XanhDua_F_do-vui-cat-giay_v06.mp4
  python3 tools/ban_F.py anh 1.5 18 xuất khung kiểm tra ra thư mục /tmp
"""
import json, math, os, subprocess, sys, tempfile
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from giay_fx import *          # noqa
import numpy as np, cv2
KHO = json.load(open(os.path.join(ROOT, 'tools/kho.json')))
P, PHA, TONG = 60 / 138.7, 0.13, 30.0
N = int(TONG * FPS)
OUT = os.path.join(ROOT, 'out/XanhDua_F_do-vui-cat-giay_v06.mp4')
NHAC = os.path.join(ROOT, 'nhac/E2_nghe-thu__Nhan-Duyen-Troi-Ban__drop-2.3s-17.9s.m4a')
T = lambda b: PHA + b * P
C00 = 'crop=720:1010:0:125'


def C(ma, a, dai, rong=720, crop=''):
    return clip(KHO[ma], a, dai, rong, crop)


def dap(b, manh=.06):          # nảy theo nhịp
    return manh * math.exp(-5 * (b % 1))


def ramp(x):                   # velocity: nhanh giữa, chậm ở hai đầu
    return x + .16 * math.sin(2 * math.pi * x - math.pi) * -1 * -1


def vao(b, b0, dai=.6):        # 0→1 bật vào tại nhịp b0
    return bat((b - b0) / dai) if b >= b0 else 0


# ---------------- các cảnh: hàm (n, b) -> khung ----------------
def s_do(n, b):                # 0–7  ĐỐ VUI
    cv = ve_nen(n, 'vang', 'cham')
    tia(cv, n, '#FFD95A', 540, 720, 16)
    z = 1 + dap(b, .05) if b >= 5 else 1 + .02 * math.sin(b * 2)
    g = vat('gachtay', 640)
    dan(cv, g, 570, 800, (1 + .02 * max(b, 0)) * .92 * z, 4 * math.sin(b * 1.6), n=n, rung=1.5)
    dan(cv, bang('CỤC NÀY|LÀ GÌ?', 118, 'dam', 'trang', 860, seed=4), 520, 290, 1 + dap(max(b, 0), .04), -3, n=n, tag=1)
    for i, (x, y) in enumerate(((215, 610), (905, 560), (865, 830))):
        dan(cv, tem('?', 70, ('do', 'xanh', 'troi')[i]), x, y, vao(b, -.3 + i * .25), 12 * (-1) ** i, n=n, tag=5 + i)
    opt = [('A. GẠCH XÂY NHÀ', 'trang', 1.0), ('B. BÁNH ĐẬU XANH', 'trang', 2.0), ('C. ĐẤT TRỒNG CÂY', 'trang', 3.0)]
    for i, (s, c, b0) in enumerate(opt):
        y = 1105 + i * 122; k = kep((b - b0) / .5)
        if b < b0: continue
        x = 520 + (1 - bat(k)) * (-900 if i % 2 == 0 else 900)
        dung_ = i == 2 and b >= 6
        sc = 1 + (.14 * bat((b - 6) / .5) if dung_ else 0)
        dan(cv, bang(s, 74, 'xanh' if dung_ else c, 'trang' if dung_ else 'den', 800, seed=10 + i), x, y, sc, (-1.5, 1.2, -1)[i], n=n, tag=8 + i)
    if b >= 5: net(cv, p_gach(170, 1105, 870, 1100), (b - 5) / .4, 'do', 20, n)
    if b >= 5.5: net(cv, p_gach(170, 1230, 870, 1224), (b - 5.5) / .4, 'do', 20, n)
    if b >= 6:
        net(cv, p_vong(520, 1349, 440, 92), (b - 6) / .5, 'do', 16, n)
        dan(cv, tem('ĐÚNG!', 120, 'do'), 880, 1180, 2.2 - 1.2 * ra((b - 6) / .3), 14, n=n)
    return cv


def s_la(n, b):                # 7–9  đáp án
    cv = ve_nen(n, 'xanh', 'o'); tia(cv, n, '#46B868', 540, 900, 18)
    u = b - 7
    dan(cv, vat('vien', 760), 540, 900, (.3 + .95 * bat(u / .6)) * (1 + dap(b, .06)), -8 + 5 * u, n=n)
    dan(cv, bang('VIÊN NÉN|XƠ DỪA', 130, 'trang', 'dam', 880, seed=21), 530, 400, vao(b, 7.1, .5), -2, n=n, tag=1)
    dan(cv, bang('1 VIÊN 500G', 96, 'do', 'trang', 700, seed=22), 530, 1230, vao(b, 8, .4), 2.5, n=n, tag=2)
    return cv


def s_bao(n, b):               # 9–11 nỗi đau 1
    cv = ve_nen(n, 'xam', 'o'); u = (b - 9) / 2
    f = khung(C('c40', 4.6, 3.2), u * 3.0, .35)
    dan(cv, the(f, 800, 1050, 'xe', 22, 31, 1 + .08 * u), 540, 1010, 1.25 - .25 * ra(u * 4), 3, n=n)
    dan(cv, bang('VÁC BAO ĐẤT|NẶNG TRỊCH?', 100, 'den', 'trang', 860, seed=32), 530, 370, vao(b, 9.05, .4), -3, n=n, tag=1)
    if b > 10: net(cv, p_gach(230, 640, 850, 1380), (b - 10) / .3, 'do', 34, n)
    if b > 10.4: net(cv, p_gach(850, 640, 230, 1380), (b - 10.4) / .3, 'do', 34, n)
    return cv


def s_bi(n, b):                # 11–13 nỗi đau 2
    cv = ve_nen(n, 'kraft', 'tron'); u = (b - 11) / 2
    f = khung(C('c41', 4.2, 2.0), u * 1.5, .5)
    dan(cv, the(f, 800, 1050, 'xe', 22, 41, 1.02 + .12 * u), 540, 1010, 1.25 - .25 * ra(u * 4), -3, n=n)
    dan(cv, bang('ĐẤT BÍ,|CÂY CÒI?', 110, 'den', 'trang', 860, seed=42), 530, 370, vao(b, 11.05, .4), 2.5, n=n, tag=1)
    if b > 12: net(cv, p_vong(560, 1080, 320, 220), (b - 12) / .6, 'do', 18, n)
    return cv


def s_nhe(n, b):               # 13–17 giải pháp
    cv = ve_nen(n, 'troi', 'cham'); tia(cv, n, '#98D8F0', 540, 1000, 16)
    u = b - 13
    dan(cv, vat('co2', 860, 18), 560, 1330 + 900 * (1 - bat(u / .7)), 1.12 * (1 + dap(b, .035)), 2 * math.sin(b * math.pi), n=n)
    dan(cv, bang('ĐỔI QUA CỤC NÀY!', 92, 'dam', 'trang', 860, seed=51), 530, 350, vao(b, 13.3, .5), -3, n=n, tag=1)
    for i, (s, c, x, y, b0) in enumerate((('GỌN', 'vang', 250, 560, 15), ('NHẸ', 'trang', 850, 600, 15.5), ('SẠCH NHÀ', 'hong', 820, 480, 16))):
        dan(cv, bang(s, 64, c, 'den', 420, seed=52 + i), x, y, vao(b, b0, .4), (-8, 7, -4)[i], n=n, tag=2 + i)
    return cv


def buoc(n, b, b0, so, chu, f, mau, seed, kieu='xe'):
    cv = ve_nen(n, mau, 'o'); u = b - b0
    dan(cv, the(f, 860, 1080, kieu, 22, seed, 1 + .05 * u + dap(b, .03)), 540, 1030, 1.2 - .2 * ra(u * 2), (-2, 2)[so % 2], n=n)
    dan(cv, tem(str(so), 96, 'do'), 180, 360, vao(b, b0, .5), -10, n=n, tag=3)
    dan(cv, bang(chu, 92, 'trang', 'dam', 680, seed=seed + 1), 600, 360, vao(b, b0 + .25, .5), 2, n=n, tag=1)
    return cv


def vel(u, a, b_):             # 0..1 → vận tốc kiểu CapCut: chậm – vọt – chậm
    return a + (b_ - a) * (.5 - .5 * math.cos(math.pi * kep(u)) if u < 1 else 1)


def s_b1(n, b):                # 17–21 bóc vỏ, thả vào chậu (clip thật)
    u = (b - 17) / 4
    return buoc(n, b, 17, 1, 'BÓC VỎ,|BỎ VÀO CHẬU', khung(C('c00', 0, 2.4, 720, C00), vel(u, 0, 2.2)), 'kem', 61)


def s_b2(n, b):                # 21–25 đổ nước (clip thật)
    u = (b - 21) / 4
    return buoc(n, b, 21, 2, 'ĐỔ NƯỚC VÀO', khung(C('c00', 2.3, 1.5, 720, 'crop=620:870:100:190'), vel(u, 0, 1.4)), 'troi', 71)


LUOI = [('c20', 2.0), ('c14', 2.4), ('c24', 2.5), ('c39', 4.6)]
LUOI2 = [('c39', 5.8), ('c20', 4.0), ('c14', 3.4), ('c48', .8)]


def s_luoi(n, b):              # 25–33 lưới 4 ảnh rơi theo nhịp, rồi lật từng ô
    cv = ve_nen(n, 'kem', 'cham'); u = b - 25
    o = [(290, 740), (795, 755), (285, 1300), (790, 1315)]
    for i in range(4):
        k = kep((u - i * .5) / .45)
        if u >= i * .5:
            ma, a = LUOI[i]
            lat = kep((u - 4 - i * .75) / .5)
            if lat > .5: ma, a = LUOI2[i]
            f = khung(C(ma, a, 4.2, 540), max(0, u - i * .5) * .5 if lat <= .5 else max(0, u - 4) * .4)
            t_ = the(f, 470, 520, 'xe', 14, 80 + i, 1.02 + dap(b, .04))
            sx = abs(math.cos(lat * math.pi)) if 0 < lat < 1 else 1
            if sx < .99: t_ = cv2.resize(t_, (max(4, int(t_.shape[1] * sx)), t_.shape[0]))
            dan(cv, t_, o[i][0], o[i][1], 1.9 - .9 * ra(k), (-4, 3, 3, -4)[i] + 14 * (1 - ra(k)), n=n, tag=i)
    if b < 29: dan(cv, bang('CHO NÓ|UỐNG NƯỚC!', 100, 'troi', 'dam', 860, seed=90), 530, 310, vao(b, 25.05, .5), -2, n=n, tag=6)
    else: dan(cv, bang('RỒI CHỜ XEM…', 100, 'do', 'trang', 860, seed=91), 530, 345, vao(b, 29, .5), 2, n=n, tag=7)
    return cv


def s_cho(n, b):               # 33–41 khoảng lặng: đồng hồ giấy
    u = kep((b - 33) / 8); q = u ** 1.5
    cv = ve_nen(n, 'dam', 'o')
    cx, cy, R = 540, 930, 410
    cv2.circle(cv, (cx + 10, cy + 16), R + 62, (8, 34, 20), -1, cv2.LINE_AA)
    cv2.circle(cv, (cx, cy), R + 60, rgb('kem'), -1, cv2.LINE_AA)
    # cung thời gian: 15 phút = trọn vòng
    cv2.ellipse(cv, (cx, cy), (R + 42, R + 42), 0, -90, -90 + 360 * q, rgb('do'), 30, cv2.LINE_AA)
    for i in range(15):
        a = i / 15 * 2 * math.pi - math.pi / 2
        cv2.circle(cv, (int(cx + (R + 42) * math.cos(a)), int(cy + (R + 42) * math.sin(a))), 7, rgb('dam'), -1, cv2.LINE_AA)
    f = khung(C('c00', 5.0, 3.8, 720, C00), u * 3.7)          # THẬT: viên ngấm nước, phồng lên
    dan(cv, the(f, 2 * R, 2 * R, 'tron', 4, 1, 1.12 + .10 * u), cx, cy, 1, 0, n=n, rung=.5)
    a = q * 2 * math.pi - math.pi / 2
    dan(cv, tem('•', 34, 'do'), cx + (R + 42) * math.cos(a), cy + (R + 42) * math.sin(a), 1, 0)
    ph = 15 if u > .94 else int(q * 15 + .02)
    dan(cv, bang(f'{ph:02d} PHÚT', 110, 'vang', 'den', 600, seed=95), 540, 1480, 1 + (.05 if (b % 1) < .3 else 0), 0, n=n, rung=.6)
    dan(cv, bang('CHỜ 10–15 PHÚT', 96, 'trang', 'dam', 860, seed=96), 530, 340, vao(b, 33.1, .6), -2, n=n, rung=.7, tag=1)
    if b >= 38:
        i = int(b - 38)
        if i < 3:
            dan(cv, tem(str(3 - i), 190, ('troi', 'vang', 'do')[i]), cx, cy, 1.9 - .9 * ra((b - 38 - i) / .35), 0, mo=kep(2.6 - 2.2 * ((b - 38) % 1), 0, 1))
    if b > 37:                  # dồn: máy đẩy vào và rung
        v = (b - 37) / 4
        cv = may(cv, 1 + .16 * v * v, 7 * v * math.sin(n * 2.9), 7 * v * math.cos(n * 3.7))
    return cv


def s_no(n, b):                # 41–45 DROP 2: nở bung
    cv = ve_nen(n, 'vang', 'tron'); tia(cv, n, '#FF8A2B', 540, 960, 18, .03)
    u = b - 41
    s = (.30 + .66 * bat(u / .55)) * (1 + dap(b, .10))
    dan(cv, vat('thau', 860, 20), 540, 1010, s, -14 + 10 * ra(u / 1.2) + 3 * math.sin(b * math.pi), n=n)
    if b < 43:
        dan(cv, bang('NỞ BUNG!', 170, 'do', 'trang', 900, seed=101), 530, 370, (2.2 - 1.2 * ra(u / .3)), -4, n=n, tag=1)
    else:
        dan(cv, bang('1 VIÊN RA|4–5 KG GIÁ THỂ', 108, 'dam', 'trang', 900, seed=102), 530, 360, (1.8 - .8 * ra((b - 43) / .3)), 2, n=n, tag=1)
    phao(cv, u * P, 3, 110, 540, 1000, 1900)
    phao(cv, (b - 43) * P, 4, 70, 540, 700, 1500)
    return cv


def s_truocsau(n, b):          # 45–49 mép giấy rách trượt: khô → tơi (cùng một chậu thật)
    u = b - 45
    A = phu(khung(C('c00', .2, .6, 720, C00), .1), W, 1300, 1.0); B_ = phu(khung(C('c00', 12.0, 1.4, 720, C00), u * .3), W, 1300, 1.0)
    cv = ve_nen(n, 'kem', 'o'); y0 = 420
    if u < .7: e = 1
    elif u < 2.2: e = 1 - muot((u - .7) / 1.2)
    elif u < 3: e = .62 * muot((u - 2.2) / .5)
    else: e = .62 * (1 - muot((u - 3) / .5))
    x = e * (W + 120) - 60 + mep_rach(1300, 16, 5 + (n // 5) % 3)
    xx = np.arange(W)[None]
    m = xx < x[:, None]
    img = np.where(m[..., None], A, B_); img[np.abs(xx - x[:, None]) < 11] = 252
    cv[y0:y0 + 1300] = img
    cv[y0 - 8:y0] = 252; cv[y0 + 1300:y0 + 1308] = 252
    if e > .3: dan(cv, bang('KHÔ', 90, 'nau', 'trang', 400, seed=111), 230, 560, 1, -5, n=n, tag=1)
    if e < .7: dan(cv, bang('SAU NGÂM', 90, 'xanh', 'trang', 520, seed=112), 740, 560, vao(b, 46.2, .4), 4, n=n, tag=2)
    dan(cv, bang('TƠI – SẠCH – GIỮ ẨM', 92, 'dam', 'trang', 900, seed=113), 530, 330, vao(b, 45.2, .5), -2, n=n, tag=3)
    return cv


def phim(n, b, b0, ma, a, dai, crop, chu, mau, seed, stick=None):
    u = (b - b0) / 2
    f = khung(C(ma, a, dai + .4, 720, crop), vel(u, 0, dai))
    cv = phu(f, W, H, 1.02 + .10 * u + dap(b, .04))
    # khung giấy xé quanh mép
    k = _khung_giay(mau)
    al = k[..., 3:].astype(np.float32) / 255
    cv = (cv * (1 - al) + k[..., :3] * al).astype(np.uint8)
    if stick: dan(cv, vat(stick, 430), 800, 1330, vao(b, b0 + .5, .5), 8 * math.sin(b * math.pi), n=n, tag=4)
    dan(cv, bang(chu, 116, 'trang', 'dam', 860, seed=seed), 530, 370, 1.7 - .7 * ra((b - b0) / .35), (-3, 3)[seed % 2], n=n, tag=1)
    return cv


@functools.lru_cache(None)
def _khung_giay(mau):
    L, R = 58 + mep_rach(H, 18, 3), W - 58 + mep_rach(H, 18, 4)
    Tt, Bb = 120 + mep_rach(W, 18, 5), H - 120 + mep_rach(W, 18, 6)
    xx, yy = np.arange(W)[None], np.arange(H)[:, None]
    def ngoai(d): return (xx < L[:, None] - d) | (xx > R[:, None] + d) | (yy < Tt[None] - d) | (yy > Bb[None] + d)
    im = np.zeros((H, W, 4), np.uint8)
    im[ngoai(0)] = (252, 252, 250, 255)
    m = ngoai(13); im[m, :3] = nen(mau, 'cham')[:H, :W][m]
    return im


def s_rau(n, b): return phim(n, b, 49, 'c00', 33.0, 3.2, C00, 'TRỒNG RAU', 'xanh', 121)
def s_hoa(n, b): return phim(n, b, 51, 'c38', 1.6, 3.0, '', 'CÂY CẢNH', 'hong', 122)
def s_uom(n, b): return phim(n, b, 53, 'c21', 2.4, 5.5, '', 'ƯƠM CÂY CON', 'troi', 123)


CHONG = [(0, 0), (1, 0), (2, 0), (3, 0), (.5, 1), (1.5, 1), (2.5, 1), (1, 2), (2, 2), (1.5, 3)]


def s_combo(n, b):             # 55–60 mười viên rơi thành kim tự tháp
    cv = ve_nen(n, 'kem', 'o'); u = b - 55
    dem = 0
    for i, (cx, r) in enumerate(CHONG):
        b0 = i * .3
        if u < b0: continue
        dem += 1
        k = kep((u - b0) / .3); y = 1320 - r * 165 - 1100 * (1 - k * k)
        sq = 1 - .10 * math.sin(math.pi * kep((u - b0 - .3) / .3))
        sp = vat('vien', 250, 9)
        dan(cv, sp, 540 + (cx - 1.5) * 232, y + (1 - sq) * 60, sq, (-2, 2, -1)[i % 3], n=n, rung=.6, tag=i)
    if dem: dan(cv, tem(f'x{dem}', 120, 'do'), 880, 720, 1 + .2 * math.exp(-9 * ((u % .3) if u < 3 else 1)), 10, n=n, tag=2)
    if b < 58: dan(cv, bang('LẤY COMBO 10', 112, 'vang', 'den', 860, seed=131), 530, 370, vao(b, 55.05, .5), -3, n=n, tag=1)
    else: dan(cv, bang('COMBO 10 =|50–60 LÍT GIÁ THỂ', 100, 'dam', 'trang', 900, seed=132), 530, 380, 1.7 - .7 * ra((b - 58) / .35), 2, n=n, tag=1)
    return cv


def s_gia(n, b):               # 60–64.5 GIÁ
    cv = ve_nen(n, 'do', 'cham'); tia(cv, n, '#F2664F', 540, 800, 18, .02)
    u = b - 60
    dan(cv, vat('thau', 640, 18), 600, 1440 + 900 * (1 - bat(u / .7)), 1.05 * (1 + dap(b, .03)), 1.5 * math.sin(b * math.pi), n=n)   # THẬT: thau xơ đã nở
    dan(cv, vat('vien', 330, 10), 250, 1230 + 900 * (1 - bat((u - .15) / .7)), 1 + dap(b, .05), -14, n=n, tag=5)
    phao(cv, (b - 60.5) * P, 8, 80, 540, 560, 1600)
    dan(cv, bang('MUA COMBO 10', 84, 'trang', 'den', 760, seed=141), 530, 265, vao(b, 60.1, .4), -2, n=n, tag=1)
    dan(cv, bang('CHƯA TỚI|10K', 160, 'vang', 'den', 900, seed=142), 535, 540, (2.2 - 1.2 * ra((b - 60.5) / .3) if b >= 60.5 else 0) * (1 + dap(b, .04)), -3, n=n, tag=2)
    dan(cv, bang('MỖI VIÊN', 100, 'dam', 'trang', 600, seed=143), 700, 785, vao(b, 61.2, .4), 4, n=n, tag=3)
    return cv


def s_cta(n, b):               # 64.5–hết  kêu gọi
    cv = ve_nen(n, 'xanh', 'cham'); tia(cv, n, '#46B868', 540, 900, 16, .02)
    dan(cv, bang('BẠN ĐOÁN ĐÚNG CHỨ?', 78, 'trang', 'den', 860, seed=151), 530, 330, 1 + dap(b, .04), -2, n=n, tag=1)
    dan(cv, vat('cay2', 520, 18), 640, 800, (.4 + .6 * bat((b - 64.6) / .7)) * (1 + dap(b, .06)), 4 * math.sin(b * math.pi), n=n)
    dan(cv, vat('vien', 380, 12), 270, 960, vao(b, 65, .5), -10, n=n, tag=4)
    dan(cv, bang('BẤM GIỎ HÀNG|XEM GIÁ SALE', 104, 'vang', 'den', 860, seed=152), 530, 1235, (2 - ra((b - 65) / .35) if b >= 65 else 0) * (1 + dap(b, .05)), 2, n=n, tag=2)
    if b > 65.6: net(cv, p_muiten(560, 1400, 200, 1580, -70), (b - 65.6) / .8, 'do', 24, n)
    return cv


CANH = [(-1, s_do), (7, s_la), (9, s_bao), (11, s_bi), (13, s_nhe), (17, s_b1), (21, s_b2), (25, s_luoi), (33, s_cho),
        (41, s_no), (45, s_truocsau), (49, s_rau), (51, s_hoa), (53, s_uom), (55, s_combo), (60, s_gia), (64.5, s_cta)]
CHUYEN = {7: lambda a, b, p: xe_trang(a, b, p, 'doc', 3), 9: lambda a, b, p: hat_quet(a, b, p, -1),
          11: lambda a, b, p: hat_quet(a, b, p, 0, -1), 13: lambda a, b, p: duc_lo(a, b, p, 540, 1000),
          17: lambda a, b, p: xe_trang(a, b, p, 'ngang', 9), 21: lambda a, b, p: hat_quet(a, b, p, 1),
          25: lambda a, b, p: xe_trang(a, b, p, 'doc', 12), 33: lambda a, b, p: duc_lo(a, b, p, 540, 930),
          41: lambda a, b, p: duc_lo(a, b, p * 1.6, 540, 930, 8), 45: lambda a, b, p: xe_trang(a, b, p, 'ngang', 15),
          49: lambda a, b, p: hat_quet(a, b, p, -1), 51: lambda a, b, p: hat_quet(a, b, p, -1),
          53: lambda a, b, p: hat_quet(a, b, p, -1), 55: lambda a, b, p: xe_trang(a, b, p, 'doc', 18),
          60: lambda a, b, p: duc_lo(a, b, p, 540, 700, 11), 64.5: lambda a, b, p: xe_trang(a, b, p, 'ngang', 21)}
CU_DAP = {5: 1.3, 13: .7, 41: 1.8, 43: .9, 60.5: 1.3}     # nhịp có cú rung máy


@functools.lru_cache(None)
def logo():
    im = Image.open(os.path.join(os.path.dirname(ROOT), 'kho-tai-nguyen/logo/xanh-dua-logo_khong-nen.png')).convert('RGBA')
    im = im.resize((170, round(im.height * 170 / im.width)), Image.LANCZOS)
    return vien_trang(np.array(im), 5)


def ve(n):
    b = (n / FPS - PHA) / P
    i = max(k for k, (b0, _) in enumerate(CANH) if b >= b0 - 1e-6 or k == 0)
    b0, f = CANH[i]
    cv = f(n, b)
    D = .75                     # chuyển cảnh bắt đầu đúng nhịp, dài 3/4 nhịp
    if b0 in CHUYEN and b - b0 < D:
        p = (b - b0) / D
        n0 = math.ceil(T(b0) * FPS) - 1
        cu = CANH[i - 1][1](n0, (n0 / FPS - PHA) / P)
        cv = CHUYEN[b0](cu, cv, p)
    for k, v in CU_DAP.items():
        d = b - k
        if 0 <= d < 1.2:
            e = v * math.exp(-4 * d)
            cv = may(cv, 1 + .10 * e, 34 * e * math.sin(n * 2.7), 34 * e * math.cos(n * 3.3), 2 * e * math.sin(n * 1.9))
    return dan(cv, logo(), 920, 1760, 1, 0)


# ---------------- âm thanh: nhạc + SFX tự tổng hợp ----------------
def am_thanh(out):
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
    SR = 48000; r = np.random.default_rng(5)
    L = int(TONG * SR); sfx = np.zeros(L + SR * 3)

    def loc(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def dat(x, t, v):
        i = int(t * SR); o = max(0, -i); x = x[o:]; i = max(0, i); sfx[i:i + len(x)] += x * v
    def env(d, a=.005, k=6): t = np.arange(int(d * SR)) / SR; return np.minimum(t / a, 1) * np.exp(-k * t / d)
    def nh(d): return r.normal(0, 1, int(d * SR))
    def xe(): e = env(.42, .02, 3); g = (r.random(len(e) // 300 + 2) ** 2).repeat(300)[:len(e)]; return loc(nh(.42)[:len(e)], 1500, 9000) * e * (.3 + g) * .9
    def bop(f=520): t = np.arange(int(.11 * SR)) / SR; return np.sin(2 * np.pi * (f * t + 2600 * t * t)) * env(.11, .003, 5) * .7
    def vut(): d = .3; e = np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2; return loc(nh(d), 500, 5000) * e * .8
    def dong(): t = np.arange(int(.35 * SR)) / SR; return (np.sin(2 * np.pi * (55 * t + 45 * (1 - np.exp(-18 * t)) / 18 * 2)) * np.exp(-9 * t) + loc(nh(.35), 300, 3000) * np.exp(-45 * t) * .6)
    def tik(f=2400): return loc(nh(.05), f * .7, f * 1.4) * env(.05, .001, 9) * 2
    def ding(): t = np.arange(int(.9 * SR)) / SR; return sum(np.sin(2 * np.pi * q * t) * a for q, a in ((1318, .5), (1976, .4), (2637, .25))) * np.exp(-5 * t) * .6
    def sai(): t = np.arange(int(.22 * SR)) / SR; return np.sign(np.sin(2 * np.pi * 150 * t)) * env(.22, .004, 3) * .25
    def nuoc(d): e = np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** .6; return loc(nh(d), 900, 6500) * e * (.6 + .4 * np.sin(2 * np.pi * 11 * np.arange(len(e)) / SR) ** 2) * .5
    def dang(d): t = np.arange(int(d * SR)) / SR; x = t / d; return loc(nh(d), 1000, 8000) * x ** 2.5 * .7 + np.sin(2 * np.pi * (200 * t + 500 * t * t / d)) * x ** 2 * .25

    for b in (1, 2, 3): dat(bop(480 + 90 * b), T(b), .5)
    dat(dong(), T(5), .6); dat(sai(), T(5), .5); dat(sai(), T(5.5), .5); dat(ding(), T(6), .6); dat(dong(), T(6), .5)
    for b in (7, 17, 25, 45, 55, 64.5): dat(xe(), T(b) - .03, .55)
    for b in (9, 11, 21, 49, 51, 53): dat(vut(), T(b) - .06, .55)
    for b in (13, 33, 60): dat(xe(), T(b), .4); dat(vut(), T(b) - .05, .4)
    for b in (15, 15.5, 16, 17.25, 21.25): dat(bop(600), T(b), .4)
    dat(nuoc(1.6), T(21.2), .42)
    for b in (25, 25.5, 26, 26.5): dat(dong(), T(b), .22); dat(bop(700), T(b), .3)
    for k in range(4): dat(vut(), T(29 + .75 * k), .35)
    b = 33.0
    while b < 41: dat(tik(2400 if int(b * 2) % 2 else 1800), T(b), .55); b += .5 if b < 37 else .25
    for k in range(3): dat(bop(400 + 120 * k), T(38 + k), .6)
    dat(dang(T(41) - T(37)), T(37), .5)
    dat(dong(), T(41), .9); dat(xe(), T(41), .6); dat(dong(), T(43), .5)
    for b in (45.7, 47.2, 48): dat(vut(), T(b), .35)
    for k in range(10): dat(dong(), T(55 + .3 * k + .3), .16); dat(tik(900), T(55 + .3 * k + .3), .5)
    dat(dong(), T(60.5), .8); dat(ding(), T(60.5), .7); dat(bop(700), T(61.2), .4); dat(dong(), T(65), .4); dat(ding(), T(65.6), .35)
    sfx = np.clip(sfx[:L], -1.2, 1.2) * .55
    w = out + '.sfx.wav'; wavfile.write(w, SR, (np.clip(sfx, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', NHAC, '-i', w, '-filter_complex',
                    f'[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TONG},volume=0.8,afade=t=out:st={TONG - .5}:d=0.5[m];'
                    '[1:a]aformat=channel_layouts=stereo[s];[m][s]amix=inputs=2:duration=first:normalize=0,'
                    'loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.82:level=disabled[a]',
                    '-map', '[a]', '-c:a', 'pcm_s16le', out], check=True)


def doan(a):
    i0, i1, f = a
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '2', f], stdin=subprocess.PIPE)
    for n in range(i0, i1): p.stdin.write(ve(n).tobytes())
    p.stdin.close(); assert p.wait() == 0
    return f


def main():
    tmp = tempfile.mkdtemp(prefix='giay_'); K = 24
    ds = [(N * k // K, N * (k + 1) // K, f'{tmp}/{k:02d}.mp4') for k in range(K)]
    with Pool(8, maxtasksperchild=1) as p: fs = p.map(doan, ds, chunksize=1)
    open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{f}'\n" for f in fs))
    am_thanh(f'{tmp}/a.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(TONG), '-movflags', '+faststart', OUT], check=True)
    import shutil; shutil.rmtree(tmp)
    print(OUT)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'anh':
        def mot(t): cv2.imwrite(f'{sys.argv[2]}/f{float(t):05.2f}.jpg', cv2.resize(ve(int(float(t) * FPS))[..., ::-1], (360, 640), interpolation=cv2.INTER_AREA))
        with Pool(6) as p: p.map(mot, sys.argv[3:], chunksize=1)
    else: main()
