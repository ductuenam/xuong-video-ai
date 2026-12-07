# CHỈ MỤC XƯỞNG VIDEO (L1 — AI đọc tệp này đầu tiên khi làm video)

> Sinh từ `xuong.json`. Mục 1–4 do bộ cài ghi, cập nhật sẽ thay. Mục 5 là của Anh/Chị, không bao giờ bị ghi đè.
> Quy chuẩn đầy đủ: `docs/QUY_CHUAN_MO_RONG.md` trong kho Xưởng Video AI.

## 1. Làm được gì (đã cài đủ, nói là làm)

> **Quy tắc trải nghiệm học viên (AI bắt buộc tuân thủ):** Luôn trả lời bằng tiếng Việt ngắn gọn, dễ hiểu cho người không rành kỹ thuật — **không dùng thuật ngữ lập trình** (như Python, FFmpeg, Remotion, GitHub, R2, JSON, SHA256) khi nói chuyện với học viên trừ khi họ chủ động hỏi. Nếu học viên hỏi *"Xưởng này làm được gì?"*, trình bày ngắn gọn bằng 7 câu nói mẫu dưới đây:
> 1. **"Dựng video giới thiệu bản thân BNI cho tôi"** *(lấy thông tin từ Bộ Não, làm bài 30s hoặc 60s)*
> 2. **"Edit video `<tên file>` cho tôi"** *(cắt gọn khoảng lặng, chèn cảnh minh họa, nhạc nền, phụ đề)*
> 3. **"Lưu kiểu video này của tôi"** *(ghi nhớ phong cách riêng để lần sau dùng lại)*
> 4. **"Đồng bộ tài nguyên video"** *(tải thêm skill, cảnh, nhạc, tiếng mới nhất — không mất đồ riêng)*
> 5. **"Dọn rác tạm video"** hoặc **"Dọn dự án video cũ"** *(giải phóng dung lượng ổ đĩa an toàn, giữ nguyên thành phẩm)*
> 6. **"Edit video giới thiệu bản thân tôi tự quay"** *(giữ nguyên lời thật, thêm chữ nhấn, ảnh thật, nhạc nhẹ)*
> 7. **"Làm video chia sẻ kiến thức về `<chủ đề>`"** *(không cần quay người, có giọng đọc và sơ đồ minh họa)*
> 8. **"Xem kho ngành"** hoặc **"Tải gói ngành `<tên ngành>`"** *(xem và tải thêm ảnh/video chuyên sâu từ 15 ngành nghề chỉ vài chục MB)*

| Nhóm | Làm được | Câu lệnh mẫu | Cần chuẩn bị thêm |
|---|---|---|---|
| Video người nói | Edit video quay thô; video giới thiệu bản thân BNI; video không quay (đồ họa + giọng AI) | "Edit video <tên file> cho tôi" · "Dựng video giới thiệu bản thân cho tôi theo cấu trúc BNI" | Không |
| Cắt ghép, quảng cáo | Cắt livestream thành clip ngắn; biến thể quảng cáo đổi hook; dựng quảng cáo duyệt từng bước; đồ họa HyperFrames; ảnh bìa | "Cắt livestream <tên file> thành các clip ngắn" · "Làm ảnh bìa cho video vừa dựng" | Ảnh bìa vẽ AI: khóa Google Vertex |
| KOL AI, thời trang & du lịch | KOL AI nói đa ngành (`kol-noi`), phối đồ theo phách nhạc (`kol-phoi-do`), bán quần áo (`kol-ban-quan-ao`), lookbook (`kol-lookbook`), mặc thử (`kol-mac-thu-mot-khung`), review khu nghỉ dưỡng & địa danh du lịch (`kol-review-nghi-duong`); video cây cảnh (`video-cay-canh`) | "Làm video phối đồ cho shop, chủ đề đi làm mùa đông" · "Làm video KOL AI nói về <chủ đề>" · "Làm video KOL bán mẫu áo này <link Shopee>" · "Làm video KOL review khu nghỉ / điểm du lịch <tên nơi>" | Tài khoản Muse + Claude in Chrome |
| Giữ lời thật, chia sẻ kiến thức | Video tự quay giữ nguyên lời thật (`edit-video-loi-that`); video kiến thức từ chủ đề, tài liệu, giọng thu (`video-chia-se-kien-thuc`). Câu ngắn "Edit video <tên file> cho tôi" và video BNI vẫn thuộc nhóm Video người nói | "Edit video giới thiệu bản thân tôi tự quay" · "Giữ lời thật của tôi, thêm chữ nhấn và ảnh" · "Làm video chia sẻ kiến thức về <chủ đề>" · "Biến tài liệu này thành video hướng dẫn" | Không |
| Doanh nghiệp & bài khóa học (16:9) | Phim ngang 16:9 giới thiệu trường học, doanh nghiệp, phòng khám 2–4 phút (`video-gioi-thieu-doanh-nghiep`); bài giảng khóa học tự thao tác & quay màn hình trình duyệt 16:9 (`video-quay-khoa-hoc`) | "Làm video giới thiệu doanh nghiệp / trường học của tôi từ tư liệu thật này" · "Quay video bài học khóa học hướng dẫn thao tác về <chủ đề>" | Phim DN: Muse + Chrome · Bài khóa học: Windows 10/11 + Chrome |

**Trước khi làm:** việc nào có ghi "Cần chuẩn bị thêm" thì kiểm lại thật theo `CHUAN_BI_THEM.md`. Đủ thì làm luôn. Thiếu thì báo người dùng thiếu gì, cách chuẩn bị, và đề xuất cách làm được ngay.

## 2. Lấy lời và dữ liệu ở đâu
Đọc `BAN_DO_BO_NAO.md`: hỗ trợ cả **Bộ Não Đơn Giản** (ngăn `01_`–`06_`) lẫn **Trạm ZAIOS** (kết hợp 2 lớp **Bộ Não Founder + Bộ Não Thương Hiệu**, chỉ tra qua chỉ mục để tiết kiệm token). Khi cần ảnh/video minh họa, luôn ưu tiên **ảnh thật trong Bộ Não → kho ảnh minh họa dọc (`tai-nguyen/anh/CHI_MUC.md`) & hoạt cảnh (`tai-nguyen/canh/CHI_MUC.md`) của Xưởng → AI vẽ ảnh minh họa khái niệm (nếu công cụ hỗ trợ) → chữ nhấn & sơ đồ**. Không bịa; thiếu thì hỏi.

> **Quy tắc AI tự động gợi ý gói tài nguyên theo ngành (người dùng không cần nhớ lệnh):**
> Mặc định máy cài sẵn **Kho Chung** (245 ảnh + 113 video đời sống dùng được cho hầu hết mọi nghề). Khi người dùng nhờ làm video mà ngành nghề/chủ đề của họ khớp với 1 trong 15 gói ngành trong `xuong.json › goi_nganh_co_san` (`an-uong`, `ban-le`, `bat-dong-san`, `cay-canh`, `cong-nghe-ai`, `dao-tao`, `khach-san`, `lam-dep`, `nong-nghiep`, `san-xuat`, `suc-khoe`, `tai-chinh`, `van-phong`, `van-tai`, `y-te`) nhưng **chưa có trong `xuong.json › goi_da_tai`**, AI chủ động gợi ý ngắn gọn 1 câu:
> *"Xưởng có sẵn gói ảnh & video riêng cho ngành `<Tên ngành>` (khoảng `<MB>` MB) rất hợp với video này mà máy anh/chị chưa tải — anh/chị muốn tải thêm về dùng luôn (chỉ mất ít giây) hay làm ngay bằng kho chung đang có?"*
> - Người dùng chọn **Tải luôn / OK** → gọi ngay luồng `XUONG_THEM_NGANH=<ma>` trong skill `cap-nhat-xuong`, tải xong dùng tiếp ngay trong cuộc trò chuyện mà không cần mở lại ứng dụng.
> - Người dùng chọn **Làm ngay** → dựng luôn bằng kho chung, không hỏi lặp lại gây phiền.

## 3. Tài nguyên (L2: mở `CHI_MUC.md` của đúng loại, không mở lần lượt tệp)
| Loại | Chỉ mục | Ghi chú |
|---|---|---|
| Cảnh trám | `tai-nguyen/canh/CHI_MUC.md` | Xem ảnh `tai-nguyen/canh/xem-truoc/<mã>.jpg` khi cần nhìn |
| Ảnh minh họa đa ngành | `tai-nguyen/anh/CHI_MUC.md` | Ảnh dọc 9:16 sắc nét; lọc theo Ngành, Nhóm, Khung; xem `tai-nguyen/anh/xem-truoc/<mã>.jpg` |
| Nhạc nền | `tai-nguyen/nhac/CHI_MUC.md` | Không phát lại nguyên tệp nhạc |
| Tiếng hiệu ứng | `tai-nguyen/am/CHI_MUC.md` | |

## 4. Để kết quả ở đâu
- Mỗi video một thư mục `du-an/<YYYY-MM-DD>_<ten-video>/`.
- Thành phẩm chép ra `thanh-pham/<YYYY-MM-DD>_<ten-video>.mp4`.
- Không đọc lướt thư mục phần mềm của xưởng (ghi ở `.claude/xuong-video.json` và `.agents/xuong-video.json`, mục `may`).
- Cấu hình riêng của từng skill lưu trong `cau-hinh/<ten-skill>.json` (và `cau-hinh/brands/`), không sửa trong thư mục skill gốc.

**Đồng bộ / cập nhật xưởng** (giữ nguyên mọi thứ của Anh/Chị): nhắn **"đồng bộ tài nguyên video"**, **"cập nhật xưởng"** hoặc gõ `/cap-nhat-xuong`. AI (Claude hoặc Antigravity) tự kiểm bản mới, báo "có gì mới" và hỏi OK rồi tải phần bổ sung. Lệnh cài / cập nhật (chạy ở thư mục đang mở: gốc Trạm ZAIOS hoặc Bộ Não AI; máy đã cài xưởng ở bộ não cũ thì cùng lệnh này chép đồ sang, hỏi trước khi tắt xưởng cũ):
- Windows: `powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai.ps1 | iex"`
- Mac: `curl -fsSL https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai.sh | bash`

**Dọn bộ nhớ tạm & dự án cũ** (giải phóng ổ đĩa an toàn):
- Rác tạm kỹ thuật trong `%TEMP%\video-ngan\` được hệ thống **tự động xóa sau mỗi lần dựng video** (và tự quét rác sót quá 6 giờ). Nếu học viên nhắn **"dọn rác tạm video"**, AI kiểm tra `%TEMP%\video-ngan\`, xóa phần sót lại (nếu có) và báo giải phóng được bao nhiêu MB.
- Nếu học viên nhắn **"dọn dự án video cũ"** (hoặc *"ổ đầy"*): AI **tuyệt đối không tự xóa**; chỉ liệt kê dung lượng & ngày tạo các thư mục trong `du-an/` (ưu tiên cũ hơn 30 ngày), khẳng định **giữ nguyên 100% video thành phẩm trong `thanh-pham/`**, hỏi học viên **OK** rồi mới chuyển đúng các thư mục đã chọn vào **Thùng rác** (để khôi phục được nếu cần).

## 5. Của tôi
| Thứ | Ở đâu | Có gì |
|---|---|---|
| Kiểu video của tôi | `mau-cua-toi/<ten-kieu>/MAU.md` | (chưa có) — nói "Lưu kiểu video này của tôi" |
| Rút kinh nghiệm chung | `mau-cua-toi/_chung/RUT_KINH_NGHIEM.md` | |
| Tài nguyên của tôi | `tai-nguyen/<loai>/cua-toi/` | (chưa có) — nói "Thêm bài nhạc / tiếng này vào kho": Claude đo, đặt tên, gắn nhãn đúng chuẩn kho, hỏi nguồn rồi mới thêm |
