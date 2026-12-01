# Tờ so mẫu — video lookbook mẫu (`video-mau.mp4`)

> **Nguyên tắc tham chiếu phong cách & concept (kèm tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg`):** AI mở tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg` cùng bảng phân tích này để **học tinh thần thẩm mỹ, nhịp chuyển cảnh, độ thoáng của chữ, tỷ lệ khung hình và cách dẫn dắt cảm xúc** — **tuyệt đối không rập khuôn máy móc 100%** (không ép cứng số cảnh, độ dài từng câu hay bố cục y hệt mẫu khi chủ đề, ngành nghề hoặc tư liệu thật của người dùng khác mẫu).

Video mẫu là bản người bán làm bằng chính khuôn này, chấm 9,15/10 bởi 3 người soi độc lập (da mặt 3,0/3,5 · trang phục 4,0/4 · dựng 2,15/2,5, không lỗi CHẶN). Lookbook thu đông, 3 bộ của 3 shop thời trang, KOL AI của bản mẫu. Bản trong gói là bản nhẹ 720×1280; bản thật ra 1080×1920. Mặt KOL và sản phẩm trong video mẫu chỉ để XEM cách làm, không dùng cho video của anh/chị (gói tạo KOL riêng ở bước 2).
Video đầu tiên của anh/chị: mở `video-mau.mp4` và video mới cạnh nhau, so từng dòng dưới đây; kém mặt nào thì sửa mặt đó trước khi giao. Từ video thứ 2: video anh/chị đã duyệt thành mẫu riêng (`mau-vang/`).

## Số đo bản mẫu
| Mặt | Bản mẫu | Cách đo |
|---|---|---|
| Khổ | dọc 9:16, 1080×1920, 24 hình/giây (như clip Muse; xuất 30 thì khựng đều) | `ffprobe` |
| Độ dài | 19,08 giây, 3 bộ, 14 cảnh, không lời, chỉ nhạc | `ffprobe` |
| Độ to | −14,3 LUFS, đỉnh thật −1,5 dB, LRA 2,1; nhạc tắt dần 1,3 giây cuối | `ebur128` |
| Nhịp | ~122 nhịp/phút; cảnh dài 2, 3 hoặc 5 phách (0,98 / 1,47 / 2,45 giây), cắt rơi đúng phách | `do_phach.py` + kế hoạch |
| Mỗi bộ | 5–6,9 giây; một clip "máy tiến" cho mọi cảnh có mặt + một clip cận chân | kế hoạch |
| Ảnh góc | ma-nơ-canh mặc đúng bộ, tách nền, góc dưới phải, cao 38% khung, đổi đúng khung chuyển bộ | `assets/assets/mau/to-khung-mau.jpg` |
| Hậu kỳ | rung tay nhẹ 1,2%, hạt 5, làm nét cas 0,6, crf 17, màu bt709 | `quay_dien_thoai.py` |
| Chữ shop | để trống (chưa có tên shop) | — |

## Từng cảnh (xem `assets/assets/mau/to-khung-mau.jpg`, mỗi ô cách nhau 1,6 giây; giây là ước theo kế hoạch, lệch ≤ 0,1 giây)
| Cảnh | Giây | Bộ | Cỡ khung | Hình |
|---|---|---|---|---|
| 1 | 0–1,5 | 1 | toàn thân | áo khoác nhung gân nâu cổ lông cừu kem kéo khóa, quần short dạ xám, tất đen, tất len xám, giày lười đen, mũ dạ đen; phông xám lạnh |
| 2 | 1,5–2,9 | 1 | cận chân | gấu quần → giày, đứng yên đổi trọng tâm nhẹ |
| 3 | 2,9–3,9 | 1 | trung (đầu → ngực) | từ clip máy tiến, cười mỉm |
| 4 | 3,9–4,9 | 1 | cận mặt + cổ áo | khúc giữa hai cái chớp |
| 5 | 4,9–5,9 | 1 | cận vừa | lùi cỡ ra để đổi cỡ rõ với cảnh 4 |
| 6 | 5,9–8,3 | 2 | cận chân | áo dạ nâu sô-cô-la, bốt buộc dây; phông kem |
| 7 | 8,3–9,8 | 2 | trung | áo dạ 2 hàng cúc đai cổ, mũ dạ nâu |
| 8 | 9,8–10,8 | 2 | cận mặt | |
| 9 | 10,8–12,3 | 2 | cận vừa | |
| 10 | 12,3–14,7 | 3 | toàn thân | áo len cộc tay cổ bẻ kem, chân váy xếp ly kẻ be, bốt trắng cao, mũ nồi be; phông be |
| 11 | 14,7–16,2 | 3 | cận chân | gấu váy → bốt |
| 12 | 16,2–17,2 | 3 | trung | |
| 13 | 17,2–18,1 | 3 | cận mặt | |
| 14 | 18,1–19,1 | 3 | cận vừa | nhạc tắt dần, hết |

## Cái làm nên điểm cao
- Một clip máy tiến mỗi bộ → cùng một gương mặt, một bộ phụ kiện trong cả bộ; trang phục 4/4 không lỗi.
- Mỗi cảnh nằm gọn giữa hai cái chớp, dài đúng bội số phách → không mở/kết cảnh lúc nhắm mắt, cắt trúng nhịp.
- Thứ tự toàn → chân → trung → cận → cận vừa: hai cảnh liền nhau luôn khác cỡ rõ (tăng ≥ 1,5 lần).
- Ảnh ma-nơ-canh góc "bằng chứng hàng thật", mỗi bộ một phông trơn hợp màu áo.
- Hậu kỳ hạt mỏng + làm nét: có cảm giác máy thật mà vẫn HD.

## Còn kém (bản của anh/chị nên hơn)
- Mặt 3 bộ hơi khác nhau giữa các bộ → gói đã thêm bước ảnh bộ sau tạo từ ảnh bộ 1 + mặt neo, và tờ so mặt các bộ trong `tu_soat.py`.
- Nhiều cảnh chỉ 1 giây (hơi vội) → gói chuyển sang mỗi bộ 3 cảnh × 4 phách (toàn → chân → máy tiến), xem `ke-hoach-mau.json`.
- Ảnh góc đè nhẹ cổ áo ở cảnh cận → gói thu nhỏ ảnh góc theo cỡ cảnh (0,38 / 0,27 / 0,24) và đưa lên góc trên ở cảnh máy tiến.
- Mẫu còn dùng túi, mũ: làm được nhưng tốn nhiều vòng sửa (túi lơ lửng, phụ kiện đổi). Gói mặc định bỏ túi, vòng, mũ để video đầu đạt ngay.
- Nhạc mẫu là nhạc chỉ được dùng trên một nền tảng; video của anh/chị dùng nhạc có giấy phép (bước 3).
