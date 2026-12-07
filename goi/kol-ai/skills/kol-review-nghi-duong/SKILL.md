---
name: kol-review-nghi-duong
description: "Làm video dọc 9:16 khoảng 45–55 giây, KOL AI riêng của kênh (khóa mặt chuẩn, trang phục 5 phong cách biển/núi/phố/đông/hè cho cả Nam & Nữ) đi review KHU NGHỈ DƯỠNG, RESORT, HOMESTAY, KHÁCH SẠN, VILLA (từ ảnh chủ khu gửi) HOẶC ĐIỂM DU LỊCH, ĐỊA DANH, DANH THẮNG (từ ảnh mốc thật), kèm chế độ chào dịch vụ B2B — qua 3 tầng cổng máy tự động (cổng đọc sổ + chấm kịch bản >= 8/10 trước Muse, soi mắt/mũ/son MediaPipe khi tải clip, tự soát 15 tiêu chí sau dựng) và 4 agent giám sát. KÍCH HOẠT KHI: Người dùng muốn làm video KOL AI review resort, homestay, khách sạn, khu nghỉ dưỡng, điểm du lịch, địa danh, đi đâu chơi cuối tuần, hoặc chào dịch vụ làm video du lịch. KHÔNG KÍCH HOẠT KHI: KOL bán quần áo (kol-ban-quan-ao), phối đồ/lookbook (kol-phoi-do, kol-lookbook) hoặc KOL nói chia sẻ tại nhà (kol-noi)."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Video KOL AI review điểm du lịch / địa danh / khu nghỉ (kol-review-nghi-duong)

> **Tham chiếu phong cách & concept (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0011.md`):** Mở tờ lưới ảnh mẫu đi kèm để học tinh thần bố cục, độ thoáng chữ, ánh sáng và nhịp dựng; **linh hoạt điều chỉnh theo nội dung và tư liệu thật của người dùng, không rập khuôn máy móc 100%**.

**Đầu vào:** ảnh thật của nơi review (thư mục, link thư mục) HOẶC tên điểm du lịch/địa danh + một câu ý tưởng.
**Đầu ra (trong thư mục làm việc):** `review-du-lich/<ten-video>/thanh-pham-vN.mp4` (1080×1920, 24 hình/giây, 45–55 giây, −14 LUFS) + `nguon.md` (mỗi ý sự thật dựa trên nguồn nào) + phiếu chấm `phieu/`.
**Chuẩn so:** `<goi>/references/doi-chieu-VM0011.md` — bảng chuẩn đối chiếu từng cảnh từ video mẫu review khu du lịch trên núi (8 cảnh, 45,4 giây, 3 người chấm 9,0 · 8,8 · 9,0). Video mới không được thua chuẩn ở mặt nào.
**Thời gian:** lần đầu ~90–120 phút (có tạo KOL); từ video thứ hai ~60–90 phút, phần lớn là chờ Muse.

Nói với khách: tiếng Việt, ngắn, rõ, không thuật ngữ. Chỉ hỏi ở 4 cửa: **(1) làm quen** (KOL, địa điểm, điểm nhấn, giọng), **(2) duyệt mặt KOL + bộ đồ**, **(3) duyệt lời**, **(4) nghe tai + duyệt thành phẩm**. Ngoài 4 cửa thì tự làm, không hỏi.

## Chạy lệnh ở đâu (đọc trước)
- `<goi>` = thư mục cài gói: `.claude/skills/kol-review-nghi-duong` hoặc `.agents/skills/kol-review-nghi-duong` (hoặc `~/.claude/skills/kol-review-nghi-duong`). Script (`scripts/`), `references/`, `assets/fonts/`, `assets/models/`, `assets/subagents/` nằm ở đây.
- **Thư mục làm việc** = thư mục Claude Code đang mở; dự án nằm ở `review-du-lich/<ten-video>/` trong đó.
- Mọi lệnh chạy TỪ thư mục làm việc, gọi script bằng đường dẫn gói, đưa đường dẫn thư mục video:
  `python -X utf8 "<goi>/scripts/<tệp>.py" review-du-lich/<ten-video> …`
  Trong tệp này viết tắt `<v>` = `review-du-lich/<ten-video>`. Các tệp `references/…`, `references/bai-hoc.md` là của gói (`<goi>/…`); các tệp `PHIEU.md`, `loi.json`, `video.json`, `lenh/`, `phieu/` là của dự án (`<v>/…`).
- Mỗi lúc chỉ chạy MỘT việc nặng (Whisper, dựng, soi clip).

## Máy chặn (không có cờ bỏ qua) — vì sao gói này ra video đều tay
Mọi lệnh Muse (K1, K2, L1, L0, M, L2, L3, TT) đều sinh bằng `viet_lenh.py` và qua cổng TRƯỚC khi ra lệnh — không gõ tay lệnh nào.
| Lúc | Máy (tự chạy) | Chặn |
|---|---|---|
| Trước MỌI lệnh Muse | `viet_lenh.py` → `cong_phieu.py` (cổng đọc sổ) | PHIEU.md chưa ghi "đã đọc bảng lỗi" hoặc sổ sửa sau giờ đó |
| Trước K1 / K2 (`viet_lenh.py kol`) | cổng đọc sổ + KOL | đã có KOL đã duyệt (dùng lại, không tạo mới); K2: chưa có dòng "khách chọn phương án", ảnh phương án không dò được mặt |
| Trước L1 (`viet_lenh.py l1`) | + cổng MẶT CHUẨN | `kol/mat-chuan.png` ngoài `kol/` hoặc máy KHÔNG dò được mặt (mô hình YuNet trong `assets/models`); `mo_ta_mat` còn "CHỜ…"; thiếu dòng `khách duyệt mặt:` (PHIEU.md hoặc kol/KOL.md); ảnh sửa sau giờ duyệt |
| Trước L0, M (`viet_lenh.py l0`, `moc`) | + cổng LỜI + cổng HÌNH | lời chưa qua `soat_loi.py` (< 7 cảnh, ngoài 170–235 chữ / 45–55 giây, từ cấm, `tu_khoa` không có trong lời) hoặc `cham_kich_ban.py` < 8/10; thiếu `nguon.md`; lời nói tên công trình mà thiếu mốc; thiếu động tác / kịch bản hình |
| Trước L2, L3, TT (`viet_lenh.py anh`, `clip`, `tt`) | đọc sổ + LỜI + MẶT CHUẨN + BỘ ĐỒ + HÌNH + đủ tệp | tất cả các cổng trên + `bo_do` chưa duyệt / thiếu dòng `khách duyệt bộ đồ:`; thiếu ảnh bối cảnh, ảnh mốc, khung đầu |
| Ngay khi tải clip | `nhan_tai.py` gọi `soi_clip_tai.py` | mắt nhắm / nhíu mày / liếc / quay mặt ở 3 giây đầu, mũ đổi/mất, son lệch mặt chuẩn, nền khác ảnh mốc → clip vào `loai/`, tạo lại |
| Sau dựng | `dung_video.py` gọi `tu_soat_review.py` | đuôi cụt, độ to, mắt nhắm ở điểm cắt, ô ảnh trễ, cú toàn thân ngắn/khác nền, thiếu mốc, phụ đề khác tiếng, mất chữ ở mép cắt, thẻ kết chồng, ý sự thật thiếu nguồn, mắt trừng 2 giây đầu → chưa được gọi người chấm |
| Máy KHÔNG đo | người | danh tính KOL (agent soi mặt), giọng vùng miền (nghe tai), túi/đạo cụ ngoài mũ |

Thứ tự lệnh Muse trong một video: `kol` (K1 → khách chọn → K2) → `l1` → (viết lời, máy chấm, kịch bản hình) → `l0` (nếu không có ảnh thật) → `moc` → `anh` → `clip` → `tt`. Bảng cổng đầy đủ: đầu tệp `scripts/viet_lenh.py` và `references/lenh-muse.md`.

## Người soi (agent) — gọi ở bước nào
Gói kèm 4 agent trong `<goi>/assets/subagents/` (bộ cài Xưởng đã tự chép vào `.claude/agents/`; nếu cần làm tay ở Bước 1 thì chép vào `~/.claude/agents/` và mở lại Claude để nạp). Gọi bằng công cụ Agent, `subagent_type` = tên agent; đưa đường dẫn thư mục video `<v>` + tệp cần soi (không dán ảnh vào lời giao). Agent chưa nạp (không có trong danh sách) thì gọi `general-purpose` và dặn: "Đọc và làm đúng vai trong `.claude/agents/<tên>.md` (không có thì `<goi>/assets/subagents/<tên>.md`)". Agent chỉ soi/chấm và GHI phiếu của mình, không sửa video; người làm sửa theo phiếu. Gọi lần lượt, một agent một lúc (máy 8 GB).
| Bước | Agent | Soi gì | Phiếu |
|---|---|---|---|
| 2, 4 và 6 (tờ KOL, ảnh khung đầu, trước khi tạo clip) | `nd-soi-mat-kol` (lúc 1) | mặt từng ảnh cạnh `kol/mat-chuan.png`, trang điểm, bộ đồ | `phieu/v0-soi-mat.md` |
| 5 (kịch bản, trước khi gửi khách duyệt và trước Muse) | `nd-soi-loi-giong` (lúc 1) | móc, chạm, khuôn, khẩu ngữ, sự thật (tra web được), nguồn | `phieu/v0-soi-loi.md` |
| 7 (clip vừa tải, sau khi máy soi) | `nd-soi-mat-kol` (lúc 2); phân vân tạo lại hay giữ → `nd-giam-sat-cuoi` | mặt, đồ, túi từng clip; quyết giữ/tạo lại | `phieu/v0-soi-mat-lan2.md` |
| 9 (bản dựng đã qua máy tự soi) | `nd-soi-mat-kol`, `nd-soi-loi-giong` (lúc 2), `nd-cham-so-mau` | tờ so mặt, lời/giọng, đặt cạnh bản mẫu chuẩn `references/doi-chieu-VM0011.md` | `phieu/vN-soi-mat.md`, `vN-soi-loi.md`, `vN-cham-so-mau.md` |
| 9 (sau 3 phiếu + phiếu nghe tai) | `nd-giam-sat-cuoi` | đọc phiếu người + máy, mở lại lỗi, ghi lỗi mới vào `references/so-loi.md` + `references/bai-hoc.md`, quyết ĐẠT / SỬA LẠI | `phieu/vN-giam-sat.md` |
N = số vòng dựng (`thanh-pham-vN.mp4`); chấm lại cùng vòng thêm `-lan2`, `-lan3` — không ghi đè phiếu cũ.

## Thư mục làm việc
Tạo trong thư mục Claude Code đang mở (trình duyệt chỉ đính được ảnh nằm trong đó):
```
review-du-lich/
  kol/          KOL.md, mat-chuan.png, goc-1..3, bo-do-duyet.png   (dùng lại cho mọi video)
  mau-vang/     video đầu tiên khách duyệt + to-khung + VI-SAO-DAT.md
  <ten-video>/  PHIEU.md, anh-goc/, boi-canh/, moc/, anh-kol/, lenh/, phieu/, loai/, _tam/,
                nguon.md, loi.json, video.json, ke-hinh.json, ke-hoach.json, CHAM-KICH-BAN.json
```

## Bước 0 — mở lại chuẩn (BẮT BUỘC, mỗi video)
1. Đọc `<goi>/references/bai-hoc.md`, `<goi>/references/so-loi.md`, `<goi>/references/bang-kiem.md` (gồm mục "Mã máy tự soi"), `<goi>/references/cong-thuc-cham.md`, `<goi>/references/doi-chieu-VM0011.md`; có `mau-vang/` thì mở video mẫu vàng và `VI-SAO-DAT.md`.
2. Tạo `<v>/PHIEU.md`, chép 5 điều sống còn dưới đây TRƯỚC khi tạo bất cứ thứ gì.
3. Ghi vào PHIEU.md dòng cổng (giờ lấy bằng `python -c "import datetime as d;print(d.datetime.now().strftime('%Y-%m-%d %H:%M'))"`):
   `đã đọc bảng lỗi: references/so-loi.md, references/bai-hoc.md lúc YYYY-MM-DD HH:MM`
   Kiểm: `python -X utf8 "<goi>/scripts/cong_phieu.py" <v>` → QUA. Sổ được ghi thêm sau giờ đó (agent giám sát thêm lỗi mới) thì `viet_lenh.py` chặn: đọc lại sổ, ghi dòng mới.

**5 điều sống còn:**
1. **Một KOL, một mặt, mọi cảnh.** Mọi ảnh KOL sửa từ ảnh đã duyệt, tham chiếu mặt CHỈ là `kol/mat-chuan.png` (không dùng khung cắt từ clip); khung đầu trung cảnh, mặt ≥ 1/5 bề ngang khung.
2. **Đúng nơi thật.** Có ảnh thật thì bối cảnh là ảnh thật; KHÔNG có ảnh thật thì bối cảnh minh họa chỉ vẽ cái nơi đó CÓ THẬT (có dòng trong `nguon.md`) và ghi rõ "Bối cảnh minh họa"; địa danh vẽ theo MỘT ảnh mốc; không thêm tiện ích, đồ vật, view mà nơi đó không có; mọi ý sự thật có dòng trong `nguon.md`.
3. **Hình khớp lời.** Bảng cảnh trước: câu nào – chỗ nào – động tác gì; mỗi khối toàn thân → trung → cận, cùng chỗ đứng.
4. **Lời móc và chạm, như người thật nói, một giọng.** 3 giây đầu là cú móc; câu đủ chủ ngữ, chữ đệm đúng vùng miền; mọi clip cùng một giọng; nghe tai trước khi giao.
5. **Minh bạch AI.** Nhãn "Video do AI tạo ra" suốt video, "Người mẫu ảo do AI tạo ra" khi KOL xuất hiện, "Cảnh minh họa AI" khi chèn cảnh AI; không ảnh có bản quyền của người khác.

## Bước 1 — Kiểm máy (lần đầu mỗi máy)
`python -X utf8 "<goi>/scripts/kiem_may.py"` (Windows hoặc Mac, Python 3.10+; kiểm numpy, pillow, opencv, faster-whisper, mediapipe, ffmpeg, mô hình, phông). Thiếu gì thì đọc lại hướng dẫn nó in cho khách; không tự cài thứ cần quyền quản trị. Máy không card NVIDIA: mọi lệnh dựng thêm `--may-yeu`.
Chưa có 4 agent trong `.claude/agents/` hoặc `~/.claude/agents/` (`nd-soi-mat-kol.md`, `nd-soi-loi-giong.md`, `nd-cham-so-mau.md`, `nd-giam-sat-cuoi.md`) thì chép từ `<goi>/assets/subagents/` sang (tạo thư mục nếu chưa có; chỉ chép đúng 4 tệp này, không ghi đè tệp khác), báo khách mở lại Claude một lần để nạp; trong phiên này gọi theo cách `general-purpose` ở mục Người soi.

## Bước 2 — Làm quen (cửa 1) + KOL (cửa 2, phần mặt)
Hỏi gộp trong MỘT tin, đánh số:
1. "Anh/chị đã có người mẫu AI (KOL) riêng chưa? Có thì gửi 1–3 ảnh mặt rõ (chính diện, đủ sáng). Chưa có thì em tạo một KOL, anh/chị chọn mặt."
2. "Anh/chị muốn review ở đâu? Có ảnh thật thì gửi thư mục ảnh trên máy hoặc link thư mục (đẹp nhất 7–12 ảnh: cổng/mặt tiền, lối đi, hiên/sân, phòng, ban công, view đẹp nhất, chỗ đặc trưng). Chưa có ảnh thì cho em tên địa điểm."
3. "Video muốn nhấn điểm gì nhất (view, mát, yên tĩnh, gần biển, món ăn, chỗ chụp ảnh…)? Có giá, thông tin liên hệ muốn đưa vào không? Cuối video muốn người xem làm gì (lưu lại, bình luận, nhắn hỏi phòng…)?" (chỉ dùng thông tin khách xác nhận; tối đa hai hành động)
4. "Giọng KOL miền Bắc hay miền Nam? Video cho khách du lịch xem (mặc định) hay để chào dịch vụ?"

Xử lý câu trả lời:
- **Có KOL:** chép ảnh vào `review-du-lich/kol/`, ảnh chính diện rõ nhất → `kol/mat-chuan.png`. Thiếu góc thì `references/lenh-muse.md` mục K2.
- **Chưa có KOL:** ghi `video.json` → `"kol_moi": {"tuoi": "23–27", "toc": "<kiểu tóc, màu tóc>"}` + `"gioi"`; `python -X utf8 "<goi>/scripts/viet_lenh.py" kol <v>` → `lenh/K1.txt` (3 phương án mặt) → gửi Muse → **khách chọn 1** → ghi PHIEU.md `khách chọn phương án: kol/pa-N.png` → chạy lại `viet_lenh.py kol <v>` → `lenh/K2.txt` (khóa mặt 3 góc) → `python -X utf8 "<goi>/scripts/khoa_mat.py" kol review-du-lich` → `khoa-mat/to-kol.jpg` → agent `nd-soi-mat-kol` (3 góc phải là MỘT người) → khách duyệt.
- Ghi `kol/KOL.md`: tên gọi, giới tính, giọng (Bắc/Nam), **mô tả mặt bằng lời** (khuôn mặt, mắt, mũi, môi, tóc, màu son — chép vào `video.json` → `mo_ta_mat`), ảnh nào là chuẩn, và dòng duyệt (máy đọc dòng này; video sau dùng lại, không duyệt lại mặt):
  `khách duyệt mặt: "<nguyên văn lời khách>" — <tên khách> lúc YYYY-MM-DD HH:MM`
  Chỉ ghi khi khách đã trả lời thật. Ảnh `mat-chuan.png` sửa sau giờ duyệt → máy chặn, khách duyệt lại.
- **Ảnh thật:** chép vào `<v>/anh-goc/`. Link thư mục: mở bằng trình duyệt Claude điều khiển, tải từng ảnh (chỉ đọc, không đăng nhập hộ). Ảnh dưới 900 px cạnh ngắn → xin ảnh gốc.
- **Chỉ có tên địa điểm (điểm du lịch, địa danh công cộng):** `loi.json` đặt `"loai": "review-dia-diem"`; tìm thông tin công khai, ghi `nguon.md` (trang, ngày tra). Bối cảnh lấy như sau (làm ở Bước 5b, sau khi lời qua máy):
  - **Cảnh đứng trước công trình / địa danh có tên** (chùa, phủ, tháp, cầu…; mặt hồ/núi có tên: máy không bắt, muốn đúng cảnh thì tự khai mốc): dùng CHÍNH ảnh mốc M làm bối cảnh — trong `video.json` đặt `"boi_canh": "moc/<khóa>.png"` và `"moc": "<khóa>"`. Một ảnh vừa đúng công trình vừa làm nền.
  - **Cảnh không có công trình có tên** (đường ven hồ, quán, lối đi, góc ngắm hoàng hôn): bối cảnh minh họa L0 (`"boi_canh": "boi-canh/bcN.png"` + mô tả trong `video.json` → `l0.cho`).
  - Ô ảnh góc ghi "Bối cảnh minh họa"; được nêu tên địa danh CÔNG CỘNG có nguồn; không nêu tên cơ sở kinh doanh cụ thể, không nêu giá/giờ mở cửa khi nguồn không chắc; không mời đặt chỗ.
- KOL là người AI: không dùng mặt người thật (người nổi tiếng, người quen) khi chưa có đồng ý bằng văn bản; không làm giống người nổi tiếng.

## Bước 3 — Ảnh thật, nguon.md (5–15 phút, không Muse)
- Có ảnh thật: chọn 7–8 chỗ theo khuôn mẫu (chỗ nổi tiếng nhất mở đầu, các chỗ chứng minh, chỗ cho nỗi đau, quay lại chỗ đầu ở cảnh kết), cắt 9:16: `python -X utf8 "<goi>/scripts/cat_916.py" <v>/anh-goc/<ảnh> <v>/boi-canh/bcN.png --tam x,y`. `boi-canh/` CHỈ chứa ảnh không người.
- **Địa danh thật = MỘT ảnh mốc** (tháp, cầu, chùa, phủ, đền, miếu, nhà thờ, nhà hát, bảo tàng, cổng, tượng…; tên hồ/sông/núi máy KHÔNG bắt vì là chủ đề cả bài — muốn đúng cảnh thì tự khai mốc): có ảnh thật được phép dùng thì cắt làm `moc/<khóa>.png`; không có thì tạo bằng Muse ở Bước 5b (`viet_lenh.py moc`). Khai `video.json` → `anh_moc`, cảnh có địa danh đặt `"moc"`; cảnh chỉ NHẮC TÊN mà không đứng trước công trình (vd câu kêu gọi "góc nào của Hồ Tây") khai `"khong_moc": "<lý do>"`. Lời nhắc tên công trình mà thiếu mốc thì `viet_lenh.py` chặn.
- `nguon.md`: mỗi ảnh thấy gì (để lời chỉ nói cái có thật), mỗi ý sự thật (con số, giờ, giá, tên) kèm nguồn + ngày tra, thông tin khách xác nhận. Thiếu chỗ nào thì bỏ cảnh đó, không bịa. Ảnh người khác trên mạng (báo, trang đặt phòng, bản đồ) chỉ để hiểu và đối chiếu, KHÔNG làm bối cảnh hay ô ảnh góc.

## Bước 4 — Bộ đồ KOL (cửa 2, phần đồ)
`python -X utf8 "<goi>/scripts/viet_lenh.py" l1 <v> --kieu <kiểu>` → `lenh/L1.txt` (3 bộ đồ; cổng mặt chuẩn chạy trước). Kiểu: `bien` (biển: kem – trắng – be, linen), `nui` (núi lạnh: áo khoác mỏng ngay từ đầu), `pho` (đi phố: gọn gàng), `dong` (mùa đông miền Bắc: len, áo khoác dạ, khăn, bốt), `he` (mùa hè nắng nóng). Mỗi món tả cố định ("mũ cói nâu vành rộng", "túi cói TRÒN đeo chéo") để Muse không đổi giữa cảnh. `khoa_mat.py kol` → agent `nd-soi-mat-kol` → **gửi khách tờ KOL, chọn 1 bộ**. Lưu `kol/bo-do-duyet.png`, chép mô tả NGUYÊN VĂN vào `video.json` → `bo_do`, ghi dòng (PHIEU.md hoặc kol/KOL.md):
`khách duyệt bộ đồ: "<nguyên văn lời khách>" — <tên khách> lúc YYYY-MM-DD HH:MM`
Lệnh sau chỉ nhắc phụ kiện CÓ trong `bo_do` (không có mũ thì không nhắc mũ).

## Bước 5 — Lời và kịch bản hình (cửa 3)
- Viết `loi.json` theo `references/khuon-loi.md` (đúng loại: `review-dia-diem` / `review-khach` / `chao-dich-vu`; bảng SỐ LIỆU CHUẨN) + `references/cong-thuc-cham.md` (mẫu đạt: `references/vi-du/loi-review-khach.json`, `loi-chao-dich-vu.json`): 3 giây đầu là cú MÓC (không chào, không "hôm nay"), CHẠM nỗi đau/ước muốn người xem, chi tiết cụ thể; mỗi cảnh `loi` ≤ 40 chữ, cả bài 170–235 chữ; `tu_khoa` (mỗi từ PHẢI có trong lời cảnh đó — máy chặn), `the` (+`the2`) với `khi_noi` trùng nguyên văn một cụm trong lời (máy chặn); cảnh kết không đặt thẻ; `the_ket`. Kêu gọi: một hành động, tối đa hai khi khách muốn (vd lưu + bình luận).
- `python -X utf8 "<goi>/scripts/cham_kich_ban.py" <v>` → ≥ 8/10, không CHẶN (ghi `CHAM-KICH-BAN.json` + lưu vết `phieu/cham-kich-ban-lanN.json`); `python -X utf8 "<goi>/scripts/soat_loi.py" <v>` → QUA (≥ 7 cảnh, 170–235 chữ, ước 45–55 giây ở 4,3 chữ/giây, từ khóa nằm trong lời). Rồi agent `nd-soi-loi-giong` (lúc 1 — QUA khi ≥ 9,0, không CHẶN; chưa cần nghe tai). Gửi khách đọc lời (cửa 3): khách sửa thông tin sai. Sửa lời là phải chấm lại VÀ sửa `tu_khoa`.
- Viết `video.json` (mẫu `references/vi-du/video.json`): `bo_do`, `mo_ta_mat`, `giong` (`bac`/`nam`), `gioi` (`nu`/`nam`), `anh_moc`, `l0` (nếu không có ảnh thật); mỗi cảnh `id`, `boi_canh`, `anh_kol`, `clip`, `tu_the` (tư thế khung đầu), **`dong_tac`** (1–2 động tác tay theo giây, khớp chữ: chỉ khi gọi tên, làm khung ảnh khi nói chụp, xòe tay mời ở kêu gọi), **`toan_than`** (động tác cú toàn thân, vd "đi bộ vào cảnh về phía máy") hoặc **`khong_toan_than`** (lý do), `moc` nếu có địa danh (hoặc `khong_moc`). Thiếu là `viet_lenh.py` chặn.

## Bước 5b — Bối cảnh minh họa + ảnh mốc (chỉ khi thiếu ảnh; 10 phút Muse)
- `python -X utf8 "<goi>/scripts/viet_lenh.py" l0 <v>` → `lenh/L0-N.txt` cho mọi `boi-canh/bcN.png` chưa có (trừ cảnh dùng ảnh mốc làm bối cảnh). Cần `video.json` → `"l0": {"noi": "<địa điểm, tỉnh>", "dac_diem": "<đặc điểm thật có trong nguon.md>", "cho": {"boi-canh/bcN.png": "<chỗ, giờ trong ngày>"}}`. Có ảnh thật trong `anh-goc/` thì máy chặn (dùng ảnh thật).
- `python -X utf8 "<goi>/scripts/viet_lenh.py" moc <v>` → `lenh/M-<khóa>.txt` cho mỗi mốc chưa có tệp; ảnh mốc dùng làm bối cảnh thì lệnh tự chừa chỗ người đứng. Đối chiếu ảnh ra với ảnh báo chí / trang chính thức (chỉ để so), sai thì tạo lại.
- Cả hai qua cổng đọc sổ + lời + hình trước (lời phải xong ở Bước 5).

## Bước 6 — Ảnh KOL trong bối cảnh (10 phút)
`python -X utf8 "<goi>/scripts/viet_lenh.py" anh <v>` → `lenh/L2-N.txt` + `lenh/L2-N.dinh.txt` (máy chạy đủ cổng trước; KHÔNG gõ tay lệnh). Gửi Muse theo `references/lam-tren-muse.md`, đính ảnh ĐÚNG thứ tự trong `.dinh.txt` (ảnh 1 = bộ đồ đã duyệt bản JPG, rồi bối cảnh, rồi ảnh mốc — lệnh gọi theo số "ảnh 3 là …", Muse không thấy tên tệp; mỗi tin ≤ 4 ảnh, máy tự chia). Tải ảnh qua **cửa sổ xem trước** (1152×2048; ảnh trong khung chat chỉ 498 px — không lấy). `python -X utf8 "<goi>/scripts/nhan_tai.py" <v> --tien-to <tiền tố> --vao anh-kol`, đặt tên `k1…k8`.
Soi từng ảnh cạnh ảnh bối cảnh gốc và ảnh mốc: mặt đúng, đồ đúng, không thêm đồ vật, người đúng tỉ lệ và ánh sáng, tay đủ ngón, trung cảnh. `khoa_mat.py kol <v>` → agent `nd-soi-mat-kol` (lúc 1). Ảnh nào mặt < 4/5 → tạo lại ảnh đó (L4). Sửa ở ảnh rẻ hơn sửa ở clip.

## Bước 7 — Clip nói + cú toàn thân (10–20 phút Muse)
- `python -X utf8 "<goi>/scripts/viet_lenh.py" clip <v>` → `lenh/L3-N.txt` (+ `.dinh.txt`; tối đa 2 clip một tin). MỌI clip nói làm trong MỘT đoạn chat Muse đã ra đúng giọng (giọng gắn theo đoạn chat); đính khung đầu `kN` + ảnh mốc (cảnh có mốc) + `kol/mat-chuan.png` ở CUỐI, đúng thứ tự `.dinh.txt`. Tải clip theo tên `cN-noi.mp4` rồi `nhan_tai.py`.
- **Máy soi ngay khi tải:** `nhan_tai.py` tự gọi `soi_clip_tai.py` cho mọi clip vừa nhận (chạy tay: `python -X utf8 "<goi>/scripts/soi_clip_tai.py" <v> [clip…] [--lai] [--chi-do]`). Clip LỖI bị chuyển vào `<v>/loai/` kèm `<clip>.ly-do.txt` (lý do + việc phải làm) → TẠO LẠI đúng clip đó (L4), không dựng. Mã 2 = máy soi lỗi chạy (thiếu thư viện/mặt chuẩn) → chạy `kiem_may.py`, chưa dựng. Mỗi clip có `<clip>.soi.json`: mục `doan_nham` là các đoạn mắt nhắm — đặt `tu`/`den` TRÁNH các đoạn này.
- Sau khi có khung đầu: `python -X utf8 "<goi>/scripts/viet_lenh.py" tt <v> --tien-to kol` → `lenh/TT-N.txt` (+ `.dinh.txt`) + `ke-hinh.json` (cú toàn thân 5 giây, KOL không nói, lùi máy TỪ chính khung đầu clip nói — lenh-muse mục TT). Tải về `kol-tt-cN.mp4` rồi `nhan_tai.py` (máy cũng soi).
- `python -X utf8 "<goi>/scripts/so_loi.py" <v>/c1-noi.mp4="<lời c1>" …` cho mọi clip: khớp lời, chữ/giây, chữ cuối trước giây 8,5.
- `khoa_mat.py clip <v>` → `khoa-mat/to-mat.jpg`, `to-do.jpg` → agent `nd-soi-mat-kol` (lúc 2) chấm từng clip, ghi `python -X utf8 "<goi>/scripts/khoa_mat.py" cham <v> c1-noi.mp4 mat=4.5 do=5 --nguoi nd-soi-mat-kol`.
- Clip lỗi nặng (đổi mặt, đọc sai nghĩa, mất chữ, đổi giọng, méo tay): tạo lại đúng clip đó, tối đa 3 lần; nửa câu ra sai giọng ≥ 2 bản → đổi cách nói câu đó. Muse báo hết lượt / không tạo được video: dừng, báo khách NGUYÊN VĂN câu Muse báo (chờ 2–5 phút thử lại trước khi kết luận hết lượt).

## Bước 8 — Dựng (5–15 phút) + máy tự soi
- Nhạc: chỉ bài có giấy phép (khách tự tải từ thư viện nhạc miễn phí bản quyền như Mixkit, YouTube Audio Library, hoặc nhạc khách có quyền) vào `<v>/nhac/`. Không tải nhạc từ Facebook, YouTube, TikTok. Không có nhạc thì dựng không nhạc, khi đăng chọn nhạc trong ứng dụng. Nhạc thấp hơn giọng ≥ 10 dB.
- `python -X utf8 "<goi>/scripts/lap_ke_hoach.py" <v> [--nhac nhac/<bài>.mp3]` → `ke-hoach.json`. Sửa tay:
  - **Cú mở như video mẫu** (`references/doi-chieu-VM0011.md`): `mo_dau` = 0,9–1,5 giây ảnh toàn cảnh địa danh nổi tiếng nhất, KHÔNG người (ảnh mốc hoặc bối cảnh cảnh 1), `nhan` = "Ảnh thật tại …" hoặc "Bối cảnh minh họa"; RỒI khối c1 mở bằng cú toàn thân KOL đang chuyển động.
  - Mỗi khối mở bằng `video_phu` cú toàn thân (`kol-tt-cN.mp4`, 1,2–1,6 giây SAU tốc độ) trên tiếng clip nói, rồi trung → cận (chỉ đẩy vào 1,0 → 1,12 → 1,2, cấm kéo ra); `o_anh` chỉ ở đoạn ĐẦU khối; cảnh kết chừa ≥ 0,3 giây sau chữ cuối; `toc_do` ≈ 1,1–1,15 miễn tổng 45–55 giây.
- `python -X utf8 "<goi>/scripts/dung_video.py" <v> --nhap` (bản nháp) → xem `phu-de.json`, sửa chữ sai → `python -X utf8 "<goi>/scripts/dung_video.py" <v> --chi-chu` (bản chuẩn). Mỗi vòng đổi `"ra"` thành `thanh-pham-vN.mp4`, không ghi đè vòng trước.
- **Máy tự soi bắt buộc:** `dung_video.py` dựng xong tự gọi `tu_soat_review.py` (không có cờ bỏ qua, kể cả `--nhap`). Bảng mã | kết quả | giây | lý do in ra màn hình, phiếu ở `<v>/_tam/tu-soat/`. Còn LỖI ⛔ → mã thoát 1, "CHƯA ĐƯỢC GỌI NGƯỜI CHẤM": sửa đúng đoạn máy chỉ (dời `tu`/`den` ±0,2 giây, kéo dài đuôi, dời `o_anh`, thêm mốc…), dựng lại. Chạy tay: `python -X utf8 "<goi>/scripts/tu_soat_review.py" <v> --video thanh-pham-vN.mp4 [--chi C10,B6]`. Cú toàn thân không có trong `ke-hinh.json` → `dung_video.py` chặn từ đầu.
- Chỉ chạy một lần dựng mỗi lúc; máy 8 GB đóng bớt tab.

## Bước 9 — Chấm và giám sát (cửa 4)
1. Lần lượt: `nd-soi-mat-kol` (thành phẩm + `to-mat`), `nd-soi-loi-giong` (lúc 2), `nd-cham-so-mau` (đặt cạnh bản mẫu chuẩn `references/doi-chieu-VM0011.md`). Phiếu lưu đúng tên `phieu/vN-soi-mat.md`, `phieu/vN-soi-loi.md`, `phieu/vN-cham-so-mau.md`. Chấm theo bảng cố định `references/bang-kiem.md`; mỗi phần A, B, C ≥ 9,0.
2. **Nghe tai** (bảng kiểm mục E — máy KHÔNG đo vùng miền): nhờ khách nghe từng clip và thành phẩm (cùng một giọng, đúng vùng miền, đọc đúng tên riêng), ghi `phieu/vN-nghe-tai.md`.
3. `nd-giam-sat-cuoi` → `phieu/vN-giam-sat.md`: ĐẠT / SỬA LẠI; agent này tự THÊM lỗi mới vào `references/so-loi.md` + `references/bai-hoc.md` (sổ mới hơn → lần viết lệnh sau phải đọc lại sổ). SỬA LẠI: sửa đúng chỗ sai theo nấc nhẹ (cắt/che → thay 1 clip → tạo lại 1 câu), dựng vòng mới, chấm lại phần liên quan.
4. Khách duyệt mặt trên clip: `python -X utf8 "<goi>/scripts/khoa_mat.py" duyet <v> --nguoi "<tên khách>" --ghi "<lời duyệt>"`; `khoa_mat.py kiem <v>` phải QUA.

## Bước 10 — Giao + mẫu vàng
Báo khách: đường dẫn thành phẩm, độ dài, điểm A/B/C, so với video mẫu (thua/ngang/hơn từng mặt), lỗi nhẹ còn lại, và việc phải làm trước khi đăng:
- Giữ nhãn AI trên hình VÀ bật nhãn "nội dung AI" của nền tảng.
- Chủ khu / người đăng xem lại từng câu nói về nơi review; ảnh phải của chủ khu hoặc được phép dùng.
- Nhạc: dùng đúng điều khoản giấy phép của bài; nhạc "chỉ dùng trên Facebook" không đưa lên nền tảng khác.
Video ĐẦU TIÊN khách duyệt: chép vào `mau-vang/` + `python -X utf8 "<goi>/scripts/tach_khung.py"` ra tờ khung + ghi `mau-vang/VI-SAO-DAT.md` (khách khen gì, điểm A/B/C). Từ video thứ hai mọi mốc (ảnh khung đầu, clip, bản dựng) đặt cạnh mẫu vàng; không được kém hơn. Điểm khách đã chấm là sàn.

## Vì sao làm vậy
| Quyết định | Vì sao |
|---|---|
| Máy chặn ở 3 chỗ (trước MỌI lệnh Muse, khi tải clip, sau dựng), không cờ bỏ qua | Hơn nửa số lỗi mỗi vòng chấm là lỗi đã ghi sổ; câu cấm trong lệnh Muse không giữ được lỗi Muse "bốc thăm" — chỉ máy đo mới chặn chắc |
| Cổng đọc sổ trước lệnh Muse | Bài học chỉ là chữ thì không ai đọc lại; máy buộc đọc bản mới nhất |
| Cú móc 3 giây + chạm, máy chấm ≥ 8 | Người xem quyết lướt hay xem trong 1–3 giây đầu; lời giới thiệu chung chung là mất người xem |
| Ảnh mốc cho địa danh, gọi theo SỐ ảnh đính, đính cả vào clip | Muse vẽ mỗi cảnh một kiểu công trình → sai sự thật, người địa phương nhận ra ngay; Muse không thấy tên tệp nên lệnh phải nói "ảnh 3 là ảnh mốc …" |
| Cổng mặt chuẩn dò mặt thật + dòng khách duyệt | Ảnh giả, ảnh xám hay mô tả "CHỜ…" lọt vào lệnh thì cả chuỗi ảnh/clip sau đều sai mặt |
| Toàn → trung → cận, cú toàn thân từ khung đầu clip nói | Chỉ trung cảnh trông như đứng trước phông; cú toàn ở chỗ khác thì "nhảy địa điểm" |
| Khung đầu trung cảnh, mặt ≥ 1/5 khung; tham chiếu mặt chỉ từ `kol/` | Mặt nhỏ hay ảnh tham chiếu cắt từ clip làm mặt trôi dần qua mỗi vòng |
| Máy cố định trong clip, đẩy vào lúc dựng | Muse đẩy máy sát mặt thì vẽ lại cả mặt lẫn nền |
| Câu đủ chủ ngữ + chữ đệm + câu hỏi tu từ; câu than thành câu hỏi vui | Nghe như người đi chơi kể chuyện; câu than làm Muse diễn mặt mếu |
| Không cười sau chữ cuối, đuôi ≥ 0,3 giây | Cười cuối mỗi cảnh trông rất máy; cắt sát thì cụt chữ |
| Nghe tai bắt buộc | Máy không đo được vùng miền; một clip lệch giọng làm cả video mất thật |
| Ảnh thật khi có; không có thì bối cảnh minh họa ghi rõ, chỉ vẽ cái có thật; mọi ý sự thật có nguồn | Khách đến nơi thấy khác → mất uy tín, có thể vi phạm quảng cáo |
| Nhãn AI + tự nhận người mẫu ảo | Minh bạch với người xem, theo yêu cầu nền tảng về nội dung AI |

## Luật
- Không đăng bài, không đăng nhập hộ, không mua, không bấm cho phép/kết nối thay khách. Chỉ đọc trang.
- Không dùng ảnh, nhạc, logo có bản quyền của người khác; không chữ thương hiệu lạ trong cảnh.
- Không hứa kết quả trong lời ("chắc chắn", "rẻ nhất", "100%"…).
- Mọi việc nặng (Whisper, soi clip, dựng) chạy lần lượt, một việc một lúc.
- Lỗi mới → thêm dòng vào `references/so-loi.md` và `references/bai-hoc.md`.

## Tệp trong skill
| Tệp | Dùng khi |
|---|---|
| `references/bai-hoc.md` | Bài học nghề (lỗi \| vì sao \| cách chặn) — đọc ở Bước 0 |
| `references/doi-chieu-VM0011.md` | Bảng chuẩn đối chiếu từng cảnh từ video mẫu — đặt cạnh khi chấm |
| `assets/subagents/*.md` | 4 agent: soi mặt, soi lời, chấm so mẫu, giám sát |
| `references/bang-kiem.md` | Bảng kiểm cố định A–E + mã máy tự soi + thang chấm |
| `references/so-loi.md` | Sổ lỗi — đọc trước, ghi thêm sau |
| `references/cong-thuc-cham.md` | Công thức móc + chạm, 12 kiểu móc, câu sáo cấm |
| `references/khuon-loi.md` | Viết lời 3 loại (`review-dia-diem`, `review-khach`, `chao-dich-vu`), luật sự thật, chữ đệm Bắc/Nam, **SỐ LIỆU CHUẨN** (chữ/giây, số chữ, nhạc) |
| `references/vi-du-phu-chao-dich-vu.md` | VÍ DỤ PHỤ (video chào dịch vụ nhà chữ A, không kèm gói): cách nói, các lớp chữ trên hình — video mẫu chính vẫn là bản mẫu chuẩn `references/doi-chieu-VM0011.md` |
| `references/lenh-muse.md` | Lệnh Muse K, L0–L4, M (ảnh mốc), TT (cú toàn thân) + bảng thứ tự lệnh và cổng; 5 kiểu bộ đồ L1 |
| `references/lam-tren-muse.md` | Điều khiển Muse qua trình duyệt: đính ảnh, gửi, tải ảnh qua xem trước, tải clip |
| `references/ke-hoach-mau.json`, `references/vi-du/` | Mẫu ke-hoach.json, loi.json (A, B — đã qua máy chấm), video.json |
| `scripts/kiem_may.py` | Kiểm máy |
| `scripts/cong_phieu.py` | Cổng đọc sổ (PHIEU.md đã đọc bảng lỗi mới nhất) |
| `scripts/cham_kich_ban.py`, `soat_loi.py` | Máy chấm móc + chạm (lưu vết từng lần); máy soát lời (số cảnh, số chữ, số giây, từ cấm, từ khóa trong lời, `khi_noi`) |
| `scripts/viet_lenh.py` | Sinh MỌI lệnh Muse: `kol` (K1/K2), `l1`, `l0`, `moc`, `anh` (L2), `clip` (L3), `tt` — mỗi lệnh qua cổng của nó trước; ảnh đính đánh số trong `lenh/*.dinh.txt` |
| `scripts/nhan_tai.py`, `soi_clip_tai.py` | Nhận tệp tải từ Muse; máy soi clip ngay khi tải, loại clip lỗi vào `loai/` |
| `scripts/khoa_mat.py` | Tờ KOL, tờ mặt từng cảnh (gồm cú toàn thân), chấm, khách duyệt, kiểm |
| `scripts/so_loi.py` | Whisper nghe lại clip so lời |
| `scripts/lap_ke_hoach.py`, `dung_video.py` | Lập kế hoạch dựng; dựng (phụ đề, thẻ, ô ảnh, nhãn AI, thẻ kết, nhạc, −14 LUFS) |
| `scripts/tu_soat_review.py` | Máy tự soi sau dựng (dung_video.py tự gọi) |
| `scripts/tach_khung.py`, `cat_916.py` | Tờ khung 1 giây/ô đặt cạnh mẫu; cắt ảnh về 9:16 |
| `assets/models/` | Mô hình mặt YuNet (MIT, cổng mặt chuẩn + soi clip) và MediaPipe Face Landmarker (Apache 2.0) |
