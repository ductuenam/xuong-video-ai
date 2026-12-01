# Lấy thông tin trước khi edit

Tìm trong bộ não trước, theo `<XUONG>/BAN_DO_BO_NAO.md` (hỗ trợ cả **Bộ Não Đơn Giản** lẫn **Trạm ZAIOS 2 lớp: Bộ Não Founder + Bộ Não Thương Hiệu** — trên ZAIOS chỉ tra bằng chỉ mục/tìm kiếm theo 3–5 từ khóa, không quét mù). **Chỉ hỏi phần còn thiếu, gom vào một lượt, tối đa 5 câu.**

| Cần biết | Tìm ở vai trò | Nếu thiếu |
|---|---|---|
| File quay | Người dùng đưa, hoặc `media` | Hỏi |
| Tên, chức danh, tên thương hiệu viết đúng | `ho-so` (Founder), `cong-ty` (Thương hiệu) | Hỏi; dùng để sửa chính tả phụ đề |
| Con số, thành tích được nhắc trong lời | `ho-so`, `san-pham` | Hỏi người dùng xác nhận; số chưa chắc thì không đưa lên chữ nhấn |
| Ảnh/video minh họa hợp với lời | **Thác chọn nguyên liệu 4 tầng** bên dưới | Đi lần lượt Tầng 1 → 2 → 3 → 4 |
| Quyền dùng ảnh có người khác | Người dùng | Phải hỏi. Chưa rõ thì không dùng |
| Nơi đăng, người xem | `khach-hang` | Mặc định là video dọc cho mạng xã hội |

## Thác chọn nguyên liệu minh họa 4 tầng (tự động, linh hoạt)

1. **Tầng 1 — Ưu tiên đồ thật của người dùng:** Tìm trong `media` ghi ở `BAN_DO_BO_NAO.md` (Bộ Não Đơn Giản: `06_KHO_MEDIA_VA_TAI_LIEU_GOC/`; Trạm ZAIOS: kết hợp cả kho ảnh Founder `home/assets/`, `exports/kho_anh/` lẫn kho Thương hiệu `data/omnihub/media_vault/<brand_id>/`, ưu tiên đọc tệp chỉ mục `CHI_MUC_MEDIA.md` nếu có) + `<XUONG>/anh-video-cua-toi/` + `<XUONG>/tai-nguyen/canh/cua-toi/`.
2. **Tầng 2 — Kho chuẩn của Xưởng (ảnh dọc 9:16 đa ngành + hoạt cảnh 9:16) & Tự động gợi ý gói ngành:**
   - Trước tiên kiểm tra `<XUONG>/xuong.json` (mục `goi_nganh_co_san` và `goi_da_tai`): nếu ngành nghề trong video khớp với 1 trong 15 gói ngành có sẵn mà máy người dùng **chưa tải** (`nganh/<ma>` chưa có trong `goi_da_tai`), hãy gợi ý ngắn gọn ngay trong lượt hỏi đầu (hoặc trước khi chọn tư liệu): *"Xưởng có sẵn gói ảnh & video riêng cho ngành `<Tên ngành>` (khoảng `<MB>` MB) rất hợp với bài này mà máy anh/chị chưa tải — anh/chị muốn tải thêm về dùng luôn (chỉ mất ít giây) hay làm ngay bằng kho chung đang có?"*. Nếu người dùng đồng ý thì gọi `cap-nhat-xuong` tải `XUONG_THEM_NGANH=<ma>` rồi làm tiếp ngay trong phiên (không cần mở lại ứng dụng); nếu chọn làm ngay thì dùng luôn kho chung.
   - Tra `<XUONG>/tai-nguyen/anh/CHI_MUC.md` (ảnh minh họa dọc 9:16 sắc nét, xem `tai-nguyen/anh/xem-truoc/<mã>.jpg`; lưu ý ảnh `ai_tao=co` chỉ dùng minh họa ý/không khí, không giả làm khách hay chủ kênh thật) và `<XUONG>/tai-nguyen/canh/CHI_MUC.md` (video cảnh dọc 9:16, xem `tai-nguyen/canh/xem-truoc/<mã>.jpg`) để chọn tư liệu khớp nghĩa, đúng ngành (không chèn cảnh lạc đề).
3. **Tầng 3 — AI tự vẽ ảnh minh họa dọc 9:16** *(khi công cụ đang dùng hỗ trợ, ví dụ Antigravity hoặc máy có khóa tạo ảnh)*: Chỉ vẽ cho **ý tưởng, khái niệm, thao tác minh họa** — **tuyệt đối không vẽ giả mặt người dùng, sản phẩm thật hay giấy chứng nhận/thành tích thật**. Luôn đưa vào bảng **Duyệt lần 2** để người dùng duyệt.
4. **Tầng 4 — Tối giản tinh tế:** Nếu vẫn chưa có ảnh phù hợp (hoặc công cụ không hỗ trợ vẽ ảnh) → giữ hình người nói + phóng nhẹ góc máy + dùng **chữ nhấn, sơ đồ (`so-do`), số đếm (`so-dem`)** ngay phía trên đầu.

Không ghi thông tin mới vào bộ não khi chưa được đồng ý. Làm xong mới hỏi có muốn lưu không.

## Nếu chưa quay

Gợi ý nói tự nhiên theo mẫu trong `assets/mau/gioi-thieu-ban-than/MAU.md`. Không cần học thuộc lời. Dặn người dùng:

- Giữ điện thoại dọc, ngang tầm mắt; có ánh sáng trước mặt; phòng yên tĩnh.
- Chừa khoảng trống trên đầu để đặt chữ nhấn.
- Nói vấp thì dừng một nhịp rồi nói lại cả câu. Khi edit sẽ bỏ lần vấp.
