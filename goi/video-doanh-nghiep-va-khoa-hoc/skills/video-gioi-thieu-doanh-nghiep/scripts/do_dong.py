# -*- coding: utf-8 -*-
"""Đo % thời lượng là cảnh ĐỘNG (chống video "trình chiếu ảnh"). Ngưỡng đạt: ≥ 80%.
  python -X utf8 do_dong.py <video.mp4> [--nguong 80]
Chia ô 0,5 giây; ô "động" khi các khung cách nhau 3 khung khác nhau trung bình > 1,2 (so cách 3 để clip 25 hình/s
đổi sang 30 hình/s không làm đo nhầm vì khung lặp). Mã thoát 1 khi dưới ngưỡng."""
import subprocess
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
v = sys.argv[1]
nguong = float(sys.argv[sys.argv.index("--nguong") + 1]) if "--nguong" in sys.argv else 80.0
rr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                     "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip() or "30/1"
tu, _, mau = rr.partition("/")
fps = float(tu) / float(mau or 1)
fw, fh = 96, 54
r = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={fw}:{fh},format=gray", "-f", "rawvideo", "-"], capture_output=True)
a = np.frombuffer(r.stdout, np.uint8)
fr = a[:(a.size // (fw * fh)) * fw * fh].reshape(-1, fh, fw).astype(np.int16)
d3 = np.abs(fr[3:] - fr[:-3]).mean(axis=(1, 2))
o = max(1, int(round(fps / 2)))
win = [d3[i:i + o].mean() for i in range(0, len(d3), o)]
dong = [w > 1.2 for w in win]
pt = 100 * float(np.mean(dong)) if dong else 0.0
print(f"cảnh động {pt:.1f}% ({sum(dong)}/{len(dong)} ô 0,5 giây) — ngưỡng {nguong:.0f}%")
print("ô tĩnh tại giây:", [round(i * 0.5, 1) for i, x in enumerate(dong) if not x][:80])
print("✔ ĐẠT" if pt >= nguong else "✘ CHƯA ĐẠT: thay ảnh tĩnh bằng clip động hoặc thêm đẩy máy")
sys.exit(0 if pt >= nguong else 1)
