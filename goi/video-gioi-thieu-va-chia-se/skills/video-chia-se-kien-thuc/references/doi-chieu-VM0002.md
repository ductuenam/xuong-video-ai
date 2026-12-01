# Đối chiếu với video mẫu VM0002

> **Nguyên tắc tham chiếu phong cách & concept (kèm tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg`):** AI mở tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg` cùng bảng phân tích này để **học tinh thần thẩm mỹ, nhịp chuyển cảnh, độ thoáng của chữ, tỷ lệ khung hình và cách dẫn dắt cảm xúc** — **tuyệt đối không rập khuôn máy móc 100%** (không ép cứng số cảnh, độ dài từng câu hay bố cục y hệt mẫu khi chủ đề, ngành nghề hoặc tư liệu thật của người dùng khác mẫu).

**VM0002:** video chia sẻ bằng đồ họa chuyển động, giọng thật, khoảng 131 giây, 21 cảnh, 1080×1920, 30 khung/giây. Đã được duyệt.

Video mẫu **chỉ để đội phát triển xem nội bộ**. Video nằm ở máy đội phát triển, trong `_kho-nang/video-mau/VM0002_chia-se-do-hoa-chuyen-dong/`. Không đưa lên GitHub, không đóng vào gói tài nguyên, không gửi cho học viên. Ai không có video mẫu thì dùng bảng dưới làm danh sách kiểm; **không cần xin hay tải video**.

| Điểm | VM0002 làm thế nào |
|---|---|
| Mạch video | Gây ấn tượng → vì sao đáng xem → bằng chứng → khả năng → cách làm → chọn cách |
| 3 cảnh đầu | Khoảng 8 giây: hoàng hôn, đỏ với chữ khổng lồ, xanh với số đếm lớn |
| Nhịp | Chữ hoặc hình thay đổi liên tục, thường sau 2–4 giây. Cảnh sơ đồ lớn dài gần 20 giây nhưng nhánh hiện dần |
| Nền | Kem để giải thích, đen cho ví dụ và bằng chứng; màu mạnh chỉ dùng khi mở đầu |
| Chữ | Chữ đậm đi với từ nghiêng có chân. Từ khóa to hơn, hiện đúng lúc nói |
| Màu nhấn | Cam, xanh dương, đỏ; tối đa 3 màu một cảnh |
| Tư liệu | Cửa sổ lớn, viền trắng, phóng nhẹ, có tiêu đề và dải chú thích |
| Chuyển động | Chữ trượt lên và rõ dần, thẻ nảy nhẹ, đường nối tự vẽ, cả cảnh phóng tới 2% |
| Giọng | Giọng thật, đoạn mở đầu thu lại được nối êm và cân mức |
| Nhạc | Điện tử 124 nhịp/phút, thấp hơn giọng 15 dB, nối vòng 48 phách, hòa 0,97 giây |
| Tiếng động | 7 vút, 118 tiếng gõ phím trên thẻ trích dẫn, 23 tích, 1 nhấn. Lệch nhiều nhất 0,048 giây |
| Âm lượng | Khoảng −16 LUFS, không có khung đen |

**Một điểm không nên lặp lại:** ở giây 58,35, một cụm chữ hiện sớm hơn lời khoảng 0,5 giây, vì máy nghe báo sai giờ từ đầu câu. Video mẫu được giữ nguyên. Từ nay bước làm giọng đo lại giờ trên sóng âm, và máy chặn chữ lệch quá 0,5 giây. Vẫn phải xem lại bằng mắt.

Đây là mốc để so chất lượng, **không phải khuôn để chép nguyên**. Lời, tư liệu và số cảnh phải theo chủ đề mới.

## Khi sửa bộ dựng (chỉ đội phát triển)

Dùng tệp trong `tep-du-an` của VM0002:

1. Dựng vài khung hình từ bảng cảnh gốc, đặt cạnh khung cùng chỗ của video mẫu. Lần chuyển bộ dựng vào xưởng, cả hai video mẫu có mức khác trung bình mỗi khung 0,95–1,92 trên thang 255. Khác nhiều hơn hoặc nhìn thấy bằng mắt thì tìm nguyên nhân trước khi phát hành.
2. Trộn lại tiếng từ tệp gốc. Tệp âm thanh trước khi nén phải giống hệt bản đã lưu. Nếu cố ý đổi cách trộn thì phải nghe so với bản mẫu.
3. Không cần dựng lại cả video. Không ghi đè tệp trong `video-mau/`.
