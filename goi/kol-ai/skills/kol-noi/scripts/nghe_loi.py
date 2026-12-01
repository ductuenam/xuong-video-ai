"""Nghe lời tiếng Việt bằng faster-whisper + ngắt dòng phụ đề không gãy từ ghép.
Có card NVIDIA thì chạy card (mô hình large-v3); không có thì chạy CPU (mô hình medium, int8, 2 luồng — máy 8 GB RAM chạy được, chậm hơn).
Đổi mô hình: đặt biến môi trường KOL_WHISPER=small|medium|large-v3.

  python -X utf8 nghe_loi.py <tệp video/âm thanh> [--giay 20]     # nghe thử, in từng câu kèm giây
"""
import os
import re
import site
import subprocess
import sys
from pathlib import Path

import numpy as np

ND = Path(__file__).resolve().parent
sys.path.insert(0, str(ND))
import chung  # noqa: E402
_MODEL = None


def _nap_dll_cuda():
    """Windows: cho ctranslate2 thấy cuBLAS/cuDNN cài qua pip (nếu có)."""
    if not hasattr(os, "add_dll_directory"):
        return
    try:
        goc = site.getsitepackages() + [site.getusersitepackages()]
    except Exception:
        goc = []
    for sp in goc:
        for sub in ("cublas", "cudnn"):
            d = Path(sp) / "nvidia" / sub / "bin"
            if d.is_dir():
                os.add_dll_directory(str(d))
                os.environ["PATH"] = str(d) + os.pathsep + os.environ["PATH"]


def doc_am_thanh(file, ss=None, t=None):
    """FFmpeg ra mono 16 kHz float32."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", str(ss)]
    if t is not None:
        cmd += ["-t", str(t)]
    cmd += ["-i", str(file), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def model():
    global _MODEL
    if _MODEL is None:
        _nap_dll_cuda()
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
        from faster_whisper import WhisperModel
        ten = os.environ.get("KOL_WHISPER")
        try:
            _MODEL = WhisperModel(ten or "large-v3", device="cuda", compute_type="float16")
        except Exception:
            print("  (không có card NVIDIA dùng được: nghe bằng CPU, chậm hơn)", file=sys.stderr)
            _MODEL = WhisperModel(ten or chung.whisper_cpu_model(), device="cpu", compute_type="int8", cpu_threads=4)
    return _MODEL


def nghe(file, goi_y=None, ss=None, t=None, vad=True):
    """Danh sách câu có từng từ; giây tính theo tệp gốc."""
    off = float(ss or 0)
    segs, _ = model().transcribe(doc_am_thanh(file, ss, t), language="vi", word_timestamps=True, vad_filter=vad,
                                 initial_prompt=goi_y, beam_size=5)
    return [{"start": round(s.start + off, 2), "end": round(s.end + off, 2), "text": s.text.strip(),
             "words": [{"start": round(w.start + off, 2), "end": round(w.end + off, 2), "word": w.word, "prob": round(w.probability, 3)}
                       for w in (s.words or [])]}
            for s in segs]


# ---------- ngắt dòng phụ đề
NOI = {"rồi", "và", "thì", "mà", "để", "của", "cho", "với", "nhưng", "là", "sẽ", "đã", "không", "các", "những", "một", "khi",
       "nếu", "vì", "nên", "trong", "tại", "từ", "đến", "về", "ở", "hay", "hoặc", "rằng", "được", "có"}
TU_GHEP = {d.strip() for d in (ND / "tu_ghep.txt").read_text(encoding="utf-8").splitlines()
           if d.strip() and not d.startswith("#")} if (ND / "tu_ghep.txt").exists() else set()
# Chữ đi kèm chữ SAU: không để đứng cuối dòng ("sẽ | có", "khi | mà")
KHONG_CUOI = {"sẽ", "đã", "đang", "sắp", "khi", "của", "những", "các", "một", "cái", "chỉ", "rất", "được", "bị", "nó",
              "để", "cho", "với", "và", "về", "từ", "ở", "trong", "có", "không", "hay", "hoặc", "vì", "còn", "lên", "xuống", "vào", "ra"}
# Chữ mở đầu một cụm động từ: ngắt TRƯỚC chữ này là đẹp
MO_CUM = {"kiểm", "so", "soạn", "theo", "chăm", "đắp", "rửa", "làm", "đi", "uống", "nghĩ", "tạo", "dùng", "chọn", "lên", "nhắn",
          "bấm", "mua", "xem", "chia", "hỗ", "thực", "xây", "sử", "giúp", "gửi", "đăng", "học"}


def chia_dong(chu_ds, nghi=None, toi_da=28):
    """Ngắt dòng phụ đề: mỗi vế (tới dấu câu) chọn cách ngắt tốt nhất cả vế — thưởng ngắt ở chỗ người nói ngừng,
    phạt ngắt giữa từ ghép (tu_ghep.txt) và để chữ đi kèm cuối dòng; dòng dài quá toi_da bị loại."""
    nghi = list(nghi) if nghi else [0.0] * len(chu_ds)
    ve, hien = [], []
    for k, t in enumerate(chu_ds):
        hien.append(k)
        if re.search(r"[.,!?;:]$", t):
            ve.append(hien)
            hien = []
    if hien:
        ve.append(hien)
    sach = lambda t: t.lower().strip(",.?!;:")

    def gia_ngat(j):
        a, b, ng = sach(chu_ds[j - 1]), sach(chu_ds[j]), nghi[j]
        g = -min(ng, 0.6) * 8
        if f"{a} {b}" in TU_GHEP:
            g += 6
        a0 = sach(chu_ds[j - 2]) if j >= 2 else ""
        if a in KHONG_CUOI and f"{a0} {a}" not in TU_GHEP:
            g += 6
        if b in NOI or b == "còn":
            g -= 1.5
        if b in MO_CUM:
            g -= 2
        if a0 in MO_CUM and f"{a0} {a}" in TU_GHEP:
            g += 3
        if a in MO_CUM and f"{a} {b}" not in TU_GHEP:
            g += 3
        return g

    def gia_dong(xs):
        n_ = len(" ".join(chu_ds[j] for j in xs))
        if n_ > toi_da and len(xs) > 1:
            return 100 + n_
        return 1.0 + (6.0 if n_ < 8 else 2.0 if n_ < 10 else 0) + (0.8 if len(xs) == 1 else 0)

    dong = []
    for v in ve:
        if len(" ".join(chu_ds[j] for j in v)) <= toi_da:
            dong.append([chu_ds[j] for j in v])
            continue
        tot = [0.0] + [float("inf")] * len(v)
        truoc = [0] * (len(v) + 1)
        for e in range(1, len(v) + 1):
            for s in range(e):
                g = tot[s] + gia_dong(v[s:e]) + (gia_ngat(v[s]) if s > 0 else 0)
                if g < tot[e]:
                    tot[e], truoc[e] = g, s
        cat, e = [], len(v)
        while e > 0:
            cat.append(v[truoc[e]:e])
            e = truoc[e]
        dong += [[chu_ds[j] for j in x] for x in reversed(cat)]
    gon = []
    for x in dong:  # mẩu < 8 ký tự: gộp vào dòng trước nếu dòng trước chưa hết vế
        if gon and (len(" ".join(gon[-1])) < 8 or len(" ".join(x)) < 8) and len(" ".join(gon[-1] + x)) <= toi_da \
                and not re.search(r"[.,!?;:]$", gon[-1][-1]):
            gon[-1] = gon[-1] + x
        else:
            gon.append(x)
    ra = []
    for k, x in enumerate(gon):
        if len(" ".join(x)) < 8 and k + 1 < len(gon) and re.search(r"[.,!?;:]$", (gon[k - 1][-1] if k else ".")) \
                and len(" ".join(x + gon[k + 1])) <= toi_da:
            gon[k + 1] = x + gon[k + 1]
            continue
        ra.append(x)
    return ra


if __name__ == "__main__":
    import argparse
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Nghe lời tiếng Việt trong tệp âm thanh/video, in từng câu kèm giây.")
    ap.add_argument("file")
    ap.add_argument("--giay", type=float, default=None, help="chỉ nghe chừng này giây đầu")
    a = ap.parse_args()
    for c in nghe(a.file, t=a.giay):
        print(f"[{c['start']:.1f}-{c['end']:.1f}] {c['text']}")
