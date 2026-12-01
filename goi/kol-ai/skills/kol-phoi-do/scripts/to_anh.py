"""Ghép tờ soi nhiều ảnh phối đồ (6 cột), ghi tên tệp dưới mỗi ảnh.
Dùng: python -X utf8 to_anh.py <thư mục hoặc danh sách ảnh> [--ra to.jpg] [--rong 300]"""
import argparse, sys
from pathlib import Path
from PIL import Image, ImageDraw
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("vao", nargs="+"); ap.add_argument("--ra", default="to-anh.jpg"); ap.add_argument("--rong", type=int, default=300); ap.add_argument("--cot", type=int, default=6)
ap.add_argument("--khong-vach", action="store_true", help="bỏ 2 vạch đỏ 25%%–75%% (vùng video thật sự hiện)")
a = ap.parse_args()
ds = []
for v in a.vao:
    p = Path(v); ds += sorted((x for x in p.iterdir() if x.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")), key=lambda x: x.stem.replace("toan", "0").replace("nua", "1")) if p.is_dir() else [p]
W = a.rong; H = int(W * 16 / 9); cot = min(a.cot, max(1, len(ds))); hang = (len(ds) + cot - 1) // cot
to = Image.new("RGB", (cot * W, hang * (H + 24)), "white"); d = ImageDraw.Draw(to)
for i, p in enumerate(ds):
    im = Image.open(p).convert("RGB"); im.thumbnail((W, H)); x, y = (i % cot) * W, (i // cot) * (H + 24)
    x0 = x + (W - im.width) // 2; to.paste(im, (x0, y)); d.text((x + 4, y + H + 4), p.name[:40], fill="black")
    if not a.khong_vach:  # video chỉ lấy 50% giữa bề ngang: người, túi, khuỷu tay phải nằm giữa 2 vạch
        for f in (0.25, 0.75): xv = x0 + int(im.width * f); d.line([(xv, y), (xv, y + im.height)], fill=(230, 30, 30), width=2)
to.save(a.ra, quality=88); print(f"Tờ {len(ds)} ảnh: {a.ra}")
