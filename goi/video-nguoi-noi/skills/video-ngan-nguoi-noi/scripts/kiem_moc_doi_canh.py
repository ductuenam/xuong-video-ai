"""Cổng kiểm mốc đổi cảnh (28/11/2026). Chỉ cho video giọng AI liền một bản (doan.json "nguon": []).
Đo trên giong/giong-nghi.wav (toc 1.0 nên mốc trùng video; bản tt còn tiếng hiệu ứng đè đúng mốc nên không đo trên tt).
Đạt khi mỗi mốc đổi cảnh (props.json canh[].tu, giây) nằm trong khe lặng −35 dB, cách đầu khe ≥ 0,12 s và khe ≥ 0,25 s.
Thêm (phiếu nghe 28/11 chiều): mỗi mốc đổi DÒNG phụ đề (phu-de.json) cũng phải sau đuôi giọng ≥ 0,12 s
trong khe lặng; dòng cuối giữ tới hết giọng (thiếu ≤ 0,05 s). Giọng liền ở chỗ đổi dòng: chạy noi_khe_dong.py (chèn lặng
ở mọi chỗ đổi dòng) rồi dựng lại; mốc dòng được doi_moc_phu_de.py đặt lại.
Sai: chạy noi_khe_doi_canh.py <dự án> rồi dung.py --tu master --het (doi_moc_phu_de.py tự chạy sau bước phu-de).
  python kiem_moc_doi_canh.py <dự án>     (mã 1 khi chưa đạt)"""
import json, re, subprocess, sys
from pathlib import Path
da = Path(sys.argv[1])
doan = json.loads((da / "doan.json").read_text(encoding="utf-8"))
loai = ((da / "loai.txt").read_text(encoding="utf-8") if (da / "loai.txt").exists() else "").split()
if {"gioi-thieu", "edit"} & set(loai):
    print("• bỏ qua kiểm mốc đổi cảnh: video giới thiệu/edit (chỉ áp cho video kênh)"); sys.exit(0)
if doan.get("nguon") or not doan.get("giong"):
    print("• bỏ qua kiểm mốc đổi cảnh: không phải giọng AI liền một bản"); sys.exit(0)
canh = json.loads((da / "props.json").read_text(encoding="utf-8"))["canh"]
moc = sorted({round(c["tu"], 3) for c in canh if isinstance(c.get("tu"), (int, float)) and c["tu"] > 0})
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(da / "giong" / "giong-nghi.wav"), "-af", "silencedetect=n=-35dB:d=0.05", "-f", "null", "-"], capture_output=True, text=True)
dai_giong = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(da / "giong" / "giong-nghi.wav")], capture_output=True, text=True).stdout)
khe = list(zip([float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)], [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]))
loi = 0
for b in moc:
    k = [k for k in khe if k[0] - 0.02 <= b <= k[1] + 0.02]
    if not k:
        print(f"✘ đổi cảnh {b:.2f}s khi giọng đang kêu"); loi += 1; continue
    k = k[0]; truoc, dai = b - k[0], k[1] - k[0]
    ok = truoc >= 0.12 and dai >= 0.25
    loi += not ok
    print(f"{'✔' if ok else '✘'} đổi cảnh {b:.2f}s: sau đuôi chữ {truoc*1000:.0f} ms, khe {dai*1000:.0f} ms")
pd = json.loads((da / "phu-de.json").read_text(encoding="utf-8")) if (da / "phu-de.json").exists() else []
for i in range(1, len(pd)):
    t = pd[i]["start"]
    k = [k for k in khe if k[0] - 0.02 <= t <= k[1] + 0.02]
    if not k or t - k[0][0] < 0.12:
        print(f"✘ đổi dòng phụ đề {i + 1} ở {t:.2f}s: {'giọng đang kêu' if not k else f'chỉ sau đuôi giọng {(t - k[0][0]) * 1000:.0f} ms'}"); loi += 1
if pd:
    het = khe[-1][0] if khe and khe[-1][1] >= dai_giong - 0.05 else dai_giong
    if pd[-1]["end"] < het - 0.05:
        print(f"✘ dòng cuối tắt ở {pd[-1]['end']:.2f}s, trước khi hết giọng ({het:.2f}s)"); loi += 1
# (phiếu nghe lần 3, 28/11 15:00) cảnh và phụ đề đổi CÙNG khung; phụ đề đúng chữ bản đọc; không đổi dòng giữa câu
FPS = 30
import math
dong_bd = [math.ceil(x["start"] * FPS - 1e-9) for x in pd]  # engine: phụ đề hiện từ khung đầu có t ≥ start; cảnh từ round(tu*FPS)
for c in canh:
    t = c.get("tu")
    if isinstance(t, (int, float)) and t > 0:
        f = round(t * FPS)
        gan = min(dong_bd, key=lambda d: abs(d - f)) if dong_bd else f
        if 0 < abs(gan - f) <= 3:
            print(f"✘ cảnh đổi ở khung {f}, phụ đề đổi ở khung {gan}: lệch {abs(gan - f)} khung (chữ cũ đè hình mới)"); loi += 1
import re as _re, difflib
def _chu(x): return _re.findall(r"[\wÀ-ỹ]+", x.lower())
if (da / "doc-tts.txt").exists():
    a_ = _chu((da / "loi.txt").read_text(encoding="utf-8")); b_ = _chu((da / "doc-tts.txt").read_text(encoding="utf-8"))
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a_, b_).get_opcodes():
        if op != "equal" and not any(_re.search(r"\d", w) for w in a_[i1:i2]):  # số viết bằng số ↔ chữ: bỏ qua
            print(f"⚠ phụ đề khác bản đọc: «{' '.join(a_[i1:i2])}» ↔ «{' '.join(b_[j1:j2])}» — phụ đề phải theo chữ giọng THẬT đọc ra (nghe lại)")
for i, dong in enumerate((da / "loi.txt").read_text(encoding="utf-8").splitlines()[:-1], 1):
    if dong.strip() and dong.strip()[-1] not in ",.?!:;…":
        print(f"⚠ dòng {i} đổi dòng giữa câu (không dấu câu): «{dong.strip()[-30:]}» — gộp dòng hoặc ngắt ở dấu phẩy")
if loi:
    print(f"✘ {loi} mốc đổi cảnh sớm hoặc khe ngắn. Sửa: python noi_khe_doi_canh.py \"{da}\" (cảnh) hoặc noi_khe_dong.py (dòng phụ đề) rồi dung.py --tu master --het"); sys.exit(1)
print("✔ mốc đổi cảnh và đổi dòng phụ đề đều sau đuôi giọng, dòng cuối giữ tới hết giọng")
