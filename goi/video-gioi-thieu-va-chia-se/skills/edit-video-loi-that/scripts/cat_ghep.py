"""Bước 2: ghép các câu người dùng đã duyệt, khớp giờ từng dòng phụ đề.
  python cat_ghep.py "<dự án>"
Đọc chon.json: {"doan": [{"cau": 1}, {"cau": 2, "chu": "chỉ lấy khúc này"}], "sua": {"chữ nghe sai": "chữ đúng"}, "toc": 1.0}
"sua" chỉ sửa chính tả, tên riêng cho đúng lời đã nói. Mặc định giữ tốc độ nói thật (toc = 1.0).
Dùng nguyên cách cắt vào khoảng lặng và chia dòng của edit.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bo-dung-do-hoa" / "scripts"))
from xuong_chung import ghep_va_khop
import edit
from chung import doc, tam_rieng


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    da = Path(sys.argv[1]).resolve()
    if not (da / "cau.json").exists():
        sys.exit("✘ Dự án chưa có lời: chạy tach_loi.py trước.")
    cj, chon = doc(da / "cau.json"), doc(da / "chon.json")
    chon["toc"] = chon.get("toc") or 1.0
    ten_rieng = list(dict.fromkeys(str(v) for v in (chon.get("sua") or {}).values()))
    if ten_rieng:
        (da / "goi-y.txt").write_text(", ".join(ten_rieng), encoding="utf-8")
    with tam_rieng():
        doan, dong, _, _, toc = edit.lap_tu_chon(cj, chon, edit.nang_luong(cj["nguon"]))
        ghep_va_khop(da, {"nguon": [cj["nguon"]], "doan": doan, "toc": toc}, dong)


if __name__ == "__main__":
    main()
