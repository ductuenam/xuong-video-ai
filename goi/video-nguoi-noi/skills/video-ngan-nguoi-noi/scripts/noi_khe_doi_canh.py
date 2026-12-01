"""28/11/2026: nới khoảng lặng trong file giọng ở MỖI chỗ đổi cảnh để cảnh và phụ đề đổi SAU đuôi chữ cuối.
Cách làm: lấy mốc đổi cảnh (đầu dòng `tu` của mỗi cảnh trong phu-de.json), tìm khe lặng thật gần nhất trong
giong/giong-nghi.wav (−35 dB), chèn thêm lặng ngay GIỮA khe cho khe dài ít nhất --khe giây. Không cắt tiếng nào.
  python noi_khe_doi_canh.py <dự án> [--khe 0.55] [--thu]   (cần phu-de.json, canh.json của lần dựng trước)
Sao lưu: giong/giong-nghi.truoc-khe.wav (chỉ tạo lần đầu)."""
import argparse, json, os, re, shutil, subprocess, sys, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("da")
ap.add_argument("--khe", type=float, default=0.55)
ap.add_argument("--thu", action="store_true", help="chỉ in, không ghi")
a = ap.parse_args()
G = os.path.join(a.da, "giong", "giong-nghi.wav")
BK = os.path.join(a.da, "giong", "giong-nghi.truoc-khe.wav")
if not os.path.exists(BK):
    shutil.copyfile(G, BK)
src = BK  # luôn làm từ bản gốc để chạy lại không cộng dồn
pd = json.load(open(os.path.join(a.da, "phu-de.json"), encoding="utf-8"))
canh = json.load(open(os.path.join(a.da, "canh.json"), encoding="utf-8"))["canh"]
moc = sorted({pd[c["tu"] - 1]["start"] for c in canh if isinstance(c.get("tu"), int) and c["tu"] >= 1})
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "silencedetect=n=-35dB:d=0.05", "-f", "null", "-"], capture_output=True, text=True)
s = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
e = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
khe = list(zip(s, e))
with wave.open(src, "rb") as w:
    p = w.getparams(); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, ch)
chen = []
for b in moc:
    ung = [k for k in khe if k[0] - 0.7 <= b <= k[1] + 0.5]
    if not ung:
        print(f"⚠ mốc {b:.2f}s: không thấy khe lặng gần, bỏ qua"); continue
    k = min(ung, key=lambda k: abs((k[0] + k[1]) / 2 - b))
    dai = k[1] - k[0]
    them = max(0.0, a.khe - dai)
    print(f"mốc {b:6.2f}s  khe {k[0]:.2f}–{k[1]:.2f} ({dai*1000:.0f} ms) → thêm {them*1000:.0f} ms")
    if them > 0:
        chen.append(((k[0] + k[1]) / 2, them))
if a.thu:
    sys.exit(0)
phan, dau = [], 0
for t, them in sorted(chen):
    i = int(t * sr)
    phan.append(x[dau:i]); phan.append(np.zeros((int(them * sr), ch), dtype=np.int16)); dau = i
phan.append(x[dau:])
y = np.concatenate(phan)
with wave.open(G, "wb") as w:
    w.setparams(p); w.writeframes(y.tobytes())
print(f"✔ {G}: chèn {len(chen)} chỗ, dài thêm {sum(t for _, t in chen):.2f}s")
