# Trường của du-an.json (mẫu đầy đủ: `mau/du-an-mau.json`)

| Trường | Ý nghĩa |
|---|---|
| `ten` | tên tệp ra (render/<ten>.mp4) |
| `rong`, `cao`, `fps` | mặc định 1920, 1080, 30 |
| `mau` | `chinh` (thanh thẻ kết, khẩu hiệu), `nhan` (viên chương, chữ lớn), `phu` (dòng liên hệ), `nen` (nền mở đầu/thẻ kết) — mảng [R,G,B] lấy từ logo khách |
| `phong`, `phong_dam` | đường dẫn tệp phông .ttf (vd Be Vietnam Pro, OFL); không có thì Arial đậm |
| `logo` | PNG nền trong |
| `nhac` | tệp nhạc nền có giấy phép; trống = chỉ giọng |
| `mo_dau` | giây logo trước lời đầu (3) |
| `nghi` | giây lặng sau mỗi đoạn lời (0,45) |
| `nhan_minh_hoa` | chữ nhãn trên cảnh AI ("Hình ảnh minh họa") |
| `hien_chu` | cách đọc → cách hiện trong phụ đề, vd `{"mười tháng mười hai": "10/12"}` |
| `cum_khong_tach` | cụm không được rớt dòng phụ đề, vd `["giáo viên", "mầm non"]` |
| `chu_lon` | `[{doan, tu, den, dong1, dong2}]` — chữ lớn từ tỉ lệ `tu` tới `den` của đoạn |
| `ket` | `khau_hieu`, `hotline`, `lien_he` (≤ 2 dòng), `dia_chi` (≤ 2 dòng), `dong_cuoi` |
| `doan` | danh sách đoạn theo thứ tự lời: `ma` (khớp `[sNN]` trong loi.txt và giong/sNN.wav), `giu` (giây giữ hình sau lời), `chuong` (viên chương hoặc null), `canh` |

Mỗi cảnh trong `canh`: `kieu`, `tep`, `tu` (giây bắt đầu trong tệp nguồn), `phan` (tỉ lệ thời lượng trong đoạn), tùy chọn `hop` + `cat_tren` (video thật có khung), `nhan` (ảnh). Kiểu `ba`: `tep`, `tu`, `hop` là danh sách 3 phần tử, `ai` = [true/false ×3] để gắn nhãn minh họa.
Đoạn cuối cùng là thẻ kết (`ket2`, không phụ đề); đoạn đầu có `ket`/`ket2` đầu tiên là nơi phụ đề và logo nhỏ dừng.
