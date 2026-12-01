# Điều khiển Muse (muse.ai) bằng Claude in Chrome

Đã thử thật: Muse tạo 4 ảnh 9:16 cỡ **1152×2048** trong khoảng 2 phút; giữ đúng màu, chất liệu, chi tiết quần áo từ ảnh sản phẩm.

## Mở và gửi
1. Mở `https://muse.ai/thread/new` (một đoạn chat mới cho mỗi video; khách đã đăng nhập sẵn).
2. Tìm ô tải tệp (`find` "file input") → `file_upload` các ảnh cần đính (tệp phải nằm trong thư mục làm việc của Claude). **Tối đa 4 ảnh đính mỗi tin, tối đa 4 ảnh ra mỗi lượt** (Muse tự chặn ảnh thứ 5).
3. Bấm ô "Nhắn tin", gõ lệnh (tiếng Anh, từ `lenh-anh.md`), Enter.
4. Chờ: chụp màn hình (thu nhỏ) mỗi 15–20 giây; xong khi dưới tin vừa gửi đã có đủ số ảnh mới và Muse viết câu trả lời (thường kèm cỡ 1152×2048), khoảng 1–3 phút cho 4 ảnh. KHÔNG chờ bằng cách đếm số thẻ ảnh trên trang: Muse gỡ ảnh cũ khỏi trang khi cuộn nên số đếm tụt.
5. Gom bộ để bớt lượt (Muse nhận tối đa 4 ảnh đính mỗi tin):
   - Toàn thân: 2 bộ/lượt — đính mặt KOL + ảnh mốc + món bộ A + món bộ B (4 ảnh), xin 2 ảnh ra.
   - Nửa người: 2–3 bộ/lượt — đính mặt KOL + ảnh toàn thân của từng bộ (tối đa 3), xin 2–3 ảnh ra.
6. Ghi link đoạn chat Muse (thanh địa chỉ) vào `du-an/PHIEU.md` ngay lượt đầu.

## Khi tiện ích Chrome rớt kết nối giữa chừng
- Chờ 1–2 phút rồi gọi lại công cụ liệt kê trình duyệt; vẫn không thấy trình duyệt cũ → nhắn khách: "Anh/chị mở lại Chrome giúp em (cửa sổ có muse.ai)".
- Có lại: mở đúng link đoạn chat trong PHIEU.md, cuộn xuống cuối xem lượt cuối đã gửi/đã ra ảnh chưa TRƯỚC khi gửi lại (tránh tốn lượt hai lần).

## Tải ảnh ĐỦ NÉT (quan trọng)
Ảnh trong khung chat chỉ là ảnh thu nhỏ 498 px. Lấy ảnh gốc bằng cách mở xem trước rồi tải. Chạy đoạn JS này trên trang (đổi tiền tố tên tệp):
```js
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const N=4; // số ảnh của LƯỢT MỚI NHẤT cần lấy
// ảnh Muse tạo = ảnh không có tên tệp (alt rỗng), dọc, đủ lớn; lấy N ảnh CUỐI = lượt mới nhất (sau khi tải lại trang, Muse có thể hiện ngay ảnh gốc 1152×2048 trong chat)
const thumbs=[...document.querySelectorAll('img')].filter(i=>!i.alt&&i.naturalHeight>800&&i.naturalHeight>i.naturalWidth&&!i.closest('[role=dialog]')).slice(-N);
const out=[]; const done=new Set();
for (let k=0;k<thumbs.length;k++){
  thumbs[k].scrollIntoView({block:'center'}); await sleep(300); thumbs[k].click(); let big=null;
  for(let t=0;t<30&&!big;t++){await sleep(300); big=[...document.querySelectorAll('img')].find(i=>i.naturalHeight>1500&&!done.has(i.src));}
  if(!big){out.push({k,loi:'khong mo'});continue;} done.add(big.src);
  const a=document.createElement('a'); a.href=big.src; a.download=`TIEN-TO-${k+1}.png`; document.body.appendChild(a); a.click(); a.remove();
  out.push({k,w:big.naturalWidth,h:big.naturalHeight});
  const dlg=big.closest('[role=dialog]')||document;
  const close=[...dlg.querySelectorAll('button')].find(b=>/đóng|close/i.test(b.getAttribute('aria-label')||''));
  if(close) close.click();
  for(let t=0;t<20&&[...document.querySelectorAll('img')].some(i=>i.naturalHeight>1500);t++) await sleep(200);
}
out
```
- Ảnh về thư mục Tải xuống của Chrome (tệp thật là WEBP dù tên .png — Pillow và ffmpeg đọc được). Chép sang `du-an/anh/` và đổi tên `boNN-toan.png` / `boNN-nua.png`.
- Phải ĐÓNG xem trước giữa các ảnh, nếu không sẽ tải 4 lần cùng một ảnh. Kiểm: 4 tệp phải khác dung lượng.
- Đoạn JS chỉ lấy ảnh do Muse tạo (ảnh khách đính có tên tệp nên bị bỏ qua) và chỉ N ảnh cuối = lượt mới nhất (đổi `N` theo số ảnh lượt đó).
- Tiện ích Chrome có lúc mất trình duyệt đang chọn: gọi lại chọn trình duyệt trước mỗi cụm thao tác.

## Lỗi đã gặp khi thử
| Lỗi | Vì sao | Cách chặn |
|---|---|---|
| Mặt người mẫu đổi giữa các bộ: bộ mặc set cardigan ra mặt giống người mẫu trong ảnh Shopee | Ảnh sản phẩm có người mẫu thật → Muse lấy luôn mặt đó | LUÔN đính ảnh mặt KOL làm ảnh 1; trong lệnh ghi "Image 3: use ONLY the garment, IGNORE the person's face, hair and body". Ảnh sản phẩm có mặt người rõ thì cắt bỏ phần đầu trước khi đính (`scripts/cat_dau.py`) |
| Muse chép cả phụ kiện của shop (túi, móc gấu) vào ảnh | Ảnh sản phẩm có phụ kiện | Ghi rõ món phối thêm trong lệnh; nếu khách bán cả phụ kiện thì giữ, không thì "do NOT copy the bag or accessories from image 3" |
| Người chiếm 85–90% chiều cao dù lệnh ghi 65% (cả 9 lượt thử) | Muse ưu tiên người to | CHẤP NHẬN nếu trọn đầu tới giày; máy dựng tự thêm khoảng trống trên/dưới bằng `"le_toan": 0.07` (có sẵn trong ke-hoach mẫu) |
| "Nửa người" ra tới gối | Muse không cắt sát | CHẤP NHẬN: ô phải của video chỉ cần mặt to rõ hơn ô trái và thấy món chính; không tốn lượt tạo lại |
| Ảnh sản phẩm có chữ in đè giữa thân áo | Shop đóng dấu tên | Lệnh có "ignore any text or watermark on image 3"; soi ảnh ra không có chữ |
