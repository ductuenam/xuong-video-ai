# Công thức MÓC + CHẠM cho lời video review

Máy chấm: `python -X utf8 "<goi>/scripts/cham_kich_ban.py" review-du-lich/<ten-video>` (chạy từ thư mục làm việc; `<goi>` = `~/.claude/skills/kol-review-nghi-duong`) — phải ≥ 8/10 và không câu CHẶN thì `viet_lenh.py` mới sinh lệnh Muse. Sửa lời sau khi chấm là phải chấm lại (máy so mã băm lời). Mỗi lần chấm lưu thêm `phieu/cham-kich-ban-lanN.json` (không ghi đè lần trước). Máy là SÀN: qua máy vẫn phải qua agent `nd-soi-loi-giong`.

## Thang 10 điểm
| Phần | Điểm | Đạt khi |
|---|---|---|
| MÓC 3 giây | 3 | Câu đầu ≤ 14 chữ (nói xong trong 3 giây), có ít nhất một kiểu móc (mục 1), có thứ cụ thể: con số, tên chỗ, cái thấy/nghe được |
| CHẠM | 2,5 | Nói trúng nỗi đau (sợ đông, nóng, tốn, mệt, ảnh một đằng thật một nẻo…) hoặc ước muốn (cả nhà, ngủ ngon, yên tĩnh…); có câu đồng cảm/hỏi người xem; gọi người xem ≥ 2 lần |
| CỤ THỂ | 2 | Có con số, giờ giấc, tên riêng, chi tiết giác quan (gió, lạnh, mùi, tiếng…); không tính từ chung ("tuyệt vời", "lung linh", "thơ mộng") |
| KHẨU NGỮ | 1,5 | Mỗi cảnh có chữ đệm (nhé, đấy, ạ, luôn…); câu trung bình ≤ 18 chữ; không câu dài quá 28 chữ |
| KÊU GỌI | 1 | Cảnh cuối có MỘT hành động rõ (lưu lại, rủ, nhắn, bình luận, đặt) — tối đa HAI khi khách muốn (vd lưu + bình luận; máy trừ điểm khi > 2) + lý do ("để…", "kẻo…") + gọi người xem. Điểm công cộng (`review-dia-diem`): lưu / rủ / bình luận, không mời đặt chỗ |

## CHẶN thẳng (dù tổng điểm cao)
- Mở đầu bằng chào hỏi / giới thiệu bản thân / "hôm nay…" / "video này…".
- Câu đầu không có kiểu móc nào.
- Câu sáo: "chào mừng các bạn", "hãy cùng khám phá", "không thể bỏ lỡ", "thiên đường", "đẹp như tranh", "không khí trong lành", "điểm đến lý tưởng", "nhanh tay", "săn ngay"… (danh sách đủ trong `scripts/cham_kich_ban.py`).
- Câu cụt kiểu AI: "Đẹp lắm.", "Mát cực luôn." — nói đủ chủ ngữ ("Cái hiên này nó mát lắm anh chị ạ").
- KOL giọng Bắc mà lời có chữ miền Nam (kẹt xe, xài, bự…) → Muse dễ đọc lệch giọng.
- `nguon.md` dặn không nói giá / con số mà lời vẫn nói; khu dựng bằng bối cảnh minh họa mà lời mời đặt phòng.

## 1. Mười hai kiểu móc (chọn một, đặt ngay chữ đầu)
| Kiểu | Ví dụ |
|---|---|
| Phủ định niềm tin | "Lên đây mà chỉ chụp ở cây cầu nổi tiếng thì phí lắm." |
| Câu hỏi xoáy | "Có ai từng đặt phòng mà đến nơi khác hẳn ảnh chưa?" |
| Con số | "Hai mươi phút cáp treo mà như đi qua ba mùa." |
| Chỉ mặt người xem | "Nhà nào có con nhỏ mà sợ chỗ đông thì xem chỗ này." |
| Bí mật / ít ai biết | "Góc này ít ai biết, sáng sớm gần như không có người." |
| Hậu quả / sợ mất | "Đi muộn một tiếng là mất cả buổi xếp hàng đấy." |
| Tương phản | "Tưởng homestay rẻ thì xấu, hóa ra phòng y như ảnh." |
| Kể chuyện | "Lần đầu em lên đây, sương phủ kín cả con dốc." |
| Cảnh gợi cảm giác | "Mở cửa ra là thấy mây ngang tầm mắt luôn." |
| Câu hỏi người mua tự hỏi | "Đi Đà Lạt có nên ở nhà gỗ trên đồi không?" |
| Dịp / mùa | "Nghỉ lễ năm nay mà chưa biết đi đâu thì nghe em." |
| Giá + trọn gói | "Chưa tới một bữa lẩu mà được cả đêm nhìn đồi thông." (chỉ khi giá có nguồn) |

## 2. Mạch lời (khuôn 5 phần, xem `khuon-loi.md`)
Móc câu → chứng minh (mỗi cảnh một chỗ thật, chi tiết thấy được) → nỗi đau (viết thành câu hỏi vui, để Muse không diễn mặt mếu) → giải pháp → kêu gọi. Mỗi ý sự thật (con số, giờ, giá, tên công trình) phải có dòng trong `nguon.md` — máy tự soi A9 chặn ý thiếu nguồn.

## 3. Ví dụ đạt
`references/vi-du/loi-review-khach.json` (khu nghỉ của khách, 9,4/10) và `references/vi-du/loi-chao-dich-vu.json` (chào dịch vụ, 8,7/10). Tự thử máy: `python -X utf8 "<goi>/scripts/cham_kich_ban.py" --tu-thu`.
