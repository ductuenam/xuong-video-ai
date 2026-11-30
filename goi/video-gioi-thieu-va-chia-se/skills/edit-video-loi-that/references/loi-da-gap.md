# Lỗi đã gặp và cách xử lý

| Dấu hiệu | Nguyên nhân | Cách xử lý |
|---|---|---|
| Phụ đề đè cằm | Mặt nằm thấp trong khung | Tăng `phu_de_y` (tối đa 1580), chụp lại ảnh mẫu |
| Tách từ ghép khi xuống dòng ("công / ty") | Máy ngắt theo độ dài | Sửa `loi.txt`, chạy `khop` |
| Tên thương hiệu sai chính tả | Máy nghe tên riêng chưa đúng | Thêm vào `"sua"` trong `chon.json`, chạy lại `cat_ghep.py` |
| "tiếng …: giấy phép chua-ro" hoặc nhạc bị chặn | Chưa rõ quyền dùng | Chọn bài hoặc tiếng khác trong `CHI_MUC.md`. Không sửa giấy phép để qua bước kiểm |
| File quay ngang bị mất một phần hình | Phải cắt thành khung dọc | Chạy lại `tach_loi.py` với **tên video khác** và `--tam 0` (giữ bên trái) đến `--tam 1` (giữ bên phải) |
| Ảnh iPhone không dùng được | Ảnh có đuôi `.heic` | Nhờ người dùng xuất ảnh sang JPG; không đổi đuôi bằng tay |
| Dừng vì hết bộ nhớ | Máy đang mở nhiều ứng dụng | Nhờ người dùng đóng bớt tab và ứng dụng, rồi chạy lại đúng bước bị dừng |
| Chữ chưa tải được | Lần dựng cần mạng để lấy phông chữ | Kiểm tra mạng rồi chạy lại |

Tệp tạm nằm riêng trong `%TEMP%\video-ngan\` và tự xóa khi xong hoặc khi gặp lỗi. Nếu máy tắt đột ngột, lần dựng sau sẽ xóa phần tạm đã quá 6 giờ.
