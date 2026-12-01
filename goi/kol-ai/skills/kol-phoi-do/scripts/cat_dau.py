"""Cắt bỏ phần đầu người mẫu trong ảnh sản phẩm trước khi đính cho Muse (để Muse không lấy mặt người mẫu của shop).
Dùng: python cat_dau.py <ảnh vào> <ảnh ra> [--bo-tren 0.2]
--bo-tren: tỉ lệ chiều cao bỏ đi ở phía trên (mặc định 0,2 = 20%). Xem ảnh ra: còn thấy mặt thì tăng lên; mất cổ áo thì giảm.
Ảnh ghép nhiều người mẫu (lưới 2–3 ảnh) thì cắt riêng một ô rõ món đồ nhất bằng --hop x0 y0 x1 y1 (tỉ lệ 0..1) trước."""
import argparse, sys
from PIL import Image
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("vao"); ap.add_argument("ra")
ap.add_argument("--bo-tren", type=float, default=0.2); ap.add_argument("--hop", type=float, nargs=4)
a = ap.parse_args()
im = Image.open(a.vao).convert("RGB")
if a.hop:
    x0, y0, x1, y1 = a.hop; im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
im = im.crop((0, int(im.height * a.bo_tren), im.width, im.height))
im.save(a.ra, quality=95); print(f"Đã cắt: {a.ra} ({im.width}×{im.height})")
