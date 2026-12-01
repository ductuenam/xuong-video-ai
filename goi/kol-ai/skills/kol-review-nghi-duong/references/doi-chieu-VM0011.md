# Tờ so mẫu — video review điểm du lịch mẫu (`video-mau.mp4`)

> **Nguyên tắc tham chiếu phong cách & concept (kèm tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg`):** AI mở tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg` cùng bảng phân tích này để **học tinh thần thẩm mỹ, nhịp chuyển cảnh, độ thoáng của chữ, tỷ lệ khung hình và cách dẫn dắt cảm xúc** — **tuyệt đối không rập khuôn máy móc 100%** (không ép cứng số cảnh, độ dài từng câu hay bố cục y hệt mẫu khi chủ đề, ngành nghề hoặc tư liệu thật của người dùng khác mẫu).

`video-mau.mp4` là video điểm cao nhất của loại này mà đã kiểm chuẩn 10/10: review một khu du lịch trên núi (Đà Nẵng), KOL AI nói vào máy, 8 cảnh, 45,4 giây. Ba người chấm độc lập: 9,0 · 8,8 · 9,0 / 10. Bản trong gói là bản nhẹ 720×1280; bản thật ra 1080×1920. Mặt KOL trong video là của bản mẫu, chỉ để xem cách làm; KOL của anh/chị do gói tạo riêng.
Video đầu tiên của anh/chị: mở `video-mau.mp4` và video mới cạnh nhau, so từng dòng dưới đây; kém mặt nào thì sửa mặt đó trước khi giao. Từ video thứ 2: video anh/chị đã duyệt thành mẫu riêng (`mau-vang/`).

## Số đo bản mẫu
| Mặt | Bản mẫu | Cách đo |
|---|---|---|
| Khổ | dọc 9:16, 1080×1920, 24 hình/giây | `ffprobe` |
| Độ dài | 45,4 giây, 8 cảnh, mỗi cảnh 3,5–7,7 giây; cả bài tăng tốc 1,15 lần cho nhịp nhanh | `ffprobe` |
| Độ to | −14,0 LUFS, đỉnh −1,5 dB | ffmpeg ebur128 · `tu_soat_review.py` (A10) |
| Mạch lời | móc câu → chứng minh (5 cảnh) → nỗi đau → kêu gọi lưu lại | `loi.json`, `references/khuon-loi.md` |
| Hình khớp lời | nói tới địa danh nào thì KOL đứng đúng địa danh đó (cảnh có công trình phải có ảnh mốc) | `tu_soat_review.py` (C1) |
| Cú mở | 1,4 giây đầu là toàn cảnh địa danh nổi tiếng nhất + thẻ tên địa danh, rồi mới tới KOL | mắt |
| Phụ đề | chữ trắng viền đen, 3–4 chữ một cụm, từ khóa vàng, hiện ≤ 0,1 s sau tiếng | `soat_loi.py` |
| Nhãn | "Video do AI tạo ra" góc trên trái suốt video; "Cảnh minh họa AI" khi chèn cảnh toàn | mắt |
| Mặt | một KOL, một bộ đồ (áo sơ mi trắng, mũ cói, túi cói) suốt 8 cảnh; cảnh lạnh thêm áo khoác mỏng đúng lời | `soi_clip_tai.py` + agent soi mặt |
| Điểm cắt | không cắt lúc mắt nhắm, đuôi sau chữ cuối < 0,3 s, không lặp chữ | `tu_soat_review.py` (B6, C10, A2) |

## Từng cảnh (xem `assets/assets/mau/to-khung-mau.jpg`, mỗi ô 1 cảnh)
| Cảnh | Giây | Phần | Lời (tóm) | Hình | Thẻ chữ |
|---|---|---|---|---|---|
| 1 | 0–7,7 | móc câu | "Lên đây mà chỉ chụp ở cây cầu nổi tiếng thì phí lắm…" | toàn cảnh cây cầu bàn tay → KOL nói, cú đẩy gần 1,3× | "<TÊN ĐỊA DANH> – <TỈNH>" vàng |
| 2 | 7,7–13,2 | chứng minh | đi cáp treo ~20 phút, ngắm rừng và mây | KOL ngồi trong cabin cáp treo, chỉ ra cửa | "Cáp treo tầm 20 phút" |
| 3 | 13,2–20,3 | chứng minh | làng kiểu Pháp, nhà thờ, quảng trường | KOL trước nhà thờ, tay mở về phía công trình | "Làng Pháp" |
| 4 | 20,3–25,8 | chứng minh | vườn hoa trên đỉnh núi | KOL giữa vườn hoa, ô ảnh nhỏ góc trên trái | "Vườn hoa trên đỉnh núi" |
| 5 | 25,8–30,3 | chứng minh | khu vui chơi cho trẻ con | KOL trước vòng quay ngựa gỗ, tay chỉ | "Fantasy Park" |
| 6 | 30,3–35,8 | chứng minh | sương mù lên rất nhanh | KOL, nền mây phủ núi | "Sương mù lên rất nhanh" |
| 7 | 35,8–39,3 | nỗi đau | sợ nóng? trên này mát hơn nhiều | KOL khoác thêm áo mỏng, đường mòn rừng thông | "Mang áo khoác mỏng" |
| 8 | 39,3–45,4 | kêu gọi | "Lưu lại đi nhá… nhớ đi sớm cho đỡ đông" | KOL trước cây cầu bàn tay (khép vòng với cảnh 1) | thẻ kết |

## Cái làm nên điểm cao (giữ lại)
- Mở bằng hình địa danh "ai cũng biết" + câu ngược ý ("chỉ chụp ở đó thì phí") → giữ người xem.
- Mỗi cảnh một địa điểm thật trong khu, lời nói gì hình có nấy; số liệu có nguồn (`nguon.md`), không giá, không hứa.
- Cùng một mặt, một bộ đồ mọi cảnh; khung trung cảnh gần, mặt rõ; giọng tự nhiên như người đi thật.
- Kết khép vòng về hình mở đầu + lời kêu gọi "lưu lại".

## Còn kém ở bản mẫu (làm tốt hơn nếu được)
- Cảnh 7 khoác thêm áo: nếu lời không nói "áo khoác" thì giữ một bộ đồ.
- Một vài cảnh nền AI còn hơi "đẹp quá": thêm người đi lại xa xa, ánh sáng tự nhiên hơn cho cảm giác quay thật.
