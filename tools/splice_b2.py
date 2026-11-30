#!/usr/bin/env python3
"""Âm thanh bản 2 (Long Họ Huỳnh - "Cứ Đi Rồi Sẽ Đến" Version 2): 1 s im lặng + M[24.819, 86.3) của bài gốc, −14 LUFS.

Lưới phách khớp theo onset phần nhạc đệm (demucs no_vocals) trên 20–230 s: chu kỳ 0.506 s (118.6 BPM),
phách n ở 0.025 + n·0.506, ô nhịp j ở 0.531 + j·2.024. Cấu trúc (so giai điệu giọng theo ô nhịp + mật độ
âm tiết): verse 1 ô 16–31, điệp khúc ô 32–39, ngân nga 40–55; verse 2 ô 56–63, điệp khúc 64–71, đoạn chuyển
có lời 72–81, điệp khúc hát mộc 82–89 (nhạc đệm gần như tắt ở 83–88); từ ô 90 (3:02) chỉ còn ngân nga: TRÁNH.
Lời (script/loi_bai_hat_cu_di.md) khớp bằng MMS_FA trên giọng demucs, mỗi câu 2 ô nhịp, vào sau đầu ô ~1,5 phách:
verse 1 "Trên một chiếc xe máy…" 33.64 / 37.77 / 41.63 / 45.74; verse 2 "Dừng chân ở bên đèo…" 49.96 / 54.03 /
57.89 / 61.94; điệp khúc "Em ơi ta giống như là đôi chim…" 66.06 / 70.55 / 74.61 / 78.59, "Cứ đi rồi sẽ đến"
82.48–85.02. Sau đó ngân nga 85–113; ô 72–81 (146–166) không khớp lời nào.
Đoạn dùng: ô 12 → 86.3 s. Mở màn = nhạc dạo (ô 12–15), build = verse 1 (ô 16–23), lật phong cách = verse 2
(ô 24, nhạc đệm dày lên), tường ảnh = điệp khúc (ô 32), kết: HAPPY BIRTHDAY trên "nhiều niềm tin nhân lên",
chân dung ký tự trên "Cứ đi rồi sẽ đến".
M = giây trong bài gốc, F = giây trong phim: F = M − 23.819.
Đầu ra: audio/ban2.wav, audio/ban2.mp3, data/audio_b2.json.
"""
import json, os, subprocess
import librosa, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONG = os.path.join(ROOT, 'assets/ban2/music/cu_di_roi_se_den.mp3')
VOC = os.path.join(ROOT, 'assets/ban2/music/sep/htdemucs/cu_di_roi_se_den/vocals.wav')
M0, M1, LEAD, FADE = 24.819, 86.3, 1.0, 1.2
P = 0.506
OFF = LEAD - M0


def main():
    wav, mp3 = os.path.join(ROOT, 'audio/ban2.wav'), os.path.join(ROOT, 'audio/ban2.mp3')
    os.makedirs(os.path.dirname(wav), exist_ok=True)
    dur = LEAD + (M1 - M0)
    af = (f"atrim={M0}:{M1},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={M1 - M0 - FADE}:d={FADE},"
          f"adelay={int(LEAD * 1000)}:all=1,apad=whole_dur={dur},loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SONG, '-af', af, '-ac', '2', wav], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-b:a', '256k', mp3], check=True)

    y, sr = librosa.load(wav, sr=22050)
    v, _ = librosa.load(VOC, sr=22050, offset=M0, duration=M1 - M0)
    v = np.concatenate([np.zeros(int(LEAD * sr)), v])
    D = len(y) / sr
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=220)); f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    t = np.arange(S.shape[1]) * 220 / sr; g = np.arange(int(D * 100) + 1) / 100

    def norm(x):
        return np.clip(x / max(np.percentile(x, 99), 1e-6), 0, 1.2)

    def band(a, b):
        return norm(np.sqrt((S[(f >= a) & (f < b)] ** 2).sum(0)))

    feat = {k: np.interp(g, t, x) for k, x in dict(rms=band(0, 11000), low=band(0, 150), mid=band(150, 2000), high=band(4000, 11000)).items()}
    rv = librosa.feature.rms(y=v, hop_length=220)[0]; feat['vocal'] = np.interp(g, np.arange(len(rv)) * 220 / sr, norm(rv))
    feat['drums'] = feat['low']; feat['bass'] = feat['low']; feat['other'] = feat['mid']
    k0 = int(np.ceil((0 - LEAD) / P))
    beats = [round(LEAD + k * P, 4) for k in range(0, int((D - LEAD) / P) + 1)]
    on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=220); ot = librosa.times_like(on, sr=sr, hop_length=220)
    pk = librosa.util.peak_pick(on, pre_max=8, post_max=8, pre_avg=40, post_avg=40, delta=1.0, wait=12)
    lo = np.sqrt((S[f < 150] ** 2).sum(0)); lo = lo / np.percentile(lo, 99)
    kick = [[float(ot[p]), float(min(1, lo[min(p, len(lo) - 1)]))] for p in pk if lo[min(p, len(lo) - 1)] > 0.45]
    von = librosa.onset.onset_strength(y=v, sr=sr, hop_length=220); vt = librosa.times_like(von, sr=sr, hop_length=220)
    vpk = librosa.util.peak_pick(von, pre_max=4, post_max=4, pre_avg=20, post_avg=20, delta=0.8, wait=8)
    vocal = [[round(float(vt[p]), 3), 1.0] for p in vpk if vt[p] >= LEAD]
    F = lambda m: round(m + OFF, 4)
    out = dict(duration=round(D, 4), bpm=round(60 / P, 3), fps=100, beats=beats, downbeats=beats[::4],
               sections=[dict(name='open', start=0, end=F(32.915)), dict(name='build', start=F(32.915), end=F(49.107)),
                         dict(name='chorus1', start=F(49.107), end=F(65.299)), dict(name='chorus2', start=F(65.299), end=F(77.443)),
                         dict(name='outro', start=F(77.443), end=round(D, 4))],
               onsets=dict(kick=kick, snare=[], hat=[], vocal=vocal),
               source='splice_b2.py', **{k: x.round(4).tolist() for k, x in feat.items()})
    json.dump(out, open(os.path.join(ROOT, 'data/audio_b2.json'), 'w'))
    print(f'xong: {wav} ({D:.3f} s), {len(beats)} phách, {len(kick)} kick; điệp khúc F={F(49.107)} / {F(65.299)}')


if __name__ == '__main__':
    main()
