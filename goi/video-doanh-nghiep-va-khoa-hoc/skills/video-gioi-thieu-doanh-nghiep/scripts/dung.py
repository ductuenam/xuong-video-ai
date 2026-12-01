# -*- coding: utf-8 -*-
"""Dựng video giới thiệu trường học / doanh nghiệp 16:9 theo kiểu "THẬT LÀM KHUNG, AI LẤP GIỮA".

  python -X utf8 dung.py <thư mục dự án> [--ten video-v1] [--dung-lai]

Thư mục dự án cần:
  du-an.json         kế hoạch: màu, logo, phông, nhạc, các đoạn lời và cảnh của từng đoạn (mẫu: assets/mau/du-an-mau.json)
  loi.txt            lời từng đoạn, mỗi dòng "[s01] câu nói…"
  giong/sNN.wav      giọng từng đoạn (đã cắt lặng đầu/cuối bằng chuan_giong.py)
  that/ ai/ anh/     video thật của khách, clip AI, ảnh (đường dẫn trong du-an.json tính từ thư mục dự án)
Ra: render/<ten>.mp4 (−14 LUFS), render/phu-de.txt, render/khung/ (tệp tạm, xóa được).

Kiểu cảnh (trường "kieu"):
  ai    clip AI 16:9 → phủ kín khung, gắn nhãn "Hình ảnh minh họa"
  that  video thật ngang của khách → phủ kín khung (có "hop" thì cắt vùng trong khung trang trí trước)
  doc   video thật dọc (Reels) → đặt giữa, nền là chính nó làm mờ
  ba    ghép 3 cột (danh sách "tep"/"tu"/"ai"), khoảnh khắc thật chạy song song
  anh   ảnh tĩnh có đẩy máy chậm (cổng, phối cảnh); "nhan" ghi góc phải (vd "Hình ảnh phối cảnh")
  ket / ket2   thẻ kết (ket2 thêm hotline + dòng liên hệ)
"""
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402
from chung import chay, dai, doc_json, ma_hoa  # noqa: E402

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
DA = Path(sys.argv[1]).resolve()
CFG = doc_json(DA / "du-an.json")
TEN = sys.argv[sys.argv.index("--ten") + 1] if "--ten" in sys.argv else CFG.get("ten", "video-v1")
RA = DA / "render"
K = RA / "khung"
K.mkdir(parents=True, exist_ok=True)
W, H, FPS = CFG.get("rong", 1920), CFG.get("cao", 1080), CFG.get("fps", 30)
MAU = CFG.get("mau", {})
CHINH, NHAN, PHU, NEN = (tuple(MAU.get(k, d)) for k, d in (("chinh", [24, 104, 58]), ("nhan", [242, 107, 29]),
                                                            ("phu", [49, 17, 102]), ("nen", [255, 248, 238])))
NGHI = CFG.get("nghi", 0.45)          # lặng sau mỗi đoạn lời
XF = CFG.get("chuyen_khung", 10)      # số khung chuyển mờ (10 khung = 0,33 s)
MO_DAU = CFG.get("mo_dau", 3.0)       # logo + nhạc trước lời đầu
NHAN_MH = CFG.get("nhan_minh_hoa", "Hình ảnh minh họa")
DOAN = CFG["doan"]


def p_(x):
    return (DA / x) if x else None


def phong(dam=False):
    ten = CFG.get("phong_dam" if dam else "phong")
    f_goi = chung.GOC_SKILL / "assets" / "fonts" / ("BeVietnamPro-Bold.ttf" if dam else "BeVietnamPro-ExtraBold.ttf")
    for c in ([p_(ten)] if ten else []) + [f_goi, Path("C:/Windows/Fonts/arialbd.ttf"), Path("/Library/Fonts/Arial Bold.ttf"),
                                            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")]:
        if c and Path(c).exists():
            return str(c)
    return None


FNT, FNB = phong(False), phong(True)


def f(sz, b=False):
    t = FNB if b else FNT
    return ImageFont.truetype(t, sz) if t else ImageFont.load_default()


def giua(d, y, s, ft, mau, w=None, x0=0, **kw):
    w = w or W
    bb = d.textbbox((0, 0), s, font=ft, stroke_width=kw.get("stroke_width", 0))
    d.text((x0 + (w - (bb[2] - bb[0])) / 2 - bb[0], y), s, font=ft, fill=mau, **kw)


def logo(rong):
    lp = p_(CFG.get("logo"))
    if not lp or not lp.exists():
        return None
    lg = Image.open(lp).convert("RGBA")
    return lg.resize((rong, int(lg.height * rong / lg.width)), Image.LANCZOS)


def enc(n, out):
    return ["-frames:v", str(n), "-r", str(FPS), "-an"] + ma_hoa(19) + [str(out)]


def cat_hop(c):
    """Cắt vùng video thật bên trong khung trang trí (hop lấy từ khung_trong.py) + bỏ % mép trên."""
    if not c.get("hop"):
        return ""
    x0, y0, x1, y1 = c["hop"]
    y0 += int((y1 - y0) * c.get("cat_tren", 0))
    ins = int(0.04 * min(x1 - x0, y1 - y0))
    return f"crop={x1 - x0 - 2 * ins}:{y1 - y0 - 2 * ins}:{x0 + ins}:{y0 + ins},"


# ---- mốc thời gian theo giọng thật ----
GIONG = {d["ma"]: dai(DA / "giong" / f"{d['ma']}.wav") for d in DOAN}
bd, t = {}, MO_DAU
dd_ = {}
for d in DOAN:
    bd[d["ma"]] = t
    dd_[d["ma"]] = GIONG[d["ma"]] + NGHI + d.get("giu", 0.3)
    t += dd_[d["ma"]]
print("tổng dự kiến", round(t, 1), "giây")
CUOI = DOAN[-1]["ma"]
KET_DAU = next((d["ma"] for d in DOAN if any(c["kieu"] in ("ket", "ket2") for c in d["canh"])), CUOI)


def khung_ket(i, n, them):
    kt = CFG.get("ket", {})
    u = i / max(1, n - 1)
    im = Image.new("RGB", (W, H), NEN)
    d = ImageDraw.Draw(im)
    e = 1 - (1 - min(1, u / 0.3)) ** 3
    lg = logo(int(W * 0.375))
    if lg:
        im.paste(lg, (int(W * 0.073 + (1 - e) * -200), int(H * 0.185)), lg)
    giua(d, int(H * 0.52), kt.get("khau_hieu", ""), f(38, True), CHINH, int(W * 0.52), int(W * 0.02))
    if them:
        if kt.get("hotline"):
            d.rounded_rectangle([int(W * .5625), int(H * .185), int(W * .9375), int(H * .39)], 40, fill=NHAN)
            giua(d, int(H * .205), "Hotline", f(46, True), "white", int(W * .375), int(W * .5625))
            giua(d, int(H * .27), kt["hotline"], f(90), "white", int(W * .375), int(W * .5625))
        for j, s in enumerate(kt.get("lien_he", [])[:2]):
            giua(d, int(H * (.435 + .06 * j)), s, f(40, True), PHU, int(W * .375), int(W * .5625))
    d.rectangle([0, int(H * .70), W, H], fill=CHINH)
    for j, s in enumerate(kt.get("dia_chi", [])[:2]):
        giua(d, int(H * (.74 + .065 * j)), s, f(36, True), "white" if j == 0 else (255, 214, 170))
    if them and kt.get("dong_cuoi"):
        giua(d, int(H * .88), kt["dong_cuoi"], f(44), "white")
    return im


ra, goc_fr, ai_luc = [], [], []
# mở đầu: logo lớn dần trên nền
kd = K / "mo"
kd.mkdir(exist_ok=True)
n0 = round(MO_DAU * FPS)
for i in range(n0):
    u = i / max(1, n0 - 1)
    im = Image.new("RGB", (W, H), NEN)
    lg = logo(int(W * (0.26 + 0.16 * min(1, u * 1.3))))
    if lg:
        im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
    im.save(kd / f"{i:04d}.jpg", quality=92)
out = K / "00-mo.mp4"
chay(["ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", kd / "%04d.jpg", "-vf", "tpad=stop_mode=clone:stop_duration=1"] + enc(n0 + XF, out))
ra.append(out)
goc_fr.append(n0)
tcur = MO_DAU

for d in DOAN:
    m = d["ma"]
    canh = d["canh"]
    tong = round(dd_[m] * FPS)
    phan = [c.get("phan", 1 / len(canh)) for c in canh]
    frl = [round(tong * x / sum(phan)) for x in phan]
    frl[-1] = tong - sum(frl[:-1])
    for c, nfr0 in zip(canh, frl):
        kieu = c["kieu"]
        out = K / f"{len(ra):02d}-{m}-{kieu}.mp4"
        ra.append(out)
        goc_fr.append(nfr0)
        nfr = nfr0 + (0 if m == CUOI else XF)
        if kieu == "ai" or (kieu == "ba" and any(c.get("ai", []))):
            ai_luc.append((tcur, tcur + nfr / FPS))
        tcur += nfr0 / FPS
        if out.exists() and "--dung-lai" in sys.argv:
            continue
        can = nfr / FPS
        if kieu in ("ai", "that"):
            src = p_(c["tep"])
            ss = c.get("tu", 0.3)
            dsrc = dai(src)
            cham = ""
            if dsrc - ss < can:
                ss = max(0.0, dsrc - can - 0.05)
            if dsrc - ss < can:  # clip ngắn hơn đoạn lời: chậm nhẹ tối đa 1,3 lần, còn thiếu thì giữ khung cuối
                cham = f"setpts={min(1.3, can / (dsrc - ss) * 1.02):.4f}*PTS,"
            chay(["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.2f}", "-i", src, "-vf",
                  f"{cat_hop(c)}{cham}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=3"] + enc(nfr, out))
        elif kieu == "doc":
            vf = (f"[0:v]{cat_hop(c)}fps={FPS},tpad=stop_mode=clone:stop_duration=3,split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:3,eq=brightness=-0.1[n];"
                  f"[b]scale=-2:{H}[r];[n][r]overlay=(W-w)/2:0,setsar=1")
            chay(["ffmpeg", "-y", "-v", "error", "-ss", str(c.get("tu", 0)), "-i", p_(c["tep"]), "-filter_complex", vf] + enc(nfr, out))
        elif kieu == "ba":
            vao, fl, cw = [], "", W // 3
            for j, (s_, t_) in enumerate(zip(c["tep"], c.get("tu", [0, 0, 0]))):
                vao += ["-ss", str(t_), "-i", p_(s_)]
                hop = (c.get("hop") or [None] * 3)[j]
                ch = cat_hop({"hop": hop, "cat_tren": c.get("cat_tren", 0)})
                fl += (f"[{j}:v]{ch}scale={cw - 4}:{H}:force_original_aspect_ratio=increase,crop={cw - 4}:{H},pad={cw}:{H}:2:0:color=white,"
                       f"setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=3,format=yuv420p[p{j}];")
            fl += f"[p0][p1][p2]hstack=3,scale={W}:{H},setsar=1"
            chay(["ffmpeg", "-y", "-v", "error"] + vao + ["-filter_complex", fl] + enc(nfr, out))
        elif kieu == "anh":
            im = Image.open(p_(c["tep"])).convert("RGB")
            w_, h_ = im.size
            nh = int(w_ / (W / H))
            if nh <= h_:
                im = im.crop((0, (h_ - nh) // 2, w_, (h_ - nh) // 2 + nh))
            im = im.resize((W * 2, H * 2), Image.LANCZOS)
            if c.get("nhan"):
                dr = ImageDraw.Draw(im)
                ft = f(56, True)
                bb = dr.textbbox((0, 0), c["nhan"], font=ft)
                dr.rounded_rectangle([W * 2 - bb[2] - 160, 60, W * 2 - 80, 170], 50, fill=(0, 0, 0))
                dr.text((W * 2 - bb[2] - 120, 78), c["nhan"], font=ft, fill="white")
            pa = K / f"anh-{len(ra)}.png"
            im.save(pa, compress_level=1)
            chay(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-r", FPS, "-i", pa, "-vf",
                  f"zoompan=z='1+0.1*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"] + enc(nfr, out))
        elif kieu in ("ket", "ket2"):
            kd = K / f"ket-{kieu}"
            kd.mkdir(exist_ok=True)
            for i in range(nfr):
                khung_ket(i if kieu == "ket" else nfr, nfr, kieu == "ket2").save(kd / f"{i:04d}.jpg", quality=92)
            chay(["ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", kd / "%04d.jpg", "-vf",
                  f"scale={W * 2}:{H * 2},zoompan=z='1+0.05*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"] + enc(nfr, out))
        else:
            raise SystemExit(f"kiểu cảnh lạ '{kieu}' ở đoạn {m}")

# nối hình bằng chuyển mờ; bộ lọc ghi ra tệp (lệnh quá dài làm treo ffmpeg)
c = ["ffmpeg", "-y", "-v", "error"]
for p in ra:
    c += ["-i", Path(p).name]
fl, cur, off = "", "[0:v]", 0.0
for i in range(1, len(ra)):
    off += goc_fr[i - 1] / FPS
    nx = f"[x{i}]"
    fl += f"{cur}[{i}:v]xfade=transition=fade:duration={XF / FPS:.4f}:offset={off:.4f}{nx};"
    cur = nx
(K / "noi.txt").write_text(fl.rstrip(";"), encoding="utf-8")
chay(c + ["-filter_complex_script", "noi.txt", "-map", cur] + ma_hoa(18) + ["hinh.mp4"], cwd=str(K))
TH = dai(K / "hinh.mp4")

# tiếng: giọng đặt đúng mốc, chuẩn −16; nhạc −33 nền, cả bài −14 LUFS
ms = [d["ma"] for d in DOAN]
c = ["ffmpeg", "-y", "-v", "error"]
for m in ms:
    c += ["-i", DA / "giong" / f"{m}.wav"]
fl = "".join(f"[{i}:a]aresample=48000,adelay={int(bd[m] * 1000)}|{int(bd[m] * 1000)}[a{i}];" for i, m in enumerate(ms))
fl += "".join(f"[a{i}]" for i in range(len(ms))) + f"amix=inputs={len(ms)}:normalize=0,apad,atrim=0:{TH:.3f},loudnorm=I=-16:TP=-1.5[g]"
chay(c + ["-filter_complex", fl, "-map", "[g]", "-ar", "48000", K / "giong.wav"])
nhac = p_(CFG.get("nhac")) or chung.tim_nhac_mac_dinh()
if nhac and nhac.exists():
    chay(["ffmpeg", "-y", "-v", "error", "-i", K / "giong.wav", "-stream_loop", "-1", "-i", nhac, "-filter_complex",
          f"[1:a]loudnorm=I=-33,afade=t=in:d=1,afade=t=out:st={max(0.0, TH - 3):.2f}:d=3[n];[0:a][n]amix=inputs=2:duration=first:normalize=0,atrim=0:{TH:.3f},loudnorm=I=-14:TP=-1.5[o]",
          "-map", "[o]", "-ar", "48000", K / "tieng.wav"])
else:
    print("⚠ không có nhạc (du-an.json → nhac): dựng chỉ có giọng")
    chay(["ffmpeg", "-y", "-v", "error", "-i", K / "giong.wav", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", K / "tieng.wav"])

# phụ đề: chữ lấy từ loi.txt, giờ lấy từ máy nghe (faster-whisper); không có máy nghe thì chia theo độ dài chữ
loi = {m: re.sub(r"\[\w+\]\s*", "", s).strip() for m, s in re.findall(r"^\[(\w+)\]\s*(.+)$", (DA / "loi.txt").read_text(encoding="utf-8"), re.M)}
HIEN = CFG.get("hien_chu", {})   # cách đọc → cách hiện, vd "mười tháng mười hai": "10/12"
tuw = []
try:
    import os

    from faster_whisper import WhisperModel
    try:
        wm = WhisperModel(os.environ.get("GT_WHISPER", "large-v3"), device="cuda", compute_type="float16")
    except Exception:
        wm = WhisperModel(os.environ.get("GT_WHISPER") or chung.whisper_cpu_model(), device="cpu", compute_type="int8", cpu_threads=4)
    for m in ms:
        sg, _ = wm.transcribe(str(DA / "giong" / f"{m}.wav"), language="vi", beam_size=5, word_timestamps=True)
        tuw += [(bd[m] + w.start, bd[m] + w.end, w.word) for s_ in list(sg) for w in (s_.words or [])]
except ImportError:
    print("⚠ chưa có faster-whisper: phụ đề chia theo độ dài chữ (kém chính xác hơn)")


def chuan(x):
    return re.sub(r"[^\w]", "", x.lower())


def tach(s):
    out = []
    for cau in [x.strip() for x in re.split(r"(?<=[.?!])\s+", s) if x.strip()]:
        if len(cau) <= 60:
            out.append(cau)
            continue
        cur = ""
        for p in re.split(r"(?<=,)\s+", cau):
            if cur and len(cur) >= 25 and len(cur) + len(p) > 60:
                out.append(cur)
                cur = p
            else:
                cur = (cur + " " + p).strip()
        if cur:
            if len(cur) < 16 and out:
                out[-1] += " " + cur
            else:
                out.append(cur)
    return out


sub = []
for m in ms:
    if m == CUOI or m not in loi:
        continue
    lm = loi[m]
    for a_, b_ in HIEN.items():
        lm = lm.replace(a_, b_)
    ch = tach(lm)
    a0, a1 = bd[m], bd[m] + GIONG[m] + NGHI
    ww = [x for x in tuw if a0 - 0.1 <= x[0] < a1]
    if not ww:  # chia theo số chữ
        tc, acc = sum(len(x) for x in ch), 0
        for x in ch:
            s0 = a0 + GIONG[m] * acc / tc
            acc += len(x)
            sub.append([s0, a0 + GIONG[m] * acc / tc, x.rstrip(",")])
        continue
    tc, acc, dau = sum(len(x) for x in ch), 0, []
    for x in ch:
        i0 = min(len(ww) - 1, round(acc / tc * len(ww)))
        acc += len(x)
        t0 = chuan(x.split()[0])
        ung = [j for j in range(max(0, i0 - 5), min(len(ww), i0 + 6)) if chuan(ww[j][2]) == t0 and (not dau or j > dau[-1])]
        dau.append(min(ung, key=lambda j: abs(j - i0)) if ung else max(i0, (dau[-1] + 1) if dau else 0))
    for k, x in enumerate(ch):
        i0 = min(dau[k], len(ww) - 1)
        i1 = max(i0, min((dau[k + 1] - 1) if k + 1 < len(ch) else len(ww) - 1, len(ww) - 1))
        sub.append([ww[i0][0], ww[i1][1], x.rstrip(",")])
sub = sorted([x for x in sub if x[1] > x[0]])
for i in range(len(sub)):
    nx = sub[i + 1][0] if i + 1 < len(sub) else TH
    sub[i][1] = max(sub[i][1], min(sub[i][0] + 1.0, nx))
    if nx - sub[i][1] < 0.35:
        sub[i][1] = min(nx, TH)
    sub[i][1] = min(sub[i][1], nx - 0.02)
for m in ms:
    if m != CUOI and m in loi and not any(bd[m] - 0.2 <= a <= bd[m] + dd_[m] for a, b, x in sub):
        raise SystemExit(f"✘ thiếu phụ đề đoạn {m}")
for a, b, x in sub:
    if a < bd[KET_DAU] and b - a < 0.6:
        print(f"⚠ phụ đề quá ngắn ({b - a:.2f} s) ở {a:.1f} s: {x}")
(RA / "phu-de.txt").write_text("\n".join(f"{a:6.2f}-{b:6.2f} {s}" for a, b, s in sub), encoding="utf-8")

phu = []   # (ảnh, từ giây, tới giây, trượt vào)
GHEP = CFG.get("cum_khong_tach", [])
for i, (a, b, s) in enumerate(sub):
    if a >= bd[KET_DAU]:
        continue
    s_g = s
    for g in GHEP:
        s_g = s_g.replace(g, g.replace(" ", "~"))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ft = f(46, True)
    dong, cur = [], ""
    for w_ in s_g.split():
        th = (cur + " " + w_).strip()
        if d.textlength(th, font=ft) > W - 560 and cur:
            dong.append(cur)
            cur = w_
        else:
            cur = th
    dong.append(cur)
    if len(dong) == 2 and len(dong[1].split()) <= 1:   # không để một chữ rớt dòng
        tt = s_g.split()
        kk = min(range(1, len(tt)), key=lambda k: abs(d.textlength(" ".join(tt[:k]), font=ft) - d.textlength(" ".join(tt[k:]), font=ft)))
        dong = [" ".join(tt[:kk]), " ".join(tt[kk:])]
    dong = [x.replace("~", " ") for x in dong]
    y = H - 70 - 62 * len(dong)
    for x in dong:
        giua(d, y, x, ft, "white", stroke_width=5, stroke_fill="black")
        y += 62
    p = K / f"sub{i:03d}.png"
    im.save(p)
    phu.append((p, a, min(b, bd[KET_DAU] - 0.02), False))
# chương: viên chữ góc trên trái trượt vào
cu = None
for d0 in DOAN:
    chg = d0.get("chuong")
    if chg and chg != cu:
        en = max(bd[x["ma"]] + dd_[x["ma"]] for x in DOAN if x.get("chuong") == chg)
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        ft = f(54)
        bb = d.textbbox((0, 0), chg, font=ft)
        d.rounded_rectangle([40, 190, 40 + bb[2] + 80, 290], 50, fill=NHAN)
        d.text((80, 204), chg, font=ft, fill="white")
        p = K / f"chuong-{d0['ma']}.png"
        im.save(p)
        phu.append((p, bd[d0["ma"]], en, True))
    cu = chg
# chữ lớn (ra mắt, khẩu hiệu, ý chốt)
for j, cl in enumerate(CFG.get("chu_lon", [])):
    m = cl["doan"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, 780], fill=(0, 0, 0, 120))
    giua(d, 340, cl["dong1"], f(84), "white", stroke_width=4, stroke_fill=(0, 0, 0))
    ft2 = f(60)
    bb = d.textbbox((0, 0), cl.get("dong2", ""), font=ft2)
    if cl.get("dong2"):
        d.rounded_rectangle([(W - bb[2]) / 2 - 60, 480, (W + bb[2]) / 2 + 60, 600], 55, fill=NHAN)
        giua(d, 497, cl["dong2"], ft2, "white")
    p = K / f"lon-{j}.png"
    im.save(p)
    phu.append((p, bd[m] + cl.get("tu", 0) * dd_[m], bd[m] + cl.get("den", 1) * dd_[m], True))
# nhãn "Hình ảnh minh họa" suốt mọi cảnh AI
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
ft = f(34, True)
bb = d.textbbox((0, 0), NHAN_MH, font=ft)
d.rounded_rectangle([W - bb[2] - 110, 70, W - 50, 140], 30, fill=(0, 0, 0, 170))
d.text((W - bb[2] - 80, 82), NHAN_MH, font=ft, fill="white")
pnh = K / "nhan-minh-hoa.png"
im.save(pnh)
if ai_luc:
    phu.append((pnh, ai_luc, None, False))
# logo nhỏ góc trên trái (trừ mở đầu và thẻ kết)
lg = logo(250)
if lg:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, 330, 170], 30, fill=NEN + (230,))
    im.alpha_composite(lg, (60, max(45, 105 - lg.height // 2)))
    plg = K / "logo-nho.png"
    im.save(plg)
    phu.append((plg, MO_DAU, bd[KET_DAU], False))

# ghép lớp + lóe sáng nhẹ ở ranh giới đoạn
moc = [bd[x["ma"]] for x in DOAN[1:]] + [MO_DAU]
flash = "+".join(f"0.3*max(0,1-abs(t-{b:.3f})/0.18)" for b in moc)
c = ["ffmpeg", "-y", "-v", "error", "-i", "hinh.mp4", "-i", "tieng.wav"]
for p, *_ in phu:
    c += ["-i", Path(p).name]
fl = f"[0:v]eq=brightness='{flash}':eval=frame[c0];"
cur = "[c0]"
for i, (p, a, b, truot) in enumerate(phu):
    nx = f"[v{i}]"
    if isinstance(a, list):
        en_expr = "+".join(f"between(t,{x0:.3f},{x1:.3f})" for x0, x1 in a)
        y = "y=0"
    else:
        en_expr = f"between(t,{a:.3f},{b:.3f})"
        y = f"y='max(0,(1-(t-{a:.3f})/0.3))*90'" if truot else "y=0"
    fl += f"{cur}[{i + 2}:v]overlay=x=0:{y}:enable='{en_expr}':eof_action=repeat{nx};"
    cur = nx
(K / "loc.txt").write_text(fl.rstrip(";"), encoding="utf-8")
out = RA / f"{TEN}.mp4"
chay(c + ["-filter_complex_script", "loc.txt", "-map", cur, "-map", "1:a", "-t", f"{TH:.3f}"] + ma_hoa(19)
     + ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], cwd=str(K))
print("XONG", out, "dài", round(dai(out), 2), "giây")
