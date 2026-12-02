# Kịch bản giọng đọc — tạo trên ElevenLabs

Giọng: nam, giọng Bắc, đọc nhanh, hơi "cà khịa" kiểu review (giống file `voice1_hook_ABC.mp3` đang dùng).
Cài đặt gợi ý: Stability 40–50, Similarity 80–100, Style 20–30, Speed 1.05–1.1.

**Mỗi câu xuất một file riêng**, đặt đúng tên bên dưới, bỏ vào thư mục `giong/`.
Tách file thì tôi đặt từng câu khớp đúng cảnh và nhịp; một file dài liền rất khó cắt.

Mẹo:
- Số viết bằng chữ ("năm trăm gam", "mười lăm nghìn") để AI đọc đúng.
- Dấu "…" tạo khoảng ngừng ngắn, dấu "!" để nhấn.
- Câu nào dài hơn "tối đa" thì đọc nhanh hơn hoặc bỏ bớt chữ.

## Hook riêng từng bản (0 giây → drop)

| File | Lời | Tối đa |
|---|---|---|
| `A_hook.mp3` | Đổ nước vào cục gạch siêu rẻ này… và nhìn này! | 2.5s *(đã có trong file cũ, không cần tạo lại)* |
| `B_hook.mp3` | Giâm cành mãi không lên? Không phải tại tay… tại đất! | 3.3s *(đã có trong file cũ)* |
| `C_hook.mp3` | Đặt mua đất trồng cây… mà ship về cục gạch?? | 1.8s **(cần tạo)** |
| `C_hook2.mp3` | Đổ nước vào thử xem… | 0.9s **(cần tạo)** |

## Phần thân — dùng chung cho cả 3 bản

| File | Lúc nói (bản A) | Hình trên màn | Lời | Tối đa |
|---|---|---|---|---|
| `than_1_no.mp3` | 4.5s | viên nở bung | Nở bung cả chậu luôn! | 1.5s |
| `than_2_sieu.mp3` | 7.3s | tay bóp xơ dừa | Siêu rẻ, siêu nhẹ, siêu tiện lợi. | 2.4s *(đã có)* |
| `than_3_giu-am.mp3` | 9.7s | cận xơ dừa | Tơi xốp, sạch, giữ ẩm cực lâu. | 1.3s |
| `than_4_dat-thuong.mp3` | 11.0s | đất nứt, đổ đất bẩn | Đất thường thì nén cứng, nứt nẻ… lại nặng, bẩn nhà. | 2.7s |
| `than_5_trong.mp3` | 13.8s | ươm cây, rau lên | Còn đây: ươm hạt, giâm cành, trồng rau… lên xanh mướt! | 4.8s |
| `than_6_gia.mp3` | 18.9s | hộp sản phẩm | Mua combo mười, tính ra chưa tới mười nghìn một viên! | 2.0s |
| `than_7_combo.mp3` | 20.7s | xếp nhiều viên | Năm, sáu chục lít đất sạch, chưa tới trăm nghìn! | 2.2s |
| `than_8_cta.mp3` | 23.1s | cô gái cầm viên | Bấm giỏ hàng xem giá sale hôm nay nhé! | 2.0s |
| `than_9_ket.mp3` | 26.8s | logo chữ | Xanh Dừa! | 0.8s |

Bản B không có câu `than_4_dat-thuong` (vì hook B đã nói về đất xấu).

**Quy tắc giá (chốt 01/12/2026):** nói "mua combo mười, chưa tới mười nghìn một viên". Không nói "chỉ từ tám nghìn" nữa, không bao giờ nói giá lẻ 15k. Xem `LOI-VAN.md`.
Nếu giá hoặc chương trình sale đổi nhiều, tính lại rồi sửa cả lời đọc lẫn chữ trong `tools/tao_ban*.py`.
