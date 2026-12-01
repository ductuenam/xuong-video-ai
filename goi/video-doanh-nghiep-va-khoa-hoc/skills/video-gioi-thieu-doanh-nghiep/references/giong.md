# Giọng đọc

- Một giọng cả bài, truyền cảm, đúng vùng miền khách chọn. Tạo TỪNG đoạn (`giong/s01.mp3`…) để sửa riêng đoạn lỗi.
- **ElevenLabs** (khuyên dùng): mô hình đa ngôn ngữ đời mới có thẻ cảm xúc `[warm]`, `[excited]`, `[cheerful]` đặt đầu câu. Khách tự tạo tài khoản, tự dán khóa vào biến môi trường `ELEVENLABS_API_KEY` (Windows: `setx ELEVENLABS_API_KEY "<khóa>"` rồi mở lại Claude). KHÔNG ghi khóa vào tệp trong dự án. Một video ~3 phút tốn ~4.000–5.000 ký tự.
  Tạo trên trang web cũng được: dán từng dòng lời, tải về đặt đúng tên `sNN.mp3`.
- **Công cụ khác / tự thu**: miễn ra tệp từng đoạn đúng tên. Giọng máy miễn phí kiểu đọc tin tức nghe kém truyền cảm — chỉ dùng làm bản nháp.
- Chọn giọng: thử 2–3 giọng với đoạn s01, nghe tai vùng miền (tên giọng không đáng tin), gửi khách chọn.
- Sau khi có tệp: `chuan_giong.py <dự án>` cắt lặng đầu/cuối → `sNN.wav`, máy nghe lại → `giong/nghe-lai.txt`.
- Đoạn lỗi (đọc sai tên, lệch giọng, vấp) → tạo lại đúng đoạn đó, giữ nguyên các đoạn khác.
