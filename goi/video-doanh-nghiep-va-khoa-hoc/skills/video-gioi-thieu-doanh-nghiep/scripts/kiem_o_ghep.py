# -*- coding: utf-8 -*-
"""Kiểm cảnh ghép 3 cột: mỗi giây, mỗi cột; cột quá tối / quá sáng / gần một màu (khung đen, lóa trắng, nền sticker) = lỗi.
  python -X utf8 kiem_o_ghep.py <thư mục dự án>      (đọc render/khung/*-ba.mp4 sau khi dựng)
Mã thoát 1 khi có lỗi."""
import glob
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
loi = 0
tep = sorted(glob.glob(str(Path(sys.argv[1]) / "render" / "khung" / "*-ba.mp4")))
for f in tep:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                             capture_output=True, text=True).stdout)
    for t in np.arange(0.2, d, 1.0):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=384:216",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        a = np.asarray(Image.open(io.BytesIO(r.stdout)).convert("L"), dtype=float)
        for c in range(3):
            o = a[:, c * 128:(c + 1) * 128]
            m, s = o.mean(), o.std()
            if m < 25 or m > 235 or s < 12:
                print(f"✘ {Path(f).name} giây {t:.1f} cột {c + 1}: sáng {m:.0f}, tương phản {s:.0f}")
                loi += 1
print(f"Ô ghép ({len(tep)} cảnh):", "✔ ĐẠT" if loi == 0 else f"✘ {loi} lỗi → đổi giây bắt đầu (tu) hoặc đổi clip cột đó")
sys.exit(1 if loi else 0)
