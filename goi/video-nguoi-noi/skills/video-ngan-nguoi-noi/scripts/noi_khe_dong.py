"""28/11/2026 (phiếu nghe ): nới khe lặng ở MỌI chỗ đổi dòng phụ đề (không chỉ chỗ đổi cảnh).
Đọc mốc dòng từ phu-de.json (khớp với giong/giong-nghi.wav hiện tại). Với mỗi mốc:
  - có khe lặng (−35 dB, ≥ 30 ms) trong ±0,4 s: chèn lặng GIỮA khe cho khe ≥ --khe (mặc định 0,32 s)
  - giọng liền (không có khe): chèn lặng ở điểm năng lượng thấp nhất (cửa sổ 20 ms) trong ±0,25 s quanh mốc (khe giữa hai tiếng)
Không cắt tiếng nào. Sao lưu giong/giong-nghi.truoc-khe-dong.wav (lần đầu).
  python noi_khe_dong.py <dự án> [--khe 0.32]"""
import argparse, json, os, re, shutil, subprocess, wave
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("da"); ap.add_argument("--khe", type=float, default=0.32); a = ap.parse_args()
G = os.path.join(a.da, "giong", "giong-nghi.wav")
BK = os.path.join(a.da, "giong", "giong-nghi.truoc-khe-dong.wav")
if not os.path.exists(BK):
    shutil.copyfile(G, BK)
pd = json.load(open(os.path.join(a.da, "phu-de.json"), encoding="utf-8"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", BK, "-af", "silencedetect=n=-35dB:d=0.03", "-f", "null", "-"], capture_output=True, text=True)
khe = list(zip([float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)], [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]))
with wave.open(BK, "rb") as w:
    p = w.getparams(); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, ch)
mono = x.astype(np.float32).mean(axis=1)
chen = []
for i in range(1, len(pd)):
    b = pd[i]["start"]
    ung = [k for k in khe if k[0] - 0.4 <= b <= k[1] + 0.4]
    if ung:
        k = min(ung, key=lambda k: abs((k[0] + k[1]) / 2 - b))
        them = max(0.0, a.khe - (k[1] - k[0]))
        if them > 0:
            chen.append(((k[0] + k[1]) / 2, them, f"dòng {i+1}: khe {k[0]:.2f}–{k[1]:.2f} ({(k[1]-k[0])*1000:.0f} ms) +{them*1000:.0f} ms"))
    else:
        w = int(0.02 * sr); lo = max(0, int((b - 0.25) * sr)); hi = min(len(mono) - w, int((b + 0.25) * sr))
        nl = [(float(np.sqrt(np.mean(mono[j:j + w] ** 2))), j) for j in range(lo, hi, w // 2)]
        e, j = min(nl)
        t = (j + w / 2) / sr
        chen.append((t, a.khe, f"dòng {i+1}: GIỌNG LIỀN quanh {b:.2f}s, chèn {a.khe*1000:.0f} ms ở {t:.2f}s (RMS {e:.0f})"))
for _, _, ghi in sorted(chen):
    print(ghi)
x = x.astype(np.float32)
f = int(0.01 * sr)  # 10 ms nhỏ dần / to dần quanh chỗ chèn, tránh tiếng tách khi chèn giữa hai tiếng
for t, _, _ in chen:
    i = int(t * sr)
    x[max(0, i - f):i] *= np.linspace(1, 0, i - max(0, i - f))[:, None]
    x[i:i + f] *= np.linspace(0, 1, len(x[i:i + f]))[:, None]
x = x.astype(np.int16)
phan, dau = [], 0
for t, them, _ in sorted(chen):
    i = int(t * sr); phan.append(x[dau:i]); phan.append(np.zeros((int(them * sr), ch), dtype=np.int16)); dau = i
phan.append(x[dau:])
with wave.open(G, "wb") as w:
    w.setparams(p); w.writeframes(np.concatenate(phan).tobytes())
print(f"✔ {G}: chèn {len(chen)} chỗ, dài thêm {sum(c[1] for c in chen):.2f}s")
