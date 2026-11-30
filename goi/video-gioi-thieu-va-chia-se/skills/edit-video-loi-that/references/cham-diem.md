# Tự chấm video giữ lời thật

Phần máy kiểm tự chạy ở bước `video`: đủ lời, lặp chữ ở chỗ nối, khoảng lặng trên 1 giây, màu, độ nét khuôn mặt, âm lượng, khung đen. **Máy đạt vẫn phải xem ảnh bằng mắt.** Bước `tieng` chỉ kiểm âm lượng và khung đen.

## Xem ảnh mẫu (`soat-tinh-*.jpg`)

Ảnh mẫu chỉ chụp gần cuối mỗi cảnh. Sau khi xuất, xem thêm `to-soat.jpg`. Lớp chữ hiện rồi tắt giữa cảnh có thể không có trong ảnh: chụp thêm khung ở đúng giây đó để xem.

1. Chữ và phụ đề không che mắt, miệng, cằm. Phụ đề sát cằm thì tăng `phu_de_y`.
2. Chữ đủ dấu, không tràn, không bị cắt và dễ đọc trên nền.
3. Dòng phụ đề ngắt đúng nghĩa; tên riêng và con số đúng như đã xác nhận.
4. Ảnh đúng với lời, không cắt mất mặt. Ảnh bị lệch thì chỉnh `fx`, `fy` (0 đến 1).
5. Hình người nói giống file gốc: không mờ, không nhạt, không phủ hạt.
6. Không có chữ, tiếng hay hiệu ứng người dùng không yêu cầu.

## Nghe video

AI không nghe trực tiếp được thì **nói rõ là chưa nghe**. Nhờ người dùng nghe giọng ở các chỗ nối và độ to của nhạc. Không báo "đã nghe".

## Kết luận

- **Đưa luôn:** máy đạt và không thấy lỗi ở 6 mục trên.
- **Sửa rồi đưa:** có lỗi thấy được. Tự sửa tối đa 3 vòng.
- **Để người dùng chọn:** còn lỗi nhỏ sau 3 vòng. Nói rõ lỗi; họ xem và chấp nhận thì chạy `lam_video.py "<dự án>" giao`. Không tự chạy `giao` để bỏ qua lỗi.

Khi người dùng chỉ sửa một chỗ nhỏ, chỉ chấm chỗ đó rồi gửi.
