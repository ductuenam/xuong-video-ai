"""CỔNG ĐỌC SỔ: chưa đọc bảng lỗi mới nhất thì không được sinh lệnh Muse.

  python -X utf8 cong_phieu.py <thư mục video | PHIEU.md> [--json]

Phiếu dự án (<thư mục video>/PHIEU.md) phải có một dòng:
  đã đọc bảng lỗi: references/so-loi.md, references/bai-hoc.md lúc YYYY-MM-DD HH:MM
(giờ máy lúc đọc xong; lấy bằng: python -c "import datetime as d;print(d.datetime.now().strftime('%Y-%m-%d %H:%M'))").
Sổ lỗi (`references/so-loi.md` hoặc `references/bai-hoc.md` của gói) được sửa SAU giờ đó → CHẶN: đọc lại sổ, ghi lại dòng với giờ mới.
Lý do: lỗi đã ghi sổ mà người làm không đọc lại là lỗi lặp nhiều nhất của loại video này.

Mã thoát: 0 = QUA cổng, 1 = CHẶN (in lý do + dòng phải ghi). `viet_lenh.py` tự gọi cổng này trước mọi lệnh.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent           # thư mục gói
SO = [GOC / "references" / "so-loi.md", GOC / "references" / "bai-hoc.md"]
MAU = re.compile(r"đã đọc bảng lỗi\s*:\s*(?P<ds>[^\n]*?)\s+lúc\s+(?P<gio>\d{4}-\d{2}-\d{2}\s+\d{1,2}:\d{2})", re.I)


def dong_mau():
    return f"đã đọc bảng lỗi: references/so-loi.md, references/bai-hoc.md lúc {dt.datetime.now():%Y-%m-%d %H:%M}"


def kiem(duong):
    """Trả dict {ket_qua: 'QUA'|'CHẶN', ly_do: [...], gio_doc, phieu}."""
    p = Path(duong)
    if p.is_dir():
        p = p / "PHIEU.md"
    kq = {"phieu": str(p), "ket_qua": "CHẶN", "ly_do": [], "gio_doc": None}
    if not p.exists():
        kq["ly_do"].append(f"chưa có phiếu dự án {p} (Bước 0 của SKILL.md: tạo PHIEU.md, chép 5 điều sống còn)")
        return kq
    t = p.read_text(encoding="utf-8-sig", errors="replace")
    ms = list(MAU.finditer(t))
    if not ms:
        kq["ly_do"].append("phiếu chưa có dòng \"đã đọc bảng lỗi: references/so-loi.md, references/bai-hoc.md lúc YYYY-MM-DD HH:MM\"")
        return kq
    m = ms[-1]                                          # dòng ghi sau cùng là dòng có hiệu lực
    ds = m.group("ds").lower()
    thieu = [ten for ten in ("so-loi.md", "bai-hoc.md") if ten not in ds]
    if thieu:
        kq["ly_do"].append("dòng đã đọc thiếu sổ: " + ", ".join(thieu))
    try:
        gio = dt.datetime.strptime(re.sub(r"\s+", " ", m.group("gio")), "%Y-%m-%d %H:%M")
    except ValueError:
        kq["ly_do"].append(f"giờ đọc \"{m.group('gio')}\" sai dạng YYYY-MM-DD HH:MM")
        return kq
    kq["gio_doc"] = f"{gio:%Y-%m-%d %H:%M}"
    if gio > dt.datetime.now() + dt.timedelta(minutes=5):
        kq["ly_do"].append(f"giờ đọc {kq['gio_doc']} nằm ở tương lai — ghi đúng giờ máy")
    for s in SO:
        if not s.exists():
            kq["ly_do"].append(f"không thấy sổ {s.relative_to(GOC)} trong gói (cài lại gói)")
            continue
        sua = dt.datetime.fromtimestamp(s.stat().st_mtime)
        if sua > gio + dt.timedelta(seconds=59):
            kq["ly_do"].append(f"{s.relative_to(GOC).as_posix()} sửa lúc {sua:%Y-%m-%d %H:%M}, SAU giờ đọc {kq['gio_doc']} → đọc lại")
    if not kq["ly_do"]:
        kq["ket_qua"] = "QUA"
    return kq


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return 0
    kq = kiem(a[0])
    if "--json" in a:
        print(json.dumps(kq, ensure_ascii=False)); return 0 if kq["ket_qua"] == "QUA" else 1
    if kq["ket_qua"] == "QUA":
        print(f"✔ cổng đọc sổ QUA: {kq['phieu']} đã đọc sổ lúc {kq['gio_doc']}")
        return 0
    print(f"⛔ CHẶN (cổng đọc sổ) — {kq['phieu']}")
    for x in kq["ly_do"]:
        print("  -", x)
    print("Việc phải làm: ĐỌC LẠI references/so-loi.md và references/bai-hoc.md của gói, rồi ghi vào PHIEU.md dòng:\n  " + dong_mau())
    return 1


if __name__ == "__main__":
    for _l in (sys.stdout, sys.stderr):
        try:
            _l.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    sys.exit(main())
