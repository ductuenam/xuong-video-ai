# Quy trình giữ lời thật (theo VM0001)

## 1. Chọn lần nói tốt

`nghe.txt` ghi từng câu có giờ và các khoảng lặng. Đọc hết rồi mới chọn.

- **Giữ trọn câu, trọn hơi.** Một ý nói nhiều lần thì giữ lần trọn câu và rõ nhất. VM0001 có nhiều câu nói lại; bản cuối dùng lần nói lại trọn vẹn.
- **Bỏ:** câu nói dở, câu lặp, khoảng chờ dài, phần trước câu đầu và sau câu cuối.
- **Giữ nhịp thật:** chừa khoảng lấy hơi giữa các câu. Không cắt sát từng khoảng lặng, video sẽ bị dồn.
- **Điểm cắt nằm trong khoảng lặng**, chừa khoảng 0,1–0,3 giây trước từ đầu và sau từ cuối.
- Không đảo thứ tự hay ghép câu làm đổi nghĩa.

Gửi người dùng **lời sau khi cắt** và **danh sách chỗ bỏ, kèm lý do**. Hỏi lại cách viết tên riêng, con số. Chờ đồng ý.

## 2. Ghi lời duyệt và cắt

Trong dự án, ghi hai tệp:

- `loi-duyet.txt`: lời đã duyệt, đúng từng từ đã nói, đúng chính tả và tên riêng. Mỗi câu một dòng.
- `cat.json`:

```json
{
  "doan": [[0.45, 5.32], [5.59, 11.74]],
  "bo": [[5.32, 5.59, "khoảng lặng"]],
  "chinh_mau": ""
}
```

Số giây tính theo file quay. Chạy `cat_loi.py cat "<dự án>"`, máy sẽ:

- cắt hình và tiếng **cùng một chỗ**, đúng ranh giới khung hình, nên không lệch môi;
- nối tiếng êm: vào dần 10–15 mili giây, ra dần 20–30 mili giây;
- khớp giờ từng từ với lời đã duyệt rồi **đo lại từ đầu câu trên sóng âm**. Máy nghe hay báo sai giờ từ đầu tiên sau khoảng nghỉ.

Đọc kết quả. Lời khác nhiều so với tiếng thì sửa lời cho đúng tiếng hoặc sửa điểm cắt, không ép cho khớp.

## 3. Màu

Mặc định để `"chinh_mau": ""` để giữ màu gốc. Chỉ chỉnh khi da hoặc tường bị ám màu rõ:

1. Chỉnh **rất nhẹ và đều cho cả video**. Riêng VM0001 dùng công thức dưới đây để bớt đỏ và sáng lên một chút:

   `eq=brightness=0.03:contrast=1.04:saturation=1.0:gamma=1.04,colorbalance=rm=-0.03:gm=0.012:bm=0.02:rs=-0.02:gs=0.0:bs=0.015`

   **Đây là công thức của riêng cảnh quay đó, không phải mặc định.** Video khác phải tự chỉnh theo hình của nó.
2. Ghi công thức vào `chinh_mau`, chạy lại `cat`, rồi `cat_loi.py so-mau "<dự án>"`. Xem ảnh trước/sau ở 3 chỗ.
3. Da phải tự nhiên, đồ trắng không ngả màu, vùng sáng không mất chi tiết. Không chắc thì bỏ chỉnh màu.
4. Gửi ảnh trước/sau cùng ảnh mẫu để người dùng duyệt.

## 4. Bố cục: cả video là một cảnh

- **Nền là video thật:** lớp `nen-video` dùng `"nguon": "cat.mp4"`, dài hết video. Cảnh ghi `"nen": "den"`, `"troi": 0`.
- **Cỡ hình:** đổi theo đoạn câu, từ 1,00 đến 1,25 lần. Phóng thật chậm trong một đoạn (`z0` → `z1`), chuyển đoạn bằng cắt thẳng. Nên đổi cỡ đúng điểm nối để che vết cắt. Câu quan trọng thì cận hơn, khai `mat`.
- **Chữ nhấn:** chỉ cho tên, vai trò, con số, hành động chính và lời mời. Mỗi lần 1–3 dòng, đặt phía trên đầu (`y` 110–420), có `"toi": true, "bong": true`. Từ chính dùng `vang` hoặc `lon-vang`.
- **Sơ đồ nhỏ:** chỉ dùng khi câu nói nêu 2–3 việc nối tiếp nhau, đặt ở phía trên.
- **Ảnh thật:** chèn bằng `nen-anh`, tiếng nói vẫn chạy. Mỗi ảnh khoảng 1,5–3 giây, minh họa đúng câu đang nói. Ảnh giữ nét và có thể lia chậm. Chỉ làm tối (`toi`) ảnh có chữ đặt lên; VM0001 dùng 0,12 và 0,36. Số đếm lớn đặt trên ảnh, khoảng `y` 1090, nhãn khoảng 1315.
- **Đoạn cuối:** quay về mặt người nói, hiện tên và lời mời, chữ không che mặt.

## 5. Phụ đề

Khai mục `phu_de` (xem `bang-canh.md` mục 4), đúng toàn bộ lời đã duyệt.

- Mỗi lần hiện 1–2 dòng. Ngắt theo nghĩa, không tách từ ghép, tên riêng hay con số khỏi đơn vị.
- Không để dòng chỉ có một từ. Dòng quá dài thì tách thành hai lần hiện.

## 6. Nhạc và tiếng động

- Chọn nhạc không lời, nhẹ, ít đổi nhịp. VM0001 dùng nhạc ấm áp, thấp hơn giọng 19 dB (`"nhac_db": -19`).
- Cho nhạc lắng ở lời mời cuối bằng `lang_nhac`.
- **Tự chọn vài tiếng động** bằng `su_kien`, đặt đúng lúc hình đổi ý. VM0001 chỉ có 4 tiếng trong 35 giây: 1 vút, 2 tích, 1 nhấn. Không gắn tiếng vào mọi chữ. Không muốn có tiếng nào thì ghi `"su_kien": []`.

## 7. Sửa nhỏ

| Việc cần sửa | Làm gì |
|---|---|
| Nhạc to/nhỏ, đổi nhạc, đổi tiếng động | Sửa `tieng.json`, chạy `lam_video.py "<dự án>" tieng`. Giữ nguyên hình nên rất nhanh |
| Chữ, ảnh ở một đoạn (video đã dựng bằng `--it-bo-nho`) | Sửa `bang-nhap.json`, chụp đúng chỗ bằng `anh-mau --khung <số khung>`, rồi chạy `doan --doan <khung đầu>,<khung cuối>` |
| Chữ, ảnh ở một đoạn (video dựng cách thường) | Sửa `bang-nhap.json`, chụp đúng chỗ, rồi chạy lại `video` |
| Đổi lời hoặc điểm cắt | Duyệt lại phần lời đã đổi. Sửa `cat.json` và `loi-duyet.txt`, chạy `cat`, sửa các mốc ghi bằng số, rồi `anh-mau`, `video` |

Số khung = số giây × 30. Khi dùng `doan`, lấy **hết mọi khung bị ảnh hưởng**, từ lúc chữ cũ hoặc mới bắt đầu hiện tới khi mất hẳn, dư 3–5 khung mỗi đầu. VM0001 chỉ dựng lại hai đoạn `634,683` và `950,1052` thay vì cả video. Sửa nhiều chỗ thì chạy từng đoạn một; chạy xong hết rồi mới gửi bản cuối.

**Chỉ kiểm chỗ vừa đổi. Có file là gửi ngay.**
