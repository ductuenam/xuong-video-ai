# Bảng kiểm + thang chấm video ảnh phối đồ

## Soi từng ảnh ở cỡ thật (CHẶN = tạo lại ảnh đó, không vá)
| # | Kiểm | CHẶN khi |
|---|---|---|
| 1 | Món chính giống ảnh khách (màu, kiểu, độ dài, chi tiết) và nhìn thấy rõ; so màu bằng `so_mau.py` | Khác sắc rõ (ΔE > 10 và soi cạnh thấy khác), sai kiểu, thêm hoa văn, bị áo khoác/túi che gần hết |
| 2 | Mặt giống KOL đã duyệt, cùng một người ở mọi ảnh | Đổi người, mặt gầy hóp, nốt ruồi lạ |
| 3 | Toàn thân: trọn đầu tới giày (Muse thường để người 85–90% khung — đạt; máy dựng tự thêm lề bằng `le_toan`) | Mất đỉnh đầu, cắt chân, mất giày |
| 4 | Người + túi + khuỷu tay nằm giữa 2 vạch đỏ của tờ soi (video chỉ lấy 50% giữa) | Túi, khuỷu tay, vạt áo ra ngoài nửa giữa |
| 5 | Nửa người (đầu tới đùi hay tới gối đều được): mặt to rõ hơn ảnh toàn thân, ở giữa, túi trọn giữa 2 vạch đỏ | Mặt lệch mép, túi bị cắt |
| 6 | Tay đủ 5 ngón, túi có quai nối, không lơ lửng | Ngón thừa/thiếu, quai đứt |
| 7 | Không chữ, không logo, không dáng nhái hãng | Chữ mờ trên túi, logo, giày dáng hãng |
| 8 | Hai má sáng đều, mắt vui có đốm sáng | Mảng tối trên má, mắt đỏ, mắt sụp |
| 9 | Toàn thân và nửa người cùng bộ, cùng túi | Đổi túi, đổi giày giữa 2 ảnh |
| 10 | Tư thế không lặp quá 2 lần | 3 bộ trở lên cùng dáng |

## Soi video
- `do_cat.py` ĐẠT (lệch ≤ 33 ms mọi chỗ, trung vị ≤ 20 ms); nghe lại: chỗ đổi ảnh có tiếng trống.
- Chữ bìa và nhãn "set N" đúng dấu, nằm trong vùng an toàn (không sát mép trên/dưới).
- 1080×1920, âm khoảng −14 LUFS, đỉnh ≤ −1 dBTP, cuối mờ dần.

## Thang 10 điểm (sàn giao 8,5, không có lỗi CHẶN)
| Mục | Điểm |
|---|---|
| Đúng đồ thật của khách, các bộ khác nhau rõ, hợp chủ đề | 2,5 |
| Ảnh sạch: tay, túi, không chữ/logo, khung đủ người | 2,5 |
| Một người mẫu đồng nhất, xinh, mắt sáng | 2 |
| Dựng đúng phách, chuyển cảnh mượt, chữ đúng dấu | 2 |
| Hình âm chuẩn + ảnh bìa riêng | 1 |
