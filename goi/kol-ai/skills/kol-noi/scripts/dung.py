"""Khuôn dựng video KOL AI nói thẳng vào máy (dọc 9:16, 50–60 giây, 10–12 cảnh).

  python -X utf8 dung.py <thư mục dự án>            # nghe, cắt, dựng → <dự án>/render/video.mp4 + soat.jpg
  python -X utf8 dung.py <thư mục dự án> --nghe     # chỉ nghe lại các clip, in lời + chỗ cắt
  thêm --cpu  : ép mã hóa bằng CPU (máy không có card NVIDIA tự dùng CPU)

Dự án cần: canh.json, canh/<ten>-noi.mp4 cho từng cảnh.
Tùy chọn trong thư mục dự án:
  du-an.json   {"ten_kol": "Mai", "nhan": "Mai · nhân vật AI", "nhac": "nhac.mp3", "logo": "logo.png"}
  tu-khoa.json ["từ", "tô vàng", ...]  — từ khóa tô vàng trong phụ đề
  am-thanh/<pop|pop2|ding|whoosh|tada|rec|go>.wav — tiếng hiệu ứng riêng (không có thì máy tự tạo tiếng đơn giản)
  phao.mp4     — lớp pháo giấy nền đen cho thẻ loại "phao" (không có thì bỏ qua)

Luật dựng (đã đạt điểm tối đa ở bản mẫu, không sửa tùy tiện):
- Mỗi cảnh chứa TRỌN một vế lời; giữ 0,18 s trước chữ đầu, 0,40 s sau chữ cuối (cảnh cuối 0,8 s).
- Bỏ khoảng lặng giữa câu ≥ 0,45 s (chừa 0,15 s mỗi bên), khúc sau phóng 1,04 che chỗ nối.
- Thẻ chữ bật đúng chữ đang nói kèm tiếng, xếp chồng dưới cằm, ở tới hết cảnh; phụ đề trắng viền đen, từ khóa vàng; nhãn "nhân vật AI" suốt video.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


# --- chon_ma_hoa: mã hóa hình bằng card NVIDIA nếu có (luật 30/11/2026: CPU trần 70%) ---
_CO_NVENC = None


def chon_ma_hoa(crf=23, loc=False):
    """Tham số mã hóa hình H.264, chỉ kiểm máy 1 lần (lưu ở _CO_NVENC).
    Có card NVIDIA (ffmpeg có h264_nvenc VÀ nvidia-smi chạy được) -> h264_nvenc p5, cq = crf + 1 (18->19, 20->21, 23->24).
    Không có card (hoặc đặt biến MA_HOA_CPU=1) -> libx264 veryfast, giữ crf, 4 luồng.
    loc=True: lệnh có lọc hình mà không chèn được trước -i -> thêm -filter_threads 4 (tùy chọn toàn cục, đặt đâu cũng được)."""
    global _CO_NVENC
    if _CO_NVENC is None:
        import os as _os, shutil as _sh, subprocess as _sp
        try:
            co = ("h264_nvenc" in _sp.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True,
                                          encoding="utf-8", errors="ignore", timeout=60).stdout
                  and _sh.which("nvidia-smi") is not None
                  and _sp.run(["nvidia-smi", "-L"], capture_output=True, timeout=60).returncode == 0)
        except Exception:
            co = False
        _CO_NVENC = bool(co) and not _os.environ.get("MA_HOA_CPU")
    crf = int(float(crf))
    them = ["-filter_threads", "4"] if loc else []
    if _CO_NVENC:
        return ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", str(crf + 1), "-b:v", "0"] + them
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-threads", "4"] + them



sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ND = Path(__file__).resolve().parent
sys.path.insert(0, str(ND))
import chung  # noqa: E402
chon_ma_hoa = chung.chon_ma_hoa
_ds = [a for a in sys.argv[1:] if not a.startswith("--")]
GOC = Path(_ds[0]).resolve() if _ds else Path.cwd()
if not (GOC / "canh.json").exists():
    sys.exit(f"✘ Không thấy canh.json trong {GOC}")
CANH = GOC / "canh"
RA = GOC / "render"
R = RA / "_tam"  # tệp tạm nằm ngay trong thư mục dự án của khách (không ghi ra ổ khác)
R.mkdir(parents=True, exist_ok=True)
(R / "the").mkdir(exist_ok=True)
W, H, FPS = 1080, 1920, 30
CFG = json.loads((GOC / "du-an.json").read_text(encoding="utf-8")) if (GOC / "du-an.json").exists() else {}
TEN_KOL = CFG.get("ten_kol", "")
NHAN = CFG.get("nhan") or (f"{TEN_KOL} · nhân vật AI" if TEN_KOL else "Nhân vật AI")
MO_HINH_MAT = chung.GOC_SKILL / "assets" / "models" / "face_detection_yunet_2023mar.onnx"


FONTS_DIR = chung.GOC_SKILL / "assets" / "fonts"
def _font(uu_tien, *ten):
    if (FONTS_DIR / uu_tien).exists(): return str(FONTS_DIR / uu_tien)
    for t in ten:
        p = Path(r"C:\Windows\Fonts") / t
        if p.exists(): return str(p)
    return str(FONTS_DIR / uu_tien)

FONT = _font("BeVietnamPro-ExtraBold.ttf", "seguibl.ttf", "arialbd.ttf")
FONT2 = _font("BeVietnamPro-Bold.ttf", "segoeuib.ttf", "arialbd.ttf")
FONT_ASS = "Be Vietnam Pro ExtraBold" if "BeVietnamPro" in FONT else ("Segoe UI Black" if "segui" in FONT.lower() else "Arial")
CAM, VANG, XANH, DO, KEM, DAM = (255, 122, 26), (255, 212, 0), (34, 160, 90), (226, 60, 50), (255, 250, 240), (30, 26, 24)
TU_KHOA = json.loads((GOC / "tu-khoa.json").read_text(encoding="utf-8")) if (GOC / "tu-khoa.json").exists() else []

KB = json.loads((GOC / "canh.json").read_text(encoding="utf-8"))  # [{ten, loi, the:[...]}]


def chay(c, **k):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
    if r.returncode:
        sys.exit("✘ " + " ".join(map(str, c))[:300] + "\n" + r.stderr[-1500:])
    return r


def ma_hoa(chat):
    """Tham số mã hóa hình qua chon_ma_hoa(): card NVIDIA (h264_nvenc) nếu có, không thì CPU 4 luồng (libx264 veryfast)."""
    if "--cpu" in sys.argv:
        import os
        os.environ["MA_HOA_CPU"] = "1"
    m = chon_ma_hoa(16 if chat == "trung-gian" else 19)
    if not getattr(ma_hoa, "_da_bao", False):
        ma_hoa._da_bao = True
        print(f"  mã hóa bằng {'card NVIDIA' if m[1] == 'h264_nvenc' else 'CPU 4 luồng'}")
    return m


def khong_dau(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9 ]", "", "".join(ch for ch in s if unicodedata.category(ch) != "Mn"))


# ---------- tiếng hiệu ứng: dùng tệp của khách nếu có, không thì tự tạo (sóng sin, không dính bản quyền)
_SFX_TAO = {
    "pop": "0.6*sin(2*PI*(500+900*t)*t)*exp(-28*t)",
    "pop2": "0.6*sin(2*PI*(700+1200*t)*t)*exp(-24*t)",
    "ding": "0.5*sin(2*PI*1320*t)*exp(-7*t)+0.2*sin(2*PI*2640*t)*exp(-9*t)",
    "whoosh": "0.35*(random(0)*2-1)*sin(PI*t/0.35)",
    "tada": "0.4*sin(2*PI*660*t)*exp(-5*t)+0.35*sin(2*PI*880*t)*exp(-5*t)*gte(t,0.12)+0.3*sin(2*PI*1320*t)*exp(-4*t)*gte(t,0.24)",
    "rec": "0.4*sin(2*PI*1000*t)*lt(t,0.12)",
    "go": "0.5*(random(0)*2-1)*exp(-120*t)",
}
_SFX_DAI = {"pop": 0.25, "pop2": 0.25, "ding": 0.7, "whoosh": 0.35, "tada": 0.9, "rec": 0.15, "go": 0.06}


def sfx(ten):
    rieng = GOC / "am-thanh" / f"{ten}.wav"
    if rieng.exists():
        return rieng
    p = R / f"sfx-{ten}.wav"
    if not p.exists():
        chay(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"aevalsrc='{_SFX_TAO[ten]}':s=48000:d={_SFX_DAI[ten]}", "-ac", "2", p])
    return p


# ---------- 1. nghe + chọn điểm cắt trọn câu
def nghe_canh(c):
    import difflib
    import numpy as np
    import nghe_loi
    f = CANH / f"{c['ten']}-noi.mp4"
    if not f.exists():
        sys.exit(f"✘ Thiếu clip {f.name} trong thư mục canh/")
    goi_y = ", ".join(x for x in [TEN_KOL] + TU_KHOA[:6] if x) or None
    seg = nghe_loi.nghe(str(f), goi_y=goi_y, vad=False)
    tu = [w for s in seg for w in s["words"]]
    dai = float(chay(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout)
    lang = [(float(a), float(b)) for a, b in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)",
            chay(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"]).stderr)]
    nghe_duoc = " ".join(w["word"].strip() for w in tu)
    can, co = khong_dau(c["loi"]).split(), khong_dau(nghe_duoc).split()
    sm = difflib.SequenceMatcher(None, can, co, autojunk=False)
    khop = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(can))
    cuoi_ok = bool(co) and bool(can) and can[-1] in co[-3:]
    het = tu[-1]["end"] if tu else dai
    # cắt 0,45 s sau chữ cuối; chỉ lùi tới khoảng lặng nếu nó bắt đầu ngay gần chữ cuối (tiếng phòng nền làm máy tưởng còn nói)
    sau = [a for a, b in lang if het - 0.1 <= a <= het + 0.6]
    ket = min(dai - 0.05, max(het + 0.45, (sau[0] + 0.25) if sau else 0))
    dau = max(float(c.get("tu_giay", 0)), (tu[0]["start"] - 0.2) if tu else 0.0)  # tu_giay: bỏ chữ thừa đầu clip
    if c is KB[-1] or c.get("ten") == KB[-1]["ten"]:  # cảnh cuối: giữ đuôi dài hơn để nhạc khép lại
        ket = min(dai - 0.05, ket + 0.6)
    if c.get("toi_giay"):  # bỏ phần nói lặp/thừa ở cuối clip
        ket = min(ket, float(c["toi_giay"]))
        tu = [w for w in tu if w["start"] < ket - 0.1]
    # Phụ đề dùng ĐÚNG CHỮ KỊCH BẢN (máy nghe hay sai từ tiếng Anh), chỉ mượn giờ của chữ máy nghe khớp nhất
    loi_tok = c["loi"].split()
    gio = [None] * len(loi_tok)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            if blk.b + k < len(tu):
                w = tu[blk.b + k]
                gio[blk.a + k] = (w["start"], w["end"])
    biet = [i for i, g in enumerate(gio) if g]
    for i in range(len(gio)):
        if gio[i] is None and biet:
            tr = max([j for j in biet if j < i], default=None)
            sa = min([j for j in biet if j > i], default=None)
            if tr is not None and sa is not None:
                t0, t1 = gio[tr][1], gio[sa][0]
                n_ = sa - tr
                gio[i] = (t0 + (t1 - t0) * (i - tr) / n_, t0 + (t1 - t0) * (i - tr + 1) / n_)
            else:
                gio[i] = gio[tr] if tr is not None else gio[sa]
    # Khoảng im THẬT theo độ to (−30 dB, ≥ 0,35 s) bên trong đoạn dùng; chữ bắt đầu trong chỗ im thì dời ra sau chỗ im
    im = [(max(a, dau) - dau, min(b, ket) - dau) for a, b in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)",
          chay(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=noise=-30dB:d=0.35", "-f", "null", "-"]).stderr)
          for a, b in [(float(a), float(b))] if b > dau + 0.05 and a < ket - 0.05]
    # bo: [[a, b], ...] giờ trong clip gốc cần CẮT BỎ (nói thừa giữa câu) — xử lý như một khoảng im
    for a, b in c.get("bo", []):
        im.append((float(a) - 0.12 - dau, float(b) + 0.10 - dau))
    gop = []
    for a, b in sorted(im):
        if gop and a <= gop[-1][1]:
            gop[-1] = (gop[-1][0], max(gop[-1][1], b))
        else:
            gop.append((a, b))
    im = gop
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    xa = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    rms = 20 * np.log10(np.sqrt(np.convolve(xa ** 2, np.ones(320) / 320, mode="same")[::320]) + 1e-9)

    def bat_dau_tieng(t):
        k = int(t / 0.02)
        for j in range(max(0, k), min(len(rms), k + 50)):
            if rms[j] > -32:
                return j * 0.02
        return t
    ra = []
    for t, g in zip(loi_tok, gio):
        if not g:
            continue
        a_, b_ = g[0] - dau, g[1] - dau
        for x0, x1 in im:
            if x0 - 0.05 <= a_ < x1:
                a_ = x1
        a_ = max(a_, bat_dau_tieng(a_ + dau) - dau - 0.04)
        ra.append({"w": t, "a": round(a_, 2), "b": round(max(b_, a_ + 0.08), 2)})
    return {"ten": c["ten"], "file": str(f), "dau": round(dau, 2), "ket": round(ket, 2), "khop": round(khop, 2), "cuoi_ok": cuoi_ok,
            "nghe": nghe_duoc, "tu": ra, "im": [(round(a, 2), round(b, 2)) for a, b in im]}


def day_mat(cc, tu=None):
    """Đáy mặt LỚN NHẤT của cảnh trong khung ra 1080x1920 (dò mặt YuNet mỗi 0,4 s, tính cả phóng 1,04) — để thẻ chữ không chạm cằm."""
    import cv2
    import numpy as np
    day = 0
    t = cc["dau"] if tu is None else max(cc["dau"], tu)
    while t < cc["ket"]:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", cc["file"], "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                           capture_output=True).stdout
        img = cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR) if r else None
        if img is not None:
            h, w = img.shape[:2]
            d = __import__("do_mat").tao(w, h)
            d.setInputSize((w, h))
            _, f = d.detect(img)
            if f is not None and len(f):
                x, y, fw, fh = max(f, key=lambda q: q[2] * q[3])[:4]
                k = max(W / w, H / h)
                oy = (h * k - H) / 2
                day = max(day, ((y + fh) * k - oy - H / 2) * 1.04 + H / 2)
        t += 0.4
    return day


# ---------- 2. thẻ (sticker) vẽ bằng PIL
def ve_the(chu, nen=KEM, mau=DAM, co=58, vien=None, dong2=None, co2=40, ten=None):
    co, co2 = int(co * 1.3), int(co2 * 1.3)
    f, f2 = ImageFont.truetype(FONT, co), ImageFont.truetype(FONT2, co2)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w1 = d0.textbbox((0, 0), chu, font=f)
    w2 = d0.textbbox((0, 0), dong2, font=f2) if dong2 else (0, 0, 0, 0)
    w = max(w1[2] - w1[0], w2[2] - w2[0]) + 70
    h = (w1[3] - w1[1]) + (w2[3] - w2[1] + 18 if dong2 else 0) + 56
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 18, w + 14, h + 18), 30, fill=(0, 0, 0, 70))
    d.rounded_rectangle((8, 8, w + 8, h + 8), 30, fill=nen + (255,), outline=(vien + (255,)) if vien else None, width=6 if vien else 0)
    d.text(((w + 16) / 2, 8 + 28 - w1[1]), chu, font=f, fill=mau, anchor="ma")
    if dong2:
        d.text(((w + 16) / 2, 8 + 28 + (w1[3] - w1[1]) + 18 - w2[1]), dong2, font=f2, fill=mau, anchor="ma")
    p = R / "the" / f"{ten}.png"
    im.save(p)
    return p


def ve_rec(ten):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (x0, y0, dx, dy) in [(70, 260, 1, 1), (W - 70, 260, -1, 1), (70, H - 420, 1, -1), (W - 70, H - 420, -1, -1)]:
        d.line((x0, y0, x0 + 110 * dx, y0), fill=(255, 255, 255, 235), width=10)
        d.line((x0, y0, x0, y0 + 110 * dy), fill=(255, 255, 255, 235), width=10)
    p = R / "the" / f"{ten}.png"
    im.save(p)
    d2 = Image.new("RGBA", (260, 90), (0, 0, 0, 0))
    dd = ImageDraw.Draw(d2)
    dd.ellipse((10, 22, 56, 68), fill=DO + (255,))
    dd.text((70, 45), "REC", font=ImageFont.truetype(FONT, 56), fill=(255, 255, 255, 255), anchor="lm")
    p2 = R / "the" / f"{ten}-cham.png"
    d2.save(p2)
    return p, p2


def ve_nhan():
    f = ImageFont.truetype(FONT2, 34)
    b = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), NHAN, font=f)
    im = Image.new("RGBA", (b[2] - b[0] + 60, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 69), 35, fill=(20, 18, 16, 170))
    d.ellipse((20, 26, 38, 44), fill=CAM + (255,))
    d.text((48, 35), NHAN, font=f, fill=(255, 255, 255, 255), anchor="lm")
    p = R / "the" / "nhan.png"
    im.save(p)
    return p


# ---------- 3. phụ đề ASS: cụm ≤ 20 ký tự không gãy từ ghép, từ khóa tô vàng
def ass(ds, tong):
    from nghe_loi import chia_dong

    def gio(s):
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    dong = []
    for c in ds:
        tok = [w["w"] for w in c["tu"]]
        if not tok:
            continue
        nghi = [0.0] + [max(0, c["tu"][i]["a"] - c["tu"][i - 1]["b"]) for i in range(1, len(tok))]
        k = 0
        cfg = next((x for x in KB if x["ten"] == c["ten"]), {})
        an_toi = tim(c, cfg["an_phu_de_toi"]) if cfg.get("an_phu_de_toi") else None  # ẩn phụ đề khi khối liệt kê chiếm vùng phụ đề
        for x in chia_dong(tok, nghi, 20):
            a = c["o"] + c["tu"][k]["a"]
            k2 = k + len(x)
            b = c["o"] + (c["tu"][k2]["a"] if k2 < len(c["tu"]) else (c["ket"] - c["dau"]) - 0.03)  # dòng cuối cảnh giữ tới sát điểm cắt
            k = k2
            chu = re.sub(r"[.,;:]+$", "", " ".join(x))
            for kw in TU_KHOA:
                chu = re.sub(("" if kw.isupper() else "(?i)") + rf"\b({re.escape(kw)})\b", r"{\\c&H00D4FF&}\1{\\c&HFFFFFF&}", chu)
            if an_toi is not None and a < an_toi - 0.05:
                continue
            dong.append(f"Dialogue: 0,{gio(a)},{gio(min(b, tong))},S,,0,0,0,,{chu}")
    dau = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: S,{FONT_ASS},74,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,80,80,430,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    (R / "phu-de.ass").write_text(dau + "\n".join(dong), encoding="utf-8")


def tim(c, cum, sau=0.0):
    """Giây (trong video) lúc bắt đầu nói cụm chữ `cum` trong cảnh c; không thấy thì lấy đầu cảnh + sau."""
    m = khong_dau(cum).split()
    tu = [khong_dau(w["w"]) for w in c["tu"]]
    for i in range(len(tu) - len(m) + 1):
        if tu[i:i + len(m)] == m:
            return c["o"] + c["tu"][i]["a"]
    for i in range(len(tu)):
        if m and tu[i] == m[0]:
            return c["o"] + c["tu"][i]["a"]
    return c["o"] + sau


def main():
    key = hashlib.md5(json.dumps(KB, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]
    nghe = R / f"nghe-{key}.json"  # canh.json đổi thì nghe lại
    if "--nghe" in sys.argv or not nghe.exists():
        ds = [nghe_canh(c) for c in KB]
        nghe.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")
    ds = json.loads(nghe.read_text(encoding="utf-8"))
    loi = []
    for c in ds:
        print(f"{c['ten']}: cắt {c['dau']}–{c['ket']} · khớp lời {c['khop']:.0%} · chữ cuối {'đủ' if c['cuoi_ok'] else 'THIẾU'} · {c['nghe']}")
        if c["khop"] < 0.8 or not c["cuoi_ok"]:
            loi.append(c["ten"])
    if loi:
        print("✘ Clip nói thiếu/sai lời, phải tạo lại trước khi dựng:", ", ".join(loi))
        if "--bo-qua-loi" not in sys.argv:
            sys.exit(1)
    if "--nghe" in sys.argv:
        return
    # 3a. ghép hình + giọng: bỏ khoảng im giữa câu, khúc sau phóng 1,04 cho chỗ nối trông như vlog cắt thật
    khuc_all = []
    o = 0.0
    for c in ds:
        dai0 = c["ket"] - c["dau"]
        im = c.get("im", [])
        bo_dau = (im[0][1] - 0.18) if im and im[0][0] <= 0.05 and im[0][1] - 0.18 > 0 else 0.0  # giữ 0,18 s trước chữ đầu
        duoi = 0.8 if c is ds[-1] else 0.40  # đuôi ≥ 0,40 s sau chữ cuối: không cụt chữ
        bo_cuoi = (dai0 - (im[-1][0] + duoi)) if im and im[-1][1] >= dai0 - 0.05 and dai0 - (im[-1][0] + duoi) > 0 else 0.0
        if bo_dau or bo_cuoi:
            c["dau"] += bo_dau
            c["ket"] -= bo_cuoi
            for w in c["tu"]:
                w["a"], w["b"] = round(max(0, w["a"] - bo_dau), 3), round(max(0, w["b"] - bo_dau), 3)
            c["im"] = [(a - bo_dau, b - bo_dau) for a, b in im if a - bo_dau > 0.05 and b - bo_dau < c["ket"] - c["dau"] - 0.05]
        c["o"] = o
        cat = [(x0 + 0.15, x1 - 0.15) for x0, x1 in c.get("im", []) if x1 - x0 >= 0.45 and x0 > 0.05 and x1 < c["ket"] - c["dau"] - 0.05]
        khuc, bd = [], 0.0
        for x0, x1 in cat:
            khuc.append((bd, x0))
            bd = x1
        khuc.append((bd, c["ket"] - c["dau"]))

        def doi(t, cat=cat):
            return t - sum(min(max(0, t - x0), x1 - x0) for x0, x1 in cat)
        for w in c["tu"]:
            w["a"], w["b"] = round(doi(w["a"]), 3), round(doi(w["b"]), 3)
        # mỗi khúc làm tròn ĐÚNG số khung hình, hình và tiếng cắt cùng độ dài → phụ đề không trôi dần
        kq = [round((k1 - k0) * FPS) / FPS for k0, k1 in khuc]
        zoom = False
        for (k0, k1), dq in zip(khuc, kq):
            khuc_all.append((c["file"], c["dau"] + k0, dq, zoom))
            zoom = not zoom
        dai_moi = sum(kq)
        c["ket"] = c["dau"] + dai_moi
        o += dai_moi
    tong = o
    (R / "moc-canh.json").write_text(json.dumps([{"ten": c["ten"], "tu": round(c["o"], 3), "den": round(c["o"] + c["ket"] - c["dau"], 3)} for c in ds],
                                                ensure_ascii=False, indent=1), encoding="utf-8")
    t_, ds_khuc = 0.0, []
    for f_, a0, d0, phong in khuc_all:
        ds_khuc.append({"clip": Path(f_).name, "clip_tu": round(a0, 3), "dai": round(d0, 3), "tp_tu": round(t_, 3), "phong": phong, "hoa_sau": False})
        t_ += d0
    (R / "khuc.json").write_text(json.dumps(ds_khuc, ensure_ascii=False, indent=1), encoding="utf-8")
    vao, loc = [], []
    for i, (f_, a0, d0, phong) in enumerate(khuc_all):
        vao += ["-ss", round(a0, 3), "-t", round(d0 + 0.4, 3), "-i", f_]
        zz = f",scale={int(W * 1.04)}:{int(H * 1.04)},crop={W}:{H}:{int(W * 0.02)}:{int(H * 0.015)}" if phong else ""
        nk = int(round(d0 * FPS))
        loc.append(f"[{i}:v]setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}{zz},fps={FPS},setsar=1,tpad=stop_mode=clone:stop=2,trim=end_frame={nk},setpts=PTS-STARTPTS[v{i}];"
                   f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,apad=whole_dur={nk / FPS:.5f},atrim=0:{nk / FPS:.5f},afade=t=in:d=0.02,afade=t=out:st={max(0, nk / FPS - 0.03):.3f}:d=0.03[a{i}]")
    n = len(khuc_all)
    print(f"  {n} khúc, bỏ khoảng im còn {tong:.1f} giây")
    loc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]")
    loc.append("".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]")
    chay(["ffmpeg", "-y", "-v", "error", "-threads", "4", "-filter_threads", "4", *vao, "-filter_complex", ";".join(loc), "-map", "[v]", "-map", "[a]", *ma_hoa("trung-gian"),
          "-c:a", "pcm_s16le", R / "ghep.mov"])
    # 3b. lớp phủ: thẻ, nhãn AI, REC, quẹt màu, pháo giấy + tiếng
    ass(ds, tong)
    by = {c["ten"]: c for c in ds}
    lop, tieng = [], []
    phao = GOC / "phao.mp4"
    for c in KB:
        cc = by[c["ten"]]
        y_duoi = 0
        LIM = 1650 if c.get("an_phu_de_toi") else 1390  # đỉnh phụ đề 1 dòng ≈ 1400; cảnh ẩn phụ đề lúc khối hiện thì rộng hơn
        for k, t in enumerate(c.get("the", [])):
            t0 = tim(cc, t.get("luc", ""), t.get("sau", 0.3))
            t1 = cc["o"] + (cc["ket"] - cc["dau"]) - 0.05 if t.get("den_het", True) else t0 + t.get("dai", 2.0)
            if t.get("den_luc"):
                t1 = tim(cc, t["den_luc"]) - 0.05
            loai = t.get("loai", "the")
            if loai == "the":
                p = ve_the(t["chu"], nen=tuple(t.get("nen", KEM)), mau=tuple(t.get("mau", DAM)), co=t.get("co", 58),
                           dong2=t.get("dong2"), vien=tuple(t["vien"]) if t.get("vien") else None, ten=f"{c['ten']}-{k}")
                hp = Image.open(p).height
                dm = day_mat(cc, cc["dau"] + (t0 - cc["o"]))
                buoc = t.get("buoc_them", 16)
                yy = max(t.get("y", 1050), int(dm + 40), y_duoi + buoc if y_duoi else 0)  # dưới cằm + 40; cách thẻ trên ≥ 16 px
                if yy + hp > LIM:
                    print(f"  ⚠ {c['ten']} thẻ '{t['chu']}' đáy {yy + hp} lấn vùng phụ đề (>{LIM}) — thu cỡ chữ (co) hoặc buoc_them")
                y_duoi = yy + hp
                print(f"  {c['ten']} thẻ '{t['chu']}': đáy mặt {dm:.0f} → y {yy}, cao {hp}")
                lop.append((p, t0, t1, yy, t.get("x")))
            elif loai == "rec":
                p, p2 = ve_rec(f"{c['ten']}-rec")
                lop.append((p, cc["o"], t1, 0, 0))
                lop.append((p2, cc["o"], t1, 290, 120, "nhay"))
            elif loai == "quet":
                lop.append(("quet", max(0, cc["o"] - 0.18), cc["o"] + 0.22, 0, 0))
            elif loai == "phao":
                if phao.exists():
                    lop.append(("phao", t0, t1 + 0.6, 0, 0))
                else:
                    print(f"  (bỏ pháo giấy cảnh {c['ten']}: không có phao.mp4 trong dự án)")
            if t.get("tieng"):
                tieng.append((sfx(t["tieng"]), t0))
    nhan = ve_nhan()
    vao = ["-i", R / "ghep.mov", "-loop", "1", "-t", round(tong, 2), "-i", nhan]
    loc = ["[0:v][1:v]overlay=50:150[b0]"]
    so = 2
    logo = GOC / CFG["logo"] if CFG.get("logo") else None
    if logo and logo.exists():
        vao += ["-loop", "1", "-t", round(tong, 2), "-i", logo]
        loc = ["[0:v][1:v]overlay=50:150[bn]", "[2:v]format=rgba,scale=-1:64,colorchannelmixer=aa=0.92[lg]", "[bn][lg]overlay=W-w-40:H-220[b0]"]
        so = 3
    cu = "b0"
    for j, l in enumerate(lop):
        p, t0, t1, y, x = l[:5]
        moi = f"b{j + 1}"
        if p == "quet":
            loc.append(f"color=c=0xFF7A1A:s={W}x{H}:d=0.5[q{j}];[{cu}][q{j}]overlay=x='-W+(t-{t0:.2f})/0.4*2*W':y=0:enable='between(t,{t0:.2f},{t1:.2f})'[{moi}]")
        elif p == "phao":
            vao += ["-stream_loop", "-1", "-t", round(tong, 2), "-i", phao]
            loc.append(f"[{so}:v]scale={W}:{H},setpts=PTS+{t0:.2f}/TB,colorkey=0x000000:0.25:0.15,colorchannelmixer=aa=0.55,crop=iw:ih*0.42:0:0[p{j}];[{cu}][p{j}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[{moi}]")
            so += 1
        else:
            vao += ["-loop", "1", "-t", round(tong, 2), "-i", p]
            hien = f"min(1,max(0.01,(t-{t0:.2f})/0.12))*(1+0.12*sin(min(1,max(0,(t-{t0:.2f})/0.25))*3.1416))"
            loc.append(f"[{so}:v]format=rgba,scale=w='iw*{hien}':h='ih*{hien}':eval=frame[s{j}]")
            xx = "(W-w)/2" if x is None else str(x)
            en = f"between(t,{t0:.2f},{t1:.2f})" + ("*lt(mod(t,1),0.6)" if len(l) > 5 else "")
            loc.append(f"[{cu}][s{j}]overlay=x='{xx}':y='{y}+({Image.open(p).height}-h)/2':enable='{en}':eval=frame[{moi}]")
            so += 1
        cu = moi
    loc.append(f"[{cu}]subtitles=phu-de.ass[vout]")  # chạy với cwd = thư mục tạm: tránh lỗi đường dẫn có dấu/khoảng trắng
    # âm: giọng −14 LUFS, nhạc thấp hơn ~20 dB và tự hạ khi có lời, tiếng hiệu ứng
    nhac = GOC / CFG.get("nhac", "nhac.mp3")
    co_nhac = nhac.exists()
    if not co_nhac:
        print("  (không có nhạc: dựng chỉ giọng + tiếng hiệu ứng; khi đăng có thể chọn nhạc trong ứng dụng)")
    vao_am = (["-stream_loop", "-1", "-i", nhac] if co_nhac else []) + sum((["-i", s] for s, _ in tieng), [])
    a0 = so
    k0 = a0 + (1 if co_nhac else 0)
    am = ["[0:a]loudnorm=I=-14:TP=-2:LRA=9,asplit=2[g][gk]"]
    if co_nhac:
        am += [f"[{a0}:a]atrim=0:{tong:.2f},volume=-23dB,afade=t=in:d=0.5,afade=t=out:st={max(0, tong - 1.5):.2f}:d=1.5[n0]",
               "[n0][gk]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=350[n]"]
    else:
        am += ["[gk]anullsink"]
    for k, (s, t) in enumerate(tieng):
        am.append(f"[{k0 + k}:a]volume=-16dB,adelay={int(max(0, t - 0.03) * 1000)}:all=1[t{k}]")
    vao_mix = "[g]" + ("[n]" if co_nhac else "") + "".join(f"[t{k}]" for k in range(len(tieng)))
    so_mix = 1 + (1 if co_nhac else 0) + len(tieng)
    am.append(vao_mix + f"amix=inputs={so_mix}:normalize=0:duration=first,alimiter=limit=0.75:level=0,aresample=48000[aout]")
    chay(["ffmpeg", "-y", "-v", "error", "-threads", "4", "-filter_threads", "4", *vao, *vao_am, "-filter_complex", ";".join(loc + am), "-map", "[vout]", "-map", "[aout]",
          "-t", round(tong, 2), *ma_hoa("cuoi"), "-pix_fmt", "yuv420p", "-r", FPS,
          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", R / "video.mp4"], cwd=R)
    do = chay(["ffmpeg", "-hide_banner", "-i", R / "video.mp4", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"]).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", do)
    print(f"✔ render/video.mp4 dài {tong:.1f} s, {lufs[-1] if lufs else '?'} LUFS")
    m = [round((k + 0.5) * tong / 8 * FPS) for k in range(8)]
    chon = "+".join("eq(n\\," + str(x) + ")" for x in m)
    chay(["ffmpeg", "-y", "-v", "error", "-i", R / "video.mp4", "-vf", f"select={chon},scale=270:-1,tile=8x1",
          "-frames:v", "1", "-fps_mode", "vfr", R / "soat.jpg"])
    RA.mkdir(exist_ok=True)
    for t in ("video.mp4", "soat.jpg", "moc-canh.json", "khuc.json"):
        shutil.copy2(R / t, RA / t)
    print(f"✔ đã chép thành phẩm về {RA}")


if __name__ == "__main__":
    main()
