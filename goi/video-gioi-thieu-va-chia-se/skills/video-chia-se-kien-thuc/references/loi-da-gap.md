# Lỗi đã gặp và cách xử lý

| Dấu hiệu | Nguyên nhân | Cách xử lý |
|---|---|---|
| Giọng máy nghỉ quá lâu giữa câu | Giọng miễn phí hay nghỉ khoảng 0,9 giây | Skill đã tự rút khoảng nghỉ dài của giọng máy. Vẫn rời rạc thì nối các câu quá ngắn |
| Không tạo được giọng sau nhiều lần thử | Mạng hoặc dịch vụ giọng đang lỗi | Đợi vài phút rồi chạy lại, hoặc nhờ người dùng tự thu |
| "loi.txt lệch lời thật" | Lời duyệt khác giọng thu | Nghe lại bằng lệnh `nghe`, sửa lời theo đúng giọng thu rồi cho người dùng duyệt |
| Tách từ ghép khi xuống dòng | Máy ngắt theo độ dài | Sửa `loi.txt`, chạy `khop` |
| "tiếng …: giấy phép chua-ro" hoặc nhạc bị chặn | Chưa rõ quyền dùng | Chọn bài hoặc tiếng khác trong `CHI_MUC.md`. Không sửa giấy phép để qua bước kiểm |
| "màu nhấn … khó nhìn" | Màu thương hiệu quá sáng hoặc quá giống nền | Đổi phong cách, dùng sắc đậm hơn của thương hiệu hoặc bỏ `mau_nhan` |
| Cảnh trong kho ngắn hơn lời | Đa số cảnh dài khoảng 8 giây | Chia thành cảnh ngắn hơn |
| Dừng vì hết bộ nhớ | Máy đang mở nhiều ứng dụng | Nhờ người dùng đóng bớt tab và ứng dụng, rồi chạy lại đúng bước bị dừng |
| Chữ chưa tải được | Lần dựng cần mạng để lấy phông chữ | Kiểm tra mạng rồi chạy lại |

Tệp tạm nằm riêng trong `%TEMP%\video-ngan\` và tự xóa khi xong hoặc khi gặp lỗi. Nếu máy tắt đột ngột, lần dựng sau sẽ xóa phần tạm đã quá 6 giờ.
