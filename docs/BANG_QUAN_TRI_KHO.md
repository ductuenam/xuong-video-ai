---
status: current
version: 0.5.0
updated: 2026-12-03
owner: Founder Đức Tuệ Nam
---

# BẢNG QUẢN TRỊ TỔNG HỆ THỐNG — XƯỞNG VIDEO AI

> Sinh tự động bởi `python -I -X utf8 cong-cu/bao_cao_kho.py` ngày **2026-12-03**.  
> **Phiên bản mã:** `0.5.0` · **Phiên bản tài nguyên:** `v4` · **Chạy song song:** Claude + Antigravity · **Tương thích:** Bộ Não Đơn Giản + Trạm ZAIOS.

---

## 1. Tổng quan toàn hệ thống (1 cái nhìn)

| Hạng mục | Số lượng hiện có | Ghi chú |
|---|---:|---|
| **Gói Skill** | **5 gói** (17 skill) | Tự động cài đủ 1 lần sang cả `.claude/skills/` & `.agents/skills/` |
| **Ảnh minh họa (`anh`)** | **1160 ảnh** | WebP q=90 dọc `1080×1920`, đã qua Bộ Quy Tắc QA 8 tiêu chuẩn |
| **Video minh họa (`canh`)** | **316 video** | MP4 dọc `720×1280` · 24fps · tắt tiếng |
| **Nhạc nền (`nhac`)** | **66 bài** | Có nhãn tâm trạng, nhịp BPM, tự nối vòng & tự hạ dưới giọng |
| **Tiếng hiệu ứng (`am`)** | **112 tiếng** | Tự khớp điểm nhấn lúc đổi cảnh / hiện chữ |
| **Gói mở rộng theo ngành** | **15 gói** | Học viên chỉ tải đúng ngành mình cần, tự động đồng bộ bản mới |

---

## 2. Danh mục các Gói Skill đang phát hành

| Mã gói | Tên gói | Số skill | Danh sách skill | Điều kiện thêm |
|---|---|---:|---|---|
| `cat-ghep-quang-cao` | Cắt ghép, quảng cáo, ảnh bìa | 3 | `ab-edit`, `anh-bia-video`, `video-ngan-hyperframes` | ['khoa-google-vertex'], ['ram-16gb-nen-co'] |
| `kol-ai` | KOL AI, thời trang, du lịch và ngành hàng | 7 | `kol-ban-quan-ao`, `kol-lookbook`, `kol-mac-thu-mot-khung`, `kol-phoi-do`, `kol-noi`, `kol-review-nghi-duong`, `video-cay-canh` | ['tai-khoan-muse', 'claude-in-chrome'] |
| `video-doanh-nghiep-va-khoa-hoc` | Video giới thiệu doanh nghiệp và bài khóa học quay màn hình | 2 | `video-gioi-thieu-doanh-nghiep`, `video-quay-khoa-hoc` | ['quay-man-hinh-windows'], ['tai-khoan-muse', 'claude-in-chrome'] |
| `video-gioi-thieu-va-chia-se` | Video giữ lời thật và video chia sẻ kiến thức | 3 | `edit-video-loi-that`, `video-chia-se-kien-thuc`, `bo-dung-do-hoa` | Không (dùng ngay) |
| `video-nguoi-noi` | Video người nói | 2 | `video-ngan-nguoi-noi`, `cap-nhat-xuong` | Không (dùng ngay) |

---

## 3. Thống kê Kho Chung Cốt Lõi & 15 Gói Ngành

### A. Kho Chung Cốt Lõi (Mọi học viên cài mặc định)
| Gói `.zip` | Ảnh | Video | Nhạc | Tiếng | Dung lượng |
|---|---:|---:|---:|---:|---:|
| `kho-canh-du-v4.zip` | 0 | 111 | 0 | 0 | **396 MB** |
| `anh-cot-loi-v4.zip` | 245 | 0 | 0 | 0 | **51 MB** |
| `nhac-am-v4.zip` | 0 | 0 | 66 | 112 | **286 MB** |
| `kho-canh-nhe-v4.zip` *(máy ít ổ)* | 0 | 64 | 0 | 0 | **217 MB** |

### B. Chi tiết từng Gói Mở Rộng Theo Ngành (`goi_nganh`)
| Mã ngành | Tên ngành | Ảnh WebP | Video MP4 | Dung lượng | Mức độ đầy đủ |
|---|---|---:|---:|---:|---|
| `an-uong` | Ăn uống & thực phẩm | 55 | 1 | 15 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `ban-le` | Bán lẻ, thời trang & bán online | 110 | 3 | 31 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `bat-dong-san` | Bất động sản, xây dựng & nội thất | 65 | 1 | 22 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `cay-canh` | Cây cảnh & Bonsai | 30 | 22 | 47 MB | 🟢 **Mạnh** (đủ cả ảnh & video) |
| `cong-nghe-ai` | Công nghệ & AI | 30 | 115 | 491 MB | 🟢 **Mạnh** (đủ cả ảnh & video) |
| `dao-tao` | Đào tạo, giáo dục & coach | 65 | 0 | 13 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `khach-san` | Khách sạn, du lịch & sự kiện | 60 | 2 | 19 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `lam-dep` | Làm đẹp, mỹ phẩm & spa | 55 | 23 | 34 MB | 🟢 **Mạnh** (đủ cả ảnh & video) |
| `nong-nghiep` | Nông nghiệp, chăn nuôi & thú cưng | 55 | 1 | 25 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `san-xuat` | Sản xuất, kỹ thuật & máy móc | 100 | 13 | 49 MB | 🟠 **Cần bổ sung thêm** |
| `suc-khoe` | Sức khỏe, đông y & yoga | 60 | 0 | 15 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `tai-chinh` | Tài chính, bảo hiểm & kế toán | 65 | 1 | 14 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `van-phong` | Văn phòng, dịch vụ & tư vấn | 70 | 1 | 14 MB | 🟡 **Khá** (giàu ảnh, ít video) |
| `van-tai` | Vận tải & Kho vận | 35 | 21 | 32 MB | 🟢 **Mạnh** (đủ cả ảnh & video) |
| `y-te` | Y tế & dược phẩm | 60 | 1 | 14 MB | 🟡 **Khá** (giàu ảnh, ít video) |

---

## 4. Phân tích Khoảng trống & Đề xuất ưu tiên bổ sung đợt tiếp theo

### Ưu tiên 1 — Ngành đang còn ít cả Ảnh lẫn Video:
- **`san-xuat` (Sản xuất, kỹ thuật & máy móc):** hiện mới có **100 ảnh, 13 video** → nên ưu tiên tạo thêm ~15–20 ảnh + 10 video.

### Ưu tiên 2 — Ngành đã giàu Ảnh WebP (≥ 20 ảnh) nhưng mới chỉ có 1–3 Video:
- **`an-uong` (Ăn uống & thực phẩm):** 55 ảnh, mới có **1 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`ban-le` (Bán lẻ, thời trang & bán online):** 110 ảnh, mới có **3 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`bat-dong-san` (Bất động sản, xây dựng & nội thất):** 65 ảnh, mới có **1 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`dao-tao` (Đào tạo, giáo dục & coach):** 65 ảnh, mới có **0 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`khach-san` (Khách sạn, du lịch & sự kiện):** 60 ảnh, mới có **2 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`nong-nghiep` (Nông nghiệp, chăn nuôi & thú cưng):** 55 ảnh, mới có **1 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`suc-khoe` (Sức khỏe, đông y & yoga):** 60 ảnh, mới có **0 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`tai-chinh` (Tài chính, bảo hiểm & kế toán):** 65 ảnh, mới có **1 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`van-phong` (Văn phòng, dịch vụ & tư vấn):** 70 ảnh, mới có **1 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).
- **`y-te` (Y tế & dược phẩm):** 60 ảnh, mới có **1 video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).

### Ưu tiên 3 — Kho Chung & Âm thanh:
- **Kho Chung Cốt Lõi** đã có **245 ảnh WebP** và **111 video** — có thể bổ sung thêm ~15–20 video chuyển động cho nhóm *bán hàng online, gia đình, BNI* để tăng độ sống động.
- **Vẽ lại các ảnh đã loại theo Bộ Quy Tắc QA 8 tiêu chuẩn:** xem danh sách chi tiết trong `_kho-nang/bao-cao/v3/danh_sach_anh_video_loai.md`.

---

## 5. Cách cập nhật Bảng Quản Trị này
Mỗi khi thêm skill hoặc nhập tài nguyên mới, chạy đúng 1 lệnh:
```powershell
python -I -X utf8 cong-cu/bao_cao_kho.py
```
