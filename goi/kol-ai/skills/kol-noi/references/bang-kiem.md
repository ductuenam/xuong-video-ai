# Bảng kiểm + thang chấm video KOL nói

## 5 ĐIỀU SỐNG CÒN (chép vào `du-an/PHIEU.md` trước khi tạo bất cứ gì)
1. **Một người:** mỗi clip CHỈ 1 ảnh = khung đầu của cảnh, khung đầu tạo từ ảnh mặt chính; tờ so mặt (`kiem_loi.py mat`) mọi ô cùng một người, không gầy đi, son và tóc không đổi.
2. **Lời đúng và tự nhiên:** lời theo `khuon-loi.md`, không phiên âm trong lệnh; `kiem_loi.py loi` và `kiem_loi.py clip` ĐẠT (khớp ≥ 90%, không lặp chữ, đủ chữ cuối, nói xong trước 8,5 s).
3. **Một giọng, đúng vùng miền:** mọi cảnh tạo trong MỘT đoạn chat Muse đã ra đúng giọng khách chọn; nghe tai từng clip, ghi PHIEU-NGHE.md.
4. **Nhịp gọn, không cười cuối:** ~5 chữ/giây; sau chữ cuối môi khép, không cười; không đứng im > 0,4 s cuối cảnh; video 50–60 giây.
5. **Sai đâu sửa đó:** giữ nguyên bản khách đã xem; chỉ thay clip cảnh lỗi rồi dựng lại; không làm lại cả video khi khách chỉ chê một chỗ.

## A. Trước khi gửi Muse
- [ ] 10–12 cảnh, mỗi cảnh ≤ 24 chữ, tổng ≈ 45–55 giây nói (`kiem_loi.py loi`).
- [ ] Mạch: chào + câu hỏi → bí quyết → 3 ý → khi sai thì sao → kêu gọi bình luận + hẹn video sau.
- [ ] Không số điện thoại, Zalo, link, hứa hẹn quá đà trong lời.
- [ ] `luc`, `den_luc`, `an_phu_de_toi` của thẻ là cụm có thật trong lời.
- [ ] Khung đầu: mỗi cảnh một góc nhà khác, cùng bộ đồ, đúng mặt (soi cạnh ảnh chính ở cỡ thật), màn hình laptop/điện thoại tắt hoặc chéo (không chữ giả).
- [ ] Lệnh qua `kiem_loi.py lenh` (1 ảnh/clip, khóa son, không phiên âm, không cười cuối, câu giọng).

## B. Clip về, trước khi dựng
- [ ] `kiem_loi.py clip <dự án> --thu-muc clip-ve` → CHON-CLIP.md; chọn bản ĐẠT máy, nghe tai đúng vùng miền, mắt không nhắm, mặt đúng.
- [ ] Chép bản chọn thành `canh/<ten>-noi.mp4` rồi `kiem_loi.py clip <dự án>` (canh/) phải ĐẠT.
- [ ] Muse nói thừa → `tu_giay` / `bo` / `toi_giay`.

## C. Thành phẩm
- [ ] `dung_va_soat.py` ĐẠT: 1080×1920, 50–60 s, −14,8 LUFS (−15,6 đến −13,5), không dòng ⚠ thẻ lấn phụ đề.
- [ ] Tờ so mặt: mọi ô cùng một người.
- [ ] Điểm nối ⚠ trong `render/noi/SOAT-NOI.md`: mở tờ 6 khung, giật rõ thì thay clip.
- [ ] Soi khung lúc ĐỦ thẻ của cảnh nhiều thẻ, lúc 3 ô liệt kê hiện đủ: không thẻ chạm cằm, không lấn phụ đề.
- [ ] Phụ đề khớp tiếng, không tắt sớm; từ khóa vàng đúng.
- [ ] Nghe trọn 1 lượt + điền `render/PHIEU-NGHE.md`.
- [ ] Nhãn "<tên KOL> · nhân vật AI" hiện suốt video.
- [ ] Đặt cạnh MẪU CHUẨN (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0006.md` + `references/mau-chuan.md`; từ video thứ 2: video khách đã duyệt trong `mau-vang/`), xem liền 2 video: không kém mặt nào.

## Thang chấm 10 điểm (sàn giao: 8,5 và không lỗi CHẶN)
| Mặt | Điểm | Đạt khi |
|---|---|---|
| Mặt KOL đồng nhất, xinh, da thật | 2,5 | mọi cảnh cùng một người, không gầy/già/nhựa |
| Lời tự nhiên, đúng từng chữ | 2 | không câu cụt AI, không lặp/thiếu chữ |
| Giọng: một giọng, đúng vùng miền, nhanh nhẹn | 1,5 | không clip lệch vùng, ~5 chữ/giây |
| Nhịp dựng, điểm nối | 1,5 | không giật, không đứng im/cười cuối cảnh |
| Thẻ chữ + phụ đề | 1,5 | bật đúng chữ, xếp chồng dưới cằm, phụ đề khớp |
| Âm thanh | 1 | −14,8 LUFS, nhạc nhỏ dưới giọng, không tiếng click |

Lỗi CHẶN (dù tổng điểm cao): mặt khác người ở một cảnh; clip sai vùng miền; nói sai/thiếu chữ; thẻ đè miệng; thiếu nhãn nhân vật AI; video > 62 s.
