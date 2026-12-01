# -*- coding: utf-8 -*-
"""Tìm vùng video thật bên trong khung trang trí / sticker / chữ của Reels: điểm ảnh thay đổi nhiều theo thời gian.
  python -X utf8 khung_trong.py <video1> [<video2> …]
In "hop": [x0, y0, x1, y1] cho từng tệp → chép vào cảnh tương ứng trong du-an.json
(thêm "cat_tren": 0.05 nếu mép trên còn chữ)."""
import io
import subprocess
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for v in sys.argv[1:]:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                             capture_output=True, text=True).stdout)
    fr = []
    for i in range(16):
        t = d * (0.05 + 0.9 * i / 15)
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=270:-1",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        fr.append(np.asarray(Image.open(io.BytesIO(r.stdout)).convert("L"), dtype=float))
    a = np.std(np.stack(fr), axis=0)
    h, w = a.shape
    m = a > 18
    rows = np.where(m.mean(1) > 0.25)[0]
    cols = np.where(m.mean(0) > 0.25)[0]
    sw = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width",
                             "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip())
    s = sw / w
    if len(rows) and len(cols):
        print(f'{v}: "hop": [{int(cols.min() * s)}, {int(rows.min() * s)}, {int((cols.max() + 1) * s)}, {int((rows.max() + 1) * s)}]')
    else:
        print(f"{v}: không tìm được vùng động (clip gần như đứng yên) → dùng nguyên khung")
