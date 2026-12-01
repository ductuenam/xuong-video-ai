# Bài học nghề — video người thật nói + edit video quay thô

Đọc ở Bước 0 mỗi video, cùng `references/loi-da-gap.md` (sổ lỗi đầy đủ) và `references/da-chot.md`. Mỗi dòng là một lỗi đã thật sự xảy ra khi làm loại video này, lý do gốc và cách chặn đã thử đạt. Gặp lỗi mới thì thêm một hàng cuối bảng; lỗi gặp lần 2 nghĩa là cách chặn cũ chưa đủ, phải đưa vào máy kiểm.

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Lặp chữ ở chỗ cắt ("nhân viên nhân viên"), nghe cả bài không thấy | Người nói lặp liền 2–3 chữ, hoặc nói lại sau tiếng "ờ" xen giữa | `edit.py` tự bỏ lặp liền và lần nói trước khi chuỗi ≥ 4 chữ lặp lại trong 12 chữ; `nghiem_thu.py` nghe riêng từng chỗ nối |
| Mất chữ đầu câu / cụt chữ cuối | Điểm cắt theo năng lượng tiếng, không theo chữ | Điểm vào theo chữ đầu nghe được, điểm cắt giữa khe lặng thật; không tự kéo điểm kết tới khe sau (đoạn chồng nhau, mất chữ) |
| Khoảng lặng 0,7–1,4 s lọt qua dù máy báo đạt | Đệm hai lần (cắt + ghép); bộ nén nâng tiếng ồn phòng nên đo năng lượng không thấy | Không đệm ở `edit.py`; đo lặng bằng VAD; tách đoạn ở khe lặng thật > 0,45 s |
| Máy nghe bịa câu ("Hẹn gặp lại các bạn trong video sau") hoặc chép lặp đầu câu trước vào câu sau | Mô hình nghe tự điền câu quen ở khoảng lặng, cuối file | Bỏ câu ≥ 4 chữ nói nhanh hơn 7 chữ/giây; câu lạ không có trong file thì nghe tai trước khi kết luận |
| Máy nghe lạc tiếng (ra chữ Hàn, Nga, tên lạ) ở một đoạn | Nhạc nền / tiếng ồn làm nhận sai ngôn ngữ | `edit.py` tự nghe lại đoạn đó ép tiếng Việt; ghi tên riêng vào `sua` để tự vào `goi-y.txt` |
| Sửa tay `loi.txt` → mốc cảnh lệch cả video | Số dòng phụ đề gắn với mốc cảnh | Chữ nghe sai ghi ở `sua` của `chon.json`, không sửa tay `loi.txt` |
| Phụ đề sai chính tả ("đất đỏ" thay "đắt đỏ"), ngắt đôi từ ghép ("kiểm \| tra") | Máy nghe theo âm; ngắt dòng theo độ dài | `sua` trong `chon.json`; ngắt dòng ở chỗ người nói ngừng, trừ cặp chữ trong `scripts/tu_ghep.txt` |
| Dòng phụ đề hiện chưa tới 0,7 s, đọc không kịp | Cụm ngắn đứng riêng | `edit.py` gộp vào dòng kề; người chấm soát |
| Tiêu đề cắt ngang ý ("BẠN ĐANG LO / LẮNG VỀ TƯƠNG") | Lấy 6 chữ đầu tự động | `tieuDe` do người dựng đặt từ ý chính câu đầu, ≤ 14 ký tự mỗi dòng |
| Thẻ tiêu đề hiện trước giọng 2 s | Đặt mốc thời gian cố định | Thẻ hiện ở dòng nói đúng chữ của tiêu đề (`edit.py` tự tìm) |
| Video chỉ có người nói, dễ nhàm | Không có cảnh minh họa | 2–4 `minhHoa` (30–50% thời lượng), không ở câu đầu/cuối, không liền nhau |
| Cảnh minh họa lạc nghề (cảnh công nghệ trong video spa, bánh) | Lấy clip kho theo từ khóa chung | Chỉ chọn clip khớp ĐÚNG ý câu VÀ hợp nghề; không có thì ảnh/clip của người dùng (TOI) hoặc thẻ đồ họa |
| Cảnh hoạt hình, đồ chơi tí hon trong video giới thiệu bản thân | Kho có clip kiểu đó | `lap_canh.py` chặn clip ghi chú "tí hon", "hoạt hình", "cartoon", "đồ chơi"; ghi đúng kiểu ở cột `ghi_chu` khi thêm clip |
| Chữ trên cảnh xuống ba dòng, che mặt | Mỗi dòng > 15 ký tự | `flow-chu` ≤ 14–15 ký tự mỗi dòng; soát ảnh tĩnh trước khi xuất |
| Thẻ chữ / phụ đề chạm cằm, che miệng | Đặt y cố định, không đo mặt | `phu_de_duoi_cam.py` đo đáy mặt từng cảnh (YuNet), phụ đề ≥ đáy mặt + 40 px |
| Chữ nằm dưới nút bấm, caption của TikTok/Shorts | Phụ đề ở y 1460–1650, chữ tràn mép phải | Vùng an toàn x 90–890, y 250–1300; `tu_soat.py` tô đỏ vùng che |
| Hình và phụ đề đổi sớm trước khi nói xong chữ cuối | Mốc lấy theo giờ hết chữ của máy nghe, thường sớm 0,2–0,37 s | `doi_moc_phu_de.py` dời mốc ≥ 0,12 s sau đuôi chữ; cổng `kiem_moc_doi_canh.py` chặn |
| Câu chốt phóng to làm hình mờ | Phóng 1,14 lần, độ nét còn 61% | Phóng ≤ 1,08; nghiệm thu đo độ nét |
| Âm lúc to lúc nhỏ, nhạc đè giọng | Đặt nhạc theo % cố định | Đo LUFS thật, nhạc thấp hơn giọng ~20 dB; 3 bản chuẩn −15 LUFS, đỉnh −1,5 dBTP |
| Nhạc dính bản quyền khi đăng lại nền tảng khác | Một bài dùng cho mọi nền tảng | Ba bản âm fb / tt (không nhạc) / yt; chỉ bài có giấy phép ghi trong `da-chot.json` |
| File quay qua điện thoại bị nén 480×854 | Gửi qua ứng dụng nhắn tin | Kiểm độ phân giải khi nhận, xin file gốc ngay |
| File quay gần như không có tiếng (-52 dB) | Quay sai micro / file màn hình | Báo người dùng file không có lời, không dựng tiếp |
| Màn quay ngang trong khung dọc có viền đen, người nói nhỏ | Quay ngang rồi xuất dọc | `edit.py` cắt viền, đặt giữa trên nền mờ, phóng dải giữa |
| Giọng AI đọc rời rạc, mỗi hơi < 1 s | Bỏ hết hoặc đặt quá nhiều dấu phẩy | Bản đọc liền hơi, dấu phẩy chỉ ở chỗ chuyển ý; `do_nhip.py` nhắm 1,6–2,0 s mỗi hơi |
| Làm lại cả video khi chỉ sai một chỗ, bản sau kém bản đầu | Không giữ bản người dùng đã xem | Sai đâu sửa đó: giữ bản cũ, sửa đúng chỗ, dựng lại từ bước gần nhất (`--tu …`) |
