---
status: current
version: 2.0.0
updated: 2026-12-02
owner: Founder Đức Tuệ Nam
---

# BỘ QUY TẮC SẢN XUẤT & KIỂM ĐỊNH CHẤT LƯỢNG TÀI NGUYÊN (ZERO-TOLERANCE QA GATE v2.0)

> **Bắt buộc cho mọi AI từ khâu VIẾT PROMPT TẠO ẢNH/VIDEO đến khâu SOI MẮT TRƯỚC KHI NHẬP KHO `ban-chuan/tai-nguyen/`!**
> **Nguyên tắc tối cao:** Chúng ta hoàn toàn có thể tạo lại ảnh/video mới rất nhanh. Do đó **TUYỆT ĐỐI KHÔNG TẬN DỤNG TÀI NGUYÊN LỖI** — cứ **vô lý với quy luật thực tế hoặc nghi ngờ nhẹ là LOẠI NGAY** và ghi mã vào danh sách tạo lại (`_kho-nang/bao-cao/v<N>/danh_sach_anh_video_loai.md`).

---

## PHẦN 1 — 10 TIÊU CHUẨN KIỂM ĐỊNH CỨNG (BẮT BUỘC SOI MẮT 100%)

| # | Tiêu chuẩn | Cách kiểm tra bắt buộc | Dấu hiệu LOẠI NGAY (Zero Tolerance) |
|---|---|---|---|
| **1** | **Giải phẫu cơ thể người** *(Lỗi nặng nhất)* | Đếm đủ chi, khớp & ngón của MỌI người trong khung hình (kể cả em bé, người ở nền). | Thiếu chân/tay (thợ xây cụt chân sau xô vữa `AN0738`), thừa/chắp tay (`AN0864` 4 cổ tay quanh tràng hạt), cánh tay dài bất thường (`AN0177`), thừa ngón (>5 ngón), mắt lệch, răng/mồm biến dạng. |
| **2** | **Vật lý, Trọng lực & Điểm tựa đạo cụ** | Kiểm tra điểm tiếp xúc của tay – dụng cụ – vật thể và chiều dòng chảy/đỡ nặng. | Vặn ốc/viết phấn giữa không trung (`CA0252`, `AN0441`, `CA0294`); ô/áo/đồ vật bay lơ lửng không người đỡ (`AN0505`, `AN0380`); mỏ lết gãy khúc (`AN0387`); cầm núm nắp nhấc cả ấm nước sôi/bình thủy tinh bỏ trống quai (`AN0309`, `AN0566`, `AN0648`); ấm 2 vòi (`AN0549`); dí diêm cháy vào ngón tay (`AN0880`); xe máy ghép ngược đầu-đuôi (`AN0451`, `AN0710`). |
| **3** | **Kiến trúc, Công năng & Chiều thiết bị thực tế** *(Nâng cấp v2.0)* | Đặt mình vào vai kiến trúc sư & người sống thật tại Việt Nam để soi công năng không gian. | **Cửa sổ lá sách gỗ mở ngược vào trong nhà** (`AN0114`, `CA0264`); **cục nóng điều hòa quay quạt thổi vào trong ban công** (`AN0094`); **mặt tiền "cổng Doraemon"** đứng trơ trọi nhìn xuyên kính ra cây/đường bên kia không có thân nhà (`AN0131`); **đầu giường kê chắn kín cửa kính ra ban công** (`AN0239`); bảng trắng treo sát trần trên đầu cửa sổ (`AN0612`); ống xả bồn rửa lộ lơ lửng trước mặt tủ (`CA0249`). |
| **4** | **Lớp trước–sau (Depth Layering) & Phối cảnh kính** *(Nâng cấp v2.0)* | Soi ranh giới giữa người – mặt bàn/quầy và không gian nhìn qua vách kính/cửa sổ. | Mặt bàn mỏng lơ lửng cắt ngang người, thân áo đè xuyên cạnh bàn hoặc mất tay sau bàn (`AN0168`); 2 mặt trời / 2 đường chân trời qua khung kính (`AN0643`); nửa trên và nửa dưới vách kính biến thành 2 không gian khác nhau (`AN0646`). |
| **5** | **Ngoại hình, Tóc tai & Diện mạo chuyên nghiệp** *(Nâng cấp v2.0)* | Soi độ gọn gàng của tóc, trang phục, thần thái nhân vật. | Nhân vật văn phòng/dịch vụ tóc rối bù xù kém thẩm mỹ (`AN0019`), quần áo xộc xệch, dáng đứng gượng gạo không hợp bối cảnh nghề nghiệp. |
| **6** | **Chữ rác, Dụng cụ đo & Watermark AI** | Soi biển hiệu, nhãn chai, màn hình, bàn phím, đồng hồ/cân và 4 góc khung hình. | Chữ AI "giun dế" lộ liễu ở tiền cảnh (`CA0105`), bàn phím méo/sai chữ cái (`CA0106`), mặt cân đồng hồ trắng trơn mất kim/số (`AN0814`), **logo sao Gemini / watermark công cụ AI** ở góc ảnh/video. |
| **7** | **Bố cục 9:16 & Vùng đặt chữ** | Kiểm tỉ lệ dọc, bối cảnh hợp lý và khoảng trống đầu/chân. | Bố cục vô lý (áo mưa + ủng đặt trên ghế giữa nền ướt `CA0313`), chia đôi khung giả (split-screen), chụp quá sát mép không còn vùng đặt chữ nhấn (20% trên) và phụ đề (25% dưới). |
| **8** | **Chính sách nền tảng & Thuần phong mỹ tục** | Đánh giá rủi ro bị Facebook/TikTok/YouTube bóp tương tác. | Hở lưng trần / da thịt nhạy cảm, hình ảnh phản cảm, bạo lực hoặc y tế gây sợ hãi. |
| **9** | **Tính chân thực Việt Nam** | Soi ánh sáng, làn da, trang phục, đạo cụ đặc thù Việt Nam. | Da quá bóng "nhựa" CGI/3D giả khi là ảnh chụp, bối cảnh phương Tây/Trung Quốc lộ liễu không khớp đời sống Việt Nam, khuôn mặt giống người nổi tiếng. |
| **10** | **Ổn định khung hình (Video) & Chuẩn kỹ thuật** | Xem ít nhất 3 mốc (đầu–giữa–cuối) và chạy `kiem_kho.py`. | • **Video:** Không chảy tay/mặt, không vật thể xuất hiện đột ngột, không khung đen đầu/cuối, dọc `720×1280`, `24fps`, H.264 `yuv420p`, **tắt tiếng (`-an`)**.<br>• **Ảnh:** Dọc `1080×1920`, **WebP q=90**, kèm `xem-truoc/<MA>.jpg` 360px.<br>• **Tên tệp:** `<MA>_<slug-khong-dau>.<ext>` (≤ 32 ký tự, không dấu, không tên công cụ). |

---

## PHẦN 2 — 6 QUY TẮC VIẾT PROMPT PHÒNG LỖI NGAY TỪ ĐẦU (PRE-GENERATION GUARDRAILS)

> Áp dụng bắt buộc cho mọi AI/người viết prompt tạo ảnh & video mới (kể cả lô bổ sung `v4` trở đi) để giảm >80% tỷ lệ hỏng ngay từ bước sinh hình:

1. **Khóa chặt Điểm tựa & Điểm tiếp xúc vật lý:**
   - KHÔNG viết chung chung *"đang vặn ốc"*, *"đang rót trà"*, *"đang sửa điện"*.
   - PHẢI viết rõ điểm tựa: *"đầu cờ lê kẹp khít vào con ốc gắn chặt trên trục bánh xe máy"*, *"tay phải nắm chắc vào QUAI ấm gốm bên hông, tay trái giữ nhẹ nắp ấm"*, *"viết bút lông lên mặt bảng trắng lớn gắn cố định trên tường ngay trước mặt"*.
2. **Khóa chặt Chiều kiến trúc & Thiết bị chuẩn Việt Nam:**
   - **Cửa sổ lá sách gỗ:** luôn ghi rõ *"hai cánh cửa sổ lá sách gỗ mở đẩy RA PHÍA NGOÀI đón nắng, nhìn từ trong phòng ra vườn"*.
   - **Cục nóng điều hòa:** luôn ghi rõ *"cục nóng điều hòa gắn khung sắt bên ngoài ban công, mặt quạt tròn hướng thẳng RA NGOÀI TRỜI, thợ đứng bên hông kiểm tra ống đồng"*.
   - **Mặt tiền cửa hàng:** luôn ghi rõ *"mặt tiền nhà phố 2 tầng xây kín tường hai bên, bên trong lớp cửa kính thấy rõ kệ hàng và ánh đèn ấm bên trong cửa hàng (không nhìn xuyên ra ngoài trời)"*.
   - **Phòng ngủ/Resort:** luôn ghi rõ *"đầu giường kê áp sát tường chắc chắn bên cạnh, cửa kính ban công nhìn ra biển mở thoáng hoàn toàn, không vật cản lối đi"*.
3. **Khóa chặt Lớp Người – Quầy/Bàn đặc liền khối:**
   - Khi chụp nhân vật đứng sau bàn/quầy (dược sĩ, lễ tân, tư vấn viên): ghi rõ *"quầy thuốc liền khối kín phía trước cao ngang eo, hai bàn tay nhân vật đặt tự nhiên lên mặt quầy"* — tránh để AI vẽ mặt bàn mỏng lơ lửng cắt ngang vạt áo.
4. **Nguyên tắc Tối giản Số Chi & Số Vật Cầm Nắm:**
   - Trong khung cận cảnh chỉ dùng tối đa **1 người (2 tay) + 1 vật chính**.
   - Tránh yêu cầu 1 nhân vật vừa bế em bé vừa cầm nhiều đồ rời lơ lửng trên cùng 1 tay; nếu cần chọn đồ thì đặt đồ trên kệ/bàn trước mặt.
5. **Khóa Diện mạo & Tóc tai gọn gàng:**
   - Với chân dung văn phòng, chuyên gia, chủ shop, dịch vụ: luôn thêm cụm *"tóc chải gọn gàng, khuôn mặt sáng tự nhiên, trang phục phẳng phiu chỉn chu"*.
6. **Cấm cận cảnh Chữ nhỏ / Mặt số chi tiết & Cấm Watermark:**
   - Với màn hình máy tính, bàn phím, cân đồng hồ, biển hiệu: chọn góc máy trung cảnh hoặc xóa phông nhẹ (`shallow depth of field`), không để màn hình code hay mặt cân trống trơn chiếm tiền cảnh; cắt/loại tuyệt đối mọi tệp dính logo góc (Gemini sparkle, Veo, Runway, v.v.).

---

## PHẦN 3 — QUY TRÌNH SOÁT 2 VÒNG BẮT BUỘC TRƯỚC KHI NHẬP KHO

1. **Vòng 1 — Soi lưới 3×3 sắc nét 100%:** Ghép ảnh (hoặc khung đại diện video) thành bảng lưới 3×3 có gắn mã lớn, soi mắt từng ô theo đủ **10 tiêu chuẩn** ở Phần 1.
2. **Vòng 2 — Phóng to 1:1 mọi ô nghi ngờ & Loại dứt khoát:**
   - Mọi ô `NGHI_NGO` bắt buộc mở xem phóng to 1:1; cứ có lỗi vật lý, kiến trúc, công năng hoặc giải phẫu → **loại thẳng khỏi `ban-chuan/` và `chi-muc.csv`** (di chuyển sang `_kho-nang/da-loai-bo/<ngay>/` để lưu vết).
   - Ghi rõ `Mã | Lý do loại` vào biên bản để lập danh sách tạo lại chuẩn xác ở đợt tiếp theo.
   - Chạy `python -I -X utf8 cong-cu/kiem_kho.py` (phải ra `KHO SẠCH`) và `python -I -X utf8 cong-cu/bao_cao_kho.py` để cập nhật `docs/BANG_QUAN_TRI_KHO.md`.


---

## PHẦN 4 — QUY TRÌNH VÀNG "VẼ LẠI ẢNH THẬT 9:16" (REFERENCE-GROUNDED 90/10 — ĐÃ KIỂM CHỨNG 10/10)

> **Kết quả thực nghiệm 2026-12-02:** Áp dụng quy trình này trên đúng **10 bài thi khó nhất** từng bị lỗi nặng nhất đạt **10/10 (0% lỗi vật lý/giải phẫu/kiến trúc)**. Áp dụng bắt buộc cho toàn bộ các lô vẽ lại ảnh mẫu & sản xuất kho mới từ `v4` trở đi.

### Nguyên lý cốt lõi
**Không bao giờ vẽ chay theo mô tả chữ.** Luôn tìm ảnh chụp thật trên Google và truyền chính ảnh chụp thật đó vào làm nền tham chiếu để vẽ lại:
1. **Tìm & sàng lọc ảnh mẫu thật:** Tìm bằng đúng từ khóa tiếng Việt, tải 2–3 ứng viên và xem từng ảnh; **loại ngay ảnh mẫu nào tự nó đã sai điểm vật lý** (ví dụ kính chỉ phản chiếu phố, quầy kính trong thay vì quầy đặc).
2. **Chốt 3 điểm vật lý bắt buộc:** Chọn ảnh mẫu thể hiện rõ nhất trạng thái vật lý cần giữ, viết ngắn 3 điểm vật lý bắt buộc trước khi vẽ.
3. **Vẽ lại tỉ lệ 90% cấu trúc / 10% biến đổi sạch bản quyền:**
   - **Giữ ~90%:** bố cục, góc máy, kiến trúc, chiều mở cửa/hướng thiết bị, điểm tiếp xúc tay–dụng cụ, lớp trước–sau người–quầy.
   - **Thay ~10%:** khuôn mặt người mẫu, màu áo, màu tường, phụ kiện tương đương — và **bỏ sạch 100% logo, tên hãng, chữ viết**.
4. **Chuẩn hóa khung dọc `1080×1920` (9:16):** Crop thông minh giữ trọn chủ thể, chừa thoáng vùng đặt chữ trên/dưới.
5. **Soi kiểm trước khi giao:** Zoom kỹ vùng bàn tay và điểm tiếp xúc dụng cụ, đếm các chi tiết có số lượng (số tầng nhà, số vòi ấm, số thùng hàng), đặt cạnh ảnh mẫu đối chiếu.

### 2 chiến thuật xử lý khi model lặp lỗi
- **Khi model lặp mãi 1 lỗi vật lý** *(ví dụ cửa lá sách cứ gập vào trong 2 lần liền)*: đổi ảnh mẫu khác thể hiện trạng thái đúng rõ ràng hơn rồi lật góc nhìn mà giữ nguyên trạng thái đúng.
- **Khi lệch 1 chi tiết phụ** *(ví dụ thừa 1 tầng nhà)*: sửa bằng một lượt chỉnh trực tiếp (inpaint/edit) trên chính ảnh đã đạt, giữ nguyên toàn bộ phần đã đúng.
