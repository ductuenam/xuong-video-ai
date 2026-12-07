---
name: cap-nhat-xuong
description: "Đồng bộ, cập nhật Xưởng Video AI lên bản mới nhất và dọn rác tạm / dự án video cũ an toàn, luôn cho học viên xem trước và hỏi OK. Không có gì mới thì báo ngay; có mã/skill mới thì thay mã, có cảnh/nhạc/tiếng mới thì chỉ tải phần bổ sung và tự đặt đúng chỗ. Không bao giờ xóa video, ảnh, mẫu, cảnh riêng của học viên; tệp gốc học viên đã sửa được cất sao lưu. Dọn bộ cài cũ ngày 24/11 hoặc dọn dự án cũ vào Thùng rác nếu học viên đồng ý. Dùng khi học viên gõ \"/cap-nhat-xuong\", \"đồng bộ tài nguyên video\", \"đồng bộ video\", \"đồng bộ xưởng\", \"cập nhật xưởng\", \"cập nhật Xưởng Video AI\", \"tải tài nguyên mới\", \"xưởng có gì mới\", \"có bản mới chưa\", \"dọn bản cũ\", \"cài lại xưởng\", \"dọn rác tạm video\", \"dọn dự án video cũ\", \"giải phóng ổ đĩa video\"."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Đồng bộ & Cập nhật Xưởng Video AI

Học viên chỉ cần nhắn một câu (ví dụ **"đồng bộ tài nguyên video"** hoặc **`/cap-nhat-xuong`**). Bạn (AI — Claude hoặc Antigravity) làm hết, báo lại bằng tiếng Việt dễ hiểu, ngắn gọn. **Mọi thay đổi đều hỏi OK trước.**

## Lệnh cài (gọi tắt là LỆNH)

Chạy ngay trong thư mục đang mở (gốc Trạm ZAIOS hoặc Bộ Não AI), chạy nền và chờ xong, không chạy lại giữa chừng:
- Windows, công cụ PowerShell: `powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai.ps1 | iex"`
- Windows, công cụ Bash: cùng lệnh trên.
- Mac: `curl -fsSL https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai.sh | bash`

Đặt biến cho LỆNH (biến chỉ có hiệu lực trong đúng lần chạy đó):
- PowerShell: `$env:XUONG_XEM='1'; ` đặt trước LỆNH. Lần chạy sau ở cửa sổ mới, biến không còn.
- Bash (Windows hoặc Mac): `XUONG_XEM=1 ` đặt trước `powershell ...`; Mac: `curl ... | XUONG_XEM=1 bash`.

- Biến thêm cho Trạm ZAIOS (chỉ đặt khi học viên đã đồng ý): `XUONG_BO_NAO_CU=<đường dẫn>` (chọn bộ não cũ để chuyển đồ sang), `XUONG_BO_QUA_BO_NAO_CU=1` (không chuyển gì), `XUONG_TAT_BO_NAO_CU=1` (tắt xưởng ở bộ não cũ sau khi đã chuyển).

## Các bước

1. Kiểm thư mục đang mở là **Bộ Não AI** (có `INDEX.md` và ngăn `01_...`) **hoặc Trạm ZAIOS** (có `ZAIOS.md` và thư mục `data/` hoặc `workspace/`). Không phải cả hai thì dừng, nhắc mở đúng thư mục Bộ Não AI hoặc thư mục gốc Trạm ZAIOS rồi gõ lại. **Riêng nếu phát hiện `workspace/xuong-video/xuong.json` hoặc `.claude/xuong-video.json` có `"che_do": "tram-so-0"`** thì dừng ngay không chạy LỆNH tải từ mạng (đây là Trạm gốc số 0 nơi xuất bản; nếu Chủ trạm muốn đóng gói phát hành kho cho học viên thì chuyển sang skill `quan-tri-dong-goi-xuong-video`).
2. **Xem trước:** chạy LỆNH với `XUONG_XEM=1`. Lệnh in khối `XEM TRƯỚC`, không thay đổi gì.
   - Có `ĐÃ LÀ BẢN MỚI NHẤT` và không có mục "Bản cũ": báo một câu "Xưởng đang là bản mới nhất (bản …), không cần làm gì." Xong.
   - Có bản mới: kể ngắn cho học viên: bản đang có → bản mới, **có gì mới** (từng ý một dòng), sẽ tải khoảng bao nhiêu MB, tệp gốc nào học viên đã sửa sẽ được cất sao lưu, những gì giữ nguyên. Hỏi: **"Cập nhật nhé?"**
2b. **Trạm ZAIOS có bộ não cũ** (xem trước hoặc kết quả có khối `Bộ não cũ`): nói cho học viên biết bộ não cũ nào đã cài xưởng, rằng đồ của họ (dự án, thành phẩm, ảnh riêng, cấu hình, hồ sơ kênh, kho tài nguyên) sẽ được **chép** sang, bộ não cũ **giữ nguyên**, không tải lại kho tài nguyên. Có nhiều bộ não thì **hỏi học viên bộ nào đang dùng chính**, rồi chạy lại với `XUONG_BO_NAO_CU=<đường dẫn>`. Học viên không muốn chuyển: `XUONG_BO_QUA_BO_NAO_CU=1`. Chỉ khi học viên **đồng ý rõ** tắt xưởng cũ mới chạy thêm `XUONG_TAT_BO_NAO_CU=1` (skill/agent xưởng cũ vào Thùng rác, dữ liệu cũ giữ nguyên).
3. Học viên OK → chạy LỆNH **không** có `XUONG_XEM`. Đọc kết quả:
   - `ĐÃ CẬP NHẬT`: chép lại "Có gì mới" bằng lời dễ hiểu. Nhắc **đóng hẳn Claude / Antigravity rồi mở lại ở thư mục gốc Trạm ZAIOS (hoặc bộ não)** để nạp đầy đủ skill mới. Trên Trạm ZAIOS kỹ năng xưởng nằm ở `home/skills/` (hiện ở màn Quy Trình, nhóm Marketing & Traffic); kỹ năng hay vai của trạm trùng tên được giữ nguyên, bộ cài báo `⚠`, không ghi đè.
   - Dòng `⚠`: giải thích ngắn, làm theo dòng đó; hỏi học viên trước khi xóa hay chuyển thứ gì.
   - Dòng `DỪNG`: làm đúng hướng dẫn trong đó (ví dụ ổ đầy: chỉ học viên dọn ổ). Không tự sửa tệp của xưởng.
4. **Bản cũ 24/11** (khối `PHÁT HIỆN BẢN CŨ` hoặc mục "Bản cũ" trong xem trước): đọc danh sách cho học viên bằng lời dễ hiểu: video, ảnh, hồ sơ, cấu hình KOL của họ sẽ được **chép giữ vào xưởng mới và kiểm đủ trước**, phần còn lại của bản cũ vào **Thùng rác** (lấy lại được), giải phóng bao nhiêu GB; phần mềm đã cài giữ nguyên để dùng lại. Hỏi riêng: **"Dọn bản cũ nhé?"** OK thì chạy LỆNH với `XUONG_DON_BAN_CU=1` (cách đặt biến như `XUONG_XEM`). Báo lại các dòng `✔`; nhắc đóng và mở lại Claude. Không OK thì thôi, xưởng mới vẫn chạy.
5. Học viên nói **"cài lại xưởng"** (xưởng hỏng): xem trước như bước 2, OK thì chạy LỆNH với `XUONG_CAI_LAI=1` (chạy đủ các bước sửa máy, vẫn giữ đồ học viên, không tải lại tài nguyên đã có).
6. Học viên nói **"dọn rác tạm video"**: kiểm tra thư mục tạm `%TEMP%\video-ngan\` (Windows) hoặc `/tmp/video-ngan/` (Mac) — chỉ xóa phần sót lại trong đúng thư mục `video-ngan` (không đụng phần mềm khác) rồi báo gọn đã giải phóng bao nhiêu MB.
7. Học viên nói **"dọn dự án video cũ"** (hoặc *"ổ đầy"*): liệt kê các thư mục trong `<Xưởng>/du-an/` kèm ngày tạo và dung lượng (gợi ý các thư mục cũ hơn 30 ngày), khẳng định **giữ nguyên 100% video thành phẩm trong `<Xưởng>/thanh-pham/`**, hỏi học viên chọn & xác nhận **OK** rồi mới **chuyển vào Thùng rác** (tuyệt đối không xóa vĩnh viễn).
8. Học viên nói **"xem kho ngành"** / **"có gói tài nguyên ngành nào"**: chạy LỆNH với biến `XUONG_XEM_NGANH=1`, trình bày danh sách các gói ngành bằng tiếng Việt dễ hiểu (tên ngành, số ảnh/cảnh, dung lượng, trạng thái đã tải hay chưa).
9. Học viên nói **"tải gói ngành `<tên>`"** (hoặc đồng ý khi AI chủ động gợi ý gói ngành lúc bắt đầu làm video): đối chiếu mã ngành trong `xuong.json › goi_nganh_co_san` (hoặc bước 8), báo dung lượng tải (thường 2–44 MB tùy ngành; riêng gói `cong-nghe-ai` khoảng 485 MB) và hỏi **OK**, rồi chạy LỆNH với biến `XUONG_THEM_NGANH=<ma-nganh>`. **Lưu ý mượt mà:** khi chỉ tải thêm gói tài nguyên ngành (không đổi skill), học viên **không cần đóng/mở lại ứng dụng** — AI đọc lại `tai-nguyen/anh/CHI_MUC.md` & `tai-nguyen/canh/CHI_MUC.md` và làm tiếp video ngay trong cuộc trò chuyện! Từ lần sau khi học viên nhắn **"đồng bộ tài nguyên video"**, hệ thống sẽ **tự động cập nhật đúng gói chung và các gói ngành máy đã tải**, không tải thừa gói ngành khác.

## Luật

- Không tự xóa, chuyển hay sửa: video trong `du-an/`, `thanh-pham/`; `anh-video-cua-toi/`; `mau-cua-toi/`; mọi thứ có `cua-toi`; dòng chỉ mục của học viên; các ngăn khác của bộ não. Bộ cài đã giữ những thứ này; bạn không tự dọn thêm.
- Không tải gì ngoài LỆNH, không cài thêm phần mềm khác, không gỡ phần mềm đã có.
- Trạm ZAIOS: không ghi `CLAUDE.md`, `AGENTS.md`, `ZAIOS.md`, cài đặt, hooks, vai của trạm. Đồ riêng của học viên để ở `workspace/xuong-video/` hoặc `home/skills/<skill>/` (thư mục `.claude/skills`, `.agents/skills` do trạm tự sinh lại).
- Mạng đứt giữa chừng: gõ lại, bộ cài tải tiếp phần còn thiếu.
- Muốn lấy lại tệp đã cất: `<Xưởng>/.sao-luu/<ngày giờ>/` (tệp gốc đã sửa) hoặc Thùng rác (bản cũ đã dọn); nhật ký ở `<Xưởng>/NHAT_KY_DON_BAN_CU.md`.
