# Sổ kinh nghiệm quay khóa học

Những cách làm đã chứng minh hiệu quả. Đọc trước mỗi bài. Thêm mục mới bằng `rut_kinh_nghiem.py <bài> --kinh-nghiem "..."`.

## Viết bài
- Cấu trúc tốt (bài 04, người dẫn khen "rất tốt"): thử cách làm sai → nguyên tắc chính thức → bảng minh họa từng phần (sai/đúng) → áp dụng thật trên công cụ → ví dụ thứ hai ở lĩnh vực khác → cách sửa khi chưa đạt → lỗi hay gặp → khung mẫu để chép → tổng kết + bài tập.
- Giọng nhân bản tốc 1,09 đọc khoảng 20 ký tự/giây: 1 phút lời ≈ 1.200 ký tự. Bài 8 phút cần khoảng 7.000–8.000 ký tự lời, không phải 3.000. Đo tổng giọng ngay sau bước giọng.
- Đủ nội dung thật mới kéo dài; không nói lặp cho đủ phút. Thiếu thì thêm ví dụ khác lĩnh vực, lỗi hay gặp, mẹo từ tài liệu chính thức.
- Lời nói về kết quả của AI phải đúng với mọi câu trả lời có thể ra ("chỉ có thể hỏi lại hoặc viết chung chung"), vì mỗi lần Claude trả lời mỗi khác. Chạy khô một lần để xem câu trả lời thật.
- Trang minh họa tự làm bằng HTML (bảng, khung mẫu) đặt trong `<bài>/minh-hoa/`, khổ CSS 1280×720, mở bằng `goto` đường-dẫn-tệp-cục-bộ. Rẻ, đẹp, đổi dễ hơn dựng đồ họa.
- Nhắc lời khuyên chính thức kèm nguồn ("Hướng dẫn của Anthropic khuyên...") làm bài đáng tin.

## Quay trên claude.ai
- Selector ổn định: ô nhập `[data-testid="chat-input"]`, nút gửi `[data-testid="chat-input-send"]`, dòng trong ô nhập `[data-testid="chat-input"] p:has-text("...")`, thu thanh bên `button[aria-label="Hide sidebar"]` (đã thu thì bỏ qua).
- Câu dài thì `dan` (dán), câu ngắn mới `go` (gõ) để thấy chữ chạy.
- Chờ Claude trả lời bằng `cho_xong` với vùng `main`: tự tua nhanh ×2–×7 và hiện chữ "Tua nhanh".
- Mỗi ví dụ mới mở cuộc trò chuyện mới (`goto https://claude.ai/new` có `cho_thay` ô nhập) để Claude không lẫn ngữ cảnh.
- Tài khoản quay riêng gói Pro, giao diện tiếng Anh, đã tắt tìm chat cũ và tạo bộ nhớ. Bài nào dạy Memory thì bật lại lúc quay và tắt sau.
- Không dùng tên doanh nghiệp thật làm ví dụ: dùng tên giả như "Tiệm Tre Xinh".

## Máy và môi trường
- Màn quay màn phụ (ddagrab 1), phóng 150%. Trước khi quay nhắc người dẫn để trống màn này.
- Quay một bài 4 phút mất khoảng 5 phút; dựng khoảng 5–6 phút; nghiệm thu 6 giây.
- Bị ngắt giữa chừng: xem `quay/nhat-ky.txt` biết dừng ở thao tác nào; bản quay đủ thì `--tu dung`.
- Thành phẩm trên 30 MB thì gửi kèm bản nhẹ 720p để người dẫn xem trên điện thoại.

## Giao bài
- Báo thời lượng thật so với kế hoạch, phần máy không kiểm được (phát âm tên riêng, cảm nhận giọng), đường dẫn file.
- Cập nhật trang tiến độ (trạng thái, ghi chú) ngay khi giao và khi người dẫn duyệt.

## Bổ sung (chờ xếp vào mục)
- Từ bài 01 quay bằng chuột, bàn phím thật trên Chrome thường (quay_tay_that.py): claude.ai không chặn. Vị trí trên trang minh họa đo bằng bản ẩn, trên claude.ai dùng số đo sẵn; vùng trong câu trả lời của AI không khoanh được.
- Bài tổng quan (bài 01) chỉ cần khoảng 2 phút 45: 3 trang minh họa + 1 lần thử chat là đủ, không kéo dài.
- Nút giao diện Claude dùng tên có sẵn "claude:<tên>" (the_nhap, nut_cong, chon_model, mic, giong_noi, an_danh, thanh_ben, tb_new, tb_search, tb_projects, tb_artifacts, tb_scheduled, tb_customize, tb_tai_khoan). Mở thanh bên luôn kèm che vùng [8,300,273,373].
- Trang công khai có cuộn (bảng giá) dùng "phim_cuon" (mỗi lần 40 px) để vị trí đo khớp với cửa sổ thật.
- Menu model claude.ai: bấm [data-testid="model-selector-dropdown"], từng model là [role=menuitemradio]:has-text("Opus")..., mức suy nghĩ là [role=menuitem]:has-text("Effort"); đóng menu bằng lệnh phim Escape. Trang mức dùng: https://claude.ai/settings/usage (mở thành hộp cài đặt), chờ text=Current session.
- Không đọc số phiên bản model trong lời (10/11 menu đã lên Fable 5.2, tài liệu hôm trước còn 5.1): nói theo dòng mô tả dưới mỗi model.
- Gửi file vào Claude: lệnh gui_file (đường dẫn tính từ thư mục bài) đính kèm thẳng vào ô nhập, không mở hộp chọn file của Windows; bấm claude:nut_cong rồi phim Escape trước để người xem thấy menu.
- Claude tạo Word, PowerPoint thì tự mở khung xem bên phải: khoanh bằng vung [650,48,620,662], nút tải xuống vung [1180,8,28,28]. Làm PowerPoint mất khoảng 90 giây: cho_xong toi_da 300, on_dinh 5.
- Artifact claude.ai: Claude hỏi quyền xuất bản (nút Allow once), Artifact mở bên phải, ô nhập chọn bằng khung:input >> nth=N kèm xoa; hộp Share nằm trong khung con, có email tài khoản: che vùng [848,224,320,54] từ trước khi bấm Share tới lúc đóng; Share chọn bằng button:has-text("Share"):visible >> nth=-1; khung:text="Only you", khung:text=Anyone with the link, khung:text=Copy private link. Hộp bao của phần tử trong khung con sau khi cuộn bị sai: khoanh bằng vung.
- Bài dạy cài đặt tài khoản (Instructions): xin phép người dẫn sửa tạm, quay xong xóa về trống và kiểm lại; quay lại thì phải xóa trước vì ô đã lưu nội dung lần trước. Trang cài đặt mở bằng https://claude.ai/new#settings/personalization, chờ textarea; lưu bằng button Save changes; Memory: text=Search and reference chats, text=Generate memory from chats, button Manage. Bước chỉ có một câu ngắn mà có khoanh doi + bấm (m4) hay goto + dán + gửi (m7) thì lời phải từ 4 đến 6 giây, không thì nghiệm thu báo dư; sửa bằng cách kéo dài lời, tạo lại giọng, sửa dai_giong và tran trong su-kien.json rồi --tu dung, không cần quay lại.
- Bài dạy cài đặt nên có trước/sau: hỏi một câu khi chưa cài, cài, hỏi lại đúng câu đó trong chat mới; rất dễ thấy tác dụng. Câu trả lời của AI mỗi lần một khác: xem khung kết quả thật sau khi quay, lời nói về kết quả phải khớp đúng điều thấy trên màn, lệch thì sửa lời, tạo lại giọng bước đó rồi --tu dung.
- Projects: trang https://claude.ai/projects có dự án thật của người dẫn, phải che cả danh sách. New project mở hộp (Name your project, Describe your project, Create project). Trang dự án: button[aria-label="Edit instructions"] mở hộp, textarea, Save instructions; button[aria-label="Add files"] (exact) mở menu, rê vào Upload from device mới hiện Files/Folder; tải file bằng gui_file có "qua": [role=menuitem]:has-text("Files"). Vùng che riêng tư soát bằng khung 0,1 giây quanh lúc mở, đóng hộp và chuyển trang.
- Che đúng chữ: tên dự án trên https://claude.ai/projects là `main a[href*='/project/'] span.truncate`. Che bật "tu_goto" (từ lúc mở trang), vùng nằm dưới hộp thoại thì tắt lúc hộp mở (không thì thành vệt mờ trên hộp). Soi khung 0,1 giây quanh lúc trang hiện, hộp mở, trang chuyển. Sửa giờ che trong su-kien.json rồi --tu dung, không cần quay lại.
- Dò giờ chuyển trang trong bản quay thô: cắt `fps=10,tile` quanh mốc trong quay/tho.mp4; giờ sự kiện = giờ trong tho.mp4 trừ mốc khung chớp đồng bộ (dòng "đồng bộ: khung …s").
- Skills: thanh bên → a[href$="/customize"] mở /customize/skills (tab Discover mặc định); tab Yours: 'Created by you' là skill riêng của người dẫn (chua-kichban, suviet-kichban) phải che bằng chu_trong "main *" + chi; From Anthropic & Partners: skill-creator, google-workspace, deep-research, import-memory, morning. Nhờ làm Excel thì dòng thao tác (main button[data-cds-row-toggle]) ghi Loaded skill xlsx. Mở chat mới qua thanh bên: a[href="/new"]:has-text("New").
- Tạo skill bằng trò chuyện: thẻ "Save skill" (tên /…, mô tả, Content mở ngay trong thẻ, Dismiss, Save) → "Saved as /…"; nhắn sửa → thẻ "Update skill" (Replaces your current…, nút Update); chat mới hỏi tự nhiên → "Loaded skill <tên>"; gõ / trong ô chat hiện skill. Skill trùng tên với skill đã lưu thì thẻ thành Update: lần quay sau đặt tên skill khác trong câu lệnh.
- Mở claude.ai quá nhiều lần trong ngày thì Cloudflare hiện "Verify you are human": nhờ người dẫn tự bấm trong cửa sổ quay (máy kêu bíp, chờ 3 phút), không tự bấm.
- Quay bằng chuột thật khi Cloudflare chặn: ảnh mẫu nút cắt từ bản quay trước (cùng khổ 150%) để trong <bài>/mau/, dùng "anh:mau/<tên>.png" cho bam, khoanh, sau_thay, sau_mat; mở chat mới bằng phím Control+Shift+O (không phải mở thanh bên có tên chat riêng). Chế độ này chưa quay lại từng đoạn được: lỗi giữa chừng phải quay lại cả bài.
- Skill trên claude.ai: Save và Update đều bắt mở Content trước; Update có thêm khung xác nhận "Update skill". Lần quay sau tạo skill trùng tên thì thẻ thành Update: xóa skill thử trước (Customize → Skills → Yours → ⋯ → Remove → Remove), chụp kiểm từng bước, đừng bấm hai cú liền.
- Thẻ xin phép của kết nối: 'Claude wants to use <công cụ> from <dịch vụ>' với Decline / Allow once / Always allow; chờ bằng lệnh cho_anh, không dùng cho_xong (nút Stop vẫn hiện lúc chờ duyệt)
- Lệnh mới chế độ chuột thật: cho_anh (chờ ảnh mẫu, tự tua), che giu + che_het, chọn xy:x,y, phím Control+W quay về tab trước
- Claude in Chrome: trang claude.ai/chrome/installed có hộp thư mẫu an toàn để quay; menu chế độ quyền Manual/Auto nhớ giữa các lần; Manual mở trang mới hỏi Allow once / Always allow for this website / Deny, có thể hỏi 2 lần
- Quy trình mới chạy tốt: diễn tập 1 phút bắt lỗi nút, hỏng giữa bài chỉ quay lại từ đoạn lỗi (bài 12 quay lại đoạn t3 hai lần, giữ phần đầu)
- Facebook: quay trên Cốc Cốc hồ sơ người dẫn đã đăng nhập (trinh_duyet coccoc), chạy khô bằng kho_fb.py chụp màn quay để đo; trang hay đổi bố cục thì dùng ảnh mẫu, không dùng tọa độ cố định
- Trình quản lý quảng cáo: hover làm nút đổi màu, khoanh bằng ảnh mẫu thì đừng di chuột lên nút đó trước
- Hộp chọn mục tiêu nằm giữa khung, không đổi theo dải thông báo: dùng tọa độ cố định được; cuộn trong hộp tới đáy cho thấy đủ 6 mục tiêu
- nhân bản hay lỗi SSL tạm thời: chạy tao_giong lặp tối đa 3 lần, chỉ quay khi không còn ✘
- Bài dạy tải phần mềm: gõ địa chỉ thật trên thanh địa chỉ (phim Control+T/Control+L, go, Enter khong_phai_gui), phóng + khoanh vùng [125,-39,w,30]; ô tải xuống của Chrome hiện ở CSS [878,-5,322,68], nút mũi tên [1168,-39,30,30]; không bấm lại nút mũi tên (đóng mất ô). Trước khi quay xóa lịch sử tải của hồ sơ sạch (bảng downloads trong Default/History) và cất file tải thử khỏi F:\Downloads để tên file không thành (1).
- Sửa lời cho đúng đối tượng (người đã mua Gemini) thì giữ nguyên kịch bản, chỉ tạo lại giọng câu đổi rồi quay lại cả bài; vùng che thanh địa chỉ (lỗi 74) phải thêm lại sau mỗi lần quay mới
- Bài cài phần mềm: người dẫn quay phần chạy file cài trên máy ảo, Claude ghép bằng ghep_quay_ngoai.py với giọng Google; đặt khoanh theo khung 0,5 giây vì hộp thoại chỉ hiện 1-2 giây
