"""Dò mặt YuNet (MIT, assets/models/LICENSE-yunet.txt). Nạp qua bộ nhớ an toàn đường dẫn tiếng Việt."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402

_BYTES = None


def tao(w, h, nguong=0.6):
    import cv2
    global _BYTES
    if _BYTES is None:
        _BYTES = np.fromfile(str(chung.GOC_SKILL / "assets" / "models" / "face_detection_yunet_2023mar.onnx"), np.uint8)
    d = cv2.FaceDetectorYN.create("onnx", _BYTES, np.array([], np.uint8), (int(w), int(h)), nguong)
    d.setInputSize((int(w), int(h)))
    return d
