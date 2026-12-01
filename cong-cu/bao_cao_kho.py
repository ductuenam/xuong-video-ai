"""Sinh Bảng Quản Trị Toàn Hệ Thống (docs/BANG_QUAN_TRI_KHO.md) cho Founder theo dõi:
- Tổng số gói skill & từng skill
- Thống kê tài nguyên (ảnh, video, nhạc, tiếng) theo Kho Chung Cốt Lõi & từng Gói Ngành
- Dung lượng từng gói .zip đã đóng gói
- Ma trận Khoảng trống (Gap Analysis) & Đề xuất ưu tiên bổ sung đợt tiếp theo

Chạy từ thư mục gốc kho mã:
    python -I -X utf8 cong-cu/bao_cao_kho.py
"""
import datetime
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import CHI_MUC, GOI, PHIEN_BAN, REPO, doc_csv  # noqa: E402


def main():
    pb = json.loads(PHIEN_BAN.read_text(encoding="utf-8"))
    v_ma = pb.get("phien_ban", "?")
    v_tn = pb.get("phien_ban_tai_nguyen", "?")

    # 1. Thống kê gói Skill
    goi_skills = []
    tong_skill = 0
    for gj in sorted((REPO / "goi").glob("*/goi.json")):
        g = json.loads(gj.read_text(encoding="utf-8"))
        sk = g.get("skills", [])
        tong_skill += len(sk)
        goi_skills.append((g["ma"], g.get("ten", ""), sk, g.get("dieu_kien_theo_skill") or {}))

    # 2. Thống kê tài nguyên theo loại và theo gói
    def load_kho(loai):
        p = CHI_MUC / loai / "chi-muc.csv"
        if not p.is_file():
            return []
        return [r for r in doc_csv(p) if r.get("chu") == "kho" and r.get("trang_thai", "dung") == "dung"]

    canh = load_kho("canh")
    anh = load_kho("anh")
    nhac = load_kho("nhac")
    am = load_kho("am")

    by_pack = defaultdict(lambda: {"anh": 0, "canh": 0})
    for r in anh:
        k = r.get("goi", "cot-loi")
        by_pack["cot-loi" if not k.startswith("nganh/") else k]["anh"] += 1
    for r in canh:
        k = r.get("goi", "du")
        by_pack["cot-loi" if not k.startswith("nganh/") else k]["canh"] += 1

    gn = pb.get("goi_nganh") or {}
    gtn = pb.get("goi_tai_nguyen") or {}

    # 3. Sinh Markdown Quản trị
    ngay = datetime.date.today().isoformat()
    lines = [
        "---",
        "status: current",
        f"version: {v_ma}",
        f"updated: {ngay}",
        "owner: Founder Đức Tuệ Nam",
        "---",
        "",
        "# BẢNG QUẢN TRỊ TỔNG HỆ THỐNG — XƯỞNG VIDEO AI",
        "",
        f"> Sinh tự động bởi `python -I -X utf8 cong-cu/bao_cao_kho.py` ngày **{ngay}**.  ",
        f"> **Phiên bản mã:** `{v_ma}` · **Phiên bản tài nguyên:** `{v_tn}` · **Chạy song song:** Claude + Antigravity · **Tương thích:** Bộ Não Đơn Giản + Trạm ZAIOS.",
        "",
        "---",
        "",
        "## 1. Tổng quan toàn hệ thống (1 cái nhìn)",
        "",
        "| Hạng mục | Số lượng hiện có | Ghi chú |",
        "|---|---:|---|",
        f"| **Gói Skill** | **{len(goi_skills)} gói** ({tong_skill} skill) | Tự động cài đủ 1 lần sang cả `.claude/skills/` & `.agents/skills/` |",
        f"| **Ảnh minh họa (`anh`)** | **{len(anh)} ảnh** | WebP q=90 dọc `1080×1920`, đã qua Bộ Quy Tắc QA 8 tiêu chuẩn |",
        f"| **Video minh họa (`canh`)** | **{len(canh)} video** | MP4 dọc `720×1280` · 24fps · tắt tiếng |",
        f"| **Nhạc nền (`nhac`)** | **{len(nhac)} bài** | Có nhãn tâm trạng, nhịp BPM, tự nối vòng & tự hạ dưới giọng |",
        f"| **Tiếng hiệu ứng (`am`)** | **{len(am)} tiếng** | Tự khớp điểm nhấn lúc đổi cảnh / hiện chữ |",
        f"| **Gói mở rộng theo ngành** | **{len(gn)} gói** | Học viên chỉ tải đúng ngành mình cần, tự động đồng bộ bản mới |",
        "",
        "---",
        "",
        "## 2. Danh mục các Gói Skill đang phát hành",
        "",
        "| Mã gói | Tên gói | Số skill | Danh sách skill | Điều kiện thêm |",
        "|---|---|---:|---|---|",
    ]
    for ma, ten, sk, dk in goi_skills:
        dk_s = "Không (dùng ngay)" if not dk else ", ".join(sorted({str(v) for v in dk.values()}))
        lines.append(f"| `{ma}` | {ten} | {len(sk)} | " + ", ".join(f"`{s}`" for s in sk) + f" | {dk_s} |")

    lines += [
        "",
        "---",
        "",
        "## 3. Thống kê Kho Chung Cốt Lõi & 15 Gói Ngành",
        "",
        "### A. Kho Chung Cốt Lõi (Mọi học viên cài mặc định)",
        "| Gói `.zip` | Ảnh | Video | Nhạc | Tiếng | Dung lượng |",
        "|---|---:|---:|---:|---:|---:|",
        f"| `kho-canh-du-{v_tn}.zip` | 0 | {by_pack['cot-loi']['canh']} | 0 | 0 | **{gtn.get('kho-canh-du', {}).get('mb', '?')} MB** |",
        f"| `anh-cot-loi-{v_tn}.zip` | {by_pack['cot-loi']['anh']} | 0 | 0 | 0 | **{gtn.get('anh-cot-loi', {}).get('mb', '?')} MB** |",
        f"| `nhac-am-{v_tn}.zip` | 0 | 0 | {len(nhac)} | {len(am)} | **{gtn.get('nhac-am', {}).get('mb', '?')} MB** |",
        f"| `kho-canh-nhe-{v_tn}.zip` *(máy ít ổ)* | 0 | {sum(1 for r in canh if 'nhe' in r.get('goi', '').split(';'))} | 0 | 0 | **{gtn.get('kho-canh-nhe', {}).get('mb', '?')} MB** |",
        "",
        "### B. Chi tiết từng Gói Mở Rộng Theo Ngành (`goi_nganh`)",
        "| Mã ngành | Tên ngành | Ảnh WebP | Video MP4 | Dung lượng | Mức độ đầy đủ |",
        "|---|---|---:|---:|---:|---|",
    ]

    thieu_video = []
    it_anh = []
    for ma_ng in sorted(gn.keys()):
        g = gn[ma_ng]
        sa, sc = g.get("so_anh", 0), g.get("so_canh", 0)
        mb = g.get("mb", 0)
        if sa >= 20 and sc >= 15:
            muc = "🟢 **Mạnh** (đủ cả ảnh & video)"
        elif ma_ng == "cong-nghe-ai" and sc >= 50:
            muc = "🟢 **Mạnh** (chuyên video AI/tech)"
        elif sa >= 20 and sc < 5:
            muc = "🟡 **Khá** (giàu ảnh, ít video)"
            thieu_video.append((ma_ng, g["ten"], sa, sc))
        else:
            muc = "🟠 **Cần bổ sung thêm**"
            it_anh.append((ma_ng, g["ten"], sa, sc))
        lines.append(f"| `{ma_ng}` | {g['ten']} | {sa} | {sc} | {mb} MB | {muc} |")

    lines += [
        "",
        "---",
        "",
        "## 4. Phân tích Khoảng trống & Đề xuất ưu tiên bổ sung đợt tiếp theo",
        "",
    ]
    if it_anh:
        lines.append("### Ưu tiên 1 — Ngành đang còn ít cả Ảnh lẫn Video:")
        for ma_ng, ten, sa, sc in it_anh:
            lines.append(f"- **`{ma_ng}` ({ten}):** hiện mới có **{sa} ảnh, {sc} video** → nên ưu tiên tạo thêm ~15–20 ảnh + 10 video.")
        lines.append("")
    if thieu_video:
        lines.append("### Ưu tiên 2 — Ngành đã giàu Ảnh WebP (≥ 20 ảnh) nhưng mới chỉ có 1–3 Video:")
        for ma_ng, ten, sa, sc in thieu_video:
            lines.append(f"- **`{ma_ng}` ({ten}):** {sa} ảnh, mới có **{sc} video** → chọn 8–12 ảnh đẹp nhất của ngành này chuyển thành video 6 giây (Image-to-Video).")
        lines.append("")

    lines += [
        "### Ưu tiên 3 — Kho Chung & Âm thanh:",
        f"- **Kho Chung Cốt Lõi** đã có **{by_pack['cot-loi']['anh']} ảnh WebP** và **{by_pack['cot-loi']['canh']} video** — có thể bổ sung thêm ~15–20 video chuyển động cho nhóm *bán hàng online, gia đình, BNI* để tăng độ sống động.",
        "- **Vẽ lại các ảnh đã loại theo Bộ Quy Tắc QA 8 tiêu chuẩn:** xem danh sách chi tiết trong `_kho-nang/bao-cao/v3/danh_sach_anh_video_loai.md`.",
        "",
        "---",
        "",
        "## 5. Cách cập nhật Bảng Quản Trị này",
        "Mỗi khi thêm skill hoặc nhập tài nguyên mới, chạy đúng 1 lệnh:",
        "```powershell",
        "python -I -X utf8 cong-cu/bao_cao_kho.py",
        "```",
    ]

    out = REPO / "docs" / "BANG_QUAN_TRI_KHO.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"✔ Đã cập nhật {out} ({len(goi_skills)} gói skill, {len(anh)} ảnh, {len(canh)} video, {len(nhac)} nhạc, {len(am)} tiếng, {len(gn)} gói ngành)")


if __name__ == "__main__":
    main()
