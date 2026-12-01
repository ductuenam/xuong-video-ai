import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); import chung as _chung  # noqa: E402
"""Soát từng ĐIỂM NỐI của video KOL nói (điểm nối rơi giữa động tác đầu/tay thì thấy giật).
  python -X utf8 soat_noi.py <thư mục dự án> [--so <thư mục dự án bản so sánh>]
Đọc render/khuc.json (dung.py ghi) + clip gốc trong canh/. Với mỗi điểm nối:
- nối trong cùng clip (cắt lặng giữa câu): đo LỆCH TƯ THẾ giữa khung ra và khung vào (> 7 = có thể nhảy hình);
- nối đổi cảnh: đo chuyển động ở khung cuối cảnh trước và khung đầu cảnh sau (cao = cắt giữa động tác).
Xuất render/noi/<số>.jpg (6 khung: 3 trước, 3 sau, lấy trên thành phẩm) và render/noi/SOAT-NOI.md.
Mã thoát 1 = có nối bị đánh dấu ⚠: MỞ tờ 6 khung của nối đó ra xem bằng mắt rồi mới quyết (máy chỉ báo, mắt người quyết)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))
LECH_MAX, DONG_MAX, BONG_MA_MAX = 7.0, 6.0, 6.0
_H = {}


def hinh(f):
    if f not in _H:
        dai = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                   capture_output=True, text=True).stdout)
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "scale=72:128,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        x = np.frombuffer(b, np.uint8).reshape(-1, 128, 72).astype(np.float32)
        _H[f] = (x, len(x) / dai)
    return _H[f]


def khung(f, t):
    x, fps = hinh(f)
    return x[min(len(x) - 1, max(0, int(round(t * fps))))]


def dong(f, t):
    x, fps = hinh(f)
    i = min(max(1, int(round(t * fps))), len(x) - 2)
    return float((abs(x[i] - x[i - 1]).mean() + abs(x[i + 1] - x[i]).mean()) / 2)


def bong_ma(f, t1, t2):
    """Độ dời lớn nhất (px, khung 1080) của 5 điểm mặt YuNet giữa khung ra và khung vào của chỗ hòa hình."""
    import cv2
    ps = []
    for t in (t1, t2):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(f), "-frames:v", "1", "-vf", "scale=540:-2",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        img = cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR) if r else None
        if img is None:
            return None
        h, w = img.shape[:2]
        _, fa = __import__("do_mat").tao(w, h).detect(img)
        if fa is None or not len(fa):
            return None
        q = max(fa, key=lambda z: z[2] * z[3])
        ps.append(np.array(q[4:14], np.float32).reshape(5, 2) * (1080 / w))
    return float(np.sqrt(((ps[0] - ps[1]) ** 2).sum(axis=1)).max())


def soat(da):
    da = Path(da)
    K = json.loads((da / "render" / "khuc.json").read_text(encoding="utf-8"))
    ra = da / "render" / "noi"
    ra.mkdir(exist_ok=True)
    tp = da / "render" / "video.mp4"
    kq = []
    for i in range(1, len(K)):
        a, b = K[i - 1], K[i]
        fa, fb = da / "canh" / a["clip"], da / "canh" / b["clip"]
        ta, tb = a["clip_tu"] + a["dai"] - 1 / 24, b["clip_tu"]
        cung = a["clip"] == b["clip"]
        hoa = bool(a.get("hoa_sau"))
        lech = float(abs(khung(fa, ta) - khung(fb, tb)).mean()) if cung else None
        da_, db_ = dong(fa, ta), dong(fb, tb)
        bm = bong_ma(fa, a["clip_tu"] + a["dai"], tb) if hoa else None
        loi = (hoa and (bm is None or bm > BONG_MA_MAX)) or (cung and not hoa and lech > LECH_MAX) or (not cung and max(da_, db_) > DONG_MAX)
        t = b["tp_tu"]
        anh = ra / f"{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t - 0.1):.3f}", "-i", str(tp), "-frames:v", "1",
                        "-vf", "fps=30,scale=180:-1,tile=6x1", "-update", "1", str(anh)], capture_output=True)
        kq.append({"so": i, "giay": round(t, 2), "loai": ("hòa hình" if hoa else "cắt lặng") if cung else "đổi cảnh", "bong_ma": None if bm is None else round(bm, 1), "canh": b["clip"][:3],
                   "lech": None if lech is None else round(lech, 1), "dong_truoc": round(da_, 1), "dong_sau": round(db_, 1), "loi": bool(loi)})
    md = ["# Soát điểm nối", "", f"Ngưỡng: cắt lặng lệch tư thế ≤ {LECH_MAX}; đổi cảnh chuyển động hai bên ≤ {DONG_MAX}. Tờ 6 khung: noi/<số>.jpg", "",
          "| Số | Giây | Loại | Cảnh | Lệch tư thế | Mặt dời khi hòa (px) | Động trước | Động sau | Kết luận |", "|---|---|---|---|---|---|---|---|---|"]
    for r in kq:
        md.append(f"| {r['so']} | {r['giay']} | {r['loai']} | {r['canh']} | {r['lech'] if r['lech'] is not None else '—'} | {r['bong_ma'] if r['bong_ma'] is not None else '—'} | {r['dong_truoc']} | {r['dong_sau']} | {'⚠ GIẬT' if r['loi'] else 'liền'} |")
    (ra / "SOAT-NOI.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return kq


if __name__ == "__main__":
    kq = soat(sys.argv[1])
    for r in kq:
        print(f"  nối {r['so']:2d} {r['giay']:6.2f} s {r['loai']:8s} {r['canh']} lệch {r['lech']} mặt dời {r['bong_ma']} động {r['dong_truoc']}/{r['dong_sau']} {'⚠ GIẬT' if r['loi'] else ''}")
    if "--so" in sys.argv:
        k2 = soat(sys.argv[sys.argv.index("--so") + 1])
        print("So với bản kia (theo cảnh + loại nối):")
        for loai in ("đổi cảnh", "cắt lặng"):
            for r in [x for x in kq if x["loai"] == loai]:
                m = [x for x in k2 if x["loai"] == loai and x["canh"] == r["canh"]]
                d = m[0] if m else None
                diem = (r["lech"] if loai == "cắt lặng" else max(r["dong_truoc"], r["dong_sau"]))
                diem2 = None if not d else (d["lech"] if loai == "cắt lặng" else max(d["dong_truoc"], d["dong_sau"]))
                print(f"  {loai} {r['canh']} {r['giay']} s: bản này {diem} | bản kia {diem2} {'KÉM' if diem2 is not None and diem > diem2 + 0.5 else ''}")
    sys.exit(1 if any(r["loi"] for r in kq) else 0)
