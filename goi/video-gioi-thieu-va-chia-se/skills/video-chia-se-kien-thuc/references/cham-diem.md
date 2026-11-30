# Tự chấm video chia sẻ kiến thức

Phần máy kiểm tự chạy ở bước `video`: đủ lời, màu, âm lượng, khung đen, câu kết. **Máy không kiểm kiến thức đúng hay sai và không thay việc xem ảnh bằng mắt.** Bước `tieng` chỉ kiểm âm lượng và khung đen.

## Xem ảnh mẫu (`soat-tinh-*.jpg`)

Ảnh mẫu chụp gần cuối mỗi cảnh. Sau khi xuất, xem thêm `to-soat.jpg` (giữa cảnh) để biết các mục có hiện dần đúng thứ tự không.

1. Mọi con số, tên và khẳng định khớp bảng nguồn và lời đã duyệt.
2. Hình giúp hiểu câu đang nói; các mục hiện đúng lúc được nhắc tới.
3. Chữ đủ dấu, không tràn, không đè nhau và dễ đọc trên điện thoại.
4. Phụ đề ngắt đúng nghĩa.
5. Biểu tượng hợp ý. Không có biểu tượng hợp thì bỏ `bieu_tuong` để hiện số thứ tự.
6. Không có chữ, tiếng hay hiệu ứng người dùng không yêu cầu.

Ở bước `anh-mau`, máy có thể báo giọng có khoảng lặng hoặc nói rời rạc. Đây là **lời nhắc, không chặn**:

- Giọng máy: xem lại câu quá ngắn. Sửa lời thì phải cho người dùng duyệt lại.
- Giọng thật: giữ nhịp nói. Chỉ báo người dùng khi có khoảng lặng dài bất thường.

## Nghe video

AI không nghe trực tiếp được thì **nói rõ là chưa nghe**. Nhờ người dùng nghe cách đọc tên riêng và độ to của nhạc. Không báo "đã nghe".

## Kết luận

- **Đưa luôn:** máy đạt và không thấy lỗi ở 6 mục trên.
- **Sửa rồi đưa:** có lỗi thấy được. Tự sửa tối đa 3 vòng.
- **Để người dùng chọn:** còn lỗi nhỏ sau 3 vòng. Nói rõ lỗi; họ xem và chấp nhận thì chạy `lam_video.py "<dự án>" giao`. Không tự chạy `giao` để bỏ qua lỗi. **Kiến thức sai hoặc không có nguồn thì phải sửa, không đưa.**

Khi người dùng chỉ sửa một chỗ nhỏ, chỉ chấm chỗ đó rồi gửi.
