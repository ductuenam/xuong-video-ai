# Làm trên Muse (muse.ai) qua Claude in Chrome

Muse không có API cho tài khoản thường. Claude điều khiển trang muse.ai bằng tiện ích **Claude in Chrome** trên trình duyệt anh chị đã đăng nhập Muse. Mọi thao tác dưới đây đã chạy thật nhiều lần.

Dùng đúng trình duyệt đã đăng nhập Muse, địa chỉ `https://muse.ai`, mở tab riêng và đóng khi xong. Không dùng chung một tài khoản Muse cho hai việc cùng lúc.

## Giới hạn đã đo

| Mục | Con số |
|---|---|
| Video mỗi tin | 3 cảnh nói khoảng 2–3 phút; 2 cảnh cận khoảng 2 phút |
| Ảnh mỗi tin | Tối đa 4 ảnh |
| Chạy song song | 2 video cùng lúc (4 đoạn chat) chạy ổn |
| Ảnh ra | 1152×2048 ở cửa sổ xem trước (ảnh trong khung chat chỉ 498 px), định dạng webp |
| Clip ra | 720×1280, 10 giây, 24 khung/giây, có giọng nói |
| Tốc độ nói | quan sát 4,6–4,9 chữ/giây; lời 44 chữ kết thúc quanh giây 9,3–9,8 (vì vậy mỗi cảnh ≤ 40 chữ; số chuẩn: `khuon-loi.md` bảng SỐ LIỆU CHUẨN) |

## Lỗi đã gặp và cách xử lý

| Lỗi | Nghĩa | Làm gì |
|---|---|---|
| "Video generation isn't available in your country or region" (Không tạo được video ở quốc gia/khu vực của bạn) | Tài khoản chưa được mở tạo video | Không gửi lại, không tìm cách lách. Báo khách: cần tài khoản Muse tạo được video. Ảnh vẫn tạo được |
| Một video trong lô báo "lỗi nội bộ" | Muse lỗi riêng video đó | Nhắn ngay trong đoạn chat đó: "Tạo lại VIDEO n đúng y như lệnh trên… Chỉ tạo 1 video này" (mất thêm khoảng 2 phút) |
| Báo đã hết lượt trong 24 giờ | Hạn mức tài khoản | Dừng, báo khách NGUYÊN VĂN câu Muse báo; khách đổi tài khoản hoặc chờ |
| Trang trắng "Connection reset" | Mất kết nối | Tải lại trang, đoạn chat vẫn còn. Đọc lại trang trước, không gửi lại để tránh tạo trùng |
| Ô nhập không tìm thấy | Trang chưa tải xong hoặc đang mở khung xem ảnh | Đợi 3 giây, bấm `[aria-label="Đóng"]` rồi thử lại |
| Lệnh JS không trả về | Cửa sổ Muse bị che hoặc thu nhỏ | Nhờ người dùng đưa cửa sổ Muse lên trước |

## Các bước

**0. Chọn đúng trình duyệt.** Nếu có nhiều trình duyệt nối Claude in Chrome: `list_connected_browsers` → hỏi khách dùng cái nào → `select_browser`. Mở `https://muse.ai`, kiểm đã đăng nhập (có ô nhập tin). Không đăng nhập thay khách.

**1. Mở đoạn chat mới** cho mỗi tin (để chạy song song và để Muse không lẫn ảnh của tin trước): mở `https://muse.ai/thread/new`, hoặc:
```js
[...document.querySelectorAll('button')].find(b=>b.getAttribute('aria-label')==='Đoạn chat phụ mới')?.click();
```

**2. Đính ảnh.** Gán nhãn cho ô chọn tệp rồi dùng `find` lấy ref và `file_upload` (không bấm nút đính kèm, vì sẽ mở hộp chọn tệp của Windows):
```js
document.querySelector('input[type=file]').setAttribute('aria-label','o-tai-anh'); 'ok'
```
Đính đúng thứ tự trong tệp `lenh/<tên lệnh>.dinh.txt` do `viet_lenh.py` ghi (ảnh 1 trước, ảnh 2 sau; lệnh gọi ảnh theo số, Muse không thấy tên tệp). Tối đa 4 ảnh một tin. Một lần `file_upload` đính được nhiều ảnh (tổng dưới 10 MB). Đợi 4 giây cho ảnh tải lên rồi mới gửi.
`file_upload` chỉ nhận tệp nằm trong thư mục Claude Code đang mở (hoặc thư mục đã thêm vào phiên). Báo lỗi "only files this session is allowed to read" thì đặt thư mục video bên trong thư mục Claude Code đang mở.

**3. Gửi lệnh** (nội dung lấy từ `lenh/L2-*.txt`, `lenh/L3-*.txt`…; lệnh luôn viết một dòng vì Enter là gửi). Gửi xong phải kiểm lệnh đã hiện trong đoạn chat:
```js
const ta=document.querySelector('textarea');
Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(ta, NOI_DUNG);
ta.dispatchEvent(new Event('input',{bubbles:true}));
await new Promise(r=>setTimeout(r,800));
document.querySelector('button[aria-label="Gửi"]').click();
```
Hoặc bấm vào ô "Nhắn tin", gõ nội dung rồi nhấn Enter. Mỗi lần gọi JS chỉ chờ tối đa 40 giây, chờ lâu hơn thì gọi nhiều lần.

**4. Tải ảnh về ĐỦ NÉT (1152×2048).** Ảnh trong khung chat chỉ là ảnh thu nhỏ 498 px — KHÔNG lấy ảnh đó. Mở cửa sổ xem trước từng ảnh rồi tải bản gốc, ĐÓNG xem trước giữa các ảnh (không đóng sẽ tải 4 lần cùng một ảnh). Đổi `TIEN-TO` thành tiền tố của lượt (vd `vNN-anh`):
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

- Ảnh về thư mục Tải xuống của Chrome (tệp thật có thể là WEBP dù tên .png — `nhan_tai.py` tự đổi sang PNG).
- Kiểm: các tệp phải khác dung lượng và cạnh dài ≥ 1500 px; nhỏ hơn là tải nhầm ảnh thu nhỏ → tải lại.
- Chỉ lấy ảnh của lượt mới nhất (chat dài có nhiều lượt).

**5. Tải clip về theo nhãn tên tệp.** Lệnh mẫu đã dặn Muse đặt tên (`c1-noi.mp4`…). Nhãn có thể có dạng `media-generation-s1-noi-0-…`, nên lọc bằng biểu thức, không đòi đuôi `.mp4`:
```js
const TIEN_TO='vNN-'; const out=[];
for (const v of [...document.querySelectorAll('video')].filter(v=>v.videoHeight>=1000)) {
  let e=v, nhan=''; for(let k=0;k<8&&e&&!nhan;k++){ nhan=(e.getAttribute&&e.getAttribute('aria-label'))||''; e=e.parentElement; }
  const m=nhan.match(/(c\d+-noi(-[a-z])?)/); if(!m){out.push('khong nhan: '+nhan.slice(0,40));continue;}
  const b=await (await fetch(v.currentSrc)).blob(); const a=document.createElement('a');
  a.href=URL.createObjectURL(b); a.download=TIEN_TO+m[1]+'.mp4'; document.body.appendChild(a); a.click(); a.remove();
  out.push(m[1]+' '+v.videoWidth+'x'+v.videoHeight); await new Promise(r=>setTimeout(r,800));
}
JSON.stringify(out)
```
Tệp về thư mục Tải xuống của Chrome (thường `~/Downloads`). Sau đó `python -X utf8 "<goi>/scripts/nhan_tai.py" <thư mục video> --tien-to vNN-` tự chuyển vào thư mục video và bỏ tiền tố. Tải ngay khi xong: khung chat chỉ giữ vài video mới nhất.

## Không làm
- Không bấm "Luôn cho phép", "Kết nối", không chấp thuận quyền thay người dùng.
- Không đọc tin nhắn riêng, thư hay dữ liệu khác trên trình duyệt.
- Không tìm cách lách chặn vùng hay bộ lọc của Muse.

## Kinh nghiệm thêm

- **Đính ảnh bằng bản JPG** (`gui/*.jpg`, chất lượng 92): ảnh PNG 1152×2048 nặng 3 MB, 4 ảnh vượt giới hạn 10 MB một lần đính.
- **Trình duyệt bị đổi giữa chừng:** nếu thấy trang đăng nhập Muse hoặc báo "tab không nằm trong nhóm", không đăng nhập; gọi lại `select_browser` đúng trình duyệt rồi chạy lệnh ngay trong cùng lượt gọi.
- **Tải ảnh lớn:** một lệnh JS chạy quá 45 giây làm treo tab: lượt nhiều ảnh thì chạy đoạn JS bước 4 nhiều lần (mỗi lần ≤ 4 ảnh).
- **Muse hay đổi thứ tự ảnh** so với thứ tự ẢNH A/B/C trong lệnh: xem tờ ghép rồi mới đặt tên `kN`.
- **Muse có lần ghép 2 cảnh vào một khung** (ảnh trên, ảnh dưới): lệnh có câu "mỗi ảnh một cảnh lấp đầy khung, không ghép ô".
