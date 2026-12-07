---
name: video-ngan-nguoi-noi
description: "Sản xuất trọn video ngắn dọc 9:16 dạng người thật nói đầu-cuối, đoạn giữa là giọng trên đồ họa và cảnh/ảnh AI: viết kịch bản từ mẫu hoặc chủ đề, kiểm nguồn, dựng từ file quay, tự nghiệm thu, làm ảnh bìa, viết content đăng kèm và giao đủ trong một thư mục. Dùng ngay khi muốn làm video review công cụ, giải nỗi đau, viết kịch bản video ngắn, làm theo video mẫu, dựng file vừa quay theo phong cách kênh, hoặc câu ngắn \"Edit video <tên file> cho tôi\" (tự cắt lặng, nói hỏng, thêm phụ đề, nhạc; agent video-dung dựng, video-cham-diem chấm), hoặc \"Dựng video giới thiệu bản thân cho tôi theo cấu trúc BNI\" (tự hỏi một lượt thông tin thiếu, tự ghi hồ sơ, dùng ảnh/video người dùng nếu có, không có thì không mặt, giọng AI miễn phí). Không dùng cho cắt livestream, biến thể quảng cáo hay dựng duyệt từng bước (dùng ab-edit)."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Sản xuất video ngắn người nói

> **Tham chiếu phong cách & concept (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0008.md`):** Mở tờ lưới ảnh mẫu đi kèm để học tinh thần bố cục, độ thoáng chữ, ánh sáng và nhịp dựng; **linh hoạt điều chỉnh theo nội dung và tư liệu thật của người dùng, không rập khuôn máy móc 100%**.

Đầu vào: chủ đề hoặc video mẫu. Đầu ra: một thư mục gồm video đã nghiệm thu, ảnh bìa, content đăng, bảng nguồn.

Có mẫu thì tự xem và tự dựng. Chỉ dừng ở các cửa duyệt ghi dưới đây, không hỏi câu thừa. Người dùng đã dặn tự làm trọn thì làm từ mẫu đến bàn giao, chỉ báo kết quả cuối và những chỗ cần họ nghe, xác nhận.

## Luật đã chốt (đọc trước mỗi video)

Mọi thứ người dẫn đã duyệt nằm trong `references/da-chot.md`, phần máy kiểm được nằm trong `references/da-chot.json`. Không làm khác luật này khi chưa có bản nâng cấp được duyệt.

- `tao_giong.py` tự thay cách đọc (AI thành Ây‑Ai, MCP, API, USB-C...) và kiểm cảm xúc của bản đọc trước khi gửi. Sai luật thì dừng, không tốn credit. Không tự viết lại cách đọc bằng tay để lách.
- Video giới thiệu công cụ, skill, plugin: kiểm tình trạng hiện tại của từng món ở nguồn gốc, ghi `tinh-trang.json` (`{"ngayKiem": "dd/mm/yyyy", "mon": [{"ten", "trangThai": "co-san" | "plugin-chinh-thuc" | "cai-them", "cachLay", "nguon"}]}`). Món có sẵn thì lời nói rõ "có sẵn, gõ lệnh là dùng", không gọi là thứ phải cài. `lap_canh.py` và `nghiem_thu.py` chặn nếu thiếu hoặc sai (luật 15).
- `nghiem_thu.py` đọc lại chữ đã gửi (`giong/*.da-gui.txt`); sai luật là ✘, không bàn giao.
- Câu kết (luật 9, đổi 16/11/2026): câu hỏi thật, rồi chỉ về bình luận ghim ("Hướng dẫn cài từng bước mình để sẵn ở bình luận ghim nhé!"). Cấm "Comment CÀI, mình gửi...", "bình luận chữ ... để nhận", "inbox nhận" vì Meta coi là kéo tương tác, YouTube cấm đổi thưởng lấy tương tác. Máy chặn ở bản đọc, `loi.txt` và `canh.json`. Content có mục bình luận ghim soạn sẵn với chỗ trống `[DÁN LINK HƯỚNG DẪN]`.
- Sửa skill xong luôn chạy `python scripts/hoi_quy.py`: hỏng một mục là chưa được dùng bản sửa. Gặp lỗi mới thì thêm mẫu vào `scripts/hoi_quy/` trước khi sửa.

## Dò trùng trước khi làm (bắt buộc)

Nhận việc xong chạy ngay `python rut_kinh_nghiem.py "<dự án>" --bat-dau` để tính giờ từ đầu (tạo thư mục dự án trước).

Người dẫn làm nhiều video và có thể quên chủ đề đã làm. Mỗi video bàn giao xong được ghi vào sổ `so-video.csv` ở thư mục kênh (số, dự án, chủ đề, từ khóa, nguồn, ngày). Mỗi lần người dẫn giao video mới, trước khi làm gì khác, chạy với nguyên câu yêu cầu của họ cùng tên công cụ, tên kho, từ khóa chính:

```bash
python tim_trung.py "<thư mục kênh>" "<câu yêu cầu của người dẫn>" "<tên công cụ>" "<từ khóa>"
```

Script dò sổ video theo hai chiều (từ khóa mới có trong sổ, từ khóa cũ có trong câu yêu cầu), rồi dò thêm `du-an/` và `BAI-DANG/` để biết trạng thái.

Mã thoát 1 là đã có video: dừng lại, báo người dẫn tên video cũ, trạng thái (sẵn sàng, đã lên lịch, ĐÃ ĐĂNG) và hỏi làm tiếp theo góc khác hay bỏ. Trùng một phần (cùng chủ đề, khác độ sâu) thì đề xuất làm phần 2 chỉ nói phần video cũ chưa nói, không lặp ví dụ cũ (23-skill-ben-trong là phần 2 của 05-skill). Phần 2 hay video giải thích cơ chế thì đi sâu theo khuôn D trong kich-ban.md, ít nhất chi tiết bằng video mẫu, không rút thành bản lướt. Người dẫn đã biết và vẫn bảo làm (bản dài, bản cập nhật) thì làm, ghi lý do vào content.

## Chọn cách làm theo file trong thư mục chủ đề

Mở từng video trong thư mục chủ đề, xem vài khung hình và nghe lời:

| Thấy gì | Làm thế nào |
|---|---|
| **Có file người dẫn tự quay**, nói kịch bản của kênh (đúng mặt người dẫn, thường là file gốc điện thoại hoặc máy quay, có nói lặp, nói hỏng) | **Dựng từ file quay**: bóc lời bằng `boc_loi.py`, chọn lần nói tốt nhất, cắt ghép như mục "Dựng", dùng cảnh `nguoi*` cho đầu và cuối. Không tạo giọng AI. Lời trong file quay là kịch bản: viết `loi.txt` theo đúng lời đã nói |
| **Chỉ có video mẫu** của kênh khác (tải về, người khác nói) | **Tự làm trọn bằng giọng AI và clip kho**: mục "Không quay" |
| Có cả hai | Video mẫu để tham khảo cách làm, dựng từ file người dẫn quay |
| **Chỉ có link video mẫu** (Facebook, TikTok), không có file | Facebook không cho lấy file trực tiếp. Hỏi người dẫn một lần: cho tải về (nêu tên file, nguồn, cỡ), tự gửi file, hay làm theo những gì xem được. Không tải được thì mở trên trình duyệt, đọc chú thích, tua từng khung có số thứ tự và phóng to tên kho GitHub hiện trên hình (`zoom` vùng thanh tên kho), rồi kiểm từng kho như mục "Chỉ có chủ đề". Kho mẫu nêu không có giấy phép hoặc không đúng tính năng mẫu nói thì thay bằng kho đúng, ghi vào content |
| **Chỉ có chủ đề**: một câu, một ảnh tóm tắt, không có video | Tự tìm kho GitHub nhiều sao nhất đúng chủ đề (API tìm kiếm, sắp theo sao), đọc README, viết kịch bản riêng: giải thích khái niệm bằng một tình huống đời thường, rồi giới thiệu kho đó để thử. Ảnh của người khác chỉ dùng làm chủ đề, không đưa vào video, không chép bố cục. Làm bằng giọng AI như mục "Không quay". Không có thư mục chủ đề thì tạo `<số kế tiếp>.<chủ đề>` trong thư mục kênh |

Không chắc file nào là file quay thì đối chiếu mặt với ảnh trong `anhThamChieu` của hồ sơ kênh. Nhận ra được thì làm luôn, không hỏi lại người dùng.

## Chuẩn bị

Bộ cài Xưởng Video AI đã cài sẵn phần mềm (Python, FFmpeg, Node, engine dựng, mô hình nghe lời), chép skill này vào `.claude/skills/` và `.agents/skills/`, đồng thời chép agent vào `.claude/agents/` (và giữ bản trong `assets/subagents/` của skill để Antigravity/Codex đọc trực tiếp). Luôn mở đúng thư mục Bộ Não AI hoặc Trạm ZAIOS (gọi là B). **Không tự cài gì thêm.** Thiếu phần mềm hoặc không thấy cấu hình thì báo "chưa cài Xưởng Video AI, hãy chạy lại câu lệnh cài" rồi dừng.

- **Cấu hình:** đọc `.claude/xuong-video.json` hoặc `.agents/xuong-video.json` (ưu tiên biến môi trường `XUONG_VIDEO_JSON` → `.claude/xuong-video.json` → `.agents/xuong-video.json`). Các khóa dùng: `xuong` (thư mục Xưởng), `python` (Python của bộ cài), `engine`, `whisper_model`, `goi_canh` (nhẹ hoặc đủ). Script tự đọc file này, tự thêm ffmpeg và node vào PATH.
- **Thư mục kênh = Xưởng** (Trạm ZAIOS thường là `workspace/xuong-video/`, Bộ Não Đơn Giản thường là `08_XUONG_VIDEO/`; tên thật luôn lấy từ khóa `xuong`). Trong đó: `ho-so-kenh.json`, `du-an/`, `thanh-pham/`, `anh-video-cua-toi/`, `mau-cua-toi/`, `cau-hinh/`, `tai-nguyen/canh|anh|nhac|am/`. Mọi chỗ ghi `<thư mục kênh>` hoặc `<Xưởng>` trong tài liệu này chính là Xưởng. Không tạo `du-an/` ở chỗ khác.
- **Cách chạy script** (từ B, đặt `PYTHONUTF8=1`): `"<python trong xuong-video.json>" "<thư mục skill>/scripts/<x>.py" ...`. Các ví dụ `python <x>.py` bên dưới đều hiểu là cách chạy này, không dùng `python` của máy.
- **Việc cần khóa hoặc tài khoản** (Flow, giọng nhân bản, Google...): xem `<Xưởng>/CHUAN_BI_THEM.md` trước, thiếu thì nói người dùng chuẩn bị theo file đó, không tự đoán.

0. Cần trang nhắc lời khi quay: `python nhac_loi.py <dự án>`, đọc từ `loi-thoai.txt`.
1. `ho-so-kenh.json` nằm ở Xưởng (bộ cài tạo từ `references/ho-so-kenh.mau.json`). Không thấy thì báo chưa cài Xưởng Video AI.
2. Mỗi video một thư mục: `<Xưởng>/du-an/<số>-<tên>/`.
3. **Chọn cảnh và ảnh minh họa kho chuẩn:** mở `<Xưởng>/tai-nguyen/canh/CHI_MUC.md` (video cảnh dọc 9:16, mã `CA…`) và `<Xưởng>/tai-nguyen/anh/CHI_MUC.md` (kho 838+ ảnh dọc 9:16 WebP đa ngành, mã `AN…`); cần nhìn thì xem ảnh `tai-nguyen/<canh|anh>/xem-truoc/<mã>.jpg`. Không mở lần lượt video. Tư liệu riêng của học viên ở `tai-nguyen/<canh|anh>/cua-toi/` (lưu ý ảnh `ai_tao=co` chỉ dùng minh họa ý/không khí, không giả làm khách thật hay chủ kênh thật).
4. **Chọn nhạc, tiếng:** `tai-nguyen/nhac/CHI_MUC.md`, `tai-nguyen/am/CHI_MUC.md` (cả phần "Của riêng học viên" cuối tệp). Chọn nhạc theo cột **Tâm trạng** (từ điển cố định trong `references/tu-dien-am.json`: vui, am-ap, soi-dong, tin-cay, sang-trong, thu-gian, cam-xuc, truyen-cam-hung, a-dong, thanh-tinh) và **Hợp video**; đổi bài giữa các video. Chọn tiếng theo cột **Dùng khi**. Gọi bằng mã (`NH0012`, `AM0031`, `UNH0001`). Máy tự lo phần còn lại: cắt nhạc đúng độ dài video, bắt đầu ở cột Bắt đầu, bài ngắn thì nối vòng, chỉnh to nhỏ theo giọng, đặt giây mạnh nhất của tiếng trùng lúc hình đổi. Không chỉnh dB bằng tay.
5. **Học viên thêm nhạc, tiếng của mình** ("Thêm bài nhạc / tiếng này vào kho"): làm đúng mục "Thêm nhạc, tiếng vào kho" bên dưới, không tự chép tệp vào `tai-nguyen/`.

## 8 bước

| # | Việc | Ai | Tài liệu |
|---|---|---|---|
| 1 | Bóc video mẫu, kiểm lại mọi số liệu | Claude | `references/kich-ban.md` |
| 2 | Viết kịch bản theo khuôn, kèm bảng nguồn và lời đọc | Claude, **người dùng duyệt** | `references/kich-ban.md` |
| 3 | Đối chiếu kho cảnh, nhắc tạo cảnh còn thiếu trên Flow | Claude nhắc, **người dùng tạo hoặc đồng ý cho Claude tạo** | `references/canh-tram-flow.md` |
| 4 | Quay và gửi file gốc, hoặc tạo giọng AI nếu người dùng chọn không quay | **Người dùng** quay, hoặc Claude tạo giọng và **người dùng nghe duyệt** | Mục "Chuẩn quay" trong `references/kich-ban.md`; mục "Không quay" bên dưới |
| 5 | Chọn lần nói, lập dữ liệu, dựng, tự nghiệm thu | Claude | Mục "Dựng" bên dưới |
| 6 | Làm ảnh bìa | Claude | skill `anh-bia-video` |
| 7 | Viết content đăng | Claude | `references/content-dang.md` |
| 8 | Giao đủ một thư mục | Claude, **người dùng xem và tự đăng** | Mục "Bàn giao" |

Không tự đăng lên mạng xã hội. Không tự trừ credit Flow khi người dùng chưa đồng ý số credit.

## Thêm nhạc, tiếng vào kho

Khi học viên đưa tệp nhạc, tiếng (mp3, wav, m4a, kể cả video lấy phần tiếng) và muốn dùng lại về sau. Mục đích: đồ của học viên được đặt tên, gắn nhãn, đo đạc **đúng chuẩn của kho chung**, nên máy chọn và trộn được như bài của kho, và bản cập nhật không bao giờ đè. Chạy trong thư mục `scripts/`:

1. `python them_am.py do <tệp> [<tệp> ...]`: máy đo độ dài, độ to, nhịp, điểm nhấn, đoạn dạo, chỗ im, chỗ méo; vẽ ảnh dạng sóng + phổ; in bản nháp nhãn kèm từ điển. Tệp ≥ 30 giây coi là nhạc, ngắn hơn là tiếng.
2. Mở ảnh (Read) và đọc số đo để điền mọi ô `<điền>`. Tả theo cái nghe được trên ảnh và số đo, **không theo tên tệp**: `mo_ta` (một câu), `slug` (không dấu, nối `-`, ≤ 32 ký tự, tả đúng âm thanh), `tu_khoa` (3–8 từ cả cách người dùng hay nói); nhạc: `tam_trang` 1–3 từ **trong từ điển**, `nang_luong`, `hop_video`, `doan`; tiếng: `nhom` (một nhóm trong từ điển nếu hợp), `dung_khi`. Có `canh_bao` (méo, đuôi im, chất lượng thấp) thì nói với học viên.
3. **Hỏi học viên một lượt:** nguồn ở đâu và có quyền dùng không (`giay_phep`: `cc0`, `pixabay`, `hoc-vien-tu-co` = tự làm hoặc đã mua quyền, `chua-ro`), bài có lời hát không (nhạc nền nên không lời). Không đoán giấy phép. `chua-ro` vẫn thêm được nhưng máy sẽ không cho dùng trong video đăng công khai.
4. Ghi các bản nháp đã điền vào một tệp JSON (danh sách), chạy `python them_am.py ghi <tệp.json>`: máy kiểm và in "sẽ thêm…". Có lỗi thì sửa theo dòng báo, không lách. Đưa học viên xem một dòng mỗi tệp và hỏi OK.
5. Học viên OK: `python them_am.py ghi <tệp.json> --that`. Tệp được **chép** (không di chuyển tệp gốc) vào `tai-nguyen/<nhac|am>/cua-toi/<nhom>/U…_<slug>`, ghi dòng `chu=hoc-vien`, thêm vào `CHI_MUC.md`, chỉ mục cũ cất ở `.sao-luu/`. Tệp đã có (cùng nội dung) thì báo mã cũ, không thêm lần hai. Báo học viên mã mới để gọi.

Muốn sửa nhãn một tệp đã thêm: sửa đúng dòng đó trong `chi-muc.csv` (chỉ dòng `chu=hoc-vien`), giữ từ trong từ điển. Muốn bỏ: đặt `trang_thai=an`, không xóa dòng.

## Dựng

Trong thư mục dự án cần có:

| File | Nội dung |
|---|---|
| `doan.json` | `{"nguon": [file...], "doan": [[số nguồn, từ giây, đến giây]...], "toc": 1.0}` |
| `loi.txt` | Mỗi dòng một cụm phụ đề, đúng lời đã nói, đúng chính tả tên riêng |
| `canh.json` | Danh sách cảnh, xem `references/mo-hinh-canh.md` |
| `goi-y.txt` | Tên riêng để Whisper nghe đúng, cách nhau bằng dấu phẩy |
| `nhac.txt` | Mã một bài trong `tai-nguyen/nhac/chi-muc.csv` (kho chung hoặc của học viên), đổi bài giữa các video. Bài có `giay_phep` ngoài danh sách dùng được (ví dụ `chua-ro`) hoặc không có trong chỉ mục thì `tron_am.py` chặn (luật 11) |
| `public/` | Ảnh riêng của video. Ảnh và video trang web tạo bằng `chup_web.py`, lưu ở `public/web/` |

Trình tự:

1. Tạo `doan.json` chỉ có `nguon`, chạy `python boc_loi.py <dự án>` để có các đảo tiếng trong `boc-loi-<số>.txt`.
2. So với lời đọc, chọn lần nói tốt nhất cho từng câu. Nói lại nhiều lần thì giữ lần sau cùng trọn câu, nghe riêng để chắc. Giữ nguyên tốc độ nói thật, `toc` = 1.0. Không để khoảng lặng quá 0,7 giây.
3. Ghi `doan`, `loi.txt`, `canh.json`, rồi chạy cả dây chuyền:

```bash
python dung.py "<dự án>"
```

Lệnh này dừng sau khi có `soat-tinh-*.jpg`: ảnh khung cuối từng cảnh, chưa xuất video. Xem bằng mắt: khung cắt, ô khoanh lệch, chữ tràn, thẻ đè phụ đề. Phụ đề ở khung cuối phải thuộc chính cảnh đó (`tu`, `den` đếm cụm từ 1). Bước này cũng đo khoảng lặng trong file giọng, có ✘ thì sửa giọng trước. Sửa thì `--tu canh`, ảnh ra lại trong vài chục giây. Ổn rồi mới xuất:

```bash
python dung.py "<dự án>" --tu render
```

Chạy một mạch không dừng: thêm `--het`. Giờ từng bước ghi ở `thoi-gian.csv` của dự án, dùng để so tốc độ giữa các video.

Bước cuối `nhan-dien` (`gan_nhan_dien.py`) chạy sau khi nghiệm thu đạt: gắn watermark suốt video, intro khi video dài hơn `introKhiDaiHon` (mặc định 60 giây, video ngắn phải vào thẳng móc câu) và outro, theo `nhanDien` của hồ sơ kênh. Tiếng intro, outro tự chỉnh về gần độ to của video. Ra `render/thanh-pham.mp4`, đây là file bàn giao; `ra.mp4` là bản chưa gắn, nghiệm thu và tờ soát vẫn đo trên bản này. Watermark phủ đúng khung nhãn tên kênh ở góc dưới phải (300×112, chỗ che logo Flow), nên phải là ảnh 600×224 kín khung, không để hở góc. Chỉ đổi phần nhận diện thì chạy `--tu nhan-dien`.

Sửa sau khi đã xuất: `--tu master` khi sửa đoạn cắt, `--tu phu-de` khi sửa `loi.txt`, `--tu canh` khi sửa cảnh hoặc chữ. `--den canh` để dừng sớm.

Mã thoát 2 ở bước `canh` nghĩa là thiếu clip trong `tai-nguyen/canh/`: chọn lại mã khác trong `CHI_MUC.md` (script có in gợi ý), hoặc quay lại bước 3.

Remotion lỗi bundle hoặc render, hoặc cần dựng cho đơn vị không có giấy phép Remotion: dùng skill `video-ngan-hyperframes`. Skill đó chạy cùng `canh.json` và cùng mã cảnh `assets/engine/src/MoHinh.tsx`, chỉ thay bước tạo `hinh-cam.mp4`, rồi quay lại đây từ bước `tron`. Thêm mẫu cảnh mới ở đây là bản dự phòng có luôn; sửa `MoHinh.tsx` chỉ được dùng các hàm Remotion mà `assets/engine-hf/shim/remotion.tsx` của skill đó đã có (AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame), dùng hàm khác thì thêm vào shim trong cùng lần sửa.

## Không quay: giọng AI và clip kho

Trình tự đã chạy ổn (video 07 đến 14, mỗi video 8 đến 12 phút từ mẫu đến bàn giao):

1. Bóc mẫu, kiểm từng số và từng công cụ ở nguồn gốc (`references/kich-ban.md`).
2. Viết `loi.txt` (cụm ngắn cho phụ đề) và `doc-tts.txt` (bản đọc liền hơi, giữ dấu phẩy ở chỗ chuyển ý, có thán từ ở móc câu, chỗ bất ngờ, câu kết).
3. Tạo giọng, cắt nghỉ dài, chèn nghỉ ở dấu phẩy, đo nhịp (lệnh bên dưới). Từ máy nghe nghi sai thì đo VAD trước khi tạo lại.
4. Chụp trang công khai bằng `chup_web.py`, lập `canh.json`, chạy `dung.py` để có ảnh tĩnh; sửa đến khi không còn ✘.
5. `--tu render`, nghiệm thu, xem `to-soat.jpg`.
6. Bìa, content, tờ hướng dẫn PDF, bàn giao, báo thời gian từng khâu.

Khi người dẫn chọn không quay. Bỏ `boc_loi.py`, `doan.json` chỉ cần `{"nguon": [], "giong": "<file giọng>"}`. Không dùng cảnh `nguoi*`: mở bằng `flow-chu` với clip có mặt người dẫn, kết `ket-comment` thêm `clip`. Clip kho dài 8 giây, cảnh dùng clip phải ngắn hơn 8 giây.

Tạo giọng bằng `scripts/tao_giong.py`, cấu hình ở `giongAI` trong hồ sơ. Đọc thử một đoạn gồm các từ khó, người dẫn nghe xong mới tạo cả bài:

```bash
python tao_giong.py "<dự án>" --chu "<đoạn thử>" --ra giong/thu-nghiem/thu
python tao_giong.py "<dự án>" --chu-file doc-tts.txt --ra giong/ca-bai
```

Viết bản đọc liền hơi theo mục "Giọng AI nói liền hơi" trong `references/kich-ban.md`. Sau khi tạo, cắt khoảng nghỉ dài mà không đổi tốc độ nói:

```bash
ffmpeg -i giong/ca-bai.mp3 -af "silenceremove=stop_periods=-1:stop_duration=0.25:stop_threshold=-40dB:stop_silence=0.2" -ar 48000 giong/giong-gon.wav
python nghi_dau_phay.py giong/giong-gon.wav loi.txt giong/giong-nghi.wav
python do_nhip.py giong/giong-nghi.wav
```

Tự nghe lại trước khi dựng bằng `python nghe_lai_giong.py <file giọng> <doc-tts.txt>`. Câu nào sai thì chỉ tạo lại câu đó rồi ghép, không tạo lại cả bài. Đoạn mới cắt lặng đầu bằng `-ss` cách tiếng đầu khoảng 0,08 giây, không dùng `silenceremove` ở đầu vì mất phụ âm. Đo khe nghỉ giữa các câu để tìm chỗ đọc dính, khe gần 0 giây là dính. Nghiệm thu báo khoảng lặng quá 0,7 giây thì cắt bớt trong file giọng.

Giữ nguyên từ tiếng Anh để máy tự đọc, chỉ viết lại đúng từ người dẫn nghe thấy sai. Bản đọc đã chốt nằm trong `docDung` của `references/da-chot.json`, `tao_giong.py` tự thay; từ mới bị đọc sai thì thêm vào đó, đừng chỉ sửa tay trong một bản đọc. Số viết bằng chữ; các trường hợp khác xem `references/loi-da-gap.md`. `loi.txt` vẫn ghi đúng chính tả. Máy nghe lại không bắt được lỗi phát âm vì Whisper tự sửa theo gợi ý, nên người dẫn phải nghe bản thử trước khi tạo cả bài. Nhãn AI phải bật khi đăng.

## Video giới thiệu bản thân (BNI, 30 giây hoặc 60 giây)

Câu lệnh ngắn kiểu "Dựng một video giới thiệu bản thân cho tôi theo cấu trúc BNI" là đủ. Đây không phải video kênh, nên bỏ các bước: dò trùng, đọc thử, ảnh bìa, content, tờ hướng dẫn, ghi sổ video.

**Đọc `references/bni-cong-thuc.md` trước tiên.** Đó là nguồn duy nhất của khung, gồm:
- 5 nhịp: tôi là ai → làm gì, cho ai → vì sao tin → nhờ giới thiệu ai → câu dễ nhớ + tên.
- Độ dài, máy kiểm gì, thiếu dữ liệu thì làm gì, ngành có quy định, cách đọc tên riêng.

Khung chỉ giữ mạch; lời do bạn viết cho hợp từng người. Thước đo: người lạ nghe MỘT lần nhắc lại được tên, làm gì, giúp ai. Hai người khác nhau, hay cùng một người ở hai tuần khác nhau, không được ra lời giống nhau.

Làm 6 bước, mục tiêu dưới 12 phút kể cả hỏi đáp. Tự quay giọng thì lâu hơn, tùy lúc người dùng gửi tệp.

**1. Đọc hồ sơ từ Bộ Não AI / Trạm ZAIOS (1 phút).** Đọc `<Xưởng>/BAN_DO_BO_NAO.md` đầu tiên để biết loại trạm đang mở (không chạy lời chào nạp bộ não của CLAUDE.md/AGENTS.md):
- **Đọc gì:**
  - *Trên Bộ Não Đơn Giản:* đọc `INDEX.md`, rồi các ngăn `01_`–`06_` ánh xạ trong `BAN_DO_BO_NAO.md` (`ho-so`, `san-pham`, `khach-hang`, `giong-van`, `media`). Tìm thêm bằng Grep tối đa 2 lần, hoặc `sb_search`, `sb_read` nếu có.
  - *Trên Trạm ZAIOS (2 mặt phẳng: Founder OS + OmniHub Brand Brain):* đi đúng bảng chỉ mục trong `<Xưởng>/BAN_DO_BO_NAO.md` — tra Lớp A (Founder OS qua CLI `daily find/brief/life-map`) và Lớp B (kho tri thức thương hiệu `data/omnihub/brands_knowledge/<brand_id>/brain/`; nếu có từ 2 thương hiệu trở lên thì hỏi đúng 1 câu chọn thương hiệu). Tuân thủ Zero Blind Scan, không chạm `app/`, `bin/`, `licensing/`, `runtime/`.
  - Không thấy hồ sơ thì tìm `<Xưởng>/ho-so-bni.md`.
- **Sổ BNI:** `<Xưởng>/mau-cua-toi/bni/so-bni.json`, nếu có (câu dễ nhớ, giọng, mảng đã nói, lời xin để dành `deDanh`).
  - Sổ có tuần cũ thì đây là bài tuần (`"kieu": "tuan"`), trừ khi người dùng nói làm lại video giới thiệu.
  - Sổ có `cauDeNhoDuyet` hoặc `xinDuyet` là `false` thì ở bước 2 hỏi lại cho chốt.
- **Cần có:** tên và tên hiện trên video; làm gì, cho ai; một điều thật làm người ta tin; người muốn được giới thiệu tới; giọng và xưng hô; câu dễ nhớ; liên hệ. Thiếu thì hỏi ở bước 2, hoặc xử lý theo mục 4 của công thức. Lời chỉ lấy từ hồ sơ và câu trả lời, không bịa.
- **Ảnh, video của chính họ:** tìm theo mục `media` trong `<Xưởng>/BAN_DO_BO_NAO.md` (Bộ Não Đơn Giản: ngăn `06_...`; Trạm ZAIOS: `home/assets/`, `exports/kho_anh/`, `data/omnihub/media_vault/<brand_id>/`, `workspace/*/resources/`) và `<Xưởng>/anh-video-cua-toi/`. CHÉP (không di chuyển) 1–5 tệp vào thư mục `anh/` của dự án (bước 5), đặt tên có số đầu theo vai:
  - `1-` mặt rõ (mở bài)
  - `2-` đang làm việc
  - `3-` bằng chứng (đông người, kết quả, sản phẩm)
  - `4-` cảnh gần gũi (lúc nhờ giới thiệu)
  - `5-` cảnh kết
  - Không dùng logo, ảnh chưa rõ bối cảnh hay ảnh của người khác.
  - Nhiều hơn 5 tệp thì chọn tệp rõ nhất cho mỗi vai, ảnh và video cùng vai thì chọn một.
  - Ảnh `3-` nên đúng việc trong câu chuyện; không chắc thì hỏi ở câu 3.
  - Thiếu vai nào thì máy tự dùng lại ảnh khác, cảnh kết quay về ảnh mặt.
  - Thẻ có danh sách (`viec`, `dong`) thì nhịp đó không hiện ảnh.
  - Video chỉ lấy 8 giây đầu. Video và ảnh quay ngang được giữ trọn khung, đặt trên nền mờ.
- **Thư mục kênh = Xưởng** (xem mục "Chuẩn bị"). `du-an/` chỉ nằm trong Xưởng, không tạo ngoài Xưởng.

**2. Hỏi MỘT lượt, chỉ hỏi cái còn thiếu.** Dùng mục 7 của công thức: gom trong một tin, đánh số, chữ dễ hiểu, mỗi câu một ví dụ trả lời ngắn. Người bận hoặc hồ sơ mỏng thì chỉ hỏi 3 câu. Không hỏi lại thứ hồ sơ đã có. Chờ trả lời rồi làm tiếp.
- Không rõ là giới thiệu lần đầu hay bài tuần thì mặc định giới thiệu lần đầu.
- Người dùng xin độ dài khác thì làm theo mục 1 của công thức: 60 giây làm được, 15 giây thì nói chưa làm được.
- Ý nào họ bỏ trống thì làm theo mục 4 của công thức, không bịa.

**3. Ghi hồ sơ.** Ghi các câu trả lời thành MỘT ghi chú mới (không sửa ghi chú cũ): có công cụ `sb_create` thì tạo "Ho so ca nhan BNI - <tên>" (tự vào `00-Inbox/AI/...`); không có công cụ đó thì ghi `<Xưởng>/ho-so-bni.md`. Báo họ tên ghi chú. Lần sau đọc lại ghi chú này, không hỏi lại. **Luật "chưa duyệt không ghi vào Bộ Não":** luôn ghi `<Xưởng>/ho-so-bni.md` để dựng ngay, KHÔNG tự ghi vào Bộ Não khi chưa được duyệt. Cuối bước 6, trong lúc báo kết quả, đề xuất ngắn gọn tùy loại trạm (theo `<Xưởng>/BAN_DO_BO_NAO.md`):
- *Nếu là Bộ Não Đơn Giản (có các ngăn `01_`..`06_`):* đề xuất ý nào thêm vào mục "Nhật ký bổ sung" ở cuối `01_CA_NHAN_VA_THUONG_HIEU/ho_so_founder_va_thuong_hieu.md` (kèm ngày, không xóa dòng cũ), cất video vào `06_KHO_MEDIA_VA_TAI_LIEU_GOC/video/` tên `yyyy-mm-dd_thuong-hieu_gioi-thieu-bni.mp4`, thêm 1 dòng "Sổ media" trong `INDEX.md` và 1 dòng `NHAT_KY_PHAN_LOAI.md`; người dùng gõ OK mới ghi.
- *Nếu là Trạm ZAIOS (có `ZAIOS.md`):* **tuyệt đối không tự tạo các thư mục `01_CA_NHAN...` hay `06_KHO_MEDIA...`**; giữ thành phẩm ở `<Xưởng>/thanh-pham/`, và lập phiếu đề xuất cập nhật thông tin mới vào Founder OS hoặc ngăn tri thức thương hiệu OmniHub khi người dùng duyệt OK.

**4. Viết 2–3 bản khác giọng, cho chọn (2 phút).** Theo mục 1, 3, 5, 6, 8 của công thức. Mỗi bản:
- Đi đúng mạch 5 nhịp.
- Một giọng, một cách mở khác nhau, đúng cách xưng hô của người đó.
- Đã đọc to thử và tự kiểm ba câu (tên, làm gì, giúp ai).

Gửi cả 2–3 bản trong một tin. Mỗi bản có một dòng "giọng gì" rồi lời đọc. Cùng tin đó gửi thêm:
- 2–3 câu dễ nhớ, nếu chưa có.
- Ý nào do AI gợi ý (ví dụ người muốn được giới thiệu tới), để họ xác nhận.
- Chữ nào máy có thể đọc sai.

Họ đã dặn "làm luôn" thì tự chọn bản hợp hồ sơ nhất và nói rõ đã chọn bản nào; ghi cờ chưa duyệt như mục 4 công thức. Bài tuần thì các bản khác nhau ở chuyện và lời xin, câu mở có thể giống nhau.

**4b. Chỉ khi tự quay giọng.** Gửi lời đã chốt và dặn:
- Quay điện thoại, đọc đúng lời đó, giọng nói chuyện bình thường, khoảng 25 giây cho bài 30 giây.
- Gửi tệp, tên có chữ `doc-loi`.

- Nói số chữ của lời; bài 30 giây thường 70–150 chữ, đọc dài quá thì phải quay lại.
- Cách đưa tệp vào máy: gửi Zalo cho chính mình rồi tải về trên máy tính, hoặc chép qua Google Drive. Sau đó kéo tệp vào thư mục `anh/` của dự án; nếu người dùng chỉ đưa đường dẫn tệp thì bạn chép giúp.

Ở bước 5 ghi sẵn `giongTuQuay` (tên tệp dự kiến), rồi chạy `--kiem`: máy báo ✘ chưa có tệp là đúng. Có tệp thì sửa `giongTuQuay` đúng tên thật. CHỜ có tệp rồi mới sang bước 6.

Lời đã chốt vẫn là phụ đề; bảng "Có file người dẫn tự quay" ở đầu skill (bóc lời bằng `boc_loi.py`) không áp dụng cho BNI. Người dùng đọc lệch nhiều thì bước nghiệm thu báo "đủ lời" thấp; khi đó nhờ họ đọc lại đúng lời, hoặc sửa `doc-tts.txt` và `loi.txt` theo đúng chữ họ đã nói.

**5. Ghi tệp dự án.** Thư mục `<Xưởng>/du-an/<yyyy-mm-dd>_bni-<tên không dấu>/` (ví dụ `2026-11-25_bni-nguyen-van-a`; bản 60 giây thêm đuôi `-60`). Ghi:
- `anh/`: ảnh, video đã chép ở bước 1 (và tệp giọng tự quay nếu có). Không có ảnh thì vẫn tạo `anh/` rỗng, để máy không lấy ảnh cũ trong `<Xưởng>/anh-video-cua-toi/`.
- `doc-tts.txt`: lời đọc một đoạn, đúng bản đã chọn, số viết bằng chữ. Dấu câu theo cách người đó nói, không ép dấu chấm than.
- `loi.txt`: cắt từ đúng chữ của `doc-tts.txt`, mỗi dòng ≤ 28 ký tự, không ngắt giữa từ ghép, có dấu phẩy ở chỗ chuyển ý để chèn nghỉ. Mỗi ý hiện thành thẻ thì nằm trên một dòng riêng; hai ý chung một dòng thì thẻ sau sáng trễ.
- `bni.json`: khuôn đầy đủ ở đầu `scripts/bni.py`. Các khóa:
  - `phan`: số dòng `loi.txt` của 5 nhịp.
  - `mo`: tên, tên hiện trên video. Thương hiệu là của chính người nói; đại lý thì xem mục 5 của công thức.
  - `bangChung`: 1–2 dòng ngắn.
  - `chuDe`: thẻ nhịp 2. Bài tuần thì ghi mảng tuần này. Chữ đặt theo lời của bài.
  - `xin`: thẻ nhịp 4.
  - `ghiNho`: tối đa 18 ký tự. Chữ thẻ nên tối đa 14 ký tự mỗi dòng.
  - `lienHe`: từ 2 chữ trở lên.
  - `nganh`: từ khóa đúng như trong `tai-nguyen/canh/CHI_MUC.md` (mục 9 công thức).
  - `tamTrang`: `vui`, `am-ap`, `cam-xuc`, `chuyen-nghiep`, `manh-me`, `moc-mac`, hoặc một từ của từ điển `references/tu-dien-am.json` (ví dụ `sang-trong`, `thu-gian`, `a-dong`), để chọn nhạc. Máy ưu tiên bài đủ dài cho video và đổi bài so với lần trước.
  - `doDai`: 30 hoặc 60.
  - `kieu`: `lan-dau` (mặc định) hoặc `tuan` (bài tuần BNI).
  - `docDung`: cách đọc tên riêng, viết tắt (mục 6).
  - `giongAI`: dạng `{"provider": "edge", "voice_id": "vi-VN-NamMinhNeural"}` cho nam, `vi-VN-HoaiMyNeural` cho nữ. Ghi trong `bni.json`, KHÔNG sửa `ho-so-kenh.json` của học viên.
  - `giongTuQuay`: tên tệp giọng tự quay trong `anh/`.
  - `soBni`: bản tóm tắt để ghi sổ, gồm `ten`, `chuDe`, `xin`, `cauDeNho`, `giong`, `mang`, `cauDeNhoDuyet`, `xinDuyet`, `deDanh` (mục 4 và 11 công thức).

Rồi chạy `python bni.py "<dự án>" --kiem` (vài giây). Sửa tới khi hết dòng ✘; dòng ⚠ thì tự cân nhắc theo người.

**6. Dựng và chấm bằng agent, không hỏi duyệt thêm (4–6 phút).** Giao agent `video-dung` (kèm đường dẫn dự án đã có 3 tệp ở bước 5, thư mục kênh, có ảnh hay không) dựng theo đoạn dưới; xong giao agent `video-cham-diem` chấm độc lập. Phiếu SỬA LẠI thì gửi lại `video-dung` sửa, tối đa 3 vòng. Báo người dùng: đường dẫn video, tên ghi chú hồ sơ, phiếu chấm, thời gian. Agent nằm ở `.claude/agents/` của bộ não hoặc ngay trong `assets/subagents/` của skill này. Chưa thấy agent theo tên thì đọc `assets/subagents/video-dung.md` và `assets/subagents/video-cham-diem.md` để thực hiện và chấm đúng thang.

Đoạn dựng (agent `video-dung` làm, 3–4 phút): Dự án `<Xưởng>/du-an/<yyyy-mm-dd>_bni-<tên không dấu>/`, rồi:
```bash
python bni.py "<dự án>"
```
Script tự:
- Kiểm trước như `--kiem` (danh sách chặn và nhắc ở mục 2 của công thức).
- Lấy ảnh, video trong `anh/` của dự án; không có thì lấy ở `<Xưởng>/anh-video-cua-toi/`. Ảnh tĩnh thành clip chuyển động nhẹ, video cắt 8 giây không tiếng. Mỗi tệp đặt đúng vai theo số đầu tên. Không có ảnh thì chế độ không mặt (`loai.txt` = `gioi-thieu khong-mat`): chọn cảnh kho theo `nganh` (từ khóa khớp mô tả cảnh), rồi cảnh hợp mọi nghề, cuối cùng là nền màu dịu. Không lấy cảnh có mặt người, hoạt hình, công nghệ lạc nghề.
- Chọn nhạc theo `tamTrang`, đổi bài so với tuần trước.
- Tạo giọng:
  - Có `giongTuQuay`: lấy tiếng tự quay, giữ nhịp người nói, chỉ rút khoảng lặng dài.
  - Không có: dùng `giongAI` trong `bni.json` hoặc trong hồ sơ (giọng miễn phí `edge`), đọc theo `docDung`.
  - Giọng ngoài khoảng giây của `doDai` thì dừng và báo cách sửa: giọng máy thì thêm hay bớt bao nhiêu chữ, giọng tự quay thì đọc nhanh hoặc chậm hơn rồi quay lại.
- Lập `canh.json`, chạy `dung.py --het`.
- Chép thành phẩm sang `<Xưởng>/thanh-pham/<tên dự án>.mp4` và ghi một dòng vào sổ BNI.

Xem `to-soat.jpg` rồi báo đường dẫn trong `thanh-pham/`. Kho cảnh (`tai-nguyen/canh/`) hoặc kho nhạc trống (gói nhẹ chưa đủ, hoặc bị xóa): script tự tạo nền màu dịu (NEN1–3) và dựng chỉ có giọng (in ⚠, không dừng); nhãn thương hiệu trên video luôn lấy từ `mo[1]` của `bni.json` (thương hiệu của chính người nói) cho riêng video này (ghi `kenh-rieng.json` trong dự án), không sửa `ho-so-kenh.json`. Cảnh, nhạc, tiếng do bộ cài giải nén sẵn vào `tai-nguyen/` của Xưởng; không tự tải hay giải nén thêm. Lần dựng đầu Remotion tải trình duyệt khoảng 120 MB, chậm thêm 1–2 phút là bình thường.

Luật đi kèm (máy kiểm): `loai.txt` có `gioi-thieu` thì `tao_giong.py`, `nghiem_thu.py` bỏ luật câu kết của kênh, bỏ luật bắt buộc dấu chấm than và luật vế ≥ 9 chữ (chỉ nhắc, không chặn), vẫn giữ cách đọc đúng, luật 9 và chặn xin bình luận. Cảnh cho video giới thiệu phải thật, sang, hợp người làm nghề (cảnh đời thường đẹp, thành phố Việt Nam, nền màu dịu; cảnh dự phòng đã bỏ laptop, văn phòng vì lạc nghề với tiệm bánh, spa); KHÔNG dùng hoạt hình, đồ chơi tí hon, đất sét, 3D cartoon, robot chạy băng chuyền như xe lửa (người dẫn chê 24/11/2026); `lap_canh.py` chặn clip có mô tả (cột `mo_ta` của `chi-muc.csv`) chứa "tí hon", "đất sét", "hoạt hình", "cartoon", "đồ chơi", nên thêm clip mới thì mô tả đúng kiểu đó. Tự đặt cảnh bằng tay thì nhớ cách đếm mốc trong `mo-hinh-canh.md`.

## Edit video từ file quay (câu "Edit video <tên file> cho tôi", có thể kèm "dài 30 giây")

Không hỏi duyệt từng bước. Mục tiêu bản 30 giây: khoảng 10 phút kể cả chấm. Tìm file người dùng nói (thư mục làm việc, Downloads, Desktop; trùng tên thì lấy file mới nhất và nói rõ đã lấy file nào). Câu có "30 giây", "ngắn", "reels" thì `--dai 30` (hoặc số giây họ nói); không nói độ dài thì giữ trọn lời (bỏ `--dai`). Rồi:

0. Thư mục kênh = Xưởng (đọc từ `.claude/xuong-video.json` hoặc `.agents/xuong-video.json`); thiếu cấu hình hoặc thiếu `ho-so-kenh.json` thì báo "chưa cài Xưởng Video AI, chạy lại câu lệnh cài" rồi dừng.
1. **Bước 1, nghe và chia câu (1 phút):** `python edit.py "<Xưởng>" "<file quay>" [--dai 30]`. Script tự cắt viền đen (màn ngang trong khung dọc thì đặt giữa, nền mờ), nghe lời (đoạn Whisper lạc tiếng thì tự nghe lại), BỎ ậm ừ, lần nói hỏng (cả khi có "ờ" xen giữa), chữ lặp liền ("nhân viên nhân viên"), nói lại giữa câu, lặp ở chỗ nối, câu Whisper bịa; ghi `bo-cat.txt`; chia lời thành câu đánh số trong `cau.txt` (giờ, số giây, chữ) và một `chon.json` nháp, rồi DỪNG. Lời đã nghe lưu ở `nghe.json`, chạy lại không phải nghe lại.
2. **Cảnh của chính người dùng (nếu có):** `anh-video-cua-toi` có ảnh, video (hoặc ngăn media của bộ não thì CHÉP sang đó) thì `python canh_toi.py "<dự án>"` ra mã TOI1…, ưu tiên dùng trong `minhHoa` trước clip kho.
3. **Bước 2, Claude tự soạn `chon.json` (1–2 phút, không hỏi ai), giao agent `video-dung` hoặc tự làm:** đọc `cau.txt`, ghi:
   - `tieuDe`: "DÒNG 1|DÒNG 2", mỗi dòng ≤ 14 ký tự, đúng ý người nói ở câu đầu (đọc trong `cau.txt`, không cần nghe thử riêng).
   - `doan`: các câu giữ, đúng thứ tự gốc (không đảo). Bản 30 giây (25–35 giây): câu chào hoặc móc câu nêu chủ đề → 2–3 ý chính rõ nhất (định nghĩa, ví dụ cụ thể, kết quả, con số) → câu kết trọn ý. Bỏ câu rào đón, lặp ý, bỏ dở. Chỉ lấy một khúc của câu dài thì thêm `"chu": "<chép đúng chữ khúc đó từ cau.txt>"`; khúc phải là ý trọn.
   - `minhHoa` cho 2–4 khúc (bản 30 giây: 2–3; video 1–2 phút: 3–5), chiếm khoảng 30–50% thời lượng, KHÔNG ở câu đầu và câu cuối, hai cảnh minh họa không liền nhau:
     - Câu nêu khái niệm, hình ảnh: `{"loai": "flow-chu", "ten": "<TOI1 hoặc mã clip/ảnh>", "tren": "...", "duoi": "..."}`. Trước khi chọn tư liệu kho (cho cả Edit video lẫn BNI không mặt), kiểm `<Xưởng>/xuong.json`: nếu nghề của người nói khớp 1 trong 15 ngành trong `goi_nganh_co_san` mà chưa có trong `goi_da_tai`, gợi ý ngắn 1 câu hỏi người dùng có muốn tải thêm gói ảnh & video ngành đó (~vài chục MB, dùng ngay không cần mở lại ứng dụng) hay dựng luôn bằng kho chung. Tư liệu kho chuẩn tra cả `<Xưởng>/tai-nguyen/canh/CHI_MUC.md` (video cảnh dọc 9:16, mã `CA…`) và `<Xưởng>/tai-nguyen/anh/CHI_MUC.md` (ảnh minh họa dọc 9:16 sắc nét, mã `AN…`; cần nhìn thì xem `xem-truoc/<mã>.jpg`) có `nhom`/`nganh`, mô tả khớp ĐÚNG ý câu VÀ hợp nghề người nói, mỗi tư liệu một lần; kho không có tư liệu hợp nghề thì KHÔNG nhét cảnh công nghệ lạc đề: dùng TOI hoặc thẻ đồ họa bên dưới, và báo người dùng thả 3–5 ảnh, clip ngắn cửa hàng, sản phẩm vào `anh-video-cua-toi` rồi gõ lại lệnh. Chữ ≤ 14 ký tự lấy từ lời nói ở 2 giây đầu cảnh (chữ hiện ngay khi vào cảnh). Script tự cắt cảnh clip ≤ 7,5 giây.
     - Câu liệt kê việc, bước, lợi ích: `{"loai": "danh-sach-buoc", "tren": "...", "buoc": [{"ten": "..."}...]}` tối đa 5; mục viết đúng chữ người nói để script tự đặt mốc sáng đúng lúc nói.
     - So sánh hai phía: `hai-phe`, `truoc-sau`; số liệu: `nguoi-so`; nói chuyện với AI: `khung-chat`. Trường xem `references/mo-hinh-canh.md`; thiếu `moc` thì script tự đặt. Một cảnh phủ luôn câu kế tiếp (danh sách nói qua 2 câu): thêm `"gop": 1`.
     - Mọi chữ trên cảnh (kể cả `tren`, `duoi`) chỉ lấy từ lời của khúc đã chọn, không lấy từ câu đã bỏ.
   - `sua`: chữ Whisper nghe sai → đúng, ví dụ `{"skin": "skill", "đất đỏ": "đắt đỏ"}`. Sửa ở đây, KHÔNG sửa tay `loi.txt` (số dòng và mốc cảnh phải khớp). Không thêm bớt ý; chữ nghe vô nghĩa mà không chắc thì giữ, báo người dùng giây để họ tự nghe. Tên riêng trong `sua` và `tieuDe` tự vào `goi-y.txt` để nghiệm thu nghe đúng (thêm `goiY` nếu cần).
   Rồi `python edit.py "<dự án>" --chon --het`: tự tính dòng phụ đề, mốc cảnh, thẻ tiêu đề hiện đúng lúc nói chữ tiêu đề, điểm cắt giữa khe (không cụt chữ cuối), dựng, nghiệm thu, gắn nhận diện kênh. ⚠ lệch độ dài thì thêm, bớt câu rồi chạy lại.
4. Còn ✘: lặp hoặc nói hỏng thì bỏ câu đó khỏi `chon.json` hoặc dùng `chu` cắt bớt rồi chạy lại bước 2; chữ tràn thì rút gọn chữ trong `minhHoa`. Tối đa 3 vòng. Xem `to-soat.jpg` bằng mắt.
5. Giao agent `video-cham-diem` chấm; báo người dùng đường dẫn, thời lượng, câu đã chọn và cảnh minh họa, `bo-cat.txt` tóm tắt, phiếu chấm, thời gian từng chặng.

## Luật nghiệm thu (bắt buộc)

- Chỉ bàn giao khi `nghiem_thu.py` báo ĐẠT. Còn ✘ thì tự sửa, xuất lại, chạy lại, không gửi bản lỗi.
- Sau 3 vòng vẫn còn ✘ thì báo rõ lỗi gì và đã thử gì.
- ĐẠT rồi vẫn phải tự mở `to-soat.jpg` xem bằng mắt: chữ tràn, mặt bị che, thẻ đè phụ đề, sai dấu. Watermark chỉ có trong `thanh-pham.mp4`: xem thêm vài khung của file này để chắc watermark không đè phụ đề hay thẻ.
- Không hạ ngưỡng để cho qua. Đổi thước đo thì phải thử trên một bản lỗi thật xem còn bắt được không.
- Khi báo, nói rõ phần máy chưa kiểm được: chưa nghe bằng tai, chưa xem trọn từng khung.

Các lỗi đã gặp và cách tránh: `references/loi-da-gap.md`.

## Bàn giao

Chép vào thư mục chủ đề bên trong `thanhPham` của hồ sơ kênh, cùng chỗ file quay nếu đã có thư mục đó:

- `<số>-<tên>.mp4`: video, chép từ `render/thanh-pham.mp4` (đã có watermark, intro, outro)
- `<số>-<tên>-bia.jpg`: ảnh bìa
- `<số>-<tên>-content.md`: content đăng và bảng nguồn
- `<số>-<tên>-huong-dan.pdf`: tờ hướng dẫn để link ở bình luận ghim, có liên hệ của kênh

Bản ngang 16:9, chỉ làm khi người dùng cần đăng YouTube thường hoặc chạy quảng cáo khung ngang: `python xuat_ngang.py "<dự án>"` ra `render/thanh-pham-ngang.mp4` (khung dọc giữ nguyên ở giữa, hai bên là chính video làm mờ), giao thêm `<số>-<tên>-ngang.mp4`. Không cắt khung dọc thành ngang vì sẽ mất phụ đề và thẻ.

File cũ đang mở trên máy người dùng thì không ghi đè: lưu bản mới thành `<tên>-v2.mp4`, báo họ đóng trình phát để đổi tên; bản cũ cất vào `ban-cu/`. Cùng một chủ đề có hai độ dài thì giao cả hai, ghi vào content để đăng thử so số liệu.

Ghi sổ video (bắt buộc, kể cả bản dài, bản làm lại):

```bash
python ghi_so_video.py "<thư mục kênh>" "<dự án>" --tu-khoa "Tên công cụ; tên kho; từ khóa chủ đề" --nguon "<link chính>"
```

Từ khóa ghi đủ tên riêng người dẫn có thể gõ lại sau này (tên công cụ, tên hãng, khái niệm), để lần sau `tim_trung.py` bắt được.

Rút kinh nghiệm tốc độ (bắt buộc, ngay sau ghi sổ):

```bash
python rut_kinh_nghiem.py "<dự án>" --ghi "nguyên nhân chậm nếu có"
```

Script đếm số lần làm lại (tạo giọng, vòng ảnh tĩnh, xuất), so phút cho mỗi 10 giây thành phẩm với trung vị 5 video trước, ghi `<kênh>/so-toc-do.csv`. Chuẩn: mỗi bước 1 lần. Lần nào làm lại thì ghi nguyên nhân vào `references/loi-da-gap.md`; lỗi đã có trong sổ mà vẫn lặp thì khóa bằng code, thêm bài vào `hoi_quy.py`. Mục tiêu: video sau nhanh hơn video trước cùng loại, chất lượng không giảm (nghiệm thu vẫn ĐẠT, không hạ ngưỡng nào để nhanh hơn).

Báo người dùng: đường dẫn, thời lượng, kết quả nghiệm thu, thời gian làm từng khâu, so với video trước (kết quả `rut_kinh_nghiem.py`) (`thoi-gian.csv` và giờ file), những số cần xem lại trước khi đăng, những việc chỉ họ làm được.

## Cập nhật skill

Hai cổng chặn trước khi tốn thời gian: `tao_giong.py` chặn bản đọc có vế trung bình dưới 9 chữ (máy sẽ đọc rời), nhắc khi dưới 10; `lap_canh.py` đo tiêu đề bằng phông thật, chặn chữ sẽ tràn dòng trước khi bundle.

Mỗi góp ý của người dùng hay lỗi tự sửa được thì đưa ngay vào skill: tài liệu trong `references/`, mã trong `scripts/` hoặc `assets/engine/`, hoặc thêm một bước kiểm cho máy bắt được. Ghi lỗi vào `references/loi-da-gap.md`. Chạy lại `scripts/hoi_quy.py` trong cùng lần đó.
