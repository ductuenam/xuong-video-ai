---
name: video-gioi-thieu-doanh-nghiep
description: "Làm phim ngang 16:9 dài 2–4 phút giới thiệu trường học, doanh nghiệp, phòng khám, nhà máy theo công thức \"THẬT LÀM KHUNG, AI LẤP GIỮA\": tư liệu thật của khách (logo, cổng, clip thực tế/Reels) làm khung uy tín, cảnh AI 16:9 lấp khoảng giữa kèm nhãn minh họa, giọng đọc đồng nhất, viên chương mục, chữ lớn, phụ đề tự cân 2 dòng và thẻ kết hotline. KÍCH HOẠT KHI: Người dùng muốn làm phim giới thiệu doanh nghiệp, trường học, cơ sở kinh doanh khổ ngang 16:9. KHÔNG KÍCH HOẠT KHI: Làm video dọc ngắn 9:16 người nói (dùng video-ngan-nguoi-noi / edit-video-loi-that) hoặc quay màn hình bài giảng phần mềm (dùng video-quay-khoa-hoc)."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Video giới thiệu trường học / doanh nghiệp (16:9, 2–4 phút)

> **Nguyên tắc học theo mẫu (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0004.md`):** Học phong cách thẩm mỹ, nhịp chuyển cảnh và độ thoáng bố cục của mẫu, **không bám chấp làm giống hệt 100% số cảnh hay câu chữ cứng nhắc**.

Đầu vào: tư liệu THẬT của khách (logo, ảnh cổng/mặt tiền, video Fanpage/Reels, tài liệu giới thiệu, banner tuyển dụng, địa chỉ, hotline). Đầu ra: `video-gt/<ten-du-an>/render/<ten>.mp4` 1920×1080, 2–4 phút, −14 LUFS + tờ khung + phiếu chấm.
Thời gian mục tiêu: 3–5 giờ cho video đầu (phần lớn là chờ công cụ AI tạo cảnh), 1,5–2 giờ cho video sau cùng khách. Sửa một chỗ ≤ 45 phút.

Mẫu chuẩn: bản mẫu chuẩn `references/doi-chieu-VM0004.md` — video giới thiệu một **trường mầm non song ngữ** (2:49, được chấm 10/10: "đăng lên không ai nhận ra AI") + `references/doi-chieu-VM0004.md` (từng cảnh) + `assets/mau/to-khung-mau.jpg`. Tên, logo, địa chỉ trong mẫu là của chủ trường đó, chỉ học CÁCH LÀM.

**Cốt lõi: THẬT LÀM KHUNG, AI LẤP GIỮA.** Cổng, địa chỉ, logo, bản đồ, khoảnh khắc quay thật là thứ người xem kiểm được → phải THẬT (~25–30% thời lượng là video thật, ~15% logo/cổng/bản đồ/thẻ kết). Hoạt động bên trong (lớp học, bếp, nhà máy, phòng tập…) không cần giống thật từng chi tiết → cảnh AI lấp (~55%), luôn có nhãn "Hình ảnh minh họa". Giọng trước, hình sau: mọi mốc cảnh tính từ giọng thật.

Mọi lời nói với khách: tiếng Việt, ngắn, rõ, không thuật ngữ. Chỉ hỏi khách ở 4 cửa: (1) tư liệu thật + thông tin, (2) duyệt kế hoạch + lời, (3) duyệt giọng, (4) xem bản dựng và chê chỗ nào. Ngoài 4 cửa thì tự làm.

Thư mục làm việc (nơi khách mở Claude); mọi đường dẫn dưới đây tính từ đây:
```
video-gt/<ten-du-an>/
  PHIEU.md          5 điều sống còn + nhật ký từng bước + link đoạn chat công cụ AI
  NGUON.md          bảng nguồn từng câu có số / cam kết
  loi.txt           lời từng đoạn "[s01] …"
  CANH-AI.md        danh sách cảnh AI + sổ soi từng lô
  du-an.json        kế hoạch dựng (mẫu: <goi>/mau/du-an-mau.json)
  tu-lieu/          tư liệu khách gửi (logo nền trong, ảnh cổng, banner, tài liệu)
  that/             video thật của khách (Reels, clip điện thoại)
  ai/               clip AI tải về (n01.mp4…)   giong/  sNN.mp3 → sNN.wav     render/  thành phẩm
mau-vang/           video khách đã duyệt (mẫu so cho video sau)
```
`<goi>` = thư mục cài gói (thường `~/.claude/skills/video-gioi-thieu-doanh-nghiep`). Lệnh máy: `python -X utf8 "<goi>/scripts/<tệp>.py" …`.

## Người soi (agent) — gọi ở bước nào
Gói kèm 3 agent trong `<goi>/agents/`; chép vào `~/.claude/agents/` (một lần, mở lại Claude). Gọi bằng công cụ Agent, `subagent_type` = tên agent; đưa đường dẫn `video-gt/<ten-du-an>/` + tệp cần soi. Agent chưa nạp thì gọi `general-purpose` và dặn: "Đọc và làm đúng vai trong `~/.claude/agents/<tên>.md` (không có thì `<goi>/agents/<tên>.md`)". Agent chỉ soi/chấm, không sửa; người làm sửa theo phiếu.
| Bước | Agent | Soi gì |
|---|---|---|
| 3 (lời, trước khi gửi khách duyệt) | `gioi-thieu-doanh-nghiep-cham-diem` (chế độ "lời") | mọi câu có nguồn, không bịa, mảng chưa có nói "sẽ" |
| 6 (mỗi lô cảnh AI vừa tải) | `gioi-thieu-doanh-nghiep-soi-canh-ai` | an toàn, đồng phục/trang phục, chữ bịa, mặt méo, màu giả |
| 9 (bản dựng xong) | `gioi-thieu-doanh-nghiep-soi-canh-ai` + `gioi-thieu-doanh-nghiep-cham-diem` song song | cảnh AI cỡ thật; chấm thang 10 đặt cạnh mẫu |
| 10 (trước khi giao) | `gioi-thieu-doanh-nghiep-giam-sat` | đọc 2 phiếu, mở lại lỗi, ghi lỗi mới vào sổ, quyết ĐẠT / SỬA LẠI |

## Bước 0 — Mở lại chuẩn (bắt buộc, MỖI video)
Đọc `references/bai-hoc.md`, `references/so-loi.md`, `references/bang-kiem.md`; xem bản mẫu chuẩn `references/doi-chieu-VM0004.md` + `references/doi-chieu-VM0004.md` + `assets/mau/to-khung-mau.jpg` ĐẶT CẠNH tư liệu khách (và video trong `mau-vang/` nếu có). Tạo `video-gt/<ten-du-an>/PHIEU.md`, chép vào đó **5 điều sống còn** (viết lại cho ngành của khách) TRƯỚC khi viết lời hay lệnh AI:
1. **Không trình chiếu ảnh:** ≥ 80% thời lượng là cảnh động (`do_dong.py`). Ảnh tĩnh chỉ cho cổng/phối cảnh, luôn có đẩy máy.
2. **An toàn và đúng mực trong cảnh AI = lỗi CHẶN:** trường học: trẻ không đeo balo khi vận động/trong lớp, leo/đu luôn có người lớn đứng sát, có thảm, không leo cao quá đầu người lớn. Ngành khác: đồ bảo hộ đúng nghề, vệ sinh bếp, không thao tác nguy hiểm.
3. **Trang phục và nhân vật dẫn đồng nhất:** tham chiếu chỉ gồm ảnh PHẦN ÁO (không mặt người thật, nhất là trẻ em) + logo + ảnh mốc nhân vật dẫn (nhân vật AI lấy từ cảnh đẹp nhất). Logo nhỏ ngực trái, KHÔNG chữ to trước ngực.
4. **Nói đúng nguồn:** mọi câu có số/ngày/cam kết đối chiếu tư liệu khách (`NGUON.md`). Mảng chưa mở nói "sẽ / đang từng bước hình thành". Địa chỉ đối chiếu tư liệu + bản đồ.
5. **Giọng truyền cảm, đúng vùng miền khách chọn:** một giọng cả bài; nghe tai từng đoạn, đoạn nào lệch giọng thì tạo lại riêng đoạn đó.

## Bước 1 — Kiểm máy (lần đầu mỗi máy)
`python -X utf8 "<goi>/scripts/kiem_may.py"` → tự cài thư viện Python còn thiếu (chỉ cho người dùng) và báo thiếu gì khác (ffmpeg ≥ 7, phông chữ). Cảnh AI cần tài khoản công cụ tạo video của khách (Muse qua tiện ích Claude in Chrome, hoặc Google Flow/Kling khách tự tạo rồi đặt vào `ai/`). Giọng: ElevenLabs (khách tự dán khóa vào biến môi trường `ELEVENLABS_API_KEY`, không ghi vào tệp) hoặc tệp khách tự thu/tạo.

## Bước 2 — Nhận tư liệu thật (cửa 1)
Hỏi gộp một lần: **"Anh/chị gửi em: logo (nền trong nếu có), ảnh cổng/mặt tiền, 5–20 video thật (Fanpage, Reels, điện thoại), tài liệu giới thiệu, địa chỉ chính xác, hotline/Fanpage muốn hiện ở cuối, có tuyển dụng không, giọng miền Bắc hay Nam?"**
- Xếp vào `tu-lieu/` và `that/`. Làm tờ khung từng video thật: `to_khung.py that/<tệp> --buoc 2`; ghi `that/DANH-SACH.md`: tệp, độ dài, khổ, giây đẹp, giây có chữ/sticker/mặt lạ cần tránh.
- Reels có khung trang trí/chữ: `khung_trong.py that/*.mp4` → lấy `hop` cho từng tệp.
- Chọn ảnh mốc nhân vật dẫn: chưa có thì tạo 1 cảnh AI thử, lấy khung đẹp nhất làm `tu-lieu/nhan-vat-dan.png`. Ảnh áo/đồng phục: cắt chỉ phần áo, KHÔNG mặt.

## Bước 3 — Kế hoạch + lời (cửa 2)
Theo `references/khuon-loi.md`: 9–10 đoạn, mạch mở cảm xúc → ra mắt/giới thiệu (cổng thật + chữ lớn) → vị trí → khẩu hiệu ghép 3 khung → từng mảng (viên chương) → ý chốt chữ lớn → tuyển dụng (nếu có) → thẻ kết. Viết `KICH-BAN.md` (bảng: đoạn, giây, hình THẬT/AI, lời), `loi.txt` (mỗi dòng `[sNN] lời`), `NGUON.md` (câu có số → tư liệu nào). Gọi `gioi-thieu-doanh-nghiep-cham-diem` chế độ "lời" → ĐẠT mới gửi khách. Gửi khách bảng lời duyệt. Không bịa số, không hứa thay khách.

## Bước 4 — Giọng (cửa 3)
Tạo giọng TỪNG đoạn `giong/s01.mp3`… (ElevenLabs: mô hình đa ngôn ngữ có thẻ cảm xúc [excited]/[warm]; một giọng cả bài — xem `references/giong.md`). Chạy `chuan_giong.py video-gt/<du-an>` → cắt lặng, `giong/nghe-lai.txt`. So với `loi.txt`; NGHE TAI tên riêng, tiếng Anh, số; gửi khách nghe 2–3 đoạn để duyệt giọng. Đoạn lệch giọng/đọc sai → tạo lại riêng đoạn đó.

## Bước 5 — Danh sách cảnh AI
Viết `CANH-AI.md` (mẫu `references/lenh-canh-ai.md`): mỗi cảnh một hoạt động, 8 giây, mã `n01…`, đoạn dùng. Chỉ tạo AI cho thứ KHÔNG có video thật đủ đẹp. Đếm trước: tỉ lệ thật/AI ≈ 30/55, không đoạn nào toàn AI nếu có video thật hợp.

## Bước 6 — Tạo cảnh AI theo lô
Lệnh nguyên khung trong `references/lenh-canh-ai.md` (khung NGANG 16:9, 8 s, không lời, không chữ, không biển hiệu, phim tài liệu cầm tay, màu tự nhiên, 3–6 người mỗi cảnh, luật an toàn). Gửi thử 1–2 cảnh, đúng khung ngang mới gửi lô; tối đa 6 video mỗi tin, cùng MỘT đoạn chat để công cụ nhớ luật; ghi link đoạn chat vào `PHIEU.md`. Tải về `ai/n01.mp4`… Mỗi lô vừa tải: gọi `gioi-thieu-doanh-nghiep-soi-canh-ai` → ghi sổ soi trong `CANH-AI.md`; cảnh CHẶN → làm lại đúng cảnh đó (dặn thêm điều đã sai).

## Bước 7 — Nhạc
Không tải nhạc từ Facebook/YouTube/TikTok. Khách tải 1 bài nhạc truyền cảm hứng miễn phí bản quyền (vd Mixkit, YouTube Audio Library — đọc điều khoản) đặt `nhac.mp3`. Nhạc nền tự hạ −33 LUFS dưới giọng.

## Bước 8 — Kế hoạch dựng + dựng
Viết `du-an.json` theo `assets/mau/du-an-mau.json` + `references/du-an-json.md`: mỗi đoạn lời một mục `doan` (`ma` khớp `loi.txt`), mỗi đoạn 1–3 cảnh (`ai`/`that`/`doc`/`ba`/`anh`/`ket`/`ket2`), `chuong`, `chu_lon`, `ket`. Đoạn liệt kê: mỗi cảnh 2–4 giây, KHÔNG cắt 0,2 s liên tục.
`python -X utf8 "<goi>/scripts/dung.py" video-gt/<du-an> --ten video-v1` → `render/video-v1.mp4` (card NVIDIA tự dùng; không có thì CPU 4 luồng). Dựng lại nhanh chỉ phần đổi: xóa `render/khung/NN-*.mp4` của cảnh đổi rồi chạy thêm `--dung-lai`.
Máy dựng MỘT video một lúc; máy 8 GB: đặt `GT_WHISPER=small`, đóng bớt ứng dụng.

## Bước 9 — Tự soát bằng máy rồi mắt
1. `do_dong.py render/video-v1.mp4` ≥ 80%. 2. `kiem_o_ghep.py video-gt/<du-an>` ĐẠT. 3. `to_khung.py render/video-v1.mp4 --buoc 2` → xem HẾT tờ. 4. Đo âm `ffmpeg -i render/video-v1.mp4 -af ebur128 -f null -` (−14 ±1 LUFS). 5. So `render/phu-de.txt` với `loi.txt`.
Rồi gọi `gioi-thieu-doanh-nghiep-soi-canh-ai` + `gioi-thieu-doanh-nghiep-cham-diem` song song, đặt cạnh bản mẫu chuẩn `references/doi-chieu-VM0004.md`.

## Bước 10 — Giám sát rồi giao (cửa 4)
Gọi `gioi-thieu-doanh-nghiep-giam-sat` → ĐẠT (≥ 9/10, không lỗi CHẶN, không kém mẫu) mới giao. Giao khách: video + danh sách điều máy chưa kiểm (cách đọc tên riêng, quyền nhạc) + nhắc bật nhãn "nội dung AI" khi đăng. Khách duyệt → chép vào `mau-vang/`.

## Sửa khi khách chê — sai đâu sửa đó
1. Giữ bản khách đã xem (`video-v1.mp4`), sửa sang `video-v2`.
2. Danh sách sửa = đúng lời khách; lỗi khác tự thấy thì hỏi khách có muốn sửa không.
3. Nấc nhẹ trước: đổi giây bắt đầu (`tu`) → đổi clip thật/AI khác đã có → tạo lại đúng 1 cảnh AI → thu lại đúng 1 đoạn giọng. Không làm lại hàng loạt.
4. Dựng lại, xem liền bản cũ và mới: phần không sửa phải y nguyên. Tối đa 2 vòng; quá thì tìm gốc ở khâu kế hoạch/lời.

## Vì sao làm vậy (đọc để tự phán đoán khi gặp tình huống mới)
- **Thật làm khung:** người xem (phụ huynh, khách) nhận ra ngay cổng, logo, địa chỉ sai → mất tin cả video. Bên trong lớp/nhà máy không ai so từng chi tiết → AI lấp được.
- **Reels Fanpage mờ (480–720p), có khung/sticker:** chỉ dùng làm khoảnh khắc thật — ghép 3 cột dọc (`ba`) hoặc clip dọc giữa nền mờ (`doc`); phần lớn hình là cảnh AI 16:9 nét.
- **Video AI tự làm của khách trước đó bị chê "nhìn AI quá":** trang phục sai thật, màu bão hòa, da bóng như búp bê, đám đông giống hệt nhau cười cùng lúc, chữ/biển hiệu bịa, cắt 0,2 s liên tục. → luật ít người, mỗi người một vẻ, màu tự nhiên, không chữ, mỗi cảnh 2–4 s.
- **Tả nhân vật bằng lời + 1 ảnh mốc:** viết "đúng người trong video trước" làm công cụ chèn 1–3 giây cảnh cũ vào đầu clip.
- **Lô ≤ 6 video, cùng một đoạn chat:** gửi nhiều hơn thì công cụ bỏ bớt; đoạn chat mới thì quên luật.
- **Chuyển mờ 0,33 s + lóe sáng nhẹ ở ranh giới đoạn, thẻ kết có đẩy máy:** nhịp phim giới thiệu chuyên nghiệp, không "nhảy slide".
- **Nhãn "Hình ảnh minh họa" suốt mọi cảnh AI, "Hình ảnh phối cảnh" cho ảnh dựng:** trung thực với người xem, khách không bị bắt bẻ; logo góc trên trái, nhãn góc trên phải để không đè.
- **Phụ đề lấy chữ kịch bản, giờ lấy từ máy nghe TỪNG đoạn:** nghe cả bài một lần thì lệch giờ, mất câu.
- **Clip AI ngắn hơn đoạn lời:** máy tự lùi giây bắt đầu, chậm nhẹ ≤ 1,3 lần, giữ khung cuối — không để video hụt tiếng.
- **Bộ lọc ffmpeg ghi ra tệp:** lệnh quá dài (80+ lớp chữ) làm treo.
- **Bản đồ:** không tải ô bản đồ hàng loạt (bị chặn); dùng ảnh chụp bản đồ khách gửi, đẩy máy, hoặc tự vẽ từ dữ liệu miền công cộng; không vẽ ranh giới hành chính dễ sai.

## Luật
- Không đăng bài, không đăng nhập hộ, không nhập mật khẩu, không mua gói thay khách.
- Không đưa mặt trẻ em/người thật vào công cụ AI khi chưa có đồng ý; tham chiếu trang phục chỉ phần áo.
- Không bịa số, ngày, cam kết, giải thưởng; mảng chưa có nói "sẽ".
- Nhãn "Hình ảnh minh họa" không được bỏ; khi đăng bật nhãn nội dung AI của nền tảng.
- Không dùng nhạc không rõ giấy phép; không chép nhạc của người khác vào gói hay dự án khách khác.
- Lỗi mới gặp → thêm một dòng vào `references/so-loi.md` (lỗi | vì sao | cách chặn).
