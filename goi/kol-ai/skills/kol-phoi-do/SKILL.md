---
name: kol-phoi-do
description: "Làm \"video ảnh phối đồ\" dọc 9:16 dài 15–30 giây từ QUẦN ÁO THẬT của shop: một người mẫu AI (KOL) mặc lần lượt 5–12 bộ, mỗi bộ một khung ghép đôi toàn thân + nửa người kèm nhãn \"set N\", đổi khung khớp khít phách nhạc (không tốn lượt tạo video trên Muse), chuyển cảnh vệt sáng và làm ảnh bìa riêng lưới 2×2. KÍCH HOẠT KHI: Người dùng muốn làm video ảnh phối đồ nhiều set theo phách nhạc, video \"mặc gì đi làm / đi chơi / đi Tết\", slide ảnh thời trang theo nhịp nhạc từ ảnh sản phẩm hoặc link Shopee/TikTok Shop. KHÔNG KÍCH HOẠT KHI: Làm lookbook từ các clip KOL bước đi chuyển động trên Muse (dùng kol-lookbook), KOL mặc 1 món đứng nói (dùng kol-mac-thu-mot-khung) hoặc giọng livestream chèn cận (dùng kol-ban-quan-ao)."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Video ảnh phối đồ từ quần áo thật (kol-phoi-do)

> **Tham chiếu phong cách & concept (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0009.md`):** Mở tờ lưới ảnh mẫu đi kèm để học tinh thần bố cục, độ thoáng chữ, ánh sáng và nhịp dựng; **linh hoạt điều chỉnh theo nội dung và tư liệu thật của người dùng, không rập khuôn máy móc 100%**.

Đầu vào: ảnh quần áo của shop (hoặc link sản phẩm) + một câu chủ đề. Đầu ra: thư mục dự án `<Xưởng>/du-an/<YYYY-MM-DD>_<ten-du-an>/` (chép bản chốt sang `<Xưởng>/thanh-pham/`) (trong tài liệu này gọi tắt là `du-an/`) gồm video 1080×1920, ảnh bìa, tờ soi ảnh, bảng nguồn từng bộ.
Thời gian mục tiêu: ≤ 30 phút cho 6 bộ (phần lớn là chờ Muse tạo ảnh).

Mọi lời nói với khách: tiếng Việt, ngắn, rõ, không thuật ngữ. Chỉ hỏi ở 4 cửa: (1) KOL, (2) quần áo, (3) duyệt mặt KOL mới, (4) duyệt tờ ảnh trước khi dựng.

## Bước 0 — mở lại chuẩn (bắt buộc, mỗi video)
Đọc `references/bai-hoc.md`, `references/bang-kiem.md` và `references/so-loi.md`; đọc kỹ `references/doi-chieu-VM0009.md` (bảng số đo chuẩn 10/10 & phân tích từng cảnh) để biết đích phải tới; nếu khách đã duyệt video trước thì mẫu là video đó trong `mau-vang/`. Chép 5 điều sống còn dưới đây vào `du-an/PHIEU.md` trước khi tạo ảnh:
1. **Đúng đồ thật:** món chính của mỗi bộ phải giống ảnh khách gửi (màu, kiểu, chi tiết) và NHÌN THẤY RÕ (không bị áo khoác, túi hay tay che). Không bịa món khách không có. Món phối thêm (giày, túi, áo lót trong) phải trơn, không logo, ghi "phối thêm" trong bảng nguồn.
2. **Một người mẫu:** cùng mặt, cùng tóc, cùng bối cảnh ở mọi ảnh.
3. **Khung đủ người:** ảnh toàn thân thấy trọn đầu tới giày, có khoảng trống trên đầu; người + túi nằm trong 50% giữa bề ngang (vì video chỉ lấy nửa giữa ảnh).
4. **Ảnh sạch:** không chữ, không logo, tay đủ 5 ngón, túi không lơ lửng, quai không đứt.
5. **Đúng phách:** `do_cat.py` ĐẠT (mọi chỗ đổi ảnh lệch ≤ 33 ms, trung vị ≤ 20 ms).

## Nhân viên soi (agents) — gọi ở bước nào
Gói có 5 agent trong `assets/subagents/`. Lần đầu mỗi máy: chép `assets/subagents/*.md` vào `~/.claude/agents/` rồi mở lại Claude để nạp. Gọi bằng công cụ Agent với `subagent_type` = tên agent; agent chưa nạp thì gọi `general-purpose` và dặn: "Đọc và làm đúng vai trong `~/.claude/agents/<tên>.md` (chưa có thì `assets/subagents/<tên>.md`)". Luôn đưa đường dẫn thư mục dự án. Agent soi chỉ soi và chấm, không sửa ảnh/video.
| Bước | Agent | Việc |
|---|---|---|
| 4 (sau khi có `NGUON.md`) | `phoi-do-thiet-ke` | Bộ phối quanh món của khách, lý do 60-30-10, tư thế từng bộ, lệnh ảnh C/D |
| 2 (KOL mới) và 4 (ảnh mốc) | `phoi-do-soi-mat` | Soi mặt KOL / ảnh mốc trước khi tạo ảnh các bộ |
| 5 (mỗi lô ảnh vừa về) | `phoi-do-giam-sat` | Cổng phiếu, đo máy, soi nhanh, ghi lỗi mới vào sổ |
| 6 (soi ảnh, chạy song song) | `phoi-do-soi-trang-phuc` + `phoi-do-soi-mat` | Đúng đồ, túi, tay, chữ, khung (5 điểm) + mặt đồng nhất (2 điểm) |
| 8 (sau mỗi bản dựng) | `phoi-do-giam-sat` | Đo phách, âm, so mẫu, ghi sổ |
| 10 (trước khi giao) | `phoi-do-cham-dung` | Dựng, âm, bìa đặt cạnh video mẫu (3 điểm); cộng với phiếu bước 6 thành điểm 10 |

## Bước 1 — Kiểm máy (lần đầu mỗi máy)
`python scripts/kiem_may.py` → báo thiếu gì (Python, ffmpeg, numpy, Pillow). Tiện ích Claude in Chrome: gọi công cụ liệt kê trình duyệt đã kết nối; mở `muse.ai` thấy ô "Nhắn tin" là đã đăng nhập. Thiếu thì đọc lại hướng dẫn nó in ra cho khách, không tự cài thứ cần quyền quản trị.

## Bước 2 — Hỏi KOL (cửa 1)
Hỏi đúng một câu: "Anh/chị đã có người mẫu AI (KOL) riêng chưa? Có thì gửi 1–3 ảnh mặt rõ; chưa có thì em tạo một KOL mới cho shop."
- **Có KOL:** lưu ảnh vào `kol/anh-mat/`. Ghi `kol/KOL.md` (tên KOL, mô tả mặt bằng lời, ảnh nào là ảnh chính).
- **Chưa có:** làm theo `references/lenh-anh.md` mục A trên Muse: 3 phương án mặt (cùng một lệnh, 3 người khác nhau, chân dung nửa người + toàn thân). Ghép tờ (`scripts/to_anh.py`), gửi khách chọn 1 (cửa 3). Chưa có câu khách duyệt thì KHÔNG làm tiếp. Lưu ảnh duyệt vào `kol/anh-mat/` và mô tả mặt vào `kol/KOL.md`.
- KOL là người AI: khi đăng phải bật nhãn "nội dung AI" của nền tảng. Không dùng mặt người thật (người nổi tiếng, người quen) khi chưa có đồng ý bằng văn bản.

## Bước 3 — Nhận quần áo (cửa 2)
Hỏi: "Anh/chị gửi quần áo theo cách nào tiện: (1) ảnh hoặc thư mục ảnh, link thư mục Drive; (2) link sản phẩm Shopee / TikTok Shop. Video đẹp nhất với 5–6 món."
- Cách 1: chép ảnh vào `du-an/quan-ao/`. Link Drive: mở bằng trình duyệt, tải từng ảnh (không cần đăng nhập nếu link công khai).
- Cách 2: mở từng link bằng Claude in Chrome, CHỈ ĐỌC: lấy tên sản phẩm, màu/kiểu khách chọn, 1–3 ảnh rõ món đồ nhất (ảnh trải phẳng hoặc ảnh người mẫu mặc). Không đăng nhập, không bấm mua, không thêm giỏ.
- Ghi `du-an/NGUON.md`: mỗi bộ một dòng — số set, món chính, nguồn (tên tệp hoặc link), màu, món phối thêm.
- Món nào ảnh mờ, không rõ kiểu, không rõ độ dài → hỏi khách ảnh khác hoặc số đo, không đoán. Khách không trả lời được thì ghi giả định vào `NGUON.md` và báo khách lúc duyệt tờ ảnh.
- Tên tệp và màu trong ảnh mâu thuẫn (vd tên "vay-nau" mà ảnh váy đen): hỏi khách, không tự chọn.
- Ảnh shop là lưới nhiều ô / nhiều màu: hỏi khách bán màu nào, rồi cắt riêng ô rõ nhất bằng `cat_dau.py --hop` (cắt luôn logo, chữ góc ảnh).

## Bước 4 — Chủ đề, bối cảnh, ảnh mốc
- Từ câu ý tưởng của khách chọn MỘT bối cảnh cố định (không chữ, không biển hiệu), hợp mùa và kiểu đồ. Ví dụ ở `references/chu-de/`.
- Tạo **ảnh mốc**: KOL đứng toàn thân chính diện giữa bối cảnh, mặc đồ trung tính (`references/lenh-anh.md` mục B). Ảnh mốc là "khuôn" cho mọi ảnh sau: soi kỹ mặt và khung trước khi đi tiếp.

## Bước 5 — Tạo ảnh từng bộ trên Muse
Cách điều khiển Muse và tải ảnh đủ nét: `references/muse.md`. Ảnh sản phẩm có mặt người mẫu của shop → cắt bỏ đầu trước khi đính (`python scripts/cat_dau.py <vào> <ra>`), nếu không Muse sẽ lấy mặt đó thay mặt KOL. Mỗi bộ 2 ảnh:
- **Toàn thân** (mục C): đính ảnh mặt KOL + ảnh mốc + ảnh món đồ của khách.
- **Nửa người** (mục D): đính ảnh mặt KOL + ảnh toàn thân vừa ra (giữ đúng bộ đồ, cùng túi).
Mỗi bộ một tư thế khác nhau (danh sách tư thế ở mục E). Tải ảnh về `du-an/anh/boNN-toan.png`, `boNN-nua.png` ở **độ phân giải gốc** (cạnh dài ≥ 1500 px; nhỏ hơn là tải sai, xem `references/muse.md`).

## Bước 6 — Soi ảnh (cửa 4)
`python scripts/to_anh.py du-an/anh --ra du-an/to-soi.jpg` rồi soi TỪNG ảnh ở cỡ thật theo `references/bang-kiem.md`. So màu món chính bằng số: `python scripts/so_mau.py <ảnh khách> <ảnh ra> --hop-khach x0 y0 x1 y1 --hop-ra x0 y0 x1 y1` (ΔE > 10 = lệch rõ → đặt cạnh soi, khác sắc thì tạo lại; mắt hay bỏ qua đỏ tươi ra đỏ rượu. Hộp phải nằm trọn trên vải, không trúng nền). Ảnh lỗi → tạo lại riêng ảnh đó, KHÔNG vá, không tẩy. Gửi khách tờ soi + bảng nguồn, chờ "ok" rồi mới dựng.

## Bước 7 — Nhạc
- Không tải nhạc từ Facebook, YouTube, TikTok. Dùng bài có giấy phép: Mixkit (mixkit.co/free-stock-music, dùng mọi nền tảng) hoặc nhạc khách có quyền. Bài 80–100 nhịp/phút hợp nhất.
- Không có nhạc: dựng với một bài Mixkit để cắt đúng phách, khi đăng thì chọn bài hot ngay trong ứng dụng cùng nhịp.
- Đo nhịp: `python scripts/do_phach.py nhac.mp3 --bpm-tu 70 --bpm-den 140` → lấy `phach` và `nhac_tu`. Bài 80–110 nhịp/phút: `phach_moi_khung` 4; bài nhanh hơn 110: dùng 6 (mỗi khung ~3 giây).
- Sau khi dựng, đo đỉnh âm; vượt −1 dB thì thêm `"gioi_han_dinh": 0.60` vào ke-hoach, dựng lại.

## Bước 8 — Dựng (máy yếu chạy được)
Viết `du-an/ke-hoach.json` theo mẫu `references/ke-hoach-mau.json` (`"kieu_cap": "mot-bo"`: mỗi khung = toàn thân + nửa người cùng một set), rồi:
`python scripts/dung_anh_phoi_do.py du-an/ke-hoach.json du-an/video-v1.mp4`
- Máy có card NVIDIA thì mã hóa bằng card (thử thật: ~1,5 phút mỗi lần dựng); không có thì CPU (libx264, 4 luồng) — [CẦN ĐO] thời gian trên máy không card. Chỉ chạy một lần dựng mỗi lúc. Máy 8 GB RAM: đóng bớt tab trình duyệt trong lúc dựng.
- Đo: `python scripts/do_cat.py du-an/video-v1.mp4 --phach <phach> --json du-an/do-cat.json` (tệp json ghi lệch từng chỗ đổi; số dương = đổi ảnh MUỘN hơn phách) → phải ĐẠT. Lệch ĐỀU dương trên 15 ms (kể cả khi ĐẠT sát ngưỡng): thêm `"bu_pha": 0.015`; đều âm: `"bu_pha": -0.015`; rồi dựng lại (2 lần thử thật: trung vị 19–22 ms → 5–7 ms). Không đạt hẳn: tắt `"tu_chon_doan": false`, dựng lại.

## Bước 9 — Ảnh bìa riêng
Chọn 4 bộ đẹp nhất. Món là áo/đầm/áo khoác: dùng ảnh nửa người. Món là chân váy/quần: dùng ảnh TOÀN THÂN (để thấy món). Ví dụ: `python scripts/lam_bia.py du-an/anh/bo03-nua.png du-an/anh/bo01-toan.png du-an/anh/bo05-nua.png du-an/anh/bo06-nua.png --dong1 "<câu hỏi chủ đề>" --dong2 "<N set ...>" --tam-y 0.15 0.5 0.15 0.15 --an-toan --ra du-an/bia.jpg` (`--tam-y` một số cho cả 4 ô, hoặc 4 số theo thứ tự ảnh: ảnh nửa người ~0,15, ảnh toàn thân để thấy quần/váy ~0,5). Xem bìa: mỗi ô phải thấy mặt + món chính + túi; ô nào mất món chính thì đổi ảnh hoặc chỉnh `--tam-y` (0 = giữ phần trên, 1 = phần dưới) (không cắt khung từ video làm bìa).

## Bước 10 — Tự chấm rồi giao
Chấm theo thang trong `references/bang-kiem.md` (sàn 8,5/10, không lỗi CHẶN). Đối chiếu từng dòng với bảng chuẩn `references/doi-chieu-VM0009.md` (hoặc đặt cạnh video đã duyệt trong `mau-vang/`); kém mặt nào thì sửa mặt đó trước khi giao. Video đầu tiên khách duyệt → chép vào `mau-vang/`. Giao khách: video, bìa, `NGUON.md`, gợi ý chú thích "Bạn chọn set mấy?" + nhắc bật nhãn nội dung AI khi đăng.

## Luật
- Không đăng bài, không đăng nhập hộ, không mua hàng. Chỉ đọc trang sản phẩm.
- Không dùng logo, chữ thương hiệu, dáng nhái hãng nổi tiếng.
- Lỗi mới gặp → ghi thêm vào `references/so-loi.md` (ngày, lỗi, vì sao, cách chặn) để lần sau không lặp.
