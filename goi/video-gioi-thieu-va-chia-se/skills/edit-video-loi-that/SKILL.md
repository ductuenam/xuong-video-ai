---
name: edit-video-loi-that
description: "Edit video người dùng TỰ QUAY theo cách giữ nguyên lời thật và nhịp nói thật - chọn lần nói tốt, bỏ chỗ vấp, thêm phụ đề, chữ nhấn, ảnh thật và nhạc nhẹ, giữ nguyên hình nền gốc. Có hai lần duyệt (lời, ảnh mẫu). Dùng khi người dùng nói \"Edit video giới thiệu bản thân tôi tự quay\", \"Giữ lời thật của tôi, thêm chữ nhấn và ảnh\", \"Edit tự nhiên theo mạch tôi nói\". Không dùng cho câu ngắn \"Edit video <tên file> cho tôi\" hoặc \"Dựng video giới thiệu bản thân theo cấu trúc BNI\" (dùng video-ngan-nguoi-noi), cắt livestream hay biến thể quảng cáo (dùng ab-edit), video không có người quay (dùng video-chia-se-kien-thuc). Câu nói hợp cả hai skill thì hỏi đúng một câu rồi làm."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Edit video giữ lời thật

> **Tham chiếu phong cách & concept (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0001.md`):** Mở tờ lưới ảnh mẫu đi kèm để học tinh thần bố cục, độ thoáng chữ, ánh sáng và nhịp dựng; **linh hoạt điều chỉnh theo nội dung và tư liệu thật của người dùng, không rập khuôn máy móc 100%**.

**Đầu vào:** một file tự quay; có thể kèm ảnh thật. **Đầu ra:** video dọc 9:16 trong `thanh-pham/`. Quy trình và phong cách đúc kết từ **video mẫu VM0001** (35 giây, đã được duyệt).

## Nói chuyện với người dùng

- Tiếng Việt ngắn, dễ hiểu. Không nhắc tên phần mềm, tên tệp kỹ thuật hay câu lệnh. Nói "em đang nghe lời anh/chị nói", "em gửi ảnh mẫu".
- Chỉ dừng chờ duyệt ở **hai chỗ: lời nói** và **ảnh mẫu**. Ngoài ra chỉ hỏi khi thiếu file, thiếu quyền dùng ảnh, hoặc việc phát sinh chi phí.
- Không tự thêm thứ người dùng không yêu cầu.

## Cách làm

Đường dẫn xưởng và Python nằm trong `.claude/xuong-video.json` hoặc `.agents/xuong-video.json` của bộ não (mục `xuong`, `python`); **không viết cứng `08_`**. Chạy các lệnh bằng đúng Python đó. `<SKILL>` là thư mục chứa tệp này, `<BỘ DỰNG>` là skill anh em `bo-dung-do-hoa` (`<SKILL>/../bo-dung-do-hoa`).

1. **Lấy thông tin:** đọc `references/hoi-thong-tin.md` (Tầng 2 kho chuẩn tra cả `<XUONG>/tai-nguyen/anh/CHI_MUC.md` cho ảnh dọc 9:16 WebP đa ngành và `<XUONG>/tai-nguyen/canh/CHI_MUC.md` cho cảnh video dọc 9:16).
2. **Nghe lời:** `<SKILL>/scripts/cat_loi.py nghe "<file>" --ten "<tên video>"`
3. **Duyệt lần 1, lời nói:** chọn đoạn theo `references/quy-trinh.md` mục 1–2. Được đồng ý rồi mới chạy `<SKILL>/scripts/cat_loi.py cat "<dự án>"`.
4. **Soạn bảng cảnh và tiếng:** đọc `<BỘ DỰNG>/references/phong-cach.md`, `<BỘ DỰNG>/references/bang-canh.md` và `references/quy-trinh.md` mục 4–6. Bắt đầu từ mẫu trong `assets/mau/gioi-thieu-ban-than/` (mẫu riêng của người dùng ở `<XUONG>/mau-cua-toi/` được ưu tiên).
5. **Duyệt lần 2, ảnh mẫu:** `<BỘ DỰNG>/scripts/lam_video.py "<dự án>" anh-mau`. Tự xem **từng ảnh** theo `references/cham-diem.md`, sửa lỗi thấy được, rồi gửi ảnh cho người dùng.
6. **Xuất video:** `<BỘ DỰNG>/scripts/lam_video.py "<dự án>" video`. Máy ít bộ nhớ thì thêm `--it-bo-nho`. Tự chấm lại, rồi đưa file trong `thanh-pham/`.

Sửa nhỏ thì làm đúng bước cần làm (bảng ở cuối `references/quy-trinh.md`), **chỉ kiểm chỗ vừa đổi, có file là gửi ngay**.

## Luật cứng

- Không thêm, không đổi ý, không viết lại lời đã nói. Chỉ bỏ bớt và sửa chính tả phụ đề. Không ghép các khúc làm đổi nghĩa câu nói.
- Không bịa tên, chức danh, con số, thành tích. Thiếu ý thì gợi ý người dùng quay thêm một câu.
- **Giữ nguyên hình nền gốc:** không làm mờ, không phủ hạt, không hạ sáng, không làm nhạt. Mặc định không chỉnh màu. Chỉ chỉnh nhẹ khi hình bị ám màu rõ, và phải cho người dùng xem ảnh trước/sau cùng ảnh mẫu.
- Chữ không che mặt. Ảnh phải khớp câu đang nói. Ảnh có người khác hoặc logo thì hỏi đã được phép dùng chưa.
- Không sửa, không xóa file quay gốc. Không đụng `cua-toi/`, mẫu cũ trong `mau-cua-toi/` và dòng `chu=hoc-vien`.
- AI không nghe được tiếng thì nói rõ là mới chỉ đo bằng máy, và nhờ người dùng nghe thử.

Gặp lỗi thì xem `references/loi-da-gap.md`. Tự sửa tối đa 3 vòng; còn lỗi thì báo rõ còn gì và để người dùng chọn.
