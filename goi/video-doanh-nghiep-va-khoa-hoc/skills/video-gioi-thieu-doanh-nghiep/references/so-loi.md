# Sổ lỗi (thêm dòng mỗi khi gặp lỗi mới; lỗi lặp → chặn chặt hơn, đưa vào máy kiểm nếu được)

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Video toàn ảnh tĩnh, bị chê "trình chiếu" | Dùng ảnh khách gửi thay clip | `do_dong.py` ≥ 80%; ảnh chỉ cho cổng/phối cảnh, có đẩy máy |
| Máy đo cảnh động báo tĩnh oan ở Reels | Reels 25 hình/s đổi sang 30 hình/s sinh khung lặp | Đo ô 0,5 s, so khung cách 3 (đã trong do_dong.py) |
| Phụ đề lệch giờ, mất câu | Cho máy nghe cả bài một lần | Nghe TỪNG tệp giong/sNN.wav, cộng mốc đoạn (dung.py) |
| Ô ghép 3 Reels đen/trắng/chớp | Giây bắt đầu rơi vào màn chuyển, khung trắng của Reels | `kiem_o_ghep.py`; đổi `tu` của cột lỗi |
| Video hụt 10 s, cắt mất tiếng cuối | Clip AI 8 s ngắn hơn đoạn lời | dung.py tự lùi giây bắt đầu, chậm ≤ 1,3 lần, giữ khung cuối |
| ffmpeg treo khi ghép 80+ lớp chữ | Lệnh quá dài | Bộ lọc ghi ra tệp (`-/filter_complex`), cần ffmpeg ≥ 7 |
| Lộ khung trang trí, chữ, sticker của Reels | Reels Fanpage dựng sẵn khung | `khung_trong.py` lấy `hop` + `cat_tren` |
| Giọng ra sai vùng miền | Tên giọng ghi "miền Nam" nhưng đọc giọng Bắc | Nghe tai từng đoạn; không tin tên giọng |
| Trẻ đeo balo leo dây trong cảnh AI | Lệnh không dặn balo | Câu AN TOÀN trong lệnh; soi từng cảnh, CHẶN |
| Áo in chữ to trước ngực, sai đồng phục | Lệnh chỉ ghi "áo cam có logo" | Ảnh tham chiếu PHẦN ÁO + "logo NHỎ ngực trái, KHÔNG chữ to" |
| Biển hiệu, chữ bịa trong cảnh AI | Không dặn "không chữ" | Câu "không chữ, không biển hiệu, không chữ trên tường" |
| Màu bão hòa, da búp bê, đám đông giống nhau | Lệnh kiểu quảng cáo điện ảnh | "phim tài liệu cầm tay, màu tự nhiên, 3–6 người mỗi người một vẻ" |
| Cắt 0,2 s liên tục gây giật | Dựng theo nhịp nhạc quá nhanh | Mỗi cảnh ≥ 2 s; đoạn liệt kê 2–4 s |
| Sai địa chỉ cơ sở (nhầm hai huyện) | Khách có 2 cơ sở, lấy địa chỉ theo trí nhớ | Đối chiếu tư liệu + bản đồ, ghi NGUON.md; soát thẻ kết từng chữ |
| Bản đồ sai/thiếu đảo, tải ô bản đồ bị chặn | Tải ô bản đồ hàng loạt; vẽ ranh giới cũ | Dùng ảnh bản đồ khách gửi hoặc dữ liệu miền công cộng; không vẽ ranh giới hành chính |
| Nhãn minh họa đè logo | Đặt cùng góc | Logo góc trên trái, nhãn góc trên phải |
| Tên riêng tiếng Anh đọc lạ | Máy tạo giọng tự đoán cách đọc | Xuất từng câu có tên cho người nghe tai; đọc sai thì viết lại câu hoặc tạo lại đoạn |
