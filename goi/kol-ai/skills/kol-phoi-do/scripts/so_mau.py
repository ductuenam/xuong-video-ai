"""So màu món chính: ảnh khách gửi ↔ ảnh AI tạo ra (ΔE trên màu trung vị của vùng chọn; độ sáng tính nửa vì hai ảnh khác ánh sáng).
Dùng: python so_mau.py <ảnh khách> <ảnh ra> --hop-khach x0 y0 x1 y1 --hop-ra x0 y0 x1 y1
Hộp tính theo tỉ lệ 0..1 của ảnh (vd 0.3 0.5 0.7 0.8 = giữa-dưới). Chọn vùng CHỈ có vải của món đồ, tránh bóng tối và nền.
Kết quả: ΔE ≤ 5 giống; 5–10 hơi lệch; > 10 LỆCH RÕ → đặt 2 ảnh cạnh nhau ở cỡ thật, đúng là khác sắc (đỏ tươi ra đỏ rượu…) thì tạo lại.
Đây là công cụ hỗ trợ: hộp chọn trúng nền hay bóng tối là số sai — luôn xem lại ảnh cắt nếu số lạ."""
import argparse, sys
import numpy as np
from PIL import Image
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")


def lab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def mau(p, hop):
    im = Image.open(p).convert("RGB"); x0, y0, x1, y1 = hop
    v = np.asarray(im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))).reshape(-1, 3)
    return np.median(v, axis=0)


ap = argparse.ArgumentParser(); ap.add_argument("khach"); ap.add_argument("ra")
ap.add_argument("--hop-khach", type=float, nargs=4, required=True); ap.add_argument("--hop-ra", type=float, nargs=4, required=True)
a = ap.parse_args()
m1, m2 = mau(a.khach, a.hop_khach), mau(a.ra, a.hop_ra)
d = lab(m1) - lab(m2); d[0] *= 0.5  # độ sáng tính nửa: ảnh khách và ảnh AI khác ánh sáng, cái cần bắt là SẮC màu
de = float(np.linalg.norm(d))
ket = "GIỐNG" if de <= 5 else ("HƠI LỆCH" if de <= 10 else "LỆCH RÕ — đặt cạnh soi cỡ thật, khác sắc thì tạo lại")
print(f"màu khách RGB {m1.astype(int).tolist()} | màu ảnh ra RGB {m2.astype(int).tolist()} | ΔE {de:.1f} → {ket}")
sys.exit(0 if de <= 10 else 1)
