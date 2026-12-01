# Sổ lỗi đã gặp và cách chặn (video KOL nói)

Đọc ở Bước 0 mỗi video. Gặp lỗi mới → thêm một dòng (lỗi | vì sao | cách chặn) ở cuối bảng, và nếu chặn được bằng máy thì ghi lệnh kiểm.

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Mặt bị trộn, không giống KOL | Gửi Muse 2 ảnh mỗi clip (khung đầu + ảnh mặt) | Mỗi clip CHỈ 1 ảnh = khung đầu của cảnh |
| Cả cảnh lệch mặt | Ảnh khung đầu đã lệch mặt từ trước | Soi khung đầu cạnh ảnh mặt chính TRƯỚC khi tạo clip; lệch thì làm lại ảnh |
| Son đổi màu giữa các cảnh / khi nói | Khung đầu son nhạt, Muse tô đậm khi mở miệng | Khung đầu đúng màu son của KOL + câu KHÓA SON trong lệnh |
| Tóc đổi màu, mặt khác ở một bản clip | Mỗi lần tạo là bốc thăm lại | Giữ bản cũ đạt; soi tóc ở tờ so mặt |
| Muse đọc sai từ tiếng Anh vì có "đọc là…" trong lệnh | Muse đọc luôn phần hướng dẫn phát âm | Không phiên âm trong lệnh/lời; `kiem_loi.py lenh` chặn |
| Cuối mỗi cảnh KOL cười, nhìn rất máy | Lệnh dặn "giữ nụ cười" | Lệnh: sau chữ cuối KHÔNG cười, môi khép; `kiem_loi.py lenh` chặn |
| Lời nghe như AI, câu cụt | Viết lời kiểu thuyết minh | `khuon-loi.md`; `kiem_loi.py loi` báo cụm hay gặp; đọc to từng câu |
| Giọng chậm như kể chuyện | Muse nói ~3,2 chữ/giây khi không dặn | Lệnh ghi nhanh nhẹn ~5 chữ/giây; `kiem_loi.py clip` đo chữ/giây |
| Một clip đổi vùng miền (Bắc ↔ Nam) | Giọng gắn theo đoạn chat Muse, ghi trong lệnh không đủ | Mọi cảnh làm trong MỘT đoạn chat đã ra đúng giọng; NGHE TAI từng clip (PHIEU-NGHE.md) |
| Lặp chữ ("làm làm") lọt vào bản giao | Muse lặp chữ; tưởng Whisper nghe nhầm | `kiem_loi.py clip` báo lặp → nghe lại; lặp thật thì dùng bản dự phòng |
| Cụt chữ cuối cảnh | Cắt cuối quá sớm (`toi_giay` quá tay) | Đuôi ≥ 0,40 s sau chữ cuối (dung.py tự giữ); dung.py dừng nếu chữ cuối THIẾU |
| Muse nói thừa đầu/giữa/cuối clip | Muse thêm câu chào, lặp "đúng không" | `tu_giay` (bỏ đầu), `bo: [[a,b]]` (bỏ giữa), `toi_giay` (bỏ cuối) trong canh.json |
| Tên tệp Muse lệch cảnh | Muse trả lộn thứ tự | Nhận cảnh theo lời nghe được (`kiem_loi.py clip` ghi CHON-CLIP.md) |
| Đầu cảnh chờ lâu mới nói | Tiếng nền clip làm máy không thấy khoảng im | Lệnh "nói ngay từ khung đầu"; tạo lại nếu chờ > 0,5 s |
| Đứng im/thở giữa câu, cắt bỏ thì giật | Muse cử động đầu liên tục khi ngừng nói | Lệnh: nói liền mạch, ngắt hơi ≤ 0,3 s, đầu giữ yên khi ngắt. Không cố hòa hình (thấy 2 mặt chồng) |
| Cố cắt sát đuôi cảnh cho gọn → giật đầu, nghe cụt | Điểm cắt rơi giữa động tác đầu/tay | Giữ cách cắt mặc định của dung.py (0,18 s trước, 0,40 s sau); thà dư 0,2 s còn hơn giật |
| Nới cảnh dài ra → lộ khung mặt lệch, video dài thêm | Sau chữ cuối Muse còn thở/cười | Chỉ cắt bớt, không nới |
| Phụ đề trôi sớm dần | Làm tròn khung từng khúc cộng dồn | dung.py lượng tử theo khung — không sửa phần này |
| Thẻ chữ thay nhau, mất chữ; thẻ lấn phụ đề | Thay thẻ khi tràn; khe quá lớn | Thẻ xếp chồng tới hết cảnh; chật thì giảm `co`, `buoc_them: 6` |
| Thẻ đầu tắt sớm | Khai `den_het: false` + `dai` | Để mặc định (tới hết cảnh) trừ thẻ chào mở đầu |
| Phụ đề còn chữ đã cắt khỏi tiếng | Cắt chữ thừa mà không bỏ khỏi lời | Chữ nào cắt bằng `bo`/`toi_giay` thì xóa khỏi `loi` trong canh.json |
| Sửa lan: sửa một chỗ thành làm lại cả video, bản sau kém bản đầu | Không giữ bản khách đã xem | Sai đâu sửa đó: chỉ thay clip cảnh lỗi, dựng lại, so phần không sửa |
| Báo "hết lượt" sai | Lỗi tạm 429 / trang treo | Chụp nguyên văn, chờ 2–5 phút thử lại rồi mới báo khách |
