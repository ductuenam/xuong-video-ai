# Điều khiển Muse (muse.ai) bằng tiện ích Claude in Chrome

Khách đã đăng nhập muse.ai trong Chrome. Claude KHÔNG đăng nhập hộ, không nhập mật khẩu, không mua gói, không bấm nút thanh toán.

## Bắt đầu
1. Nạp công cụ trình duyệt một lần (ToolSearch, tên bắt đầu `mcp__claude-in-chrome__`): tabs_context_mcp, tabs_create_mcp, navigate, computer, read_page, find, javascript_tool, file_upload.
2. Có nhiều trình duyệt kết nối thì hỏi khách dùng cái nào; không tự đoán.
3. Mở tab MỚI tới `https://muse.ai`. Thấy trang đăng nhập → dừng, nhờ khách đăng nhập rồi báo lại.
4. Mở `https://muse.ai/thread/new` cho mỗi dự án. Mỗi dự án video dùng MỘT đoạn chat Muse riêng (giọng gắn theo đoạn chat — xem `lenh-muse.md`). Ghi địa chỉ đoạn chat vào `du-an/PHIEU.md`.

## Gửi lệnh
- Tab đang hiện: bấm ô nhắn tin (giữa đáy trang), gõ, Enter.
- Tab nền: gán giá trị textarea bằng JS, phát sự kiện `input`, bấm nút gửi.
- Chuỗi có dấu ngoặc kép `"` đôi khi làm lỗi khi gõ hàng loạt: gõ từng lệnh một, hoặc dùng ngoặc kép cong “ ”.
- Gửi xong đọc lại khung chat xem lệnh đã hiện chưa (gửi lúc trang đang tải là mất lệnh).

## Đính ảnh
- Gắn nhãn cho `input[type=file]` bằng JS rồi dùng `file_upload` với đường dẫn ảnh trong thư mục của khách.
- Mỗi video chỉ đúng 1 ảnh khung đầu; ghi rõ thứ tự ảnh trong lệnh. Tối đa 4 ảnh đính mỗi tin; tệp phải nằm trong thư mục làm việc của Claude.

## Chờ và đọc kết quả
- Muse trả lời chậm: chờ tối đa 40 giây một lần rồi đọc lại (`document.body.innerText` bằng javascript_tool; cắt đoạn 2.000 ký tự).
- Một lượt 6 video thường mất vài phút. Không gửi lệnh mới khi lượt trước chưa xong.

## Tải CLIP về (độ phân giải gốc)
- Bấm vào thẻ video/ảnh trong chat → hộp xem trước → nút Tải xuống. Tệp về thư mục Tải xuống của Chrome; chép vào thư mục dự án (`du-an/clip-ve/` hoặc `kol/`).
- KHÔNG lấy blob trong khung chat (chỉ nạp một phần, tệp hỏng). Kiểm tệp mở được và đủ dài (`ffprobe`).
- Tên tệp Muse hay lệch thứ tự cảnh: xác định cảnh bằng LỜI nghe được (`kiem_loi.py clip`), không tin tên tệp.

## Tải ảnh ĐỦ NÉT (quan trọng)
Ảnh trong khung chat chỉ là ảnh thu nhỏ 498 px. Lấy ảnh gốc bằng cách mở xem trước rồi tải. Chạy đoạn JS này trên trang (đổi tiền tố tên tệp):
```js
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const thumbs=[...document.querySelectorAll('img')].filter(i=>i.naturalHeight>800&&i.naturalHeight<1000&&!i.alt);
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
- Ảnh về thư mục Tải xuống của Chrome (tệp thật là WEBP dù tên .png — Pillow và ffmpeg đọc được). Chép sang `kol/anh-mat/ (ảnh mặt KOL) hoặc du-an/khung/ (ảnh khung đầu)`.
- Phải ĐÓNG xem trước giữa các ảnh, nếu không sẽ tải 4 lần cùng một ảnh. Kiểm: 4 tệp phải khác dung lượng.
- Đoạn JS chỉ lấy ảnh do Muse tạo (ảnh khách đính có tên tệp nên bị bỏ qua). Chat dài có nhiều lượt: chỉ lấy các ảnh của lượt mới nhất.


## Lỗi hay gặp
- Báo hết lượt / giới hạn tạo video 24 giờ / lỗi 429: chụp màn hình nguyên văn, chờ 2–5 phút thử lại; vẫn bị thì báo khách kèm ảnh chụp (khách đổi tài khoản hoặc chờ). Không báo "hết lượt" khi chưa thấy nguyên văn.
- "Video generation is not available … in its country or region": tài khoản bị chặn tạo video theo vùng — báo khách, không tự bật VPN hay đổi IP.
- Trang treo: tải lại trang, mở lại đúng đoạn chat cũ.
