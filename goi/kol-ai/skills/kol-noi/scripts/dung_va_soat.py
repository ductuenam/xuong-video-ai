import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); import chung as _chung  # noqa: E402
"""Dựng + tự soát một video KOL nói. Mã thoát 1 nếu dựng hỏng, thẻ lấn phụ đề, hoặc thành phẩm sai khổ/độ dài/độ to.
  python -X utf8 dung_va_soat.py <thư mục dự án> [--cpu]
Chạy MỘT việc dựng mỗi lúc (máy 8 GB RAM: đóng bớt tab trình duyệt khi dựng)."""
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = Path(__file__).resolve().parent
ds = [a for a in sys.argv[1:] if not a.startswith("--")]
if not ds:
    sys.exit(__doc__)
G = Path(ds[0]).resolve()
loi = []


def chay(*lenh):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, lenh)], capture_output=True, text=True, encoding="utf-8", errors="replace")


r = chay(D / "dung.py", G, *[a for a in sys.argv[2:] if a in ("--cpu", "--bo-qua-loi")])
out = r.stdout + r.stderr
print(out[-4000:])
if r.returncode:
    sys.exit("✘ Dựng hỏng (xem dòng ✘ ở trên).")
loi += [d.strip() for d in out.splitlines() if "⚠" in d]
r2 = chay(D / "kiem_loi.py", "thanh-pham", G)
print(r2.stdout + r2.stderr)
if r2.returncode:
    loi.append("thành phẩm chưa đạt (khổ/độ dài/độ to)")
r3 = chay(D / "soat_noi.py", G)
print(r3.stdout[-2500:])
canh_bao_noi = r3.returncode != 0
r4 = chay(D / "kiem_loi.py", "mat", G)
print(r4.stdout)
if loi:
    print("✘ CHƯA ĐẠT, sửa rồi dựng lại:\n- " + "\n- ".join(loi))
    sys.exit(1)
print("✔ ĐẠT phần máy. Còn 3 việc bằng mắt/tai trước khi giao:")
print("  1. Mở render/to-so-mat.jpg: mọi ô cùng một người với MAT CHINH.")
if canh_bao_noi:
    print("  2. Có điểm nối ⚠ trong render/noi/SOAT-NOI.md: mở tờ 6 khung của nối đó, giật rõ thì thay đúng clip cảnh đó.")
else:
    print("  2. Lướt render/noi/*.jpg xem các điểm nối.")
print("  3. Nghe và điền render/PHIEU-NGHE.md (vùng miền, chữ đọc sai, cười cuối cảnh).")
