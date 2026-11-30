# Cách ghi `y-canh.json`

AI soạn tệp này trong thư mục dự án. **Dùng số dòng lời, không tính giây**: số dòng (đếm từ 1) được in ra sau bước khớp lời. Cần lệch một chút thì ghi `[số dòng, giây cộng thêm]`, ví dụ `[5, 0.4]`. Vị trí và cỡ chữ do bộ dựng lo. Ghi sai thì máy báo đủ lỗi và dừng trước khi dựng.

## Chung cho cả video

| Mục | Ý nghĩa |
|---|---|
| `phong_cach` | `sang-am` (mặc định) hoặc `toi-gon` |
| `mau_nhan` | Màu thương hiệu `#RRGGBB`, không bắt buộc. Màu khó nhìn sẽ bị chặn. Chỉ áp dụng trên nền màu; trên video và ảnh luôn dùng màu vàng sáng dễ đọc |
| `nhac` | **Bắt buộc.** Mã trong `tai-nguyen/nhac/CHI_MUC.md`, hoặc `"khong"` nếu chỉ cần giọng (kho vẫn phải có ít nhất một bài dùng được) |
| `nhac_duoi_giong` | Nhạc nhỏ hơn giọng bao nhiêu dB, mặc định 20. 15 là nhạc to hơn, 25 là nhỏ hơn |
| `phu_de_y` | Vị trí phụ đề, 1360 (cao) đến 1580 (thấp). Mặc định 1500 nếu có người nói, 1390 nếu không |
| `canh` | Danh sách cảnh, xem dưới đây |

## Mỗi cảnh

Cảnh kéo dài tới khi cảnh sau bắt đầu. Cảnh đầu có `"tu": 1`; các cảnh sau có số dòng tăng dần.

| Mục | Ý nghĩa |
|---|---|
| `tu` | Dòng bắt đầu cảnh |
| `nen` | `nguoi` (video người nói), `mau` (nền màu), `anh` (ảnh thật), `canh` (cảnh trong kho). Không ghi thì dùng `nguoi` nếu video có người, ngược lại dùng `mau` |
| `tep` | Chỉ với `anh`: ảnh jpg, png hoặc webp, tính từ thư mục dự án |
| `ma` | Chỉ với `canh`: mã trong `tai-nguyen/canh/CHI_MUC.md`. Cảnh không được dài hơn clip. Máy tự gắn nhãn cảnh AI ở góc, kể cả với clip trong `cua-toi/`; **clip thật tự quay thì đừng dùng ở đây** |
| `fx`, `fy` | Phần cần giữ khi hình bị cắt, từ 0 đến 1. `fx` là trái → phải, `fy` là trên → dưới |
| `phu_de` | `false` để ẩn phụ đề ở cảnh này |
| `am` | Mã tiếng phát khi vào cảnh. Không ghi thì không có tiếng |
| `lop` | Các lớp chữ, sơ đồ của cảnh |

## Các lớp

Mỗi lớp có thể ghi `luc` (dòng hiện) và `het` (dòng tắt). Không ghi thì lớp hiện suốt cảnh. Mọi mốc phải nằm trong cảnh. **Không đặt hai lớp cùng vị trí cùng lúc**; `cac-buoc` và `so-sanh` chiếm gần hết phần trên phụ đề nên để riêng một cảnh. Máy không kiểm hai lớp đè nhau, phải xem ảnh mẫu.

**`chu`: chữ nhấn**, 1–3 dòng, mỗi dòng tối đa 24 ký tự. Đặt chữ trong `*dấu sao*` để tô màu. `vi_tri`: `tren`, `giua` hoặc `duoi`.

```json
{"loai": "chu", "dong": ["Làm từng bước", "*chậm mà chắc*"], "vi_tri": "tren", "luc": 2, "het": 4}
```

**`so`: số lớn đếm tăng dần.** `so` là số, dùng dấu chấm cho phần lẻ (`4.5`). Đơn vị để ở `hau_to`. `chu` tối đa 32 ký tự. Có `vi_tri` như trên.

```json
{"loai": "so", "so": 30, "hau_to": " phút", "chu": "cho một buổi họp", "luc": 3}
```

**`cac-buoc`: sơ đồ 2–5 bước.** `tieu_de` tối đa 28 ký tự, `ten` 24, `phu` 34. Mỗi mục phải có `luc`. Bỏ `bieu_tuong` thì hiện số thứ tự.

```json
{"loai": "cac-buoc", "tieu_de": "Ba bước họp gọn", "muc": [
  {"ten": "Viết một câu hỏi", "phu": "Điều cần trả lời", "bieu_tuong": "but", "luc": 3},
  {"ten": "Mời đúng người", "luc": 5}
]}
```

Biểu tượng hiện có: `dau-cham`, `tich`, `sao`, `nguoi`, `tin-nhan`, `tai-lieu`, `anh`, `may-quay`, `micro`, `bong-den`, `dong-ho`, `lich`, `tang-truong`, `tien`, `trai-tim`, `nha`, `tim-kiem`, `but`, `phat`, `canh-bao`.

**`so-sanh`: đúng 2 bên**, mỗi bên 1–4 ý. Bên thứ hai có viền màu và dấu tích, dùng cho cách nên làm. `ten` tối đa 24 ký tự, mỗi ý tối đa 30. Mỗi bên phải có `luc`.

```json
{"loai": "so-sanh", "tieu_de": "Hai cách họp", "ben": [
  {"ten": "Họp dài", "y": ["Không có câu hỏi rõ"], "luc": 2},
  {"ten": "Họp gọn", "y": ["Một câu hỏi", "Đúng người"], "luc": 4}
]}
```

Trên video người nói không dùng được `cac-buoc`, `so-sanh` và `vi_tri: giua` (vị trí mặc định của `chu` và `so`) vì sẽ che mặt. Muốn dùng thì đổi cảnh đó sang nền màu. `duoi` vẫn có thể che cằm nếu mặt nằm thấp, nên phải xem ảnh mẫu.
