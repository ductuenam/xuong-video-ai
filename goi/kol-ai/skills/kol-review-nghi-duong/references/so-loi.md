# Sổ lỗi KOL review du lịch

Đọc trước MỖI video. Mỗi lỗi một dòng: lỗi – vì sao – cách tránh. Lỗi mới (khách chỉ ra hoặc tự bắt được) ghi thêm ở cuối, kèm ngày, để video sau không lặp.

## Mặt KOL
| Lỗi | Vì sao | Cách tránh |
|---|---|---|
| Mặt KOL đổi giữa các bối cảnh (lỗi lớn nhất của video mẫu) | Mỗi cảnh tạo ảnh KOL riêng không khóa mặt | Mọi ảnh KOL sửa từ ảnh đã duyệt; đính `kol/mat-chuan.png`; `khoa_mat.py`; khách duyệt tờ mặt |
| Clip trôi mặt (mặt bè, tóc đổi màu, đổi người) ở hơn nửa số cảnh | Khung đầu toàn thân, mặt nhỏ (~90 px); câu "máy trôi lại gần" làm Muse vẽ lại mặt | Khung đầu TRUNG CẢNH, mặt ≥ 1/5 bề ngang; đính mặt chuẩn CUỐI làm tham chiếu; MÁY CỐ ĐỊNH |
| Mặt lệch ngay từ ảnh khung đầu nên clip nào cũng lệch | Ảnh khung đầu không đính mặt chuẩn | Lệnh L2 luôn đính ảnh KOL đã duyệt + tả mặt (`mo_ta_mat`); soi khung đầu cạnh mặt chuẩn trước khi làm clip |
| Ảnh khung đầu đã hơi lệch (mặt nghiêng, nắng mờ) → clip trôi cả 3 lần | Muse trôi thêm từ ảnh đã yếu | Khung đầu phải giống rõ mặt chuẩn; cảnh khó giữ mặt thì dùng clip cảnh rộng không người + lồng tiếng |
| Vẽ lại một cảnh làm tóc đổi màu, lệch các cảnh khác | Lệnh chỉ tả mặt, không khóa tóc | Đính kèm một khung của cảnh liền kề làm mẫu tóc/da |
| Đổi cách khóa mặt giữa chừng, giữ vài clip cũ → lộ lệch mặt | So chéo giữa cảnh khắt khe hơn so từng clip | Đổi cách thì tạo lại cả bộ clip |
| Ánh hoàng hôn làm mặt bè, son đậm | Ánh cam xiên + Muse tự trang điểm đậm | Lệnh "ánh sáng trung tính dịu trên mặt, trang điểm nhẹ như ảnh chuẩn" |
| Phóng khung > 1,12 ở cảnh ánh vàng làm mặt bè, già | Phóng làm lộ lệch mặt | Cảnh mặt nhỏ/ánh vàng không phóng |
| Hình xăm, vòng cổ lúc có lúc không | Muse tự thêm chi tiết | Lệnh "không hình xăm, không vòng cổ"; soi cả cổ ngực |

## Diễn xuất, giọng
| Lỗi | Vì sao | Cách tránh |
|---|---|---|
| KOL nhíu mày, mếu khi nói câu than (nỗi đau) | Muse diễn theo nghĩa câu | Viết câu than thành câu hỏi vui ngắn "…đúng không nào?"; dặn "vẫn dịu, không mếu" |
| KOL cười nhoẻn sau chữ cuối mỗi cảnh (nhìn rất máy) | Muse mặc định cười khi hết lời | Lệnh: sau chữ cuối môi khép, mặt bình thường; dựng cắt ngay sau chữ cuối (≤ 0,25 giây) |
| Nhắm mắt 1 giây khi nói câu tả cảm giác ("yên tĩnh lắm") | Muse diễn "thư thái" | Lệnh "mắt mở suốt câu, chỉ chớp nhanh"; còn nhắm thì phủ ảnh bối cảnh đúng đoạn đó |
| Lời có "ngẩng lên" → KOL ngửa nhìn trần 3 giây | Muse diễn theo chữ | Tránh chữ chỉ động tác lớn; lệnh "chỉ ngước mắt nửa giây" |
| Clip đổi vùng miền giọng giữa video, nói chậm như kể chuyện | Mỗi clip Muse tự chọn giọng; máy KHÔNG đo được vùng miền | Lệnh ghi một giọng cho mọi video; BƯỚC NGHE TAI bắt buộc (`bang-kiem.md` mục E) |
| Muse đọc luôn phần hướng dẫn phát âm ở cuối clip | Muse coi là lời | Không ghi phát âm trong lệnh; từ tiếng Anh để nguyên |
| Muse đọc sai thanh, vấp cụm khó ("mát rượi", "mấy cái hang") | Cụm khó đọc | Đổi cụm ("mát lạnh", "cả mấy hang") |
| Muse tự đọc thêm tên/chữ sau câu kết | Muse tự chốt | Cắt trước chữ thừa, dừng hình khung cuối (`giu_cuoi`) |
| Muse tự thêm người lạ sau lưng KOL | Muse thêm người khi cảnh trống | Lệnh "trong khung không thêm người lạ suốt clip" |
| Muse vẽ vật sai mẫu khi lời bảo KOL cầm/nhấc vật | Ảnh khung đầu không có vật đó | Không bảo KOL cầm vật mà khung đầu không có |

## Bối cảnh, sự thật
| Lỗi | Vì sao | Cách tránh |
|---|---|---|
| Clip đổi bối cảnh giữa chừng | Máy đẩy sát mặt rồi Muse vẽ nền mới | "bối cảnh giữ nguyên y như khung đầu" + máy cố định |
| Muse thêm đồ vật/tiện ích không có ở khu | Muse "làm đẹp" cảnh | Lệnh L2 "giữ nguyên bối cảnh như ảnh gốc, không thêm đồ vật, tiện ích"; soi khung đầu cạnh ảnh gốc |
| 7/8 cảnh cùng một góc | Tạo mọi khung đầu từ một ảnh | Mỗi cảnh một chỗ khác của khu, ánh sáng đổi theo giờ |
| Thư mục `boi-canh/` lẫn ảnh có KOL → phủ ảnh lại có mặt KOL, miệng đứng yên | Lấy nhầm ảnh khung đầu | `boi-canh/` CHỈ chứa ảnh KHÔNG người |
| Video địa điểm thiếu cảnh rộng, nhịp chậm | Chỉ có trung cảnh KOL | Tạo 2–3 clip cảnh rộng không người trên Muse, dựng bằng `video_phu` (có nhãn "Cảnh minh họa AI") |

## Dựng
| Lỗi | Vì sao | Cách tránh |
|---|---|---|
| Phụ đề cắt giữa từ ghép ("du / lịch") | Chia cụm cứng | Đã sửa trong `dung_video.py` (bảng từ ghép `GHEP`; thêm từ ghép tên riêng của khu nếu cần) |
| Tiếng lệch hình dần khi nối nhiều đoạn | Khung đệm AAC | Đã sửa: đoạn trung gian tiếng PCM, tròn số khung |
| Sửa `cat` tay làm mất chữ (người xem hiểu sai) | Cắt theo giây không xem mốc chữ | Sau mỗi lần sửa `cat`: `so_loi.py` trên thành phẩm với lời đủ 8 cảnh; THIẾU chữ là CHẶN |
| Còn lặng 0,8 giây giữa câu | Whisper gộp lặng vào mốc chữ | `lap_ke_hoach.py` dò lặng thật bằng `silencedetect` rồi cắt |
| Tên riêng bị cắt cụt ở cuối cảnh | Whisper đặt mốc kết thúc chữ có phụ âm tắc sớm | Lùi chỗ cắt tới khi tiếng < −40 dB rồi +0,05 giây; nghe lại đoạn cắt |
| Chỗ nối hai cảnh dính chữ | Cắt sát chữ cuối | Chừa 0,1–0,15 giây sau chữ cuối, nghỉ ≥ 0,2 giây giữa cảnh |
| Nhạc chìm cuối bài, tắt cụt | Chuẩn hóa động | Đã sửa: trộn không nén, bù cố định −14 LUFS, nhạc nhỏ dần 0,9 giây cuối |
| Nhiều ảnh tĩnh chèn → giống trình chiếu | Dùng ảnh chèn che lỗi | Ảnh chèn chỉ khi lời nói về ảnh/view, ≤ 2,4 giây, có đẩy chậm |
| Phủ ảnh tĩnh CÓ MẶT KOL lên đoạn đang nói → miệng đứng yên | Che lỗi bằng ảnh khung đầu | Chỉ phủ ảnh/clip KHÔNG người |
| Mở đầu bằng ảnh có KOL → mặt nhảy cỡ khi sang clip | Ảnh toàn hơn clip | Mở đầu bằng ảnh bối cảnh không người (mặc định) |
| Dừng hình kết bằng ảnh khác cỡ → nhảy hình đúng lúc thẻ kết | Dùng ảnh khác khung | `"giu_cuoi"` trong video.json (dừng trên khung cuối của chính cú đó) |
| Clip phủ ngắn hơn đoạn → lặp, nhảy hình | Lặp clip | Đã sửa: giữ khung cuối; đoạn ≤ độ dài clip phủ |
| Phụ đề/thẻ lóe 2–4 khung trước điểm cắt | Mốc Whisper sớm hơn cắt thật | Đã sửa trong `dung_video.py`: tự dời ra sau điểm cắt |
| Thẻ nhấn ý cảnh 1 đè lên nhãn "Người mẫu ảo do AI tạo ra" | Nhãn KOL hiện 1,7 giây đầu cảnh 1 ở cùng chỗ với thẻ | `khi_noi` của thẻ cảnh 1 đặt ở nửa sau câu (sau giây ~2,7 của video) |

## Muse
| Lỗi | Vì sao | Cách tránh |
|---|---|---|
| Từ chối tạo bộ đồ hở vai, satin trễ vai | Bộ lọc an toàn | Linen kín đáo, khoác ngay ngắn |
| Gửi lệnh lúc trang đang tải → lệnh không lọt | Ô nhập chưa sẵn | Sau khi Gửi, kiểm lệnh đã hiện trong đoạn chat |
| Báo xong nhưng không gắn video / chỉ trả 1/2 | Lỗi Muse | Nhắn "gửi tệp video đó vào đây" / "còn thiếu VIDEO 2" |
| Ảnh ra rộng hơn lệnh (toàn thân dù ghi trung cảnh) | Muse hay lùi máy | Nhắn lại "máy đứng GẦN hơn, cắt từ thắt lưng" |
| Ghép 2 cảnh vào một khung | Muse tự ghép | Lệnh "mỗi ảnh một cảnh lấp đầy khung, không ghép ô" |
| Trang Muse chặn `eval` | CSP của muse.ai | Không dùng `eval` trong JS |

## Lỗi mới (ghi thêm dưới đây)
| Ngày | Lỗi | Vì sao | Cách tránh |
|---|---|---|---|
