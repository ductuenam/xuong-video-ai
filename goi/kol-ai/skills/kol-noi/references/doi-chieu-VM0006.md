# Tờ so mẫu — video KOL nói mẫu (`bản mẫu chuẩn VM0006`)

> **Nguyên tắc tham chiếu phong cách & concept (kèm tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg`):** AI mở tờ lưới ảnh `assets/assets/mau/to-khung-mau.jpg` cùng bảng phân tích này để **học tinh thần thẩm mỹ, nhịp chuyển cảnh, độ thoáng của chữ, tỷ lệ khung hình và cách dẫn dắt cảm xúc** — **tuyệt đối không rập khuôn máy móc 100%** (không ép cứng số cảnh, độ dài từng câu hay bố cục y hệt mẫu khi chủ đề, ngành nghề hoặc tư liệu thật của người dùng khác mẫu).

Video mẫu là bản bộ mẫu làm bằng chính khuôn này và được chấm 10/10 (KOL AI nói với học viên một lớp học, 55,3 giây, 11 cảnh). Bản trong gói là bản nhẹ 720×1280; bản thật ra 1080×1920. Mặt KOL, tên, logo và nội dung khóa học trong video mẫu là của bản mẫu: chỉ để XEM cách làm, không dùng mặt hay tên đó cho video của anh/chị (gói tự tạo KOL riêng ở bước làm quen).
Số đo chi tiết + cái làm nên 10 điểm: `references/mau-chuan.md`. Video đầu tiên của anh/chị: mở `bản mẫu chuẩn VM0006` và video mới cạnh nhau, so từng dòng dưới đây; kém mặt nào thì sửa mặt đó trước khi giao. Từ video thứ 2: video anh/chị đã duyệt thành mẫu riêng (`mau-vang/`).

## Số đo bản mẫu
| Mặt | Bản mẫu | Cách đo |
|---|---|---|
| Khổ | dọc 9:16, 1080×1920, 30 hình/giây | `ffprobe` |
| Độ dài | 55,3 giây, 11 cảnh, mỗi cảnh 4–6,5 giây, mỗi cảnh một góc nhà | `ffprobe` |
| Độ to | −14,8 LUFS, đỉnh −2,5 dB; nhạc nằm dưới giọng rõ | ffmpeg loudnorm |
| Điểm nối | mọi chỗ cắt sau đuôi chữ 260–430 ms, không cụt chữ, không lặp chữ | `kiem_loi.py` + nghe tai |
| Thẻ chữ | bật đúng chữ đang nói, xếp chồng dưới cằm, cách cằm ≥ 30 px, không đè mắt/miệng | mắt, `assets/assets/mau/to-khung-mau.jpg` |
| Mặt | một người, cùng tóc, son, áo qua 11 cảnh | tờ so mặt |

## Từng cảnh (xem `assets/assets/mau/to-khung-mau.jpg`, mỗi ô cách nhau 5 giây)
| Cảnh | Giây | Lời (tên KOL thay bằng <KOL>) | Thẻ chữ bật |
|---|---|---|---|
| 1 | 0–5,2 | Chào cả lớp! <KOL> đây. Sau buổi học hôm trước, mọi người về làm thử được những gì rồi ạ? | "Chào cả lớp!" + "Làm được gì rồi?" |
| 2 | 5,2–10,0 | Đã có ai giao được việc đầu tiên cho con agent của mình chưa? Kể cho <KOL> nghe với. | "Giao việc đầu tiên / cho agent của mình" |
| 3 | 10,0–15,7 | <KOL> đoán là có bạn làm được ngay, cũng có bạn gõ mãi mà nó vẫn làm sai, đúng không? | "Làm được ngay ▲" (xanh) + "Gõ mãi vẫn sai ▼" |
| 4 | 15,7–19,9 | Bí quyết nhỏ thôi: cứ coi agent như một người nhân viên mới của mình. | "AGENT = NHÂN VIÊN MỚI" |
| 5 | 19,9–24,3 | Giao việc thì nói rõ ràng, tự nhiên như đang nói chuyện với một nhân viên thật. | "Nói rõ ràng" + "Tự nhiên như người thật" |
| 6 | 24,3–30,1 | Muốn làm gì, làm cho ai, xong thì trông như thế nào. Nói đủ ba ý đó là nó hiểu. | cảnh liệt kê: 3 ô bật lần lượt, phụ đề ẩn khi 3 ô hiện |
| 7 | 30,1–36,6 | Nó làm chưa đúng? Đừng bỏ cuộc nhá. Chỉ ra chỗ sai, rồi dạy lại nó một lần. | "Làm chưa đúng?" + "SAI? DẠY LẠI!" |
| 8 | 36,6–41,9 | Lần sau nó nhớ, làm càng lúc càng giỏi, y như nhân viên mới được kèm cặp vậy. | "Lần sau nó nhớ" + "Agent giỏi dần ▲▲▲" |
| 9 | 41,9–46,2 | Mà nói nhỏ nhá, video mọi người đang xem cũng do nhân viên AI làm ra đấy. | "Làm bởi nhân viên AI" (câu bất ngờ nhỏ) |
| 10 | 46,2–52,9 | Cả lớp bình luận ngay bên dưới nhé: mình đã làm được gì, đang vướng ở đâu… | "BÌNH LUẬN BÊN DƯỚI ▼ ▼ ▼" (kêu gọi) |
| 11 | 52,9–55,3 | Hẹn gặp cả lớp buổi sau nhá! | "Hẹn gặp buổi sau!" |

Mạch: chào + hỏi → lỗi hay gặp → bí quyết → 3 ý → khi sai thì sao → kết quả → câu bất ngờ nhỏ → kêu gọi bình luận → hẹn video sau. Video của anh/chị đổi nội dung theo ngành nhưng giữ mạch, nhịp đổi cảnh 4–6 giây và cách bật thẻ chữ như trên.

## Còn kém ở bản mẫu (làm tốt hơn nếu được)
- Cuối vài cảnh còn ~0,3–0,4 giây cười/đứng im sau chữ cuối: lệnh Muse mới "sau chữ cuối KHÔNG cười, nói liền, đầu giữ yên khi ngừng" là hết.
