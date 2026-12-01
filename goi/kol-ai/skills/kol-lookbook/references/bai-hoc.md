# Bài học — video lookbook KOL AI

Đọc ở Bước 0 mỗi video. Mỗi dòng là lỗi đã mất điểm thật; chi tiết hơn ở `references/so-loi.md`. Lỗi mới → thêm một dòng.

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Mỗi cảnh một gương mặt trong cùng bộ | Mỗi cảnh từ một ảnh/clip riêng, AI vẽ lại mặt | Một clip máy tiến mỗi bộ, mọi cảnh có mặt cắt từ clip đó |
| Mặt các bộ lệch nhau (tròn bầu, cằm V, già) | Tả hình mặt bằng chữ; mỗi bộ tạo độc lập | Bộ 2+ tạo từ ảnh bộ 1 + mặt neo; tờ `so_mat_anh.py` trước Muse |
| Mặt trôi về cuối clip máy tiến | Muse trôi mặt theo thời gian | Tờ so mặt các bộ của `tu_soat.py`; lệch → tạo lại clip, lấy cả cảnh toàn từ clip mới |
| Mặt bè, da bóng khi máy sát mặt | Máy tiến quá gần | Lệnh "tới ngang ngực, không sát hơn"; bỏ khúc cuối |
| Mở/kết cảnh lúc nhắm mắt | Muse chớp ~mỗi giây, luôn chớp ở 0,3–0,6 giây đầu | Bảng chớp trước khi cắt; không chớp nào bắt đầu trong 0,3 s đầu / 0,2 s cuối cảnh |
| Trang điểm, khuyên tai đổi sau cái chớp | Muse vẽ lại mặt sau mỗi lần nhắm | Trang điểm cố định trong mọi lệnh; soi khung quanh cái chớp |
| Da sáp, mịn như lọc | Clip 720p, hạt quá mỏng | Lệnh "da khô lì, lỗ chân lông"; hậu kỳ hạt 5 |
| Hình nhòe "không HD" | Hạt dày + nén thấp | `quay_dien_thoai.py`: cas 0,6, hạt 5, crf 17, trần 24 Mbps |
| Túi lơ lửng, vòng tay mọc thêm | Phụ kiện nhỏ là chỗ AI sai nhiều nhất | Bỏ túi, vòng, mũ; "both wrists bare" |
| Khóa kim loại thành logo hãng | Túi chần xích, vải kẻ kiểu hãng | Chỉ phụ kiện trơn; "plain unbranded, no logo" |
| Giày, chất vải, màu đổi giữa cảnh | Lệnh tả chung chung | Màu CHỮ HOA + chất liệu + "hai chiếc giống hệt" |
| Áo mở khuy ở cảnh này, cài ở cảnh kia | Mỗi ảnh cỡ khung tạo riêng | Chốt 1 ảnh toàn thân; chân + ma-nơ-canh sửa từ ảnh đó |
| Cảnh chân lộ cả người, bước ra mép | Lệnh "bước về phía máy" | Lệnh cận chân chuẩn "máy đứng yên tuyệt đối"; lấy đầu clip |
| Máy lùi làm đổi túi, giày | Muse vẽ lại phần mới lộ | Không dùng máy lùi |
| Cắt lệch nửa phách | Cảnh 1,5 / 4,5 phách đẩy lệch mọi cú sau | Mỗi cảnh nguyên phách; `tu_soat.py` bắt |
| Lưới phách sai, trượt hàng loạt | Đo nhịp thô, bài nhịp nghịch | `do_phach.py` mỗi khi đổi nhạc; `"phach"` + `"khop_nhip": false` |
| Cảnh < 1,5 giây bị chấm vội | Cận 2 phách ở nhịp nhanh | 3 cảnh × 4 phách mỗi bộ |
| Hình dài hơn nhạc | Thêm phách không bớt chỗ khác | `tu_soat.py` kiểm tổng hình ≤ nhạc |
| Ảnh góc đè áo, che giày | Một cỡ, một chỗ cho mọi cảnh | 0,38 / 0,27 / 0,24; cảnh tiến góc trên |
| Muse lỗi khi gửi nhiều clip một tin | Giới hạn của Muse | Một clip mỗi tin, chờ xong mới gửi tiếp |
| Lượt tải thứ hai bị chặn ngầm | Mỗi thẻ trình duyệt tải được một tệp | Gom một gói `goi-muse-*.bin`, tách bằng `tach_goi_muse.py` |
| Chỉ soi từng cảnh riêng, bỏ sót lệch mặt | Lệch chỉ lộ khi đặt cạnh nhau | Luôn đặt mặt các bộ và video mẫu cạnh thành phẩm trước khi giao |
