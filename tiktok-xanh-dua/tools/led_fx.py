#!/usr/bin/env python3
"""Lớp hiệu ứng ánh sáng vẽ từng khung hình, bám nhịp nhạc (chạy bằng python3 hệ thống có cv2).

Nhận video hình (chưa chữ) + danh sách hiệu ứng, trả video mới. Các hiệu ứng:
  chu      : chữ neon (lõi sáng + quầng màu), bật lên nhấp nháy như đèn neon, nhấp to theo nhịp,
             tuỳ chọn `led` = khung đèn LED chạy đuổi quanh chữ, `vong` = vòng tròn neon (số bước)
  do_lit   : thanh đo LED dọc 7 ô sáng dần theo mốc
  mui_ten  : mũi tên neon chỉ xuống giỏ hàng, nhún theo nhịp
  nhip     : chớp sáng theo từng nhịp (phách 1 mạnh hơn); `day` = nửa nhịp (dồn dập trước drop)
  drop     : nháy trắng + tách màu RGB + vòng sóng neon lan ra
  leak     : vệt sáng màu (light leak) trôi chậm
  quet     : vệt sáng chéo quét qua (bóng sản phẩm)
  hat      : hạt sáng li ti bay lên, lấp lánh
  glitch   : xé ngang + lệch màu ngẫu nhiên (đoạn "đất xấu")
"""
import json, math, random, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/truetype/noto/NotoSans-CondensedBlack.ttf'
MAU = {'xanh': (57, 255, 106), 'vang': (255, 225, 40), 'cam': (255, 140, 40),
       'hong': (255, 60, 170), 'trang': (255, 255, 255), 'lam': (60, 200, 255)}


def _rgb(m):
    return MAU.get(m, m) if isinstance(m, str) else tuple(m)


# ---------------------------------------------------------------- chữ neon
class Neon:
    def __init__(self, o, beats):
        self.o, self.beats = o, beats
        co = o.get('co', 120)
        lines = o['dong']
        f = ImageFont.truetype(FONT, co)
        tmp = ImageDraw.Draw(Image.new('L', (10, 10)))
        ws = [tmp.textlength(s.strip('*'), font=f) for s in lines]
        gioi_han = W - (300 if o.get('led') else 160)     # chừa lề cho khung LED
        while max(ws) > gioi_han and co > 50:
            co -= 6
            f = ImageFont.truetype(FONT, co)
            ws = [tmp.textlength(s.strip('*'), font=f) for s in lines]
        lh = int(co * 1.15)
        pad = 110
        tw, th = int(max(ws)), lh * len(lines)
        self.w, self.h = tw + 2 * pad, th + 2 * pad
        glow_col = np.array(_rgb(o.get('quang', 'xanh')), np.float32)
        core = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        mask = Image.new('L', (self.w, self.h), 0)
        d, dm = ImageDraw.Draw(core), ImageDraw.Draw(mask)
        y = pad
        for s, wv in zip(lines, ws):
            x = (self.w - wv) / 2
            col = MAU['vang'] if s.startswith('*') else MAU['trang']
            d.text((x, y), s.strip('*'), font=f, fill=col + (255,), stroke_width=max(3, co // 26),
                   stroke_fill=(10, 40, 20, 255))
            dm.text((x, y), s.strip('*'), font=f, fill=255, stroke_width=max(6, co // 12))
            y += lh
        self.box = (pad - 40, pad - 30, self.w - pad + 40, pad + th + 10)   # khung LED
        if o.get('vong'):
            r = int(max(tw, th) / 2 + 40)
            cx, cy = self.w // 2, self.h // 2
            dm.ellipse((cx - r, cy - r, cx + r, cy + r), outline=255, width=14)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=MAU['trang'] + (255,), width=6)
        c = np.asarray(core, np.float32) / 255.0
        self.core_rgb, self.core_a = c[..., :3] * 255, c[..., 3:4]
        m = np.asarray(mask, np.float32) / 255.0
        g = cv2.GaussianBlur(m, (0, 0), 10) * 1.1 + cv2.GaussianBlur(m, (0, 0), 30) * 0.9
        self.glow = g[..., None] * glow_col[None, None, :]
        self.cx = W // 2 + int(o.get('x', 0))
        self.cy = int(H * o.get('y', 0.3))
        # chấm LED dọc theo viền khung bo tròn
        self.leds = self._duong_vien(*self.box, 34) if o.get('led') else []

    @staticmethod
    def _duong_vien(x0, y0, x1, y1, buoc):
        pts, per = [], 2 * ((x1 - x0) + (y1 - y0))
        n = max(8, int(per / buoc))
        for i in range(n):
            s = i / n * per
            if s < x1 - x0: pts.append((x0 + s, y0))
            elif s < (x1 - x0) + (y1 - y0): pts.append((x1, y0 + s - (x1 - x0)))
            elif s < 2 * (x1 - x0) + (y1 - y0): pts.append((x1 - (s - (x1 - x0) - (y1 - y0)), y1))
            else: pts.append((x0, y1 - (s - 2 * (x1 - x0) - (y1 - y0))))
        return pts

    def ve(self, fr, t):
        o = self.o
        if not (o['tu'] <= t < o['den']):
            return
        dt = t - o['tu']
        # bật neon: chập chờn 0.3s đầu
        if o.get('bat', True) and dt < 0.3:
            a = [1, 0.15, 1, 0.4, 1, 0.7, 1, 1, 1][min(8, int(dt * 30))]
        else:
            a = 1.0
        # nhấp theo nhịp
        sc = 1.0
        if o.get('nhap', True):
            b = _nhip_truoc(self.beats, t)
            if b is not None:
                sc += 0.07 * math.exp(-(t - b) / 0.09)
        sc *= o.get('to', 1.0)
        glow = self.glow * (0.85 + 0.35 * math.exp(-(t - (_nhip_truoc(self.beats, t) or -9)) / 0.12))
        core_rgb, core_a = self.core_rgb, self.core_a
        if o.get('led'):
            layer = np.zeros((self.h, self.w, 3), np.float32)
            n = len(self.leds)
            ph = t * 14.0                                    # tốc độ chạy đuổi
            for i, (x, y) in enumerate(self.leds):
                on = (i + ph) % 4 < 1.6
                col = MAU['vang'] if (i // 2) % 2 else MAU['xanh']
                cv2.circle(layer, (int(x), int(y)), 9 if on else 5, tuple(v * (1.0 if on else 0.25) for v in col), -1)
            glow = glow + cv2.GaussianBlur(layer, (0, 0), 8) * 1.6 + layer
        if sc != 1.0:
            ww, hh = int(self.w * sc), int(self.h * sc)
            glow = cv2.resize(glow, (ww, hh))
            core_rgb = cv2.resize(core_rgb, (ww, hh))
            core_a = cv2.resize(core_a, (ww, hh))[..., None]
        _dan(fr, glow * a, core_rgb, core_a * a, self.cx, self.cy)


def _dan(fr, glow, rgb, alpha, cx, cy):
    """Cộng quầng sáng (additive) + phủ lõi chữ vào khung hình fr (float32) tại tâm cx, cy."""
    h, w = glow.shape[:2]
    x0, y0 = cx - w // 2, cy - h // 2
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    sl = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    reg = fr[Y0:Y1, X0:X1]
    reg += glow[sl]
    if rgb is not None:
        a = alpha[sl]
        reg[:] = reg * (1 - a) + rgb[sl] * a


def _nhip_truoc(beats, t):
    i = np.searchsorted(beats, t + 1e-6) - 1
    return beats[i] if i >= 0 else None


# ---------------------------------------------------------------- các hiệu ứng khác
def do_lit(fr, o, t):
    """Thanh đo LED dọc: o.moc = thời điểm sáng từng ô (dưới lên)."""
    if not (o['tu'] <= t < o['den']):
        return
    n = len(o['moc'])
    x0 = o.get('x0', 945)                                    # 40 = bên trái, tránh cột nút TikTok
    x1, y1, ch, gap = x0 + 95, 1380, 100, 14
    rx0, rx1 = max(0, x0 - 85), min(W, x1 + 45)
    layer = np.zeros((H, W, 3), np.float32)
    for i in range(n):
        y = y1 - (i + 1) * (ch + gap)
        lit = t >= o['moc'][i]
        col = MAU['xanh'] if i < n - 1 else MAU['vang']
        k = 1.0 if lit else 0.12
        if lit and t - o['moc'][i] < 0.25:                     # ô vừa sáng thì loé mạnh
            k = 1.0 + 1.2 * (1 - (t - o['moc'][i]) / 0.25)
        cv2.rectangle(layer, (x0, y), (x1, y + ch), tuple(c * k for c in col), -1 if lit else 3)
    R = (slice(150, 1500), slice(rx0, rx1))
    fr[R] += cv2.GaussianBlur(layer[R], (0, 0), 16) * 0.7
    fr[R] = fr[R] * 0.55 + layer[R] * 0.45 + fr[R] * 0.45 * (layer[R].max(2, keepdims=True) == 0)
    lit = sum(t >= m for m in o['moc'])
    if lit:
        cv2.putText(fr, f"{lit}{o.get('dv', 'L')}", (x0 - 15, 1470), cv2.FONT_HERSHEY_DUPLEX, 2.4, (255, 225, 40), 5, cv2.LINE_AA)


def mui_ten(fr, o, t, beats):
    if not (o['tu'] <= t < o['den']):
        return
    b = _nhip_truoc(beats, t) or 0
    bob = int(26 * math.exp(-(t - b) / 0.12))
    cx, cy = o.get('x', 200), o.get('y', 1520) + bob
    pts = np.array([[cx - 70, cy - 120], [cx + 70, cy - 120], [cx + 70, cy - 10], [cx + 130, cy - 10],
                    [cx, cy + 120], [cx - 130, cy - 10], [cx - 70, cy - 10]], np.int32)
    layer = np.zeros((H, W, 3), np.float32)
    cv2.fillPoly(layer, [pts], MAU['vang'])
    fr += cv2.GaussianBlur(layer, (0, 0), 22) * 1.4
    m = layer.max(2, keepdims=True) > 0
    fr[:] = np.where(m, layer * 0.6 + 100, fr)


def nhip(fr, o, t, beats, P):
    if not (o['tu'] <= t < o['den']):
        return
    b = _nhip_truoc(beats, t)
    if b is None:
        return
    k = round((b - beats[0]) / P)
    luc = o.get('luc', 0.10) * (1.8 if k % 4 == 0 else 1.0)
    dt = t - b
    if o.get('day') and dt > P / 2:                            # dồn nửa nhịp
        dt -= P / 2
    fr *= 1 + luc * math.exp(-dt / 0.08)


def drop(fr, o, t):
    dt = t - o['luc']
    if not (0 <= dt < 0.6):
        return
    fr += 255 * 0.85 * math.exp(-dt / 0.09)
    k = int(30 * math.exp(-dt / 0.15))
    if k > 1:
        fr[:, :, 0] = np.roll(fr[:, :, 0], k, axis=1)
        fr[:, :, 2] = np.roll(fr[:, :, 2], -k, axis=1)
    r = int(dt / 0.45 * 1300)
    if dt < 0.45:
        small = np.zeros((H // 4, W // 4, 3), np.float32)
        cv2.circle(small, (W // 8, int(H * o.get('y', 0.5) / 4)), r // 4, MAU['xanh'], 5)
        ring = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (W, H))
        fr += ring * 2.2 * (1 - dt / 0.45)


class Leak:
    def __init__(self, seed):
        rnd = random.Random(seed)
        self.blobs = [(rnd.random(), rnd.random(), rnd.uniform(0.3, 0.8), _rgb(c))
                      for c in ['cam', 'cam', 'xanh', 'hong']]

    def ve(self, fr, o, t):
        if not (o['tu'] <= t < o['den']):
            return
        s = np.zeros((96, 54, 3), np.float32)
        for i, (px, py, sp, col) in enumerate(self.blobs):
            x = int(54 * (0.5 + 0.55 * math.sin(t * sp + px * 6)))
            y = int(96 * (0.5 + 0.5 * math.cos(t * sp * 0.7 + py * 6)))
            cv2.circle(s, (x, y), 22, col, -1)
        s = cv2.GaussianBlur(s, (0, 0), 12)
        fr += cv2.resize(s, (W, H)) * o.get('luc', 0.35)


def quet(fr, o, t):
    dt = t - o['tu']
    d = o.get('dai', 0.7)
    if not (0 <= dt < d):
        return
    pos = -0.3 + 1.6 * dt / d
    yy, xx = np.mgrid[0:96, 0:54].astype(np.float32)
    band = np.exp(-(((xx / 54) + (yy / 96) * 0.55 - pos * 1.55) / 0.07) ** 2)
    band = cv2.resize(band, (W, H))[..., None]
    fr += band * 255 * o.get('luc', 0.55)


class Hat:
    def __init__(self, seed, n=70):
        rnd = random.Random(seed)
        self.p = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(60, 220), rnd.uniform(2, 6), rnd.random() * 6)
                  for _ in range(n)]

    def ve(self, fr, o, t):
        if not (o['tu'] <= t < o['den']):
            return
        s = np.zeros((H // 2, W // 2, 3), np.float32)
        for x, y, v, r, ph in self.p:
            yy = (y - v * t) % H
            tw = 0.5 + 0.5 * math.sin(t * 6 + ph)
            col = MAU['vang'] if ph > 3 else MAU['xanh']
            cv2.circle(s, (int(x / 2), int(yy / 2)), int(r / 2) + 1, tuple(c * tw for c in col), -1)
        s = cv2.resize(s, (W, H))
        fr += cv2.GaussianBlur(s, (0, 0), 6) * 1.5 + s * 0.6


def glitch(fr, o, t, rnd):
    if not (o['tu'] <= t < o['den']):
        return
    if rnd.random() < o.get('xs', 0.35):
        for _ in range(rnd.randint(2, 6)):
            y = rnd.randint(0, H - 120); hh = rnd.randint(20, 120); dx = rnd.randint(-60, 60)
            fr[y:y + hh] = np.roll(fr[y:y + hh], dx, axis=1)
        k = rnd.randint(6, 18)
        fr[:, :, 0] = np.roll(fr[:, :, 0], k, axis=1)
        fr[:, :, 2] = np.roll(fr[:, :, 2], -k, axis=1)


# ---------------------------------------------------------------- chạy
def ap_dung(vao, ra, fx, P, pha, total):
    beats = np.arange(pha, total + P, P)
    chu = [Neon(o, beats) for o in fx.get('chu', [])]
    leak = Leak(3)
    hat = Hat(5)
    rnd = random.Random(9)
    n = round(total * FPS)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', vao, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
                            '-pix_fmt', 'yuv420p', ra], stdin=subprocess.PIPE)
    for i in range(n):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        t = i / FPS
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        for o in fx.get('glitch', []): glitch(fr, o, t, rnd)
        for o in fx.get('leak', []): leak.ve(fr, o, t)
        for o in fx.get('hat', []): hat.ve(fr, o, t)
        for o in fx.get('quet', []): quet(fr, o, t)
        for o in fx.get('nhip', []): nhip(fr, o, t, beats, P)
        for o in fx.get('do_lit', []): do_lit(fr, o, t)
        for c in chu: c.ve(fr, t)
        for o in fx.get('mui_ten', []): mui_ten(fr, o, t, beats)
        for o in fx.get('drop', []): drop(fr, o, t)
        enc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()


if __name__ == '__main__':
    cfg = json.load(open(sys.argv[3]))
    ap_dung(sys.argv[1], sys.argv[2], cfg['fx'], cfg['nhip']['chu_ky'], cfg['nhip']['pha'], cfg.get('toi_da', 30.0))
