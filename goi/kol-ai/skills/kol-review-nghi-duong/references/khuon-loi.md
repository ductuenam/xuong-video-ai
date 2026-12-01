# Khuôn lời video KOL review du lịch, nghỉ dưỡng

Rút từ video mẫu `assets/mau/to-khung-mau.jpg` (`references/doi-chieu-VM0011.md`) và ví dụ phụ `vi-du-phu-chao-dich-vu.md` (mục 4–5). Viết vào `loi.json` của thư mục video (mẫu: `vi-du/loi-review-khach.json`, `vi-du/loi-chao-dich-vu.json`). Máy chấm và máy soát đọc `"loai"` trong `loi.json`.

## Ba loại video, cùng một khung hình

| | `"loai": "review-dia-diem"` — điểm du lịch / địa danh công cộng (khách chỉ có tên nơi, hoặc ảnh tự chụp) | `"loai": "review-khach"` — khu nghỉ / homestay / quán của khách (MẶC ĐỊNH khi có ảnh của chủ khu) | `"loai": "chao-dich-vu"` — chào dịch vụ làm video |
|---|---|---|---|
| Người xem | Người thích đi chơi, đang tìm chỗ đi cuối tuần | Khách đang tìm chỗ đi chơi, chỗ nghỉ | Chủ khu nghỉ khác, người làm du lịch |
| Gọi | "cả nhà ơi", "ai ra … mà…", "mọi người ơi" | "cả nhà ơi", "ai đang tìm chỗ đi biển…" | "anh chị làm du lịch ơi" |
| Móc câu | Phủ định niềm tin / bí mật / con số về chính địa danh ("ra Hồ X chỉ ngồi cà phê thì phí") | Điều đáng thèm: view, một chi tiết lạ, một cảm giác của khu | Điều bất ngờ: KOL chưa từng đến mà vẫn quay được |
| Chứng minh | 3–5 chỗ nổi tiếng có thật, mỗi chỗ một chi tiết kiểm được (năm xây, độ dài, món ăn) — có dòng trong `nguon.md` | Khoe 2–3 chi tiết THẤY TRÊN ẢNH (đèn, hiên, giường, view) | Chỉ cần vài tấm ảnh, AI nhận ra khu, tự viết lời |
| Nỗi đau | Sợ đông, chen chúc, nắng nóng, đi lòng vòng mất thời gian | Sợ phòng không giống ảnh, sợ chỗ đông, ồn | Thuê người nổi tiếng tốn, chờ lịch; không có thời gian tự quay |
| Giải pháp | Giờ đẹp, đường đi, mẹo (đi sớm, chỗ ngắm hoàng hôn) — không giá/giờ mở cửa khi nguồn không chắc | Khu này: phòng thật như ảnh, tiện ích có thật | Gửi ảnh → AI + người mẫu ảo làm video |
| Kêu gọi | Lưu video lại / rủ bạn / bình luận góc thích — KHÔNG mời đặt chỗ, KHÔNG "nhắn khu" | Nhắn khu hỏi phòng trống, giá (thông tin do chủ khu cấp) | Bình luận / nhắn để nhận cách làm |
| Ô ảnh góc | "Bối cảnh minh họa" (khi dùng L0/ảnh mốc AI) hoặc "Ảnh thật tại …" | "Ảnh thật tại khu" / "Ảnh chủ khu gửi" | "Ảnh chủ khu gửi" |

Kêu gọi: MỘT hành động là tốt nhất; tối đa HAI khi khách muốn (vd "lưu lại" + "bình luận"). Máy chấm trừ điểm khi > 2.

## Năm phần (7–8 cảnh)

| Phần | Cảnh | Chữ | Mục đích |
|---|---|---|---|
| Móc câu | c1 | 18–28 | Gọi đúng người + điều bất ngờ/đáng thèm; câu đầu ≤ 14 chữ (nói xong trong 3 giây) |
| Chứng minh | c2–c4 | 24–30 mỗi cảnh | Đi qua 2–3 chỗ, mỗi câu gắn với vật đang thấy |
| Nỗi đau | c5 | 20–30 | Đồng cảm, câu hỏi tu từ "…đúng không nào?" |
| Giải pháp + lợi ích | c6, c7 | 24–30 | Điểm khách muốn nhấn — chỉ điều có thật |
| Kêu gọi | c8 | 18–26 | Một (tối đa hai) hành động rõ, quay lại chỗ mở đầu |

## SỐ LIỆU CHUẨN (một chỗ duy nhất — mọi tệp khác trỏ về bảng này)

| Mặt | Số | Máy / người kiểm |
|---|---|---|
| Chữ mỗi cảnh | ≤ 40 chữ (Muse phải nói xong trước giây 8,5 của clip 10 giây) | `soat_loi.py` chặn |
| Số cảnh | ≥ 7 (thường 8) | `soat_loi.py` chặn |
| Chữ cả bài | 170–235 chữ | `soat_loi.py` chặn |
| Tốc độ thành phẩm | 4,3 chữ/giây ở `toc_do` 1,15 (đo thật: 194 chữ → 46,5 giây) | `soat_loi.py` ước = tổng chữ ÷ 4,3 |
| Thời lượng | 45–55 giây (ước, hoặc đo thật khi đã có thành phẩm) → thực tế khoảng 194–235 chữ (vd 200 chữ ≈ 46,5 giây, 235 chữ ≈ 54,7 giây) | `soat_loi.py` chặn |
| Từ khóa vàng | mỗi cụm `tu_khoa` có LIỀN trong lời cảnh đó (so không dấu) | `soat_loi.py` chặn |
| Tốc độ đặt trong lệnh Muse | khoảng 4,8 chữ/giây, câu kể chậm hơn câu liệt kê | `viet_lenh.py` tự ghi |
| Tốc độ nghe thành phẩm | 4,2–4,9 chữ/giây, có lên xuống (không đều như máy) | agent soi lời lúc 2, `so_loi.py` |
| Độ to | −14 ±1 LUFS, đỉnh ≤ −1,0 dBTP | `tu_soat_review.py` A10 chặn |
| Nhạc dưới giọng | ≥ 10 dB ở khe chỉ có nhạc tệ nhất (≥ 0,25 giây) | `tu_soat_review.py` A10 cảnh báo |
| Phụ đề khớp tiếng | ≥ 90 % | `tu_soat_review.py` A2 chặn |
| Điểm người chấm | A, B, C mỗi phần ≥ 9,0, không lỗi CHẶN | `bang-kiem.md` |
| Đuôi sau chữ cuối | ≥ 0,3 giây | `tu_soat_review.py` C10 |

## Luật nói tự nhiên (nói như người thật, không như AI)

- Câu đủ chủ ngữ, có đại từ và từ nối: "Cái hiên gỗ này nó nhìn thẳng ra biển luôn, chiều ngồi đây mát lắm cả nhà ạ".
- CẤM câu cụt kiểu AI: "yên lắm", "đã nhá", liệt kê tính từ trơ trọi.
- Câu ngắn, chen dấu phẩy để Muse ngắt hơi; câu dài nhất ≤ 28 chữ.
- Mỗi cảnh ít nhất một chữ đệm cuối câu. Một chữ đệm không lặp quá 3 lần cả bài.
  - Giọng Bắc: "nhá", "nhé", "đấy", "thôi", "luôn", "cơ chứ", "nữa", "ạ".
  - Giọng Nam: "nha", "nè", "đó", "luôn á", "hen", "ha", "ạ".
- Xưng "em" (hoặc "mình"), gọi đúng người xem. Từ tiếng Anh (AI, view, check-in) để nguyên chữ, KHÔNG phiên âm trong lời hay lệnh (Muse đọc luôn phần phiên âm).
- Mỗi câu gắn với vật đang thấy trong bối cảnh của cảnh đó (nói đèn thì đứng cạnh đèn).
- Viết số, đơn vị bằng chữ theo cách đọc ("năm trăm nghìn"). Không chữ viết tắt in hoa (trừ "AI").
- Không văn viết: "tọa lạc", "sở hữu", "mang đến trải nghiệm", "đẳng cấp", "hoàn hảo".
- Tránh cụm Muse hay đọc sai: "mát rượi" → "mát lạnh", "mấy cái hang" → "cả mấy hang". Tên riêng lạ: nghe lại bằng tai.
- Tốc độ nhanh nhẹn như video review thật (lệnh Muse ~4,8 chữ/giây; khi dựng `toc_do` ≈ 1,15), không đều đều như kể chuyện.

## Luật sự thật (CHẶN nếu vi phạm)

- Mọi ý về khu (view, phòng, đèn, giá, tiện ích, khoảng cách) phải THẤY TRÊN ẢNH khách gửi hoặc có trong `nguon.md` do khách xác nhận. Không bịa hồ bơi, bãi biển riêng, bữa sáng… nếu khách không có.
- Khách chỉ gửi tên địa điểm (chưa có ảnh, `review-dia-diem`): chỉ nói những điều có thật, kiểm được (ghi nguồn vào `nguon.md`). ĐƯỢC nêu tên địa danh CÔNG CỘNG (hồ, chùa, phủ, phố, chợ) khi có nguồn (và ảnh mốc nếu là công trình); KHÔNG nêu tên một cơ sở kinh doanh cụ thể (khu nghỉ, quán, homestay), không nêu giá, giờ mở cửa khi chưa có xác nhận, không mời đặt chỗ.
- Người mẫu ảo không kể đã ở, đã ngủ, đã ăn thật.
- Không hứa kết quả: "chắc chắn", "cam kết", "kín phòng", "rẻ nhất", "duy nhất", "100%", "miễn phí" (trừ khi có thật và có giấy).
- Có tự nhận "người mẫu ảo" trong lời hoặc nhãn "Người mẫu ảo do AI tạo ra" trên hình; luôn có nhãn "Video do AI tạo ra" và "Cảnh minh họa AI".

## Thẻ nhấn ý (`the`, `the2` mỗi cảnh)

- Chữ hoa ngắn 2–6 chữ, nhắc đúng cụm vừa nói. `khi_noi` = cụm 2–4 chữ trong lời để script tự đặt giờ.
- Màu: `do` cho nỗi đau, bất ngờ; `vang` cho lợi ích, con số; `xanh` cho "AI làm gì", "người mẫu ảo".
- Khoảng 1 thẻ mỗi cảnh, tổng 8–11 thẻ.

## Thẻ kết (`the_ket` trong loi.json)
- `dong1`: chữ HOA ngắn (tên khu / tên địa danh hoặc lời mời), `dong2`: hành động — `review-khach`: "Nhắn trang để hỏi phòng trống"; `review-dia-diem`: "Lưu lại cho cuối tuần này nhé". Không ghi số điện thoại, đường link vào hình nếu nền tảng cấm.
