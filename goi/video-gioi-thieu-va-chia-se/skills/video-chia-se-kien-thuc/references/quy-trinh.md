# Quy trình video chia sẻ kiến thức

Mỗi video một thư mục: `<XUONG>/du-an/<YYYY-MM-DD>_<ten-video>/`. Tệp lời và bảng nguồn soạn trước khi có dự án thì để ở `<XUONG>/du-an/_soan/<ten-video>/`.

## 1. Viết lời

- Một video một ý chính: vấn đề hoặc kết quả → cách làm → một việc người xem thử được ngay.
- Câu ngắn, giống lời nói, mỗi ý một đoạn. Đọc thử xem có vướng không. Câu quá cụt làm giọng máy rời rạc, nên nối các ý liên quan bằng "rồi", "để", "vì vậy".
- Không mời người xem bình luận một chữ để nhận quà hay tài liệu. Bước tạo giọng và bước kiểm đều chặn kiểu câu này.
- Máy tự đọc đúng một số chữ như "AI". Tên riêng bị đọc sai thì ghi cách đọc vào `doc-dung.json` trong dự án, ví dụ `{"Tên Riêng": "cách đọc"}`. Xóa `giong/ca-bai.dau.txt` rồi chạy lại bước làm giọng; chữ trên hình vẫn viết đúng tên.

## 2. Ngắt dòng phụ đề

Bước làm giọng in từng dòng kèm số dòng. Ngắt theo nghĩa, không tách từ ghép. Mỗi dòng từ 2 chữ trở lên, tối đa 34 ký tự. Cần sửa thì sửa `loi.txt`, rồi chạy `lam_video.py "<dự án>" khop`. **Xong bước này mới soạn bảng cảnh**, vì số dòng có thể đổi. Không đổi lời ở bước này.

## 3. Chọn hình

Bắt đầu từ `mau/<mẫu>/mau.json`. Cách ghi: `../../bo-dung-do-hoa/references/bang-canh.md`.

| Lời đang nói | Dùng |
|---|---|
| Câu mở, câu chốt | `chu` |
| 2–5 bước hoặc phần việc | `cac-buoc`, mỗi mục hiện đúng lúc nhắc tới |
| Cách cũ và cách mới, nên và không nên | `so-sanh`; bên nên làm để thứ hai |
| Con số có nguồn | `so` |
| Vật hoặc nơi cụ thể | Ảnh thật của người dùng; không có thì chọn cảnh hợp nội dung trong kho |

- Chữ trên hình chỉ ghi ý chính, không chép cả câu phụ đề. Không dùng cùng một kiểu hình quá 3 cảnh liền nhau.
- Tiếng hiệu ứng (`am`) chỉ dùng khi người dùng muốn. Nhạc mặc định nhỏ hơn giọng 20 dB; số nhỏ hơn là nhạc to hơn.

## 4. Sửa nhỏ: chỉ làm lại phần cần thiết

| Người dùng muốn đổi | Sửa ở đâu | Chạy |
|---|---|---|
| Nhạc to, nhỏ, đổi bài, đổi tiếng của cảnh đang có | `y-canh.json` | `tieng` (không xuất lại hình) |
| Chữ, sơ đồ, màu, ảnh | `y-canh.json` | `anh-mau`, rồi `video` |
| Chính tả, chỗ xuống dòng phụ đề | `loi.txt` | `khop`, rồi `video`; dòng thay đổi thì sửa số dòng trong `y-canh.json` |
| Lời đọc, giọng nam hoặc nữ, tốc độ | Tệp lời hoặc tham số | `chuan_bi_giong.py lam` cùng tên video, chia lại dòng, sửa bảng cảnh, rồi `anh-mau`, `video` |

Bản mới được lưu thành `-v2`, `-v3`. Bản cũ vẫn còn.

## 5. Lưu kiểu video

Khi người dùng nói "Lưu kiểu video này của tôi", lưu `MAU.md` và `mau.json` vào `<XUONG>/mau-cua-toi/<ten-kieu>/`. Thay lời, tên, số liệu bằng chỗ trống. Trùng tên mẫu cũ thì hỏi tên khác, không ghi đè.
