# Sổ lỗi đã gặp (ghi thêm mỗi khi gặp lỗi mới: ngày | lỗi | vì sao | cách chặn)

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Chỗ đổi ảnh lệch phách 50–110 ms | Sau khi cắt và mã hóa nhạc, phách thật lệch sớm 40–60 ms | `can_pha.py` tự bù (đã có trong máy dựng); đo lại bằng `do_cat.py` |
| Đổi cảnh nhìn sớm hơn tiếng trống | Đặt điểm KẾT thúc chuyển cảnh vào phách | Máy dựng đặt GIỮA chuyển cảnh vào phách |
| Đổi ảnh vào chỗ nhạc không có trống | Chỉ căn lưới phách | `tu_chon_doan` (mặc định bật) chọn đoạn nhạc có trống ở mọi chỗ đổi |
| Phóng nhẹ trông khựng | Làm tròn điểm ảnh | Máy dựng phóng bằng toạ độ số thực |
| Nhiều bộ cùng dáng túi/tư thế → trông giống nhau | Lệnh không đổi dáng | Mỗi bộ một tư thế (lenh-anh mục E), đổi dáng túi |
| Váy dài ra ngắn, tất thấy da | AI hay rút ngắn váy | Ghi số cm dưới gối, "opaque tights" |
| Ảnh mốc lệch mặt → mọi ảnh lệch theo | Ảnh mốc là khuôn của cả bộ | Soi mặt ảnh mốc trước khi tạo ảnh các bộ |
| Bìa: chữ đè lên mặt/giày | Đặt chữ đè ảnh | `lam_bia.py` có dải tiêu đề riêng ở trên |
| Ảnh toàn thân mặt nhỏ trông gầy, khó nhận người | Mặt chỉ ~100 điểm ảnh | Mỗi khung = toàn thân + nửa người cùng bộ (`"kieu_cap": "mot-bo"`) |
| Giày ra dáng hãng nổi tiếng (sọc, đế gum) | Lệnh ghi "sneakers" | Dùng "plain loafers, no stripes" |
| Quai túi lơ lửng không nối túi | Lệnh "wrist strap" | "handle sewn into the top of the bag, NO wrist loop" |
| Đỉnh âm vượt −1 dB (khác nhau theo bài nhạc) | Mã hóa AAC vượt đỉnh | Máy dựng đã mờ vào 40 ms + chặn đỉnh `gioi_han_dinh` 0,70; vẫn vượt thì đặt `"gioi_han_dinh": 0.60` trong ke-hoach rồi dựng lại |
| Vá mặt/mắt từng phần → lộ vết vá, càng sửa càng xấu | Ghép vùng ảnh | KHÔNG vá. Ảnh lỗi thì tạo lại cả ảnh |
| Ô nửa người cắt mất túi | Túi xa thân, ngoài 50% giữa | Lệnh: túi cầm hai tay trước bụng, sát thân. Không cứu bằng dời khung |
| Túi có chữ chìm rất mờ | AI tự in chữ | "COMPLETELY PLAIN: NO letters, NO embossed or debossed text" + phóng to soi |
| Món của khách (quần jean) bị áo dạ dài phối thêm che gần hết | Món phối thêm quá dài | Lệnh ghi VISIBILITY; quần/váy thì áo khoác ngắn, mở |
| Đầm đỏ tươi ra đỏ rượu, mắt không nhận ra | Muse đổi sắc khi đổi ánh sáng | So màu bằng số (`so_mau.py`), ΔE > 10 = tạo lại |
| Tiêu đề bìa dài tràn mép ảnh | Chữ cỡ cố định | `lam_bia.py` tự co chữ; dòng 1 nên ≤ 18 ký tự |
| Tư thế "nhìn xuống" làm mắt gần nhắm | Tư thế không hợp bảng kiểm mắt | Đã bỏ khỏi danh sách tư thế |
| Màu son "nhìn" khác nhau giữa ảnh | Ánh sáng khác | Phán màu ở cỡ thật, cùng ánh sáng; không phán trên ảnh thu nhỏ |
