---
name: bo-dung-do-hoa
description: Phần dựng hình DÙNG CHUNG cho edit-video-loi-that và video-chia-se-kien-thuc, người dùng không gọi trực tiếp. Chỉ đọc khi một trong hai skill đó dẫn tới đây. Người dùng xin làm, dựng hay edit video thì chọn skill video phù hợp, không chọn skill này.
---

# Bộ dựng đồ họa dùng chung

Skill này chỉ thêm **phần hình**. Nghe lời, ghép đoạn, khớp phụ đề, chụp ảnh mẫu, xuất hình, trộn tiếng và kiểm video đều gọi lại `video-ngan-nguoi-noi`; không chép mã sang đây. Muốn đổi các bước đó thì sửa ở skill gốc và chạy phần kiểm của skill gốc.

| Tệp | Việc |
|---|---|
| `scripts/xuong_chung.py` | Nối với skill gốc, tạo dự án theo ngày |
| `scripts/lap_bang.py` | Kiểm `y-canh.json` và lập bảng cảnh |
| `scripts/lam_video.py` | Các bước `khop`, `anh-mau`, `video`, `tieng`, `giao` |
| `engine/src/` | Mã phần hình, không có thư viện riêng |
| `phong-cach/*.json` | Bảng màu |
| `references/bang-canh.md` | Cách ghi `y-canh.json` |

- Khi dựng, mã phần hình được chép vào thư mục riêng `src-do-hoa` trong bộ dựng đã cài. Thư mục `src` của skill cũ không bị đụng tới.
- Không thêm thư viện. Bộ cài không tự cài thư viện mới vào bộ dựng đã có, nên máy học viên cũ sẽ bị thiếu. Biểu tượng được tự vẽ trong `engine/src/BieuTuong.tsx`.
- Mỗi lần chỉ dựng **một video**. Hai lần dựng cùng lúc dùng chung `src-do-hoa`.
- Thêm phong cách: chép một tệp trong `phong-cach/` rồi đổi màu. Thêm loại hình: làm ở `Lop.tsx`, khai trong `DoHoa.tsx`, kiểm trong `lap_bang.py`, rồi ghi cách dùng vào `bang-canh.md`.
