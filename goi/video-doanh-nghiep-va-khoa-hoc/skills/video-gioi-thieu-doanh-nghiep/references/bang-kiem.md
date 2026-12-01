# Bảng kiểm + thang chấm video giới thiệu trường học / doanh nghiệp

## A. Máy đo (mã thoát 1 = CHẶN)
| Mục | Ngưỡng | Lệnh |
|---|---|---|
| Khổ, độ dài | 1920×1080, 2–4 phút, hình = tiếng (lệch ≤ 0,1 s) | `ffprobe` |
| Độ to | −14 ±1 LUFS, đỉnh ≤ −1,5 dBTP | `ffmpeg -i <video> -af ebur128=peak=true -f null -` |
| Cảnh động | ≥ 80% | `do_dong.py <video>` |
| Ô ghép 3 cột | không cột đen/trắng/một màu | `kiem_o_ghep.py <dự án>` |
| Phụ đề | mỗi đoạn lời có phụ đề; dòng ≥ 0,6 s; không chồng | `dung.py` tự kiểm (✘/⚠ khi dựng) |
| Lời nghe lại | khớp `loi.txt` | `chuan_giong.py` → `giong/nghe-lai.txt` |

## B. Mắt xem (tờ khung `to_khung.py --buoc 2` + cỡ thật ở cảnh nghi)
- Cảnh AI: an toàn (balo, người lớn đứng sát, thảm, độ cao) — lỗi CHẶN; trang phục đúng mẫu áo; logo nhỏ; không chữ/biển hiệu bịa; không mặt méo, ngón thừa, người dính nhau; màu, da tự nhiên.
- Cảnh thật: không lộ khung trang trí, sticker, chữ của Reels; không mặt người lạ chiếm khung; không logo/hotline của bên khác.
- Chữ đồ họa: không tràn, không đè logo/nhãn, đủ dấu; viên chương đúng thứ tự; chữ lớn đúng lúc lời nói tới.
- Nhãn "Hình ảnh minh họa" có ở MỌI cảnh AI; "Hình ảnh phối cảnh" ở ảnh dựng.
- Thẻ kết: tên, khẩu hiệu, hotline, địa chỉ đúng tư liệu khách từng chữ số.
- Nhịp: không chuỗi cắt < 1 s liên tục; đoạn liệt kê mỗi cảnh 2–4 s; chuyển mờ đều.

## C. Tai nghe
Tên riêng, tiếng Anh, số điện thoại, ngày; vùng miền giọng đồng nhất; nhạc không đè giọng (nhạc thấp hơn giọng ≥ 10 dB); không vấp, không ngắt giữa cụm.

## D. Thang 10 (sàn giao: 9,0 và không lỗi CHẶN)
| Mục | Điểm | Lỗi CHẶN |
|---|---|---|
| Nội dung đúng nguồn (mọi số/cam kết có trong `NGUON.md`; mảng chưa có nói "sẽ") | 3 | câu có số/cam kết không nguồn; sai địa chỉ/hotline |
| Cấu trúc (đủ phần theo khuôn, mở cảm xúc, ra mắt, mảng, ý chốt, kết) | 2 | |
| Hình (thật làm khung ≥ 25%, cảnh động ≥ 80%, cảnh AI sạch, đặt cạnh mẫu không thua) | 2 | cảnh AI mất an toàn; trang phục sai rõ; chữ bịa to |
| Chữ và phụ đề (đúng chính tả, khớp giờ ≤ 0,7 s, không tràn) | 2 | |
| Âm thanh (giọng rõ, đúng vùng miền, −14 LUFS, nhạc không đè) | 1 | tên riêng đọc sai nghe rõ |
