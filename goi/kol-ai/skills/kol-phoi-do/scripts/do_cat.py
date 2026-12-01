"""Đo ĐỘC LẬP chỗ đổi ảnh có rơi đúng phách không.
Tự đo lưới phách từ tiếng trong video (dải trầm < 150 Hz), tự dò chỗ đổi ảnh từ hình (độ chênh khung lớn đột ngột),
rồi tính lệch (ms) của mỗi chỗ đổi so với phách gần nhất. Mốc lấy là GIỮA cụm khung thay đổi (máy dựng đặt giữa chuyển cảnh
đúng phách; với cắt cứng thì cụm chỉ 1 khung).
Dùng: python -X utf8 do_cat.py video.mp4 [--phach 0.6315] [--json ra.json]
ĐẠT khi mọi chỗ đổi lệch ≤ 1 khung (33 ms ở 30 hình/giây) và trung vị ≤ 20 ms.
"""
import argparse, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402
import numpy as np
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--phach", type=float); ap.add_argument("--json")
a = ap.parse_args()
sr = 8000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vn", "-af", "lowpass=f=150", "-ac", "1", "-ar", str(sr),
                                  "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(float)
hop = 40; n = len(x) // hop; fr = sr / hop
e = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)); o = np.maximum(np.diff(e, prepend=e[0]), 0); o = (o - o.mean()) / (o.std() + 1e-9)
L = len(o)


def diem(P, ph):
    idx = ((ph + np.arange(0, (L - 2) / fr - P, P)) * fr).astype(int); return o[idx].mean()


ds = [a.phach] if a.phach else np.arange(60 / 140, 60 / 70, 0.0005)
_, P, pha = max(((diem(P, ph), P, ph) for P in ds for ph in np.arange(0, P, 0.0025)))
r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate,width,height",
                    "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip().split(",")
w, h = int(r[0]), int(r[1]); _tu, _, _mau = r[2].partition("/"); fps = float(_tu) / float(_mau or 1)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-an", "-vf", "scale=108:192", "-pix_fmt", "gray", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
k = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(float)
d = np.abs(np.diff(k, axis=0)).mean((1, 2))
nguong = max(8.0, np.median(d) * 6)
cum = []; i = 0
while i < len(d):
    if d[i] > nguong:
        j = i
        while j + 1 < len(d) and d[j + 1] > nguong * 0.5: j += 1
        cum.append(((i + j) / 2 + 1) / fps); i = j + 1  # GIỮA cụm khung thay đổi = lúc chuyển cảnh đi qua phách
    else:
        i += 1
cum = [t for t in cum if t < len(k) / fps - 0.7]  # bỏ đoạn mờ cuối video
lech = [((t - pha) - round((t - pha) / P) * P) * 1000 for t in cum]
L_ = np.abs(lech) if lech else np.array([999.0])
dat = len(cum) > 0 and L_.max() <= 1000 / fps + 1 and np.median(L_) <= 20
kq = {"phach_s": round(P, 4), "nhip_phut": round(60 / P, 1), "pha_s": round(pha, 3), "cho_doi": [round(t, 3) for t in cum],
      "lech_ms": [round(v, 1) for v in lech], "trung_vi_ms": round(float(np.median(L_)), 1), "lon_nhat_ms": round(float(L_.max()), 1),
      "ket_luan": "ĐẠT" if dat else "CHƯA ĐẠT"}
print(f"{a.video}: phách {P:.4f} s ({60 / P:.1f} nhịp/phút), {len(cum)} chỗ đổi ảnh, lệch trung vị {kq['trung_vi_ms']} ms, "
      f"lớn nhất {kq['lon_nhat_ms']} ms → {kq['ket_luan']}")
if a.json: json.dump(kq, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
