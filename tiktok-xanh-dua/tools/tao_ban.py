#!/usr/bin/env python3
"""Sinh kịch bản dựng (JSON) cho các bản A/B/C từ cùng một kho cảnh.

Mỗi bản = hook riêng (trước drop) + các khối thân dùng chung, cắt theo nhịp nhạc.
Đổi thứ tự khối / đổi hook / đổi nhạc là ra video mới.
Chạy:  python3 tools/tao_ban.py   rồi   python3 tools/dung.py tools/ban_A.json
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
GIONG = 'giong/voice1_hook_ABC.mp3'
# Câu dùng chung trong file giọng: "siêu rẻ, siêu nhẹ, siêu tiện lợi"
SIEU = dict(tu=8.55, den=10.95)

NHAC = {
    'A': dict(file='nhac/A_cuc-gach__67-FUNK__drop-1.2s-4.7s-23.2s.m4a', chu_ky=0.4615, drop_file=1.363),
    'B': dict(file='nhac/B_noi-dau__PHONK-BRASILEIRO-FRESCO__drop-2.0s-18.5s.m4a', chu_ky=0.4615, drop_file=2.02),
    'C': dict(file='nhac/C_boc-hang__Thay-Bao-Khong-Nen-AM-Remix__drop-1.2s.m4a', chu_ky=0.4348, drop_file=0.64),
}

# ---- các khối thân (beats = số nhịp) ----
NO_BUNG = [  # viên gặp nước nở bung, tua nhanh
    dict(src='c16', vao=3.6, beats=2, toc=3.5, fx=['zoom-giat', 'nhay-trang'], chu=dict(dong=['ĐỔ NƯỚC VÀO', '*LÀ NỞ!*'])),
    dict(src='c00', vao=3.0, beats=2, toc=4.5, fx=['zoom-giat'], chu=dict(dong=['ĐỔ NƯỚC VÀO', '*LÀ NỞ!*'])),
    dict(src='c48', vao=4.6, beats=2, toc=3.0, fx=['zoom-giat'], chu=dict(dong=['*NỞ BUNG*', 'CẢ CHẬU'])),
    dict(src='c35', vao=3.8, beats=2, toc=4.5, fx=['zoom-giat'], chu=dict(dong=['*NỞ BUNG*', 'CẢ CHẬU'])),
    dict(src='c25', vao=4.6, beats=1, toc=2.0, fx=['chop-den']),
    dict(src='c39', vao=4.0, beats=1, toc=3.0, fx=['zoom-giat']),
]
TOI_XOP = [  # cận tay bóp tơi — giọng "siêu rẻ, siêu nhẹ, siêu tiện lợi" vào đây
    dict(src='c28', vao=6.6, beats=3, toc=1.2, fx=['rung-nhe'], chu=dict(dong=['*TƠI XỐP*'])),
    dict(src='c34', vao=8.0, beats=2, toc=1.0, fx=['zoom-giat'], chu=dict(dong=['*SẠCH – NHẸ*'])),
    dict(src='c12', vao=5.0, beats=3, toc=1.5, fx=['day-vao'], chu=dict(dong=['*GIỮ ẨM LÂU*'])),
]
NOI_DAU = [  # đất thường: nén cứng, nứt, nặng, bẩn
    dict(src='c41', vao=4.6, beats=3, toc=1.3, loc='xam-toi', fx=['day-vao'], chu=dict(dong=['ĐẤT THƯỜNG?', '*NÉN CỨNG – NỨT NẺ*'])),
    dict(src='c40', vao=5.2, beats=3, toc=1.5, loc='xam-toi', fx=['rung'], chu=dict(dong=['*NẶNG – BẨN NHÀ*'])),
]
LEN_XANH = [  # ươm, trồng, cây lên
    dict(src='c15', vao=2.5, beats=4, toc=2.0, loc='tuoi', fx=['zoom-giat', 'nhay-trang'], chu=dict(dong=['*ƯƠM HẠT*', 'GIÂM CÀNH'])),
    dict(src='c00', vao=22.0, beats=2, toc=4.0, loc='tuoi', fx=['zoom-giat'], chu=dict(dong=['*TRỒNG RAU*'])),
    dict(src='c38', vao=2.0, beats=3, toc=1.5, loc='tuoi', fx=['day-vao'], chu=dict(dong=['*LÊN XANH MƯỚT*'])),
    dict(src='c00', vao=34.5, beats=2, toc=2.0, loc='tuoi', fx=['zoom-giat'], chu=dict(dong=['*LÊN XANH MƯỚT*'])),
]
GIA = [  # giá + combo
    dict(src='c30', vao=2.5, beats=4, toc=1.0, fx=['zoom-giat', 'nhay-trang'], chu=dict(dong=['COMBO 10 VIÊN', '*CHỈ TỪ 8K/VIÊN*'], y=0.24)),
    dict(src='c37', vao=7.8, beats=2, toc=1.0, fx=['zoom-giat', 'rung'], chu=dict(dong=['*COMBO 10*', 'BÁN CHẠY NHẤT'], y=0.24)),
    dict(src='c18', vao=0.5, beats=3, toc=1.3, fx=['zoom-giat'], chu=dict(dong=['*50–60 LÍT ĐẤT*', 'CHỈ TỪ 80K'], y=0.24)),
]
CTA = dict(dong=['BẤM GIỎ XEM', '*GIÁ SALE HÔM NAY*'], y=0.24)
CTA_GIU = dict(CTA, giu=True)
KET = dict(dong=['*XANH DỪA*', 'GIÁ THỂ XƠ DỪA NÉN'], y=0.24, mau='trang', giu=True)
KEU_GOI = [  # kêu gọi + chớp lại các cảnh đẹp, chữ đứng yên, hình đổi theo nhịp
    dict(src='c19', vao=6.2, beats=4, toc=1.0, fx=['zoom-giat'], chu=CTA),
    dict(src='c16', vao=6.0, beats=2, toc=1.5, fx=['zoom-giat'], chu=CTA_GIU),
    dict(src='c38', vao=4.0, beats=2, toc=1.0, loc='tuoi', fx=['zoom-giat'], chu=CTA_GIU),
    dict(src='c13', vao=7.0, beats=2, toc=1.0, fx=['zoom-giat'], chu=KET),
    dict(src='c00', vao=36.0, beats=2, toc=1.0, loc='tuoi', fx=['zoom-giat'], chu=KET),
    dict(src='c22', vao=1.5, beats=4, toc=1.0, fx=['zoom-giat'], chu=KET),
]

# ---- hook riêng từng bản (trước drop) ----
HOOK = {
    'A': dict(  # Cục gạch: "Đổ nước vào cục gạch siêu rẻ… và nhìn này"
        drop=2.60, giong=[dict(file=GIONG, tu=0.0, den=2.58, luc=0.05)],
        canh=[dict(src='c13', vao=4.2, dai=0.85, fx=['day-vao'], chu=dict(dong=['ĐỔ NƯỚC VÀO', '*CỤC GẠCH*', 'SIÊU RẺ NÀY...'])),
              dict(src='img_bao', dai=0.80, fx=['zoom-giat'], chu=dict(dong=['ĐỔ NƯỚC VÀO', '*CỤC GẠCH*', 'SIÊU RẺ NÀY...'])),
              dict(src='c14', vao=1.6, den_moc=True, fx=['zoom-giat'], chu=dict(dong=['...VÀ NHÌN NÀY!']))],
        than=[NO_BUNG, TOI_XOP, NOI_DAU, LEN_XANH, GIA, KEU_GOI]),
    'B': dict(  # Nỗi đau: "Giâm cành mãi không lên? Không phải tại tay, tại đất"
        drop=3.45, giong=[dict(file=GIONG, tu=2.95, den=6.15, luc=0.15)],
        canh=[dict(src='img_dat', dai=1.20, loc='xam-toi', fx=['day-vao'], chu=dict(dong=['GIÂM CÀNH', '*MÃI KHÔNG LÊN?*'])),
              dict(src='c41', vao=5.0, dai=0.95, loc='xam-toi', fx=['rung-nhe'], chu=dict(dong=['KHÔNG PHẢI TẠI TAY...'])),
              dict(src='c40', vao=5.6, den_moc=True, loc='xam-toi', fx=['rung'], chu=dict(dong=['*TẠI ĐẤT!*']))],
        than=[[dict(src='c31', vao=7.4, beats=2, toc=1.0, fx=['zoom-giat', 'nhay-trang'], chu=dict(dong=['THỬ CÁI NÀY XEM']))],
              NO_BUNG, TOI_XOP, LEN_XANH, GIA, KEU_GOI]),
    'C': dict(  # Bóc hàng: "Đặt mua đất trồng cây… ship về cục gạch??"
        drop=1.75, giong=[dict(file=GIONG, tu=6.12, den=7.56, luc=0.10)],
        canh=[dict(src='img_bao', dai=0.90, fx=['day-vao'], chu=dict(dong=['ĐẶT MUA', 'ĐẤT TRỒNG CÂY...'])),
              dict(src='c37', vao=7.6, den_moc=True, fx=['rung-nhe'], chu=dict(dong=['ĐẶT MUA', 'ĐẤT TRỒNG CÂY...']))],
        than=[[dict(src='c33', vao=5.2, beats=3, toc=1.0, fx=['zoom-giat', 'rung'], chu=dict(dong=['...SHIP VỀ', '*CỤC GẠCH??*'])),
               dict(src='c20', vao=1.4, beats=2, toc=1.3, fx=['zoom-giat'], chu=dict(dong=['ĐỔ NƯỚC VÀO THỬ...']))],
              NO_BUNG, TOI_XOP, NOI_DAU, LEN_XANH, GIA, KEU_GOI]),
}


def frames(s):
    return round(s * FPS) / FPS


for k, h in HOOK.items():
    n = NHAC[k]
    P = n['chu_ky']
    canh, t = [], 0.0
    for c in h['canh']:
        c = dict(c)
        if c.pop('den_moc', None):
            c['den_moc'] = h['drop']
            t = frames(h['drop'])
        else:
            t += frames(c['dai'])
        canh.append(c)
    giong = list(h['giong'])
    for khoi in h['than']:
        if khoi is TOI_XOP:  # câu "siêu rẻ, siêu nhẹ, siêu tiện lợi" vào đầu khối tơi xốp
            giong.append(dict(file=GIONG, luc=round(t + 0.1, 3), vol=1.0, **SIEU))
        for c in khoi:
            canh.append(dict(c))
            t += frames(c['beats'] * P)
    while t < 30.0:  # kéo dài cảnh kết cho đủ 30s, theo nhịp
        canh[-1]['beats'] += 1
        t += frames(P)
    cfg = dict(ten=f'XanhDua_{k}_v03', toi_da=30.0, nhip=dict(chu_ky=P),
               nhac=dict(file=n['file'], tre=round(h['drop'] - n['drop_file'], 3), vol=1.0),
               giong=[dict(g, vol=g.get('vol', 1.0) * 1.0) for g in giong], canh=canh)
    p = os.path.join(ROOT, 'tools', f'ban_{k}.json')
    json.dump(cfg, open(p, 'w'), ensure_ascii=False, indent=1)
    print(p, f'dài {t:.2f}s (cắt còn 30s)')
