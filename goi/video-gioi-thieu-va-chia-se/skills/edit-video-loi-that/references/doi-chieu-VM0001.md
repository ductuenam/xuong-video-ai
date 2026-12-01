# Đối chiếu với video mẫu VM0001

> **Nguyên tắc tham chiếu phong cách & concept (kèm tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg`):** AI mở tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg` cùng bảng phân tích này để **học tinh thần thẩm mỹ, nhịp chuyển cảnh, độ thoáng của chữ, tỷ lệ khung hình và cách dẫn dắt cảm xúc** — **tuyệt đối không rập khuôn máy móc 100%** (không ép cứng số cảnh, độ dài từng câu hay bố cục y hệt mẫu khi chủ đề, ngành nghề hoặc tư liệu thật của người dùng khác mẫu).

**VM0001:** video giới thiệu giữ lời thật, 35,10 giây, 1080×1920, 30 khung/giây. Đã được duyệt.

Video mẫu có hình và giọng người thật nên **chỉ lưu ở máy đội phát triển**, trong `_kho-nang/video-mau/VM0001_gioi-thieu-giu-loi-that/`. Không đưa lên GitHub, không đóng vào gói tài nguyên, không gửi cho học viên. Ai không có video mẫu thì dùng bảng dưới làm danh sách kiểm; **không cần xin hay tải video**.

| Điểm | VM0001 làm thế nào |
|---|---|
| Lời | Ghép 7 đoạn trọn câu. Bỏ câu dở, câu lặp và khoảng chờ. Không thêm lời |
| Cắt | Hình và tiếng cắt đúng cùng khung hình, nối tiếng êm, giữ nhịp thở |
| Màu | Bớt đỏ, sáng lên rất nhẹ, đều cả video. Không mờ, không hạt, không tối |
| Cỡ hình | 1,00–1,25 lần, phóng chậm, chuyển đoạn bằng cắt thẳng |
| Chữ nhấn | Phía trên đầu, không hộp nền, bóng gọn, nhấn vàng `#FFD870`, hiện đúng lúc nói |
| Phụ đề | Đủ lời, 1–2 dòng theo nghĩa, cỡ 54, `y` 1470, không có dòng một từ |
| Ảnh thật | 4 ảnh, mỗi ảnh 1,5–2,8 giây, khớp câu nói. Chỉ hai ảnh có chữ được làm tối: 0,12 và 0,36 |
| Sơ đồ, số | Một sơ đồ nhỏ ở phía trên; một số đếm trên ảnh (`y` 1090, nhãn 1315) |
| Nhạc | Ấm, nhẹ, thấp hơn giọng 19 dB, lắng ở giây 29,95–31,7 cho lời mời |
| Tiếng động | 4 tiếng: tích 1,38; vút 11,00; nhấn 17,25; tích 31,90 |
| Âm lượng | Khoảng −16 LUFS, không có khung đen |

Đây là mốc để so chất lượng, **không phải khuôn để chép nguyên**. Nội dung, giờ, ảnh và chữ phải theo lời của từng người.

## Khi sửa bộ dựng (chỉ đội phát triển)

Dùng tệp trong `tep-du-an` của VM0001:

1. Dựng vài khung hình từ bảng cảnh gốc, đặt cạnh khung cùng chỗ của video mẫu. Lần chuyển bộ dựng vào xưởng, cả hai video mẫu có mức khác trung bình mỗi khung 0,95–1,92 trên thang 255. Khác nhiều hơn hoặc nhìn thấy bằng mắt thì tìm nguyên nhân trước khi phát hành.
2. Trộn lại tiếng từ tệp gốc. Tệp âm thanh trước khi nén phải giống hệt bản đã lưu. Nếu cố ý đổi cách trộn thì phải nghe so với bản mẫu.
3. Không cần dựng lại cả video. Không ghi đè tệp trong `video-mau/`.
