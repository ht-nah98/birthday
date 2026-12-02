# Kinh nghiệm làm video ngắn TikTok — Xanh Dừa

Đúc kết từ các bản A → E v2 (30/11/2026). Đọc trước khi làm video mới.

## 1. Người dùng muốn gì (đã xác nhận qua phản hồi)

| Điều | Bằng chứng |
|---|---|
| **Nhạc Việt luôn được ưu tiên** (remix/DJ Việt trong kho nhạc thương mại) | "lúc nào cũng ưu tiên nhạc việt nam", "Nhạc việt nam luôn hay" |
| Nhạc phải **"chất"**, bắt tai theo vibe, **không phải nhạc có lời mô tả sản phẩm** | Đã gạt bỏ bản Suno có lời "Xanh Dừa ơi…" |
| Lời bán hàng giao cho **giọng AI (ElevenLabs)** hoặc chỉ để chữ dẫn chuyện | "Lời có thể dùng voice AI được mà" |
| **Độ dài tự do, chỉ cần dưới 1 phút** (không bắt buộc 30s) | "Không nhất thiết video nào cũng 30s… miễn ít hơn 1p là được" (01/12) |
| **Opening thật mạnh, cắt giựt theo nhịp** | Yêu cầu ngay từ đầu |
| Thích kiểu **lướt ảnh / chuyển cảnh khớp nhạc** (bản D) | "Video D làm rất ưng" |
| **Mỗi video phải đổi mới**: hiệu ứng ánh sáng, LED chạy viền chữ, nháy theo nhịp, kết hợp nhiều kỹ thuật | Đã chê E v01 vì "dùng nguyên template video cũ" |
| Tôi **tự chọn cảnh trong kho** để dựng, không bắt người dùng quay thêm | "video bạn tự lựa trong kho mà tôi cung cấp" |
| Logo đặt **góc dưới phải** (rộng ~170px, tâm 920,1760) | Bản D người dùng tự xuất lại |

## 2. Quy trình đã chạy tốt

1. **Chọn nhạc trước, dựng hình theo nhạc.** Đo BPM, lưới nhịp theo tiếng kick (lọc dưới 150Hz) và vị trí drop (bass tăng vọt sau một khoảng lặng). Cắt nhạc sao cho **drop rơi đúng lúc câu hook vừa dứt** (khoảng 2.5–3.5s).
2. **Mọi ranh giới cảnh đều đặt theo số nhịp** (`beats`), không theo giây. Drop thứ hai phải rơi đúng đầu một đoạn; kịch bản có `assert` kiểm tra.
3. **Hook riêng + thân dùng chung** cho phép A/B test 3 hook với chi phí thấp. Nhưng **phong cách hình phải khác nhau giữa các video**.
4. Dựng xong luôn **tự kiểm tra**:
   - Ảnh tổng hợp mỗi 0.5s cho cả video.
   - Soi từng khung quanh các drop.
   - Đo độ to (mục tiêu -14 LUFS, đỉnh ≤ -1.5 dB).
   - Cho máy nghe lại giọng đọc (whisper) để chắc không bị nhạc lấn.

## 3. Bộ công cụ (thư mục `tools/`)

| File | Làm gì |
|---|---|
| `dung.py` | Cắt clip, zoompan (zoom giật, đẩy máy, rung), màu, chữ PNG, **hoan_thien**: chữ + nhạc + giọng (dìm nhạc khi có giọng) + -14 LUFS + logo |
| `dung_luot.py` | Đoạn kiểu `the` (chồng polaroid), `doi` (chia đôi), `ba` (3 dải dọc), `kinh` (khung kính), nối bằng xfade đặt giữa nhịp |
| `led_fx.py` | Vẽ hiệu ứng ánh sáng từng khung: chữ neon, LED chạy viền, thanh đo, chớp theo nhịp, drop (nháy, tách màu, vòng sóng), light leak, vệt sáng quét, hạt sáng, glitch, mũi tên |
| `dung_led.py` | Chạy 3 lớp: hình → hiệu ứng → nhạc và logo |
| `tao_ban*.py` | Kịch bản từng bản (A/B/C, D, E, E2) |
| `kho.json` | Mã ngắn trỏ tới file trong kho (`~/Desktop/Tiktok - Xanh Dừa/kho-tai-nguyen/`) |

## 4. Bẫy kỹ thuật đã gặp (đừng vấp lại)

| Bẫy | Cách xử lý |
|---|---|
| Ảnh chữ PNG 1 khung + `fade` → chữ trong suốt suốt video | Đưa PNG vào với `-loop 1 -t <tổng>` |
| `amix` rồi nhân âm lượng lên → vỡ tiếng (đỉnh +8 dBFS) | `sidechaincompress` để dìm nhạc + `loudnorm=I=-14:TP=-1.5` |
| Không có giọng → `aresample` lỗi chọn kênh | Thêm `aformat=channel_layouts=stereo` |
| xfade bắt đầu sớm TD/2 → nội dung đoạn sau hiện sớm, lệch nhịp | Lùi nội dung đoạn sau TD/2 (đã làm trong `dung_luot`) |
| Font NotoSans-CondensedBlack **không có ①②③**, emoji | Viết "BƯỚC 1", vẽ vòng tròn bằng code |
| Clip quay màn hình story (vthat02/c00) dính thanh tiêu đề, icon | `CAT_TRUOC` theo **đúng mã đang dùng** |
| Chữ có khung LED tràn mép | Chừa lề 300px khi `led=True` |
| ffmpeg 4.4 **không có** xfade `zoomin` | Tự làm: `zoom-giat` + `xoay-vao` + chớp |
| Ảnh điện thoại có EXIF xoay | Đã xoay sẵn khi nhập kho (`ImageOps.exif_transpose`) |
| Creative Center báo **HTTP 431** | Cookie phình to. Chép profile Chrome ra thư mục riêng rồi xóa cookie theo dõi trên bản chép. Đóng cổng 9555 khi xong |
| **Dựng song song nạp cả clip dài vào RAM → `systemd-oomd` tắt luôn terminal của người dùng** (01/12, 2 lần) | Chỉ nạp đúng khúc cần (`clip(src, a, dai)`), ≤ 6 tiến trình, và luôn chạy dựng trong `systemd-run --user --scope -p MemoryMax=16G` để nếu tràn thì chỉ lệnh dựng bị tắt |
| Ảnh nhóm/ăn cơm có mặt người trong kho | Không dùng cho quảng cáo |

## 5. Nhạc

- Nguồn: **TikTok Commercial Music Library** (lọc khu vực Vietnam). Link: https://ads.tiktok.com/business/creativecenter/music
- **Không cần đăng nhập** (kiểm 01/12): danh sách và link nghe thử vẫn trả về. Cách lấy: chèn hook `fetch`/`XHR` bằng `Page.addScriptToEvaluateOnNewDocument`, gom response `CreativeOne/Inspiration/Music/List` (có `musicUrl`, `duration`, `mood`), chọn vùng Vietnam, gõ vào ô `Input music name` rồi bấm `Search`. Tìm theo từ tiếng Việt (mẹ, gia đình, nắng, bình yên…) hiệu quả hơn lọc mood. File tải về là m4a dù link không có đuôi.
- Lệnh `pkill -f "...9557"` tự giết chính shell (chuỗi có trong lệnh) → dùng mẫu `[r]emote-debugging-port=9557`.
- Đã dùng:

| Bài | BPM | Video |
|---|---|---|
| 67 FUNK | ~130 | A |
| PHONK BRASILEIRO FRESCO | ~130 | B |
| Thầy Bảo Không Nên (AM Remix) | 138 | C, bản người dùng đăng |
| Nhớ Người Hay Nhớ (Special Remix) | 135 | D, cắt từ giây 13.7 |
| Anh Nói Hay Em Nói (DJ SS & DJ AM Remix) | 140 | E, cắt từ giây 13.9 |

- Bản F (v05): **Nhân Duyên Trời Ban** (138.7 BPM), file E2; drop nhịp 5 và 41, khoảng lặng nhịp 33–41.
- Bản G: **Búp Non Của Gia Đình** (Tạ Quang Thắng, Happy/Pop, đo 93.0 BPM pha 0.18 s), dùng từ giây 0. Tên bài khớp ý "mầm non + gia đình".
- Ứng viên ấm/nhẹ còn để dành: Hạnh Phúc Ngọt Ngào (Dấu Vân Tay, 103 BPM, đều), Bình Yên Nơi Góc Nhỏ (H2O Dreams, Healing), Điệp Khúc Mùa Xuân (TRAN SY TAM Acoustic, 86 BPM), Green Niềm Hạnh Phúc (89 BPM), Cảm Nắng (SUNi).
- Còn chưa dùng: The Magic Bomb (Hoàng Read).
- Khi đăng phải **gắn lại đúng bài trong kho nhạc TikTok**; file trong máy chỉ để dựng nháp.

## 6. Thông tin sản phẩm dùng được (theo infographic của shop)

- **1 viên nở khoảng 4–5 kg giá thể; combo 10 ≈ 50–60 lít** (người dùng xác nhận 30/11). Infographic ghi 6–7 lít/viên và 60–70 lít/combo 10, **cao hơn thực tế → không dùng số đó**.
- Ngâm với **~3 lít nước**, chờ **10–15 phút**.
  **QUY TẮC GIÁ MỚI NHẤT (người dùng chốt 01/12/2026):** giá đã tăng từ 30/11 (combo 10 sau voucher ≈ 9,6k/viên) → ghi **"CHƯA TỚI 10K MỖI VIÊN" + "MUA COMBO 10"**. Không dùng "CHỈ TỪ 8K/80K" nữa; không bao giờ để giá lẻ 15k. Kho câu chữ: `LOI-VAN.md`.
- ❌ Đã bỏ "1 VIÊN CHỈ TỪ 15K" và "COMBO 5 BÁN CHẠY NHẤT" vì sai so với dữ liệu.

## 7. Bảng kiểm trước khi giao video

- [ ] Phong cách hình **khác** video trước (bố cục, kiểu chữ, chuyển cảnh, hiệu ứng ánh sáng)
- [ ] Nhạc Việt, drop rơi đúng nhịp, cảnh cắt theo nhịp
- [ ] Hook trong 2–3s đầu, câu hỏi hoặc điều gây tò mò, ăn khớp với drop
- [ ] Chữ không tràn mép, nằm trong vùng an toàn, đủ dấu tiếng Việt
- [ ] Không dính giao diện của nguồn (story, watermark)
- [ ] Âm lượng -14 LUFS, đỉnh ≤ -1.5 dB; giọng (nếu có) nghe rõ
- [ ] Logo góc dưới phải; nhắc người dùng xác nhận giá, gắn nhãn AI, chọn lại nhạc khi đăng

## 8. Tìm hiểu thêm: kỹ thuật edit short cho TikTok Shop (30/11/2026)

Mức tin cậy: các số liệu chính thức lấy từ TikTok for Business. CapCut chỉ mô tả hiệu ứng, không cho thông số.
Mọi con số về thời lượng speed ramp, độ rung, flash đều **chưa có nguồn**, chỉ là điểm xuất phát để A/B test.

### Có nguồn chính thức (TikTok)
- **3 giây đầu phải nêu giá trị chính.** 90% hiệu quả ghi nhớ quảng cáo nằm trong 6 giây đầu. Sản phẩm xuất hiện trên màn hình gắn với thiện cảm thương hiệu +65%.
  https://ads.tiktok.com/help/article/creative-best-practices · https://ads.tiktok.com/business/en-US/blog/creative-best-practices-top-performing-ads
- **Tốc độ chữ: 5–10 chữ mỗi giây.**
- Quảng cáo thương mại điện tử có **nhiều cảnh** gắn với chuyển đổi +38% so với một người nói liền một cảnh. **CTA bằng chữ** gắn với +152%. **Voiceover kèm ưu đãi** gắn với +87%.
  https://ads.tiktok.com/business/en-US/blog/creative-that-drives-conversions
- **Độ dài 21–34 giây** gắn với chuyển đổi +280%. Đây là dữ liệu cũ năm 2021.
- Các định dạng chạy tốt cho Shop: trend, vấn đề → giải pháp, mẹo, demo, đập hộp. Cấu trúc: hook → chứng minh → CTA khẩn cấp (ưu đãi có hạn, freeship).
  https://ads.tiktok.com/business/en-US/blog/tiktok-short-video-best-practice
- **GMV Max** là loại chiến dịch mặc định từ tháng 7/2025 và tự thử nghiệm creative. Mỗi nhóm quảng cáo cần **3–5 video, thêm video mới hằng tuần**.
  https://ads.tiktok.com/help/article/best-practices-for-video-shopping-ads-with-tiktok-shop
- Tài khoản doanh nghiệp **bắt buộc dùng Commercial Music Library**. Remix trên thị trường thường **không có** trong thư viện này.
  https://ads.tiktok.com/help/article/commercial-music-library

### Xu hướng CapCut 2026 (mô tả định tính)
Gồm: velocity (slow-mo kết hợp speed ramp quanh beat), beat sync, glitch/RGB split, zoom shake, smooth swipe/spin, before & after (mask, motion blur), slow-mo + blur.
https://www.capcut.com/help/capcut-transitions

### So với cách mình đang làm: **cần sửa / bổ sung**

| # | Việc | Hiện trạng | Hướng làm |
|---|---|---|---|
| 1 | **Vùng an toàn của chữ** (mẫu TikTok: trên 240, dưới 660, trái/phải 120; cột nút bên phải từ y≈840) | Chữ ở y≈230 hơi cao. Thanh đo LED đặt ở x 945–1040, y 680–1380, **nằm đè cột nút** | Đặt chữ trong vùng x 120–960, y 240–1260. Chuyển thanh đo sang bên trái |
| 2 | **SFX** (whoosh trước điểm cắt, impact/pop khi hiện chữ giá, riser trước CTA) | Chưa có | Thêm lớp SFX bám lưới nhịp, xoay vòng 2–3 mẫu. Cần nguồn SFX miễn phí bản quyền |
| 3 | **Speed ramp kiểu velocity** (nhanh giữa hai beat, chậm quanh beat) | Mới chỉ tua nhanh đều | Làm `toc` theo đường cong bằng cách nội suy lại PTS; thử 1.0x → 3x → 1.0x trong 0.5–0.6s |
| 4 | **Bằng chứng xã hội** (đánh giá sao, số đã bán, review thật) | Chưa có | Xin người dùng ảnh chụp đánh giá hoặc số đơn trên shop |
| 5 | **CTA khẩn cấp** (voucher, freeship, có hạn) | Mới có "Bấm giỏ hàng" | Hỏi người dùng ưu đãi đang chạy rồi đưa vào chữ và lời |
| 6 | **Nhiều biến thể cho GMV Max** | Đã có A/B/C (3 hook) | Mỗi tuần làm 3–5 bản: đổi hook, cảnh mở, thứ tự cảnh |
| 7 | **Hook xuất hiện từ khung đầu tiên** | Bản E v2 cho chữ bật lúc 0.12s | Cho chữ hiện ngay khung 0 |
| 8 | **Before/after bằng mask trượt** | Mới dùng chia đôi | Thêm vệt trượt ngang mép mềm 20–40px, viên khô sang xơ đã nở |

Gợi ý Việt Nam (blog affiliate, tin cậy trung bình): lời thân mật như "bạn báo trước khi voucher hết", đưa giá và voucher sớm.
Ví dụ chữ: "Có đáng tiền không?", "Test thật, không PR lố", "Mua lẹ kẻo hết mã". https://affninja.com/tiktok-shop-vietnam-affiliate-funnel/

## 9. Bản F (v05, 01/12/2026) — đố vui + cắt dán giấy stop-motion

- `tools/giay_fx.py` (sticker viền trắng, băng giấy xé, xé trang, đục lỗ, whip, nét bút, pháo giấy) + `tools/ban_F.py`. Vẽ mỗi khung bằng hàm thuần, chạy 12 tiến trình, khoảng 40 giây/bản.
- Đã áp dụng mục 8: hook có chữ từ khung 0, SFX tự tổng hợp, velocity, before/after mép rách.
- Khoảng lặng của nhạc = đồng hồ chờ 15 phút; drop 2 = nở bung.
- Soi chữ trên sản phẩm AI trước khi dùng (c30 ghi sai "COCONUT CONY"). Thứ tự cảnh phải đúng logic: viên khô → tưới → nứt → nở.
- Ý kiến người dùng: chưa có.

## 10. Bản G (01/12/2026) — nhật ký 30 ngày, máy ảnh phim

- `tools/ban_G.py`: LUT phim ấm, hạt, vignette, gate weave, light leak, vệt cháy phim ở đổi chương, tem "NGÀY xx" cam số lăn, chữ viết tay Dancing Script lộ dần trái → phải, CTA polaroid.
- Kịch bản đặt theo **nhịp** (bảng `D`, `CHU`, `CHUYEN_SANG`, `DOI_NGAY`, `CTA0`, `HET`); đổi nhạc khác BPM thì phải co giãn lại số nhịp cho tổng < 60 s.
- Bẫy: công thức lộ chữ `p=(b-b0)/1.1` vượt 1 trong khi chữ còn phải hiện → chữ biến mất giữa chừng. Luôn kẹp `min(1, …)`. Soi khung giữa mỗi câu, không chỉ khung đầu.
- Dòng giá dài tràn mép: tách 2 dòng "MUA COMBO 10" / "CHƯA TỚI 10K/VIÊN" (≈830 px ở cỡ 64).
- **Người dùng sửa (01/12): xơ dừa nở thật là ĐẤT TƠI MỊN màu nâu** (xem `that05_thau-xo-dua-da-no.jpg`, `vthat02` giây 11–14). **Không dùng clip AI c16** (và mọi cảnh AI cho viên nở bung thành búi sợi dài như tóc), sai thực tế. Cảnh "viên nở" luôn lấy từ hình thật: vthat02 giây 5–8.8 (ngấm nước, phồng), 11–13.6 (xới tơi), rồi ảnh that05.
- Sticker cũng dính lỗi này: **`thauno.png` (cắt từ c16) và `bung2.png` (c34, cô gái vốc xơ sợi) không dùng**; thay bằng `thau.png` (ảnh thật that05). Bản F đã sửa thành v06 (đồng hồ chờ = vthat02 giây 5–8.8, NỞ BUNG = thau thật, cảnh giá = viên + thau thật).

## Tổng kết ngày 01/12/2026

| Việc | Kết quả |
|---|---|
| Bản F v05 → **v06** | Thay 3 cảnh nở AI bằng hình thật |
| Bản G v01 → **v02** | Nhật ký 30 ngày kiểu phim, ~48 s, nhạc Búp Non Của Gia Đình, cảnh nở thật |
| Nén Discord < 20 MB | D, E, F (v05, v06), G (v01, v02) trong `out/discord/duoi-20MB/` |
| Kho | Thêm vai03–vai07 (mẹ con ban công, 30 ngày gieo → thu hoạch) |

**Bài học chính:** (1) xơ dừa nở = đất tơi mịn, chỉ dùng hình thật; (2) độ dài tự do < 60 s; (3) dựng trong hộp RAM; (4) kho nhạc TikTok lấy được không cần đăng nhập; (5) soi chữ ở **giữa** mỗi câu, không chỉ lúc xuất hiện.

**Việc còn mở:** D và E vẫn còn cảnh nở AI kiểu sợi (chưa sửa). Chưa có phản hồi người xem cho F, G. Bài nhạc G mới chọn theo số liệu, người dùng cần nghe lại trước khi đăng.

