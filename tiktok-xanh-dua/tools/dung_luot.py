#!/usr/bin/env python3
"""Dựng video kiểu "lướt ảnh / chuyển ảnh / chuyển cảnh khớp nhạc".

Dùng:  python3 tools/dung_luot.py tools/ban_D.json

Một bản dựng là danh sách "đoạn" (doan). Mỗi đoạn có một kiểu:
  the  : chồng ảnh khung trắng (photo dump) — mỗi nhịp một ảnh rơi xuống, nền là ảnh đó làm mờ
  clip : một clip video (giống dung.py: src, vao, toc, fx, loc)
  doi  : màn hình chia đôi trên/dưới (so sánh trước/sau), đổi cặp theo nhịp
Giữa hai đoạn là chuyển cảnh `chuyen` (xfade của ffmpeg: slideleft, slideup, smoothleft,
wipeup, circleopen, fadewhite, hblur, …) đặt giữa đúng vào nhịp; `cat` = cắt thẳng.
"""
import json, math, os, random, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dung  # noqa: E402  (dùng lại render_canh, hoan_thien, KHO, CAT_TRUOC)

W, H, FPS = dung.W, dung.H, dung.FPS
TD = 0.20          # độ dài một chuyển cảnh (giây)


def frames(s):
    return round(s * FPS) / FPS


def lay_anh(src, t=0.0):
    """Lấy một khung hình nét (PIL RGB) từ clip ở giây t, hoặc ảnh tĩnh."""
    p = dung.KHO[src]
    if p.lower().endswith(('.jpg', '.jpeg', '.png')):
        return Image.open(p).convert('RGB')
    vf = dung.CAT_TRUOC.get(src, 'null')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', p, '-frames:v', '1',
                        '-vf', vf, '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert('RGB')


def phu_kin(im, w, h):
    """Cắt + co ảnh cho phủ kín khung w×h (giữ tỉ lệ, cắt giữa)."""
    s = max(w / im.width, h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def lam_the(im, goc, nguyen=False):
    """Ảnh → thẻ ảnh khung trắng kiểu polaroid, xoay `goc` độ, có bóng đổ.
    nguyen=True: giữ nguyên tỉ lệ ảnh (infographic vuông có chữ — không được cắt)."""
    cw, ch = 820, 1030
    if nguyen:
        s = min(940 / im.width, 1150 / im.height)
        cw, ch = int(im.width * s), int(im.height * s)
    anh = phu_kin(im, cw, ch)
    vien, day = 22, 70
    the = Image.new('RGB', (cw + 2 * vien, ch + vien + day), 'white')
    the.paste(anh, (vien, vien))
    the = the.convert('RGBA')
    bong = Image.new('RGBA', (the.width + 80, the.height + 80), (0, 0, 0, 0))
    m = Image.new('L', the.size, 150)
    bong.paste((0, 0, 0, 150), (40, 52), m)
    bong = bong.filter(ImageFilter.GaussianBlur(18))
    bong.alpha_composite(the, (40, 40))
    return bong.rotate(goc, resample=Image.BICUBIC, expand=True)


def nen_mo(im):
    bg = phu_kin(im, W // 4, H // 4).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    return ImageEnhance.Brightness(bg).enhance(0.55)


def de_out(t):  # ease-out
    return 1 - (1 - t) ** 3


def render_the(d, dai, out):
    """Chồng thẻ ảnh: mỗi ảnh rơi vào ở mốc `luc` (giây, tính từ đầu đoạn)."""
    rnd = random.Random(d.get('hat', 7))
    the, nen, luc, huong = [], [], [], []
    for k, a in enumerate(d['anh']):
        im = lay_anh(a['src'], a.get('t', 0))
        the.append(lam_the(im, rnd.uniform(-4, 4) if a.get('nguyen') else rnd.uniform(-7, 7), a.get('nguyen', False)))
        nen.append(nen_mo(im))
        luc.append(a['luc'])
        huong.append(['duoi', 'trai', 'phai', 'tren'][k % 4] if d.get('huong') != 'duoi' else 'duoi')
    n = round(dai * FPS)
    cy = int(H * d.get('y', 0.60))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                          '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS
        hien = [k for k in range(len(the)) if luc[k] <= t + 1e-6]
        top = hien[-1] if hien else 0
        fr = nen[top].copy().convert('RGBA')
        for k in hien[-4:]:                       # chỉ giữ 4 thẻ trên cùng
            a = min(1.0, (t - luc[k]) / 0.16)      # 0.16s bay vào
            e = de_out(a)
            sc = 1.30 - 0.30 * e                   # to → vừa (cú "đập" xuống)
            im = the[k]
            if sc != 1.0:
                im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
            dx = dy = 0
            off = (1 - e)
            if huong[k] == 'duoi': dy = int(off * H * 0.8)
            if huong[k] == 'tren': dy = -int(off * H * 0.8)
            if huong[k] == 'trai': dx = -int(off * W)
            if huong[k] == 'phai': dx = int(off * W)
            _dan(fr, im, W // 2 - im.width // 2 + dx, cy - im.height // 2 + dy)
        p.stdin.write(fr.convert('RGB').tobytes())
    p.stdin.close()
    p.wait()


def _dan(fr, im, x, y):
    """alpha_composite cho phép thẻ tràn ra ngoài khung."""
    l, t_ = max(0, x), max(0, y)
    r, b = min(W, x + im.width), min(H, y + im.height)
    if r <= l or b <= t_:
        return
    fr.alpha_composite(im.crop((l - x, t_ - y, r - x, b - y)), (l, t_))


def render_doi(d, dai, out, tmp, i):
    """Chia đôi: nửa trên (thường là 'trước') / nửa dưới ('sau'), vạch trắng ở giữa."""
    a, b = os.path.join(tmp, f'{i:03d}_tren.mp4'), os.path.join(tmp, f'{i:03d}_duoi.mp4')
    dung.render_canh(d['tren'], dai, a)
    dung.render_canh(d['duoi'], dai, b)
    hh = H // 2
    dung.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-i', b, '-filter_complex',
              f"[0:v]crop={W}:{hh}:0:{(H - hh) // 2}[t];[1:v]crop={W}:{hh}:0:{(H - hh) // 2}[d];"
              f"[t][d]vstack,drawbox=x=0:y={hh - 5}:w={W}:h=10:color=white:t=fill,format=yuv420p",
              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-r', str(FPS), out])


def render_ba(d, dai, out, tmp, i, P, pr):
    """Chia 3 dải dọc: 3 clip/ảnh hiện lần lượt theo nhịp (`luc` = số nhịp), vạch sáng ngăn cách."""
    ws = W // 3
    ins, fc = [], []
    for j, c in enumerate(d['ba']):
        f = os.path.join(tmp, f'{i:03d}_ba{j}.mp4')
        c = dict(c, fx=c.get('fx', []) + ['zoom-giat'])
        dung.render_canh(c, dai, f)
        ins += ['-i', f]
        tj = c.get('luc', j) * P + pr
        fc.append(f"[{j}:v]crop={ws}:{H}:{(W - ws) // 2}:0,trim=duration={max(0.05, dai - tj):.3f},"
                  f"tpad=start_duration={tj:.3f}:color=black,setpts=PTS-STARTPTS[s{j}]")
    fc.append(f"[s0][s1][s2]hstack=inputs=3,drawbox=x={ws - 3}:y=0:w=6:h={H}:color=white@0.9:t=fill,"
              f"drawbox=x={2 * ws - 3}:y=0:w=6:h={H}:color=white@0.9:t=fill,format=yuv420p[v]")
    dung.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]',
              '-t', f'{dai:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-r', str(FPS), out])


def render_kinh(d, dai, out):
    """Khung kính: ảnh (vd. infographic) giữ nguyên tỉ lệ, bo góc, nổi trên nền tối mờ, đẩy máy chậm."""
    im = lay_anh(d['src'], d.get('t', 0))
    bg = nen_mo(im)
    bg = ImageEnhance.Brightness(bg).enhance(0.6)
    s = min(960 / im.width, 1250 / im.height)
    card = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', card.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 36, fill=255)
    card.putalpha(m)
    frame = bg.convert('RGBA')
    sh = Image.new('RGBA', frame.size, (0, 0, 0, 0))
    x, y = (W - card.width) // 2, int(H * d.get('y', 0.56)) - card.height // 2
    ImageDraw.Draw(sh).rounded_rectangle((x + 10, y + 24, x + card.width + 10, y + card.height + 24), 36,
                                         fill=(0, 0, 0, 170))
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    frame.alpha_composite(card, (x, y))
    png = out + '.png'
    frame.convert('RGB').save(png)
    n = round(dai * FPS)
    dung.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', png, '-vf',
              f"zoompan=z='if(lt(on,6),1.12-0.12*on/6,1+0.05*(on-6)/{max(1, n)})':d=1:s={W}x{H}:fps={FPS},"
              f"format=yuv420p,trim=end_frame={n}", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', out])


def dung_hinh(cfg):
    """Dựng phần hình (chưa chữ/âm thanh). Trả (body, overlays, total, tmp)."""
    P = cfg['nhip']['chu_ky']
    tmp = tempfile.mkdtemp(prefix='luot_')
    parts, moc, t = [], [], 0.0
    overlays = []
    for i, d in enumerate(cfg['doan']):
        dai = frames(d['beats'] * P) if 'beats' in d else frames(d['dai'])
        f = os.path.join(tmp, f'{i:03d}.mp4')
        kieu = d.get('kieu', 'clip')
        # Chuyển cảnh bắt đầu sớm TD/2 trước ranh giới, nên đoạn sau hiện sớm TD/2.
        # Lùi nội dung lại đúng khoảng đó để cú rơi ảnh / khung đầu clip trúng nhịp.
        pr = TD / 2 if i > 0 and d.get('chuyen', 'cat') != 'cat' else 0.0
        if pr:
            d = json.loads(json.dumps(d))
            for a in d.get('anh', []):
                a['luc'] += pr
            for c in [d] + [d[k] for k in ('tren', 'duoi') if k in d]:
                if 'vao' in c:
                    c['vao'] = max(0.0, c['vao'] - pr * c.get('toc', 1.0))
        if kieu == 'the':
            render_the(d, dai + TD, f)
        elif kieu == 'ba':
            render_ba(d, dai + TD, f, tmp, i, P, pr)
        elif kieu == 'kinh':
            render_kinh(d, dai + TD, f)
        elif kieu == 'doi':
            render_doi(d, dai + TD, f, tmp, i)
        else:
            dung.render_canh(d, dai + TD, f)
        parts.append((f, d.get('chuyen', 'cat')))
        moc.append(t)
        for c in d.get('chu', []):              # chữ: tu/den tính theo nhịp trong đoạn
            overlays.append(dict(c, tu=t + c.get('tu_nhip', 0) * P,
                                 den=t + (c['den_nhip'] * P if 'den_nhip' in c else dai)))
        t += dai
    total = min(t, cfg.get('toi_da', 30.0))
    # ghép bằng chuỗi xfade: chuyển cảnh nằm giữa đúng ranh giới (rơi vào nhịp)
    ins, fc, last = [], [], '0:v'
    for f, _ in parts:
        ins += ['-i', f]
    for k in range(1, len(parts)):
        kieu = parts[k][1]
        td = 1 / FPS if kieu == 'cat' else TD
        tr = 'fade' if kieu == 'cat' else kieu
        off = max(0.0, moc[k] - td / 2)
        fc.append(f"[{last}][{k}:v]xfade=transition={tr}:duration={td:.3f}:offset={off:.3f}[x{k}]")
        last = f'x{k}'
    body = os.path.join(tmp, 'body.mp4')
    dung.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc) or 'null',
              '-map', f'[{last}]' if fc else '0:v', '-t', f'{total:.3f}',
              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', body])
    return body, overlays, total, tmp


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    body, overlays, total, tmp = dung_hinh(cfg)
    out = dung.hoan_thien(body, overlays, total, cfg, tmp)
    shutil.rmtree(tmp)
    print(f'{out}  ({total:.2f}s, {len(cfg["doan"])} đoạn, {len(overlays)} lớp chữ)')


if __name__ == '__main__':
    main(sys.argv[1])
