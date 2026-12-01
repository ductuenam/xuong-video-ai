import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); import chung as _chung  # noqa: E402
"""Căn pha nhạc: đo phách THẬT của đoạn nhạc sẽ ghép (giải mã như lúc ghép) và trả mốc nhac_tu đã bù.
Vì sao: lấy nhạc từ giây 40,471 (mốc tính trên bài gốc) nhưng sau khi cắt và mã hóa, phách nghe được lệch sớm khoảng 39 ms →
mọi điểm khớp lệch đều. Gọi trước khi dựng: nhac_tu_moi = can_pha(nhac, nhac_tu, phach).
Dùng riêng: python -X utf8 can_pha.py <bài> <nhac_tu> <phach>
"""
import subprocess, sys
import numpy as np


def can_pha(nhac, nhac_tu, phach, dai=12.0):
    sr = 8000
    som = min(0.5, nhac_tu)  # giải mã GIỐNG bước ghép của dung_anh_phoi_do.py: tua sớm 0,5 giây rồi atrim
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{nhac_tu - som:.3f}", "-t", f"{dai + som:.3f}", "-i", nhac,
                                      "-af", f"atrim=start={som:.4f},asetpts=PTS-STARTPTS,lowpass=f=150", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                                     capture_output=True, timeout=120).stdout, np.int16).astype(float)
    hop = 40; n = len(x) // hop; fr = sr / hop
    e = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)); o = np.maximum(np.diff(e, prepend=e[0]), 0)
    o = (o - o.mean()) / (o.std() + 1e-9); L = len(o)
    def diem(ph):
        idx = ((ph + np.arange(0, (L - 2) / fr - phach, phach)) * fr).astype(int); return o[idx].mean()
    ph = max(np.arange(0, phach, 0.001), key=diem)
    if ph > phach / 2: ph -= phach          # lệch âm: phách đến SỚM hơn mốc
    return nhac_tu + ph, ph


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    moi, ph = can_pha(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
    print(f"phách thật lệch {ph * 1000:+.0f} ms so với mốc → dùng nhac_tu {moi:.3f}")
