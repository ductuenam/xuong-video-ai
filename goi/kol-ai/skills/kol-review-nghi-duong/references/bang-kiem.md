# Bảng kiểm và thang chấm video KOL review du lịch

Bốn agent của gói (`nd-soi-mat-kol` mục A, `nd-soi-loi-giong` mục B, `nd-cham-so-mau` mục C, `nd-giam-sat-cuoi` mục D) chấm theo ĐÚNG bảng này — không mỗi vòng tự tìm tiêu chí mới; lỗi ngoài bảng ghi ở cuối phiếu mục "ĐỀ XUẤT THÊM VÀO BẢNG". Ghi phiếu đúng tên: `phieu/vN-soi-mat.md`, `phieu/vN-soi-loi.md`, `phieu/vN-cham-so-mau.md`, `phieu/vN-giam-sat.md`, `phieu/vN-nghe-tai.md` (N = số vòng dựng `thanh-pham-vN.mp4`; trước khi dựng — chấm kịch bản lúc 1, ảnh khung đầu — dùng `v0`, chấm lại lần 2, 3 thêm hậu tố `-lan2`, `-lan3`, không ghi đè phiếu cũ). Chấm khó tính như chủ khu nhìn video quảng cáo của chính mình. Mở ảnh **giữ đúng tỉ lệ** (không bóp ngang tờ ghép, bóp sẽ chấm sai "mặt dài gầy"). Mỗi phiếu ghi: điểm từng mục, lỗi CHẶN (cảnh – giây – mô tả), lỗi nhẹ, đề xuất sửa, kết luận QUA / CHƯA QUA.

Mỗi mục chấm trong một lượt riêng bằng agent độc lập (chỉ đưa đường dẫn thư mục video và mục cần chấm) để không tự dễ dãi với chính sản phẩm mình làm.

## Điểm khách đã chấm là sàn
- Bản đã bị khách chê chỗ nào thì bản sau PHẢI sửa đúng chỗ đó (cùng cảnh, cùng giây); người chấm KIỂM LẠI CHÍNH CHỖ ĐÓ TRƯỚC mọi mục khác (khung 8 hình/giây quanh giây bị chê). Chưa sửa hẳn → phần chứa mục đó CHƯA QUA.
- Điểm khách đã cho bản trước là SÀN: bản sau không được thấp hơn ở mặt khách khen. Phân vân giữa hai mức thì chấm mức thấp (máy + người chấm từng cho ~9 khi mắt người xem vẫn thấy sạn).

## Mã máy tự soi (chạy trước người chấm — người chấm đọc phiếu máy trước)
Máy KHÔNG thay người chấm; máy chặn sớm các lỗi LẶP. Còn LỖI ⛔ của máy thì chưa được gọi người chấm.
| Lúc | Máy | Mã | Chặn khi |
|---|---|---|---|
| Trước MỌI lệnh Muse (K, L0, L1, M, L2, L3, TT) | `cong_phieu.py` (trong `viet_lenh.py`) | — | PHIEU.md thiếu dòng "đã đọc bảng lỗi" hoặc sổ sửa sau giờ đọc |
| Trước L0, M, L2, L3, TT | `soat_loi.py`, `cham_kich_ban.py kiem` (trong `viet_lenh.py`) | A1 | < 7 cảnh, ngoài 170–235 chữ / 45–55 giây, từ cấm, `tu_khoa` không có trong lời, `khi_noi` lệch lời; kịch bản < 8/10, câu sáo, mở bằng chào; thiếu `nguon.md` |
| Trước L1, L2, L3, TT | `viet_lenh.py` (cổng mặt chuẩn, cổng bộ đồ) | B1 | `kol/mat-chuan.png` máy không dò được mặt (mô hình YuNet), `mo_ta_mat` còn "CHỜ…", thiếu dòng `khách duyệt mặt:` / `khách duyệt bộ đồ:` trong PHIEU.md (hoặc kol/KOL.md), ảnh sửa sau giờ duyệt |
| Trước L0, M, L2, L3, TT | `viet_lenh.py` | C1, C4 | lời nói tên công trình (tháp, chùa, phủ, miếu, nhà hát, bảo tàng…; tên hồ/sông/núi không bắt) mà thiếu ảnh mốc (trừ cảnh khai `khong_moc`); cảnh thiếu `toan_than`/`khong_toan_than`, thiếu `dong_tac`; mặt chuẩn ngoài `kol/`; thiếu tệp bối cảnh / ảnh mốc / khung đầu |
| Sau tải clip | `soi_clip_tai.py` (trong `nhan_tai.py`) | B2, B3, B5, C1 | 3 giây đầu mắt nhắm/nhíu mày/liếc/quay mặt; mũ đổi/mất; son lệch mặt chuẩn; nền khác ảnh mốc → clip vào `loai/` |
| Sau dựng | `tu_soat_review.py` (trong `dung_video.py`) | C10, A10, B6, B6b, C8, C6, C1, A2, A4, C3, A9, C4, B2b, B2/B3/B5 | xem đầu tệp `scripts/tu_soat_review.py`; phiếu máy ở `<video>/_tam/tu-soat/` |
| Máy KHÔNG đo | người | B1 danh tính, A3 vùng miền, túi | người soi mặt so tờ `khoa_mat.py clip`; nghe tai (mục E) |

Mục mã riêng người chấm phải tự xem thêm bằng mắt: **B2b** ánh mắt 2 giây đầu tự nhiên (không trừng, không nhìn chằm chằm, có chớp, người không đứng đơ) ⛔; **B6b** 3 khung đầu sau MỌI cắt (nhất là ngay sau cảnh chèn) mắt mở ≥ 60 % ⛔; **C1** mọi cảnh có địa danh giống ảnh mốc ⛔; **C4** cú toàn thân cùng chỗ đứng, cùng nền với cú trung.

## A. Mặt, trang điểm, bộ đồ (10 điểm) — chấm 2 lúc: ảnh khung đầu (trước clip) và clip/thành phẩm
Công cụ: `khoa_mat.py kol <thư mục>` → `khoa-mat/to-kol.jpg`; `khoa_mat.py clip <thư mục>` → `khoa-mat/to-mat.jpg` (mặt chuẩn đầu mỗi hàng, mỗi giây một ô), `to-do.jpg`.

| Mục | Điểm | CHẶN khi |
|---|---|---|
| Danh tính: so từng ô với mặt chuẩn theo thứ tự khung mặt → mắt → mũi → môi → tóc/mái → màu tóc | 4 | Mặt gầy hóp, cằm nhọn, bè ra, dài ra, mắt nhỏ đi, mũi to lên, già hơn, trông như người khác |
| Không méo: mắt cân, không lé; răng tách chiếc; tai, kính giữ nguyên; không biến dạng khi nghiêng, khi cười | 2 | Méo mà người xem thấy được |
| Xinh, trang điểm: nhẹ, tự nhiên, hợp đi chơi; da mịn đều màu mà vẫn thật | 2 | Da bóng nhựa/sáp; trang điểm đậm như đi tiệc; nốt lạ mọc thêm |
| Bộ đồ: mọi cảnh cùng một bộ, không đổi màu, không mất áo khoác, không mọc phụ kiện; tay đủ 5 ngón; đạo cụ không lơ lửng | 2 | Đổi bộ, ngón thừa/thiếu, đạo cụ biến hình |

Ghi điểm mặt từng clip: `python -X utf8 "<goi>/scripts/khoa_mat.py" cham <thư mục video> c1-noi.mp4 mat=4.5 do=5 --nguoi nd-soi-mat-kol`. QUA khi danh tính ≥ 3,5/4, mọi cảnh mặt ≥ 4/5, không CHẶN. Clip chỉ dùng một đoạn: ghi "chấm theo đoạn từ–đến" và đối chiếu `ke-hoach.json`. Khi chấm thành phẩm soi cả ảnh chèn và khung dừng hình: nhảy cỡ mặt ở chỗ nối là lỗi.

## B. Lời và giọng (10 điểm) — chấm 2 lúc: kịch bản (trước Muse) và clip/thành phẩm
Công cụ: `soat_loi.py <thư mục video>` (kịch bản); `so_loi.py <tệp.mp4>="<lời>"` (Whisper nghe lại, in THIẾU/THỪA, chữ/giây, lặng dài).

| Mục | Điểm | CHẶN khi |
|---|---|---|
| Khuôn: đủ 5 phần đúng thứ tự (móc câu → chứng minh → nỗi đau → giải pháp → kêu gọi), móc câu ≤ 5 giây gọi đúng người xem | 2 | Thiếu kêu gọi, móc câu không gọi ai |
| Tự nhiên: câu đủ chủ ngữ như người thật nói, chữ đệm đúng vùng miền, có câu hỏi tu từ, không văn viết, không câu cụt kiểu AI | 3 | Đọc lên nghe như thuyết minh / AI |
| Đúng sự thật: mọi ý về khu thấy trên ảnh hoặc có trong `nguon.md`; không hứa kết quả; KOL ảo không kể đã ở thật | 3 | Bịa tiện ích, giá, khoảng cách; "cam kết", "rẻ nhất", "100%" |
| Minh bạch AI: lời tự nhận người mẫu ảo hoặc nhãn trên hình | 1 | Không có cả hai |
| Thời lượng: mỗi cảnh ≤ 40 chữ, cả bài 170–235 chữ | 1 | `soat_loi.py` CHẶN |

Lúc nghe clip/thành phẩm: chữ thiếu/thừa/đọc sai nghĩa (không phải lỗi nghe của Whisper) là CHẶN nếu người nghe hiểu sai; tốc độ 4,2–4,9 chữ/giây có lên xuống; lặng giữa bài ≤ 0,9 giây; không mất chữ đầu/cuối ở chỗ nối; nhạc thấp hơn giọng ≥ 10 dB (số chuẩn: `khuon-loi.md` bảng SỐ LIỆU CHUẨN). Whisper hay nghe nhầm từ tiếng Anh và tên riêng: ghi để nghe tai (mục E), không tự kết luận.

## C. Dựng, đặt cạnh mẫu (10 điểm) — chấm thành phẩm
Công cụ: `tach_khung.py <thành phẩm> [<mẫu vàng>] --out <thư mục video>/_soi/khung` → tờ 1 khung/giây có mốc giờ + `cat.json` (điểm cắt). Soi từng điểm cắt bằng hai khung liền trước/sau và 3 giây cuối khung-theo-khung (`ffmpeg -ss <giây> -frames:v 1`). Mẫu so: `assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0011.md` (video mẫu của gói, từng cảnh), `vi-du-phu-chao-dich-vu.md` (ví dụ phụ: cách nói, các lớp chữ — không phải video mẫu) và video mẫu vàng của khách nếu đã có (`mau-vang/`).

| # | Mục (1 điểm mỗi mục; ghi hơn / ngang / kém mẫu) |
|---|---|
| 1 | Nhịp cắt: 2,5–4 giây một cú, 6–8 khối bối cảnh, mỗi khối 5–7 giây |
| 2 | Đẩy vào trong khối: cú sau gần hơn cú trước, không nhảy tư thế khó chịu ở chỗ nối (nối lúc mắt mở) |
| 3 | Cú mở như mẫu: 0,9–1,5 giây toàn cảnh địa danh nổi tiếng nhất (`mo_dau` trong ke-hoach.json, không người) rồi khối c1 toàn thân → trung → cận; hình khớp lời: nói gì thấy nấy; mở và kết cùng một chỗ |
| 4 | Động tác tay và nét mặt theo ý câu; không đứng đơ |
| 5 | Bối cảnh: đúng nơi thật, đẹp, ánh sáng thật, người đúng tỉ lệ, bóng đổ hợp hướng sáng, không chữ lạ |
| 6 | Phụ đề: 2–4 chữ một lần, trắng viền đen, 1 từ khóa vàng, khớp miệng (lệch ≤ 0,2 giây), không che mặt, đúng chính tả |
| 7 | Thẻ nhấn ý ~1 thẻ/khối; ô ảnh góc đúng là bối cảnh đang thấy |
| 8 | Nhãn: "Video do AI tạo ra" + "Cảnh minh họa AI" suốt video, "Người mẫu ảo do AI tạo ra" khi KOL xuất hiện lần đầu; thẻ kết rõ chữ |
| 9 | Âm thanh: nhạc nhẹ dưới giọng, không bụp ở chỗ nối, không tắt cụt; −15 đến −13 LUFS (`ffmpeg -i <tệp> -af ebur128 -f null -`) |
| 10 | Cảm giác tổng: lướt mạng có muốn xem hết không, có thấy "quay điện thoại thật" không |

QUA khi ≥ 9,0, không CHẶN (nhảy cỡ mặt, nhảy tư thế ở chỗ nối mà người xem thấy) và không mục nào kém mẫu.

## D. Giám sát cuối — ĐẠT / SỬA LẠI
1. Đủ phiếu A, B, C của vòng mới nhất, chấm đúng tệp thành phẩm mới nhất (so tên, giờ sửa). Thiếu là SỬA LẠI.
2. Kỹ thuật (đo, không đoán): `ffprobe` → 1080×1920, 24 hình/giây, 40–58 giây, có tiếng; −15 đến −13 LUFS; không khung đen đầu/cuối.
3. `khoa_mat.py kiem <thư mục video>` in QUA. Khách chưa duyệt mặt thì ghi "chờ khách duyệt mặt" — chưa được đăng.
4. Tự chọn 3 chỗ dễ lỗi nhất (chỗ nối cảnh, cận mặt, 3 giây cuối) xem lại. Phiếu chỉ ghi chung chung "ổn" là không hợp lệ.
5. Nhãn AI đủ; không lời hứa sai; bối cảnh minh họa (nếu có) được ghi là minh họa.
6. Có phiếu nghe tai (mục E) ĐẠT.
7. So mẫu: không kém mẫu ở mặt nào trong 4 mặt lớn (mặt KOL, lời và giọng, dựng, bối cảnh). Một mặt kém là SỬA LẠI.
8. Lỗi mới của vòng này đã ghi vào `so-loi.md` mục "Lỗi mới" và `references/bai-hoc.md` (lỗi | vì sao | cách chặn).
9. Phiếu máy tự soi mới nhất (`<video>/_tam/tu-soat/<video>-<thành phẩm>.json`) không còn LỖI ⛔; PHIEU.md có dòng "đã đọc bảng lỗi"; mọi clip dùng có `<clip>.soi.json` kết luận ĐẠT.

## E. Nghe tai (BẮT BUỘC trước khi giao — máy không đo được vùng miền)
Mở từng clip đã chọn rồi thành phẩm bằng trình phát nhạc/video trên máy, đeo tai nghe, nghe trọn:
1. Mọi clip CÙNG một giọng, cùng vùng miền khách chọn (Bắc/Nam). Một clip lệch vùng hoặc đổi người nói = CHẶN, tạo lại clip đó.
2. Soát từng chữ hay đọc sai: từ tiếng Anh (AI, view, check-in…), tên khu, tên địa danh, số tiền.
3. Tốc độ nhanh nhẹn như video review thật, không đều đều như kể chuyện.
Claude không nghe được: **nhờ khách nghe** (gửi đường dẫn clip/thành phẩm kèm 3 câu hỏi trên), hoặc chạy `so_loi.py` rồi hỏi khách những chữ Whisper nghe khác. Ghi `phieu/vN-nghe-tai.md`: `đã nghe vùng miền + chữ đọc sai: ĐẠT/LỖI <cảnh, chữ>` + người nghe + giờ. Thiếu phiếu này thì không được kết luận ĐẠT.

## Thang tổng (sàn giao: A, B, C mỗi phần ≥ 9,0/10, không lỗi CHẶN)
Điểm video = trung bình A, B, C. Kém mẫu ở bất kỳ mặt nào → SỬA LẠI. Video thứ hai trở đi: không thấp hơn điểm video đã được khách duyệt (mẫu vàng).
