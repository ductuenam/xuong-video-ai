# Tờ so mẫu — video phối đồ mẫu (`bản mẫu chuẩn VM0009`)

> **Nguyên tắc tham chiếu phong cách & concept (kèm tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg`):** AI mở tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg` cùng bảng phân tích này để **học tinh thần thẩm mỹ, nhịp chuyển cảnh, độ thoáng của chữ, tỷ lệ khung hình và cách dẫn dắt cảm xúc** — **tuyệt đối không rập khuôn máy móc 100%** (không ép cứng số cảnh, độ dài từng câu hay bố cục y hệt mẫu khi chủ đề, ngành nghề hoặc tư liệu thật của người dùng khác mẫu).

`bản mẫu chuẩn VM0009` là video điểm cao nhất của loại này mà đã kiểm chuẩn 10/10 (10/10, chủ đề "Đi chơi Noel mặc gì? 12 set"), bản nhẹ 720×1280; bản thật ra 1080×1920. Mặt người mẫu trong video là KOL của bản mẫu, chỉ để xem cách làm; KOL của anh/chị do gói tạo riêng.
Video đầu tiên của anh/chị: mở `bản mẫu chuẩn VM0009` và video mới cạnh nhau, so từng dòng dưới đây; kém mặt nào thì sửa mặt đó trước khi giao. Từ video thứ 2: video anh/chị đã duyệt thành mẫu riêng (`mau-vang/` trong thư mục làm việc).

## Số đo bản mẫu
| Mặt | Bản mẫu | Cách đo |
|---|---|---|
| Khổ | dọc 9:16, 1080×1920, 30 hình/giây | `ffprobe` |
| Độ dài | 24,6 giây: bìa ~1,8 giây + 12 bộ, mỗi bộ 3 phách (~1,9 giây), chuyển cảnh vệt sáng đúng phách, mờ dần ở bộ cuối | `ffprobe` |
| Nhạc | 95 nhịp/phút (phách 0,632 s) | `do_phach.py` |
| Khớp phách | lệch trung vị 14 ms, lớn nhất 22,5 ms → ĐẠT (≤ 33 ms) | `do_cat.py --json` |
| Độ to | −13,7 LUFS, đỉnh −2,1 dB | ffmpeg loudnorm |
| Bìa | tiêu đề vàng 2 dòng "Đi chơi Noel mặc gì? / 12 set thu đông ấm mà xinh" | mắt |
| Bố cục mỗi bộ | ô trái toàn thân trọn đầu→giày, ô phải nửa người thấy rõ chất vải + túi; nhãn "set N" góc trên phải | mắt, `assets/assets/mau/to-khung-mau.jpg` |

## Từng cảnh (xem `assets/assets/mau/to-khung-mau.jpg`, mỗi ô 1 bộ)
| Bộ | Giây | Đồ chính | Túi / phụ kiện | Dáng |
|---|---|---|---|---|
| Bìa | 0–1,8 | bộ 1 + tiêu đề | — | — |
| 1 | 1,8–3,7 | áo khoác dạ dài trắng kem, len cổ lọ be, quần ống rộng be | túi hộp đỏ rượu, bốt kem | bước đi |
| 2 | 3,7–5,7 | áo dạ ngắn xám than, len cổ lọ đen, chân váy dài đen | túi tote đen, giày nhung đỏ | đứng thẳng |
| 3 | 5,7–7,4 | áo dạ lạc đà, sơ mi cổ sen + len kem, chân váy kẻ đỏ | túi nâu đỏ, bốt nâu | cầm túi trước người |
| 4 | 7,4–9,4 | áo phao xanh than, khăn vàng mù tạt, quần ống rộng xám | túi đeo chéo xanh than | tay trong túi áo |
| 5 | 9,4–11,4 | áo lông cừu kem ngắn, len nâu, quần ống loe nhung nâu | túi dây rút xanh rêu | vẫy tay |
| 6 | 11,4–13,1 | áo dạ xám than thắt đai, len cổ lọ xám | túi hộp hồng | chạm cổ áo |
| 7 | 13,1–15,1 | váy len xanh nhạt, cardigan kem | ví cầm tay xanh than | chạm tóc |
| 8 | 15,1–17,0 | váy nhung đỏ rượu, áo choàng đen nơ kem | túi nhung đen | hai tay cầm túi |
| 9 | 17,0–18,8 | áo len hoa tuyết kem, chân váy đen (+ áo dạ đỏ) | túi kem, cốc ca cao | cầm cốc |
| 10 | 18,8–20,7 | áo dạ đỏ, khăn len kem | túi hộp kem | hai tay cầm quai túi |
| 11 | 20,7–22,7 | blazer kẻ ô, len cổ lọ kem, quần ống rộng đen | túi đeo vai xanh rêu | tay chống nhẹ |
| 12 | 22,7–24,6 | cardigan dài hồng, len cổ lọ kem, chân váy xếp ly kem | túi kem, kẹp nơ đỏ, bốt kem | chạm tóc |

## Cái làm nên 10 điểm (giữ lại)
- Một người mẫu, một bối cảnh (phố gạch, cửa xanh, vòng hoa Noel) cho cả 12 bộ → người xem chỉ để ý quần áo.
- Mỗi bộ một dáng khác nhau; túi, giày, phụ kiện khớp màu từng bộ; không logo, không chữ lạ.
- Ảnh không vá, không thay mặt: tạo lại cả ảnh khi lỗi.
- Cắt đúng phách, nhịp nhanh (3 phách/bộ) hợp video 12 bộ; video 5–6 bộ thì dùng 4 phách/bộ như bản làm bằng gói.

## Còn kém ở bản mẫu (làm tốt hơn nếu được)
- Túi bộ 11 ở ô nửa người bị cắt ~1/3 (dời `tam_x` để túi nằm trọn ô).
- Bộ 5 vẫy tay ở cả 2 ô (nên mỗi ô một động tác).
- Nhạc trong bản mẫu là nhạc thư viện chỉ dùng được trên Facebook/Instagram; khi đăng thật chọn nhạc trong ứng dụng, cùng số nhịp/phút.
