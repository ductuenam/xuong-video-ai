---
status: current
version: 1.0.0
updated: 2026-12-01
owner: Founder Đức Tuệ Nam
---

# BỘ QUY TẮC KIỂM ĐỊNH CHẤT LƯỢNG TÀI NGUYÊN (ZERO-TOLERANCE QA GATE)

> **Bắt buộc cho mọi AI trước khi nhập bất kỳ Ảnh hoặc Video nào vào kho chuẩn `ban-chuan/tai-nguyen/`!**
> **Nguyên tắc tối cao:** Chúng ta hoàn toàn có thể vẽ hoặc tạo lại ảnh/video mới rất nhanh. Do đó **TUYỆT ĐỐI KHÔNG TẬN DỤNG TÀI NGUYÊN LỖI** — cứ **nghi ngờ hoặc lỗi nhẹ là LOẠI NGAY** và ghi mã vào danh sách vẽ lại (`_kho-nang/bao-cao/v<N>/danh_sach_anh_video_loai.md`).

---

## 8 Tiêu chuẩn kiểm định cứng (Bắt buộc soi bằng mắt 100% ảnh/video trước khi nhập kho)

| # | Tiêu chuẩn | Cách kiểm tra bắt buộc | Dấu hiệu LOẠI NGAY (Zero Tolerance) |
|---|---|---|---|
| **1** | **Giải phẫu cơ thể người** *(Lỗi nặng nhất)* | Đếm đủ chi & ngón của MỌI người trong khung hình (kể cả em bé, người ở nền). | Thiếu chân/tay (ví dụ em bé bế giơ lên mất chân), thừa ngón tay (>5 ngón), bàn tay lơ lửng không gắn cánh tay, 3 bàn tay khó hiểu quanh 1 vật, mắt lé/méo, răng/mồm biến dạng. |
| **2** | **Vật lý & Đạo cụ** | Kiểm tra trọng lực, điểm tựa, chiều hoạt động của đồ vật. | Cầm mũi khoan không có máy khoan; ấm rót ngược quai/vòi; nước/sữa/đồng xu lơ lửng giữa không trung; người ngồi không có ghế; bàn/cột/khung cửa gãy khúc vô lý; cánh cửa đứng trơ trọi ngoài sân mở ra phòng kín. |
| **3** | **Chữ rác & Logo bản quyền** | Soi biển hiệu, nhãn chai, bao bì, áo, màn hình điện thoại/laptop. | Có chữ AI méo mó ("chữ ngoài hành tinh"), số vô nghĩa, logo thương hiệu thật, watermark hoặc tên công cụ tạo ảnh/video. |
| **4** | **Bố cục 9:16 & Vùng đặt chữ** | Kiểm tỉ lệ dọc, bố cục tổng thể và khoảng trống đầu/chân. | Ảnh bị chia đôi khung giả (split-screen / đường cắt ngang vô lý), ảnh chụp quá sát mép không còn chỗ đặt chữ nhấn (20% trên) và phụ đề (25% dưới), ảnh lệch tỉ lệ bị kéo giãn. |
| **5** | **Chính sách nền tảng & Thuần phong mỹ tục** | Đánh giá rủi ro bị Facebook/TikTok/YouTube bóp tương tác. | Hở lưng trần / da thịt nhạy cảm (ví dụ ảnh spa lưng trần), hình ảnh phản cảm, bạo lực hoặc y tế gây sợ hãi. |
| **6** | **Tính chân thực Việt Nam** | Soi ánh sáng, làn da, trang phục, không gian. | Da quá bóng "nhựa" kiểu CGI/3D giả khi là ảnh chụp, bối cảnh phương Tây/Trung Quốc lộ liễu không khớp đời sống Việt Nam, khuôn mặt giống người nổi tiếng. |
| **7** | **Ổn định khung hình (Riêng cho Video)** | Xem ít nhất 3 mốc (đầu–giữa–cuối) và kiểm track âm thanh. | Tay/mặt bị chảy/biến dạng khi chuyển động, vật thể đột ngột xuất hiện/biến mất, giật khung mạnh, còn khung đen đầu/cuối, hoặc **chưa tắt tiếng (`-an`)**. |
| **8** | **Chuẩn kỹ thuật & Định dạng** | Kiểm bằng script trước khi đóng gói. | • **Ảnh:** Dọc `1080×1920`, định dạng **WebP q=90**, kèm `xem-truoc/<MA>.jpg` 360px.<br>• **Video:** Dọc `720×1280`, `24fps`, H.264 `yuv420p`, **tắt tiếng**, kèm `xem-truoc/<MA>.jpg` 360px.<br>• **Tên tệp:** `<MA>_<slug-khong-dau>.<ext>` (≤ 32 ký tự, không dấu, không tên công cụ). |

---

## Quy trình soát 2 vòng bắt buộc trước khi đóng gói phát hành
1. **Vòng 1 — Soi lưới 100%:** Ghép ảnh (hoặc khung giữa video) thành bảng lưới có gắn mã, mở đọc bằng mắt từng ô một theo đủ 8 tiêu chuẩn trên.
2. **Vòng 2 — Lập danh sách loại & Đối chiếu:**
   - Mọi mục vi phạm bất kỳ tiêu chuẩn nào từ 1→7 đều **loại thẳng khỏi `ban-chuan/` và `chi-muc.csv`** (không xóa tệp gốc trong `nguon-moi/`, chỉ không nhập kho).
   - Ghi rõ `Mã | Lý do loại` vào `_kho-nang/bao-cao/v<N>/danh_sach_anh_video_loai.md` để Founder vẽ/tạo lại ở đợt sau.
   - Chạy `python -I -X utf8 cong-cu/bao_cao_kho.py` để cập nhật `docs/BANG_QUAN_TRI_KHO.md` báo cáo tổng quan cho Founder.
