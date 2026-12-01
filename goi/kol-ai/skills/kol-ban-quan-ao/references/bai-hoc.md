# Bài học nghề — video KOL bán quần áo

Đọc ở Bước 0 mỗi video, cùng `references/so-loi.md`. Mỗi dòng là lỗi đã thật sự xảy ra khi làm loại video này, lý do gốc và cách chặn đã thử đạt. Lỗi mới → thêm một hàng cuối bảng (agent `kol-ban-quan-ao-giam-sat` tự thêm); lỗi gặp lần 2 nghĩa là cách chặn cũ chưa đủ, phải chặn chặt hơn.

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Ảnh gốc sai chi tiết áo (nẹp, khóa, số cúc) → sai cả video | Không so ảnh gốc với ảnh nhà bán trước khi tạo clip | Soát 1 phút cạnh ảnh trải phẳng, phóng to; sai thì sửa ảnh trước; agent soi trang phục chặn |
| KOL bị đổi mặt sang mặt người mẫu của nhà bán | Ảnh sản phẩm có người mẫu, Muse lấy luôn mặt đó | Cắt đầu người mẫu + "IGNORE the person in image 2"; ảnh 1 luôn là ảnh nền KOL |
| Lời nghe "AI đọc", điệu điệu, cảm thán sáo | Viết lời kiểu quảng cáo, không theo người livestream thật | Khuôn 3 cảnh trong `references/khuon-loi.md`: câu hỏi trúng nhu cầu, câu kéo khách, lời khách thật, mời nhắn size |
| Nói kiểu phối không có trên hình | Chép theo mô tả trang bán | Chỉ nói kiểu phối đang thấy; agent soi lời chặn |
| Câu nói không có nguồn (Muse tự thêm hoặc người viết bịa) | Không đối chiếu `nguon.md` | Mỗi câu một nguồn; `so_loi.py` báo THỪA thì cắt tiếng, che hình bằng cận |
| Chữ cuối cảnh bị nuốt | Lời 45+ chữ, Muse nói tràn 10 giây | 35–44 chữ; "nói hết lời trước giây 8,5"; vế quan trọng đặt giữa cảnh |
| KOL nhíu mày, nheo mắt suốt cảnh | Lệnh "năng lượng cao" đẩy cảm xúc lên lông mày | Câu nét mặt bắt buộc ("lông mày thả lỏng, năng lượng ở giọng và tay"); sót thì che bằng cận |
| Nhắm mắt khi cười | Tay đặt lên ngực, cười to | Không đặt tay lên ngực; "không nhắm mắt khi cười"; `soi_mat.py` tìm đoạn, đặt cận che |
| Cắt thẳng 2 cảnh nói lộ đổi mặt/trang điểm | Mỗi clip Muse trang điểm hơi khác | Mọi chỗ nối qua cảnh cận 1,4–3 giây đúng lời; giám sát chấm CHẶN nếu thiếu |
| Nửa người sang toàn thân bị nhảy hình | Đổi cỡ khung đột ngột | `lui_may.py` mở đúng khung nửa người rồi lùi ra 0,9 giây |
| Cảnh cận màu lệch, "như áo khác" | Muse vẽ cảnh cận tông khác | `khop_mau_can.py` theo vùng áo cảnh nói, mở ảnh so trước khi dựng |
| Cảnh cận chân: máy ngẩng, chân ra khỏi khung, mọc hoa | Muse tự sáng tạo ở khung ít chi tiết | Câu khóa máy; chỉ dùng 1,5–2 giây đầu, đặt vào câu ngắn |
| Cúc biến mất, vạt bung, khóa tự kéo | Tay kéo vạt, xoay người | "N cúc luôn cài, vạt luôn khép, tay không kéo vạt"; cảnh xoay chỉ 45° rồi quay lại, không quay lưng |
| Hai câu sát nhau, không nhịp nghỉ | Muse nói ngay từ khung đầu | Chèn 0,2–0,3 giây lặng lấy từ đầu cảnh khác; hình cận phủ qua |
| Cắt tiếng mất chữ / thừa nửa chữ | Cắt theo số tròn hoặc theo chỗ âm thấp nhất khi 2 chữ đọc dính | Cắt theo mức âm 20 ms; chữ dính cắt theo giờ bắt đầu chữ sau; `so_loi.py` thành phẩm |
| Đọc sai size, số, "shop" thành "sóc" | Viết ký hiệu, từ mượn | Viết theo cách đọc: "size em-mờ", "năm mươi sáu cân", "nhà bán" |
| Máy nghẽn khi so lời | Nhiều lệnh Whisper chạy song song | Một lệnh `so_loi.py` cho mọi cảnh; máy 8 GB đặt KOL_WHISPER=small |
| Whisper bịa câu ở đoạn ngắn | Đoạn nghe thử dưới 2 giây | Đoạn nghe thử từ 2 giây; câu lạ thì nghe bằng tai |
| Tạo lại cả video khi khách chê một chỗ, bản sau kém bản đầu | Tạo lại là bốc thăm lại mọi cảnh | Sai đâu sửa đó: điểm cắt → cận che → tạo lại 1 cảnh |
| Báo khách "hết lượt" sai | Lỗi tạm (429, trang treo) | Chụp nguyên văn, chờ 2–5 phút thử lại rồi mới báo |
