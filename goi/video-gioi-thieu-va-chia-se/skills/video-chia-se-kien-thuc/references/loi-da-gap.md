# Lỗi đã gặp và cách xử lý

| Dấu hiệu | Nguyên nhân | Cách xử lý |
|---|---|---|
| Lời nghe như bản dịch | Dịch từng chữ từ nguồn nước ngoài | Viết lại bằng cách nói thường ngày, đọc thử, rồi duyệt lại |
| Chữ bị cắt dấu hoặc dính dòng | Dòng quá sát, phần khung che mất dấu | Người dùng: rút chữ, tăng `h`. Đội phát triển: chạy `thu-dau` khi sửa thành phần chữ |
| Chữ hiện sớm hoặc muộn, nhất là sau khoảng nghỉ | Máy nghe báo sai giờ từ đầu câu | Bước làm giọng đã đo lại trên sóng âm nhưng không sửa được mọi trường hợp. Vẫn lệch thì chỉnh, ví dụ `"@cụm từ+0.2"` |
| Máy báo lệch giờ dù chữ đúng ý | Chữ minh họa một từ khác trong lời | Khai `"neo": "<từ đó>"`. Chữ trang trí thì ghi `"neo": ""`. **Không khai `neo` rỗng chỉ để qua bước kiểm** |
| "Không thấy cụm …" | Chữ sau `@` khác lời duyệt | Chép đúng cụm từ trong `loi-duyet.txt`. Ghi `#2` thì phải có lần nói thứ hai |
| Video đều đều, giống bài trình chiếu | Cảnh nào cũng là chữ hoặc thẻ | Xen chữ lớn, sơ đồ, ví dụ và tư liệu; đổi nền khi sang phần mới |
| Cửa sổ tư liệu bị mờ | Phóng quá kích thước gốc | Thu nhỏ cửa sổ, hoặc xin bản nét hơn |
| Hình tư liệu đứng yên | Tư liệu ngắn hơn cảnh | Dùng `lap` và `toc_do` từ 0,7, hoặc rút ngắn cảnh |
| Nội dung dồn lên trên hoặc xuống dưới | Chưa canh giữa cả khối | Chỉnh `dich_y` của cảnh |
| Đường nối đi sai chỗ | Máy chọn cạnh nối chưa hợp | Khai `tu_canh`, `den_canh` |
| Nhạc quá nhỏ | Mức mặc định thấp | Ghi `nhac_db` gần 0 hơn, ví dụ −15, rồi chạy `tieng` |
| Nghe rõ chỗ nối nhạc | Nhịp ước lượng sai | Bỏ `phach`, `so_phach`, `xfade` để máy tự tìm chỗ nối, hoặc chọn bài đủ dài |
| Giọng đọc sai tên riêng | Giọng máy chưa biết tên đó | Viết theo cách đọc trong lời làm giọng rồi kiểm phụ đề, chữ trên hình; hoặc tự thu giọng |
| Không tạo được giọng đọc | Mất mạng | Kiểm tra mạng rồi chạy lại, hoặc tự thu giọng |
| Dừng vì hết bộ nhớ | Máy đang mở nhiều ứng dụng | Nhờ người dùng đóng bớt ứng dụng, rồi chạy `video --it-bo-nho` |
| Chữ chưa tải được | Cần mạng để lấy phông chữ | Kiểm tra mạng rồi chạy lại |

Tệp tạm nằm riêng trong `%TEMP%\video-ngan\` và tự xóa khi xong hoặc khi gặp lỗi. Nếu máy tắt đột ngột, lần dựng sau sẽ xóa phần tạm đã quá 6 giờ.
