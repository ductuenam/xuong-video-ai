# Lỗi đã gặp và cách xử lý

| Dấu hiệu | Nguyên nhân | Cách xử lý |
|---|---|---|
| Hình mờ, tối hoặc nhạt hơn bản quay | Phủ hạt, làm mờ hoặc hạ sáng để nổi chữ | Trả lại nền gốc. Làm chữ rõ bằng bóng gọn và màu vàng `#FFD870` |
| Chữ cam hoặc vàng cam chìm vào tường sáng | Tương phản thấp | Dùng `vang` hoặc `lon-vang`, xem lại ở chỗ nền sáng nhất |
| Mất đầu hoặc cuối từ ở chỗ nối | Điểm cắt sát tiếng nói | Dời điểm cắt vào khoảng lặng, chừa thêm 0,1–0,2 giây |
| Đoạn nối nghe cụt, câu bị lặp | Giữ lần nói dở | Chọn lần nói trọn câu, trọn hơi |
| Video bị dồn, mất tự nhiên | Cắt hết khoảng lặng | Trả lại khoảng lấy hơi |
| Chữ hiện sớm hoặc muộn, nhất là sau khoảng nghỉ | Máy nghe báo sai giờ từ đầu câu | Bước `cat` đã đo lại trên sóng âm nhưng không sửa được mọi trường hợp. Vẫn lệch thì xem lại đoạn đó và chỉnh, ví dụ `"@cụm từ+0.2"` |
| "Không thấy cụm …" | Chữ sau `@` khác lời duyệt | Chép đúng cụm từ trong `loi-duyet.txt`. Ghi `#2` thì phải có lần nói thứ hai |
| Phụ đề có dòng một từ hoặc tách từ ghép | Ngắt dòng theo độ dài | Ngắt lại theo nghĩa trong `phu_de` |
| Máy báo không tìm thấy dòng phụ đề | Thiếu, thừa từ hoặc sai thứ tự | So từng từ với `loi-duyet.txt` |
| Ảnh hiện sai ý | Đặt ảnh theo khoảng trống, không theo lời | Gắn giờ ảnh vào đúng cụm từ |
| Nhạc quá nhỏ | Mức mặc định thấp | Ghi `nhac_db` gần 0 hơn, ví dụ −15, rồi chạy `tieng` |
| File quay ngang bị mất một phần hình | Phải cắt thành khung dọc | Chạy lại `cat_loi.py nghe` với **tên video khác** và `--tam` từ 0 (giữ bên trái) đến 1 (giữ bên phải) |
| Ảnh iPhone không dùng được | Ảnh có đuôi `.heic` | Nhờ người dùng xuất ảnh sang JPG; không đổi đuôi bằng tay |
| Dừng vì hết bộ nhớ | Máy đang mở nhiều ứng dụng | Nhờ người dùng đóng bớt ứng dụng, rồi chạy `video --it-bo-nho` |
| Chữ chưa tải được | Cần mạng để lấy phông chữ | Kiểm tra mạng rồi chạy lại |

Tệp tạm nằm riêng trong `%TEMP%\video-ngan\` và tự xóa khi xong hoặc khi gặp lỗi. Nếu máy tắt đột ngột, lần dựng sau sẽ xóa phần tạm đã quá 6 giờ.
