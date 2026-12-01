# AGENTS.md — Kho chuẩn Xưởng Video AI

Dành cho AI phát triển kho này (Claude Code, Antigravity, Codex). Đây **không** phải luật cho máy học viên; luật trên máy học viên nằm trong `xuong-mau/08_XUONG_VIDEO/CHI_MUC_XUONG.md` và mục bộ cài ghi vào `CLAUDE.md` / `AGENTS.md` của bộ não.

1. Đọc `docs/BAN_DO_KHO.md` **trước tiên** (mọi thứ ở đâu, quy trình bổ sung kho, cách làm việc với Founder). Nguồn gốc (SSOT) của 13 skill nằm tại `<TRAM_0>/home/skills/` (quản trị theo `SOP-19`); sau khi sửa ở Trạm số 0, chạy `python -I -X utf8 cong-cu/dong_bo_tram_0.py --ghi` để xuất 1 chiều vào `goi/`. Khi Founder yêu cầu **cập nhật skill, hướng dẫn, tài nguyên hoặc đồng bộ lên GitHub/R2 cho học viên**, làm theo đúng Runbook 1 trang ở **`docs/QUY_TRINH_DONG_BO_VA_PHAT_HANH.md`**, bắt buộc kiểm định tài nguyên theo **`docs/QUY_TAC_KIEM_DINH_TAI_NGUYEN.md`** (8 tiêu chuẩn cứng, nghi ngờ = loại ngay) và xem tổng quan toàn kho tại **`docs/BANG_QUAN_TRI_KHO.md`** (`cong-cu/bao_cao_kho.py`). Mở đầu mọi việc về kho bằng `python -I -X utf8 cong-cu/kiem_kho.py`.
2. Không đưa video, ảnh nặng, nhạc, khóa API, cấu hình thật vào kho (xem `.gitignore`). Video, ảnh chuẩn và gói `.zip` nằm ở `_kho-nang/` (ngoài Git) và Cloudflare R2 (`taivido.zenotera.com`). Khóa tải R2 quản lý qua két mã hóa ngoài kho (`secrets run xuong-video-ai`), tuyệt đối không tạo `.env` chứa khóa.
3. Không ghi đè thứ của học viên: mọi đường dẫn có `cua-toi` hoặc dòng `chu=hoc-vien` là bất khả xâm phạm khi cập nhật.
4. Thử bộ cài chỉ trên bộ não giả trong `%TEMP%\zaios_<phiếu>\`, không chạy trực tiếp trên bộ não thật khi đang viết test.
5. Giữ ghi chú giấy phép MIT trong `third_party/` khi sửa mã kế thừa.
6. Tiến độ và quyết định ghi ở ZAIOS Core (dự án ZENOTERA AI Academy), không tạo tệp checklist trong kho.
