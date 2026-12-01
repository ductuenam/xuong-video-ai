# Bảng kiểm + thang chấm 10 — video KOL bán quần áo

## A. Trước khi gửi Muse
- [ ] `nguon.md` có mục "Được nói" (từng ý kèm nguồn) và "Không nói".
- [ ] Ảnh gốc đã so cạnh ảnh trải phẳng của nhà bán (cổ, nẹp, khóa, cúc, túi, bo tay, màu) — khớp.
- [ ] Mặt trong ảnh gốc đúng KOL (`kol/anh-mat/chinh.png`): không gầy đi, không đổi mắt mũi môi, son đúng.
- [ ] Lời 3 cảnh, mỗi cảnh 35–44 chữ, đúng `khuon-loi.md`, đã đọc `so-loi.md`.
- [ ] Lệnh có đủ câu: tên tệp, máy đứng yên, giọng, nét mặt, "nói hết lời trước giây 8,5", mắt, tay, giữ nguyên bộ đồ.

## B. Clip vừa tải (trước khi dựng)
- [ ] `so_loi.py` cả 3 cảnh nói: không THIẾU vế, không THỪA câu không nguồn.
- [ ] `soi_mat.py`: ghi các đoạn nhắm mắt ≥ 3 ô liền; lỗi trong 3 giây đầu cảnh 1 không che được → tạo lại.
- [ ] `tach_khung_soat.py` 4 khung/giây: cúc, vạt, tay (5 ngón), áo không đổi, nền không đổi.

## C. Thành phẩm
- [ ] 1080×1920, 24 khung/giây, 26–31 giây, −14 LUFS (±1), đỉnh ≤ −1 dBFS.
- [ ] Mọi chỗ nối giữa 2 cảnh nói được che bằng cảnh cận đúng lời; nửa người → toàn thân bằng lùi máy.
- [ ] So lời thành phẩm với lời đã cắt (`loi-tp.txt`): không thừa chữ ở chỗ cắt.
- [ ] Đặt cạnh `assets/mau/to-khung-mau.jpg` + `mau/TO-SO-MAU.md`: nhịp, số cảnh cận, chỗ cận đúng lời, năng lượng giọng.

## Thang 10 (sàn giao: 8,5 và không lỗi CHẶN)
| Mục | Điểm | Agent chấm |
|---|---|---|
| Mặt KOL đồng nhất, xinh, da thật, mắt mở, không nhíu mày | 2,5 | `kol-ban-quan-ao-soi-mat` |
| Trang phục đúng sản phẩm, giữ nguyên qua mọi cảnh, tay chân đúng | 2,5 | `kol-ban-quan-ao-soi-trang-phuc` |
| Lời có nguồn, đủ mạch 3 cảnh, giọng livestream tự nhiên, không nuốt/lặp chữ | 2,5 | `kol-ban-quan-ao-soi-loi` |
| Dựng: cận đúng lời, nối kín, lùi máy êm, nhịp nghỉ, âm lượng, ngang video mẫu | 2,5 | `kol-ban-quan-ao-giam-sat` |

## Lỗi CHẶN (có một là không giao)
Mặt khác người ở một cảnh; sai sản phẩm (màu, kiểu, chi tiết chính); áo đổi giữa các cảnh; tay xuyên vải / ngón thừa rõ; câu nói không có nguồn hoặc sai sự thật; mất chữ ở chỗ cắt; cắt thẳng 2 cảnh nói lộ đổi mặt; thiếu nhãn AI khi đăng.
