---
status: current
version: 1.0.0
updated: 2026-11-30
owner: Founder Đức Tuệ Nam
---

# QUY TRÌNH ĐỒNG BỘ & PHÁT HÀNH CHO HỌC VIÊN (RUNBOOK 1 TRANG)

> **Dành cho mọi AI (Claude Code, Antigravity, Codex, Cursor)** khi Founder yêu cầu: *"cập nhật skill"*, *"thêm hướng dẫn"*, *"thêm cảnh/nhạc/tiếng mới"*, *"đồng bộ lên GitHub/R2 cho học viên tải về"*.
> Đọc tệp này là làm đúng từ đầu đến cuối — **tuyệt đối không đẩy lên GitHub hay R2 khi chưa chạy đủ Cổng Kiểm và chưa được Founder duyệt**.

---

## 0. Nguyên tắc 2 luồng & 2 hệ thống AI trên máy học viên

1. **GitHub (`ductuenam/xuong-video-ai`):** chứa bộ cài (`cai/`), toàn bộ skill & agent (`goi/`), chỉ mục (`tai-nguyen/*/chi-muc.csv`, `CHI_MUC.md`), khung xưởng (`xuong-mau/`) và tệp điều khiển trung tâm `PHIEN_BAN.json`.
2. **Cloudflare R2 (`taivido.zenotera.com`, bucket `xuong-video-ai`):** chứa các gói `.zip` tài nguyên nặng (`kho-canh-du`, `kho-canh-nhe`, `nhac-am`, `bo-sung-v<cũ>-v<mới>`). **Không bao giờ đưa video/nhạc lên GitHub.**
3. **Song song Claude + Antigravity:** Khi học viên chạy bộ cài hoặc nhắn **"đồng bộ tài nguyên video"** / **`/cap-nhat-xuong`**, `cai/cai_xuong.py` tự động:
   - Đồng bộ toàn bộ skill vào **cả `.claude/skills/` (Claude) lẫn `.agents/skills/` (Antigravity / Codex)**.
   - Ghi khối hướng dẫn `XUONG-VIDEO` vào **cả `CLAUDE.md` lẫn `AGENTS.md`** và `INDEX.md`.
   - Chỉ tải gói tài nguyên bổ sung (`goi_bo_sung`), kiểm `sha256`, và **không bao giờ ghi đè** `du-an/`, `thanh-pham/`, `mau-cua-toi/`, `cua-toi/`, hay dòng `chu=hoc-vien`.

---

## 0b. Quy chuẩn Đúc kết & Lưu Skill Video Mới (Áp dụng cho mọi AI)

Khi Founder giao nhiệm vụ **đưa một thể loại video / bộ skill mới vào kho**, mọi AI phải tuân thủ đủ **5 nguyên tắc vàng** sau (đã kiểm chứng thực tế qua gói `video-gioi-thieu-va-chia-se` bản `0.2.12`):

1. **Một kho chuẩn · Tách nhánh sạch từ `origin/main`:**
   - Luôn tạo nhánh mới từ `origin/main` mới nhất (không phát triển đè lên nhánh đang có gói thử nghiệm dở).
   - Vì `cai_xuong.py` tự quét mọi `goi/*/goi.json`, chỉ đưa vào `goi/` những gói đã sạch và sẵn sàng phát hành.
2. **Chỉ bổ sung cái mới — KHÔNG trùng lặp, KHÔNG ghi đè đồ cũ:**
   - Rà kỹ `goi/` đang có trước khi tạo mới. Skill cũ (`video-ngan-nguoi-noi`, `ab-edit`, `kol-ai`), bộ dựng Remotion/FFmpeg/Whisper và kho cảnh/nhạc/tiếng sẵn có → **tận dụng lại, tuyệt đối không tạo bản sao trùng lặp và không sửa làm hỏng luồng cũ**.
   - Nếu có mã dựng mới, đặt trong thư mục con riêng để không ghi đè `engine/src` của skill cũ. Khai báo câu kích hoạt tách bạch trong `description` của `SKILL.md` để không gọi nhầm skill cũ.
3. **Nhẹ máy học viên & chạy đồng đều cả Claude + Antigravity:**
   - **Không thêm thư viện nặng hay `node_modules` vào `goi/`** (như `mediapipe`, `BiRefNet`, `lucide-react`...); đọc đường dẫn phần mềm từ `.claude/xuong-video.json` và dữ liệu học viên từ `BAN_DO_BO_NAO.md`.
   - Vì Antigravity chỉ đọc `.agents/skills/` (không đọc `.claude/agents/`), ưu tiên để `"agents": []` và đưa hướng dẫn tự chấm điểm vào `references/cham-diem.md` ngay trong skill để cả Claude lẫn Antigravity dùng giống nhau.
   - Luôn dọn rác tạm `%TEMP%\video-ngan\` trong `finally` (theo mẫu `tam_rieng()`), không dùng thuật ngữ lập trình khi nói chuyện với học viên.
4. **Chuẩn lưu Video Mẫu (`VMxxxx`) & Bộ Đôi Tham Chiếu Phong Cách Linh Hoạt — Chuẩn đẹp mà vẫn bảo mật & nhẹ kho:**
   - **Bản gốc nội bộ (ổ E, KHÔNG lên GitHub):** Lưu video `.mp4` mẫu đã duyệt + tệp dự án gốc vào `_kho-nang/video-mau/VM<số-4-chữ-số>_<slug>/` (ví dụ `VM0001`..`VM0011`). Tuyệt đối không đưa `.mp4`, giọng thật, mặt người thật chưa xin phép hay thương hiệu riêng của bên thứ ba lên GitHub hay gói học viên.
   - **Bộ Đôi Tham Chiếu Đi Cùng Skill Lên GitHub (BẮT BUỘC cho mọi skill đúc từ `VMxxxx`, được cổng `thu_cap_nhat.py` kiểm tự động):**
     1. **Tờ lưới ảnh chụp từng giây đã xóa sạch tên riêng (`assets/mau/to-khung-mau.jpg`, ~60–250 KB):** để mắt AI nhìn trực quan bố cục khung hình, độ thoáng chữ, màu sắc, tỷ lệ nhân vật từng giây mà không cần file `.mp4` nặng.
     2. **Bảng đối chiếu thông số (`references/doi-chieu-VM<số>.md`):** mô tả rõ nhịp cắt, cỡ chữ, vị trí `y` phụ đề, độ lớn nhạc, tiếng động, LUFS...
   - **Nguyên tắc "Học Phong Cách & Concept — Không Bám Chấp 100%":** Trong `SKILL.md`, `references/doi-chieu-VM<số>.md` và các agent chấm điểm phải ghi rõ AI dùng mẫu để **học tinh thần thẩm mỹ, nhịp chuyển cảnh và năng lượng dẫn dắt**, tự biến hóa linh hoạt theo đúng nội dung, độ dài và tư liệu thật của học viên (không ép cứng số cảnh hay bố cục rập khuôn máy móc).
5. **Tài nguyên nặng mới (nếu có):**
   - Nếu skill mới cần thêm cảnh, nhạc nền hoặc tiếng hiệu ứng mà kho chưa có → thả vào `_kho-nang/nguon-moi/<canh|nhac|am>/` và đi theo **Kịch bản B** bên dưới (chỉ bổ sung nối tiếp, không lặp mã cũ).

---

## 1. Chọn đúng Kịch bản đồng bộ

### Kịch bản A — Thêm / Sửa Skill, Agent, Hướng dẫn hoặc Nhãn (`chi-muc.csv`) *(Chỉ đẩy GitHub, không đụng R2)*
1. Chạy `python -I -X utf8 cong-cu/kiem_kho.py` — phải ra `KHO SẠCH`.
2. **Nếu sửa/thêm Skill hoặc Agent:**
   - Đặt trong `goi/<ten-goi>/skills/<ten-skill>/SKILL.md` (và `agents/*.md` nếu có).
   - Khai báo đủ tên skill trong `goi/<ten-goi>/goi.json` (`ma`, `skills`, `dieu_kien_theo_skill`). *(Lưu ý: `cai_xuong.py` tự quét mọi `goi/*/goi.json`, nên chỉ để trong `goi/` những gói sẵn sàng phát hành; gói đang thử nghiệm chưa phát hành phải giữ riêng hoặc tách nhánh.)*
   - Nếu là gói mới: cập nhật `goi_nang_luc.danh_sach` trong `PHIEN_BAN.json` và cập nhật bảng chức năng trong `xuong-mau/08_XUONG_VIDEO/CHI_MUC_XUONG.md` (và `CHUAN_BI_THEM.md` nếu cần khóa/tài khoản).
3. **Nếu sửa nhãn tài nguyên:** sửa trong `tai-nguyen/<loai>/chi-muc.csv` → chạy `python -I -X utf8 cong-cu/chung.py` để sinh lại `CHI_MUC.md`.
4. **Bắt buộc tăng phiên bản trong `PHIEN_BAN.json`:**
   - Tăng `phien_ban` (ví dụ `0.2.9` → `0.2.10`). *Nếu không tăng số này, máy học viên sẽ báo "đã là bản mới nhất" và không tải mã mới.*
   - Thêm mục tương ứng vào `co_gi_moi` bằng tiếng Việt ngắn gọn, dễ hiểu cho học viên.
5. Chạy **Cổng Kiểm Bắt Buộc (Mục 2)** → Báo Founder duyệt → Commit & Push lên GitHub `main`.

### Kịch bản B — Thêm Tài nguyên nặng (Cảnh, Ảnh, Nhạc nền, Tiếng hiệu ứng) *(Đẩy R2 + Đẩy GitHub)*
1. Chạy `python -I -X utf8 cong-cu/kiem_kho.py` — phải ra `KHO SẠCH`.
2. **Bắt buộc kiểm định chất lượng bằng mắt theo `docs/QUY_TAC_KIEM_DINH_TAI_NGUYEN.md`** (đủ 8 tiêu chuẩn cứng: giải phẫu cơ thể người, vật lý đạo cụ, không chữ rác/logo, bố cục 9:16, chính sách nền tảng, tính chân thực Việt Nam, ổn định khung hình video; **nghi ngờ = loại ngay**, ghi vào `danh_sach_anh_video_loai.md`).
3. Thực hiện nén/đo âm, gắn nhãn và nhập kho chuẩn (`WebP q=90` 1080×1920 cho ảnh; `MP4 720×1280 24fps` tắt tiếng cho video).
4. Đóng gói phiên bản tài nguyên mới `v<N+1>`:
   ```powershell
   python -I -X utf8 cong-cu/dong_goi.py --phien-ban v<N+1> --ghi-phien-ban
   python -I -X utf8 cong-cu/bao_cao_kho.py
   ```
   Lệnh tự tạo các gói cốt lõi, các gói mở rộng theo ngành (`nganh-<ma>-v<N+1>.zip`), gói bổ sung `bo-sung-v<N>-v<N+1>.zip`, cập nhật `PHIEN_BAN.json` và sinh lại **Bảng Quản Trị Tổng Hệ Thống (`docs/BANG_QUAN_TRI_KHO.md`)**.
4. Tăng `phien_ban` và thêm dòng `co_gi_moi` trong `PHIEN_BAN.json`.
5. Chạy `python -I -X utf8 cong-cu/kiem_kho.py --sau` → phải ra `KHO SẠCH`.
6. **Xin Founder duyệt tải lên Cloudflare R2** (khóa nằm trong két KeePassXC, chạy qua ZAIOS — **không** dùng cờ `-I`):
   ```powershell
   # 1) Xem trước:
   python -X utf8 cong-cu/tai_len_r2.py
   # 2) Tải lên (Founder nhập mật khẩu két KeePassXC):
   python -B -m app.zaios_core --root <TRAM_0> secrets run xuong-video-ai -- python -X utf8 cong-cu/tai_len_r2.py --ghi
   # 3) Kiểm tra đường dẫn công khai & khớp sha256:
   python -X utf8 cong-cu/tai_len_r2.py --kiem-cong-khai
   ```
7. Chạy **Cổng Kiểm Bắt Buộc (Mục 2)** → Báo Founder duyệt → Commit & Push lên GitHub `main`.

### Kịch bản C — Sửa Bộ cài (`cai/cai.ps1`, `cai/cai.sh`, `cai/cai_xuong.py`, `cai/an_toan.py`)
1. Sửa mã trong `cai/`.
2. Chạy thử thực tế trên bộ não giả trong `%TEMP%\zaios_cai_xuong\` (xem lệnh ở `cai/README.md`).
3. Tăng `phien_ban` + thêm `co_gi_moi` trong `PHIEN_BAN.json`.
4. Chạy **Cổng Kiểm Bắt Buộc (Mục 2)** → Báo Founder duyệt → Commit & Push lên GitHub `main`.

---

## 2. Cổng Kiểm Bắt Buộc Trước Khi Push (100% Phải ĐẠT)

Chạy từ thư mục gốc kho mã `<KHO_MA_XUONG_VIDEO_AI>`:

```powershell
python -I -X utf8 cong-cu/kiem_kho.py
python -X utf8 cong-cu/thu_cap_nhat.py
python -X utf8 cong-cu/thu_am.py
```

* Điều kiện qua cổng: `kiem_kho.py` in **`KHO SẠCH`**, cả `thu_cap_nhat.py` và `thu_am.py` in **`ĐẠT HẾT`**.
* Kiểm tra `git status` chắc chắn **không có** video/nhạc, khóa API, tệp tạm hay thư mục `phieu/` lọt vào commit.
* Trình bày ngắn gọn cho Founder (phiên bản cũ → mới, thay đổi gì, dung lượng tải thêm) và **chờ Founder duyệt** rồi mới `git push origin main`.

---

## 3. Mẫu thông báo gửi lớp học viên sau khi đồng bộ xong

> **Thông báo cập nhật Xưởng Video AI (bản `<phien_ban>`)**
>
> Lớp mình vừa có bản cập nhật mới:
> - `<liệt kê ngắn các ý trong co_gi_moi>`
>
> **Cách cập nhật (dùng được trên cả Claude và Antigravity):**
> 1. Mở **Claude** (thẻ Code) hoặc **Antigravity** đúng thư mục **Bộ Não AI** của Anh/Chị.
> 2. Nhắn đúng một câu: **`đồng bộ tài nguyên video`** *(hoặc gõ `/cap-nhat-xuong`)*.
> 3. AI sẽ cho xem trước những gì mới và hỏi xác nhận — Anh/Chị trả lời **OK** là máy tự tải phần bổ sung (giữ nguyên 100% video, ảnh và mẫu riêng của Anh/Chị).
> 4. Xong thì đóng hẳn Claude / Antigravity rồi mở lại để dùng ngay bản mới!
