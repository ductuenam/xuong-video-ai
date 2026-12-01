# -*- coding: utf-8 -*-
"""Chuẩn hóa giọng từng đoạn: giong/sNN.mp3 (hoặc .m4a/.wav) → giong/sNN.wav đã cắt lặng đầu/cuối, 48 kHz;
rồi cho máy nghe lại (faster-whisper) ghi giong/nghe-lai.txt để so với loi.txt.
  python -X utf8 chuan_giong.py <thư mục dự án>
Máy KHÔNG đo được vùng miền giọng: nghe tai từng đoạn, đoạn nào lệch giọng thì tạo lại riêng đoạn đó."""
import os
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
G = Path(sys.argv[1]) / "giong"
nguon = sorted(p for p in G.glob("s*.*") if p.suffix.lower() in (".mp3", ".m4a", ".wav") and not p.stem.endswith("-goc"))
for p in nguon:
    if p.suffix.lower() == ".wav" and any((G / (p.stem + e)).exists() for e in (".mp3", ".m4a")):
        continue   # wav này là bản đã chuẩn từ mp3/m4a lần trước
    w = G / f"{p.stem}.wav"
    src = p
    if p.suffix.lower() == ".wav":   # giữ bản gốc, ghi bản đã cắt lên tên chuẩn
        src = G / f"{p.stem}-goc.wav"
        if not src.exists():
            p.rename(src)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,aresample=48000", str(w)], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(w)],
                             capture_output=True, text=True).stdout)
    print(f"{w.name}: {d:.2f} s")
try:
    from faster_whisper import WhisperModel
except ImportError:
    raise SystemExit("⚠ chưa có faster-whisper: bỏ qua bước nghe lại (python -m pip install --user faster-whisper)")
try:
    m = WhisperModel(os.environ.get("GT_WHISPER", "large-v3"), device="cuda", compute_type="float16")
except Exception:
    m = WhisperModel(os.environ.get("GT_WHISPER") or chung.whisper_cpu_model(), device="cpu", compute_type="int8", cpu_threads=4)
L = []
for w in sorted(x for x in G.glob("s*.wav") if not x.stem.endswith("-goc")):
    seg, _ = m.transcribe(str(w), language="vi", beam_size=5)
    L.append(w.stem + ": " + " ".join(s.text.strip() for s in seg))
(G / "nghe-lai.txt").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
print("→ So từng dòng với loi.txt; chữ sai ở tên riêng/tiếng Anh thì NGHE TAI trước khi kết luận.")
