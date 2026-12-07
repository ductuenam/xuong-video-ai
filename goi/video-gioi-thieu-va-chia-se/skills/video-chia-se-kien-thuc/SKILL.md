---
name: video-chia-se-kien-thuc
description: "Làm video dọc chia sẻ kiến thức hoặc hướng dẫn từng bước KHÔNG cần quay người - từ chủ đề, tài liệu hoặc file giọng thu sẵn, thành giọng nói khớp chữ động, sơ đồ, con số và cửa sổ tư liệu; kiểm nguồn trước khi viết. Có hai lần duyệt (lời, ảnh mẫu). Dùng khi người dùng nói \"Làm video chia sẻ kiến thức về…\", \"Biến tài liệu này thành video hướng dẫn\", \"Làm video từ giọng thu này, có sơ đồ minh họa\". Không dùng cho file quay có người nói (dùng edit-video-loi-that hoặc video-ngan-nguoi-noi), video giới thiệu BNI hay video review công cụ theo phong cách kênh (dùng video-ngan-nguoi-noi), cắt livestream hay biến thể quảng cáo (dùng ab-edit). Câu nói hợp cả hai skill thì hỏi đúng một câu rồi làm."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Video chia sẻ kiến thức

> **Tham chiếu phong cách & concept (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0002.md`):** Mở tờ lưới ảnh mẫu đi kèm để học tinh thần bố cục, độ thoáng chữ, ánh sáng và nhịp dựng; **linh hoạt điều chỉnh theo nội dung và tư liệu thật của người dùng, không rập khuôn máy móc 100%**.

**Đầu vào:** một chủ đề, một tài liệu hoặc một file giọng thu. **Đầu ra:** video dọc 9:16 trong `thanh-pham/`. Quy trình và phong cách đúc kết từ **video mẫu VM0002** (131 giây, 21 cảnh, đã được duyệt).

## Nói chuyện với người dùng

- Tiếng Việt ngắn, dễ hiểu. Không nhắc tên phần mềm, tên tệp kỹ thuật hay câu lệnh.
- Chỉ dừng chờ duyệt ở **hai chỗ: lời đọc** và **ảnh mẫu**. Ngoài ra chỉ hỏi khi thiếu nguồn, thiếu quyền dùng tư liệu, hoặc việc phát sinh chi phí.
- Không tự thêm thứ người dùng không yêu cầu.

## Cách làm

Đường dẫn xưởng và Python nằm trong `.claude/xuong-video.json` hoặc `.agents/xuong-video.json` của bộ não (mục `xuong`, `python`); **không viết cứng `08_`**. Chạy các lệnh bằng đúng Python đó. `<SKILL>` là thư mục chứa tệp này, `<BỘ DỰNG>` là skill anh em `bo-dung-do-hoa` (`<SKILL>/../bo-dung-do-hoa`).

1. **Lấy thông tin và kiểm nguồn:** đọc `references/hoi-thong-tin.md` và `references/kiem-nguon.md` (Tầng 2 kho chuẩn tra cả `<XUONG>/tai-nguyen/anh/CHI_MUC.md` cho ảnh dọc 9:16 WebP đa ngành và `<XUONG>/tai-nguyen/canh/CHI_MUC.md` cho video cảnh dọc 9:16).
2. **Soạn lời** theo `references/quy-trinh.md` mục 1, mỗi ý một đoạn. Có giọng thu sẵn thì nghe ra chữ trước: `<SKILL>/scripts/chuan_bi_giong.py nghe "<file>"`. Chỉ sửa chính tả, không đổi lời.
3. **Duyệt lần 1, lời đọc:** gửi lời kèm nguồn của các con số, thông tin quan trọng.
4. **Làm giọng và khớp giờ:** `<SKILL>/scripts/chuan_bi_giong.py lam --ten "<tên video>" --loi "<tệp lời đã duyệt>"`
   - Có giọng thật: thêm `--thu-am "<file>"`. Giọng thật giữ nguyên nhịp.
   - Không có giọng thật: dùng giọng đọc miễn phí `--giong nu` hoặc `--giong nam`. **Nói trước với người dùng:** lời đọc được gửi qua mạng tới dịch vụ giọng của Microsoft. Lời có thông tin riêng tư thì đề nghị họ tự thu giọng.
5. **Soạn bảng cảnh và tiếng:** đọc `<BỘ DỰNG>/references/phong-cach.md`, `<BỘ DỰNG>/references/bang-canh.md` và `references/quy-trinh.md` mục 2–4. Bắt đầu từ mẫu trong `assets/mau/huong-dan-tung-buoc/` (mẫu riêng của người dùng ở `<XUONG>/mau-cua-toi/` được ưu tiên).
6. **Duyệt lần 2, ảnh mẫu:** `<BỘ DỰNG>/scripts/lam_video.py "<dự án>" anh-mau`. Tự xem **từng ảnh** theo `references/cham-diem.md`, sửa lỗi thấy được, rồi gửi ảnh cho người dùng.
7. **Xuất video:** `<BỘ DỰNG>/scripts/lam_video.py "<dự án>" video`. Máy ít bộ nhớ thì thêm `--it-bo-nho`. Tự chấm lại, rồi đưa file trong `thanh-pham/`.

Sửa nhỏ thì làm đúng bước cần làm (bảng ở cuối `references/quy-trinh.md`), **chỉ kiểm chỗ vừa đổi, có file là gửi ngay**.

## Luật cứng

- Không bịa kiến thức, con số, câu trích, kết quả khách hàng. Không có nguồn thì bỏ, hoặc nói rõ đó là ý kiến riêng.
- Viết lời bằng cách nói của người dùng. **Không chép hay dịch nguyên kịch bản, hình, video của người khác để đăng.** Chỉ dùng tư liệu người dùng có quyền dùng, ghi nguồn khi cần.
- Hình phải giúp hiểu câu đang nói: các bước dùng sơ đồ, hai cách làm dùng so sánh, con số có nguồn mới dùng số lớn, lời khẳng định quan trọng nên có bằng chứng.
- Không đụng `cua-toi/`, mẫu cũ trong `mau-cua-toi/` và dòng `chu=hoc-vien`.
- AI không nghe được tiếng thì nói rõ là mới chỉ đo bằng máy, và nhờ người dùng nghe thử.

Gặp lỗi thì xem `references/loi-da-gap.md`. Tự sửa tối đa 3 vòng; còn lỗi thì báo rõ còn gì và để người dùng chọn.
