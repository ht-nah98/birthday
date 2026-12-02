#!/usr/bin/env python3
"""Bản G — "Mẹ ơi, rau ở đâu ra?" · nhật ký 30 ngày, kiểu máy ảnh phim.

  python3 tools/ban_G.py              dựng → out/XanhDua_G_nhat-ky-30-ngay_v02.mp4
  python3 tools/ban_G.py anh DIR t…   xuất khung kiểm tra

Mỗi đoạn = (bắt đầu, nguồn, các mốc [(giây ra, giây nguồn)…]) → tua theo đường cong (velocity / slow-mo).
Ranh giới đoạn đặt theo nhịp nhạc qua NHIP (bpm, pha); đổi nhạc thì sửa NHAC + NHIP rồi dựng lại.
"""
import json, math, os, subprocess, sys, tempfile, functools
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from giay_fx import W, H, FPS, ROOT, kep, muot, ra, clip, phu, vien_trang, dan  # noqa
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

KHO = json.load(open(os.path.join(ROOT, 'tools/kho.json')))
OUT = os.path.join(ROOT, 'out/XanhDua_G_nhat-ky-30-ngay_v02.mp4')
CFG = json.load(open(os.path.join(ROOT, 'tools/ban_G_nhac.json')))
NHAC, BPM, PHA, VAO = os.path.join(ROOT, CFG['file']), CFG['bpm'], CFG['pha'], CFG.get('vao', 0.0)
P = 60 / BPM
B = lambda b: PHA + b * P          # nhịp → giây
F_TAY = os.path.join(ROOT, 'nguon/font/DancingScript.ttf')
F_SO = '/usr/share/fonts/truetype/noto/NotoSansMono-CondensedBold.ttf'
F_TO = os.path.join(ROOT, 'nguon/font/DelaGothicOne-Regular.ttf')
C00 = 'crop=720:1010:0:125'


# ---------------- kịch bản (đơn vị: nhịp) ----------------
# (nhịp bắt đầu, mã, crop, [(nhịp tương đối, giây nguồn), …], ngày, chữ)
D = [
    (0,  'vai03', '', [(0, 2.3), (6, 6.6)], None, None),
    (6,  'c00', C00, [(0, 0.2), (1.5, 1.6), (3, 3.2)], 0, None),          # bóc vỏ → đổ nước (thật)
    (9,  'c00', C00, [(0, 5.0), (3, 8.8)], 0, None),                    # THẬT: viên ngấm nước, nở phồng, xới
    (12, 'c00', C00, [(0, 11.0), (1.5, 13.6)], 0, None),                # THẬT: đất tơi sau khi nở
    (13.5, 'that05', '', [(0, 0), (1.5, 1)], 0, None),                  # ẢNH THẬT: thau xơ dừa đã nở
    (15, 'vai04', '', [(0, 1.0), (5, 5.6)], 1, None),
    (20, 'vai07', '', [(0, 0.4), (4, 6.8)], 1, None),
    (24, 'vai05', '', [(0, 1.6), (4, 5.4)], 7, None),
    (28, 'vai07', '', [(0, 9.0), (4, 13.6)], 7, None),
    (32, 'vai05', '', [(0, 8.1), (6, 9.95)], 7, None),                    # cận mầm, slow-mo
    (38, 'vai07', '', [(0, 16.4), (2, 19.4)], 12, None),                  # dồn nhanh
    (40, 'vai07', '', [(0, 20.2), (2, 23.6)], 15, None),
    (42, 'vai07', '', [(0, 24.3), (2, 27.6)], 20, None),
    (44, 'vai07', '', [(0, 28.2), (2, 31.8)], 25, None),
    (46, 'vai07', '', [(0, 32.2), (5, 39.6)], 30, None),
    (51, 'vai06', '', [(0, 0.3), (5, 4.6)], 30, None),
    (56, 'vai04', '', [(0, 6.6), (3, 9.6)], 30, None),
    (59, 'vai06', '', [(0, 5.6), (5, 9.9)], 30, None),
    (64, 'CTA', '', [], None, None),
]
HET = 74                                     # nhịp kết thúc (93 BPM → ~48 s)
CTA0 = 64
CHU = [  # (nhịp từ, nhịp đến, chữ, y, cỡ)
    (0.0, 5.7, 'Mẹ ơi, mình tự trồng|rau được không?', 470, 92),
    (6.3, 11.8, 'Bắt đầu từ|1 viên xơ dừa', 1080, 104),
    (12.0, 14.8, '1 viên nở ra|4–5 kg giá thể', 1080, 100),
    (15.8, 23.7, 'Gieo hạt cùng con', 1150, 104),
    (24.8, 31.7, 'Tưới nước mỗi sáng', 1150, 100),
    (32.4, 37.7, 'Mầm lên rồi!', 1130, 130),
    (38.3, 45.8, 'Lớn từng ngày…', 1150, 110),
    (47.0, 55.7, 'Rau sạch|nhà mình trồng', 1080, 110),
    (56.5, 63.7, 'Cả nhà ăn rau|con tự trồng', 1080, 104),
]
CHUYEN_SANG = {6, 15, 24, 38, 46, 64}         # đổi "chương": vệt sáng cháy phim
DOI_NGAY = {6: 0, 15: 1, 24: 7, 38: 12, 40: 15, 42: 20, 44: 25, 46: 30}


def _tm(d, b):
    """Giây nguồn tại nhịp tương đối b (nội suy mượt từng khúc)."""
    k = d[3]
    if b <= k[0][0]: return k[0][1]
    for (b0, s0), (b1, s1) in zip(k, k[1:]):
        if b <= b1:
            u = (b - b0) / (b1 - b0)
            return s0 + (s1 - s0) * u
    return k[-1][1]


# ---------------- màu phim ----------------
_LUT = None


def lut():
    global _LUT
    if _LUT is None:
        x = np.arange(256) / 255.
        def cong(x, lo, hi, g): return lo + (hi - lo) * x ** g
        r = cong(x, .06, .98, .92); g = cong(x, .05, .95, .97); b = cong(x, .08, .86, 1.05)
        s = x * x * (3 - 2 * x); r = r * .75 + s * .25 * .98; g = g * .8 + s * .2 * .95; b = b * .85 + s * .15 * .85
        _LUT = np.stack([r, g, b], 1).clip(0, 1) * 255
    return _LUT


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_VIG = (1 - .38 * (((_xx - W / 2) / (W * .72)) ** 2 + ((_yy - H / 2) / (H * .70)) ** 2)).clip(.45, 1)[..., None]


@functools.lru_cache(None)
def _hat(k):
    r = np.random.default_rng(k)
    g = r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), .7), (W, H), interpolation=cv2.INTER_LINEAR)
    return g[..., None] * 9


def mau_phim(im, n, sang=0.):
    L = lut()
    a = np.empty_like(im, np.float32)
    for c in range(3): a[..., c] = L[im[..., c], c]
    g = a.mean(2, keepdims=True); a = g + (a - g) * .92
    a = a * _VIG + _hat(n % 12)
    if sang > 0:                                     # vệt sáng cháy phim (cam → trắng)
        cx = W * (.15 + .9 * sang); m = np.exp(-(((_xx - cx) / (W * .45)) ** 2 + ((_yy - H * .35) / (H * .55)) ** 2))[..., None]
        k = math.sin(math.pi * sang)
        a = a + m * k * np.array([255, 140, 40], np.float32) * 1.3 + k * k * 60
    return a.clip(0, 255).astype(np.uint8)


def ro_sang(im, n):
    """Light leak trôi nhẹ thường trực ở mép trái-trên."""
    t = n / FPS
    cx, cy = -120 + 80 * math.sin(t * .4), 260 + 120 * math.sin(t * .27)
    m = np.exp(-(((_xx - cx) / 520) ** 2 + ((_yy - cy) / 700) ** 2))[..., None] * (.22 + .08 * math.sin(t * 1.3))
    return np.clip(im + m * np.array([255, 150, 60], np.float32), 0, 255).astype(np.uint8)


# ---------------- chữ ----------------
@functools.lru_cache(None)
def chu_tay(s, co):
    """Chữ viết tay trắng, bóng mềm. Trả RGBA float premultiplied + mảng x bắt đầu của mỗi dòng."""
    f = ImageFont.truetype(F_TAY, co); f.set_variation_by_axes([700])
    dong = s.split('|'); lh = int(co * 1.18)
    w = int(max(f.getlength(x) for x in dong)) + 80; h = lh * len(dong) + 60
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    for i, x in enumerate(dong): d.text((w / 2, 30 + lh * (i + .5)), x, font=f, fill=255, anchor='mm')
    a = np.array(im, np.float32) / 255
    bong = cv2.GaussianBlur(np.roll(np.roll(a, 4, 0), 3, 1), (0, 0), 6) * .75
    al = a + bong * (1 - a)
    rgb = np.dstack([a * 255 + (1 - a) * 0] * 3) * 1.0
    col = np.dstack([a * 255, a * 250, a * 240])
    return np.dstack([col, al * 255]).astype(np.float32)


def ve_chu(cv, s, co, y, p):
    """p: 0→1 quá trình 'viết' (lộ dần trái → phải), 1→2 mờ đi."""
    sp = chu_tay(s, co).copy()
    h, w = sp.shape[:2]
    if p < 1:
        q = muot(p) * (w + 120) - 60
        m = np.clip((q - np.arange(w)) / 60, 0, 1)[None, :, None]
        sp *= m
    else:
        sp *= max(0, 2 - p)
    return dan(cv, sp, W / 2, y, 1, 0)


@functools.lru_cache(None)
def _so(s, glow):
    f = ImageFont.truetype(F_SO, 66)
    w = int(f.getlength(s)) + 60; h = 110
    im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((30, 18), s, font=f, fill=255)
    a = np.array(im, np.float32) / 255
    g = cv2.GaussianBlur(a, (0, 0), 7) * glow
    al = np.clip(a + g, 0, 1)
    col = np.dstack([np.full_like(a, 255), 150 + 70 * a, 50 + 60 * a])
    return np.dstack([col * al[..., None] / np.maximum(al, 1e-3)[..., None] * al[..., None], al * 255]).astype(np.float32)


def tem_ngay(cv, ngay, cu, p):
    """Tem ngày cam kiểu máy ảnh film, góc trên phải; số lăn từ `cu` sang `ngay` (p 0→1)."""
    if ngay is None: return cv
    nhan = _so('NGÀY', 1.0)
    dan(cv, nhan, 730, 300, 1.0, 0)
    x0 = 895
    if cu is None or p >= 1:
        return dan(cv, _so(f'{ngay:02d}', 1.2), x0, 300, 1.35, 0)
    q = muot(p)
    a, b = _so(f'{cu:02d}', 1.2), _so(f'{ngay:02d}', 1.2)
    y = 300
    sub = np.zeros((130, b.shape[1], 4), np.float32)
    cv2 = __import__('cv2')
    out = cv.copy()
    dan(out, a, x0, y - 80 * q, 1.35, 0, mo=1 - q)
    dan(out, b, x0, y + 80 * (1 - q), 1.35, 0, mo=q)
    cv[:] = out
    return cv


# ---------------- khung ----------------
def doan_tai(b):
    i = max(k for k, d in enumerate(D) if b >= d[0] or k == 0)
    return i, D[i]


@functools.lru_cache(None)
def _anh(p):
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]; k = 540 / w
    return cv2.resize(im, (540, round(h * k)), interpolation=cv2.INTER_AREA)


def nguon(d, b):
    """Chỉ nạp đúng khúc nguồn của đoạn này (không nạp cả clip) để tiết kiệm RAM."""
    ma, crop = d[1], d[2]
    if KHO[ma].lower().endswith(('.jpg', '.png')):          # ảnh tĩnh: đẩy máy chậm (phu zoom theo thời gian ở ve)
        return _anh(KHO[ma])
    s = _tm(d, b - d[0])
    a0 = max(0, min(k[1] for k in d[3]) - .1); a1 = max(k[1] for k in d[3]) + .2
    c = clip(KHO[ma], round(a0, 2), round(a1 - a0, 2), 540, crop)
    x = kep((s - a0) * 30, 0, len(c) - 1.001); i = int(x); f = x - i
    return (c[i].astype(np.float32) * (1 - f) + c[min(i + 1, len(c) - 1)] * f).astype(np.uint8)


def ngay_tai(b):
    cu, now, b0 = None, None, None
    for k in sorted(DOI_NGAY):
        if b >= k: cu, now, b0 = now, DOI_NGAY[k], k
    return now, cu, b0


@functools.lru_cache(None)
def _cta_nen():
    c = clip(KHO['vthat01'], 0.2, 1.2, 720)
    f = phu(c[10], W, H, 1.1)
    return cv2.GaussianBlur(f, (0, 0), 18)


@functools.lru_cache(None)
def _polaroid():
    im = cv2.cvtColor(cv2.imread(os.path.join(os.path.dirname(ROOT), 'kho-tai-nguyen/anh-that/that01_tay-cam-vien_vuon-cay.jpg')), cv2.COLOR_BGR2RGB)
    a = phu(im, 600, 640, 1.0)
    a = mau_phim(cv2.resize(a, (W, H))[:H, :W], 0)[:H, :W]
    a = cv2.resize(a, (600, 640))
    p = np.full((640 + 40 + 170, 600 + 80, 3), 250, np.uint8); p[40:680, 40:640] = a
    al = np.full(p.shape[:2], 255, np.uint8)
    return vien_trang(np.dstack([p, al]), 0)


@functools.lru_cache(None)
def _cta_chu(s, co, mau, font='tay'):
    f = ImageFont.truetype(F_TAY if font == 'tay' else F_TO, co)
    if font == 'tay': f.set_variation_by_axes([700])
    w = int(f.getlength(s)) + 60; h = int(co * 1.6)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((w / 2, h / 2), s, font=f, fill=mau, anchor='mm')
    a = np.array(im).astype(np.float32); al = a[..., 3:] / 255
    sh = cv2.GaussianBlur(al[..., 0], (0, 0), 5) * .6
    oa = al[..., 0] + sh * (1 - al[..., 0])
    return np.dstack([a[..., :3] * al, oa * 255]).astype(np.float32)


def cta(n, b):
    u = b - CTA0
    cv = mau_phim(_cta_nen(), n)
    cv = (cv * .62).astype(np.uint8)
    s = .85 + .15 * ra(u / 1.5)
    dan(cv, _polaroid(), 540, 760 + 40 * (1 - ra(u / 1.5)), s, -4 + 2 * ra(u / 1.5), mo=kep(u / .6))
    dan(cv, _cta_chu('Xanh Dừa · viên nén xơ dừa', 64, (60, 40, 20), 'tay'), 540, 1150, s * .95, -4 + 2 * ra(u / 1.5), mo=kep(u / .6))
    if u > 2:
        k = .9 + .1 * ra((u - 2) / .6); m = kep((u - 2) / .4)
        dan(cv, _cta_chu('MUA COMBO 10', 50, (255, 255, 255), 'to'), 540, 1250, k, 0, mo=m)
        dan(cv, _cta_chu('CHƯA TỚI 10K/VIÊN', 64, (255, 214, 90), 'to'), 540, 1335, k, 0, mo=m)
    if u > 4: dan(cv, _cta_chu('Bấm giỏ hàng nhé 👇'.replace(' 👇', ''), 96, (255, 255, 255), 'tay'), 540, 1460, 1, 0, mo=kep((u - 4) / .4))
    if u > 4.5:
        p = kep((u - 4.5) / 1.2)
        pts = np.array([[640, 1530], [560, 1600], [430, 1640], [300, 1665]], np.float32)
        t = np.linspace(0, 1, 40)
        cur = np.stack([np.interp(t * 3, np.arange(4), pts[:, 0]), np.interp(t * 3, np.arange(4), pts[:, 1])], 1)[:max(2, int(40 * p))]
        cv2.polylines(cv, [(cur * 8).astype(np.int32)], False, (255, 255, 255), 9, cv2.LINE_AA, 3)
        if p >= 1:
            e = cur[-1]; cv2.polylines(cv, [(np.array([[e[0] + 40, e[1] - 34], e, [e[0] + 46, e[1] + 22]]) * 8).astype(np.int32)], False, (255, 255, 255), 9, cv2.LINE_AA, 3)
    return cv


@functools.lru_cache(None)
def logo():
    im = Image.open(os.path.join(os.path.dirname(ROOT), 'kho-tai-nguyen/logo/xanh-dua-logo_khong-nen.png')).convert('RGBA')
    im = im.resize((170, round(im.height * 170 / im.width)), Image.LANCZOS)
    return vien_trang(np.array(im), 5, bong=False)


def ve(n):
    t = n / FPS; b = (t - PHA) / P
    i, d = doan_tai(b)
    if d[1] == 'CTA':
        cv = cta(n, b)
    else:
        f = nguon(d, b)
        u = b - d[0]
        z = (1.02 + .07 * muot(kep(u / 1.6))) if KHO[d[1]].lower().endswith(('.jpg', '.png')) else 1.04 + .035 * kep(u / 8)  # đẩy máy chậm
        k = n // 2                                        # rung khung phim (gate weave)
        cv = phu(f, W, H, z, 1.6 * math.sin(k * 1.7), 1.6 * math.cos(k * 2.3))
        sang = 0.
        for c in CHUYEN_SANG:
            dd = b - c
            if -.5 <= dd < .9: sang = max(sang, kep((dd + .5) / 1.4))
        cv = mau_phim(cv, n, sang if 0 < sang < 1 else 0)
        cv = ro_sang(cv, n)
        if i + 1 < len(D) and d[1] != 'CTA':              # chớp tối mỏng ở mỗi điểm cắt thường
            dd = b - d[0]
            if 0 <= dd < .12 and d[0] not in CHUYEN_SANG: cv = (cv * .75).astype(np.uint8)
        now, cu, b0 = ngay_tai(b)
        if d[0] >= 6:
            tem_ngay(cv, now, cu, kep((b - b0) / .5) if b0 is not None else 1)
    for (b0, b1, s, y, co) in CHU:
        if b0 <= b < b1 + .6:
            p = min(1, (b - b0) / 1.1) if b < b1 else 1 + (b - b1) / .6
            ve_chu(cv, s, co, y, p)
    if b > HET - 1.5: cv = (cv * kep((HET - b) / 1.5)).astype(np.uint8)
    return dan(cv, logo(), 920, 1760, 1, 0, mo=.9)


# ---------------- âm thanh ----------------
def am_thanh(out, TONG):
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
    SR = 48000; r = np.random.default_rng(3); L = int(TONG * SR); sfx = np.zeros(L + SR * 3)
    def nh(d): return r.normal(0, 1, int(d * SR))
    def loc(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def dat(x, t, v):
        i = int(t * SR); sfx[i:i + len(x)] += x * v
    def chup():                                   # tiếng màn trập máy film
        e1 = np.exp(-np.arange(int(.05 * SR)) / SR * 90); e2 = np.exp(-np.arange(int(.09 * SR)) / SR * 50)
        x = np.zeros(int(.16 * SR)); a = loc(nh(.05), 1500, 7000) * e1; b_ = loc(nh(.09), 600, 4000) * e2
        x[:len(a)] += a; x[int(.06 * SR):int(.06 * SR) + len(b_)] += b_ * .8; return x
    def lua(d):                                   # tiếng tua phim nhẹ
        tt = np.arange(int(d * SR)) / SR; e = np.sin(np.pi * tt / d) ** 2
        return loc(nh(d), 2000, 6000) * e * (.5 + .5 * (np.sin(2 * np.pi * 18 * tt) > .6))
    def nuoc(d):
        e = np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** .6; return loc(nh(d), 900, 6000) * e
    for k in sorted(DOI_NGAY): dat(chup(), B(k) - .02, .5)
    for c in CHUYEN_SANG: dat(lua(.9), B(c) - .5, .18)
    dat(nuoc(1.6), B(7.5) + .2, .10); dat(nuoc(2.2), B(24), .08); dat(nuoc(2.2), B(28), .08)
    w = out + '.sfx.wav'; wavfile.write(w, SR, (np.clip(sfx[:L] * .5, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(VAO), '-i', NHAC, '-i', w, '-filter_complex',
                    f'[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TONG},asetpts=PTS-STARTPTS,afade=t=out:st={TONG - 2.5:.2f}:d=2.5[m];'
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
    import shutil
    TONG = round(B(HET), 2); N = int(TONG * FPS)
    tmp = tempfile.mkdtemp(prefix='nhatky_'); K = 24
    ds = [(N * k // K, N * (k + 1) // K, f'{tmp}/{k:02d}.mp4') for k in range(K)]
    with Pool(6, maxtasksperchild=1) as p: fs = p.map(doan, ds, chunksize=1)
    open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{f}'\n" for f in fs))
    am_thanh(f'{tmp}/a.wav', TONG)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(TONG), '-movflags', '+faststart', OUT], check=True)
    shutil.rmtree(tmp)
    print(OUT, TONG)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'anh':
        def mot(t): cv2.imwrite(f'{sys.argv[2]}/g{float(t):05.2f}.jpg', cv2.resize(ve(int(float(t) * FPS))[..., ::-1], (360, 640), interpolation=cv2.INTER_AREA))
        with Pool(4) as p: p.map(mot, sys.argv[3:], chunksize=1)
    else: main()
