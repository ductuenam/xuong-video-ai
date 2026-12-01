# Bài học nghề — video giới thiệu trường học / doanh nghiệp

Đọc ở Bước 0 mỗi video, cùng `references/so-loi.md`. Mỗi dòng là lỗi đã thật sự xảy ra khi làm loại video này, lý do gốc và cách chặn đã thử đạt. Gặp lỗi mới thì thêm một hàng cuối bảng (agent `gioi-thieu-doanh-nghiep-giam-sat` tự thêm); lỗi gặp lần 2 nghĩa là cách chặn cũ chưa đủ, phải chặn chặt hơn (đưa vào máy kiểm nếu được).

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Video toàn ảnh tĩnh, bị chê "trình chiếu, sao bán được" | Lấy ảnh khách gửi làm thân video | ≥ 80% cảnh động (`do_dong.py`); ảnh chỉ cho cổng/phối cảnh có đẩy máy |
| Video AI khách tự làm trước đó "nhìn AI quá" | Toàn AI, màu bão hòa, da búp bê, đám đông giống nhau, chữ bịa, cắt 0,2 s liên tục | THẬT LÀM KHUNG (cổng, logo, Reels thật ~30%), AI chỉ lấp hoạt động; luật lệnh "phim tài liệu cầm tay" |
| Cổng/sân trường do AI vẽ không giống thật | Để AI tạo thứ người xem kiểm được | Cổng, mặt tiền, địa chỉ, bản đồ luôn từ tư liệu thật |
| Đồng phục sai (áo trơn in chữ to trước ngực) | Lệnh chỉ tả màu, không có ảnh áo | Ảnh tham chiếu PHẦN ÁO (không mặt) + "logo nhỏ ngực trái, không chữ to" |
| Trẻ đeo balo leo dây, leo sát trần không ai đỡ | Lệnh thiếu câu an toàn | Câu AN TOÀN cố định trong lệnh; agent soi cảnh AI chặn; cảnh lỗi tạo lại kèm dặn thêm |
| Biển hiệu, tên khu bịa to giữa khung | Lệnh không dặn "không chữ"; mở mô tả bằng mã cảnh | "không chữ, không biển hiệu"; không bắt đầu mô tả bằng mã |
| 1–3 giây đầu clip là cảnh cũ chuyển mờ | Lệnh viết "đúng người trong video trước" | Tả nhân vật bằng lời + 1 ảnh mốc; soi 0–2 s, đặt `tu` bỏ đoạn đó |
| Công cụ AI bỏ bớt cảnh khi gửi nhiều | Gửi > 6 video một tin | Lô ≤ 6, cùng một đoạn chat; đếm đủ khi tải về |
| Phụ đề lệch giờ, mất câu | Máy nghe cả bài một lần | Nghe từng tệp đoạn, cộng mốc (dung.py) |
| Video hụt, cắt tiếng cuối | Clip AI ngắn hơn đoạn lời | dung.py tự lùi, chậm ≤ 1,3 lần, giữ khung cuối |
| Ô ghép 3 Reels có cột đen/trắng/chớp | Giây bắt đầu rơi vào màn chuyển của Reels | `kiem_o_ghep.py`; đổi `tu` cột lỗi |
| Lộ khung trang trí, sticker, chữ của Reels | Reels Fanpage có khung dựng sẵn | `khung_trong.py` → `hop` + `cat_tren` |
| ffmpeg treo khi ghép nhiều lớp chữ | Lệnh quá dài | Bộ lọc ghi ra tệp; ffmpeg ≥ 7 |
| Sai địa chỉ (nhầm 2 cơ sở) | Ghi theo trí nhớ, không đối chiếu | `NGUON.md` + bản đồ; soát thẻ kết từng chữ số |
| Nói mảng chưa mở như đã có | Viết lời theo mong muốn, không theo tư liệu | Mảng chưa có: "sẽ / đang từng bước hình thành"; agent chấm chế độ "lời" chặn |
| Giọng "miền Nam" nhưng đọc ra Bắc | Tin tên giọng trong thư viện | Nghe tai từng đoạn; lệch thì tạo lại riêng đoạn đó |
| Tên riêng tiếng Anh đọc lạ | Máy tạo giọng tự đoán | Nghe tai từng câu có tên trước khi giao; ghi rõ "chưa nghe tai" nếu chưa |
| Tải ô bản đồ hàng loạt bị chặn; bản đồ thiếu đảo, sai ranh giới | Dùng bản đồ trực tuyến, vẽ ranh giới cũ | Ảnh bản đồ khách gửi hoặc dữ liệu miền công cộng; không vẽ ranh giới hành chính |
| Nhãn minh họa đè logo | Cùng một góc | Logo trên trái, nhãn trên phải |
| Sửa một chỗ thành làm lại cả video, bản sau kém | Không giữ bản khách đã xem | Sai đâu sửa đó: giữ v1, nấc nhẹ trước, xem liền bản cũ và mới |
| Báo khách "hết lượt" sai | Lỗi tạm (429, trang treo) hiểu nhầm là hết lượt | Chụp nguyên văn thông báo, chờ 2–5 phút thử lại rồi mới báo |
