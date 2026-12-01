# Làm quen KOL: dùng KOL của khách hoặc tạo KOL mặc định, rồi khóa mặt

Hồ sơ KOL nằm trong thư mục làm việc của khách, dùng lại cho mọi video sau:
```
kol/
  KOL.md            tên KOL, giới tính, tuổi trông như, mô tả mặt bằng lời, kiểu tóc, màu son, bộ đồ xuyên suốt, giọng (Bắc/Nam), ngày khách duyệt
  anh-mat/
    chinh.png       ảnh mặt CHÍNH (chính diện, rõ mặt) — mọi khung đầu tạo từ ảnh này
    goc-trai.png    nghiêng 3/4 trái (để soi)
    goc-phai.png    nghiêng 3/4 phải (để soi)
```
Đã có `kol/KOL.md` từ lần trước → đọc lại, hỏi khách "Dùng KOL <tên> như lần trước nhé?", không hỏi lại từ đầu.

## A. Khách đã có KOL
1. Xin 1–3 ảnh mặt rõ (chính diện, đủ sáng, không kính râm, không che miệng). Ảnh mờ, mặt nhỏ, nhiều người → xin ảnh khác.
2. Người thật: chỉ dùng khi khách xác nhận là mặt của chính khách hoặc đã có đồng ý bằng văn bản của người đó. KHÔNG dùng mặt người nổi tiếng.
3. Lưu ảnh rõ nhất thành `kol/anh-mat/chinh.png`; nếu chỉ có 1 ảnh thì tạo thêm 2 góc nghiêng trên Muse (mục C) để soi.
4. Ghi `kol/KOL.md`.

## B. Khách chưa có KOL → tạo KOL mặc định trên Muse
1. Hỏi 1 câu (gộp): "KOL nữ hay nam, khoảng bao nhiêu tuổi, phong cách (thanh lịch / năng động / dịu dàng)? Không rõ thì em làm nữ ~25 tuổi, thanh lịch, thành thị."
2. Gửi Muse (đoạn chat mới), không đính ảnh:
```
Create 3 different photorealistic portraits of 3 DIFFERENT young Vietnamese <women/men>, about <25> years old, <elegant urban> style. Each image: vertical 9:16, front view, head and shoulders, looking straight at the camera, soft window light, light natural makeup, real skin texture with fine pores, smooth and even skin tone, slightly round full face (not thin, not sharp V-chin), friendly calm expression with closed mouth, plain light background. No text, no logo, no jewelry logos.
```
3. Tải 3 ảnh ở độ phân giải gốc (`muse.md` mục Tải ảnh ĐỦ NÉT) → ghép một tờ 3 ảnh đánh số 1–2–3 → gửi khách: "Anh/chị chọn mặt số mấy?". CHƯA có câu khách chọn thì KHÔNG làm tiếp.
4. Mặt đã chọn → lưu `kol/anh-mat/chinh.png`, đặt tên KOL (hỏi khách, hoặc gợi ý một tên Việt ngắn).

## C. Khóa mặt (cả A và B)
1. Tạo 2 góc nghiêng từ ảnh chính (đính ĐÚNG 1 ảnh = chinh.png):
```
Same person as the attached photo, keep EXACTLY the same face, face shape and fullness, eyes, nose, lips, lipstick color, hairstyle and hair color, moles. Vertical 9:16, head and shoulders, <3/4 view turned to the left | 3/4 view turned to the right>, soft window light, real skin texture. Do not make the face thinner or older. No text, no logo.
```
2. Ghép tờ 3 góc (chính, trái, phải) gửi khách duyệt: "Đây là KOL của anh/chị ở 3 góc, mặt này sẽ dùng cho mọi video. Anh/chị duyệt nhé?" Khách duyệt → ghi ngày duyệt vào `KOL.md`.
3. Từ đây: MỌI khung đầu tạo từ `chinh.png`; mọi clip đặt cạnh ảnh chính để soi (`kiem_loi.py mat`). Mặt khác người, gầy đi, son đổi màu, tóc đổi màu = LỖI CHẶN, tạo lại.

## Vì sao làm vậy
- **Một ảnh mặt chính duy nhất:** mỗi lần Muse tạo lại là "bốc thăm" mặt mới; neo mọi khung đầu vào cùng một ảnh là cách duy nhất giữ một người xuyên suốt.
- **Khách chọn trước khi làm:** mặt KOL là thứ khách nhìn nhiều nhất; làm cả video rồi khách chê mặt thì mất hết lượt Muse.
- **Mặt hơi đầy đặn, da thật:** mặt gầy, cằm nhọn, da nhựa nhìn ra ngay là AI và kém sang; mặt đầy đặn, da có lỗ chân lông nhẹ trông như người thật quay vlog.
- **Ảnh đính có người khác** (ảnh sản phẩm có người mẫu): Muse lấy luôn mặt đó. Luôn đính mặt KOL là ảnh 1 và ghi "IGNORE the person in image N", hoặc cắt phần đầu người mẫu khỏi ảnh sản phẩm.
