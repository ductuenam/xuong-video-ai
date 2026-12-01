# Lệnh Muse cho clip KOL nói

## Luật lệnh (đọc trước khi viết)
- **Mỗi video CHỈ 1 ảnh** = khung đầu của chính cảnh đó. Đính thêm ảnh mặt chính làm "tham chiếu" thì Muse TRỘN hai mặt, độ giống tụt rõ. Mặt đã nằm sẵn trong khung đầu (khung đầu tạo từ ảnh mặt chính).
- **Mỗi cảnh 2 bản độc lập**, gộp tối đa 3 cảnh (6 video) một lượt — để còn bản dự phòng và để Muse không bỏ sót.
- **KHÔNG ghi hướng dẫn phát âm** ("đọc X là Y", "phát âm…"): Muse đọc luôn phần đó thành lời. Từ tiếng Anh để NGUYÊN trong `Lời: "…"`. Muse đọc sai thì tạo lại bản khác hoặc đổi câu.
- **Không cười mặc định cuối cảnh:** sau chữ cuối môi khép, mặt bình thường, nhìn máy. Dựng cắt ngay sau chữ cuối.
- **Phần động tác chỉ tả thời điểm/ý** (đầu câu, giữa câu, cuối câu), KHÔNG trích lời trong ngoặc kép — Muse sẽ đọc thành lời thừa. Chỉ phần `Lời:` có ngoặc kép.
- **Giọng gắn theo đoạn chat Muse:** ghi "giọng miền Bắc" trong lệnh KHÔNG chắc đổi được giọng; mỗi đoạn chat Muse tự chọn một giọng và đôi khi tự đổi. Cách làm: tạo cảnh đầu tiên, NGHE xem đúng vùng miền chưa; đúng thì làm MỌI cảnh còn lại trong CHÍNH đoạn chat đó. Sai thì mở đoạn chat mới thử lại.
- Gửi xong phải kiểm lệnh đã hiện trong khung chat Muse (gửi lúc trang đang tải là mất lệnh).
- Máy kiểm lệnh trước khi gửi: `python -X utf8 scripts/kiem_loi.py lenh <tệp-lenh.txt> --giong bac|nam`.

## Khung lệnh clip (thay phần trong <>)
Câu giọng: Bắc = `Giọng nữ Hà Nội trẻ`; Nam = `Giọng nữ Sài Gòn trẻ` (KOL nam thì đổi "nữ" → "nam").

```
Tạo <2×số cảnh> video bằng Muse Video, mỗi video 10 giây, một cảnh liền, dọc 9:16. QUAN TRỌNG: mỗi video CHỈ dùng ĐÚNG 1 ảnh — ảnh khung đầu của chính cảnh đó (ghi bên dưới); KHÔNG dùng ảnh nào khác làm tham chiếu mặt. Giữ mặt, tóc, son, trang phục y hệt ảnh đầu trong MỌI khung. KHÓA SON: son giữ ĐÚNG màu son của ảnh đầu từ khung đầu đến khung cuối, kể cả khi mở miệng nói; không bóng, không đậm thêm, không đổi màu. Mắt luôn mở to hai mí như ảnh đầu, không nhắm lâu, không nheo, không nhíu mày, không sụp mí. Tóc giữ y như ảnh đầu. Như vlog quay điện thoại cầm tay trong nhà, máy đứng yên, rung rất nhẹ, KHÔNG zoom, không tiến lùi, giữ cỡ khung như ảnh đầu. <Câu giọng> (cùng một giọng cho mọi cảnh), nhanh nhẹn, hoạt bát, rõ chữ, tự nhiên như video review thật, khoảng 5 chữ mỗi giây, không đều đều như kể chuyện; nói liền mạch, giữa hai ý chỉ ngắt hơi tối đa 0,3 giây, đầu giữ yên khi ngắt; nói ngay từ khung đầu; đọc ĐÚNG TỪNG CHỮ, mỗi chữ một lần, không thêm, không lặp; NÓI XONG TRƯỚC GIÂY 8,5; sau chữ cuối KHÔNG cười, không nhoẻn miệng: môi khép tự nhiên, mặt bình thường, mắt nhìn máy, đầu yên tới hết video. Ngón tay đủ năm ngón. Không nhạc, không chữ, không logo. Ảnh đính kèm theo thứ tự: ảnh 1 = khung đầu <cảnh A>, ảnh 2 = khung đầu <cảnh B>… Mỗi cảnh tạo HAI bản độc lập, cùng ảnh khung đầu, cùng lời.
VIDEO 1: tên tệp <c01a-noi.mp4>, ảnh khung đầu = ảnh 1 (chỉ ảnh này). Động tác: <đầu câu vẫy tay chào, cuối câu nghiêng đầu nhìn máy>. Lời: "<lời đúng từng chữ>"
VIDEO 2: tên tệp <c01b-noi.mp4>, ảnh khung đầu = ảnh 1 (chỉ ảnh này). Động tác: <như VIDEO 1>. Lời: "<như VIDEO 1>"
…
Xong gửi đủ video, báo tên tệp, kích thước, thời lượng từng video.
```

## Ví dụ động tác đã đạt (tả thời điểm, không trích lời)
- Câu hỏi tò mò: chống cằm, liếc sang laptop. Câu mời kể chuyện: chỉ nhẹ tay về phía máy.
- Lúc động viên: giơ bàn tay như trấn an. Lúc nói chỗ sai: ngón trỏ chỉ xuống.
- Lúc nói chuyện ghi nhớ: chạm ngón tay lên thái dương. Lúc nói tiến bộ dần: tay đưa dần lên như bậc thang.
- Cảnh liệt kê 3 ý: đếm ngón tay 1, 2, 3 theo từng ý. Kết: tay lên ngực, gật đầu (không cười đuôi).

## Lệnh ảnh khung đầu (mỗi cảnh một ảnh)
Đính ĐÚNG 1 ảnh: ảnh mặt chính của KOL (`kol/anh-mat/chinh.*`). Mẫu:
```
Tạo 1 ảnh dọc 9:16, ảnh chụp như khung hình vlog điện thoại thật. Người trong ảnh đính kèm: giữ ĐÚNG khuôn mặt, kiểu tóc, màu son, nốt ruồi (nếu có), độ đầy đặn của mặt; không làm gầy mặt, không đổi tuổi. Trang phục: <bộ đồ xuyên suốt ghi trong kol/KOL.md>. Bối cảnh: <góc nhà của cảnh này: sofa phòng khách / bàn làm việc có laptop tắt màn hình / cạnh cửa sổ / đảo bếp / hành lang / ban công…>, ánh sáng cửa sổ mềm, sáng sủa. Cỡ khung: trung cảnh ngang ngực, người ở giữa khung, mặt ở 1/3 trên, nhìn thẳng máy, miệng khép, mắt mở. Da thật có lỗ chân lông nhẹ, mịn, đều màu, trang điểm nhẹ tự nhiên. Không chữ, không logo, không màn hình có chữ, ngón tay đủ 5 ngón.
```
Ảnh về: đặt cạnh ảnh mặt chính, soi ở cỡ thật. Mặt khác, gầy đi, son đổi màu → làm lại ảnh, KHÔNG tạo clip từ ảnh lệch.
