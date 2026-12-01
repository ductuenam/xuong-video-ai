# Quy trình video chia sẻ kiến thức (theo VM0002)

## 1. Lời đọc

- Mở bằng kết quả hoặc điều bất ngờ, **nói ngay trong 3 giây đầu**. Sau đó mới giải thích.
- Mỗi câu một ý, viết như đang nói. Xen giải thích với ví dụ, bằng chứng. Cuối video chốt một lựa chọn hoặc một việc để thử ngay.
- Câu chữ phải tự nhiên trong tiếng Việt. Tham khảo tài liệu nước ngoài thì hiểu ý rồi viết lại, không dịch từng chữ. Ưu tiên từ người xem đã quen; tên riêng giữ đúng cách viết.
- Đọc thử thành tiếng. Câu nào vấp thì sửa trước khi làm giọng.

Có giọng thật thì ưu tiên dùng. Đổi câu mở đầu hoặc một đoạn giữa thì nên thu lại đoạn đó **với cùng micro, cùng chỗ ngồi**. VM0002 thay phần mở đầu và nối bằng 35 mili giây hòa tiếng, chỉnh 0,9 dB cho bằng nhau. Skill này không tự ghép giọng, nên cần một file thu hoàn chỉnh.

## 2. Chia cảnh

Chia theo ý và chỗ ngắt hơi trong lời. Mỗi cảnh thường dài 1,5–7 giây; trong cảnh dài phải liên tục có chữ, hình mới.

Nhịp của VM0002, dùng để tham khảo:

| Phần | Cảnh | Nền |
|---|---|---|
| Mở đầu | Tên chủ đề → chữ khổng lồ → con số lớn (3 cảnh trong khoảng 8 giây) | `hoang-hon` → `do` → `xanh` |
| Vì sao đáng xem | Ý chính, sơ đồ, các bước sẽ làm | `kem` |
| Bằng chứng | Giới thiệu ngắn → cửa sổ tư liệu → kết quả → nguồn hoặc số liệu | `kem` và `den` |
| Khả năng | Lưới 12 thẻ, mỗi thẻ một ví dụ | `kem` |
| Cách làm | Một sơ đồ lớn, nhánh hiện dần theo lời, cuối cùng khoanh nhánh được chọn | `den` |
| Chốt | Ghép các phần → lý do → lựa chọn | `kem` |

Chọn kiểu cảnh trong `assets/mau/huong-dan-tung-buoc/MAU.md`. **Không dùng một kiểu cho cả video:** hai cảnh liền nhau nên khác bố cục hoặc khác loại hình. Đổi nền khi chuyển sang phần mới.

## 3. Chữ, sơ đồ, tư liệu

- **Chữ hiện đúng lúc nói tới từ đó.** Dùng `"@cụm từ"` cho giờ đổi cảnh, từ khóa, nút và đường nối. Chữ chỉ để trang trí thì ghi `"neo": ""`.
- Một màn hình chỉ giữ một ý. Nói sang ý khác thì đổi chữ, dù cửa sổ tư liệu vẫn chạy.
- **Cửa sổ tư liệu:** phát 5–7 giây, kèm tiêu đề ngắn và dải chú thích nói rõ **đây là gì**. Có số lượt xem hay kết quả thì phải thấy nguồn và kiểm lại số. Ảnh chụp màn hình phải che tên, số điện thoại, email của người khác.
- **Sơ đồ:** nút hiện trước, đường nối theo sau. Lời giải thích tới đâu thì hiện tới đó. Khi chọn một nhánh, làm mờ các nhánh khác hoặc khoanh nhánh được chọn.
- **Ngắt dòng theo nghĩa.** Không tách từ ghép, tên riêng hay con số khỏi đơn vị.

## 4. Nhạc và tiếng động

- Chọn nhạc không lời, nhịp rõ. VM0002 dùng nhạc điện tử 124 nhịp/phút, thấp hơn giọng 15 dB. Nhạc ngắn hơn video thì nối vòng đúng phách: `phach` = 60 / nhịp, `so_phach` là số phách một vòng. Không chắc nhịp thì bỏ cả ba mục nối vòng (xem `bang-canh.md` mục 5).
- **Tiếng động tự lấy từ bảng cảnh** nên luôn trùng lúc hình đổi. VM0002 có 7 vút, 23 tích, 1 nhấn; tiếng gõ phím chỉ có ở thẻ trích dẫn. Thấy nhiều tiếng quá thì bớt hình động hoặc tự ghi `su_kien`.

## 5. Sửa nhỏ

| Việc cần sửa | Làm gì |
|---|---|
| Nhạc to/nhỏ, đổi nhạc, tiếng động | Sửa `tieng.json`, chạy `lam_video.py "<dự án>" tieng`. Giữ nguyên hình nên rất nhanh; bản cuối của VM0002 được sửa theo cách này |
| Chữ, hình ở một cảnh (video đã dựng bằng `--it-bo-nho`) | Sửa `bang-nhap.json`, chụp đúng chỗ bằng `anh-mau --khung <số khung>`, rồi chạy `doan --doan <khung đầu>,<khung cuối>`. Lấy trọn cảnh, dư 14 khung sang cảnh sau vì có chuyển cảnh |
| Chữ, hình ở một cảnh (video dựng cách thường) | Sửa `bang-nhap.json`, chụp đúng chỗ, rồi chạy lại `video` |
| Đổi lời hoặc giọng | Duyệt lại phần lời đã đổi, làm giọng với **tên video mới**, chép `bang-nhap.json`, `tieng.json` và `tu-lieu/` sang dự án mới, sửa `giay` và các mốc ghi bằng số, rồi `anh-mau`, `video` |

Số khung = số giây × 30. **Chỉ kiểm chỗ vừa đổi. Có file là gửi ngay.**
