#!/usr/bin/env python3
"""Bộ dựng kiểu "cắt dán giấy stop-motion": nền giấy, sticker viền trắng, băng chữ xé, xé trang, nét bút, pháo giấy.

Mỗi khung là hàm thuần của n, nên dựng song song nhiều tiến trình được.
"""
import math, os, subprocess, functools
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F_TO = os.path.join(ROOT, 'nguon/font/DelaGothicOne-Regular.ttf')
F_TAY = os.path.join(ROOT, 'nguon/font/Mali-Bold.ttf')
MAU = dict(kem='#F6EBD3', vang='#FFC928', xanh='#2E9E4F', dam='#12492B', do='#E8412F', nau='#8A5A34',
           troi='#7CC8E8', xam='#A7A39B', trang='#FFFFFF', den='#1B1B1B', hong='#FF7C9C', kraft='#C99A66')


def rgb(c):
    c = MAU.get(c, c).lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


# ---------- đường cong ----------
def kep(x, a=0., b=1.): return max(a, min(b, x))
def muot(x): x = kep(x); return x * x * (3 - 2 * x)
def ra(x): x = kep(x); return 1 - (1 - x) ** 3
def bat(x):                       # bật quá đà rồi về
    x = kep(x); s = 1.9; x -= 1
    return 1 + (s + 1) * x ** 3 + s * x * x


# ---------- nền giấy ----------
@functools.lru_cache(None)
def nen(mau, kieu='tron', seed=0):
    r = np.random.default_rng(seed + 7)
    im = np.ones((H + 40, W + 40, 3), np.float32) * np.array(rgb(mau), np.float32)
    h, w = im.shape[:2]
    if kieu == 'o':               # giấy kẻ ô
        for x in range(0, w, 60): im[:, x:x + 2] *= .90
        for y in range(0, h, 60): im[y:y + 2] *= .90
    if kieu == 'cham':            # chấm halftone nhạt
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.hypot((xx % 44) - 22, (yy % 44) - 22)
        im *= (1 - .10 * (d < 9))[..., None]
    g = r.normal(0, 1, (h, w)).astype(np.float32)
    soi = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 9, sigmaY=1.2)
    soi /= soi.std()
    im += (g * 4.5 + soi * 3.5)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - .22 * (((xx - w / 2) / (w * .75)) ** 2 + ((yy - h / 2) / (h * .72)) ** 2)
    im *= v[..., None]
    return np.clip(im, 0, 255).astype(np.uint8)


def ve_nen(n, mau, kieu='tron'):
    b = nen(mau, kieu); k = (n // 5)
    ox, oy = (k * 13) % 37, (k * 23) % 37
    return b[oy:oy + H, ox:ox + W].copy()


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)


def tia(cv, n, mau, cx=540, cy=900, so=14, toc=.012, dam=.9):
    """Tia giấy toả tròn, xoay giật theo kiểu stop-motion."""
    a = np.arctan2(_yy - cy, _xx - cx) + (n // 3) * 3 * toc
    m = (((a / (2 * math.pi) * so) % 1) < .5)
    c = np.array(rgb(mau), np.float32)
    cv[m] = (cv[m] * (1 - dam) + (c * (cv[m].mean(1, keepdims=True) / 255 * .25 + .80)) * dam).clip(0, 255)
    return cv


# ---------- sticker ----------
def vien_trang(a, day=14, bong=True):
    """RGBA uint8 -> thêm viền cắt trắng + bóng đổ. Trả RGBA premultiplied float32."""
    p = day + 26
    a = cv2.copyMakeBorder(a, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    al = a[..., 3].astype(np.float32) / 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * day + 1,) * 2)
    v = cv2.GaussianBlur(cv2.dilate((al > .4).astype(np.float32), k), (0, 0), 1.2) if day else al
    col = a[..., :3].astype(np.float32) * al[..., None] + 250 * (1 - al)[..., None]
    al2 = np.maximum(v, al)
    out = np.dstack([col * al2[..., None], al2 * 255])
    if bong:
        s = cv2.GaussianBlur(np.roll(np.roll(al2, 14, 0), 8, 1), (0, 0), 9) * .42
        oa = al2 + s * (1 - al2)
        out[..., 3] = oa * 255
    return out.astype(np.float32)


@functools.lru_cache(None)
def vat(ten, rong, day=14):
    im = Image.open(os.path.join(ROOT, 'nguon/cat-giay', ten + '.png')).convert('RGBA')
    im = im.resize((rong, round(im.height * rong / im.width)), Image.LANCZOS)
    return vien_trang(np.array(im), day)


def mep_rach(n, bien, seed):
    r = np.random.default_rng(seed)
    x = np.arange(n)
    s = np.zeros(n)
    for f, b in ((70, 1.), (23, .6), (7, .35)):
        k = n // f + 3
        s += np.interp(x / f, np.arange(k), r.uniform(-1, 1, k)) * b
    return s * bien


@functools.lru_cache(None)
def bang(chu, co=96, nen_='trang', mau='den', rong_max=820, font='to', seed=1, le=34):
    """Băng giấy xé có chữ. chu: nhiều dòng cách bằng |."""
    dong = chu.split('|')
    while True:
        f = ImageFont.truetype(F_TO if font == 'to' else F_TAY, co)
        ws = [f.getlength(s) for s in dong]
        if max(ws) <= rong_max - 2 * le or co < 40: break
        co -= 3
    lh = int(co * 1.38)
    w, h = int(max(ws) + 2 * le), int(lh * len(dong) + le * .9)
    im = Image.new('RGB', (w, h), rgb(nen_))
    d = ImageDraw.Draw(im)
    for i, s in enumerate(dong):
        d.text(((w - ws[i]) / 2, le * .45 + lh * (i + .5)), s, font=f, fill=rgb(mau), anchor='lm')
    a = np.array(im).astype(np.float32)
    a += np.random.default_rng(seed).normal(0, 4, (h, w, 1))
    a = a.clip(0, 255).astype(np.uint8)
    p = 14
    al = np.zeros((h, w), np.uint8)
    L, R = mep_rach(h, 5, seed) + 8, w - 8 + mep_rach(h, 5, seed + 1)
    T, B = mep_rach(w, 4, seed + 2) + 7, h - 7 + mep_rach(w, 4, seed + 3)
    yy, xx = np.mgrid[0:h, 0:w]
    al[(xx > L[:, None]) & (xx < R[:, None]) & (yy > T[None]) & (yy < B[None])] = 255
    return vien_trang(np.dstack([a, al]), 5)


@functools.lru_cache(None)
def tem(chu, r=150, mau='do', nghieng=0):
    """Con dấu tròn răng cưa."""
    s = 2 * r + 20
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(s / 2 + (r if i % 2 else r * .90) * math.cos(i * math.pi / 22),
            s / 2 + (r if i % 2 else r * .90) * math.sin(i * math.pi / 22)) for i in range(44)]
    d.polygon(pts, fill=rgb(mau) + (255,))
    d.ellipse([s / 2 - r * .78, s / 2 - r * .78, s / 2 + r * .78, s / 2 + r * .78], outline=(255, 255, 255, 255), width=5)
    dong = chu.split('|'); co = int(r * .62)
    while True:
        f = ImageFont.truetype(F_TO, co)
        if max(f.getlength(x) for x in dong) < r * 1.42: break
        co -= 2
    for i, x in enumerate(dong):
        d.text((s / 2, s / 2 + (i - (len(dong) - 1) / 2) * co * 1.25), x, font=f, fill='white', anchor='mm')
    return vien_trang(np.array(im), 8)


def dan(cv, sp, cx, cy, s=1., goc=0., mo=1., n=None, rung=1.2, tag=0):
    """Dán sprite lên khung. n: khung hình, để giật stop-motion 8 lần/giây."""
    if s <= .01 or mo <= 0: return cv
    if n is not None and rung:
        k = n // 4 + tag * 17
        goc += rung * math.sin(k * 2.4); cx += 2.5 * rung * math.sin(k * 5.1); cy += 2.5 * rung * math.cos(k * 3.7)
    h, w = sp.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), goc, s)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    c = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]) @ M.T
    x0, y0 = np.floor(c.min(0)).astype(int); x1, y1 = np.ceil(c.max(0)).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return cv
    M[0, 2] -= x0; M[1, 2] -= y0
    src = sp
    if s < .55:
        src = cv2.resize(sp, None, fx=s * 1.2, fy=s * 1.2, interpolation=cv2.INTER_AREA)
        M = M @ np.array([[w / src.shape[1], 0, 0], [0, h / src.shape[0], 0], [0, 0, 1]])
    t = cv2.warpAffine(src, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR) * mo
    roi = cv[y0:y1, x0:x1].astype(np.float32)
    cv[y0:y1, x0:x1] = np.clip(t[..., :3] + roi * (1 - t[..., 3:] / 255), 0, 255).astype(np.uint8)
    return cv


# ---------- ảnh/clip ----------
@functools.lru_cache(None)
def clip(src, a, dai, rong=720, crop=''):
    """Nạp đoạn clip [a, a+dai] ở 30fps vào RAM (n, h, w, 3)."""
    vf = (crop + ',' if crop else '') + f'fps=30,scale={rong}:-2'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(dai), '-i', src, '-vf', vf,
                        '-c:v', 'bmp', '-f', 'image2pipe', '-frames:v', '1', '-'], capture_output=True)
    b = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), 1); h, w = b.shape[:2]
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(dai), '-i', src, '-vf', vf,
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)


def khung(c, t, mau=1.12):
    """Khung tại t giây, trộn 2 khung cho chuyển động mượt; tăng màu nhẹ."""
    x = kep(t * 30, 0, len(c) - 1.001); i = int(x); f = x - i
    a = c[i].astype(np.float32) * (1 - f) + c[min(i + 1, len(c) - 1)] * f
    g = a.mean(2, keepdims=True)
    return np.clip((g + (a - g) * mau - 128) * 1.06 + 130, 0, 255).astype(np.uint8)


def phu(img, w, h, zoom=1., dx=0, dy=0):
    """Cắt phủ kín w×h."""
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih) * zoom
    M = np.array([[s, 0, w / 2 - s * iw / 2 + dx], [0, s, h / 2 - s * ih / 2 + dy]], np.float32)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


@functools.lru_cache(None)
def _the_mask(w, h, kieu, seed):
    al = np.zeros((h, w), np.uint8)
    if kieu == 'tron':
        cv2.circle(al, (w // 2, h // 2), min(w, h) // 2 - 3, 255, -1, cv2.LINE_AA); return al
    b = 9 if kieu == 'xe' else 0
    yy, xx = np.mgrid[0:h, 0:w]
    L, R = mep_rach(h, b, seed) + 2 * b, w - 2 * b + mep_rach(h, b, seed + 1)
    T, B = mep_rach(w, b, seed + 2) + 2 * b, h - 2 * b + mep_rach(w, b, seed + 3)
    al[(xx >= L[:, None]) & (xx < R[:, None]) & (yy >= T[None]) & (yy < B[None])] = 255
    return al


def the(img, w, h, kieu='xe', day=16, seed=1, zoom=1.):
    """Thẻ ảnh giấy (mép xé / tròn / vuông) từ một khung hình."""
    return vien_trang(np.dstack([phu(img, w, h, zoom), _the_mask(w, h, kieu, seed)]), day)


# ---------- nét bút ----------
def net(cv, pts, p, mau='do', day=14, n=0):
    """Vẽ dần polyline tới tỉ lệ p, nét run tay."""
    if p <= 0: return cv
    pts = np.array(pts, np.float32); m = max(2, int(len(pts) * kep(p)))
    k = n // 4
    j = np.stack([np.sin(np.arange(m) * .9 + k * 2.1), np.cos(np.arange(m) * 1.3 + k * 1.7)], 1) * 2.2
    q = ((pts[:m] + j) * 8).astype(np.int32)
    cv2.polylines(cv, [q], False, (255, 255, 255), day + 10, cv2.LINE_AA, 3)
    cv2.polylines(cv, [q], False, rgb(mau), day, cv2.LINE_AA, 3)
    return cv


def p_vong(cx, cy, rx, ry):
    t = np.linspace(-2.2, 4.7, 60)
    return np.stack([cx + rx * np.cos(t) * (1 + .03 * t), cy + ry * np.sin(t) * (1 + .02 * t)], 1)


def p_gach(x0, y0, x1, y1):
    t = np.linspace(0, 1, 30); return np.stack([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 8 * np.sin(t * 7)], 1)


def p_muiten(x0, y0, x1, y1, cong=80):
    t = np.linspace(0, 1, 30); a = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(a), math.cos(a)
    body = np.stack([x0 + (x1 - x0) * t + nx * cong * np.sin(t * math.pi), y0 + (y1 - y0) * t + ny * cong * np.sin(t * math.pi)], 1)
    e = body[-1]; b = math.atan2(*(body[-1] - body[-4])[::-1]); L = 70
    u = e - L * np.array([math.cos(b - .6), math.sin(b - .6)]); v = e - L * np.array([math.cos(b + .6), math.sin(b + .6)])
    return np.vstack([body, np.linspace(e, u, 6), np.linspace(u, e, 4), np.linspace(e, v, 6)])


# ---------- chuyển cảnh ----------
def xe_trang(cu, moi, p, kieu='doc', seed=3):
    """Xé trang cũ làm đôi, lộ trang mới. p 0→1."""
    if p >= 1: return moi
    q = kep(p) ** 1.6
    out = moi
    if kieu == 'doc':
        e = W / 2 + mep_rach(H, 26, seed)
        m = _xx < e[:, None]
        mep = np.abs(_xx - e[:, None]) < 14
        dirs = ((-1, .10, 6), (1, -.06, -6)); L = W * .78
    else:
        e = H / 2 + mep_rach(W, 26, seed)
        m = _yy < e[None]
        mep = np.abs(_yy - e[None]) < 14
        dirs = ((0, -1, 5), (0, 1, -5)); L = H * .68
    c = cu.copy(); c[mep] = 252
    for mm, (dx, dy, g) in ((m, dirs[0]), (~m, dirs[1])):
        sp = np.dstack([c.astype(np.float32) * mm[..., None], mm * 255.]).astype(np.float32)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), g * q, 1)
        M[0, 2] += dx * L * q; M[1, 2] += dy * L * q
        t = cv2.warpAffine(sp, M, (W, H))
        bong = cv2.resize(cv2.GaussianBlur(cv2.resize(t[..., 3], (W // 4, H // 4)), (0, 0), 6), (W, H)) / 255 * .45
        al = t[..., 3:] / 255
        o = out.astype(np.float32) * (1 - bong * (1 - al[..., 0]))[..., None]
        out = np.clip(t[..., :3] + o * (1 - al), 0, 255).astype(np.uint8)
    return out


def duc_lo(cu, moi, p, cx=540, cy=900, seed=5):
    """Thủng lỗ giấy rách từ giữa, lộ trang mới."""
    if p >= 1: return moi
    a = np.arctan2(_yy - cy, _xx - cx)
    k = mep_rach(721, .07, seed); k[-1] = k[0]
    r = 1500 * ra(p) ** 1.4 * (1 + k[((a + math.pi) / (2 * math.pi) * 720).astype(int)])
    d = np.hypot(_xx - cx, _yy - cy) - r
    out = np.where((d < 0)[..., None], moi, cu)
    out[(d >= 0) & (d < 26)] = 252
    return out


def hat_quet(cu, moi, p, dx=-1, dy=0):
    """Lướt whip có nhoè chuyển động (ống kính quật)."""
    if p >= 1: return moi
    q = muot(p); o = np.zeros_like(cu)
    if dx:
        x = int(q * W); pan = np.hstack([cu, moi] if dx < 0 else [moi, cu]); s = x if dx < 0 else W - x
        o = pan[:, s:s + W]
        k = int(120 * math.sin(math.pi * p)) | 1
        return cv2.blur(o, (k, 1))
    y = int(q * H); pan = np.vstack([cu, moi] if dy < 0 else [moi, cu]); s = y if dy < 0 else H - y
    k = int(160 * math.sin(math.pi * p)) | 1
    return cv2.blur(pan[s:s + H], (1, k))


# ---------- pháo giấy ----------
def phao(cv, t, seed=1, so=90, cx=540, cy=950, luc=1500):
    """Pháo giấy nổ tại t=0."""
    if t < 0 or t > 2.6: return cv
    r = np.random.default_rng(seed)
    g, v = r.uniform(0, 2 * math.pi, so), r.uniform(.35, 1.25, so) * luc
    M = [rgb(c) for c in ('vang', 'xanh', 'do', 'trang', 'troi', 'nau')]
    tt = (int(t * 15) + 1) / 15.
    can = (1 - np.exp(-2.6 * tt)) / 2.6
    for i in range(so):
        x = cx + math.cos(g[i]) * v[i] * can; y = cy + math.sin(g[i]) * v[i] * can + 420 * tt * tt
        a = r.uniform(0, 6) + tt * r.uniform(-9, 9); s = r.uniform(10, 24); e = abs(math.cos(a * 1.7)) * .8 + .2
        ux, uy = math.cos(a) * s, math.sin(a) * s; vx, vy = -math.sin(a) * s * e * .6, math.cos(a) * s * e * .6
        q = np.array([[x + ux + vx, y + uy + vy], [x + ux - vx, y + uy - vy], [x - ux - vx, y - uy - vy], [x - ux + vx, y - uy + vy]])
        cv2.fillPoly(cv, [(q * 8).astype(np.int32)], M[i % 6], cv2.LINE_AA, 3)
    return cv


def may(cv, z=1., dx=0., dy=0., g=0.):
    """Máy quay ảo: zoom / lệch / nghiêng cả khung."""
    if abs(z - 1) < 1e-3 and abs(dx) < .5 and abs(dy) < .5 and abs(g) < .05: return cv
    M = cv2.getRotationMatrix2D((W / 2, H / 2), g, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(cv, M, (W, H), borderMode=cv2.BORDER_REFLECT)
