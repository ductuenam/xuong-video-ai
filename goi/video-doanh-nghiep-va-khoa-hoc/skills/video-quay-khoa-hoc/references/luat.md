# Luật đã chốt cho video bài học

Luật đã được kiểm qua nhiều bài thật. Chỉ sửa khi người dẫn (chủ khóa học) có góp ý mới.

## Hình
- 16:9, 1920×1080, 30 fps. Thứ tự: intro → (mở bài quay thật) → màn tên bài → phần màn hình → tổng kết → (kết bài quay thật) → outro.
- Giao diện công cụ quay bằng tiếng Anh (trình duyệt đặt en-US), trùng tài liệu chính thức và ít đổi. Lần đầu nhắc một nút thì nhãn khoanh ghi kèm nghĩa tiếng Việt, ví dụ "New (Tạo mới)". 
- Tài khoản quay: tài khoản riêng gói Pro, đăng nhập sẵn trong hồ sơ quay; không quay tài khoản chính của người dẫn vì lộ lịch sử chat. Google chặn đăng nhập trong cửa sổ máy điều khiển: muốn đăng nhập lại thì mở Chrome thường với `--user-data-dir=<hồ sơ quay>`.
- Giao diện phóng 150% lúc quay: ở 100% chữ trong khung chat quá nhỏ, xem trên điện thoại không đọc được (soát bài 04, 09/11/2026).
- Trong lúc quay, màn quay phải trống: cửa sổ khác kéo sang sẽ bị quay vào (bài 04 lần 4 lộ Facebook, phần mềm dựng của người dẫn). Báo người dẫn trước khi quay và soát lưới khung tìm cửa sổ lạ.
- Trang minh họa tự làm (bảng, khung mẫu) đặt `<meta name="google" content="notranslate">` để Chrome không hiện khung dịch.
- Bước có chờ Claude trả lời thì viết lời dài hơn (7–10 giây) để lấp đoạn chờ đã tua.
- Màn hình quay toàn màn hình trình duyệt, không thanh địa chỉ, không taskbar; bài cần thấy giao diện trình duyệt thì đặt `"toan_man": false`.
- Con trỏ vẽ lại khi dựng: mũi tên trắng viền tối, vòng sáng cam, gợn cam và tiếng tách nhỏ khi bấm.
- Khoanh: khung cam bo góc, phần còn lại tối nhẹ, nhãn cam chữ trắng phía trên khung. Phóng to vào vùng nhỏ (dòng giá, nút), không phóng cả thẻ dài.
- Phụ đề: hộp tối, chữ trắng 36px, chính tả chuẩn, số viết chữ số.

## Bản quyền
- Dấu chạy chỉ là chữ `<chữ dấu của bạn>`, trắng viền tối, độ đậm 0,4, rộng 380px trên khung 1920; không nền, không logo, không web. Người dẫn chê bản có nền vì vướng mắt.
- Dấu đổi chỗ mỗi 8–15 giây, trôi chậm, mờ dần khi đổi, né vùng bấm và khoanh; không đặt trên màn tên bài; mỗi 90 giây có dấu lớn chéo rất mờ trong 4 giây. Không hở quá 20 giây.

## Giọng và lời
- Phần màn hình dùng giọng nhân bản nhân bản theo luật của gói này (scripts/giong.py) (tốc độ 1,09, giữ dấu phẩy ở chỗ chuyển ý). Đoạn mở và kết người dẫn quay thật.
- Mỗi bài 5–10 phút, một kết quả cụ thể, cuối bài một bài tập.
- Lời chỉ nói điều thấy trên trang hoặc trong tài liệu chính thức, kiểm đúng ngày làm bài. Tên model và giá chỉ nói ở bài chuyên về giá, để khóa ít bị cũ.
- Không link tiếp thị, không quảng cáo dịch vụ bên thứ ba.

## Âm thanh
- Thành phẩm -14 LUFS, đỉnh ≤ -1,5 dBTP. Nhạc nền 7% âm lượng, chỉ bài đã rõ quyền dùng ngoài YouTube (Pixabay hoặc thư viện có giấy phép, khách tự tải).

## Tốc độ đo được
- Bài thử bảng giá 58 giây (7 bước): giọng khoảng 1 phút, quay 50 giây, dựng 70 giây.

## Nội dung bài
- Bài dễ hiểu, đúng trọng tâm, không nhất thiết dài nhưng **đủ ý**: vì sao cần, làm thật, thấy rõ tác dụng (trước/sau nếu được), lỗi hay gặp, tổng kết. Không độn lời cho đủ phút.
- Lời nói về kết quả của AI chỉ phát **sau khi kết quả đã hiện đủ**: bước chờ (cho_xong) chỉ nói "đang soạn, tua nhanh"; bước sau mới nói và khoanh kết quả, giữ kết quả trên màn ít nhất 6 giây (lỗi 33, kiem_truoc_quay chặn).
- Hồ sơ quay tắt kiểm chính tả của Chrome để không có gạch đỏ dưới chữ tiếng Việt (lỗi 32, san_khau.py tự tắt).

## Checklist, che, tự xem lại
- **Trước khi quay** lập `ke-hoach.json`: mục tiêu (sau bài người học làm được gì), từng ý nội dung gắn với bước nào (loại: vi-sao, kien-thuc, lam-that, ket-qua, truoc-sau, vi-du-khac, loi-hay-gap, luu-y, ket-bai), che gì. Viết kịch bản theo checklist; kiem_truoc_quay chặn nếu thiếu.
- **Che thông tin: chỉ che đúng phần riêng tư** (tên dự án, tên chat, email, số điện thoại của người dẫn), còn lại để hiện cho người xem dễ hình dung giao diện. Dùng `che` + `chu_trong`, giữ lại mục mẫu và mục tạo cho bài bằng `tru`. Không che cả mảng.
- **Sau khi dựng tự xem lại** (`xem_lai.py`, tự chạy cuối `chay_bai.py`): Claude mở `dung/xem-lai.jpg`, đối chiếu `dung/xem-lai.md`, lỗi nào sửa ngay rồi `--tu dung`, xem lại tới khi sạch mới giao.
- **Thao tác thật, không nhảy địa chỉ**: chuyển trang trong công cụ phải bấm qua giao diện (thanh bên, nút, menu) cho người xem biết đường vào; chỉ goto ở bước đầu hoặc khi có lý do ghi rõ (lỗi 38).
- **Bài thực hành phải dày đủ**: ngoài vì sao, làm thật, kết quả, bắt buộc có **ví dụ cho nghề khác** (văn phòng, giáo viên, kế toán, bán hàng…) và **lỗi hay gặp, cách sửa**; thường dài 3–5 phút. Không độn lời. Bài tổng quan ghi `bai_tong_quan: true`.

## Làm nhanh, quay một lần
- Thứ tự cố định: chạy khô → trả tài khoản về trạng thái quay → diễn tập (`--dien-tap`) → quay một lần → soát che bản thô → dựng một lần.
- Không đem code vừa viết đi quay thật khi chưa diễn tập.
- Hỏng giữa chừng: quay lại từ đoạn lỗi (`--tu-doan`), không quay lại từ đầu.
- Mặc định chuột của Claude (Playwright) để người dẫn làm việc song song; chuột thật chỉ khi bị chặn, báo trước.

## Bắt lỗi trước khi dựng
- Quay xong máy DỪNG ở bước xem-tho: Claude mở `quay/xem-tho.jpg`, so phụ đề từng ô với màn hình (lời "xong rồi" thì màn phải thấy kết quả). Đúng hết mới `--tu dung`; sai đoạn nào quay lại đúng đoạn đó.
- Chờ Claude làm xong: chỉ `cho_xong` (claude.ai) hoặc `cho_mat` ảnh nút Stop. `cho_anh` chỉ để chờ thứ gì hiện ra, phải ghi `"cho_gi": "hien"` (kiem chặn, lỗi 58).
- Mỗi lần Claude trả lời mà mở chat mới hoặc trang mới thì đặt `doan` ở đó: hỏng chỉ quay lại một khúc ngắn.
- Mục tiêu: từ lúc có kịch bản đến lúc giao bài không quá 30 phút; nhật ký chạy ghi giờ từng bước để báo người dẫn.


## Khóa cơ bản: dạy như người thầy cho người chưa biết gì
Người dẫn xem 4 bài đầu khóa Facebook Ads: "sơ sài, nhanh quá, khó hiểu; người mới chưa vào Business bao giờ mà tự nhiên trình ra một giao diện". Áp cho MỌI khóa "cơ bản" (kể cả Claude cơ bản):
- **Không nhảy thẳng địa chỉ trang.** Mỗi màn mới phải đi bằng thao tác người mới làm được: từ trang cá nhân bấm menu, bấm ảnh đại diện, chọn mục... Có mấy cách vào thì chỉ đủ các cách (ví dụ vào Business: menu bên trái, nút lưới góc phải, gõ business.facebook.com). Nói rõ đường dẫn trang cho người xem gõ theo.
- **Không giấu thanh địa chỉ.** Không quay toàn màn hình F11; để hiện thanh địa chỉ cho người xem thấy đang ở trang nào. Chỉ ẩn thanh dấu trang, đóng thẻ lạ. Che đúng chữ riêng tư, không che cả vùng thao tác.
- **Giải thích từng vùng giao diện mới**: thanh công cụ, menu ảnh đại diện, các cột, các nút; mỗi cái dùng để làm gì, người mới cần quan tâm cái nào.
- **Giải thích bản chất trước khi dùng thuật ngữ.** Ví dụ: tài khoản cá nhân có tài khoản quảng cáo cá nhân không, khác tài khoản quảng cáo trong Business thế nào.
- **Bài tổng quan nói rõ lộ trình**: "phần này bài số mấy sẽ hướng dẫn chi tiết" (tạo Fanpage bài 03, tạo tài khoản quảng cáo bài 07...), nhưng vẫn thao tác qua cho người xem thấy nó nằm đâu.
- **Nói chậm, đủ ý, không ép ngắn.** Bỏ chuẩn "không độn lời" kiểu cũ cho khóa cơ bản: bài dài hơn cũng được nếu mỗi câu giúp người mới hiểu. Kết quả phải đứng trên màn đủ lâu, chuột đi chậm tới chỗ bấm.
- Trước khi viết kịch bản tự hỏi: một người CHƯA từng mở trang này xem có làm theo được không? Không làm theo được thì thêm bước.
- Kỹ thuật: hiện thanh địa chỉ bằng `"tien_ich": true` trong `kich-ban.json` (cửa sổ phóng to, không F11). Máy tự đo đỉnh trang
  (trang đồng bộ chớp hồng) và bù cho mọi tọa độ `xy`, `vung`, trang minh họa. Trong hồ sơ Cốc Cốc dùng quay: TẮT thanh dấu trang
  (Ctrl+Shift+B, vì lộ thư mục riêng) và thanh bên phải của Cốc Cốc; chỉ mở các thẻ của bài. Chạy khô với `KHO_TIEN_ICH=1`.

## Chuột ảo là mặc định
- Mọi lần quay, chạy khô, diễn tập đều dùng chuột ảo của Claude (Playwright, quay_thao_tac.py). Không đặt `"che_do": "tay_that"` khi chưa hỏi.
- Chỉ khi chuột ảo không làm được (trang chặn máy điều khiển, hộp thoại của Windows/Chrome, cần thanh địa chỉ mà chế độ Playwright chưa hỗ trợ...) thì DỪNG, báo người dẫn, chờ người dẫn nhường chuột thật rồi mới quay. Không "báo rồi làm luôn".
- Lý do: bài cài Claude Code/Antigravity (21/11) quay bằng chuột thật làm người dẫn không dùng được máy.
