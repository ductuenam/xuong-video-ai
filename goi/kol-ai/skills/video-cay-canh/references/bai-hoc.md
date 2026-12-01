# Bài học nghề — video cây cảnh / sân vườn

Đọc ở Bước 0 mỗi lô, cùng `references/so-loi.md`. Mỗi dòng là một lỗi đã thật sự xảy ra khi làm loại video này, lý do gốc và cách chặn đã thử đạt. Gặp lỗi mới thì thêm một hàng cuối bảng; lỗi gặp lần 2 nghĩa là cách chặn cũ chưa đủ, phải chặn chặt hơn (đưa vào script nếu được).

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Cảnh "đơn giản, ít cây" | Mô tả ảnh ngắn, không nêu tầng cây | Mô tả đủ 5 ý (không gian + giờ, cây chủ, 3 tầng cây có tên + chậu cùng bộ, chi tiết sống, góc máy + tiền cảnh); `lap_lenh.py` chặn mô tả < 80 ký tự |
| Phòng trong nhà "lộn xộn" | Nhồi nhiều thứ, không có trục nhìn | Trong nhà phải gọn, một trục nhìn rõ, bồn cây thấp dày ở tiền cảnh |
| Cảnh giống rừng hoang, "chán" | Toàn một màu xanh, không nước, không đèn | "Ba thứ phải có": ánh sáng có hướng, điểm nhấn màu, nước khi hợp; `lap_lenh.py` nhắc ⚠ khi thiếu |
| Máy zoom nhanh, lao sâu | Muse đi sâu hơn lệnh | Lệnh dặn "một phần tư quãng đường"; `dung.py` làm chậm 0,85 (không chậm hơn 0,8 vì nội suy nhòe) |
| Clip tự nhảy sang góc khác giữa chừng (~1/5 clip) | Tật của Muse Video | `kiem_clip.py` dò nhảy cảnh, tự ghi đoạn giữ; đoạn liền < 6 giây thì tạo lại clip |
| Cây, chậu biến hình; cá bơi trên bờ | Máy không đo được loại lỗi này | Mở TỪNG tờ soi `kiem/<ten>.jpg` bằng mắt; lỗi ở đuôi thì cắt, lỗi ở giữa thì tạo lại |
| Lệnh "trượt ngang" mà máy đẩy thẳng vào bể cá | Muse thích tiến vào vật sáng nhất | Ghi rõ "giữ nguyên khoảng cách, KHÔNG tiến vào bể, bể và hàng cây trọn khung tới hết video" |
| Cảnh trong nhà có bể thủy sinh làm 3 vòng vẫn thua | Bể sáng xanh hút máy; góc chính diện phẳng | Bể chỉ là phần nhỏ của khung, cây và đèn là chủ thể; ưu tiên cảnh ngoài trời có nước |
| Hạt sáng bay lơ lửng trông giả; mặt ao đứng yên | Câu chung "ánh sáng lung linh"; lệnh máy không nói nước | Lệnh: "nước gợn, ánh sáng đổi rất nhẹ, không có hạt sáng bay"; cảnh có ao ghi "mặt ao gợn, cá bơi" |
| Video bị chê "cực kỳ chán" dù hình đẹp | Nhạc tối, đục, lót từ đoạn dạo đầu | Nhạc mẫu cắt sẵn đoạn hay; `dung.py` chọn bài theo không khí cảnh và có cổng đo nhạc (báo "NHẠC TỐI ĐỤC") |
| Video không nhạc thì im, khách tưởng hỏng | Không lót nhạc vì sợ bản quyền | Luôn ra 2 bản: có nhạc CC0 và `-khong-nhac` để chọn nhạc trend lúc đăng |
| Tải nhầm một ảnh nhiều lần | Khung xem ảnh cũ còn trong trang Muse | Chỉ lấy ảnh có `naturalWidth ≥ 1000` và src MỚI (đoạn JS trong `references/lam-tren-muse.md`) |
| Tải ảnh thu nhỏ 498 px | Lấy ảnh trong khung chat | Bấm mở xem trước để lấy bản 1152×2048 |
| Muse chỉ tạo 4 ảnh mỗi lượt | Giới hạn của Muse | `lap_lenh.py` chia lượt 4 cảnh, mỗi lượt một đoạn chat phụ |
| Muse báo "not available in your country or region" | Tài khoản bị xếp vùng chưa mở (không do mạng) | Dừng, không gửi lại; đổi tài khoản Muse dự phòng; tài khoản bị chặn vẫn tạo ảnh được |
| Tệp tải về nằm bừa trong Downloads, lô sau gom nhầm | Chỉ chép, không chuyển | `gom_file.py` chuyển hẳn tệp gốc vào `tai-ve-goc/` của dự án; dọn `lo*.mp4` cũ sau mỗi lô |
| Tạo lại 1 clip thì máy báo nhầm "chưa có clip" các cảnh khác | Mã chỉ nhìn lượt gom hiện tại | `gom_file.py` coi cảnh đã có trong `clip/` là đủ |
| Không ai so video thử với video đã duyệt | Thiếu người chấm so mẫu | Agent `cay-canh-cham-so-mau` + `to_so_sanh.py`; chỉ giao khi không thua mặt nào |
| Lỗi đã ghi sổ vẫn lộ ra sau khi dựng, mỗi vòng sửa mất 20 phút | Chỉ dặn bằng chữ, không chặn ở khâu viết lệnh | Đọc bài học ở Bước 0; mỗi lỗi lặp lần 2 phải thành một dòng kiểm trong script |
| Máy nóng, chậm khi dựng lô lớn | Mã hóa bằng CPU nhiều luồng | `dung.py` dùng card NVIDIA nếu có; không có thì libx264 veryfast 4 luồng, dựng từng lô nhỏ |
| Sửa một chỗ mà làm lại cả lô | Không giữ bản người dùng đã xem | Sai đâu sửa đó: chỉ tạo lại clip lỗi, `dung.py --chi <mã>` |
