# Luật phong cách (đúc kết từ VM0001 và VM0002)

Hai kiểu video dùng chung bộ dựng nhưng **không trộn luật**:

| | Người thật nói (VM0001) | Chia sẻ kiến thức (VM0002) |
|---|---|---|
| Hình chính | Video thật, giữ nguyên nền gốc | Đồ họa trên nền màu, xen cửa sổ phát tư liệu |
| Chữ | Đặt thẳng lên hình, có bóng gọn, **không hộp nền** | Chữ động từng từ, thẻ, sơ đồ |
| Phụ đề cả câu | Có, 1–2 dòng | Không; chỉ có dải chú thích ngắn |
| Màu nhấn | Vàng `#FFD870` (kiểu `vang`, `lon-vang`) | Cam, xanh, đỏ theo bảng dưới |
| Tiếng động | Vài tiếng, tự chọn mốc | Tự lấy từ bảng cảnh |

## Màu

| Vai trò | Mã màu |
|---|---|
| Nền kem / nền đen | `#F3F1EA` / `#0E0E10` (nền có chấm mờ, trôi rất chậm) |
| Chữ | `#141414` |
| Nhấn chính: cam | `#E8622C` |
| Từ khóa: xanh dương | `#2456E8`, **một từ khóa cho mỗi ý** |
| Cảnh gây ấn tượng mạnh: đỏ cam | `#F04B33` |
| Xanh lá | `#2E8B57`, chỉ dùng cho ý tăng trưởng |

Một cảnh có tối đa 3 màu nhấn. Trên video thật, màu cam khó đọc trên tường sáng nên dùng vàng `#FFD870`. Ở VM0001, vàng tương phản với tường 3,8–3,9 lần, còn màu vàng cam thử trước chỉ được 2,5–2,9 lần. Nền video khác thì phải xem lại trên ảnh mẫu.

## Chữ

- Ghép **chữ đậm không chân** (Be Vietnam Pro) với **một** từ nghiêng có chân (Newsreader) để tạo giọng điệu. Từ nối thì nhỏ và xám. Nhãn nhỏ dùng JetBrains Mono.
- Từ khóa to gấp 1,4–1,5 lần chữ thường. Tối đa 3 dòng, mỗi dòng có 1–3 từ nổi bật.
- Chữ quá dài sẽ tự thu nhỏ (thấp nhất 60%) rồi xuống dòng. Nếu chữ bị thu nhiều thì **rút gọn chữ**, không cố nhồi.
- Chiều cao dòng từ 1,25. Không cắt mất dấu.

## Nhịp

- Cứ 2–4 giây thì đổi chữ hoặc hình, theo chỗ ngắt hơi của câu. Mỗi cảnh thường dài 1,5–7 giây. Sơ đồ nhiều nhánh có thể dài hơn (cảnh dài nhất của VM0002 gần 20 giây), miễn là trong cảnh luôn có thứ mới hiện ra.
- Xen cảnh giải thích với cảnh bằng chứng: cửa sổ phát tư liệu 5–7 giây.
- Các từ cách nhau 0,15–0,3 giây và **hiện đúng lúc giọng nói tới**. Ưu tiên ghi `"@cụm từ"` thay vì tự gõ số giây.

## Chuyển động (có sẵn trong bộ dựng, không cần chỉnh)

- Chữ vào trong 15 khung hình, trượt lên 0,45 lần cỡ chữ và rõ dần (mờ 9 → 0 px). Từ khóa có thể thêm `"h": "phong"`. Chữ thoát trong 0,25 giây.
- Thẻ và nút nảy nhẹ. Đường nối vẽ trong 0,5–0,8 giây rồi có chấm sáng chạy theo.
- Chuyển cảnh: `cat` (cắt thẳng), `quet` (quét 14 khung hình), `mo` (hiện dần 10 khung hình). Đổi màu nền thường dùng `quet` và có tiếng vút.

## Bố cục

- Gom nội dung quanh giữa khung bằng `dich_y` của cảnh, chừa 150 px phía trên và dưới.
- **Cửa sổ tư liệu:** viền trắng 9 px, bo góc 32 px. Chiếu gần kích thước gốc, phóng tối đa 1,1 lần. Tư liệu rộng khoảng 900 px thì cửa sổ không rộng quá 1000 px.
- Tư liệu ngắn hơn cảnh thì phát chậm lại (`toc_do` từ 0,7) và lặp (`lap`). Không để hình đứng yên.

## Riêng video người thật

- **Giữ nguyên nền gốc:** không làm mờ, không phủ hạt, không làm nhạt. Ảnh chèn (`nen-anh`) có thể tối đi một chút (`toi`) để đọc được chữ; hình người nói thì không.
- Phóng hình theo đoạn câu, từ 1,00 đến 1,25 lần. Cận mặt thì khai `mat` (0,42–0,50) để mắt nằm gần giữa khung. Đổi cỡ bằng cắt thẳng.
- Chữ nhấn ở nửa trên, `y` 110–420, phía trên đầu. Con số lớn khoảng `y` 1090, nhãn 1315, khi nền là ảnh chứ không phải mặt người nói.
- **Phụ đề:** tối đa 2 dòng, ngắt theo nghĩa, không để dòng chỉ có một từ. Dùng cỡ 54, `y` 1470, `x` 120, rộng 840 (bộ dựng tự đặt).

## Tiếng

- **Nhạc theo mức giọng:** nhạc thường thấp hơn giọng 20 dB, VM0001 là 19, VM0002 là 15 (người xem muốn nhạc to hơn). Lúc nghỉ nói, nhạc tăng 3 dB. Nhạc vào dần 3 giây, tắt dần 4 giây.
- **Để nhạc lắng** ở câu quan trọng, ví dụ lời mời cuối video (`lang_nhac`).
- **Bốn tiếng động tự tạo, không dùng file ngoài:** vút (đổi màu nền), gõ phím (thẻ trích dẫn), tích (nút sơ đồ hiện ra), nhấn (số đếm tới đích). Video người thật chỉ dùng vài tiếng; VM0001 có 4 tiếng.
- **Chuẩn âm lượng:** −16 LUFS, đỉnh không quá −1,5 dB, đo hai lượt. Tiếng động lệch tối đa 0,05 giây.
- Chỉ dùng nhạc có quyền rõ ràng.
