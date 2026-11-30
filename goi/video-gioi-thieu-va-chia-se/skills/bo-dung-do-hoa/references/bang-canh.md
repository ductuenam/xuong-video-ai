# Cách ghi bảng cảnh và tiếng

Trong mỗi dự án, AI soạn hai tệp: `bang-nhap.json` (hình) và `tieng.json` (nhạc, tiếng động). **Không sửa `bang.json`**, vì máy tự tạo lại tệp này từ `bang-nhap.json`. Ảnh, video dùng trong hình để ở thư mục `tu-lieu/` của dự án; bảng chỉ ghi tên tệp.

## 1. Khung của bảng

```json
{
  "giay": 35.1,
  "canh": [
    {"id": "mo-dau", "tu": 0, "den": "@Bước một", "nen": "kem", "chuyen": "cat", "dich_y": 70, "lop": []},
    {"id": "buoc-1", "tu": "@Bước một", "den": 35.1, "nen": "den", "chuyen": "quet", "lop": []}
  ]
}
```

- `giay` là độ dài video (độ dài tệp giọng). Các cảnh nối liền nhau từ 0 đến `giay`. Cảnh sau bắt đầu đúng chỗ cảnh trước kết thúc, nên dùng **cùng một mốc** cho cả hai.
- `nen`: `kem`, `den`, `do`, `xanh`, `hoang-hon`, `trang`. Nền `do` có thể thêm tối đa 3 nhãn nhỏ: `"nhan": ["...", "...", "..."]`.
- `chuyen`: `cat`, `mo`, `quet`, `quet-xuong`.
- `dich_y` dời cả khối theo chiều dọc. `troi` là mức phóng chậm (mặc định 0.02). Video người thật ghi `"troi": 0`.
- Nền tối (`den`, `xanh`, `hoang-hon`) và video thật: chữ và sơ đồ phải có `"toi": true`. Chữ đặt trên video hoặc ảnh thêm `"bong": true`.

## 2. Ghi giờ bằng lời nói

Các mục `tu`, `den`, `tu_giay`, `tu_dau`, `go_tu` nhận số giây hoặc một cụm từ **chép đúng trong `loi-duyet.txt`**:

| Ghi | Nghĩa |
|---|---|
| `"@cụm từ"` | Lúc bắt đầu nói cụm từ |
| `"@cụm từ\|het"` | Lúc nói xong cụm từ |
| `"@cụm từ#2"` | Lần nói thứ hai |
| `"@cụm từ+0.2"`, `"@cụm từ-0.1"` | Muộn hơn hoặc sớm hơn |

- **Mốc `@` được tự đổi về đúng gốc giờ. Mốc bằng số thì tự tính:** của cảnh tính từ đầu video, của lớp tính từ đầu cảnh, của từng từ, nút hoặc đường nối tính từ đầu lớp.
- Một cụm ngắn có thể xuất hiện nhiều lần. Ghi cụm dài hơn hoặc thêm `#2`.
- **Hai chỗ chỉ ghi số:** `tu_giay` của `man-hinh` và `nen-video` là giây trong tệp tư liệu. `tu`, `den` trong `doan` của `nen-video` tính từ đầu lớp.
- **Từ cần khớp:** máy so chữ với từ đầu tiên trong chữ đó. Nếu chữ minh họa một từ khác, thêm `"neo": "từ đó"` (một từ). Chữ trang trí không có trong lời thì ghi `"neo": ""`.

Đổi giọng thì khớp lời lại, rồi chạy `lam_video.py "<dự án>" kiem`. Các mốc `@` tự dời theo. Mốc bằng số phải sửa tay hoặc dùng `doi_bang.py`.

## 3. Các loại lớp

Lớp nào cũng có thể có `tu`, `den`, `thoat` (giây mờ dần). Toạ độ theo khung 1080×1920, góc trái trên là 0,0.

| `loai` | Dùng cho | Mục chính |
|---|---|---|
| `tieu-de` | Chữ động từng từ | `y`, `h`, `dong: [{co, tu: [{t, k, tu, h, neo}]}]`, `toi`, `bong`, `hieu_ung` |
| `so-do` | Các nút nối nhau | `nut: [{id, x, y, w, h, loai, bieu_tuong, nen, nhan, tu}]`, `noi: [{tu, den, tu_giay, dai, mau, net}]`, `toi` |
| `the` | Thẻ bo góc | `x, y, w, h, nen, tieu_de, phu, bieu_tuong, chu_lon, anh, huy_hieu` |
| `man-hinh` | Cửa sổ phát video hoặc ảnh | `x, y, w, h, nguon`, `kieu` (`video` hoặc `anh`), `khung` (`cua-so`, `dien-thoai`, `khong`), `tu_giay`, `toc_do`, `lap`, `camera: [{g, zoom, cx, cy}]` |
| `phu-de` | Dải chú thích ngắn | `y`, `nhan`, `chu: ["...", {"t": "...", "k": "cam"}]`, `kieu` (`sang` hoặc `toi`) |
| `trich-dan` | Thẻ chữ gõ dần | `x, y, w, ten, phu, van_ban, go_tu, toc_do`; hoặc `moc: [[giây, số ký tự]]` (chỉ ghi số); `chon`, `chan` |
| `so-dem` | Số đếm lên | `y, so, tu_giay, dai, co, hau_to, mau, bong` |
| `bieu-tuong` | Một biểu tượng | `ten, x, y, co, nen` |
| `bieu-do`, `xu`, `qua-cau`, `song-am`, `khoi` | Hình phụ | Xem `DoHoaPhu.tsx`; `khoi` nằm trong `DoHoa.tsx` |
| `nen-video` | Video người nói | `nguon, doan: [{tu, den, z0, z1, mat}]`, `mat_goc`, `cx_goc` |
| `nen-anh` | Ảnh thật phủ kín khung | `anh, fx, fy, fx1, fy1, z0, z1, toi`; thường ghi `"thoat": 0` |
| `phu-de-dong` | Phụ đề 1–2 dòng | Nên dùng mục `phu_de` bên dưới |

- **Kiểu chữ `k`:** `nhe` (nhỏ, xám), `thuong`, `dam`, `serif`, `cam-serif`, `xanh-serif`, `cam`, `xanh` (từ khóa to), `lon`, `lon-cam`, `vang`, `lon-vang` (đặt trên video), `nho` (nhãn), `hop`, `hop-do`.
- **Hiệu ứng `h` hoặc `hieu_ung`:** mặc định mờ và trượt lên; `phong` (từ khóa nảy); `mat-na` (trượt lên từ dưới).
- **Nút sơ đồ `loai`:** `bieu-tuong` (mặc định), `hop`, `the-den` (ghi `ma`, `tieu`, `mo_ta`), `chu`. Đường nối có `tu_canh`, `den_canh` (`tren`, `duoi`, `trai`, `phai`) và `net` (`lien`, `dut`).
- **Màu nền của biểu tượng và nút:** `den`, `xanh`, `trang`, `cam`, `luc`, `ngoc`, `kem`, `xanhnhat`.
- **Giữ chữ đủ lâu:** lớp phải còn ít nhất 0,8 giây sau khi từ cuối bắt đầu hiện. Hai dòng ở hai lớp riêng thì chừa chỗ cho dấu chồng (Ễ, Ỗ, Ữ), nhất là khi dòng dưới to hơn.
- **`trich-dan`:** nếu chỉ là ví dụ minh họa thì ghi `"neo": ""`, vì máy còn kiểm giờ chữ cuối.
- **Biểu tượng có sẵn:** `Asterisk`, `BookOpen`, `Bot`, `Calendar`, `Check`, `Circle`, `Clapperboard`, `Clock`, `FileText`, `Heart`, `Image`, `Lightbulb`, `Mail`, `MessageSquareText`, `Phone`, `Play`, `Repeat`, `Search`, `Settings`, `ShoppingCart`, `Sparkles`, `Star`, `Target`, `TrendingUp`, `UserRound`, `Users`, `X`, `Zap`.

Ảnh cho `nen-anh` nên cao từ 1920 px. Muốn lia chậm thì ghi điểm đầu `fx`, `fy` và điểm cuối `fx1`, `fy1` (0 đến 1).

## 4. Phụ đề cả câu (chỉ dùng cho video người thật, bảng một cảnh)

```json
"phu_de": [
  ["Dòng thứ nhất,", "dòng thứ hai."],
  ["Câu ngắn một dòng."]
]
```

Mỗi mục là một lần hiện, theo đúng thứ tự và lời đã duyệt. Máy tự đặt giờ: hiện sớm 0,03 giây, tắt sau câu tối đa 0,15 giây, không chồng lên câu sau.

## 5. Nhạc và tiếng động: `tieng.json`

```json
{
  "nhac": "NH0001",
  "nhac_db": -19,
  "lang_nhac": [29.95, 31.7],
  "su_kien": [{"loai": "tich", "t": 1.38}, {"loai": "vut", "t": 11.0}, {"loai": "nhan", "t": 17.25}]
}
```

| Mục | Nghĩa |
|---|---|
| `nhac` | Mã bài trong kho (xem `tai-nguyen/nhac/CHI_MUC.md`) hoặc đường dẫn file nhạc người dùng có quyền dùng |
| `nhac_db` | Mức nhạc so với giọng, mặc định −20. **Muốn nhạc to hơn thì ghi số gần 0 hơn**, ví dụ −15 |
| `gap_db` | Mức nhạc tăng lúc nghỉ nói, mặc định 3 |
| `nhac_tu` | Bắt đầu lấy nhạc từ giây thứ mấy. Xem cột gợi ý trong chỉ mục |
| `lang_nhac` | Các đoạn cho nhạc lắng xuống: `[đầu, cuối, đầu, cuối…]` |
| `phach`, `so_phach`, `xfade` | Nhạc ngắn hơn video: ghi số giây mỗi phách, số phách một vòng và số giây hòa hai vòng. `phach` = 60 / nhịp BPM. Số BPM ghi `~` chỉ là ước lượng nên phải nghe chỗ nối. Không chắc thì bỏ cả ba, máy tự tìm chỗ lặp |
| `tim_vong` | Số giây hòa khi máy tự tìm chỗ lặp, mặc định 2.5 |
| `su_kien` | Tự chọn tiếng động theo giây của video: `vut`, `phim`, `tich`, `nhan`. **Có mục này thì bỏ các tiếng tự động.** Ghi `[]` là không có tiếng động. Bỏ hẳn mục này thì máy lấy tiếng theo bảng cảnh |

Ở `tieng.json`, mọi mốc giờ đều ghi bằng số.
