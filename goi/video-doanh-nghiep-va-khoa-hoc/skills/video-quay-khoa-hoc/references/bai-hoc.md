# Bài học khi làm video bài học quay màn hình

Đọc ở Bước 0 mỗi bài. Đủ chi tiết trong `references/loi-da-gap.md` (77 lỗi đã gặp, số # khớp với lời nhắc của `kiem_truoc_quay.py`). Lỗi mới: thêm một dòng vào đây và chạy `rut_kinh_nghiem.py --loi ...`.

| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Lời nói "xong rồi" khi AI còn đang soạn, kết quả hiện ra thì lời đã hết | Lời về kết quả nằm chung bước với lệnh chờ | Tách bước: bước chờ (`cho_xong`) chỉ nói "đang soạn, mình tua nhanh"; bước sau mới nói và khoanh kết quả, giữ ≥ 6 giây (`kiem_truoc_quay` chặn) |
| Máy tưởng AI trả lời xong lúc nó còn "Thinking" | Chữ đứng yên vài giây lúc suy nghĩ | Chờ bằng `cho_xong` (đợi hết nút Stop) hoặc `cho_mat` ảnh nút Stop; `cho_anh` chỉ để chờ thứ gì HIỆN RA |
| Lộ email, tên dự án, tên chat cũ 0,3–3 giây lúc chuyển trang | Vùng che đo một lần, trang dịch bố cục / chuyển chậm | Che bằng `chu_trong` (đúng chữ riêng), `het_che_khi_doi_trang`, soi khung 0,1 giây quanh mỗi lần chuyển trang; agent `quay-khoa-hoc-soat-che` |
| Che cả mảng, người xem không hình dung được giao diện | Che rộng "cho chắc" | Chỉ che đúng chữ riêng tư; vùng che > 8% khung bị chặn; giữ mục mẫu bằng `tru` |
| Video dính cửa sổ lạ, thông báo hệ thống, cửa sổ điều khiển từ xa | Có người dùng màn quay trong lúc quay | Màn quay dành riêng, tắt thông báo, báo người dẫn để trống trước khi quay; soát lưới khung |
| Chữ trong khung chat quá nhỏ, điện thoại không đọc được | Quay ở 100% | Phóng giao diện 150% (`tiLe: 1.5`); phóng to vùng nhỏ (dòng, nút), không phóng cả thẻ dài |
| Bài chỉ 1–2 phút, sơ sài | Một ví dụ, thiếu lỗi hay gặp | `ke-hoach.json` bắt buộc: vì sao, làm thật, kết quả, ví dụ nghề khác, lỗi hay gặp; 1 phút lời ≈ 1.200 ký tự; đo tổng giọng ngay sau bước giọng |
| Người mới không làm theo được: tự nhiên hiện ra một giao diện | Nhảy thẳng địa chỉ trang (`goto`) | Đi bằng thao tác thật (menu, nút, thanh bên); khóa cơ bản hiện thanh địa chỉ (`tien_ich`), giải thích từng vùng giao diện mới |
| Quay hỏng giữa chừng phải quay lại từ đầu, bài 2 phút mất 30 phút | Không chia đoạn | Khai `doan` ở mỗi lần mở chat/trang mới; hỏng thì `--tu-doan <đoạn>`; sửa chữ, vùng che thì `--tu dung` (không quay lại) |
| Quay thật hỏng vì nút bấm trượt | Chưa diễn tập | Thứ tự cố định: chạy khô → trả tài khoản về trạng thái quay → `--dien-tap` → quay một lần |
| Thao tác dài hơn lời, đoạn im chỉ có nhạc | Lời ngắn mà bước có mở trang + dán + gửi | Lời bước chờ dài 7–10 giây; không quay khi `kiem_truoc_quay` còn ⚠ "thao tác dài hơn lời" |
| Sửa lời nhưng giọng vẫn đọc lời cũ | Máy bỏ qua bước đã có tệp giọng | `tao_giong_buoc.py` ghi `giong/_da-doc.json`, lời đổi thì tự tạo lại |
| AI trong tài khoản quay lôi thông tin công ty, chat cũ ra | Tài khoản quay bật nhớ chat cũ / bộ nhớ | Tài khoản quay riêng, tắt "Search and reference chats" và "Generate memory" |
| Trang kiểm tra "Verify you are human" chặn trình duyệt máy điều khiển | Mở trang quá nhiều lần trong ngày | Không lách, không tự bấm ô kiểm tra: dừng, kêu người dẫn tự xác minh |
| Lời nói điều không có trên màn (hashtag, nút Update) | Bấm trượt mà thao tác để `tuy_chon` nên vẫn quay | Bấm nút bằng tên (`role=button[name=…]`) + `sau_thay`/`sau_mat`; soi khung kết quả, câu nào không thấy trên màn thì sửa lời |
| Khung "dịch trang" của Chrome trên trang minh họa | Trang tiếng Việt, trình duyệt tiếng Anh | `<meta name="google" content="notranslate">` mọi trang minh họa |
| Gạch đỏ dưới chữ tiếng Việt khi gõ | Chrome kiểm chính tả tiếng Anh | `san_khau.py` tắt kiểm chính tả hồ sơ quay |
| Thanh địa chỉ lộ đường dẫn thư mục máy ở trang minh họa | Mở trang `đường-dẫn-tệp-cục-bộ` khi hiện thanh địa chỉ | Che dải thanh địa chỉ suốt lúc ở trang minh họa |
| Dấu bản quyền có nền, đè màn tên bài, đè chỗ bấm | Dấu dạng khối, lịch bắt đầu từ giây 0 | Chỉ chữ trắng viền tối, không nền, né chỗ bấm/khoanh, bỏ qua màn tên bài (code) |
| Nối lệnh bằng `;` làm giọng lỗi vẫn quay | Lệnh sau chạy dù lệnh trước hỏng | Luôn dùng `chay_bai.py` trọn hoặc nối bằng `&&` |
| Máy nghe lại báo chữ lạ ("hãy subscribe") | Máy nghe tự bịa khi nghe cả bài dài | Nghe riêng từng đoạn nghi lỗi trước khi kết luận |
| Không gửi được thành phẩm lớn lên điện thoại | Giới hạn gửi tệp ~30 MB | `rut_kinh_nghiem.py` tự làm bản nhẹ 720p |
