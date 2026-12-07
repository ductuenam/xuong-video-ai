# Xưởng Video AI

Kho chuẩn của bộ làm video cài vào **Bộ Não AI** hoặc **Trạm ZAIOS** bằng **một câu lệnh**. Trạng thái: mã **0.6.1** (sửa bộ cài Windows: không dòng đỏ BOM, bỏ chỗ phần mềm trong gói Claude cửa hàng); bản **0.6.0** (một câu lệnh cài vào Trạm ZAIOS cho mọi khách, kể cả khách đã cài ở Bộ Não AI cũ; xem `cai/README.md` mục Trạm ZAIOS); từ 0.4.0 (mở rộng lên **5 gói / 17 skill** theo cấu trúc chuẩn `assets/`: thêm mới Video ảnh phối đồ, Video KOL AI nói đa ngành, Phim giới thiệu doanh nghiệp 16:9, Bài giảng khóa học tự quay màn hình 16:9 và nâng cấp toàn diện Video KOL review khu nghỉ dưỡng & địa danh du lịch; AI tự động gợi ý gói tài nguyên đúng ngành, tăng tốc dựng GPU NVIDIA, bảo toàn skill trên Trạm ZAIOS, hỗ trợ song song Claude + Antigravity); tài nguyên **v3** (838 ảnh minh họa dọc, 325 video cảnh, 31 nhạc nền, 47 tiếng hiệu ứng — chia thành Kho Chung Cốt Lõi + 15 Gói Ngành) trên Cloudflare R2.

## Cài & Đồng bộ (học viên — hỗ trợ cả Claude và Antigravity)

Mở **Claude** hoặc **Antigravity** **đúng thư mục gốc Trạm ZAIOS** (hoặc Bộ Não AI), dán câu trong [cai/README.md](cai/README.md). Lần sau khi có bản mới, học viên chỉ cần nhắn **"đồng bộ tài nguyên video"** hoặc gõ `/cap-nhat-xuong` (không mất đồ riêng).

## Đọc theo thứ tự

0. **[docs/QUY_TRINH_DONG_BO_VA_PHAT_HANH.md](docs/QUY_TRINH_DONG_BO_VA_PHAT_HANH.md) — Runbook 1 trang**: quy trình đồng bộ skill/hướng dẫn/tài nguyên lên GitHub & R2, cổng kiểm bắt buộc và mẫu tin nhắn gửi lớp.
0a. **[docs/BAN_DO_KHO.md](docs/BAN_DO_KHO.md) — đọc trước tiên**: mọi thứ nằm ở đâu, Founder nói gì thì làm gì, quy trình bổ sung, luật phiên bản, cách làm việc.
0b. **[docs/MUC_TIEU.md](docs/MUC_TIEU.md)**: mục tiêu, hành trình học viên, thước đo, thứ tự ưu tiên.
1. [docs/KIEN_TRUC.md](docs/KIEN_TRUC.md) — mục tiêu, bộ skill cài đủ một lần + cổng sẵn sàng, bộ não sau khi cài, cách học viên tự mở rộng, việc phải sửa.
2. [docs/QUY_CHUAN_MO_RONG.md](docs/QUY_CHUAN_MO_RONG.md) — sổ đăng ký, bốn tầng đọc của AI, bản đồ bộ não, khuôn tài nguyên chung, gói năng lực, luật cập nhật.
3. [docs/LUU_TRU_VA_PHAT_HANH.md](docs/LUU_TRU_VA_PHAT_HANH.md) — để mã ở GitHub, tài nguyên ở Cloudflare R2, quy trình phát hành.
4. [tai-nguyen/canh/CHI_MUC.md](tai-nguyen/canh/CHI_MUC.md) — 226 cảnh theo 23 nhóm, 64 cảnh trong gói nhẹ.
5. [cong-cu/README.md](cong-cu/README.md) — công cụ làm kho (nén, nhập, đóng gói, kiểm).

## Bản đồ thư mục

| Thư mục | Nội dung |
|---|---|
| `goi/video-nguoi-noi/` | Edit video, video BNI, video người nói & đồng bộ xưởng: 2 skill, 2 agent. Không cần chuẩn bị gì |
| `goi/cat-ghep-quang-cao/` | Cắt livestream, quảng cáo, ảnh bìa, HyperFrames: 3 skill, 1 agent (ảnh bìa vẽ AI cần khóa Google) |
| `goi/kol-ai/` | KOL AI bán quần áo, phối đồ, KOL nói, lookbook, khu nghỉ dưỡng & địa danh du lịch, cây cảnh: 7 skill, 29 agent (cần Muse + Claude in Chrome) |
| `goi/video-gioi-thieu-va-chia-se/` | Video tự quay giữ lời thật, video chia sẻ kiến thức: 2 skill + 1 bộ dựng dùng chung, gọi lại `video-nguoi-noi`. Không cần chuẩn bị gì |
| `goi/video-doanh-nghiep-va-khoa-hoc/` | Phim giới thiệu doanh nghiệp / trường học 16:9, bài giảng khóa học tự quay màn hình 16:9: 2 skill, 5 agent |
| `xuong-mau/08_XUONG_VIDEO/` | Khung ngăn mới sẽ chép vào bộ não học viên |
| `tai-nguyen/<loai>/` | Chỉ mục từng loại (`canh`, `anh`, `nhac`, `am`) theo một khuôn chung. **Không chứa ảnh/video/nhạc nặng** (để ở R2) |
| `cong-cu/` | Công cụ làm kho cho người làm kho (không phát cho học viên) |
| `_kho-nang/` | Lối tắt sang kho lưu trữ nặng ngoài Git (video, ảnh gốc, zip, báo cáo). Không lên GitHub |
| `cai/` | Bộ cài một câu lệnh: `cai.ps1` (Windows), `cai.sh` (Mac), `cai_xuong.py` (phần chính) |
| `phieu/` | Phiếu giao việc nội bộ, không đưa lên GitHub công khai |
| `third_party/` | Giấy phép MIT của mã kế thừa |

Cả 5 gói trong `goi/` **cài đủ một lần**, không chia cấp. Việc nào cần chuẩn bị thêm thì Claude kiểm lúc làm theo `xuong-mau/08_XUONG_VIDEO/CHUAN_BI_THEM.md`.

Các skill trong `goi/` kế thừa một phần mã nguồn mở (nguồn và giấy phép MIT: `third_party/`), đã sửa theo kiến trúc mới (`docs/KIEN_TRUC.md` mục 7).
