---
name: kol-noi
description: "Làm video dọc 9:16 dài 45–60 giây với nhân vật đại diện KOL AI / Trợ giảng AI nói chuyện trực tiếp vào ống kính qua 10–12 góc bối cảnh, tự động cắt lặng vlog, đo đáy cằm bằng YuNet để bật thẻ chữ xếp chồng dưới cằm đúng chữ đang nói, phụ đề từ khóa vàng và nhạc nền. KÍCH HOẠT KHI: Người dùng muốn làm video KOL AI nói chia sẻ kiến thức đa ngành, chăm sóc học viên/khách hàng, giới thiệu dịch vụ/khóa học bằng người dẫn ảo trên Muse. KHÔNG KÍCH HOẠT KHI: Có người thật quay hoặc chỉ dùng đồ họa không mặt người (dùng video-ngan-nguoi-noi / video-chia-se-kien-thuc), KOL mặc thử quần áo (dùng kol-ban-quan-ao / kol-mac-thu-mot-khung) hoặc review khu nghỉ dưỡng/địa danh (dùng kol-review-nghi-duong)."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Video KOL AI nói (kol-noi)

> **Tham chiếu phong cách & concept (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0006.md`):** Mở tờ lưới ảnh mẫu đi kèm để học tinh thần bố cục, độ thoáng chữ, ánh sáng và nhịp dựng; **linh hoạt điều chỉnh theo nội dung và tư liệu thật của người dùng, không rập khuôn máy móc 100%**.

Đầu vào: một câu ý tưởng của khách. Đầu ra: thư mục `video-kol/<ten-du-an>/render/` có `video.mp4` 1080×1920 50–60 giây, tờ soát, phiếu nghe.
Thời gian mục tiêu: 40–60 phút cho một video (phần lớn là chờ Muse tạo clip; lần đầu thêm ~15 phút tạo KOL).

Mọi lời nói với khách: tiếng Việt, ngắn, rõ, không thuật ngữ. Chỉ hỏi khách ở 4 cửa: (1) KOL, (2) ý tưởng + giọng, (3) duyệt mặt KOL mới, (4) duyệt kịch bản. Ngoài 4 cửa thì tự làm, không hỏi.

Thư mục làm việc của khách (nơi khách mở Claude), mọi đường dẫn dưới đây tính từ đây:
```
kol/                       hồ sơ KOL, dùng lại mọi video (references/tao-kol.md)
video-kol/<ten-du-an>/     một video: PHIEU.md, KICH-BAN.md, canh.json, du-an.json, tu-khoa.json, khung/, clip-ve/, canh/, render/
mau-vang/                  video khách đã duyệt (mẫu so cho video sau)
```
`<goi>` = thư mục cài gói này (thường `~/.claude/skills/kol-noi`). Lệnh máy chạy dạng `python -X utf8 "<goi>/scripts/<tệp>.py" …`.

## Người soi (agent) — gọi ở bước nào
Gói kèm 4 agent trong `assets/subagents/`; chép chúng vào `~/.claude/agents/` (một lần, mở lại Claude) để Claude nạp sẵn. Gọi bằng công cụ Agent, `subagent_type` = tên agent; đưa đường dẫn thư mục làm việc + `video-kol/<ten-du-an>/` + tệp cần soi. Agent nào chưa nạp (không có trong danh sách agent) thì gọi `general-purpose` và dặn: "Đọc và làm đúng vai trong `~/.claude/agents/<tên>.md` (không có thì `assets/subagents/<tên>.md`)". Agent chỉ soi/chấm, không sửa video; người làm sửa theo phiếu.
| Bước | Agent | Soi gì |
|---|---|---|
| 4 (trước khi gửi khách duyệt) và 6 (trước khi gửi Muse) | `kol-noi-soi-loi` | kịch bản `canh.json` + tệp lệnh |
| 5 (ảnh khung đầu, trước khi tạo clip) | `kol-noi-soi-mat` | từng khung đầu cạnh `kol/anh-mat/chinh.png` |
| 7 (clip vừa tải) | `kol-noi-soi-mat` + `kol-noi-soi-loi` song song, rồi `kol-noi-giam-sat` | mặt, lời, tốc độ, cụt chữ, cười cuối từng clip; giám sát quyết chọn/tạo lại |
| 9 (bản dựng xong) | `kol-noi-soi-mat`, `kol-noi-soi-loi`, `kol-noi-cham-so-mau` gọi song song | tờ so mặt, lời/giọng, đặt cạnh mẫu |
| 10 (trước khi giao) | `kol-noi-giam-sat` | đọc 3 phiếu, mở lại lỗi, ghi lỗi mới vào `references/so-loi.md` + `references/bai-hoc.md`, quyết ĐẠT / SỬA LẠI |

## Bước 0 — Mở lại chuẩn (bắt buộc, MỖI video)
Đọc `references/bai-hoc.md`, `references/bang-kiem.md`, `references/so-loi.md`, `references/mau-chuan.md`, xem bản mẫu chuẩn `references/doi-chieu-VM0006.md` + `references/doi-chieu-VM0006.md` (video mẫu 10 điểm và từng cảnh; mặt/tên/logo trong đó là của bản mẫu, chỉ học cách làm), và video trong `mau-vang/` nếu khách đã duyệt video trước. Tạo `video-kol/<ten-du-an>/PHIEU.md`, chép vào đó **5 điều sống còn** dưới đây TRƯỚC khi tạo bất cứ gì:
1. **Một người:** mỗi clip CHỈ 1 ảnh = khung đầu của cảnh; khung đầu tạo từ ảnh mặt chính; mọi cảnh cùng một người.
2. **Lời đúng và tự nhiên:** viết như người thật nói; không phiên âm trong lệnh; máy so lời từng clip ĐẠT.
3. **Một giọng, đúng vùng miền:** mọi cảnh tạo trong MỘT đoạn chat Muse đã ra đúng giọng; nghe tai từng clip.
4. **Nhịp gọn, không cười cuối:** ~5 chữ/giây; sau chữ cuối môi khép, không cười; video 50–60 giây.
5. **Sai đâu sửa đó:** giữ bản khách đã xem, chỉ thay clip cảnh lỗi rồi dựng lại.

## Bước 1 — Kiểm máy (lần đầu mỗi máy)
`python -X utf8 "<goi>/scripts/kiem_may.py"` → tự cài thư viện Python còn thiếu (chỉ cho người dùng, không cần quản trị) và báo thiếu gì khác. Thiếu ffmpeg: nhờ khách chạy `winget install Gyan.FFmpeg` rồi mở lại Claude. Chưa có Claude in Chrome: nhờ khách cài tiện ích trong Chrome và đăng nhập muse.ai. Lần nghe lời đầu tiên máy tải mô hình nghe tiếng Việt (~1,5 GB, một lần).

## Bước 2 — Làm quen KOL (cửa 1, cửa 3)
Có `kol/KOL.md` rồi → hỏi "Dùng KOL <tên> như lần trước nhé?" và sang bước 3.
Chưa có → hỏi đúng một câu: **"Anh/chị đã có KOL (người dẫn AI) riêng chưa? Có thì gửi em 1–3 ảnh mặt rõ; chưa có thì em tạo một KOL mới cho anh/chị chọn."**
- **Có:** làm theo `references/tao-kol.md` mục A rồi C.
- **Chưa:** `references/tao-kol.md` mục B (Muse tạo 3 mặt, khách chọn 1) rồi C (tạo 3 góc chính–trái–phải, khách duyệt, khóa mặt). CHƯA có câu khách duyệt mặt thì KHÔNG làm tiếp.
Ghi `kol/KOL.md`: tên, mô tả mặt, tóc, màu son, MỘT bộ đồ xuyên suốt, giọng, ngày duyệt.

## Bước 3 — Ý tưởng và giọng (cửa 2)
Hỏi gộp một lần (bỏ phần khách đã nói): **"Video nói về gì, cho ai xem, muốn người xem làm gì sau khi xem (bình luận, nhắn tin, mua…)? Giọng KOL miền Bắc hay miền Nam?"** Không rõ giọng thì mặc định Bắc. Ghi `du-an.json` (mẫu `assets/mau/du-an-mau.json`): `ten_kol`, `giong` (`bac`/`nam`), `nhac`, `logo` (logo của khách nếu khách gửi, không thì để trống).

## Bước 4 — Kịch bản (cửa 4)
Viết `KICH-BAN.md` (bảng: cảnh, bối cảnh, động tác, lời, thẻ chữ) và `canh.json` theo `assets/mau/canh-mau.json` + `references/khuon-loi.md`:
- 10–12 cảnh, mỗi cảnh một vế trọn ý ≤ 24 chữ; mạch: chào + hỏi → lỗi hay gặp → bí quyết → 3 ý (cảnh liệt kê 3 ô) → khi sai thì sao → kết quả → câu bất ngờ nhỏ → kêu gọi → hẹn video sau.
- Mỗi cảnh 1–2 thẻ chữ nhấn đúng chữ khóa; `luc` là cụm có thật trong lời. `tu-khoa.json`: 5–8 từ tô vàng.
- Chạy `kiem_loi.py loi video-kol/<du-an>` → phải ĐẠT. Đọc to từng câu trong đầu; câu nào nghe như AI thì viết lại.
- Gửi khách bảng lời (chỉ cột Lời) duyệt. Không bịa thông tin sản phẩm/dịch vụ khách không đưa.

## Bước 5 — Ảnh khung đầu (mỗi cảnh một ảnh)
Lệnh mẫu: `references/lenh-muse.md` mục "Lệnh ảnh khung đầu"; đính ĐÚNG 1 ảnh `kol/anh-mat/chinh.png`; mỗi cảnh một góc nhà khác, cùng bộ đồ. Cách lái Muse và tải ảnh gốc (1152×2048 qua cửa sổ xem trước, không lấy ảnh thu nhỏ): `references/muse.md`. Lưu `khung/c01.png`… Soi từng ảnh cỡ thật cạnh ảnh mặt chính: mặt khác, gầy đi, son đổi, màn hình có chữ giả → làm lại ảnh đó, KHÔNG tạo clip.

## Bước 6 — Clip Muse
Viết lệnh theo khung trong `references/lenh-muse.md` (câu giọng theo `giong`), lưu `lenh-01.txt`…, chạy `kiem_loi.py lenh <tệp> --giong bac|nam` → ĐẠT mới gửi. Mỗi lượt tối đa 3 cảnh × 2 bản. **Lượt đầu chỉ gửi cảnh 1**, tải về, NGHE: đúng vùng miền thì làm mọi cảnh còn lại trong CHÍNH đoạn chat đó; sai thì mở đoạn chat mới thử lại. Clip tải về `clip-ve/`.

## Bước 7 — Chọn clip
`kiem_loi.py clip video-kol/<du-an> --thu-muc clip-ve` → `CHON-CLIP.md` (nhận cảnh theo lời, khớp %, chữ/giây, lặp chữ, nói xong trước 8,5 s). Mỗi cảnh chọn bản ĐẠT máy VÀ nghe tai đúng giọng, mắt không nhắm, mặt đúng. Chép bản chọn thành `canh/c01-noi.mp4`… Chạy lại `kiem_loi.py clip video-kol/<du-an>` (thư mục canh/) → ĐẠT. Muse nói thừa thì đặt `tu_giay`/`bo`/`toi_giay` trong canh.json (và xóa chữ đã cắt khỏi `loi`). Cảnh không bản nào đạt → tạo lại đúng cảnh đó.

## Bước 8 — Nhạc
Không tải nhạc từ Facebook, YouTube, TikTok. Hướng dẫn khách tải 1 bài nhạc nhẹ miễn phí bản quyền (vd Mixkit: mixkit.co/free-stock-music, mục nhạc nhẹ/vui) đặt tên `nhac.mp3` trong thư mục dự án. Không có nhạc vẫn dựng được (khi đăng chọn nhạc trong ứng dụng).

## Bước 9 — Dựng + tự soát (MỘT việc dựng mỗi lúc)
`python -X utf8 "<goi>/scripts/dung_va_soat.py" video-kol/<du-an>` → `render/video.mp4`, `soat.jpg`, `to-so-mat.jpg`, `noi/`, `PHIEU-NGHE.md`. Máy có card NVIDIA tự dùng card; không có thì CPU 2 luồng. Máy 8 GB RAM: đóng bớt tab Chrome khi dựng; vẫn thiếu RAM thì đặt biến `KOL_WHISPER=small`.
Mã 1 → đọc dòng ✘/⚠, sửa đúng chỗ, dựng lại. Sau khi ĐẠT máy, làm 3 việc bằng mắt/tai theo `references/bang-kiem.md` mục C (tờ so mặt, điểm nối ⚠, phiếu nghe) và đặt cạnh mẫu chuẩn.

## Bước 10 — Tự chấm rồi giao
Chấm theo thang 10 trong `references/bang-kiem.md` (sàn 8,5, không lỗi CHẶN). Giao khách: `render/video.mp4` + gợi ý chú thích + nhắc **bật nhãn "nội dung AI" của nền tảng khi đăng**. Khách duyệt → chép video vào `mau-vang/` (mẫu so cho video sau).

## Sửa khi khách chê — sai đâu sửa đó
1. Giữ nguyên bản khách đã xem (đổi tên `video-v1.mp4`, giữ `canh/` và `canh.json`).
2. Danh sách sửa = đúng lời khách; lỗi khác tự thấy thì hỏi khách có muốn sửa không.
3. Sửa theo nấc nhẹ trước: cắt bớt (`tu_giay`/`bo`/`toi_giay`) → thay bản dự phòng của đúng cảnh đó → tạo lại đúng 1 cảnh (cùng đoạn chat Muse, cùng khung đầu). Không tạo lại hàng loạt.
4. Dựng lại, xem liền bản cũ và bản mới: phần không sửa phải y nguyên. Tối đa 2 vòng sửa; quá thì báo khách và đề xuất sửa từ khâu kịch bản.

## Vì sao làm vậy (đọc để tự phán đoán khi gặp tình huống mới)
- **Mỗi clip chỉ 1 ảnh khung đầu:** đính thêm ảnh mặt làm Muse trộn hai mặt, độ giống tụt rõ. Mặt đã nằm sẵn trong khung đầu nên không cần ảnh thứ hai.
- **Mỗi cảnh một bối cảnh khác:** đổi bối cảnh mỗi 4–6 giây giữ chân người xem như vlog thật, và che được việc mỗi clip Muse chỉ dài 10 giây.
- **Mỗi cảnh ≤ 24 chữ, nói xong trước giây 8,5:** clip Muse dài 10 giây; nói tràn thì cụt chữ, phải tạo lại.
- **2 bản mỗi cảnh:** mỗi lần tạo là bốc thăm (mắt, giọng, chữ); có bản dự phòng thì ít phải tạo lại.
- **Một đoạn chat Muse cho cả video:** giọng gắn theo đoạn chat; ghi vùng miền trong lệnh không đủ giữ giọng.
- **Không phiên âm trong lệnh:** Muse đọc luôn phần hướng dẫn phát âm thành lời.
- **Không cười cuối cảnh, cắt 0,40 s sau chữ cuối:** cười mặc định nhìn rất máy; cắt sát hơn thì rơi vào giữa động tác đầu → giật; dư 0,40 s là điểm cân bằng đã thử.
- **Bỏ khoảng lặng giữa câu nhưng khúc sau phóng 1,04:** chỗ nối trông như vlog cắt thật thay vì nhảy hình.
- **Thẻ chữ xếp chồng dưới cằm, ở tới hết cảnh:** thẻ thay nhau làm mất chữ; thẻ chạm cằm che miệng — máy đo đáy mặt từng 0,4 s để đặt thẻ.
- **Phụ đề dùng chữ kịch bản, giờ lấy từ máy nghe:** máy nghe hay sai từ tiếng Anh/tên riêng, nhưng giờ chữ thì đúng.
- **Nghe tai vùng miền:** máy không đo chắc được giọng Bắc/Nam; một clip lệch giọng là người xem nhận ra ngay.
- **Sai đâu sửa đó:** làm lại cả video là bốc thăm lại mọi cảnh — bản sau thường kém bản đầu và tốn gấp nhiều lần.
- **Không đứng im/cười cuối cảnh, video ≤ 60 s:** nhịp gọn là thứ phân biệt video "hay" với video "AI đọc".

## Luật
- Không đăng bài, không đăng nhập hộ, không nhập mật khẩu, không mua gói Muse thay khách.
- Không dùng mặt người thật khi chưa có đồng ý; không mặt người nổi tiếng; nhãn "nhân vật AI" luôn có trong video (dung.py tự gắn, không bỏ).
- Không khớp môi, không thay mặt, không vá mặt bằng phần mềm trên máy: mặt sai thì tạo lại clip.
- Không dùng nhạc không rõ giấy phép.
- Lỗi mới gặp → thêm một dòng vào `references/so-loi.md` (lỗi | vì sao | cách chặn) để video sau không lặp.
