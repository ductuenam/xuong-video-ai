---
name: bo-dung-do-hoa
description: Phần dựng hình và trộn tiếng DÙNG CHUNG cho edit-video-loi-that và video-chia-se-kien-thuc, người dùng không gọi trực tiếp. Chỉ đọc khi một trong hai skill đó dẫn tới đây. Người dùng xin làm, dựng hay edit video thì chọn skill video phù hợp, không chọn skill này.
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Bộ dựng đồ họa dùng chung

Đây là **đúng bộ dựng đã làm ra hai video mẫu được duyệt** (VM0001, VM0002), không phải bản viết lại. So với bản gốc chỉ đổi ba điểm:

- biểu tượng vẽ từ dữ liệu nét có sẵn thay cho thư viện ngoài;
- dùng chung bộ dựng và bộ nghe của xưởng;
- bỏ chữ mặc định của video mẫu.

| Tệp | Việc |
|---|---|
| `scripts/lam_video.py` | Các bước `kiem`, `thu-dau`, `anh-mau`, `video`, `doan`, `tieng`, `giao` |
| `scripts/lap_bang.py` | Đổi mốc ghi bằng lời nói (`"@cụm từ"`) sang giây, thêm phụ đề, kiểm bảng |
| `scripts/moc_giong.py` | Giờ của từng từ, khớp với lời đã duyệt, đo lại trên sóng âm |
| `scripts/lech_moc.py` | So giờ chữ hiện với giờ lời nói; lệch quá 0,5 giây thì chặn |
| `scripts/doi_bang.py` | Dời các cảnh phía sau khi một câu dài ra hoặc ngắn lại (chỉ dùng với mốc ghi bằng số) |
| `scripts/tron_tieng.py` | Nhạc tự nhỏ khi có giọng, tiếng động tự tạo, chuẩn âm lượng |
| `scripts/dung.mjs` | Vẽ khung hình và xuất hình |
| `scripts/xuong_chung.py` | Nối với `video-ngan-nguoi-noi`, tạo dự án theo ngày |
| `assets/engine/src/` | Mã đồ họa |
| `references/phong-cach.md` | **Luật phong cách. Đọc trước khi soạn bảng cảnh** |
| `references/bang-canh.md` | Cách ghi bảng cảnh và tiếng |

## Khi sửa bộ dựng này

- Mã đồ họa được chép vào thư mục riêng `src-do-hoa` trong bộ dựng đã cài. Không đụng thư mục `src` của skill cũ. Mỗi lần chỉ dựng **một video**.
- **Không thêm thư viện.** Bộ cài không tự cài thư viện mới vào bộ dựng đã có.
- Thêm biểu tượng: chép nguyên dữ liệu nét của lucide vào `netBieuTuong.ts`, giữ phần bản quyền ở đầu tệp và `assets/engine/LICENSE-lucide.txt`.
- Sửa thành phần chữ: chiều cao dòng từ 1,25, chừa chỗ cho dấu, không đặt `overflow: hidden` sát chữ. Chạy `thu-dau` rồi xem ảnh, mọi dấu phải hiện đủ.
- **Sửa phần hình hay tiếng thì phải đối chiếu với hai video mẫu** trước khi phát hành: `../edit-video-loi-that/references/doi-chieu-VM0001.md` và `../video-chia-se-kien-thuc/references/doi-chieu-VM0002.md`. Video mẫu chỉ có ở máy của đội phát triển. Máy học viên không có và không cần có.
