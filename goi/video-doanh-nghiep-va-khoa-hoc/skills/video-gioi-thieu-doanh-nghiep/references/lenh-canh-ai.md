# Lệnh tạo cảnh AI (Muse, Google Flow, Kling…) — khung đã ra tốt

## Tham chiếu gửi kèm mọi lô
- `nhan-vat-dan.png`: ảnh mốc nhân vật dẫn chính (nhân vật AI, lấy từ cảnh đẹp nhất của lô thử). KHÔNG dùng ảnh người thật khi chưa có đồng ý.
- `trang-phuc.jpg`: ảnh CHỈ PHẦN ÁO đồng phục (cắt bỏ mặt, nhất là mặt trẻ em).
- `logo.png`: logo nền trong.

## Khung lệnh (thay phần <…>; mỗi tin ≤ 6 video, cùng một đoạn chat)
```
Tạo <N> video riêng bằng <tên công cụ video>, BẮT BUỘC khung NGANG 16:9, mỗi video một cảnh liền 8 giây,
không lời nói, không nhạc, không chữ, không phụ đề, không biển hiệu, không chữ trên tường, màn hình chỉ hiện khối màu mờ.
Phong cách: phim tài liệu <ngành: trường mầm non / phòng khám / nhà hàng…> Việt Nam quay bằng điện thoại cầm tay,
chân thực, ánh sáng tự nhiên, màu tự nhiên không rực, da người thật có kết cấu, không bóng mịn như búp bê.
Mỗi cảnh 3–6 người, mỗi người một vẻ (tuổi, tóc, dáng khác nhau), không cười toe cùng lúc.
NHÂN VẬT DẪN CHÍNH: đúng người trong ảnh nhan-vat-dan.png: <tả bằng lời: tuổi, tóc, trang phục>.
TRANG PHỤC: như ảnh áo đính kèm: <tả màu, cổ, tay, viền>; logo NHỎ ở ngực trái; KHÔNG in chữ to trước ngực.
AN TOÀN: <trường học: trẻ không đeo balo khi vận động hay trong lớp; leo/đu luôn có người lớn đứng sát đỡ; có thảm đệm;
không leo cao quá đầu người lớn> <bếp: đội mũ, đeo găng; nhà máy: đồ bảo hộ>.
Video 1 (n01): <bối cảnh cụ thể, hành động từng nhịp, ánh sáng, máy quay (đẩy chậm / lùi / lia ngang)>.
Video 2 (n02): …
Gửi đủ <N> video, xong báo kích thước và thời lượng từng video.
```

## Điều đã sai khi lệnh thiếu dặn
| Thiếu dặn | Ra hỏng |
|---|---|
| "không balo" | trẻ đeo balo leo dây, đu vòng → CHẶN |
| "không chữ, không biển hiệu" | biển tên trường/khu bịa to giữa khung, áo in chữ to trước ngực |
| "người lớn đứng sát", "không leo cao" | trẻ leo sát trần, không ai đỡ → CHẶN; công cụ còn tự loại clip |
| tả nhân vật bằng "đúng người trong video trước" | 1–3 giây đầu chèn cảnh cũ rồi chuyển mờ; báo lỗi kiểm duyệt |
| mở đầu mô tả bằng mã cảnh "N03: …" | công cụ in mã lên biển hiệu |
| "học sinh lớn 12–14 tuổi" | ra trẻ 7–9 tuổi → dùng cho cảnh khác, tạo lại nếu cần đúng tuổi |

## Danh sách cảnh mẫu (trường mầm non, 17 cảnh, đủ cho 2:50)
| Mã | Đoạn | Cảnh |
|---|---|---|
| n01 | Mở | Sân trường buổi sáng, bé gái tóc buộc hai bên chạy vào ôm cô dẫn chính |
| n02 | Mầm non | Cô kể chuyện bằng sách tranh, 5 bé ngồi vòng tròn trên thảm |
| n03 | Mầm non | Hai bé xếp tháp khối gỗ, cô cúi xuống khen, bé vỗ tay |
| n04 | Vận động | Bé nhảy qua chuỗi khối xốp, lăn bóng lớn, bạn xếp hàng chờ |
| n05 | Vận động | Trẻ leo tường leo thấp, có thảm, huấn luyện viên đứng sát |
| n06 | Bán trú | Bữa trưa: 6 bé ăn bằng khay inox, cô xới cơm |
| n07 | Bán trú | Phòng ngủ trưa: bé nằm nệm nhỏ ngay hàng, cô đắp chăn, ánh sáng dịu |
| n08 | Bán trú | Học sinh tiểu học tự làm bài ở bàn dài, cô kiểm tra vở |
| n09 | Kỹ năng | Bé tự cởi giày, xếp gọn lên kệ |
| n10 | Kỹ năng | Nhóm 4 bé chia đồ chơi, một bé giơ tay phát biểu |
| n11 | Thiên nhiên | Vườn rau: bé tưới rau, bé khác nhổ cỏ, cô hướng dẫn |
| n12 | Trải nghiệm | Bé nhổ khoai lang, giơ củ lên cười |
| n13 | Ngoại ngữ | Cô giơ thẻ hình con vật (không chữ), bé giơ tay trả lời |
| n14 | Cộng đồng | Phụ huynh và bé nghe cô chia sẻ bữa ăn cân bằng với mô hình rau củ, bảng không chữ |
| n15 | Cảm xúc | Cả lớp chạy ùa ra sân cỏ, cô chạy theo cười, máy lùi |
| n16 | Tuyển dụng | Phòng giáo viên: cô dẫn chính và 3 đồng nghiệp trao đổi giáo án, bắt tay chào cô mới |
| n17 | Tuyển dụng | Cô mới được hướng dẫn trong lớp trống buổi sáng |
Doanh nghiệp: thay bằng quy trình làm việc (đón khách, tư vấn, sản xuất, kiểm tra chất lượng, giao hàng, đội ngũ họp).

## Sổ soi từng lô (ghi trong CANH-AI.md)
| Cảnh | Kết quả | Ghi chú |
|---|---|---|
| n01 | ĐẠT / ĐẠT có điều kiện (cắt khung tránh chữ mờ góc) / KHÔNG ĐẠT → tạo lại kèm dặn thêm | |
