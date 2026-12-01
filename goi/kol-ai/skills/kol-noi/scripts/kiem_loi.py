"""Máy tự kiểm cho video KOL nói. Mã thoát 1 = có lỗi CHẶN, phải sửa trước khi đi tiếp.

  python -X utf8 kiem_loi.py loi <dự án>                 # trước khi gửi Muse: độ dài lời, câu cụt kiểu AI, phiên âm lẫn trong lời
  python -X utf8 kiem_loi.py lenh <tệp lệnh.txt> [--giong bac|nam]   # lệnh Muse: không phiên âm, không dặn cười cuối, đủ câu giọng
  python -X utf8 kiem_loi.py clip <dự án> [--thu-muc clip-ve]        # Whisper nghe từng clip, so lời từng chữ, nhận cảnh, đo tốc độ
  python -X utf8 kiem_loi.py mat <dự án>                 # tờ so mặt: ảnh mặt KOL chính + mặt giữa mỗi cảnh (soi bằng mắt)
  python -X utf8 kiem_loi.py thanh-pham <dự án>          # thành phẩm: khổ, độ dài, độ to; tạo PHIEU-NGHE.md cho bước nghe tai

Vùng miền giọng (Bắc/Nam) và chữ đọc sai: máy KHÔNG đo được chắc chắn → bước NGHE TAI bắt buộc theo PHIEU-NGHE.md.
"""
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ND = Path(__file__).resolve().parent
sys.path.insert(0, str(ND))
import chung  # noqa: E402
sys.path.insert(0, str(ND))

# Câu cụt / sáo kiểu AI hay gặp (người soi lời vẫn phải đọc to từng câu: máy không thay được tai)
CUM_CUT = ["yên lắm", "đã nhá", "mát rượi", "đẹp lắm.", "xịn lắm.", "ổn áp", "AI nè", "đỉnh của chóp", "siêu xịn", "hết nước chấm"]
PHIEN_AM = re.compile(r"(đọc là|đọc thành|phát âm|phiên âm|\(đọc|cách đọc)", re.I)
CUOI_CUOI = re.compile(r"(giữ nụ cười|kết thúc bằng nụ cười|cười (ở|vào) cuối|cuối (video|cảnh) (thì )?cười|mỉm cười nhìn máy)", re.I)
TOC_THAP, TOC_CAO = 4.0, 5.6  # chữ/giây chấp nhận (mục tiêu ~5)


def khong_dau(s):
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9 ]", " ", "".join(ch for ch in s if unicodedata.category(ch) != "Mn"))


SO = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def doc_so(n):
    n = int(n)
    if n < 10:
        return SO[n]
    if n < 100:
        c, d = divmod(n, 10)
        dau = "mười" if c == 1 else SO[c] + " mươi"
        if d == 0:
            return dau
        if d == 1 and c > 1:
            return dau + " mốt"
        if d == 5:
            return dau + " lăm"
        if d == 4 and c > 1:
            return dau + " tư"
        return dau + " " + SO[d]
    if n < 1000:
        t, r = divmod(n, 100)
        return SO[t] + " trăm" + ("" if r == 0 else (" linh " + SO[r] if r < 10 else " " + doc_so(r)))
    if n < 1_000_000:
        k, r = divmod(n, 1000)
        return doc_so(k) + " nghìn" + ("" if r == 0 else " " + (("không trăm " + doc_so(r)) if r < 100 else doc_so(r)))
    return str(n)


def chuan(s):
    s = s.replace("%", " phần trăm")
    s = re.sub(r"(\d)\.(\d{3})", r"\1\2", s)
    s = re.sub(r"\d+", lambda m: " " + doc_so(m.group()) + " ", s)
    t = khong_dau(s).split()
    return ["nha" if x in ("nhe", "nha") else x for x in t]


def doc_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


# ---------- lời
def kiem_loi(da):
    kb = doc_json(Path(da) / "canh.json")
    chan, bao = [], []
    tong = 0
    for c in kb:
        n = len(c["loi"].split())
        tong += n
        if n > 28:
            chan.append(f"{c['ten']}: {n} chữ (> 28) — chia thành 2 cảnh")
        elif n > 24:
            bao.append(f"{c['ten']}: {n} chữ (> 24) — dễ nói quá 8,5 giây")
        if PHIEN_AM.search(c["loi"]):
            chan.append(f"{c['ten']}: lời có hướng dẫn phát âm — Muse sẽ đọc luôn phần đó")
        for cum in CUM_CUT:
            if cum.lower() in c["loi"].lower():
                bao.append(f"{c['ten']}: có cụm nghe như AI «{cum}» — viết lại như người thật nói")
        if len(c["loi"].split()) <= 4:
            bao.append(f"{c['ten']}: câu quá ngắn, dễ nghe cụt")
    giay = tong / 4.6
    if not 10 <= len(kb) <= 12:
        bao.append(f"số cảnh {len(kb)} (khuôn 10–12)")
    if giay > 58:
        chan.append(f"tổng {tong} chữ ≈ {giay:.0f} giây (> 58) — bớt lời")
    print(f"Lời: {len(kb)} cảnh, {tong} chữ ≈ {giay:.0f} giây nói")
    return chan, bao


# ---------- lệnh Muse
def kiem_lenh(tep, giong=None):
    s = Path(tep).read_text(encoding="utf-8")
    chan, bao = [], []
    if PHIEN_AM.search(s):
        chan.append("lệnh có hướng dẫn phát âm (đọc là/phát âm/phiên âm) — bỏ đi, từ tiếng Anh để nguyên")
    if CUOI_CUOI.search(s):
        chan.append("lệnh dặn cười cuối cảnh — đổi thành: sau chữ cuối KHÔNG cười, môi khép, nhìn máy")
    if not re.search(r"không cười", s, re.I):
        bao.append("thiếu câu 'sau chữ cuối KHÔNG cười'")
    if not re.search(r"nhanh nhẹn|5 chữ", s, re.I):
        bao.append("thiếu câu giọng nhanh nhẹn ~5 chữ/giây")
    if not re.search(r"CHỈ dùng ĐÚNG 1 ảnh|chỉ dùng đúng 1 ảnh", s, re.I):
        bao.append("thiếu câu 'mỗi video CHỈ dùng ĐÚNG 1 ảnh' (gửi 2 ảnh làm mặt bị trộn)")
    if giong == "bac" and not re.search(r"Hà Nội|miền Bắc", s, re.I):
        bao.append("giọng đã chọn Bắc nhưng lệnh không ghi giọng Hà Nội/miền Bắc")
    if giong == "nam" and not re.search(r"Sài Gòn|miền Nam|TP\.? ?HCM", s, re.I):
        bao.append("giọng đã chọn Nam nhưng lệnh không ghi giọng Sài Gòn/miền Nam")
    if '"' not in s and "“" not in s:
        bao.append("không thấy lời trong ngoặc kép (Lời: \"…\")")
    return chan, bao


# ---------- clip
def kiem_clip(da, thu_muc=None):
    import nghe_loi
    da = Path(da)
    kb = doc_json(da / "canh.json")
    cfg = doc_json(da / "du-an.json") if (da / "du-an.json").exists() else {}
    tm = Path(thu_muc) if thu_muc else da / "canh"
    if not tm.is_absolute():
        tm = da / tm
    tep = sorted(tm.glob("*.mp4"))
    if not tep:
        return [f"không có clip .mp4 trong {tm}"], []
    chan, bao, dong = [], [], []
    goi_y = cfg.get("ten_kol") or None
    for f in tep:
        seg = nghe_loi.nghe(str(f), goi_y=goi_y, vad=False)
        tu = [w for s in seg for w in s["words"]]
        nghe = " ".join(w["word"].strip() for w in tu)
        co = chuan(nghe)
        tot = max(kb, key=lambda c: difflib.SequenceMatcher(None, chuan(c["loi"]), co, autojunk=False).ratio())
        can = chuan(tot["loi"])
        sm = difflib.SequenceMatcher(None, can, co, autojunk=False)
        khop = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(can))
        thua = sum(j2 - j1 for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ("insert", "replace") and (j2 - j1) > (i2 - i1))
        lap = [co[i] for i in range(1, len(co)) if co[i] == co[i - 1] and not any(can[k] == can[k - 1] == co[i] for k in range(1, len(can)))]
        cuoi = bool(co) and can[-1] in co[-3:]
        xong = tu[-1]["end"] if tu else 0
        noi = (tu[-1]["end"] - tu[0]["start"]) if len(tu) > 1 else 0
        toc = len(can) / noi if noi > 0 else 0
        ngung = sum(1 for i in range(1, len(tu)) if tu[i]["start"] - tu[i - 1]["end"] > 0.6)
        ket = []
        if khop < 0.9:
            ket.append(f"khớp lời {khop:.0%} (< 90%)")
        if not cuoi:
            ket.append("thiếu chữ cuối")
        if lap:
            ket.append("lặp chữ: " + ", ".join(sorted(set(lap))))
        if thua >= 2:
            ket.append(f"nói thừa {thua} chữ")
        if xong > 8.6:
            ket.append(f"nói xong ở giây {xong:.1f} (> 8,5)")
        if toc and not TOC_THAP <= toc <= TOC_CAO:
            ket.append(f"tốc độ {toc:.1f} chữ/giây (mục tiêu ~5)")
        if ngung:
            ket.append(f"{ngung} chỗ ngừng > 0,6 s giữa câu")
        dat = not ket
        dong.append(f"| {f.name} | {tot['ten']} | {khop:.0%} | {toc:.1f} | {xong:.1f} | {'ĐẠT máy' if dat else '; '.join(ket)} | {nghe} |")
        print(f"  {f.name} → cảnh {tot['ten']}: {'ĐẠT máy' if dat else '; '.join(ket)}")
        if not dat and tm == da / "canh":
            chan.append(f"{f.name}: " + "; ".join(ket))
    md = ["# Bảng chọn clip (máy nghe)", "", "Máy chỉ so lời và đo nhịp. Mỗi bản ĐẠT máy vẫn phải NGHE TAI: đúng vùng miền đã chọn, không đọc sai chữ, không cười cuối, mắt không nhắm.", "",
          "| Tệp | Cảnh (theo lời) | Khớp lời | Chữ/giây | Nói xong (s) | Kết luận máy | Máy nghe được |", "|---|---|---|---|---|---|---|"] + dong
    (da / "CHON-CLIP.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"→ {da / 'CHON-CLIP.md'}")
    return chan, bao


# ---------- tờ so mặt
def to_so_mat(da):
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    da = Path(da)
    kb = doc_json(da / "canh.json")
    anh = [p for g in (da, da.parent, da.parent.parent) for p in sorted((g / "kol" / "anh-mat").glob("*"))
           if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
    chinh = [p for p in anh if "chinh" in p.stem.lower()] or anh

    def cat_mat(img, nhan):
        h, w = img.shape[:2]
        d = __import__("do_mat").tao(w, h)
        _, f = d.detect(img)
        if f is None or not len(f):
            o = np.full((300, 300, 3), 60, np.uint8)
        else:
            x, y, fw, fh = [int(v) for v in max(f, key=lambda q: q[2] * q[3])[:4]]
            m = int(max(fw, fh) * 0.45)
            o = img[max(0, y - m):y + fh + m, max(0, x - m):x + fw + m]
            o = cv2.resize(o, (300, 300))
        im = Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB))
        ImageDraw.Draw(im).rectangle((0, 268, 300, 300), fill=(0, 0, 0))
        try:
            ft = ImageFont.truetype(str(chung.GOC_SKILL / "assets" / "fonts" / "BeVietnamPro-Bold.ttf"), 22)
        except Exception:
            ft = None
        ImageDraw.Draw(im).text((8, 272), nhan, fill=(255, 255, 255), font=ft)
        return im
    o = []
    if chinh:
        o.append(cat_mat(cv2.imdecode(np.fromfile(str(chinh[0]), np.uint8), cv2.IMREAD_COLOR), "MAT CHINH"))
    for c in kb:
        f = da / "canh" / f"{c['ten']}-noi.mp4"
        if not f.exists():
            continue
        for t in (1.0, 5.0):
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(f), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            if r:
                o.append(cat_mat(cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR), f"{c['ten']} {t:.0f}s"))
    if not o:
        return ["không có ảnh mặt chính (kol/anh-mat/) và không có clip trong canh/"], []
    cot = 6
    to = Image.new("RGB", (300 * cot, 300 * ((len(o) + cot - 1) // cot)), (20, 20, 20))
    for i, im in enumerate(o):
        to.paste(im, (300 * (i % cot), 300 * (i // cot)))
    (da / "render").mkdir(exist_ok=True)
    to.save(da / "render" / "to-so-mat.jpg", quality=90)
    print(f"→ {da / 'render' / 'to-so-mat.jpg'} ({len(o)} ô). MỞ RA XEM: mọi ô phải cùng một người với MAT CHINH (mặt, môi, tóc, nốt ruồi), không gầy đi, không nhắm mắt.")
    return [], ([] if chinh else ["chưa có ảnh mặt chính trong kol/anh-mat/ — tờ thiếu ô so"])


# ---------- thành phẩm
def kiem_thanh_pham(da):
    da = Path(da)
    v = da / "render" / "video.mp4"
    if not v.exists():
        return [f"không có {v}"], []
    chan, bao = [], []
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(v)],
                       capture_output=True, text=True, encoding="utf-8")
    j = json.loads(r.stdout)
    w, h = j["streams"][0]["width"], j["streams"][0]["height"]
    dai = float(j["format"]["duration"])
    if (w, h) != (1080, 1920):
        chan.append(f"khổ {w}x{h} (phải 1080x1920)")
    if dai > 62:
        chan.append(f"dài {dai:.1f} s (> 62)")
    elif not 45 <= dai <= 60:
        bao.append(f"dài {dai:.1f} s (khuôn 50–60)")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(v), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    if lufs:
        L = float(lufs[-1])
        if not -15.6 <= L <= -13.5:
            chan.append(f"độ to {L} LUFS (chuẩn −14,8, chấp nhận −15,6 đến −13,5)")
    if pk and float(pk[-1]) > -1.0:
        bao.append(f"đỉnh {pk[-1]} dBFS (nên ≤ −1,5)")
    print(f"Thành phẩm: {w}x{h}, {dai:.1f} s, {lufs[-1] if lufs else '?'} LUFS, đỉnh {pk[-1] if pk else '?'} dBFS")
    kb = doc_json(da / "canh.json")
    cfg = doc_json(da / "du-an.json") if (da / "du-an.json").exists() else {}
    giong = {"bac": "Bắc (Hà Nội)", "nam": "Nam (Sài Gòn)"}.get(cfg.get("giong", ""), "đã chọn")
    moc = doc_json(da / "render" / "moc-canh.json") if (da / "render" / "moc-canh.json").exists() else []
    md = ["# Phiếu nghe tai (bắt buộc trước khi giao)", "",
          f"Nghe video `render/video.mp4` bằng tai nghe, từng cảnh. Giọng phải: **{giong}**, CÙNG một giọng ở mọi cảnh.",
          "Đánh dấu x vào ô lỗi. Cảnh có lỗi → chỉ tạo lại ĐÚNG clip cảnh đó (sai đâu sửa đó), không làm lại cả video.", "",
          "| Cảnh | Giây | Lời | Sai vùng miền | Đọc sai/nuốt chữ | Cười/đứng im cuối cảnh | Nhắm mắt/mặt khác | Ghi chú |", "|---|---|---|---|---|---|---|---|"]
    for c in kb:
        m = next((x for x in moc if x["ten"] == c["ten"]), None)
        gio = "%.1f–%.1f" % (m["tu"], m["den"]) if m else ""
        md.append(f"| {c['ten']} | {gio} | {c['loi']} | [ ] | [ ] | [ ] | [ ] | |")
    md += ["", "Chữ hay bị đọc sai — nghe kỹ: từ tiếng Anh (tên thương hiệu, sản phẩm), tên riêng, số, chữ đầu câu.",
           "Kết luận: [ ] ĐẠT, giao khách   [ ] SỬA cảnh: ……"]
    (da / "render" / "PHIEU-NGHE.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"→ {da / 'render' / 'PHIEU-NGHE.md'} (điền bằng tai trước khi giao)")
    return chan, bao


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("loi", "lenh", "clip", "mat", "thanh-pham"):
        sys.exit(__doc__)
    buoc, dich = a[0], a[1]
    if buoc == "loi":
        chan, bao = kiem_loi(dich)
    elif buoc == "lenh":
        chan, bao = kiem_lenh(dich, a[a.index("--giong") + 1] if "--giong" in a else None)
    elif buoc == "clip":
        chan, bao = kiem_clip(dich, a[a.index("--thu-muc") + 1] if "--thu-muc" in a else None)
    elif buoc == "mat":
        chan, bao = to_so_mat(dich)
    else:
        chan, bao = kiem_thanh_pham(dich)
    for x in bao:
        print("  ⚠ " + x)
    for x in chan:
        print("  ✘ CHẶN: " + x)
    print("✘ CHƯA ĐẠT" if chan else "✔ ĐẠT phần máy kiểm")
    sys.exit(1 if chan else 0)


if __name__ == "__main__":
    main()
