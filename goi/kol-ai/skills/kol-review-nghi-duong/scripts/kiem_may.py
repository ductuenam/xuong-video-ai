# -*- coding: utf-8 -*-
"""Kiểm tra môi trường máy cho kol-review-nghi-duong (chỉ đọc, không tự chạy pip install)."""
import importlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

loi = []
print("=== Kiểm máy (kol-review-nghi-duong · Resort & Địa danh v0.4.0) ===")
print(f"✔ Python {sys.version.split()[0]} ({sys.executable})")
for cmd in ("ffmpeg", "ffprobe"):
    p = shutil.which(cmd)
    if p:
        print(f"✔ {cmd}: {p}")
    else:
        loi.append(f"Thiếu {cmd}")

for mod in ("numpy", "PIL", "cv2", "mediapipe", "faster_whisper"):
    try:
        importlib.import_module(mod)
        print(f"✔ thư viện {mod}")
    except Exception as e:
        loi.append(f"Thiếu thư viện {mod}: {e}")

for ten, p in (("YuNet ONNX", chung.MO_HINH_MAT), ("MediaPipe FaceLandmarker", chung.MO_HINH_LM), ("Phông BeVietnamPro", Path(chung.font()))):
    if p.is_file():
        print(f"✔ {ten}: {p.relative_to(chung.GOC) if p.is_relative_to(chung.GOC) else p}")
    else:
        loi.append(f"Thiếu {ten}: {p}")

print(f"• Mã hóa hình: {'card NVIDIA (h264_nvenc)' if chung.co_nvenc() else 'CPU 4 luồng (libx264 veryfast)'}")
if loi:
    print("\n✘ CÒN THIẾU:")
    for d in loi:
        print("  -", d)
    sys.exit(1)
print("✔ Đủ điều kiện chạy kol-review-nghi-duong.")
