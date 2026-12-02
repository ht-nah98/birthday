#!/usr/bin/env python3
"""Dựng bản có lớp hiệu ứng ánh sáng: hình (dung_luot) → hiệu ứng LED/neon (led_fx) → nhạc + logo (dung).

Dùng:  python3 tools/dung_led.py tools/ban_E2.json
"""
import json, os, shutil, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dung, dung_luot, led_fx  # noqa: E402


def main(p):
    cfg = json.load(open(p))
    t0 = time.time()
    body, _, total, tmp = dung_luot.dung_hinh(cfg)
    print(f'  hình xong ({time.time() - t0:.0f}s)', flush=True)
    fxv = os.path.join(tmp, 'fx.mp4')
    led_fx.ap_dung(body, fxv, cfg['fx'], cfg['nhip']['chu_ky'], cfg['nhip']['pha'], total)
    print(f'  hiệu ứng xong ({time.time() - t0:.0f}s)', flush=True)
    out = dung.hoan_thien(fxv, [], total, cfg, tmp)
    shutil.rmtree(tmp)
    print(f'{out}  ({total:.2f}s, {time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main(sys.argv[1])
