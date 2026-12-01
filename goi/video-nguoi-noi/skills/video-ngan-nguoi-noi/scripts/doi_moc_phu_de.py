"""28/11/2026: dời mốc đổi dòng phụ đề (và đổi cảnh, vì cảnh lấy mốc từ phu-de.json) về SAU đuôi chữ thật.
Đuôi chữ thật = đầu khe lặng (−35 dB, ≥ 0,2 s) trong giong/giong-nghi.wav gần mốc. Mốc mới = đầu khe + --sau (0,25 s),
không vượt cuối khe − 0,05 s. Chỉ đổi những mốc có khe lặng thật gần đó (chỗ ngắt câu); mốc giữa câu không có khe thì giữ.
  python doi_moc_phu_de.py <dự án> [--sau 0.25]"""
import argparse, json, os, re, shutil, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("da"); ap.add_argument("--sau", type=float, default=0.25); a = ap.parse_args()
f = os.path.join(a.da, "phu-de.json"); shutil.copyfile(f, f + ".truoc-doi-moc")
pd = json.load(open(f, encoding="utf-8"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(a.da, "giong", "giong-nghi.wav"), "-af", "silencedetect=n=-35dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True)
khe = list(zip([float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)], [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]))
for i in range(1, len(pd)):
    b = pd[i]["start"]
    ung = [k for k in khe if k[0] - 0.6 <= b <= k[1] + 0.3]
    if not ung:
        continue
    k = min(ung, key=lambda k: abs(k[0] - b))
    moi = round(min(k[0] + a.sau, k[1] - 0.05), 3)
    if abs(moi - b) > 0.01:
        print(f"dòng {i+1}: {b:.2f} → {moi:.2f} (khe {k[0]:.2f}–{k[1]:.2f})")
        pd[i]["start"] = moi; pd[i - 1]["end"] = moi
json.dump(pd, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("✔ đã dời mốc", f)
