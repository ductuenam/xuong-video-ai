# Quy trình edit giữ lời thật

Mỗi video một thư mục: `<XUONG>/du-an/<YYYY-MM-DD>_<ten-video>/`. Chạy lại cùng tên và cùng file trong ngày thì làm tiếp ở dự án cũ.

## 1. Duyệt lời

Sau `tach_loi.py`, đọc `cau.txt` (các câu đánh số) và `bo-cat.txt` (phần máy đã bỏ).

1. So các câu với nhau, tìm câu nói dở, nói lại, và từ máy nghe sai. Sửa tên riêng theo bộ não. **Không chắc người dùng nói gì thì hỏi, không đoán.**
2. Ghi lựa chọn vào `chon.json`:

```json
{
  "doan": [
    {"cau": 1},
    {"cau": 2},
    {"cau": 3, "chu": "chỉ giữ khúc này của câu ba"}
  ],
  "sua": {"chữ máy nghe sai": "chữ đúng đã nói"}
}
```

- Giữ đúng thứ tự đã nói. `chu` chép đúng chữ trong `cau.txt` (chưa sửa).
- Tốc độ nói được giữ nguyên. Chỉ thêm `"toc"` (ví dụ `1.05`) khi người dùng muốn nói nhanh hơn.

3. Gửi người dùng **lời sẽ giữ** và **phần bỏ đi** bằng lời thường. Hỏi một câu: "Lời này đúng chưa ạ?" Đồng ý rồi mới chạy `cat_ghep.py`.

## 2. Ngắt dòng phụ đề

`cat_ghep.py` in từng dòng phụ đề kèm số dòng. Đọc lại từng dòng:

- Ngắt theo nghĩa, không tách từ ghép ("công / ty" là sai). Mỗi dòng từ 2 chữ trở lên, tối đa 34 ký tự.
- Cần sửa thì sửa `loi.txt`, rồi chạy `lam_video.py "<dự án>" khop`. **Số dòng có thể đổi, nên sửa xong bước này mới soạn bảng cảnh.**

Ở `loi.txt` chỉ đổi chỗ xuống dòng và chính tả, không đổi lời.

## 3. Bảng cảnh

Bắt đầu từ `mau/<mẫu>/mau.json`, đổi số dòng và chữ cho khớp video. Cách ghi: `../../bo-dung-do-hoa/references/bang-canh.md`.

- Chữ nhấn chỉ dùng cho 2–4 ý quan trọng, hiện lúc câu đó được nói. Ưu tiên `"vi_tri": "tren"`; chỉ dùng `"duoi"` khi ảnh mẫu cho thấy chữ không che mặt.
- Mỗi ảnh hiện 2–4 giây, đúng câu nói về ảnh đó. Để mặt người nói ở câu mở đầu và câu kết.
- Nhạc mặc định nhỏ hơn giọng 20 dB (`nhac_duoi_giong`). Số nhỏ hơn là nhạc to hơn.

## 4. Sửa nhỏ: chỉ làm lại phần cần thiết

| Người dùng muốn đổi | Sửa ở đâu | Chạy |
|---|---|---|
| Nhạc to, nhỏ, đổi bài, đổi tiếng của cảnh đang có | `y-canh.json` | `tieng` (không xuất lại hình) |
| Chữ nhấn, ảnh, màu, vị trí phụ đề | `y-canh.json` | `anh-mau`, rồi `video` |
| Chính tả, chỗ xuống dòng phụ đề | `loi.txt` | `khop`, rồi `video`; dòng thay đổi thì sửa số dòng trong `y-canh.json` |
| Bỏ hoặc thêm câu nói | `chon.json` | `cat_ghep.py`, chia lại dòng, sửa bảng cảnh, rồi `anh-mau`, `video` |

Bản mới được lưu thành `-v2`, `-v3`. Bản cũ vẫn còn.

## 5. Lưu kiểu video

Khi người dùng nói "Lưu kiểu video này của tôi", lưu `MAU.md` và `mau.json` vào `<XUONG>/mau-cua-toi/<ten-kieu>/`. Thay lời, tên, số liệu bằng chỗ trống. Trùng tên mẫu cũ thì hỏi tên khác, không ghi đè.
