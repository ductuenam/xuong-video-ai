"""Dựng "video ảnh phối đồ" cắt theo phách.

Khuôn: 1 khung bìa (1 ảnh + chữ chủ đề)
rồi N khung, mỗi khung GHÉP ĐÔI 2 ảnh toàn thân (mỗi bên rộng 1/2), nhãn "set N" hình viên thuốc ở trên mỗi bên,
mỗi khung đúng K phách (mặc định 4 = 1 ô nhịp), đổi khung đúng phách, chuyển cảnh vệt sáng quét ngắn trước phách.

Dùng: python -X utf8 dung_anh_phoi_do.py ke-hoach.json ra.mp4
ke-hoach.json:
{
 "nhac": "<bài có giấy phép>", "nhac_tu": 40.471, "phach": 0.6315, "phach_moi_khung": 4,
 "bia": {"anh": "bo01.png", "dong1": "Đi chơi Noel mặc gì?", "dong2": "12 set thu đông xinh mà ấm"},
 "cap": [["bo01.png", "bo02.png"], ["bo03.png", "bo04.png"], ...],
 "nhan_dau": 1,                       (số set đầu tiên)
 "tam_x": {"<tên ảnh>": 0.4}           (tâm khung cắt ngang 0..1 cho ảnh có túi lệch mép; mặc định 0,5)
 "phach_dich": 0.5                    (tuỳ chọn: giãn nhạc cho phách = số khung tròn, vd 121 nhịp → 120)
 "kieu_cap": "hai-bo"                 (hai-bo: 2 set mỗi khung | mot-bo: [toàn thân, nửa người] cùng 1 set, nhãn giữa)
 "chuyen": "vet-sang"                 (vet-sang | cat)
}
Ảnh nên dọc 9:16, người đứng giữa khung (máy cắt giữa 50% chiều rộng cho mỗi bên).
Ra: 1080×1920, 30 hình/giây, nhạc −14 LUFS, mờ cuối 0,9 giây; in mốc đổi khung để soát với phách.
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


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


sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402
from can_pha import can_pha  # noqa: E402
chon_ma_hoa = chung.chon_ma_hoa

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
W, H, FPS = 1080, 1920, 30
PHONG_DAM = [str(chung.GOC_SKILL / "assets" / "fonts" / "BeVietnamPro-Bold.ttf"), r"C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
PHONG_NHAN = [str(chung.GOC_SKILL / "assets" / "fonts" / "BeVietnamPro-Bold.ttf"), r"C:/Windows/Fonts/georgia.ttf", r"C:/Windows/Fonts/cambria.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]


def phong(ds, co):
    for p in ds:
        if Path(p).exists(): return ImageFont.truetype(p, co)
    return ImageFont.load_default()


TAM_X = {}


PHONG = {}; PHONG_Y = {}
LE_TOAN = 0.0


def o_toan_le(im, w, h, cx, le):
    """Ô ảnh toàn thân có lề: ảnh thu còn (1-2·le) chiều cao ô, nền = chính ảnh phóng phủ + làm mờ mạnh, mép hòa dần.
    Chỉ đụng nền, không đụng người; đảm bảo khoảng trống trên đầu và đủ giày."""
    s = max(w / im.width, h / im.height); bg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int(min(max(cx * bg.width - w / 2, 0), bg.width - w)); bg = bg.crop((x, (bg.height - h) // 2, x + w, (bg.height - h) // 2 + h)).filter(ImageFilter.GaussianBlur(28))
    hh = int(h * (1 - 2 * le)); s2 = hh / im.height; fg = im.resize((round(im.width * s2), hh), Image.LANCZOS)
    x2 = int(min(max(cx * fg.width - w / 2, 0), fg.width - w)); fg = fg.crop((x2, 0, x2 + w, hh))
    m = Image.new("L", (w, hh), 255); dm = ImageDraw.Draw(m); r = int(hh * 0.025)
    for k in range(r): a = int(255 * k / r); dm.line([(0, k), (w, k)], fill=a); dm.line([(0, hh - 1 - k), (w, hh - 1 - k)], fill=a)
    bg.paste(fg, (0, int(h * le)), m); return bg


def mo_anh(p, w, h):
    """Phóng phủ rồi cắt (mặc định giữa; "tam_x" dời tâm ngang; ưu tiên giữ phần trên: đầu không bị cắt)."""
    im = Image.open(p).convert("RGB")
    if LE_TOAN and "toan" in Path(p).stem: return o_toan_le(im, w, h, TAM_X.get(str(p), TAM_X.get(Path(p).name, 0.5)), LE_TOAN)
    ph = PHONG.get(Path(p).name, 1.0)  # ke-hoach "phong": {"<ảnh>": 1.2} → phóng thêm ảnh lùi máy quá xa, cắt dọc giữ đủ đầu và giày
    if ph != 1.0:
        s = max(w / im.width, h / im.height) * ph; im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        cx = TAM_X.get(str(p), TAM_X.get(Path(p).name, 0.5)); x = int(min(max(cx * im.width - w / 2, 0), im.width - w))
        y = int((im.height - h) * PHONG_Y.get(Path(p).name, 0.55)); return im.crop((x, y, x + w, y + h))
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    cx = TAM_X.get(str(p), TAM_X.get(Path(p).name, 0.5))
    x = int(min(max(cx * im.width - w / 2, 0), im.width - w)); y = min((im.height - h) // 2, int((im.height - h) * 0.35))
    return im.crop((x, y, x + w, y + h))


def nhan_set(nen, chu, cx, cy, f):
    d = ImageDraw.Draw(nen); tw = d.textlength(chu, font=f); pw, ph = tw + 44, f.size + 22
    box = [cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2]
    bong = Image.new("RGBA", nen.size, (0, 0, 0, 0)); db = ImageDraw.Draw(bong)
    db.rounded_rectangle([box[0], box[1] + 3, box[2], box[3] + 3], radius=ph / 2, fill=(0, 0, 0, 60))
    nen.alpha_composite(bong.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(nen)
    d.rounded_rectangle(box, radius=ph / 2, fill=(250, 245, 235, 240), outline=(120, 100, 80, 255), width=2)
    d.text((cx, cy - 2), chu, font=f, fill=(60, 45, 35, 255), anchor="mm")


def khung_bia(kh, f_lon, f_vua):
    nen = mo_anh(kh["anh"], W, H).convert("RGBA")
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    l1, l2 = kh["dong1"], kh.get("dong2", "")
    w1 = d.textlength(l1, font=f_lon); w2 = d.textlength(l2, font=f_vua) if l2 else 0
    bw = max(w1, w2) + 80; bh = f_lon.size + (f_vua.size + 24 if l2 else 0) + 70; y0 = int(H * BIA_Y)
    d.rounded_rectangle([(W - bw) / 2, y0, (W + bw) / 2, y0 + bh], radius=26, fill=(40, 30, 25, 150))
    for txt, f, y, mau in ((l1, f_lon, y0 + 30, (255, 222, 60, 255)), (l2, f_vua, y0 + 40 + f_lon.size, (255, 255, 255, 255))):
        if not txt: continue
        d.text((W / 2, y), txt, font=f, fill=mau, anchor="ma", stroke_width=4, stroke_fill=(0, 0, 0, 255))
    nen.alpha_composite(o); return nen.convert("RGB")


NHAN_Y = 170  # ke-hoach "nhan_y": 300 → nhãn trong vùng an toàn nền tảng (y ≥ 250)
BIA_Y = 0.47  # ke-hoach "bia_y": vị trí hộp chữ khung bìa (tỉ lệ chiều cao)


def khung_doi(a, b, so_a, so_b, f_nhan, mot_bo=False):
    """mot_bo=True: a = toàn thân, b = nửa người CÙNG một bộ ,
    một nhãn "set N" ở giữa trên."""
    nen = Image.new("RGBA", (W, H))
    nen.paste(mo_anh(a, W // 2, H), (0, 0)); nen.paste(mo_anh(b, W // 2, H), (W // 2, 0))
    d = ImageDraw.Draw(nen); d.line([(W // 2, 0), (W // 2, H)], fill=(255, 255, 255, 255), width=4)
    if mot_bo: nhan_set(nen, f"set {so_a}", W * 0.5, NHAN_Y, f_nhan)
    else: nhan_set(nen, f"set {so_a}", W * 0.25, NHAN_Y, f_nhan); nhan_set(nen, f"set {so_b}", W * 0.75, NHAN_Y, f_nhan)
    return nen.convert("RGB")


def main():
    kh = json.load(open(sys.argv[1], encoding="utf-8")); ra = Path(sys.argv[2]); goc = Path(sys.argv[1]).parent
    for k in ("anh",):
        if not Path(kh["bia"][k]).is_absolute(): kh["bia"][k] = str(goc / kh["bia"][k])
    cap = [[str(goc / x) if not Path(x).is_absolute() else x for x in c] for c in kh["cap"]]
    if not kh.get("nhac") or (not Path(kh["nhac"]).is_absolute() and not (goc / kh["nhac"]).exists()):
        _nh = chung.tim_nhac_mac_dinh()
        if _nh and not kh.get("nhac"): kh["nhac"] = str(_nh)
    if not Path(kh["nhac"]).is_absolute(): kh["nhac"] = str(goc / kh["nhac"])
    thieu = [p for p in [kh["nhac"], kh["bia"]["anh"], *sum(cap, [])] if not Path(p).exists()]
    if thieu: sys.exit("Không thấy tệp: " + "; ".join(thieu))
    P = kh["phach"]; K = kh.get("phach_moi_khung", 4); n0 = kh.get("nhan_dau", 1)
    TAM_X.update({Path(k).name: v for k, v in kh.get("tam_x", {}).items()})
    global NHAN_Y, BIA_Y, LE_TOAN
    NHAN_Y = kh.get("nhan_y", NHAN_Y); BIA_Y = kh.get("bia_y", BIA_Y); LE_TOAN = kh.get("le_toan", LE_TOAN); PHONG.update(kh.get("phong", {})); PHONG_Y.update(kh.get("phong_y", {}))
    n_khung = 1 + len(cap)
    if kh.get("tu_chon_doan", True):  # chọn đoạn nhạc mà MỌI chỗ đổi khung đều trúng tiếng trống trầm mạnh
        kh["nhac_tu"], diem_doan = chon_doan(kh["nhac"], kh["nhac_tu"], P, n_khung, K)
        print(f"chọn đoạn nhạc từ {kh['nhac_tu']:.3f} s (trống yếu nhất ở chỗ đổi khung: {diem_doan:.2f} độ lệch chuẩn)")
    kh["nhac_tu"], lech_pha = can_pha(kh["nhac"], kh["nhac_tu"], P)
    print(f"căn pha nhạc: {lech_pha * 1000:+.0f} ms → nhac_tu {kh['nhac_tu']:.3f}")
    # "phach_dich": giãn nhạc cho chu kỳ phách đúng số khung (vd 121 nhịp 0,4958 s → 0,5 s = 15 khung ở 30 hình/giây):
  
    P_goc = P; P = kh.get("phach_dich", P); GIAN = P / P_goc
    if kh.get("bu_pha"): kh["nhac_tu"] -= kh["bu_pha"]; print(f"bù pha tay {kh['bu_pha'] * 1000:+.0f} ms (nhạc lùi muộn hơn)")  # đo bằng do_cat sau lần dựng đầu
    if GIAN != 1: print(f"giãn nhạc ×{GIAN:.4f}: phách {P_goc:.4f} → {P:.4f} s ({60 / P:.1f} nhịp/phút)")
    f_lon, f_vua, f_nhan = phong(PHONG_DAM, 78), phong(PHONG_DAM, 54), phong(PHONG_NHAN, 50)
    khung = [khung_bia(kh["bia"], f_lon, f_vua)]
    mot_bo = kh.get("kieu_cap", "hai-bo") == "mot-bo"   # "mot-bo": mỗi khung = toàn thân + nửa người cùng một set
    for i, (a, b) in enumerate(cap):
        if mot_bo: khung.append(khung_doi(a, b, n0 + i, n0 + i, f_nhan, True))
        else: khung.append(khung_doi(a, b, n0 + 2 * i, n0 + 2 * i + 1, f_nhan))
    dai_khung = K * P; tong = len(khung) * dai_khung; n_ra = int(round(tong * FPS))
    print(f"{len(khung)} khung × {K} phách × {P:.4f} s = {tong:.2f} s")
    tam = ra.with_suffix(".hinh.mp4")
    # Mã hóa: có card NVIDIA thì dùng card (nhẹ CPU); máy yếu không card thì libx264 tối đa 4 luồng để máy vẫn dùng được
    if os.environ.get("PHOI_DO_CPU"): os.environ["MA_HOA_CPU"] = "1"  # ép dựng bằng CPU (máy có card yếu hay lỗi driver)
    MA_HOA = chon_ma_hoa(18)  # card NVIDIA: cq 19; không card: libx264 veryfast crf 18, 4 luồng
    print("mã hóa bằng", "card NVIDIA" if MA_HOA[1] == "h264_nvenc" else "CPU (libx264, 4 luồng)")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", *MA_HOA, "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(tam)], stdin=subprocess.PIPE)
    kieu = kh.get("chuyen_lan_luot", ["vet-sang", "truot", "loe-sang"]) if kh.get("chuyen", "vet-sang") != "cat" else ["cat"]
    T = min(0.36, dai_khung * 0.25)          # chuyển cảnh dài T, GIỮA chuyển cảnh rơi đúng phách
    xs = np.arange(W, dtype=np.float32)[None, :, None]
    MO_HINH = 0.45

    def phong_nhe(k, tt):  # phóng 1,00 → 1,035 bằng toạ độ số thực (không làm tròn điểm ảnh → hết khung lặp)
        z = 1 + 0.035 * tt / dai_khung; cw, chh = W / z, H / z; x0, y0 = (W - cw) / 2, (H - chh) / 2
        return np.asarray(khung[k].transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + chh), Image.BICUBIC)).astype(np.float32)
    for n in range(n_ra):
        t = n / FPS; i = min(int(t / dai_khung), len(khung) - 1); tt = t - i * dai_khung
        f = phong_nhe(i, tt)
        # chuyển cảnh quanh vạch phách gần nhất (cuối khung i hoặc đầu khung i)
        cat = None
        if i + 1 < len(khung) and dai_khung - tt < T / 2: cat = (i, i + 1, (T / 2 - (dai_khung - tt)) / T)       # nửa đầu
        elif i > 0 and tt < T / 2: cat = (i - 1, i, 0.5 + tt / T)                                                 # nửa sau
        if cat:
            a_i, b_i, p = cat; k_ieu = kieu[(b_i - 1) % len(kieu)]
            fa = phong_nhe(a_i, dai_khung - (T / 2 - (p * T if p < 0.5 else 0))) if a_i != i else f
            fb = phong_nhe(b_i, max(0.0, tt if b_i == i else 0.0)) if b_i != i else f
            if k_ieu == "vet-sang":
                xb = p * (W + 200) - 100; tron = (xs < xb).astype(np.float32)
                f = np.clip(fa * (1 - tron) + fb * tron + np.exp(-((xs - xb) / 45.0) ** 2) * 230, 0, 255)
            elif k_ieu == "truot":  # ảnh mới đẩy ảnh cũ sang trái, dịu đầu dịu cuối
                q = 0.5 - 0.5 * np.cos(np.pi * p); dx = int(round(q * W))
                f = np.concatenate([fa[:, dx:], fb[:, :dx]], axis=1) if 0 < dx < W else (fa if dx <= 0 else fb)
            elif k_ieu == "loe-sang":
                w = max(0.0, 1 - abs(p - 0.5) / 0.17); nen = fa if p < 0.5 else fb
                f = np.clip(nen * (1 - 0.7 * w) + 255 * 0.7 * w, 0, 255)
            elif k_ieu == "cat":
                f = fa if p < 0.5 else fb
        if t > tong - MO_HINH: f = f * max(0.0, (tong - t) / MO_HINH)  # mờ hình về đen ở cuối
        enc.stdin.write(f.astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    mo = 1.2
    # tua -ss SỚM 0,5 giây rồi atrim bỏ 0,5 giây đầu: giữ đúng pha như can_pha đo (atrim từ 0 lệch ~35 ms vì độ trễ mồi m4a),
  
    som = min(0.5, kh["nhac_tu"]); dai_goc = tong / GIAN
    gian = f"atempo={1 / GIAN:.6f}," if GIAN != 1 else ""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tam), "-ss", f"{kh['nhac_tu'] - som:.3f}", "-t", f"{dai_goc + som + 0.5:.3f}", "-i", kh["nhac"],
                    "-map", "0:v", "-map", "1:a", "-af", f"atrim=start={som:.4f}:duration={dai_goc + 0.2:.4f},asetpts=PTS-STARTPTS,{gian}atrim=duration={tong:.4f},aresample=192000,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit={kh.get('gioi_han_dinh', 0.70)}:level=false:latency=true,aresample=48000,afade=t=in:d=0.04,afade=t=out:st={tong - mo:.3f}:d={mo}",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(ra)], check=True)
    tam.unlink(missing_ok=True)
    print("Mốc đổi khung (giây, phải trùng phách):", " ".join(f"{(i + 1) * dai_khung:.3f}" for i in range(len(khung) - 1)))
    print(f"Xong {ra}")


def chon_doan(nhac, nhac_tu_goi_y, P, n_khung, K):
    """Quét các mốc đầu ô nhịp (cách nhau 4 phách) trong bài; chấm mỗi mốc bằng tiếng trống trầm YẾU NHẤT ở các chỗ đổi khung
    (onset dải < 150 Hz trong ±30 ms). Lấy mốc có điểm cao nhất, ưu tiên gần đoạn gợi ý."""
    sr = 8000
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", nhac, "-af", "lowpass=f=150", "-ac", "1", "-ar", str(sr),
                                      "-f", "s16le", "-"], capture_output=True, timeout=180).stdout, np.int16).astype(float)
    hop = 40; n = len(x) // hop; fr = sr / hop
    e = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)); o = np.maximum(np.diff(e, prepend=e[0]), 0); o = (o - o.mean()) / (o.std() + 1e-9)
    dai = len(x) / sr; can = n_khung * K * P
    pha = nhac_tu_goi_y % (4 * P)
    best = (-9, nhac_tu_goi_y)
    s0 = pha
    while s0 + can + 1 < dai:
        moc = [s0 + j * K * P for j in range(0, n_khung)]
        d = min(o[max(0, int((m - 0.03) * fr)):int((m + 0.03) * fr) + 1].max() for m in moc)
        d -= 0.002 * abs(s0 - nhac_tu_goi_y)  # hơi ưu tiên gần gợi ý
        if d > best[0]: best = (d, s0)
        s0 += 4 * P
    return best[1], best[0]

if __name__ == "__main__":
    main()
