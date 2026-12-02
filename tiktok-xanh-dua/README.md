# Video quảng cáo TikTok "Xanh Dừa" — kỹ thuật & kinh nghiệm

Bộ dựng video short 9:16 (ffmpeg + Python + OpenCV) cho shop giá thể xơ dừa nén, dựng theo nhịp nhạc kiểu CapCut "giựt giựt".
**Repo này chỉ chứa code và tài liệu.** Video xuất ra, nhạc (có bản quyền), ảnh và clip của shop, dữ liệu đơn hàng
và `tools/kho.json` (đường dẫn file trên máy) không đưa lên.

Đọc trước:
- [`docs/KINH-NGHIEM.md`](docs/KINH-NGHIEM.md): sở thích của người dùng, quy trình, bẫy kỹ thuật, kỹ thuật edit short đã tìm hiểu, bảng kiểm
- [`docs/LOI-VAN.md`](docs/LOI-VAN.md): kho câu chữ/lời đọc và quy tắc giá
- [`docs/KICH-BAN-GIONG.md`](docs/KICH-BAN-GIONG.md): kịch bản giọng AI (ElevenLabs)

Công cụ thêm sau (do phiên khác viết): `tools/ban_F.py` (đố vui cắt giấy), `tools/ban_G.py` (nhật ký 30 ngày), `tools/giay_fx.py`.

---

## Ghi chú dựng (bản gốc)

| Thư mục | Nội dung |
|---|---|
| `out/` | Video đã dựng: `XanhDua_A/B/C_v01.mp4` |
| `nhac/` | Đoạn nhạc 30s cắt từ kho nhạc thương mại TikTok, đã căn theo drop |
| `giong/` | Giọng đọc AI + `KICH-BAN-GIONG.md` (lời để tạo trên ElevenLabs) |
| `nguon/` | Clip quay thật + ảnh của shop (các clip AI lấy thẳng từ `Workflow Video Omini Making/phim/`) |
| `tools/kho.json` | Mã cảnh (c00…c50, img_bao, img_dat) → đường dẫn file |
| `tools/tao_ban.py` | **Sửa ở đây**: các khối cảnh, chữ, hook, nhạc của từng bản |
| `tools/dung.py` | Bộ dựng (ffmpeg): cắt theo nhịp, zoom giật, nháy trắng, rung, tua nhanh, chữ, dìm nhạc khi có giọng, chuẩn âm lượng -14 LUFS |

## Dựng lại

```bash
cd "~/Desktop/Tiktok - Xanh Dừa/video-quang-cao"
python3 tools/tao_ban.py                 # sinh tools/ban_A.json, ban_B.json, ban_C.json
python3 tools/dung.py tools/ban_A.json   # ~20 giây/bản
```

## Ra video mới từ cùng một kho

Trong `tao_ban.py`, mỗi bản = **hook** + danh sách **khối thân**
(`NO_BUNG`, `TOI_XOP`, `NOI_DAU`, `LEN_XANH`, `GIA`, `KEU_GOI`).
Để ra bản mới, bạn có thể đổi hook, đổi thứ tự khối, đổi nhạc trong `NHAC`, hoặc thay `src`/`vao` của một cảnh.
Ảnh tổng hợp cảnh để tra mã và giây: `tools/kho-anh/sheet0-3.jpg` (c03–c07 là cảnh du lịch, không dùng).

Hiệu ứng (`fx`): `zoom-giat`, `nhay-trang`, `chop-den`, `rung`, `rung-nhe`, `day-vao`, `lui-ra`.
Lọc màu (`loc`): `xam-toi` (cảnh nỗi đau), `tuoi` (cảnh cây xanh).
Chữ: dòng bọc trong `*…*` hiện màu vàng.

## Bản D — kiểu lướt ảnh (`tools/tao_ban_D.py` + `tools/dung_luot.py`)

Mỗi bản là danh sách đoạn với 3 kiểu:
- `the`: chồng ảnh khung trắng, mỗi nhịp một ảnh rơi vào, nền là chính ảnh đó làm mờ.
- `clip`: một đoạn video.
- `doi`: màn hình chia đôi trên/dưới để so sánh trước/sau.

Chuyển cảnh giữa hai đoạn đặt trong `chuyen` (tên chuyển cảnh `xfade` của ffmpeg 4.4): `slideup`, `slideleft`,
`smoothleft`, `smoothup`, `wipeup`, `circleopen`, `fadewhite`, `hblur`, `pixelize`, `squeezeh`, `radial`.
Ghi `cat` nếu muốn cắt thẳng.
Mỗi bản D dựng mất khoảng 2.5 phút, vì phần chồng ảnh được vẽ từng khung hình.
```bash
python3 tools/tao_ban_D.py && python3 tools/dung_luot.py tools/ban_D.json
```

## Bản E — "1 cục gạch = 6–7 lít" (`tools/tao_ban_E.py`)

Kiểu lướt ảnh như bản D, chữ dẫn chuyện, không giọng đọc. Nhạc E1 *Anh Nói Hay Em Nói (DJ SS & DJ AM Remix)*, 140 BPM.
Lưới nhịp lấy theo tiếng kick; hai drop rơi đúng nhịp ở 2.803s và 19.089s.
Bộ dựng đã có thêm: chữ cỡ lớn (`co`), thẻ giữ nguyên tỉ lệ cho infographic (`nguyen`), tự gắn logo.
Đoạn đứng sau một chuyển cảnh được lùi lại TD/2 để cú rơi ảnh trúng nhịp.
Lưu ý: font chữ không có ký tự ①②③, nên viết "BƯỚC 1" thay vào.

## Bản E v2 — "LED SHOW đêm neon" (`tools/tao_ban_E2.py` + `tools/dung_led.py` + `tools/led_fx.py`)

Quy trình 3 lớp: dựng hình (`dung_luot.dung_hinh`) → hiệu ứng ánh sáng vẽ từng khung hình (`led_fx.py`, cần `cv2`) → ghép nhạc và logo.
Mỗi bản dựng mất khoảng 2.5 phút.

Hiệu ứng trong `fx`:
- `chu`: chữ neon. Thêm `led` để có đèn chạy viền, `vong` để có vòng số, `quang` để chọn màu quầng sáng (xanh, vàng, hồng, cam, lam).
- `do_lit`: thanh đo LED.
- `nhip`: chớp theo nhịp. Ghi `day` để chớp dồn nửa nhịp.
- `drop`: nháy trắng, tách màu RGB và vòng sóng.
- `leak`, `quet`, `hat`, `glitch`, `mui_ten`.

Kiểu đoạn hình mới: `ba` (chia 3 dải dọc hiện theo nhịp), `kinh` (khung kính bo góc cho infographic).
Màu mới: `loc='dem'`, `loc='dem-xam'`. Hiệu ứng chuyển cảnh mới: `fx='xoay-vao'`.

**Nguyên tắc: mỗi video mới phải có ngôn ngữ hình ảnh mới, không chép khung dựng của bản trước.**

## Bản F — "đố vui cắt giấy" (`python3 tools/ban_F.py`, khoảng 40 giây) · bản hiện hành **v06** (cảnh nở dùng hình thật)

Bộ dựng `tools/giay_fx.py`; sticker ở `nguon/cat-giay/`, font ở `nguon/font/`.
Xuất khung kiểm tra: `python3 tools/ban_F.py anh <thư-mục> 1.5 18`.

## Bản G — "nhật ký 30 ngày" kiểu máy ảnh phim (`tools/ban_G.py`, ~48 giây) · bản hiện hành **v02**

Nguồn: video AI vai03–vai07 + c00, c16 (viên nở) + ảnh thật that01 cho polaroid CTA.
Nhạc và nhịp ở `tools/ban_G_nhac.json` (Búp Non Của Gia Đình, 93 BPM).
Dựng luôn trong hộp RAM để không làm sập terminal:
`systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 python3 tools/ban_G.py`
Xuất khung kiểm tra: `python3 tools/ban_G.py anh <thư-mục> 3.5 12 30`.
