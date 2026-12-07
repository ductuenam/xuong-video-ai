---
name: video-quay-khoa-hoc
description: "Sản xuất trọn gói video bài giảng khóa học quay màn hình 16:9 (3–10 phút): viết kịch bản thực hành theo bước, tạo giọng (ElevenLabs hoặc Microsoft miễn phí), tự thao tác và tự quay trình duyệt trên Windows (ddagrab), tự che thông tin riêng tư, dựng bằng Remotion dùng chung của Xưởng (vẽ con trỏ mượt, khoanh cam có nhãn, phóng to, tua nhanh đoạn chờ AI, màn mở bài & tổng kết, đóng dấu bản quyền) và tự nghiệm thu. KÍCH HOẠT KHI: Người dùng muốn quay video bài học khóa học hướng dẫn thao tác phần mềm/web 16:9. KHÔNG KÍCH HOẠT KHI: Làm video dọc chia sẻ kiến thức không quay trình duyệt (dùng video-chia-se-kien-thuc) hoặc phim giới thiệu doanh nghiệp (dùng video-gioi-thieu-doanh-nghiep)."
---

> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong `.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua `tai-nguyen/<loại>/CHI_MUC.md`.

# Video bài học quay màn hình (video-quay-khoa-hoc)

> **Nguyên tắc học theo mẫu (`assets/mau/to-khung-mau.jpg` + `references/doi-chieu-VM0010.md`):** Học phong cách thẩm mỹ, nhịp chuyển cảnh và độ thoáng bố cục của mẫu, **không bám chấp làm giống hệt 100% số cảnh hay câu chữ cứng nhắc**.

Đầu vào: tên bài (và khóa) hoặc một video, kịch bản tham khảo. Đầu ra: thư mục bài có `thanh-pham.mp4` 1920×1080 đã nghiệm thu, bản nhẹ 720p, và sổ kinh nghiệm dày thêm sau mỗi bài.
Thời gian mục tiêu: từ lúc có kịch bản đến lúc giao ≤ 30–45 phút cho bài 4–6 phút (quay ~5 phút, dựng ~5–8 phút; máy không card lâu hơn).

Cốt lõi là **giọng trước, thao tác sau**: tạo giọng từng bước, đo độ dài, rồi máy tự thao tác trình duyệt sao cho mỗi bước vừa khít câu nói. Con trỏ, khoanh, phóng to, che mờ vẽ ở bước dựng từ nhật ký sự kiện, nên sửa hình không phải quay lại.

Mọi lời nói với người dùng (người dẫn / chủ khóa học): tiếng Việt, ngắn, rõ. Chỉ hỏi ở 4 cửa: (1) tên khóa, bài, đối tượng học; (2) duyệt kịch bản lời; (3) nhường màn quay / tự xác minh khi trang hỏi; (4) duyệt thành phẩm. Ngoài 4 cửa thì tự làm.

`<goi>` = thư mục cài gói này (thường `~/.claude/skills/video-quay-khoa-hoc`). Lệnh máy chạy dạng `python -X utf8 "<goi>/scripts/<tệp>.py" …`.

## Người soát (agent) — gọi ở bước nào
Gói kèm 2 agent trong `<goi>/agents/`; chép vào `~/.claude/agents/` (một lần, mở lại Claude) để Claude nạp sẵn. Gọi bằng công cụ Agent, `subagent_type` = tên agent, đưa đường dẫn thư mục bài + tệp cần soi. Agent nào chưa nạp thì gọi `general-purpose` và dặn: "Đọc và làm đúng vai trong `~/.claude/agents/<tên>.md` (không có thì `<goi>/agents/<tên>.md`)". Agent chỉ soi/chấm, không sửa; người làm sửa theo phiếu.
| Bước | Agent | Soi gì |
|---|---|---|
| 6 (sau khi quay, trên `quay/tho.mp4`, trước khi dựng) | `quay-khoa-hoc-soat-che` | lộ email, tên tài khoản, chat cũ, cửa sổ lạ; che thừa |
| 7 (thành phẩm, sau khi tự xem lại) | `quay-khoa-hoc-soat-che` + `quay-khoa-hoc-cham-bai` gọi song song | che lần cuối; chấm thang 10 đặt cạnh video mẫu, ĐẠT ≥ 8,5 mới giao |

## Bước 0 — Mở lại chuẩn (bắt buộc, MỖI bài)
Đọc `references/bai-hoc.md`, `references/loi-da-gap.md`, `references/kinh-nghiem.md`, `references/luat.md`, dòng cuối `references/nhat-ky-bai.md`; xem bản mẫu chuẩn `references/doi-chieu-VM0010.md` + `references/doi-chieu-VM0010.md` + `assets/mau/to-khung-mau.jpg` (bài mẫu đạt "rất tốt": tên, logo, số trong video là của bản mẫu, chỉ học cách làm), và bài mẫu đầy đủ ở `references/bai-mau/` (đủ `bai.json`, `ke-hoach.json`, `loi.json`, `phu-de.json`, `kich-ban.json`, `minh-hoa/`). Ghi vào `<bài>/PHIEU.md` **5 điều sống còn** trước khi viết:
1. **Đủ ý, dễ hiểu cho người mới:** vì sao → làm thật → thấy kết quả → ví dụ nghề khác → lỗi hay gặp → tổng kết + bài tập.
2. **Lời khớp màn hình:** chỉ nói điều đang thấy; lời về kết quả AI phát SAU khi kết quả hiện đủ, kết quả đứng ≥ 6 giây.
3. **Che đúng chữ riêng tư, không che thừa.**
4. **Quay một lần:** chạy khô → trả tài khoản về trạng thái quay → diễn tập → quay; hỏng thì quay lại đúng đoạn.
5. **Tự xem lại trước khi giao:** sai đâu sửa đó (lời/giọng bước đó hoặc `su-kien.json`, rồi `--tu dung`).

## Bước 1 — Chuẩn bị máy (một lần)
1. `python -X utf8 "<goi>/scripts/kiem_may.py"` → tự cài thư viện Python (chỉ cho người dùng), báo thiếu ffmpeg / Node / Chrome kèm lệnh cài. Rồi `kiem_may.py --cai-remotion` (cài bộ dựng, ~400 MB, một lần).
2. Chép `references/cau-hinh.mau.json` sang `<Xưởng>/cau-hinh/video-quay-khoa-hoc.json`, hỏi người dùng rồi điền: `thuongHieu` (tên học viện/kênh in ở màn tên bài), `dauChu` (chữ dấu bản quyền, vd "TÊN-KÊNH - số điện thoại"; để trống = không đóng dấu), `thuMucKhoaHoc`, `manQuay` (vị trí màn quay; `ddagrab` = số thứ tự màn cho FFmpeg, màn chính = 0). Tùy chọn: `nhanDien` (thư mục có `intro.mp4`, `outro.mp4`, `thanh-ten.mov`, `dau-ban-quyen.png` của khách), `taiNguyen` (`nhac/<tên>.mp3` nhạc có giấy phép khách tự tải, `am-ui/bam.mp3`). Màu khung khoanh, màn tên bài: sửa `CAM`, `CAM2` trong `<goi>/remotion/src/NhanDien.tsx`.
3. **Giọng:** muốn giọng nhân bản của chính mình thì người dùng tự đặt biến môi trường `ELEVENLABS_API_KEY` (khóa tài khoản ElevenLabs của họ) và `ELEVENLABS_VOICE_ID` (mã giọng họ đã nhân bản) — hướng dẫn trong `SKILL.md`. Claude KHÔNG nhận, không gõ, không ghi khóa vào tệp nào. Không có thì dùng giọng Microsoft miễn phí (`giong.nguon` = `edge`, `edgeGiong` = `vi-VN-HoaiMyNeural` nữ / `vi-VN-NamMinhNeural` nam).
4. Màn quay 1920×1080 dành riêng (màn phụ là tốt nhất; một màn thì trong lúc quay không dùng máy). Người dẫn tự đăng nhập công cụ cần quay trong hồ sơ quay bằng Chrome **thường**: `chrome --user-data-dir=<hoSoTrinhDuyet> <trang đăng nhập>`, xong đóng cửa sổ. Dùng **tài khoản quay riêng**, tắt nhớ chat cũ / bộ nhớ.
5. Tọa độ `xy` trong kịch bản tính theo khung CSS 1280×720 (do phóng 150%).

## Quy trình một bài
Thư mục bài: `<thuMucKhoaHoc>/<khóa>/<số>-<tên-ngắn>/`.
1. **Kiểm nguồn** trên trang chính thức của công cụ, ghi `nguon.md` (lời chỉ khẳng định điều có trong nguồn, kiểm đúng ngày làm bài; không link tiếp thị).
2. **Checklist `ke-hoach.json` trước** (mẫu `references/bai-mau/ke-hoach.json`): `muc_tieu`, `y` (mỗi ý: `loai` = vi-sao/kien-thuc/lam-that/ket-qua/truoc-sau/vi-du-khac/loi-hay-gap/luu-y/ket-bai, `noi_dung`, `buoc`), `che` (thứ riêng tư phải che). `kiem_truoc_quay.py` chặn nếu thiếu vì sao, làm thật, kết quả.
3. **Viết bài** theo cấu trúc trong `references/kinh-nghiem.md` (cửa 2: gửi người dẫn duyệt bảng lời):
   - `bai.json`: `khoa`, `so`, `ten`, `phutKeHoach`, `tongKet.y` (≤ 4 ý), `tongKet.baiTap`; tùy chọn `nhac`, `khongThuongHieu: true` (bỏ thương hiệu, intro, outro, dấu).
   - `loi.json`: lời đọc từng bước, số viết bằng chữ, có tiểu từ và câu hỏi/cảm thán. 1 phút lời ≈ 1.200 ký tự.
   - `phu-de.json`: chữ trên màn, chữ số, chính tả chuẩn.
   - `kich-ban.json`: `url_dau`, `truoc`, các bước `giong` + thao tác (`goto`, `di`, `bam`, `go`, `dan`, `cuon`, `khoanh`, `phong`, `che`, `cho`, `cho_xong`; cú pháp ở đầu `scripts/quay_thao_tac.py`). Trang minh họa ghi đường dẫn tương đối `"minh-hoa/bang.html"` (máy tự đổi thành `đường-dẫn-tệp-cục-bộ`). Thao tác phụ thuộc câu trả lời AI đặt `"tuy_chon": true`. Mỗi lần mở chat/trang mới đặt `"doan"`.
   - `minh-hoa/*.html`: bảng, khung mẫu tự làm, khổ CSS 1280×720, có `<meta name="google" content="notranslate">`.
4. **Chạy khô** một lần nếu bài có AI trả lời (xem câu trả lời thật, viết lời cho khớp). Xong **trả tài khoản về đúng trạng thái lúc quay**. Cắt ảnh mẫu chữ riêng tư (email, tên tài khoản) vào `<bài>/mau/rieng/` để máy dò lộ.
5. **Diễn tập**: `python -X utf8 "<goi>/scripts/chay_bai.py" <bài> --dien-tap` (~1 phút, không quay, không gửi tin cho AI), báo bước bấm trượt. Bước làm đổi tài khoản thật đặt `"khong_dien_tap": true`.
6. **Chạy** (cửa 3: báo người dẫn để trống màn quay): `chay_bai.py <bài>` = giọng → kiểm → quay → soát che bản thô → xem bản thô (máy DỪNG, Claude mở `quay/xem-tho.jpg`, so phụ đề từng ô với màn hình) → gọi `quay-khoa-hoc-soat-che` trên `quay/tho.mp4` → đúng hết mới `--tu dung` → dựng → nghiệm thu → tự xem lại.
   Hỏng giữa chừng: máy giữ phần đã quay và in lệnh `--tu-doan <đoạn>`. Mặc định quay bằng chuột ảo (Playwright) để người dẫn làm việc khác; chỉ dùng `"che_do": "tay_that"` (chuột thật, Windows) khi trang chặn máy điều khiển, và phải DỪNG hỏi người dẫn nhường chuột trước. Trang hỏi "Verify you are human": máy kêu bíp, người dẫn tự xác minh; Claude không tự bấm.
7. **Tự xem lại, lỗi thì sửa luôn**: `xem_lai.py` cắt khung cuối mỗi bước, giữa mỗi khoanh, lúc bật/tắt mỗi vùng che vào `dung/xem-lai.jpg` + `dung/xem-lai.md`. Claude mở ảnh, đánh dấu từng dòng (lời khớp màn, không lộ, không che thừa, kết quả đứng đủ lâu). Sai thì sửa rồi `--tu dung`. Rồi gọi song song `quay-khoa-hoc-soat-che` + `quay-khoa-hoc-cham-bai` trên `thanh-pham.mp4`; chưa ĐẠT thì sửa theo phiếu.
8. **Giao** (cửa 4): thời lượng thật so kế hoạch, đường dẫn thành phẩm + bản nhẹ, điểm phiếu chấm, phần máy không kiểm được.
9. **Rút kinh nghiệm** (bắt buộc):
   ```
   python -X utf8 "<goi>/scripts/rut_kinh_nghiem.py" <bài> --loi "hiện tượng | nguyên nhân | cách sửa | khóa bằng" --kinh-nghiem "mục | nội dung" --gop-y "lời người dẫn" --ket-qua "Chờ duyệt"
   ```
   Ghi nhật ký bài (thời lượng, số lần quay, giờ máy, lỗi mới), thêm lỗi vào `references/loi-da-gap.md`, làm bản nhẹ 720p nếu thành phẩm > 30 MB. Lỗi khóa được bằng máy thì thêm mục kiểm vào `kiem_truoc_quay.py` / `nghiem_thu_bai.py`; chỉ khóa được bằng "luật" thì ghi `references/luat.md` và một dòng `references/bai-hoc.md`.

## Cắt bài dài thành video ngắn
Sau khi bài được duyệt: chọn 3–5 khoảnh khắc trọn ý (một việc làm xong có kết quả thấy trên màn, nói lại được trong 30–60 giây), lập bảng (tên đoạn, bước, giây bắt đầu–kết thúc, câu móc 3 giây đầu, điểm móc câu/giá trị/trọn ý 1–5) cho người dẫn chọn. Không tự dựng cả 5. **Không cắt nguyên khung 16:9 thành dọc** (chữ quá nhỏ): dùng đoạn quay của bước đó trong một bố cục dọc riêng, khoanh đúng chỗ đang nói, câu kết mời xem bài đầy đủ.

## Ghép video quay ngoài (máy ảo, ứng dụng máy tính)
Phần chuột ảo không quay được (chạy tệp cài, hộp thoại hệ điều hành) thì người dẫn tự quay rồi gửi tệp gốc. Viết `<bài>/ke-hoach-ghep.json` (cú pháp đầu `scripts/ghep_quay_ngoai.py`): khúc "ghi" (bước của bản quay web), "ngoai" (clip ngoài có tua, khoanh, phóng theo giây clip gốc, tọa độ 1920×1080), "anh" (ảnh tĩnh); mỗi khúc một lời, giọng tạo bằng `giong.py`. Rồi `chay_bai.py <bài> --tu dung`. Soi clip gốc bằng tờ khung 2 giây rồi 0,5 giây quanh chỗ bấm trước khi đặt khoanh.

## Đoạn quay thật
Người dẫn gửi tệp gốc (không qua ứng dụng chat nén video): `<bài>/quay-that/mo.mp4`, `ket.mp4`. Bước dựng tự đưa về 1920×1080, lọc ồn nhẹ, gắn thanh tên (`nhanDien/thanh-ten.mov` nếu có) vào đoạn mở.

## Quay trong trình duyệt đã đăng nhập của người dẫn (Cốc Cốc / Chrome hồ sơ riêng)
Trang cần tài khoản người dẫn tự đăng nhập (Facebook, trình quản lý quảng cáo…): `kich-ban.json` có `"che_do": "tay_that"`, `"trinh_duyet": "coccoc"`, `"ho_so_coccoc": "<Profile N>"`, `"phong_truoc": [các trang sẽ mở]`. Chạy khô bằng `scripts/chay_kho.py`. Trang hay đổi bố cục thì khoanh, bấm, che theo ảnh mẫu (`"chon": "anh:mau/x.png"`). Tắt thanh dấu trang (lộ thư mục riêng). Khóa **cơ bản** theo mục "Khóa cơ bản: dạy như người thầy" trong `references/luat.md`.

## Luật cứng
- Không nhập mật khẩu, không tạo tài khoản, không thanh toán, không tự bấm ô kiểm tra chống máy tự động, không đăng video lên đâu.
- Không ghi khóa API, mật khẩu, số tài khoản vào tệp nào của gói hay bài. Khóa chỉ nằm trong biến môi trường của người dùng.
- Nhạc nền chỉ bài có giấy phép dùng thương mại do người dùng tự tải (gói không kèm nhạc). Phông: Be Vietnam Pro (OFL, `assets/fonts/FONT-LICENSE.txt`).
- Video ví dụ dùng tên doanh nghiệp giả (vd "Tiệm Tre Xinh"), không dùng tên khách thật.
- Máy yếu (8 GB, không card): dựng một bài một lúc, đặt `KHOA_HOC_LUONG=1`; ép CPU bằng `KHOA_HOC_KHONG_CARD=1`.
