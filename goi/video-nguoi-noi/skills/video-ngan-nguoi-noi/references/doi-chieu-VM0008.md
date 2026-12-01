# Tờ so mẫu — đặt thành phẩm CẠNH video mẫu

> **Nguyên tắc tham chiếu phong cách & concept (kèm tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg`):** AI mở tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg` cùng bảng phân tích này để **học tinh thần thẩm mỹ, nhịp chuyển cảnh, độ thoáng của chữ, tỷ lệ khung hình và cách dẫn dắt cảm xúc** — **tuyệt đối không rập khuôn máy móc 100%** (không ép cứng số cảnh, độ dài từng câu hay bố cục y hệt mẫu khi chủ đề, ngành nghề hoặc tư liệu thật của người dùng khác mẫu).

Hai video mẫu đã kiểm chuẩn 10/10 ("ổn, chốt được"). Hình, tên, giọng, logo trong video là của người làm mẫu và chủ cơ sở mẫu: chỉ học CÁCH LÀM (nhịp, bố cục, chữ, âm), không chép nội dung. Tờ khung nhanh: `assets/assets/mau/to-khung-mau.jpg` (hàng trên: mẫu 1, hàng dưới: mẫu 2, mỗi ô cách nhau 4 giây).

---

## Mẫu 1 — Người nói + cảnh minh họa (`video-mau.mp4`, chế độ B)

### Số đo
| Mục | Số |
|---|---|
| Khổ | 1080×1920 gốc (bản trong gói 720×1280) |
| Độ dài | 50,6 s (lời hết ở 49,3 s) |
| Số cảnh | 14 cảnh, trung bình 3,5 s/cảnh (ngắn nhất 1,6 s, dài nhất 6,6 s) |
| Lời | 26 dòng phụ đề, ~5,3 chữ/giây, giọng nhân bản của người dẫn (không quay) |
| Âm lượng | −16,6 LUFS tích hợp, đỉnh thật −1,5 dBTP (đo ebur128 trên bản trong gói) |
| Nhạc | nhạc nền nhẹ, thấp hơn giọng ~20 dB |

### Từng cảnh
| Giây | Nội dung lời | Hình | Chữ trên hình |
|---|---|---|---|
| 0,0–3,5 | Móc câu: hỏi AI giá sản phẩm mà nó vẫn trả lời tự tin | clip AI có mặt người dẫn (`flow-chu`) | HỎI AI GIÁ HÀNG / NÓ VẪN TỰ TIN |
| 3,5–5,1 | "coi chừng là nó đang bịa đó!" | clip AI người dẫn, cảnh khác | COI CHỪNG / NÓ ĐANG BỊA! |
| 5,1–8,9 | Vì sao: mô hình chưa đọc dữ liệu nội bộ | thẻ cảnh báo (`canh-bao`) | AI chưa từng đọc / dữ liệu của anh chị |
| 8,9–13,8 | Câu hỏi chuyển + định nghĩa RAG | clip AI người dẫn | RAG: TRA TÀI LIỆU / RỒI MỚI TRẢ LỜI |
| 13,8–20,4 | Cách chạy 4 bước | dây chuyền 4 ô sáng theo lời (`day-chuyen`) | Chia đoạn nhỏ → Tìm đoạn liên quan → AI đọc rồi viết → Kèm nguồn |
| 20,4–24,7 | Giới thiệu công cụ thử + số sao | ảnh chụp trang GitHub, khoanh số sao (`man-web`) | RAGFlow / hơn 93 nghìn sao |
| 24,7–27,9 | Đọc được nhiều loại tệp | ảnh chụp trang, khoanh dòng | Word, Excel, PDF / cả bản scan |
| 27,9–30,1 | Xem tài liệu bị chia đoạn | ảnh động giao diện | Xem từng đoạn |
| 30,1–31,8 | Câu trả lời có trích nguồn | ảnh động giao diện | Câu trả lời / chỉ rõ trích từ đâu |
| 31,8–36,2 | Nhắc: không làm AI giỏi hơn, chỉ nói có căn cứ | thẻ hai phía (`hai-phe`) | Nhớ nha / đừng kỳ vọng sai |
| 36,2–40,1 | Hai lỗi hay gặp | thẻ cảnh báo | Hai lỗi / hay gặp nhất |
| 40,1–44,5 | Cần máy gì, chưa có thì thử bản web | ảnh chụp trang | Tự cài cần / máy 16 GB RAM |
| 44,5–46,9 | Câu hỏi thật cho người xem | clip AI người dẫn | TRA TÀI LIỆU NÀO / ĐẦU TIÊN? |
| 46,9–50,6 | Câu kết, nhãn kênh | thẻ kết (`ket-comment`) | Tra tài liệu nào trước? |

### Cái làm nên điểm cao
- 3 giây đầu là một tình huống ai cũng gặp + câu cảnh báo, không chào hỏi.
- Đổi hình trung bình 3,5 s; mỗi ý một kiểu hình (clip người dẫn → thẻ → dây chuyền → ảnh trang thật), không lặp kiểu liền nhau.
- Chữ trên hình là chữ khóa của câu đang nói, ≤ 15 ký tự mỗi dòng, nằm trong vùng an toàn.
- Số liệu (93 nghìn sao, 16 GB RAM) có ảnh trang thật làm bằng chứng.
- Lời liền hơi, có cảm thán ("đó!", "nhớ nha"), câu hỏi thật ở cuối.

### Còn kém (đừng chép)
- Bản mẫu kết bằng "Comment CÀI, mình gửi…" — nay CẤM (nền tảng coi là kéo tương tác): kết bằng câu hỏi thật + "hướng dẫn ở bình luận ghim".
- Cảnh 27,9–31,8 hai thẻ liền nhau quá ngắn (2,2 s và 1,7 s), đọc không kịp chữ dưới.

---

## Mẫu 2 — Edit từ file quay thô (`video-mau-edit.mp4`, chế độ A)

File gốc: chủ một cơ sở chăm sóc thư giãn đông y tự quay điện thoại ~83 giây, nói tự nhiên, có đoạn đường phố, ngập ngừng, nêu tên bệnh. Thành phẩm giữ giọng thật, CHỈ CẮT BỎ (không đảo câu).

### Số đo
| Mục | Số |
|---|---|
| Khổ | 1080×1920 gốc (bản trong gói 720×1280) |
| Độ dài | 51,0 s (từ ~83 s quay thô; giữ 11 đoạn giọng) |
| Số cảnh | 16 cảnh, trung bình 3,2 s/cảnh; 8 cảnh quay thật, 6 cảnh minh họa AI, 1 clip kho (trà), 1 cảnh kết |
| Lời | 26 dòng phụ đề theo chữ đang nói, giọng thật, không lặng > 0,7 s |
| Âm lượng | −15,4 LUFS tích hợp, đỉnh thật −1,5 dBTP (đo ebur128 trên bản trong gói) |
| Nhạc | nhạc nền không lời (Pixabay), thấp hơn giọng ~22 dB khi nói; tiếng gió lướt nhẹ ở chỗ chuyển |

### Từng cảnh (giây theo thành phẩm; lời khớp theo đoạn giọng)
| Giây | Nội dung lời | Hình | Chữ trên hình |
|---|---|---|---|
| 0,0–2,2 | (mở) | cảnh quay thật mặt tiền, phóng nhẹ | tiêu đề mở đầu |
| 2,2–6,1 | "Đây là cơ sở trị liệu <CƠ SỞ>…" | quay thật, người nói | tên thương hiệu |
| 6,1–10,1 | "…tại <ĐỊA CHỈ>." | quay thật | địa chỉ |
| 10,1–13,6 | "Bên cơ sở mình thường chuyên giải quyết…" | minh họa AI: người mỏi cổ | nhãn phần + "Cảnh minh họa AI" |
| 13,6–17,1 | "…đau mỏi cổ, vai gáy do bó cơ" | minh họa AI: bấm huyệt cổ vai | nhãn phần |
| 17,1–21,0 | "Hôm nay mình xin review qua cơ sở nhà mình." | quay thật, người nói | phụ đề |
| 21,0–24,1 | "Cơ sở nhà mình các thiết bị toàn bộ làm bằng tay," | minh họa AI: xoa bóp chân | "Bằng tay" |
| 24,1–27,3 | "không dùng máy. Phòng ốc ngăn nắp," | quay thật: phòng | phụ đề |
| 27,3–29,3 | "sạch sẽ, gọn gàng, thơm tho." | quay thật: góc phòng | phụ đề |
| 29,3–31,2 | "Kỹ thuật viên" | quay thật: kỹ thuật viên | phụ đề |
| 31,2–33,9 | "giàu kinh nghiệm." | quay thật | phụ đề |
| 33,9–36,4 | "Mọi người ai gặp phải các vấn đề như…" | minh họa AI: ngâm chân thảo dược | phụ đề |
| 36,4–38,9 | "…đau, nhức mỏi, xương khớp," | minh họa AI: gội đầu dưỡng sinh | phụ đề |
| 38,9–41,5 | "tê bì tay chân" | minh họa AI: thảo dược | phụ đề |
| 41,5–44,4 | "thì mọi người hãy inbox cho <CƠ SỞ> nhé" | clip kho: pha trà | phụ đề |
| 44,4–51,0 | "để được tư vấn và giải quyết các vấn đề." + thẻ kết | quay thật, người nói, thẻ kết | liên hệ + "Dịch vụ chăm sóc thư giãn, không thay thế khám chữa bệnh" |

### Cái làm nên điểm cao
- Giữ giọng thật, chỉ cắt: bỏ đường phố, ngập ngừng, tiếng "ờ"; bỏ các câu nêu tên bệnh cụ thể (rủi ro luật quảng cáo dịch vụ y tế và chính sách nền tảng).
- Xen kẽ quay thật (cơ sở, kỹ thuật viên) và minh họa AI đúng nghề (cổ vai, bấm huyệt, ngâm chân, thảo dược), không cảnh lạc đề; cảnh AI có nhãn "Cảnh minh họa AI".
- Cảnh quay thật chống rung, chỉnh màu ấm; đổi hình 2–4 s; chồng mờ ở chỗ chuyển.
- Chữ trên hình chỉ dùng từ an toàn (thư giãn, chăm sóc, bằng tay); thẻ kết có dòng miễn trừ.
- Âm: giọng ~−16 LUFS, nhạc thấp hơn ~22 dB khi nói, đỉnh ≤ −1 dB.

### Còn kém (đừng chép)
- Lời "giải quyết các vấn đề… đau, nhức mỏi, xương khớp" vẫn sát ranh giới quảng cáo chữa bệnh: với nghề sức khỏe, hỏi người dùng có muốn bỏ thêm câu đó không.
- Câu kêu gọi "inbox" là lời gốc của người nói; nếu đăng TikTok nên thêm câu hỏi thật thay vì chỉ kêu gọi nhắn tin.
- Bản chấm lần đầu 7,5/10 vì sót đuôi chữ của câu đã bỏ, phụ đề chớp trước thẻ kết, nhãn lệch hình, nhãn "100% bằng tay" đặt trên cảnh AI → đã sửa; khi làm video của mình, soát đúng 4 lỗi này.
