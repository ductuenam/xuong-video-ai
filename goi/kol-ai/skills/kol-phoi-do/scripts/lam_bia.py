"""Ảnh bìa riêng cho video ảnh phối đồ. KHÔNG cắt khung từ video làm bìa.
Bố cục: dải tiêu đề nền tối ở trên (dòng 1 vàng viền đen, dòng 2 trắng; chữ ghép bằng mã nên đúng dấu), bên dưới lưới 2×2
bốn bộ đẹp nhất — chữ KHÔNG đè lên mặt hay giày người mẫu.
Dùng: python -X utf8 lam_bia.py a.png b.png c.png d.png --dong1 "Đi chơi Noel mặc gì?" --dong2 "12 set thu đông" --ra bia.jpg"""
import argparse, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("anh", nargs=4); ap.add_argument("--dong1", required=True); ap.add_argument("--dong2", default="")
ap.add_argument("--ra", default="bia.jpg")
ap.add_argument("--tam-y", type=float, nargs="+", default=[0.85], help="vị trí cắt dọc mỗi ô (0 = sát trên, giữ mặt; 0.85 = phần dưới). Ảnh nửa người: 0.15 để thấy cả mặt và bộ đồ")
ap.add_argument("--an-toan", action="store_true", help="chữ trong vùng an toàn nền tảng (y 250–800, x 90–990): dải tiêu đề y 250–560")
a = ap.parse_args()
W, H = 1080, 1920; DAI = 560 if a.an_toan else 300; w, h = W // 2, (H - DAI) // 2
TY = (a.tam_y * 4)[:4] if len(a.tam_y) == 1 else (a.tam_y + a.tam_y[-1:] * 4)[:4]  # một số cho cả 4 ô, hoặc 4 số cho từng ô
def mo(p, ty):
    im = Image.open(p).convert("RGB"); s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * ty); return im.crop((x, y, x + w, y + h))
nen = Image.new("RGB", (W, H), (38, 26, 22))
for i, p in enumerate(a.anh): nen.paste(mo(p, TY[i]), ((i % 2) * w, DAI + (i // 2) * h))
d = ImageDraw.Draw(nen); d.line([(w, DAI), (w, H)], fill="white", width=6); d.line([(0, DAI + h), (W, DAI + h)], fill="white", width=6)
d.line([(0, DAI), (W, DAI)], fill=(255, 222, 60), width=6)
fp = [str(chung.GOC_SKILL / "assets" / "fonts" / "BeVietnamPro-Bold.ttf"), 
      r"C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
f = next((p for p in fp if Path(p).exists()), None)
def vua(chu, co, toi_da=W - 120):
    if not f: return ImageFont.load_default()
    while co > 36 and ImageFont.truetype(f, co).getlength(chu) > toi_da: co -= 2
    return ImageFont.truetype(f, co)
f1 = vua(a.dong1, 92)
f2 = vua(a.dong2, 58) if a.dong2 else (ImageFont.truetype(f, 58) if f else ImageFont.load_default())
y1 = (290 if a.an_toan else 50) if a.dong2 else (340 if a.an_toan else 100)
d.text((W / 2, y1), a.dong1, font=f1, fill=(255, 222, 60), anchor="ma", stroke_width=5, stroke_fill="black")
if a.dong2: d.text((W / 2, y1 + 92 + 34), a.dong2, font=f2, fill="white", anchor="ma", stroke_width=4, stroke_fill="black")
nen.save(a.ra, quality=92); print(f"Bìa: {a.ra}")
