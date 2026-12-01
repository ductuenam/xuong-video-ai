# Khuôn lời KOL nói

Đọc trước khi viết `canh.json`. Người soi lời (Claude) đọc to từng câu trong đầu: câu nào nghe như AI hay thuyết minh là LỖI, phải viết lại.

## Luật lời nói tự nhiên
- Viết như NGƯỜI THẬT NÓI: câu đủ chủ ngữ, có từ nối và đại từ: "nó", "cái…này", "anh chị ạ", "mọi người ơi", "rất là".
  - Đạt: "Cái bài tập này nó không khó đâu anh chị ạ, làm hai lần là quen rất là nhanh."
  - Đạt: "Cái kem này nó thấm nhanh lắm mọi người ạ, bôi xong là da mềm hẳn luôn."
  - Hỏng: "Kem thấm nhanh. Da mềm. Đáng mua." (câu cụt, liệt kê như máy)
- CẤM câu cụt kiểu AI: "yên lắm", "đã nhá", "mát rượi", "đẹp lắm", tính từ đứng trơ trọi, liệt kê cụt; cấm câu sáo kiểu "AI nè", "đỉnh của chóp".
- Mỗi cảnh MỘT vế trọn ý, ≤ 24 chữ (≈ 8,5 giây nói); câu không quá 28 chữ, chen dấu phẩy cho Muse ngắt hơi.
- Từ tiếng Anh, tên thương hiệu viết NGUYÊN chữ, KHÔNG phiên âm trong lời hay trong lệnh (Muse đọc luôn phần phiên âm).
- Tránh cụm Muse hay đọc sai: "mát rượi" (→ "mát lạnh"); chữ một âm tiết đứng đầu câu dễ bị nuốt — thêm chữ đệm trước ("Mọi người ghé…").
- Không hứa điều khách không có bằng chứng (chữa khỏi, cam kết 100%, rẻ nhất). Không ghi số điện thoại, Zalo, link trong lời.

## Mạch 10–12 cảnh (khuôn đã đạt)
1. **Mở (cảnh 1–2):** chào + một câu hỏi chạm đúng người xem ("Mọi người có hay bị… không?"). Giọng vào trong 2 giây đầu.
2. **Thân (cảnh 3–9):** một bí quyết chính → liệt kê 3 ý (một cảnh riêng, 3 ô chữ) → xử lý khi làm sai / lỗi hay gặp → một câu bất ngờ nhỏ (vd "video này cũng do nhân vật AI làm đấy").
3. **Kết (cảnh 10–11):** kêu gọi bình luận cụ thể ("bình luận bên dưới mình đang vướng ở đâu") + hẹn video sau.

## Giọng
- Nhanh nhẹn, hoạt bát, rõ chữ, ~5 chữ/giây (≈ 1,15 lần tốc độ nói thường), như video review thật, không đều đều như kể chuyện.
- Chữ quan trọng (tên sản phẩm, tên người, con số) phải rõ, không nuốt.
- Mọi clip CÙNG một vùng miền khách đã chọn (Bắc hoặc Nam). Clip lệch vùng là lỗi, tạo lại đúng clip đó.

## Máy hỗ trợ
`python -X utf8 scripts/kiem_loi.py loi <dự án>` — đếm chữ từng cảnh, tổng thời lượng ước, dò cụm cụt hay gặp, dò phiên âm lẫn trong lời. Máy không thay được tai người.
