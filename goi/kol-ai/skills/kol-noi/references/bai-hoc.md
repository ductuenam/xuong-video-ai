# Bài học nghề — video KOL AI nói

Đọc ở Bước 0 mỗi video, cùng `references/so-loi.md`. Mỗi dòng là một lỗi đã thật sự xảy ra khi làm loại video này, lý do gốc và cách chặn đã thử đạt. Gặp lỗi mới thì thêm một hàng cuối bảng (agent `kol-noi-giam-sat` tự thêm); lỗi gặp lần 2 nghĩa là cách chặn cũ chưa đủ, phải chặn chặt hơn (đưa vào máy kiểm nếu được).

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Mặt KOL bị trộn, độ giống tụt rõ | Đính 2 ảnh mỗi clip (khung đầu + ảnh mặt), Muse trộn hai mặt | Mỗi clip CHỈ 1 ảnh = khung đầu của cảnh; `kiem_loi.py lenh` chặn |
| Cả một cảnh lệch mặt từ giây đầu | Ảnh khung đầu đã lệch mặt, clip chỉ chép lại cái lệch | Soi từng khung đầu cỡ thật cạnh `kol/anh-mat/chinh.png` TRƯỚC khi tạo clip; lệch thì làm lại ảnh |
| Son đổi màu khi KOL mở miệng / giữa các cảnh | Khung đầu son nhạt, Muse tự tô đậm khi nói | Khung đầu đúng màu son trong `KOL.md` + câu KHÓA SON trong lệnh; soi son ở tờ so mặt |
| Tóc đổi màu (đen ánh xanh), mặt khác ở một bản clip mới | Mỗi lần tạo lại là bốc thăm lại toàn bộ | Có bản cũ đạt thì giữ; soi tóc và mặt ở tờ so mặt trước khi thay |
| Người soi chấm sai mặt: "giống" mà người xem thấy "không giống", hoặc "dài gầy" oan | Nhìn tổng thể thay vì từng nét; ghép tờ so mặt bị bóp ngang | Ghép tờ giữ đúng tỉ lệ; so từng nét: dáng mặt, má, cằm, mắt, mũi, môi, chân tóc; nghi là coi như lỗi |
| Muse đọc sai từ tiếng Anh thành tiếng lạ | Lệnh có hướng dẫn phát âm, Muse đọc luôn phần đó | Không phiên âm trong lời và lệnh, từ tiếng Anh để nguyên; `kiem_loi.py lenh` chặn |
| Muse đọc thêm câu thừa lấy từ phần động tác | Phần động tác trích lời trong ngoặc kép | Động tác chỉ tả cử chỉ, không ngoặc kép; lời chỉ nằm ở dòng Lời |
| Cuối mỗi cảnh KOL cười, nhìn rất máy | Lệnh dặn "giữ nụ cười nhìn máy" | Lệnh: sau chữ cuối KHÔNG cười, môi khép; `kiem_loi.py lenh` chặn |
| Lời nghe như AI đọc, câu cụt kiểu liệt kê | Viết lời kiểu thuyết minh, tính từ đứng trơ trọi | Theo `references/khuon-loi.md`; `kiem_loi.py loi` dò cụm cụt; đọc to từng câu, câu nào nghe máy thì viết lại |
| Giọng chậm, đều đều như kể chuyện | Muse mặc định ~3,2 chữ/giây khi không dặn | Lệnh ghi nhanh nhẹn ~5 chữ/giây; `kiem_loi.py clip` đo chữ/giây (4,0–5,6) |
| Một clip đổi vùng miền giọng giữa video | Giọng gắn theo đoạn chat Muse, ghi vùng miền trong lệnh không đủ | Lượt đầu chỉ tạo cảnh 1, nghe đúng giọng rồi làm mọi cảnh trong CHÍNH đoạn chat đó; nghe tai từng clip, điền PHIEU-NGHE.md |
| Lặp chữ ("làm làm") lọt vào bản giao | Muse lặp thật nhưng tưởng máy nghe nhầm nên bỏ qua | Máy báo lặp thì nghe lại bằng tai; lặp thật thì dùng bản dự phòng |
| Máy nghe "ra" câu không có trong clip | Mô hình nghe tự bịa câu quen ở khoảng lặng | Câu lạ không có trong lời → nghe tai trước khi kết luận |
| Cụt chữ cuối cảnh | Đặt `toi_giay` quá tay, cắt trước khi nói hết | Đuôi ≥ 0,40 s sau chữ cuối (dung.py tự giữ, dừng nếu thiếu chữ cuối) |
| Nói tràn quá 10 giây, mất chữ | Cảnh viết quá dài | Mỗi cảnh ≤ 24 chữ, lệnh "nói xong trước giây 8,5"; `kiem_loi.py loi` đếm chữ |
| Cắt sát đuôi cho gọn → đầu giật, nghe cụt | Điểm cắt rơi giữa động tác đầu/tay, chỉ đo theo tiếng không nhìn hình | Giữ cách cắt mặc định (0,18 s trước, 0,40 s sau); soi tờ 6 khung mỗi nối ⚠ (`soat_noi.py`); thà dư 0,2 s còn hơn giật |
| Cố rút khoảng lặng giữa câu → giật hoặc thấy hai mặt chồng | KOL cử động đầu liên tục khi ngừng nói, không có hai khung cùng tư thế để nối | Chặn từ khâu tạo clip: lệnh "nói liền, ngắt hơi ≤ 0,3 s, đầu giữ yên khi ngừng"; không cố hòa hình |
| Nới cảnh dài ra → video dài thêm, lộ khung mặt lệch | Sau chữ cuối Muse còn thở/cười, máy tưởng còn nói | Chỉ cắt bớt, không nới; video 50–60 s |
| Đầu cảnh chờ lâu mới nói | Tiếng nền clip làm máy không thấy khoảng im | Lệnh "nói ngay từ khung đầu"; chờ > 0,5 s thì cắt `tu_giay` hoặc tạo lại |
| Phụ đề còn chữ đã cắt khỏi tiếng | Cắt chữ thừa bằng `bo`/`toi_giay` mà không bỏ khỏi lời | Chữ nào cắt khỏi tiếng thì xóa khỏi `loi` trong canh.json |
| Phụ đề trôi sớm dần về cuối video | Làm tròn khung từng khúc cộng dồn | dung.py lượng tử theo khung — không sửa phần này; nghe lại cuối video |
| Thẻ chữ thay nhau làm mất chữ; thẻ lấn phụ đề; thẻ đầu tắt sớm | Thay thẻ khi tràn; khe quá lớn; khai `den_het: false` + `dai` | Thẻ xếp chồng tới hết cảnh; chật thì giảm `co`, `buoc_them: 6`; để mặc định trừ thẻ chào; soi khung lúc đủ thẻ |
| Màn hình laptop/điện thoại trong cảnh có chữ giả | Muse vẽ chữ vô nghĩa lên màn hình | Lệnh khung đầu: màn hình tắt hoặc quay chéo sau nắp; soi khung đầu |
| Sửa một chỗ thành làm lại cả video, bản sau kém bản đầu | Không giữ bản khách đã xem, tạo lại hàng loạt là bốc thăm lại mọi cảnh | Sai đâu sửa đó: giữ bản cũ, nấc nhẹ trước (cắt → bản dự phòng → tạo lại 1 cảnh), dựng lại, xem liền bản cũ và mới |
| Báo khách "hết lượt" sai | Lỗi tạm (429, trang treo) bị hiểu là hết lượt | Chụp nguyên văn thông báo, chờ 2–5 phút thử lại rồi mới báo |
