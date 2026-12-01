# -*- coding: utf-8 -*-
"""Làm tờ khung để soi nhanh: 1 khung mỗi N giây, ghép lưới 6 cột có ghi giây.
  python -X utf8 to_khung.py <video.mp4> [--buoc 5] [--ra to-khung.jpg]"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
v = sys.argv[1]
buoc = float(sys.argv[sys.argv.index("--buoc") + 1]) if "--buoc" in sys.argv else 5.0
ra = Path(sys.argv[sys.argv.index("--ra") + 1]) if "--ra" in sys.argv else Path(v).with_name(Path(v).stem + "-to-khung.jpg")
tm = Path(tempfile.mkdtemp())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"fps=1/{buoc},scale=320:-2", str(tm / "%04d.jpg")], check=True)
anh = sorted(tm.glob("*.jpg"))
cot = 6
w, h = Image.open(anh[0]).size
to = Image.new("RGB", (cot * w, ((len(anh) + cot - 1) // cot) * (h + 22)), "white")
for i, p in enumerate(anh):
    x, y = (i % cot) * w, (i // cot) * (h + 22)
    to.paste(Image.open(p), (x, y + 22))
    ImageDraw.Draw(to).text((x + 4, y + 4), f"{i * buoc:.0f}s", fill="black")
to.save(ra, quality=88)
shutil.rmtree(tm, ignore_errors=True)
print(f"tờ khung {len(anh)} ô → {ra}")
