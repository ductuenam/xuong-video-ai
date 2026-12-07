# Bộ cài một câu lệnh

## Câu học viên dán vào Claude

Học viên chưa có Bộ Não AI thì tạo trước bằng câu ở `docs/MUC_TIEU.md` mục 2, bước 1 (kho `ductuenam/bo-nao-ai-khoi-dong`).

Mở **Claude** (thẻ Code, **This computer**) hoặc **Antigravity** **đúng thư mục gốc Trạm ZAIOS** (hoặc thư mục Bộ Não AI), dán nguyên đoạn sau. **Câu lệnh này đúng cho mọi khách, dù trước đây đã từng cài xưởng ở Bộ Não AI hay chưa**; câu cũ vẫn chạy được (bộ cài không đọc câu chữ).

```
Cài Xưởng Video AI vào **thư mục này** (gốc Trạm ZAIOS hoặc Bộ Não AI). Tự chạy trong phiên chính của anh, không giao cho tác tử con. Chạy đúng một lệnh theo máy của tôi, ngay trong thư mục đang mở, chờ chạy xong rồi báo kết quả bằng tiếng Việt dễ hiểu:
- Windows: powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai.ps1 | iex"
- Mac: curl -fsSL https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai.sh | bash
Lệnh chạy lâu (10–30 phút): chạy nền và chờ, đừng chạy lại giữa chừng. Nếu lệnh DỪNG thì đọc dòng DỪNG và làm đúng hướng dẫn trong đó. Có khối BỘ NÃO CŨ hoặc dòng ⚠ thì giải thích cho tôi và hỏi tôi trước khi tắt hay chuyển gì vào Thùng rác.
```

## Đồng bộ & Cập nhật (từ bản 0.2.6, hỗ trợ cả Claude và Antigravity)

Học viên mở **Claude** hoặc **Antigravity** đúng thư mục Bộ Não AI, nhắn **"đồng bộ tài nguyên video"** hoặc gõ **`/cap-nhat-xuong`** (hoặc dán lại câu trên). Không có gì mới: một dòng `✔ ĐÃ LÀ BẢN MỚI NHẤT`, không đụng gì. Có mới: thay mã/skill (đồng bộ cả `.claude/skills/` lẫn `.agents/skills/` và `CLAUDE.md` + `AGENTS.md`), tài nguyên chỉ tải gói bổ sung (`PHIEN_BAN.json › goi_bo_sung`), báo "có gì mới" (`co_gi_moi`). Không mất video, mẫu, cảnh riêng.

Biến môi trường (chỉ có hiệu lực trong lần chạy đó; skill `/cap-nhat-xuong` tự đặt):

| Biến | Làm gì |
|---|---|
| `XUONG_XEM=1` | Chỉ xem trước: bản đang có → bản mới, có gì mới, tải bao nhiêu, tệp gốc học viên đã sửa sẽ được cất, dấu vết bộ cài cũ. Không thay đổi gì |
| `XUONG_DON_BAN_CU=1` | Học viên đã OK dọn bộ cài cũ 24/11: chép giữ đồ học viên vào xưởng, kiểm đủ, rồi chuyển phần bản cũ vào Thùng rác, ghi `NHAT_KY_DON_BAN_CU.md` |
| `XUONG_BO_NAO_CU=<đường dẫn>` | (Trạm ZAIOS) chọn bộ não cũ đã cài xưởng để CHÉP đồ sang (dự án, thành phẩm, ảnh riêng, cấu hình, hồ sơ kênh, kho tài nguyên). Có nhiều bộ não thì bộ cài dừng hỏi, chưa đổi gì |
| `XUONG_BO_QUA_BO_NAO_CU=1` | Không chuyển gì từ bộ não cũ (khách không muốn) |
| `XUONG_TAT_BO_NAO_CU=1` | Khách đã OK tắt xưởng ở bộ não cũ: khối xưởng cũ trong CLAUDE.md/AGENTS.md/INDEX.md thành lời chuyển hướng, skill/agent xưởng cũ vào Thùng rác; dự án, thành phẩm cũ giữ nguyên |
| `XUONG_CAI_LAI=1` | Chạy đủ các bước (sửa máy), vẫn giữ đồ học viên, không tải lại tài nguyên đã có |

An toàn (`an_toan.py`, kế hoạch `docs/KE_HOACH_CAI_CAP_NHAT_AN_TOAN.md`): tệp gốc học viên đã sửa được cất vào `<Xưởng>/.sao-luu/<giờ>/` trước khi thay (so dấu vân tay `.dau-van-tay.json`); giữ mọi dòng chỉ mục không phải của kho; kiểm ổ trước khi tải; báo nếu bộ não nằm trong OneDrive/Drive.

## Trạm ZAIOS (từ 0.6.0)

Trên Trạm ZAIOS khách bộ cài chỉ ghi trong vùng của xưởng, không đụng `CLAUDE.md`, `AGENTS.md`, `ZAIOS.md`, cài đặt, hooks, `home/agents`, `app/`, `bin/`, `licensing/`, `runtime/`:

- 17 kỹ năng vào `home/skills/<tên>/` (metadata `nguon: xuong-video-ai`, phiên bản từng skill), đăng ký vào `home/skills/registry.json › vault_skills` (tên đẹp, nhóm Marketing & Traffic, lấy từ `goi/<gói>/catalog.json`) để màn Quy Trình hiện đúng; `.claude/skills/` và `.agents/skills/` ghi đúng khuôn trạm (có dấu AUTO-GENERATED) nên lần cập nhật của trạm không xóa nhầm.
- Kỹ năng hay vai của trạm trùng tên (không có `nguon: xuong-video-ai`, hoặc nằm trong `goc.lock.json`, hoặc agent có dấu AUTO-GENERATED) không bị ghi đè: bộ cài báo ⚠ và bỏ qua.
- Lời chỉ dẫn cho AI ở `.claude/rules/xuong-video.md` (và `.agents/rules/`), vì CLAUDE.md/AGENTS.md do trạm tự sinh lại.
- Trạm số 0 (cờ `che_do: tram-so-0` hoặc dấu `sop-19` trong skill `video-ngan-nguoi-noi`) không bao giờ bị ghi `home/skills`, sổ kỹ năng.
- Khách đã cài ở Bộ Não AI cũ: bộ cài dò (chỉ đọc) bộ não đó, CHÉP đồ sang xưởng mới (liên kết cứng kho tài nguyên nếu cùng ổ, khác ổ thì chép), ghi `NHAT_KY_CHUYEN_BO_NAO_CU.md`; phần mềm (Python, FFmpeg, Node, Remotion) dùng lại, không tải lại. Bộ não cũ giữ nguyên cho tới khi khách đồng ý tắt (`XUONG_TAT_BO_NAO_CU=1`).
- Sổ `<phần mềm>/cai-dat.json` ghi các nơi đã cài để lần sau dò chắc.

## Bộ cài làm gì

| Bước | Việc | Ở đâu |
|---|---|---|
| `cai.ps1` → `cai-chinh.ps1` / `cai.sh` | (0.6.1) `cai.ps1` chỉ chữ ASCII, không BOM, để `irm \| iex` không vấp; nó tải `cai-chinh.ps1` (có BOM, đúng dấu tiếng Việt) về thư mục tạm rồi chạy như tệp. Phần chính: bỏ chỗ phần mềm cũ trong gói MSIX Claude (`\Packages\`, `\LocalCache\`) hoặc có Python không chạy được. Kiểm đúng thư mục bộ não; tải `uv`, cài Python 3.12 riêng; tải mã xưởng từ GitHub | Phần mềm đặt ngoài bộ não: Windows `%LOCALAPPDATA%\XuongVideoAI` (ổ C dưới 6 GB thì sang ổ trống nhất), Mac `~/Library/Application Support/XuongVideoAI` |
| `cai_xuong.py` 1 | Kiểm RAM, ổ, GPU → chọn gói cảnh `du` (ổ trống ≥ 6 GB, không xét RAM) hay `nhe` | |
| 2 | FFmpeg, Node: dùng bản có sẵn trên máy, thiếu thì tải bản chạy ngay; thư viện Python | thư mục phần mềm |
| 3 | Remotion (`npm install`) | thư mục phần mềm `engine/` |
| 4 | Tạo ngăn `08_XUONG_VIDEO` (trùng số thì số trống kế tiếp) từ `xuong-mau/`, không đè tệp đã có | bộ não |
| 5 | Tải gói tài nguyên theo `PHIEN_BAN.json` (nối tiếp khi đứt mạng, kiểm sha256), giải nén, ghi chỉ mục (giữ dòng `chu=hoc-vien`), sinh `CHI_MUC.md` | `08_XUONG_VIDEO/tai-nguyen/` |
| 6 | Chép mọi skill, agent (đè tệp của kho, giữ tệp học viên thêm); tải Whisper theo RAM (`small` / `large-v3`); ghi `.claude/xuong-video.json` | `.claude/` của bộ não |
| 7 | Ghi `xuong.json`, khối `XUONG-VIDEO` vào `CLAUDE.md` và `INDEX.md`, dựng thử 3 giây, in bảng "làm được ngay / cần chuẩn bị" | bộ não |

## Thử bộ cài (người làm kho)

Chỉ thử trên bộ não giả trong `%TEMP%\zaios_<việc>\` (có `INDEX.md` và ngăn `01_...`):

```powershell
$env:XUONG_NGUON='<kho mã này>'; $env:XUONG_MAY="$env:TEMP\zaios_cai_xuong\may"; $env:XUONG_GOI='nhe'
cd "$env:TEMP\zaios_cai_xuong\Bo-Nao-AI"; Get-Content -Raw -Encoding utf8 "$env:XUONG_NGUON\cai\cai.ps1" | iex
```

`XUONG_NGUON` bỏ qua bước tải mã từ GitHub; `XUONG_MAY` đặt phần mềm vào thư mục thử; `XUONG_GOI` ép gói cảnh.

**Cổng bắt buộc trước mỗi lần phát hành:** `python -X utf8 cong-cu/thu_cap_nhat.py` và `python -X utf8 cong-cu/thu_am.py` (nhạc, tiếng: quyền, chọn bài, nối vòng, khớp điểm nhấn, học viên tự thêm) phải in `ĐẠT HẾT` (cài, cập nhật, xem trước, sao lưu, ổ đầy, đứt giữa chừng, đổi tên ngăn, dọn bộ cài cũ; thư mục nhà và Thùng rác đều giả).
