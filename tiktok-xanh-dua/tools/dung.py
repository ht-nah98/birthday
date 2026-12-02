#!/usr/bin/env python3
"""Dựng video TikTok 9:16 kiểu CapCut "giựt giựt" từ kho cảnh có sẵn.

Dùng:  python3 tools/dung.py tools/ban_A.json      -> out/<ten>.mp4

Mỗi bản dựng là một file JSON:
  ten, nhac {file, tre (giây trễ nhạc), vol}, giong [{file, tu, den, luc, vol}],
  canh [{src, vao, dai | beats, toc, fx[], loc, chu?}], chu [{tu, den, dong[], y, mau}]
Thời lượng cảnh tính theo nhịp nhạc khi có "beats" (beats × chu kỳ nhịp).
"""
import json, os, subprocess, sys, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KHO = json.load(open(os.path.join(ROOT, 'tools', 'kho.json')))
FONT = '/usr/share/fonts/truetype/noto/NotoSans-CondensedBlack.ttf'
# Cắt bỏ phần thừa của nguồn trước khi dựng (c00 là bản quay màn hình story: có thanh tiêu đề,
# nút âm lượng và hàng icon cảm xúc)
CAT_TRUOC = {'c00': 'crop=iw:1045:0:115', 'vthat02': 'crop=iw:1045:0:115'}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit('ffmpeg lỗi:\n' + r.stderr[-2500:])


def zoom_expr(fx, n):
    """Biểu thức zoompan (z, x, y) theo số khung `on` trong cảnh dài n khung."""
    z = '1.0'
    if 'day-vao' in fx:            # đẩy máy chậm vào
        z = f'1.0+0.10*on/{n}'
    if 'lui-ra' in fx:
        z = f'1.10-0.10*on/{n}'
    if 'zoom-giat' in fx:          # cảnh bật vào to 135% rồi thu về trong 0.23s
        z = f'if(lt(on,7),1.35-0.35*on/7,{z})'
    x, y = 'iw/2-(iw/zoom/2)', 'ih/2-(ih/zoom/2)'
    if 'rung' in fx:               # rung tay mạnh 0.4s đầu (cần zoom > 1 để có lề)
        z = f'max({z},1.08)'
        x += '+if(lt(on,12),28*sin(on*2.7)*(12-on)/12,0)'
        y += '+if(lt(on,12),22*cos(on*3.3)*(12-on)/12,0)'
    if 'rung-nhe' in fx:
        z = f'max({z},1.05)'
        x += '+10*sin(on*0.9)'
        y += '+8*cos(on*1.3)'
    return z, x, y


def render_canh(c, dai, out):
    src = KHO[c['src']]
    toc = c.get('toc', 1.0)
    n = max(1, round(dai * FPS))
    fx = c.get('fx', [])
    is_img = src.lower().endswith(('.jpg', '.jpeg', '.png'))
    inp = (['-loop', '1', '-t', f'{dai + 0.5:.3f}', '-i', src] if is_img else
           ['-ss', f"{c.get('vao', 0):.3f}", '-t', f'{dai * toc + 0.5:.3f}', '-i', src])
    z, x, y = zoom_expr(fx, n)
    vf = []
    if not is_img:
        vf.append(f'setpts=(PTS-STARTPTS)/{toc}')
    if c['src'] in CAT_TRUOC:
        vf.append(CAT_TRUOC[c['src']])
    vf += [f'fps={FPS}',
           f'scale={W}:{H}:force_original_aspect_ratio=increase', f'crop={W}:{H}',
           'tpad=stop_mode=clone:stop_duration=3',
           f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS}"]
    loc = c.get('loc')
    if loc == 'xam-toi':           # cảnh "nỗi đau": rút màu, tối, lạnh
        vf.append('eq=saturation=0.25:brightness=-0.06:contrast=1.1')
    elif loc == 'tuoi':            # cảnh xanh tươi: tăng màu nhẹ
        vf.append('eq=saturation=1.25:contrast=1.06')
    elif loc == 'dem':             # "đêm neon": tương phản cao, tối nền, góc tối — để chữ neon nổi
        vf.append('eq=contrast=1.18:saturation=1.22:brightness=-0.07:gamma=0.95,vignette=PI/4.5')
    elif loc == 'dem-xam':         # đêm + rút màu (đoạn đất xấu)
        vf.append('eq=contrast=1.25:saturation=0.15:brightness=-0.10,vignette=PI/4')
    if 'xoay-vao' in fx:           # cảnh sau xoay vào (−14° → 0) trong 0.2s, đi kèm zoom-giat để che góc
        vf.append("rotate=a='if(lt(t,0.2),-0.25*(1-t/0.2)*(1-t/0.2),0)':c=black")
    if 'nhay-trang' in fx:
        vf.append('fade=t=in:st=0:d=0.18:color=white')
    if 'chop-den' in fx:
        vf.append('fade=t=in:st=0:d=0.08:color=black')
    vf += ['format=yuv420p', f'trim=end_frame={n}']
    run(['ffmpeg', '-v', 'error', '-y', *inp, '-vf', ','.join(vf), '-an',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-r', str(FPS), out])


def ve_chu(dong, mau, y_frac, out, co=118):
    """Chữ kiểu CapCut: chữ đậm, viền đen dày, từ khoá vàng. Dòng có '*' bao quanh = vàng."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sizes = []
    for s in dong:
        fs = co
        while True:
            f = ImageFont.truetype(FONT, fs)
            if d.textlength(s.strip('*'), font=f) <= W - 170 or fs <= 60:
                break
            fs -= 4
        sizes.append((s, f, fs))
    total = sum(fs * 1.12 for _, _, fs in sizes)
    yy = int(H * y_frac - total / 2)
    for s, f, fs in sizes:
        txt = s.strip('*')
        col = '#FFE11A' if (s.startswith('*') or mau == 'vang') else ('#7CFF6B' if mau == 'xanh' else 'white')
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2, yy), txt, font=f, fill=col, stroke_width=max(6, fs // 11), stroke_fill='black')
        yy += int(fs * 1.12)
    im.save(out)


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    P = cfg['nhip']['chu_ky']
    tmp = tempfile.mkdtemp(prefix='dung_')
    parts, t = [], 0.0
    overlays = []
    for i, c in enumerate(cfg['canh']):
        if 'den_moc' in c:                       # cảnh kéo dài tới đúng mốc (vd. drop)
            dai = c['den_moc'] - t
        else:
            dai = c['beats'] * P if 'beats' in c else c['dai']
        f = os.path.join(tmp, f'{i:03d}.mp4')
        render_canh(c, dai, f)
        n = round(dai * FPS)
        parts.append(f)
        if c.get('chu'):
            overlays.append(dict(tu=t, den=t + n / FPS, **c['chu']))
        t += n / FPS
    for o in cfg.get('chu', []):
        overlays.append(o)
    total = min(t, cfg.get('toi_da', 30.0))
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    body = os.path.join(tmp, 'body.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', body])
    out = hoan_thien(body, overlays, total, cfg, tmp)
    shutil.rmtree(tmp)
    print(f'{out}  ({total:.2f}s, {len(parts)} cảnh, {len(overlays)} lớp chữ)')


def hoan_thien(body, overlays, total, cfg, tmp):
    """Phủ chữ + trộn nhạc/giọng (dìm nhạc, chuẩn -14 LUFS) lên video hình `body`."""
    ins, fc, last = ['-i', body], [], '0:v'
    for k, o in enumerate(overlays):
        png = os.path.join(tmp, f'chu{k}.png')
        ve_chu(o['dong'], o.get('mau', 'trang'), o.get('y', 0.30), png, o.get('co', 118))
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{total:.3f}', '-i', png]
        a, b = o['tu'], min(o['den'], total)
        hien = '' if o.get('giu') else f",fade=t=in:st={a:.3f}:d=0.06:alpha=1"
        fc.append(f"[{k + 1}:v]format=rgba{hien}[t{k}]")
        fc.append(f"[{last}][t{k}]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{k}]")
        last = f'v{k}'
    # logo góc dưới phải (vị trí người dùng tự đặt ở bản D xuất lại): rộng 170px, tâm (920, 1760)
    nlogo = 0
    if cfg.get('logo', True):
        lp = os.path.join(os.path.dirname(ROOT), 'kho-tai-nguyen', 'logo', 'xanh-dua-logo_khong-nen.png')
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{total:.3f}', '-i', lp]
        nlogo = 1
        k = len(overlays) + 1
        fc.append(f"[{k}:v]format=rgba,scale=170:-1[lg]")
        fc.append(f"[{last}][lg]overlay=x=920-w/2:y=1760-h/2[vlg]")
        last = 'vlg'
    # âm thanh
    na = len(overlays) + 1 + nlogo
    m = cfg['nhac']
    ins += ['-i', os.path.join(ROOT, m['file'])]
    tre = int(m.get('tre', 0) * 1000)
    fc.append(f"[{na}:a]adelay={tre}|{tre},volume={m.get('vol', 1.0)},afade=t=out:st={total - 0.8:.2f}:d=0.8[m]")
    giong = cfg.get('giong', [])
    for j, g in enumerate(giong):
        ins += ['-i', os.path.join(ROOT, g['file'])]
        luc = int(g['luc'] * 1000)
        fc.append(f"[{na + 1 + j}:a]atrim={g['tu']}:{g['den']},asetpts=PTS-STARTPTS,"
                  f"afade=t=out:st={g['den'] - g['tu'] - 0.05:.2f}:d=0.05,"
                  f"adelay={luc}|{luc},volume={g.get('vol', 1.0)}[g{j}]")
    if giong:
        # gộp các câu giọng đọc, rồi dìm nhạc khi giọng cất lên (ducking)
        tags = ''.join(f'[g{j}]' for j in range(len(giong)))
        fc.append(f"{tags}amix=inputs={len(giong)}:duration=longest:dropout_transition=0,"
                  f"volume={len(giong)},apad[gv]")
        fc.append("[gv]asplit[gk][gm]")
        fc.append("[m][gk]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=300:makeup=1[md]")
        fc.append("[md][gm]amix=inputs=2:duration=first:dropout_transition=0,volume=2[mx]")
    else:
        fc.append("[m]anull[mx]")
    # chuẩn độ to TikTok, chặn đỉnh để không vỡ tiếng
    fc.append("[mx]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[a]")
    out = os.path.join(ROOT, 'out', cfg['ten'] + '.mp4')
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc),
         '-map', f'[{last}]', '-map', '[a]', '-t', f'{total:.3f}',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
    return out


if __name__ == '__main__':
    main(sys.argv[1])
