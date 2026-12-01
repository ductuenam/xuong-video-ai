# Lệnh Muse mẫu cho video KOL review du lịch

Thao tác Muse (đính ảnh, gửi, tải về, lỗi thường gặp): `lam-tren-muse.md`. Mọi lệnh viết **một dòng** (Enter là gửi). Thay phần trong `<…>`. Sau khi gửi, kiểm lệnh đã hiện trong đoạn chat.

## Mục lục
- K. Tạo KOL mặc định (khi khách chưa có KOL) + khóa mặt 3 góc
- L0. Bối cảnh minh họa (CHỈ khi khách chỉ có tên địa điểm, không có ảnh)
- L1. Bộ đồ du lịch cho KOL (khách duyệt)
- L2. Đặt KOL vào bối cảnh (ảnh khung đầu từng cảnh)
- L3. Clip nói (2 clip mỗi tin)
- L4. Tạo lại một ảnh / một clip
- M. Ảnh mốc địa danh thật (mỗi địa danh MỘT ảnh, dùng cho mọi cảnh có địa danh đó)
- TT. Cú toàn thân mở khối (KOL không nói, tạo TỪ khung đầu clip nói)

MỌI lệnh K, L0, L1, M, L2, L3, TT KHÔNG gõ tay: sinh bằng `python -X utf8 "<goi>/scripts/viet_lenh.py" <lệnh> review-du-lich/<ten-video>` (chạy từ thư mục làm việc; `<goi>` = `~/.claude/skills/kol-review-nghi-duong`). Mỗi lệnh qua cổng của nó trước, mỗi tệp lệnh có `lenh/<tên>.dinh.txt` = danh sách ảnh đính theo ĐÚNG số thứ tự (Muse không thấy tên tệp, chỉ thấy "ảnh 1, ảnh 2…"). Các khung dưới đây để hiểu lệnh và để sửa tay câu nhỏ khi tạo lại (L4).

| Thứ tự | Lệnh con | Ra | Cổng chạy trước |
|---|---|---|---|
| 1 | `kol` | `lenh/K1.txt`; khi PHIEU.md có `khách chọn phương án: kol/pa-N.png` → `lenh/K2.txt` | đọc sổ; chưa có KOL đã duyệt; `video.json` → `kol_moi` |
| 2 | `l1 --kieu <kiểu>` | `lenh/L1.txt` | đọc sổ + mặt chuẩn (dò được mặt, `mo_ta_mat` thật, dòng `khách duyệt mặt:`) |
| 3 | `l0` (chỉ khi không có ảnh thật) | `lenh/L0-N.txt` | đọc sổ + lời (soát, chấm ≥ 8, `nguon.md`) + hình (mốc, động tác, toàn thân) |
| 4 | `moc` | `lenh/M-<khóa>.txt` | như `l0` |
| 5 | `anh` | `lenh/L2-N.txt` | đọc sổ + lời + mặt chuẩn + bộ đồ (dòng `khách duyệt bộ đồ:`) + hình + đủ tệp bối cảnh/mốc |
| 6 | `clip` | `lenh/L3-N.txt` | như `anh` + đủ khung đầu `anh-kol/kN.png` |
| 7 | `tt` | `lenh/TT-N.txt` + `ke-hinh.json` | như `clip` |

Muse nhận tối đa 4 ảnh mỗi tin: máy tự chia tin cho đủ ảnh mốc (một tin có thể ít cảnh hơn).

## K. Tạo KOL mặc định

**K1 – 3 phương án mặt** (không đính ảnh; `viet_lenh.py kol`, cần `video.json` → `"kol_moi": {"tuoi": "23–27", "toc": "<kiểu tóc, màu tóc>"}`). Khách chọn 1.
```
Tạo 3 ảnh riêng, khung dọc 9:16, mỗi ảnh là MỘT người khác nhau: <nữ/nam> người Việt khoảng <22–28> tuổi, gương mặt xinh, sáng, thân thiện, khuôn mặt đầy đặn cân đối (không gầy hóp, không cằm nhọn), da mịn đều màu nhưng vẫn là da người thật không bóng nhựa, trang điểm nhẹ tự nhiên, tóc <mô tả>. Chân dung nửa người, nhìn thẳng máy, cười mỉm, mặc áo sơ mi linen trắng, nền hiên gỗ có cây xanh, ánh sáng ban ngày mềm. Mỗi ảnh một người, lấp đầy khung, không ghép ô, không chữ, không logo, không giống người nổi tiếng nào.
```
Lưu `kol/pa-1.png`, `kol/pa-2.png`, `kol/pa-3.png` (tải theo `lam-tren-muse.md` bước 4) và gửi khách xem cả 3 ảnh (mở cỡ thật, không gửi ảnh thu nhỏ). **Chưa có câu khách chọn thì không đi tiếp.** Khách chọn → ghi PHIEU.md `khách chọn phương án: kol/pa-N.png` rồi chạy lại `viet_lenh.py kol` → ra K2.

**K2 – khóa mặt 3 góc** (đính ảnh 1 = phương án khách chọn):
```
Giữ CHÍNH XÁC gương mặt, kiểu tóc, màu tóc, màu da, trang điểm và tuổi của người trong ảnh 1, không được thành người khác. Tạo 3 ảnh riêng, khung dọc 9:16, cùng áo, cùng nền hiên gỗ, ánh sáng ban ngày mềm đều trên mặt: ẢNH 1: chính diện cận mặt từ vai trở lên, nhìn thẳng máy, cười mỉm. ẢNH 2: xoay mặt ba phần tư sang trái, mắt nhìn máy. ẢNH 3: nửa người từ hông trở lên, đứng thoải mái nhìn thẳng máy. Mỗi ảnh một cảnh lấp đầy khung, không ghép ô, không chữ, không logo.
```
Lưu `kol/goc-1-chinh-dien.png`, `kol/goc-2-ba-phan-tu.png`, `kol/goc-3-nua-nguoi.png`. Chép `goc-1` thành `kol/mat-chuan.png`. Chạy `khoa_mat.py kol` để ra tờ so, soi theo `bang-kiem.md` mục A (3 góc phải là MỘT người). Khách duyệt tờ → ghi `kol/KOL.md` (mô tả mặt bằng lời) và dòng duyệt (máy đọc dòng này, ở PHIEU.md hoặc kol/KOL.md):
```
khách duyệt mặt: "<nguyên văn lời khách>" — <tên khách> lúc YYYY-MM-DD HH:MM
```

**Khách đã có KOL:** chép ảnh khách gửi vào `kol/`, ảnh chính diện rõ nhất thành `kol/mat-chuan.png`. Ảnh dưới 600 px hoặc nghiêng nhiều → xin ảnh khác, hoặc chạy K2 với ảnh đó để có đủ 3 góc.

## L0. Bối cảnh minh họa (chỉ khi KHÔNG có ảnh thật)

Sinh bằng `viet_lenh.py l0` (cần `video.json` → `"l0": {"noi": "<địa điểm, tỉnh>", "dac_diem": "<đặc điểm thật có trong nguon.md>", "cho": {"boi-canh/bcN.png": "<chỗ, giờ trong ngày>"}}`). Không đính ảnh. Muse trả ảnh 9:16 khoảng 1152×2048. Mỗi tin ≤ 4 ảnh. Chỉ tả những gì CÓ THẬT ở địa điểm (ghi nguồn vào `nguon.md`), không thêm tiện ích.
- **Cảnh đứng trước công trình có tên (chùa, phủ, tháp, cầu…) KHÔNG làm L0**: dùng CHÍNH ảnh mốc M làm bối cảnh (`"boi_canh": "moc/<khóa>.png"` trong cảnh đó) — một ảnh vừa đúng công trình vừa làm nền, không bị vẽ hai kiểu khác nhau. `viet_lenh.py moc` tự thêm câu bố cục chừa chỗ người đứng cho ảnh mốc dùng làm bối cảnh.
- L0 chỉ cho cảnh KHÔNG có công trình có tên (đường ven hồ, quán, lối đi, góc ngắm hoàng hôn); lệnh dặn không vẽ công trình có tên, không biển hiệu.
```
Tạo 4 ảnh riêng, mỗi ảnh khung dọc 9:16, là ảnh chụp bằng điện thoại ở <địa điểm>, Việt Nam: <đặc điểm thật, kiểm được: kiến trúc, cảnh quan, màu sắc>. Ảnh không có người, không chữ, không logo, không biển hiệu. Ánh sáng tự nhiên, màu thật. ẢNH 1: <chỗ 1, giờ trong ngày>. ẢNH 2: <chỗ 2>. ẢNH 3: <chỗ 3>. ẢNH 4: <chỗ 4>. Mỗi ảnh một cảnh lấp đầy khung, không ghép ô. Bốn ảnh phải cùng một nơi, cùng màu sắc, cùng kiểu kiến trúc.
```
Video dùng L0 phải ghi rõ cho khách: "bối cảnh minh họa, không phải ảnh thật của khu". Ô ảnh góc ghi "Bối cảnh minh họa".

## L1. Bộ đồ du lịch cho KOL

Sinh bằng `viet_lenh.py l1 --kieu <kiểu>` (cổng mặt chuẩn trước). Đính **ảnh 1 = `kol/goc-3-nua-nguoi.png`** (không có thì `mat-chuan.png`). Máy có sẵn 5 bộ mẫu (mỗi bộ 3 phương án, có bản nữ và nam, xem `L1_NU`/`L1_NAM` trong `scripts/viet_lenh.py`):

| `--kieu` | Hợp với | Tông | Bối cảnh ảnh thử đồ |
|---|---|---|---|
| `bien` | biển, đảo, resort | kem – trắng – be, linen, mũ cói | hiên gỗ khu nghỉ có cây xanh |
| `nui` | núi mát/lạnh, đồi thông | áo khoác mỏng ngay từ đầu, len mỏng, giày đi bộ | hiên nhà gỗ trên đồi thông |
| `pho` | đi phố, phố cổ, quán cà phê | sơ mi, đầm midi, giày lười/búp bê, gọn gàng | vỉa hè phố có hàng cây |
| `dong` | miền Bắc mùa đông (tháng 11–2) | áo len + áo khoác dạ/phao, khăn quàng, bốt | đường ven hồ mùa đông |
| `he` | nắng nóng, mùa hè | cotton/linen sáng màu, cộc tay mà kín đáo | lối đi có bóng cây |

Khung lệnh (máy điền bộ đồ theo kiểu; dưới đây là kiểu `bien`):
```
Sửa ảnh 1. Giữ CHÍNH XÁC gương mặt, kiểu tóc, màu tóc, màu da, trang điểm, tuổi và vóc dáng của người trong ảnh 1; không được thành người khác. Đổi bối cảnh thành hiên gỗ khu nghỉ có cây xanh, ánh sáng ban ngày mềm. Tạo 3 ảnh riêng, khung dọc 9:16, từ đầu gối trở lên, đứng thoải mái nhìn thẳng máy cười mỉm, mỗi ảnh một bộ đồ: ẢNH 1: áo hai dây linen màu kem cổ chữ V kín đáo, sơ mi linen trắng rộng khoác ngoài mở cúc (khoác ngay ngắn trên hai vai), chân váy linen màu be dài quá gối, kính râm gọng nâu cài trên đầu. ẢNH 2: đầm maxi linen trắng dáng suông có tay, mũ cói rộng vành cầm tay. ẢNH 3: áo dệt kim màu kem tay ngắn, quần ống rộng linen màu be cạp cao, sơ mi linen trắng khoác ngoài. Không hình xăm, không vòng cổ to, không chữ, không logo. Mỗi ảnh lấp đầy khung, không ghép ô.
```
(Muse từ chối đồ hở vai, satin trễ vai: dùng đồ kín đáo, khoác ngay ngắn. Bộ không có mũ thì lệnh sau KHÔNG nhắc mũ — máy chỉ nhắc phụ kiện có trong `bo_do`.) Lưu `kol/bo-1.png`… Khách chọn 1 bộ → chép thành `kol/bo-do-duyet.png`, chép NGUYÊN VĂN mô tả bộ đó vào `video.json` → `bo_do`, ghi dòng:
```
khách duyệt bộ đồ: "<nguyên văn lời khách>" — <tên khách> lúc YYYY-MM-DD HH:MM
```

## L2. Đặt KOL vào bối cảnh

Sinh tự động: `viet_lenh.py anh` → `lenh/L2-*.txt` + `lenh/L2-*.dinh.txt`. Mỗi tin đính **ảnh 1 = `kol/bo-do-duyet.png`**, rồi bối cảnh từng cảnh, rồi ảnh mốc (nếu ảnh mốc không phải chính bối cảnh) — ĐÚNG thứ tự trong `.dinh.txt`, bản JPG. Lệnh gọi ảnh theo SỐ ("ảnh 3 là bối cảnh của ẢNH B", "ảnh 4 là ẢNH MỐC chùa …"), không theo tên tệp. Lời lệnh tự đổi theo dự án: ảnh thật → "ảnh chụp THẬT"; L0 → "bối cảnh minh họa"; chỉ nhắc phụ kiện có trong bộ đồ. Mỗi tin ra tối đa 3 ảnh khung đầu.

Tư thế mẫu (học từ video mẫu; đổi theo chỗ thật của khu):
- c1 cửa/mặt tiền: trung cảnh từ hông lên, tay phải giơ vẫy chào.
- c2 lối đi/cầu thang: trung cảnh, tay vịn lan can, tay kia giơ ngang vai.
- c3 hiên/sân: ngồi ghế, người hơi nghiêng về máy, tay chỉ vào vật đặc trưng.
- c4 phòng ngủ: ngồi mép giường, trung cảnh từ đùi lên, hai tay đặt trên gối.
- c5 ban công/góc nghỉ: tựa nhẹ lan can, quay người về máy.
- c6 view đẹp nhất: trung cảnh từ hông lên, cảnh phía sau, gió nhẹ làm tóc bay.
- c7 chỗ đặc trưng (hoàng hôn, hồ bơi, quán… chỉ khi CÓ THẬT): trung cảnh, cầm đạo cụ hợp chỗ.
- c8 quay lại cửa (kết): trung cảnh, hai tay xòe mời.

**Khung đầu phải là TRUNG CẢNH GẦN từ hông trở lên, mặt rộng ≥ 1/5 bề ngang khung** (khung toàn thân mặt nhỏ → Muse trôi mặt khi làm clip). Muse hay trả ảnh rộng hơn lệnh: nhắn lại "máy đứng GẦN hơn, cắt từ thắt lưng". Muse hay đổi thứ tự ảnh: xem tờ ghép rồi mới đặt tên `anh-kol/k1…k8.png`.

## L3. Clip nói

Sinh tự động: `viet_lenh.py clip` (đủ cổng như `anh`). Mỗi tin đính khung đầu (`kN`) + **ảnh mốc của cảnh có mốc** + **`kol/mat-chuan.png` đính CUỐI** làm ảnh tham chiếu mặt — đúng thứ tự trong `lenh/L3-N.dinh.txt`; lệnh nói rõ ảnh số mấy là gì. Ra tối đa 2 clip 10 giây 720×1280 có giọng. Lời lấy nguyên văn `loi.json`.

Luật lệnh clip (đã có sẵn trong `viet_lenh.py`, đừng xóa):
- MÁY CỐ ĐỊNH như trên chân máy, không đẩy vào mặt (đẩy vào → Muse vẽ lại mặt và cả nền).
- Cùng một giọng vùng miền cho mọi clip (Bắc hoặc Nam theo khách chọn).
- Nói hết lời trước giây 9; sau chữ cuối KHÔNG cười, môi khép, mặt bình thường.
- Câu than (nỗi đau) viết thành câu hỏi vui ngắn, dặn "kể cả câu than thở vẫn dịu, không mếu".
- KHÔNG ghi hướng dẫn phát âm trong lệnh (Muse đọc luôn).
- Không bảo KOL cầm/nhấc vật mà ảnh khung đầu không có (Muse sẽ tự vẽ vật sai).
- Động tác khớp chữ: vẫy khi chào; chỉ tay khi nói tới vật; hai tay ngửa ở câu hỏi; hai tay làm khung ảnh ở chữ "chụp"; chỉ ra cảnh "chỗ nào đẹp"; xòe tay mời ở câu kết.

Muse có lúc chỉ trả 1/2 video → nhắn "còn thiếu VIDEO 2, tạo đúng như trên".

## L4. Tạo lại

Ngay trong đoạn chat đó, đính lại đúng ảnh khung đầu:
```
Tạo lại VIDEO <n> đúng y như lệnh trên, cùng ảnh, cùng lời. Lần trước <lỗi cụ thể, giây nào: mặt khác ảnh, đọc sai chữ…>. Lần này <cách tránh>. Chỉ tạo 1 video này, đặt tên c<n>-noi-b.mp4.
```
Đổi tên tệp mỗi lần (`-b`, `-c`) vì Muse hay hiện lại bản cũ. Tối đa 3 lần một cảnh rồi dừng: dùng đoạn đạt + phủ ảnh bối cảnh (không có người) cho phần hỏng, hoặc báo khách.

## M. Ảnh mốc địa danh thật
Khi lời nhắc tên một công trình/địa danh thật (tháp, cầu, chùa, phủ, đền, miếu, nhà thờ, nhà hát, bảo tàng, cổng, tượng…; tên hồ/sông/núi máy KHÔNG bắt vì là chủ đề cả bài — muốn đúng cảnh thì tự khai mốc), Muse tự vẽ mỗi cảnh một kiểu → sai sự thật. Làm MỘT ảnh mốc cho mỗi địa danh (`viet_lenh.py moc` sinh `lenh/M-<khóa>.txt` cho mỗi mốc khai trong `anh_moc` mà chưa có tệp), rồi máy tự đính nó vào mọi lệnh L2, L3, TT có địa danh đó. Cảnh chỉ NHẮC TÊN (vd kêu gọi "góc nào của Hồ Tây") mà không đứng trước công trình: khai `"khong_moc": "<lý do>"` thay cho `moc`.
1. Có ảnh thật được phép dùng (ảnh chủ khu, ảnh khách chụp) → dùng làm ảnh mốc, cắt bỏ người.
2. Không có → tạo một ảnh KHÔNG người trên Muse, đối chiếu với ảnh báo chí / trang chính thức (chỉ để so, không dùng ảnh người khác làm bối cảnh):
```
Tạo 1 ảnh dọc 9:16, không có người: <tên địa danh> đúng như thật — <hình dáng, số tầng, màu, vật liệu, thứ xung quanh>. Ánh sáng ban ngày tự nhiên, như ảnh chụp điện thoại, không chữ, không logo.
```
Lưu `moc/<khóa>.png`, khai trong `video.json`: `"anh_moc": {"<khóa>": {"ten": "<tên>", "anh": "moc/<khóa>.png", "mo_ta": "<hình dáng, số tầng, màu>"}}`, cảnh có địa danh đặt `"moc": "<khóa>"`. `viet_lenh.py` tự đính ảnh mốc và thêm câu "phải GIỐNG Y ảnh <số>" vào lệnh L2, L3, TT; `soi_clip_tai.py` so nền khung đầu clip với ảnh mốc. Không có ảnh thật của khách: ảnh mốc dùng LUÔN làm bối cảnh của cảnh đứng trước công trình đó (xem L0).

## TT. Cú toàn thân mở khối
Mỗi khối đi toàn thân → trung → cận (như người đi cùng lùi ra chụp rồi bước lại gần). Cú toàn thân 5 giây, KOL KHÔNG nói, dùng làm `video_phu` 1,2–1,6 giây đầu khối trên tiếng của clip nói. Bắt buộc tạo TỪ chính khung đầu clip nói cùng cảnh (cùng nền, chỗ đứng, đồ) — không thì người xem thấy "nhảy địa điểm".
- `video.json` mỗi cảnh: `"toan_than": "<động tác, vd đi bộ vào cảnh về phía máy, nhìn quanh rồi nhìn máy>"` hoặc `"khong_toan_than": "<lý do: chỗ hẹp, cảnh kết…>"`.
- `viet_lenh.py tt review-du-lich/<ten-video> --tien-to kol` → `lenh/TT-N.txt` (+ `.dinh.txt`) + `ke-hinh.json`. Đính: khung đầu theo thứ tự lệnh + ảnh mốc (cảnh có mốc) + `kol/mat-chuan.png` CUỐI (mỗi tin ≤ 4 ảnh, máy tự chia). Tải về đúng tên `kol-tt-cN.mp4`.
- Cú mở đầu video: KOL phải chuyển động (đi, quay người, vuốt tóc), mắt mềm có chớp — đứng yên nhìn thẳng máy thì mắt dễ "trừng", trông giả (máy tự soi B2b).
- Tài khoản/đoạn chat khác dùng được cho cú toàn thân (không cần giọng); clip NÓI thì làm hết trong MỘT đoạn chat đã ra đúng giọng.

