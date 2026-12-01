# -*- coding: utf-8 -*-
"""Kiểm tra môi trường máy cho skill video-gioi-thieu-doanh-nghiep (chỉ đọc, tuyệt đối không tự chạy pip install)."""
import importlib
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

loi = []
print("=== Kiểm máy (video-gioi-thieu-doanh-nghiep) ===")
print(f"✔ Python {sys.version.split()[0]} ({sys.executable})")
if sys.version_info < (3, 10):
    loi.append("Cần Python >= 3.10 (hãy chạy bằng Python trong xuong-video.json)")

for cmd in ("ffmpeg", "ffprobe"):
    p = shutil.which(cmd)
    if p:
        print(f"✔ {cmd}: {p}")
    else:
        loi.append(f"Chưa thấy {cmd} (kiểm lại cấu hình Xưởng Video AI)")

for mod in ['numpy', 'PIL', 'faster_whisper', 'edge_tts']:
    try:
        importlib.import_module(mod)
        print(f"✔ thư viện {mod}")
    except Exception as e:
        loi.append(f"Thiếu thư viện {mod}: {e}")

for rel in ['assets/fonts/BeVietnamPro-ExtraBold.ttf', 'assets/fonts/BeVietnamPro-Bold.ttf']:
    fp = chung.GOC_SKILL / rel
    if fp.is_file():
        print(f"✔ tệp {rel}")
    else:
        loi.append(f"Thiếu tệp {rel} trong skill")

print(f"• Mã hóa hình: {'card NVIDIA (h264_nvenc)' if chung.co_nvenc() else 'CPU 4 luồng (libx264 veryfast)'}")
if chung.XUONG_DIR:
    print(f"• Ngăn xưởng: {chung.XUONG_DIR}")

if loi:
    print("\n✘ CÒN THIẾU:")
    for d in loi:
        print(f"  - {d}")
    sys.exit(1)
print("✔ Máy đủ điều kiện chạy video-gioi-thieu-doanh-nghiep.")
