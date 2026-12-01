# Bài học nghề — video ảnh phối đồ

Đọc ở Bước 0 mỗi video, cùng `references/bang-kiem.md` và `references/so-loi.md`. Mỗi dòng là một lỗi đã xảy ra thật khi làm loại video này, vì sao nó xảy ra và cách chặn ngay từ khâu đầu. Lỗi mới: `phoi-do-giam-sat` thêm hàng cuối bảng (chỉ thêm, không sửa dòng cũ).

| # | Lỗi | Vì sao | Cách chặn |
|---|---|---|---|
| 1 | Duyệt bằng tờ ảnh thu nhỏ, sót vết lỗi; khách chỉ ra lỗi mà người làm đã cho qua | Tờ 300 px không thấy vết vá, chữ chìm, ngón thừa | Mọi kết luận phải từ ảnh CỠ THẬT; tờ chỉ để nhìn tổng. Người soi độc lập (agent soi) chấm trước khi trình khách |
| 2 | Vá mặt/mắt từng phần → lộ ô vuông lệch màu, mép môi méo, càng sửa càng xấu | Ghép vùng ảnh sau khi phóng to rồi thu nhỏ | KHÔNG vá, không thay mặt. Ảnh lỗi thì tạo lại CẢ ảnh |
| 3 | Ảnh mốc lệch mặt → cả lô lệch theo | Ảnh mốc là khuôn của mọi ảnh sau | Soi mặt ảnh mốc với ảnh KOL đã duyệt TRƯỚC khi tạo ảnh các bộ; đính ảnh mặt KOL ở mọi lượt |
| 4 | Mặt gầy, hóp, trông quê, kém sang (khách chê nặng nhất) | Lệnh mặt ép "slim oval, V-line" + ánh sáng ngoài trời gắt | Khối MẶT ghi "soft round-oval face, gently full cheeks, NOT thin"; đèn beauty mềm phía trước. Mặt gầy = CHẶN |
| 5 | Thêm câu "visible pores, no beauty filter" → mặt thon gầy lại | Câu vân da kéo mặt về dáng gầy | Không dùng câu vân da; giữ "smooth but real skin texture" trong khối MẶT |
| 6 | Mắt buồn, sụp, hơi đỏ, không có đốm sáng → nhìn "giả AI" | Mặt nhỏ trong ảnh, lệnh không nói về mắt; tư thế nhìn xuống | Lệnh có "bright happy eyes with catchlight"; bỏ tư thế nhìn xuống; mắt sụp/đỏ = tạo lại |
| 7 | Má có mảng tối, bóng tóc trên má | Tóc trước vai, đèn lệch một bên | "hair behind the shoulders, both cheeks evenly lit, no hair shadows on the face"; phóng to HAI má mọi ảnh |
| 8 | Ảnh toàn thân mặt nhỏ trông gầy, khó nhận người | Mặt chỉ ~100 điểm ảnh | Mỗi khung = toàn thân + nửa người cùng bộ (`"kieu_cap": "mot-bo"`); ô nửa người mặt rộng ≥ 30% bề ngang |
| 9 | Ô nửa người cắt mất túi, khuỷu tay, vạt áo | Video chỉ lấy 50% giữa bề ngang ảnh; túi xa thân, áo vắt vai | Lệnh: "body, BOTH elbows and the ENTIRE bag inside the central 50 percent of the width", túi nhỏ sát thân, áo mặc vào tay. Không cứu bằng dời khung (dời thì cắt mặt) |
| 10 | Mọi bộ "hai tay cầm túi trước bụng" → dáng lặp, video nhàm | Luật giữ túi trong khung bị áp cho mọi bộ | Ghi tư thế RIÊNG từng bộ (mục E), không để công cụ tự chọn; một tư thế tối đa 2 bộ; vẫn giữ "bag SMALL, inside the central 50%" |
| 11 | Nhiều bộ cùng dáng túi → các bộ "giống nhau ở tay" | Chỉ đổi màu túi, không đổi dáng | Phân bổ cả DÁNG túi (hộp, nắp gập, hình thang, đeo chéo nhỏ, ví cầm tay); một dáng tối đa 2 bộ |
| 12 | Quai túi lơ lửng không nối túi, túi lơ lửng giữa không trung | Lệnh "wrist strap" hoặc tay buông túi | "short rounded handle sewn into the top of the bag, every strap attached, NO wrist loop"; túi luôn có điểm tựa |
| 13 | Chữ chìm/chữ vàng rất mờ trên túi, miếng dập kim loại | Công cụ tạo ảnh tự in chữ lên túi | "COMPLETELY PLAIN: NO letters, NO embossed or debossed text, NO metal plate, NO logo"; phóng to soi mặt túi từng ảnh |
| 14 | Giày ra dáng hãng nổi tiếng (sọc, mũi da chữ T, đế gum); trâm hoa gợi hãng | Lệnh ghi "sneakers", phụ kiện kinh điển của hãng | "plain slip-on loafers, no stripes, no toe overlay, no gum sole"; dùng nơ trơn thay hoa trà |
| 15 | Váy "qua gối" ra trên gối, tất mỏng lộ gối | AI hay rút ngắn váy khi phối bốt cao | "hem exactly N cm below the knee", "120-denier opaque tights"; negative "sheer tights, visible knees" |
| 16 | Món của khách (quần, chân váy) bị áo khoác dài phối thêm che gần hết | Món phối thêm quá dài, đóng kín | Lệnh có dòng VISIBILITY; với quần/váy, áo khoác phối thêm ngắn ngang eo và mở |
| 17 | Màu món chính lệch (đỏ tươi ra đỏ rượu) mà mắt không nhận ra | Công cụ đổi sắc khi đổi ánh sáng; mắt quen dần | So màu bằng `so_mau.py`; ΔE > 10 → đặt cạnh ở cỡ thật, khác sắc thì tạo lại. Hộp đo nằm trọn trên vải |
| 18 | Ảnh khách có mặt người mẫu shop → ảnh ra lấy mặt đó thay mặt KOL | Công cụ ưu tiên mặt rõ nhất trong ảnh đính | Cắt bỏ đầu ảnh sản phẩm bằng `cat_dau.py` trước khi đính; lệnh ghi "IGNORE the person's face in image 3" |
| 19 | Ảnh làm lại một bộ to hơn ~15% so với các bộ khác | Làm lại không giữ khoảng cách máy | Lệnh làm lại ghi "camera distance identical to the other full-body photos"; cỡ người lệch > 10% = CHẶN |
| 20 | Đổi dáng một ô làm túi/món đổi kiểu so với ô còn lại cùng bộ | Ô nửa người tạo riêng, không bám ô toàn thân | Ô nửa người luôn đính ảnh toàn thân vừa ra, ghi "SAME bag held the same way"; tick từng món giữa 2 ô sau mỗi lần làm lại |
| 21 | Chỗ đổi ảnh lệch phách 50–110 ms; đổi cảnh nhìn sớm hơn tiếng trống | Phách lệch sau khi cắt và mã hóa nhạc; đặt điểm KẾT thúc chuyển cảnh vào phách | Máy dựng tự bù pha và đặt GIỮA chuyển cảnh vào phách; luôn đo lại bằng `do_cat.py`; lệch đều một chiều thì chỉnh `bu_pha` |
| 22 | Đổi ảnh rơi vào chỗ nhạc tắt trống, tai nghe "hụt" | Chỉ căn lưới phách, không nghe trống thật | Để `tu_chon_doan` bật (chọn đoạn có trống ở mọi chỗ đổi); nghe lại một lượt trọn bài |
| 23 | Đỉnh âm vượt −1 dBTP dù đã chặn đỉnh | Mã hóa AAC vượt đỉnh, khác nhau theo bài nhạc | Sau khi dựng luôn đo `ebur128=peak=true`; vượt thì đặt `"gioi_han_dinh": 0.60` rồi dựng lại |
| 24 | Bìa: chữ đè mặt/giày, ô nửa người mất mặt, tiêu đề tràn mép | Chữ đặt đè ảnh, cắt ô cố định, cỡ chữ cố định | `lam_bia.py` có dải tiêu đề riêng; dùng `--tam-y` theo từng ảnh; dòng 1 ≤ 18 ký tự; không cắt khung video làm bìa |
| 25 | Màu son "nhìn" khác nhau giữa ảnh, phán sai | Phán bằng mắt trên ảnh thu nhỏ khác ánh sáng | Đo son bằng số (`so_mau.py` vùng môi), ΔE ≤ 5 đạt, 5–8 soi cỡ thật; ảnh há miệng thì soi mắt |
