# CHỈ MỤC TIẾNG HIỆU ỨNG

> AI đọc tệp này để chọn tiếng theo **Nhóm**, **Điểm nhấn** và **Dùng khi**; đặt giây mạnh nhất trùng lúc hình hoặc chữ xuất hiện.

Tổng: 47. Cột "Gói": ★ = có trong gói cốt lõi/nhẹ; tên ngành = gói mở rộng theo ngành. Tên tệp = `<mã>_<mô-tả-ngắn>`; AI tìm theo mã và mô tả trong bảng này, không đoán theo tên tệp.

| Nhóm | Ý nghĩa | Số |
|---|---|---|
| `giao-dien` | Tiếng giao diện | 15 |
| `chuyen-canh` | Chuyển cảnh | 8 |
| `doi-song` | Đời sống | 8 |
| `nen-khong-khi` | Nền không khí | 6 |
| `tien-ban-hang` | Tiền và bán hàng | 6 |
| `cam-xuc` | Cảm xúc | 4 |

Cột: **Giây** = độ dài · **Điểm nhấn** = giây mạnh nhất, đặt trùng lúc hình đổi · **Dùng khi** = tình huống hợp. Độ lớn và lời khuyên tăng/giảm ở `chi-muc.csv` (cột `do_lon`).

## Tiếng giao diện (`giao-dien`)

| Mã | Gói | Mô tả | Từ khóa | Giây | Điểm nhấn | Dùng khi |
|---|---|---|---|---|---|---|
| AM0001 | ★ | Tiếng màn trập máy ảnh: ba tiếng tách rất ngắn, nhỏ | chup-anh, may-anh, man-trap, tach, khoanh-khac | 0.35 | 0.19 | hiện ảnh chụp, khoảnh khắc, khung ảnh bật ra |
| AM0002 | ★ | Tiếng "bụp" trầm rất ngắn khi một thẻ hay dòng chữ bật ra | hien-the, hien-chu, bat-ra, pop, giao-dien, nhan-manh | 0.18 | 0.02 | thẻ chữ, từ khóa, con số hiện lên màn hình |
| AM0005 | ★ | Tiếng nhiễu kỹ thuật số, rè giật ngắn kiểu lỗi màn hình; rất to | nhieu, glitch, loi, ky-thuat-so, cong-nghe, giat | 0.83 | 0.10 | cảnh lỗi, hacker, chuyển cảnh kiểu công nghệ |
| AM0006 | ★ | Tiếng chuông "ting" trong, ngân dài khoảng 3 giây | thanh-cong, hoan-thanh, chuong, ting, ket-qua, chuc-mung | 3.00 | 0.03 | báo xong, đạt kết quả, con số nổi bật, cuối video |
| AM0007 | ★ | Ba tiếng "tít" ngắn liền nhau như thông báo điện thoại | thong-bao, tit, tin-nhan, dien-thoai, nhac-viec, lien-he | 0.38 | 0.04 | hiện thông báo, tin nhắn, số điện thoại, lời kêu gọi |
| AM0015 | ★ | Sáu tiếng bíp điện tử ngắn cách đều nhau từ giây 0,1 đến 1,0, phổ có vạch cao độ cố định không đi lên, chất âm game 8-bit (trang nguồn: Digital Audio – powerUp · Kenney) | bip, game, 8-bit, dien-tu, vui-nhon, tang-cap, giao-dien | 1.20 | 0.10 | hiệu ứng vui kiểu game: tăng điểm, mở khóa, thăng hạng; đặt giây 0,1 trùng lúc hình đổi |
| AM0027 | ★ | Tiếng màn trập máy ảnh cơ hai nhịp: tách ở giây 0,03–0,12 và cạch rõ hơn ở giây 0,15–0,25, tắt trước 0,36 (trang nguồn: Trigger of camera 1 · BigSoundBank) | chup-anh, may-anh, man-trap, khoanh-khac, san-pham, check-in | 0.43 | 0.20 | hiện ảnh sản phẩm, khoảnh khắc, khung hình đóng băng; đặt giây 0,2 trùng lúc khung hình dừng |
| AM0028 | ★ | Tiếng click rất ngắn và gọn (khoảng 0,02 s) ngay đầu tệp (trang nguồn: Interface Sounds – click · Kenney) | click, bam-nut, chuot, chon, giao-dien, nhanh | 0.10 | 0.01 | bấm nút, chọn mục, con trỏ nhấp trên màn hình quay lại; đặt giây 0 trùng lúc nút sáng |
| AM0029 | ★ | Tiếng máy đánh chữ cơ: khoảng mười tiếng gõ rời, cách không đều từ giây 0,1 đến 2,8, mỗi tiếng sắc và tắt nhanh (trang nguồn: Typewriter 6 · BigSoundBank) | danh-may, go-chu, viet, tieu-de, tin-tuc, hien-chu, co-dien | 3.00 | 1.15 | chữ hiện từng ký tự, tiêu đề tin tức, viết kế hoạch; trải theo chữ chạy, tiếng gõ to ở giây 1,15 |
| AM0030 | ★ | Tiếng gõ bàn phím chậm, từng cụm phím rời từ giây 0,05 đến 2,6, có một khoảng im hẳn ở giây 2,2–2,4 (trang nguồn: Slow keyboard · BigSoundBank) | go-phim, ban-phim, may-tinh, van-phong, nhap-lieu, cong-nghe, lam-viec | 3.00 | 0.07 | cảnh làm việc với máy tính, gõ tin nhắn, nhập liệu; trải theo cảnh gõ, phím to nhất ở giây 0,07 |
| AM0031 | ★ | Tiếng báo lỗi rè trầm hai nhịp ngắn liền nhau ở giây 0,02–0,18, phổ nhiều vạch hài kiểu buzz (trang nguồn: Interface Sounds – error · Kenney) | loi, sai, canh-bao, tu-choi, khong-nen, giao-dien | 0.50 | 0.10 | chỉ ra lỗi sai, việc nên tránh, so sánh sai-đúng; đặt giây 0,02 trùng lúc dấu X hiện |
| AM0032 | ★ | Tiếng pop điện tử dạng bong bóng, vài nhịp nảy nhỏ dần trong 0,35 s, cao độ trầm hơi đi lên (~400–600 Hz) (trang nguồn: Interface Sounds – maximize · Kenney) | pop, bat-the, hien-ra, phong-to, giao-dien, vui | 0.38 | 0.07 | thẻ hoặc ảnh phóng to bật ra, danh sách hiện lần lượt; đặt giây 0,07 trùng lúc thẻ hiện |
| AM0033 | ★ | Tiếng pop ngắn gọn có cao độ ~800 Hz, bật mạnh ngay đầu rồi tắt trong khoảng 0,06 s (trang nguồn: Interface Sounds – drop · Kenney) | pop, tha, bat-ra, hien-chu, giao-dien, nhanh | 0.19 | 0.01 | chữ hoặc biểu tượng rơi vào chỗ; đặt giây 0 trùng lúc hình hiện |
| AM0034 | ★ | Tiếng tít xác nhận ngắn, cao độ trượt lên (~400 lên ~1200 Hz) trong 0,28 s, mạnh ở đầu rồi nhỏ dần (trang nguồn: Interface Sounds – confirmation · Kenney) | thanh-cong, xac-nhan, tich-dung, hoan-thanh, dat-muc-tieu, giao-dien | 0.29 | 0.01 | tích dấu đúng, xác nhận đơn, hoàn thành bước; đặt giây 0 trùng lúc dấu tích hiện |
| AM0035 | ★ | Tiếng "bông" trầm rất ngắn (~280 Hz), rung tắt trong khoảng 0,05 s (trang nguồn: Interface Sounds – bong · Kenney) | thong-bao, bong, tram, hien-the, trung-tinh, giao-dien | 0.12 | 0.01 | hiện thông báo nhẹ, chú thích nhỏ; đặt giây 0 trùng lúc thông báo hiện |

## Chuyển cảnh (`chuyen-canh`)

| Mã | Gói | Mô tả | Từ khóa | Giây | Điểm nhấn | Dùng khi |
|---|---|---|---|---|---|---|
| AM0003 | ★ | Tiếng vút lướt nhanh, nhẹ, tắt dần trong nửa giây | luot, vut, whoosh, chuyen-canh, nhanh, nhe | 0.78 | 0.33 | chuyển cảnh nhẹ, chữ trượt vào |
| AM0004 | ★ | Tiếng gió vút dồn dần lên rồi cắt gọn ở giây 1,1 | luot-manh, vut, riser, don-len, chuyen-canh, cao-trao | 1.33 | 1.10 | chuyển cảnh lớn; đặt sao cho giây 1,1 trùng điểm cắt cảnh |
| AM0012 | ★ | Tiếng nổ trầm xa: đập mạnh ngay giây 0, dải trầm (~160 Hz) rung dội rồi tắt dần trong khoảng 1 giây, sau đó đuôi rất nhỏ tới 2,5 s (trang nguồn: Muffled Distant Explosion · OpenGameArt) | boom, tram, no, chuyen-canh, cao-trao, mo-man, manh, hanh-dong | 2.50 | 0.01 | chuyển cảnh lớn, hiện tiêu đề, cao trào; tiếng đập ngay đầu tệp nên đặt giây 0 trùng điểm cắt cảnh |
| AM0013 | ★ | Tiếng đập trầm nặng rất ngắn ở giây 0,04, rung vài nhịp rồi tắt trước giây 0,3 (trang nguồn: Impact Sounds · Kenney) | dap, impact, tram, nhan-manh, chuyen-canh, hien-chu, manh | 0.65 | 0.04 | nhấn mạnh con số, chữ đập vào màn hình, cắt cảnh dứt khoát; đặt giây 0,04 trùng lúc hình đổi |
| AM0014 | ★ | Tiếng quẹt xoẹt rất ngắn (khoảng 0,05 s) ở giây 0,15, phổ sáng loang đều kiểu tiếng ồn, trước và sau gần như im (trang nguồn: Casino Audio – card slide · Kenney) | luot, quet, xoet, chuyen-canh, truot-chu, nhanh, nhe | 0.60 | 0.15 | chữ hoặc thẻ trượt vào, lật nhanh giữa các ảnh; đặt giây 0,15 trùng lúc hình đổi |
| AM0016 | ★ | Tiếng vút gió mạnh và ngắn: dâng từ giây 0,2, mạnh nhất ở giây 0,34, tắt trước giây 0,55; phổ dày ở dải trầm-trung (trang nguồn: Whoosh 4 · BigSoundBank) | vut, whoosh, chuyen-canh, nhanh, manh, luot, nang-dong | 1.11 | 0.34 | chuyển cảnh nhanh, chữ bay vào; đặt giây 0,34 trùng điểm cắt cảnh, bỏ khoảng im sau giây 0,6 |
| AM0017 | ★ | Tiếng vút gió dạng phồng lên rồi xẹp: to dần từ giây 0 tới 0,5 rồi nhỏ dần tới 1,05; phổ loang rộng thiên về dải cao (trang nguồn: Air Whoosh · OpenGameArt) | vut, whoosh, gio, chuyen-canh, phong-len, muot | 1.10 | 0.51 | chuyển cảnh mềm, ảnh mờ dần sang ảnh khác; đặt giây 0,5 trùng điểm cắt cảnh |
| AM0018 | ★ | Tiếng vút nhẹ rất ngắn dồn ở giây 0,2–0,3, mạnh nhất giây 0,24, trước và sau im (trang nguồn: Whoosh 5 · BigSoundBank) | vut, whoosh, nhe, nhanh, chuyen-canh, truot-chu | 0.60 | 0.24 | chuyển cảnh nhẹ, chữ trượt vào, đổi ảnh nhanh; đặt giây 0,24 trùng lúc hình đổi |

## Đời sống (`doi-song`)

| Mã | Gói | Mô tả | Từ khóa | Giây | Điểm nhấn | Dùng khi |
|---|---|---|---|---|---|---|
| AM0019 | ★ | Tiếng xèo đều trên chảo nóng suốt 5 s, ồn dồn ở dải rất cao (trọng tâm ~12 kHz), vào ra mềm, vài tiếng lách tách nổi lên quanh giây 3,2–3,5 (trang nguồn: Frying pan 2 · BigSoundBank) | bep, nau-an, xeo, chao, nha-hang, quan-an, am-thuc, mon-ngon | 5.00 | 0.00 | cảnh bếp, món đang nấu, quảng cáo quán ăn; trải nền suốt cảnh, không có điểm nhấn rõ |
| AM0020 | ★ | Tiếng bút chì sột soạt trên giấy từ giây 0,3 đến 3,0, nhiều nét ngắn liên tiếp, ngắt nhịp ở giây 0,8 (trang nguồn: Pencil signature 1 · BigSoundBank) | ky-ten, but, hop-dong, chot-don, van-phong, giay-to, cam-ket | 3.41 | 0.86 | ký hợp đồng, chốt đơn, cam kết; trải từ giây 0,3 tới 3,0, nét mạnh ở giây 0,86 và 1,8 |
| AM0021 | ★ | Tiếng chuông gió leng keng nhiều nhịp thưa từ giây 0,1 đến 2,0, âm rất cao (trọng tâm ~14 kHz) có cao độ ngân, nhịp to nhất ở giây 1,0 (trang nguồn: Chimes dream 1 · BigSoundBank) | chuong-gio, leng-keng, thu-gian, spa, mo-mang, nhe-nhang, cua-hang | 2.30 | 1.00 | mở cảnh nhẹ nhàng, spa, ý tưởng chợt đến, chuyển cảnh mơ màng; đặt giây 1,0 trùng lúc hình đổi |
| AM0022 | ★ | Tiếng tách sứ chạm nhẹ ở giây 0,25, vài tiếng lạch cạch nhỏ, rồi đặt xuống mặt bàn rõ nhất ở giây 1,7–1,8 (trang nguồn: Cup on a table · BigSoundBank) | tach, coc, ban, cafe, quan-ca-phe, tra, doi-thuong | 1.97 | 1.75 | cảnh quán cà phê, mời trà, khoảnh khắc thư thái; đặt giây 1,75 trùng lúc tách chạm bàn trên hình |
| AM0023 | ★ | Ba tiếng gõ cửa gỗ đều nhau ở giây 0,05, 0,34 và 0,66, mỗi tiếng ngân ngắn rồi tắt trước giây 1,0 (trang nguồn: Knock on a light door · BigSoundBank) | go-cua, khach-den, giao-hang, mo-dau, bat-ngo, doi-thuong | 1.20 | 0.34 | có khách tới, giao hàng, mở đầu câu chuyện; ba nhịp ở giây 0,05/0,34/0,66 khớp ba lần cắt nhanh |
| AM0024 | ★ | Tiếng lật trang giấy sột soạt nhỏ, tiếng phạch rõ nhất ở giây 0,78, vài tiếng nhỏ quanh giây 1,2 (trang nguồn: Pages that turn 5 · BigSoundBank) | lat-trang, sach, tai-lieu, hoc-tap, dao-tao, ke-chuyen | 1.79 | 0.78 | chuyển chương, mở tài liệu, kể chuyện, video dạy học; đặt giây 0,78 trùng lúc chuyển trang hoặc cảnh |
| AM0025 | ★ | Tiếng mở cửa ngắn: cạch mạnh ở giây 0,15–0,22, sau đó vài tiếng nhỏ lạch cạch và tắt ở giây 0,9 (trang nguồn: RPG Audio – doorOpen · Kenney) | mo-cua, bat-dau, chao-don, cua-hang, khai-truong, doi-thuong | 0.92 | 0.20 | mở đầu video, chào khách, bước vào cửa hàng; đặt giây 0,2 trùng lúc hình đổi |
| AM0026 | ★ | Tiếng rót nước vào cốc lách tách liên tục từ giây 0,15 đến 4,2, dày hơn ở đoạn 0,3–1,5 rồi thưa dần (trang nguồn: Hot water in mug 2 · BigSoundBank) | rot-nuoc, coc, cafe, tra, quan-ca-phe, do-uong, buoi-sang, thu-gian | 4.78 | 0.34 | pha cà phê, rót trà, giới thiệu đồ uống; trải theo cảnh rót, nhịp rõ đầu tiên ở giây 0,34 |

## Nền không khí (`nen-khong-khi`)

| Mã | Gói | Mô tả | Từ khóa | Giây | Điểm nhấn | Dùng khi |
|---|---|---|---|---|---|---|
| AM0036 | ★ | Tiếng chim hót buổi sáng 30 s: nền ríu rít đều, có hai đoạn chim hót to rõ ở giây 4,5–7 và 18–19, vào ra mềm (trang nguồn: Wake birds 2 · BigSoundBank) | chim, buoi-sang, thien-nhien, thu-gian, spa, cafe, yen-binh, nen | 30.00 | 5.03 | trải nền mở đầu buổi sáng, spa, quán cà phê sân vườn; đoạn chim to ở giây 4,5–7 có thể làm điểm nhấn |
| AM0037 | ★ | Tiếng mưa nhẹ rơi trên sân suốt 30 s, ồn đều phủ rộng dải tần, vài giọt to lẻ tẻ, vào ra mềm (trang nguồn: Summer rain on terrace · BigSoundBank) | mua, mua-nhe, thu-gian, cafe, spa, tram-lang, ke-chuyen, nen | 30.00 | 0.00 | trải nền cảnh trầm lắng, kể chuyện, quán cà phê ngày mưa; đều suốt tệp, không có điểm nhấn |
| AM0038 | ★ | Tiếng nhà hàng nhỏ đông khách 30 s: rì rầm nhiều người nói chuyện, vài lúc vọt to ở giây 3, 5,5–7,5 và 11, nửa sau đều hơn (trang nguồn: Small restaurant conversations · BigSoundBank) | nha-hang, quan-an, dong-khach, am-thuc, ban-hang, nhon-nhip, nen | 30.00 | 11.16 | trải nền cảnh quán đông khách, giới thiệu nhà hàng; nên dùng đoạn đều 15–30 s để tránh chỗ vọt ở giây 11 |
| AM0039 | ★ | Tiếng phố nhỏ 30 s: nền xa rất nhỏ, xe chạy qua rõ ở giây 11–14 và 18–20, hai tiếng động ngắn ở giây 15,8 và 16,8, vào ra mềm (trang nguồn: Little Parisian street · BigSoundBank) | pho, duong-pho, xe-qua, do-thi, cua-hang, nhon-nhip, nen | 30.00 | 13.15 | trải nền cảnh đường phố, mặt tiền cửa hàng; đoạn 0–8 s rất nhỏ, xe qua ở giây 12–13 có thể làm điểm nhấn |
| AM0040 | ★ | Tiếng sân quán cà phê 30 s: rì rầm đều liên tục, vài lúc to lên ở giây 1–2 và 21, một tiếng va chạm ngắn ở giây 19,3 (trang nguồn: Coffee shop at the Capucins · BigSoundBank) | quan-ca-phe, cafe, khong-khi, nhon-nhip, tro-chuyen, dich-vu, nen | 30.00 | 0.00 | trải nền cảnh quán cà phê, giới thiệu đồ uống; không có điểm nhấn để đặt hình, tránh tiếng va chạm ở giây 19,3 |
| AM0041 | ★ | Tiếng thác nhỏ nước chảy ào đều suốt 28,5 s, ồn dày phủ rộng dải tần, gần như không đổi, vào ra mềm (trang nguồn: Small cascade · BigSoundBank) | suoi, thac, nuoc-chay, spa, thu-gian, thien-nhien, thien, nen | 28.50 | 0.00 | trải nền spa, thiền, thư giãn, thiên nhiên; đều suốt tệp, không có điểm nhấn |

## Tiền và bán hàng (`tien-ban-hang`)

| Mã | Gói | Mô tả | Từ khóa | Giây | Điểm nhấn | Dùng khi |
|---|---|---|---|---|---|---|
| AM0042 | ★ | Tiếng chuông treo cửa hàng leng keng: chùm nhịp dồn ở giây 0,05–0,55 rồi vài nhịp lẻ ở 1,5, 1,9, 2,4 và 2,8, ngân cao nhỏ dần (trang nguồn: Shop doorbell chime · BigSoundBank) | chuong-cua, khach-vao, cua-hang, ban-hang, chao-don, khai-truong, shop | 3.00 | 0.20 | khách bước vào cửa hàng, mở đầu video bán hàng, khai trương; đặt giây 0,2 trùng lúc cửa mở trên hình |
| AM0043 | ★ | Tiếng đồng xu rơi nảy trên mặt cứng: chạm mạnh ở giây 0,47, nảy tiếp ở 0,57 và 0,63 rồi lăn nhỏ dần tới khoảng giây 1,0; đầu tệp im gần nửa giây (trang nguồn: Coin drop · OpenGameArt) | dong-xu, tien, thanh-toan, tiet-kiem, ban-hang, khuyen-mai, loi-nhuan | 1.42 | 0.47 | nói về tiền, tiết kiệm, giá rẻ, thanh toán; đặt giây 0,47 trùng lúc hình đổi hoặc cắt bỏ 0,45 s đầu |
| AM0044 | ★ | Tiếng máy tính có in giấy: năm cụm bấm phím lách cách từ giây 0,1 đến 1,8, rồi máy in chạy rè đều ở giây 2,1–2,8 (trang nguồn: Calculator printer 6 · BigSoundBank) | in-hoa-don, may-tinh-tien, thanh-toan, thu-ngan, ban-hang, chot-don, cua-hang | 3.07 | 2.13 | chốt đơn, tính tiền, in hóa đơn; đặt giây 2,13 (máy in bắt đầu chạy) trùng lúc hiện hóa đơn |
| AM0045 | ★ | Một tiếng bíp điện tử ngắn 0,1 s (giây 0,10–0,20), nhiều vạch hài kiểu sóng vuông, rất to; trước đó im 0,1 s (trang nguồn: Beep of a cash register · BigSoundBank) | bip, quet-ma, thu-ngan, thanh-toan, sieu-thi, ban-hang, cua-hang | 0.26 | 0.10 | quét mã sản phẩm, thanh toán tại quầy, xác nhận đơn; đặt giây 0,1 trùng lúc hình đổi |
| AM0046 | ★ | Tiếng chuông quầy "ting" trong, gõ ở giây 0,15, phổ nhiều vạch cao độ song song; phần chính tắt khoảng giây 0,7, đuôi ngân rất nhỏ kéo tới giây 2,4 (trang nguồn: Counter bell 3 · BigSoundBank) | ting, chuong-quay, goi-phuc-vu, ban-hang, khuyen-mai, chu-y, khach-san | 2.50 | 0.17 | gây chú ý, gọi phục vụ, hiện giá hoặc ưu đãi; đặt giây 0,17 trùng lúc hình đổi, có thể cắt sau giây 1,0 |
| AM0047 | ★ | Tiếng chuông quầy "ting" sáng, gõ ngay đầu tệp (giây 0,04), phổ nhiều vạch cao độ song song; phần chính tắt khoảng giây 0,5, đuôi ngân rất nhỏ tới giây 2,4 (trang nguồn: Counter bell · BigSoundBank) | ting, chuong-quay, goi-phuc-vu, ban-hang, khuyen-mai, chu-y, don-moi | 2.50 | 0.04 | báo có đơn mới, gọi phục vụ, hiện giá hoặc ưu đãi; đặt giây 0,04 trùng lúc hình đổi, có thể cắt sau giây 1,0 |

## Cảm xúc (`cam-xuc`)

| Mã | Gói | Mô tả | Từ khóa | Giây | Điểm nhấn | Dùng khi |
|---|---|---|---|---|---|---|
| AM0008 | ★ | Tiếng bật nút chai sâm-panh: một tiếng bốp rất ngắn ở giây 0,03, tắt trong khoảng 0,1 s, phần còn lại gần như im (trang nguồn: Champagne cork · BigSoundBank) | an-mung, bat-nut, champagne, chuc-mung, khai-truong, su-kien, nha-hang | 1.40 | 0.03 | ăn mừng, khai trương, chúc mừng đạt mục tiêu; đặt giây 0,03 trùng lúc hình đổi, cắt bỏ phần im sau giây 0,2 |
| AM0009 | ★ | Một giọng người kéo dài tiếng "ooo" có cao độ rõ (nhiều vạch hài âm), đều từ giây 0,1 đến khoảng 1,5 rồi nhỏ dần, tắt ở giây 1,9 (trang nguồn: Oooooooooo · OpenGameArt) | giong-nguoi, ooo, ngac-nhien, tan-thuong, phan-ung, hai-huoc, cam-xuc | 2.42 | 0.83 | phản ứng ngạc nhiên, thán phục khi lộ con số hay kết quả; tiếng trải từ giây 0,1 đến 1,9, đặt đầu tiếng trùng lúc hình đổi |
| AM0010 | ★ | Tiếng vỗ tay đông người dày và đều, bắt đầu ở giây 0,3, mạnh dần tới khoảng giây 4–7 rồi nhỏ dần cuối tệp (trang nguồn: Applause 150 people · BigSoundBank) | vo-tay, dam-dong, chuc-mung, su-kien, hoi-thao, bni, thanh-cong, vinh-danh | 8.00 | 5.25 | kết thúc bài nói, vinh danh, công bố kết quả; trải nền 8 s, đoạn dày nhất khoảng giây 4–7 |
| AM0011 | ★ | Tiếng vỗ tay nhóm vừa (25–50 người), lốp đốp thưa và đều từ giây 0,2 đến 5,9, mức nhỏ (trang nguồn: Applause about 25-50 people · BigSoundBank) | vo-tay, nhom-nho, lop-hoc, hoi-thao, chuc-mung, dao-tao, su-kien | 6.00 | 3.19 | lớp học, buổi gặp nhỏ, khen ngợi nhẹ; trải nền cả 6 s, không có điểm nhấn rõ |

## Của riêng học viên
Nằm ở `cua-toi/<nhom>/`, mã có thêm chữ `U` phía trước (ví dụ `UAM0001`), dòng có `chu=hoc-vien`. Bản cập nhật không ghi đè.
