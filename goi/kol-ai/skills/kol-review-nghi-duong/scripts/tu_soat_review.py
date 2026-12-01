"""MÁY TỰ SOI sau dựng — video review điểm du lịch / địa danh / khu nghỉ.

  tu_soat_review.py <thư mục video> [--ke-hoach ke-hoach.json] [--video tệp.mp4] [--video-json video.json] [--chi C10,A10,...] [--loi loi.json]

`dung_video.py` dựng xong LUÔN gọi máy này (không có cờ bỏ qua). Đọc `ra` trong ke-hoach (hoặc --video), soi các lỗi LẶP
mà người chấm hay bắt (mã theo references/bang-kiem.md mục "Mã máy tự soi"):
  C10 ⛔ đuôi sau chữ cuối ≥ 0,3 s (năng lượng 20 ms); cụm phụ đề cuối không vượt video
  A10 ⛔ −14 ±1 LUFS, true peak ≤ −1,0 dBTP; (cảnh báo) nhạc thấp hơn giọng ≥ 10 dB ở khe chỉ có nhạc tệ nhất (≥ 0,25 s)
  B6  ⛔ mắt nhắm quanh MỌI điểm cắt thật (±0,25 s): độ mở mắt (EAR, MediaPipe Face Landmarker) < 55 % mặt chuẩn KOL
  B6b ⛔ lim dim: 3 khung đầu sau mọi cắt (mặt vừa hiện) EAR < 60 % mặt chuẩn
  C8  ⛔ ô ảnh góc phải ở đoạn ĐẦU khối
  A4  ⛔ cắt mất chữ: mép đoạn (đổi clip / nhảy trong clip / đầu-cuối bài) rơi vào chỗ đang có tiếng (> −28 dB) mà chữ bị cụt
  C3  ⛔ thẻ kết không chồng thời gian với thẻ nhấn ý / ô ảnh; cỡ khung không đổi trong lúc hiện thẻ kết
  C6  ⛔ cú toàn thân (video_phu có "-tt-") sau toc_do ≥ 1,2 s; (cảnh báo) cú bất kỳ < 1,0 s
  C1  ⛔ lời cảnh có công trình (nhà thờ, tháp, cầu, chùa, đền, phủ, miếu, văn miếu, nhà hát, bảo tàng, cổng, tượng…) mà video.json
         thiếu "moc" (cảnh chỉ nhắc tên thì "khong_moc": "<lý do>"); KHÔNG bắt tên hồ/sông/núi (chủ đề cả bài)
  A2  ⛔ Whisper từng clip nói ở ĐOẠN DÙNG so loi.json: khớp < 90 % hoặc chữ lặp liền nhau
  A9  ⛔ mọi nửa câu nói sự thật (con số, giờ, giá, công trình, tên riêng) có cụm chữ trong nguon.md
  C4  ⛔ cú toàn thân nối sang cú trung cùng khối phải CÙNG nền (ORB ≥ 30 điểm khớp) — không "nhảy địa điểm"
  B2b ⛔ 2 giây đầu không trừng mắt / nhìn chằm chằm (EAR ≥ 112 % mặt chuẩn hoặc eyeWide ≥ 0,15 ở ≥ 2 khung)
  B2/B3/B5 ⛔ đo lại bằng soi_clip_tai trên ĐOẠN DÙNG: mắt/mày móc câu, mũ đổi trong cú, son lệch mặt chuẩn
  B1     danh tính KOL: máy KHÔNG đo → agent soi mặt so tờ khoa_mat.py clip bằng mắt
  A3     vùng miền giọng: máy KHÔNG đo → nhắc nghe tai (phieu/vN-nghe-tai.md), người giám sát không cho ĐẠT khi thiếu phiếu nghe
Cần: numpy, faster-whisper, mediapipe + assets/models/face_landmarker.task. Thiếu mediapipe → B6 là LỖI CHẶN (chưa kiểm được).
In bảng mã | KẾT QUẢ | giây | lý do. Mã thoát 1 nếu có LỖI CHẶN. Phiếu JSON ghi vào <thư mục video>/_tam/tu-soat/.
Bản nghe Whisper được lưu theo tệp clip → lần sau nhanh. Máy yếu: đặt RV_WHISPER=small (nhanh hơn, kém chính xác hơn).
"""
import argparse, difflib, hashlib, json, math, os, re, subprocess, sys, time
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chung import doc_json, GOC, MO_HINH_LM, duong_mat_chuan, thu_muc_tam, mo_hinh_whisper, WHISPER

FPS = 24
W_SOI, H_SOI = 720, 1280
TAM_SOAT = None          # đặt trong main(): <thư mục video>/_tam/tu-soat
NGUONG_EAR = 0.55        # < 55 % EAR mặt mở chuẩn = nhắm
NGUONG_LIM = 0.60        # B6b: 3 khung đầu sau cắt < 60 % = lim dim
DUOI_TOI_THIEU = 0.30
NGUONG_TIENG = -28.0     # A4: > −28 dBFS (đã bù −16 LUFS) = đang có tiếng
LOI_P = "loi.json"       # --loi (thử bản lời cũ)
# Cảnh nhắc tên CÔNG TRÌNH thì phải có "moc". KHÔNG bắt cảnh quan tự nhiên / tên vùng ("hồ", "Hồ Tây", "sông", "núi",
# "biển"…): thường là CHỦ ĐỀ cả bài, không phải công trình riêng của một cảnh. Công trình NẰM trên hồ (Tháp Rùa, cầu Thê Húc,
# phủ Tây Hồ…) vẫn bị bắt nhờ chính chữ "tháp", "cầu", "phủ". Cảnh chỉ nhắc tên công trình mà không đứng trước nó: "khong_moc".
CONG_TRINH = ["nhà thờ", "thánh đường", "tháp", "cầu", "chùa", "đền", "đình", "tượng", "lăng", "cổng", "nhà hát",
              "thành cổ", "cột cờ", "dinh", "phủ", "miếu", "văn miếu", "bảo tàng",
              "quốc tử giám", "khuê văn các", "gác", "giếng", "bia", "môn", "hoàng thành", "nhà tù", "nhà cổ"]
KHONG_PHAI = ["yêu cầu", "nhu cầu", "toàn cầu", "địa cầu", "cầu thủ", "cầu nguyện", "cầu kỳ", "cầu lông", "cầu cứu",
              "tượng tượng", "tưởng tượng", "ấn tượng", "hiện tượng", "đối tượng", "biểu tượng", "đền bù", "đình đám",
              "gia đình", "triều đình", "dinh dưỡng", "cổng thông tin", "lăng xê", "tháp tùng", "cầu thang", "cầu vồng",
              "chính phủ", "bao phủ", "che phủ", "phủ kín", "phủ đầy", "phủ lên", "phủ sóng", "phủ nhận", "phủ định",
              "phủ trắng", "phủ xanh", "phủ một", "phủ đầu",
              "gác lại", "canh gác", "gác chân", "gác máy", "bia hơi", "bia lạnh", "uống bia", "lon bia", "chai bia",
              "môn học", "bộ môn", "chuyên môn", "môn thi", "môn phái", "giếng trời"]

KQ = []
def ghi(ma, muc, giay="", ly_do="", chan=False):
    KQ.append({"ma": ma, "muc": muc, "giay": giay, "ly_do": ly_do, "chan": bool(chan and muc == "LỖI")})

def do_dai(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

def chuan(t):
    return re.sub(r"[^\wÀ-ỹ]", "", t.lower())

# ---------- tiếng ----------
def tieng_dbfs(p, ss=None, t=None):
    """dBFS mỗi ô 20 ms (16 kHz mono)."""
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None: cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", str(p)]
    if t is not None: cmd += ["-t", f"{t:.3f}"]
    raw = subprocess.run(cmd + ["-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768.0
    n = len(x) // 320
    if n == 0: return np.array([-120.0])
    x = x[: n * 320].reshape(n, 320)
    return 10 * np.log10((x ** 2).mean(axis=1) + 1e-12)

_GAIN = {}
def gain_clip(p):
    """Giống dung_video.lam_nen: đưa clip về −16 LUFS (kẹp −6…+12 dB)."""
    if p not in _GAIN:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
        _GAIN[p] = max(-6.0, min(12.0, -16.0 - float(m[-1]))) if m else 0.0
    return _GAIN[p]

# ---------- dòng thời gian ----------
def so_khung(dn):
    dai = round((dn["den"] - dn["tu"]) * FPS) / FPS
    giu = float(dn.get("giu", 0))
    if giu > 0: dai = round((dai + giu) * FPS) / FPS
    return round(dai * FPS)

def la_broll(dn):
    vp = str(dn.get("video_phu", ""))
    return bool(dn.get("anh_phu")) or (bool(vp) and "-tt-" not in vp)

def dong_thoi_gian(kh):
    """Mỗi đoạn: giờ bắt đầu danh nghĩa ở bản ra (khung trước đổi tốc độ / td) + loại cắt so với đoạn trước."""
    td = float(kh.get("toc_do", 1.0)); N = 0; ds = []
    md = kh.get("mo_dau")
    if md: N = round(float(md.get("dai", 0.9)) * FPS)
    truoc = None
    for i, dn in enumerate(kh["doan"]):
        z0 = float(dn.get("zoom", 1.0)); z1 = float(dn.get("zoom_cuoi", z0)); phu = (dn.get("anh_phu"), dn.get("video_phu"))
        loai = "mở đầu" if (i == 0 and md) else ("đầu" if i == 0 else None)
        if truoc is not None:
            if dn["tep"] != truoc["tep"]: loai = "khối"
            elif phu != (truoc.get("anh_phu"), truoc.get("video_phu")) or any(phu): loai = "phủ"
            elif abs(z0 - float(truoc.get("zoom_cuoi", truoc.get("zoom", 1.0)))) > 1e-3: loai = "đổi cỡ"
            elif abs(dn["tu"] - truoc["den"]) > 0.02 or float(truoc.get("giu", 0)) > 0: loai = "nhảy"
            else: loai = "liền"   # cùng clip, nối liền, cùng cỡ: không thấy cắt
        ds.append({"i": i, "dn": dn, "k0": N, "khung": so_khung(dn), "loai": loai})
        N += so_khung(dn); truoc = dn
    for x in ds:
        x["k"] = math.ceil((x["k0"] - 0.5) / td - 1e-9)   # khung đầu ở bản ra (danh nghĩa)
    return ds, N, td

def doc_hinh_xam(video):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"],
                       capture_output=True)
    f = np.frombuffer(r.stdout, np.uint8)
    return f[: f.size // (90 * 160) * 90 * 160].reshape(-1, 160, 90).astype(np.float32)

def khop_cat_that(ds, video):
    """Dò cắt THẬT trên bản ra (bỏ dải phụ đề/nhãn: lấy 15–68 % chiều cao), khớp mỗi mốc trong [k−3, k+8]."""
    f = doc_hinh_xam(video)
    tong = len(f)
    if tong < 3: return tong
    dif = np.abs(np.diff(f[:, 24:109, :], axis=0)).mean(axis=(1, 2))
    nguong = max(6.0, 4 * float(np.median(dif)))
    for x in ds:
        x["k_that"] = x["k"]
        if x["loai"] in ("liền", "đầu"): continue
        a, b = max(1, x["k"] - 3), min(len(dif), x["k"] + 8)
        if b > a:
            j = a + int(np.argmax(dif[a - 1:b - 1]))
            if dif[j - 1] > nguong: x["k_that"] = j
    for n, x in enumerate(ds):
        x["k_het"] = ds[n + 1]["k_that"] if n + 1 < len(ds) else tong
    return tong

# ---------- C6, C8 ----------
def kiem_c6(ds, td):
    loi, canh = [], []
    for x in ds:
        dn = x["dn"]; dai = (round((dn["den"] - dn["tu"]) * FPS) / FPS + float(dn.get("giu", 0))) / td
        g = f'{x["k_that"] / FPS:.2f}'
        if "-tt-" in str(dn.get("video_phu", "")) and dai < 1.2 - 1e-6:
            loi.append(f'{g} s đoạn {x["i"] + 1} {dn["video_phu"]} dài {dai:.2f} s < 1,2 s (tăng den hoặc lùi tu thêm {(1.2 - dai) * td + 0.02:.2f} s gốc)')
    # cú thấy được (gộp các đoạn "liền") < 1,0 s
    cu = []
    for x in ds:
        if x["loai"] == "liền" and cu: cu[-1][1] = x["k_het"]
        else: cu.append([x["k_that"], x["k_het"], x])
    for a, b, x in cu:
        if (b - a) / FPS < 1.0 - 1e-6 and "-tt-" not in str(x["dn"].get("video_phu", "")):
            canh.append(f'{a / FPS:.2f} s cú đoạn {x["i"] + 1} chỉ {(b - a) / FPS:.2f} s')
    if loi: ghi("C6", "LỖI", "; ".join(l.split(" ")[0] for l in loi), " | ".join(loi), chan=True)
    else: ghi("C6", "ĐẠT", "", "mọi cú toàn thân ≥ 1,2 s sau toc_do")
    if canh: ghi("C6", "CẢNH BÁO", "", "cú < 1,0 s: " + " | ".join(canh))

def kiem_c8(ds):
    khoi = []
    for x in ds:
        if not khoi or x["dn"]["tep"] != khoi[-1][0]["dn"]["tep"]: khoi.append([x])
        else: khoi[-1].append(x)
    sai = []
    for k in khoi:
        for j, x in enumerate(k):
            if x["dn"].get("o_anh") and j > 0:
                sai.append(f'khối {k[0]["dn"]["tep"]}: ô ảnh ở đoạn thứ {j + 1} của khối ({x["k_that"] / FPS:.2f} s), phải ở đoạn đầu ({k[0]["k_that"] / FPS:.2f} s)')
    if sai: ghi("C8", "LỖI", ", ".join(s.split("(")[1].split(" s)")[0] for s in sai), " | ".join(sai) + " — dời o_anh lên đoạn đầu khối (cú toàn/cú đầu)", chan=True)
    else: ghi("C8", "ĐẠT", "", "ô ảnh (nếu có) nằm ở đoạn đầu khối")

# ---------- C1 ----------
def cong_trinh_trong(loi):
    t = " " + loi.lower() + " "
    for k in KHONG_PHAI: t = t.replace(k, " ")
    thay = [w for w in CONG_TRINH if re.search(rf"(?<![\wÀ-ỹ]){w}(?![\wÀ-ỹ])", t)]
    return [w for w in thay if not any(w != x and w in x for x in thay)]   # "văn miếu" đã có thì bỏ "miếu"

def thieu_moc(lj, vj):
    """[(id, [công trình])] cảnh có công trình trong lời mà video.json thiếu 'moc' (hoặc thiếu ảnh mốc). Dùng chung với viet_lenh.
    Cảnh CHỈ NHẮC TÊN (không đứng trước công trình, vd kêu gọi "góc nào của Hồ Tây") khai "khong_moc": "<lý do>" → bỏ qua."""
    canh_v = {c["id"]: c for c in vj.get("canh", [])}
    ra = []
    for c in lj.get("canh", []):
        ct = cong_trinh_trong(c.get("loi", ""))
        if not ct: continue
        v = canh_v.get(c["id"], {})
        if str(v.get("khong_moc", "")).strip(): continue
        m = v.get("moc")
        if not m or m not in vj.get("anh_moc", {}): ra.append((c["id"], ct))
    return ra

def kiem_c1(d, vj_p):
    if not (d / LOI_P).exists() or not vj_p.exists():
        ghi("C1", "CẢNH BÁO", "", f"thiếu {LOI_P} hoặc {vj_p.name} — chưa kiểm"); return
    t = thieu_moc(doc_json(d / LOI_P), doc_json(vj_p))
    if t: ghi("C1", "LỖI", "", "; ".join(f'{i} nói "{", ".join(ct)}" nhưng {vj_p.name} thiếu "moc" + anh_moc' for i, ct in t), chan=True)
    else: ghi("C1", "ĐẠT", "", "mọi cảnh có công trình đều có moc")

# ---------- tiếng giọng trên dòng thời gian bản ra ----------
def giong_tu_clip(d, kh, ds, td, tong_o):
    """Dựng lại đường giọng (dBFS/20 ms, đã bù −16 LUFS như lam_nen) theo giờ bản ra, từ clip gốc."""
    n_o = int(tong_o / 0.02) + 50
    g = np.full(n_o, -120.0)
    for x in ds:
        dn = x["dn"]; p = d / dn["tep"]; dai_src = round((dn["den"] - dn["tu"]) * FPS) / FPS
        s = tieng_dbfs(p, dn["tu"], dai_src) + gain_clip(p)
        o0 = x["k_that"] / FPS
        m = int(dai_src / td / 0.02)
        for j in range(m):
            si = int(j * td)
            oi = int(o0 / 0.02) + j
            if si < len(s) and oi < n_o: g[oi] = s[si]
    return g

def nen_thuoc_ban(d, video):
    nen = d / "nen.mp4"
    if not nen.exists(): return None
    if nen.stat().st_mtime > video.stat().st_mtime + 1: return None   # nen dựng SAU bản này → của bản khác
    if abs(do_dai(nen) - do_dai(video)) > 0.4: return None
    return nen

def kiem_c10(d, kh, ds, td, video, dur, nen):
    x = ds[-1]; dn = x["dn"]; p = d / dn["tep"]
    dai_src = round((dn["den"] - dn["tu"]) * FPS) / FPS
    s = tieng_dbfs(p, dn["tu"], dai_src + 0.02) + gain_clip(p)
    s = s[: int(dai_src / 0.02)]
    co = np.where(s >= -30)[0]
    nguon = "clip gốc đoạn cuối"
    if len(co):
        t_cuoi_src = (co[-1] + 1) * 0.02
        duoi = (dai_src - t_cuoi_src + float(dn.get("giu", 0))) / td
        cuoi_o = dur - duoi
    else:
        duoi, cuoi_o = None, None
    if nen is not None:
        gn = tieng_dbfs(nen)
        co2 = np.where(gn[: int(dur / 0.02)] >= -30)[0]
        if len(co2):
            cuoi_o = (co2[-1] + 1) * 0.02; duoi = dur - cuoi_o; nguon = "nen.mp4 (tiếng giọng cùng bản)"
    if duoi is None:
        ghi("C10", "CẢNH BÁO", "", "không dò được chữ cuối"); return
    if duoi < DUOI_TOI_THIEU - 1e-6:
        ghi("C10", "LỖI", f"{cuoi_o:.2f}", f"đuôi sau chữ cuối {duoi:.2f} s < 0,3 s ({nguon}); tăng den đoạn cuối thêm ≥ {(DUOI_TOI_THIEU - duoi) * td + 0.03:.2f} s gốc hoặc thêm \"giu\"", chan=True)
    else:
        ghi("C10", "ĐẠT", f"{cuoi_o:.2f}", f"đuôi {duoi:.2f} s ({nguon})")
    pd_p = d / "phu-de.json"
    if pd_p.exists() and nen is not None and pd_p.stat().st_mtime <= video.stat().st_mtime + 1:
        pd = doc_json(pd_p); het = max(c["den"] for c in pd)
        if het > dur + 1e-3: ghi("C10", "LỖI", f"{het:.2f}", f"cụm phụ đề cuối kết thúc {het:.2f} s > video {dur:.2f} s", chan=True)
        else: ghi("C10", "ĐẠT", f"{het:.2f}", f"cụm phụ đề cuối hết {het:.2f} s ≤ video {dur:.2f} s")
    else:
        ghi("C10", "CẢNH BÁO", "", "phu-de.json không thuộc bản này (nen/phụ đề dựng sau) — chưa soát cụm phụ đề cuối")

# ---------- A10 ----------
def kiem_a10(d, kh, ds, td, video, dur, nen):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    tom = r.stderr[r.stderr.rfind("Summary:"):]
    m_i = re.search(r"I:\s+(-?[\d.]+) LUFS", tom); m_p = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf)", tom)
    I = float(m_i.group(1)) if m_i else None
    P = float(m_p.group(1)) if m_p and m_p.group(1) != "-inf" else None
    if I is None: ghi("A10", "CẢNH BÁO", "", "không đọc được ebur128")
    elif abs(I + 14) > 1.0: ghi("A10", "LỖI", "", f"độ to {I:.1f} LUFS ngoài −14 ±1", chan=True)
    else: ghi("A10", "ĐẠT", "", f"độ to {I:.1f} LUFS")
    if P is not None and P > -1.0 + 1e-9:
        ghi("A10", "LỖI", "", f"true peak {P:.1f} dBTP > −1,0 (hạ alimiter / bù xuống)", chan=True)
    elif P is not None: ghi("A10", "ĐẠT", "", f"true peak {P:.1f} dBTP")
    # nhạc dưới giọng
    if not kh.get("nhac"):
        ghi("A10", "ĐẠT", "", "không nhạc nền"); return
    if nen is not None: g = tieng_dbfs(nen); nguon = "nen.mp4"
    else: g = giong_tu_clip(d, kh, ds, td, dur); nguon = "dựng lại từ clip gốc"
    mix = tieng_dbfs(video)
    n = min(len(g), len(mix)); g, mix = g[:n], mix[:n]
    p95 = np.percentile(g[g > -100], 95) if (g > -100).any() else -20
    lang = g < p95 - 30
    bien = 5 if nen is None else 2   # dựng lại từ clip gốc lệch vài khung → bỏ mép rộng hơn
    khe, i = [], 0
    while i < n:
        if lang[i]:
            j = i
            while j < n and lang[j]: j += 1
            a, b = i + bien, j - bien
            if (b - a) * 0.02 >= 0.25 and a * 0.02 > 0.3 and b * 0.02 < dur - 1.0:
                khe.append((a, b, float(np.median(mix[a:b]))))   # trung vị: mép chữ lọt vào khe không làm sai
            i = j
        else: i += 1
    noi = g >= p95 - 12
    if not khe or not noi.any():
        ghi("A10", "CẢNH BÁO", "", f"không tìm được khe chỉ có nhạc ≥ 0,25 s ({nguon})"); return
    giong = 10 * np.log10(np.mean(10 ** (mix[noi] / 10)))
    a, b, to = max(khe, key=lambda k: k[2])
    chenh = giong - to
    if chenh < 10: ghi("A10", "CẢNH BÁO", f"{a * 0.02:.2f}–{b * 0.02:.2f}", f"nhạc chỉ thấp hơn giọng {chenh:.1f} dB ở khe tệ nhất (cần ≥ 10; {len(khe)} khe, {nguon}) — hạ nhac.db")
    else: ghi("A10", "ĐẠT", f"{a * 0.02:.2f}–{b * 0.02:.2f}", f"nhạc thấp hơn giọng {chenh:.1f} dB ở khe tệ nhất ({len(khe)} khe, {nguon})")

# ---------- B6 ----------
MAT_TRAI = (33, 160, 158, 133, 153, 144)
MAT_PHAI = (362, 385, 387, 263, 373, 380)
def _ear(lm, w, h):
    def e(ix):
        p = [np.array([lm[k].x * w, lm[k].y * h]) for k in ix]
        return (np.linalg.norm(p[1] - p[5]) + np.linalg.norm(p[2] - p[4])) / (2 * np.linalg.norm(p[0] - p[3]) + 1e-6)
    return (e(MAT_TRAI) + e(MAT_PHAI)) / 2

class DoMat:
    def __init__(self):
        import mediapipe as mp
        self.mp = mp
        mh = MO_HINH_LM if MO_HINH_LM.exists() else None
        if mh is None: raise RuntimeError("thiếu assets/models/face_landmarker.task (cài lại gói)")
        opt = mp.tasks.vision.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_buffer=mh.read_bytes()),
                                                    num_faces=1, min_face_detection_confidence=0.5)
        self.lm = mp.tasks.vision.FaceLandmarker.create_from_options(opt)
    def ear(self, rgb):
        """(EAR, bề rộng mặt px) hoặc None nếu không thấy mặt."""
        h, w = rgb.shape[:2]
        r = self.lm.detect(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
        if not r.face_landmarks: return None
        lm = r.face_landmarks[0]
        xs = [p.x for p in lm]
        return _ear(lm, w, h), (max(xs) - min(xs)) * w

def doc_khung_can(video, can):
    can = sorted(set(can)); ra = {}
    if not can: return ra
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"scale={W_SOI}:{H_SOI}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    kich = W_SOI * H_SOI * 3; n = 0; cuoi = can[-1]; s = set(can)
    while n <= cuoi:
        b = p.stdout.read(kich)
        if len(b) < kich: break
        if n in s: ra[n] = np.frombuffer(b, np.uint8).reshape(H_SOI, W_SOI, 3).copy()
        n += 1
    p.stdout.close(); p.kill(); p.wait()
    return ra

def kiem_b6(d, kh, ds, td, video, tong):
    try:
        dm = DoMat()
    except Exception as e:
        ghi("B6", "LỖI", "", f"CHƯA KIỂM ĐƯỢC: không nạp được mediapipe Face Landmarker ({e}) — chạy kiem_may.py (cài mediapipe) rồi dựng lại", chan=True); return
    from chung import doc_anh_cv
    import cv2
    mc = duong_mat_chuan(d)
    ref = doc_anh_cv(mc) if mc is not None and mc.exists() else None
    r0 = dm.ear(cv2.cvtColor(ref, cv2.COLOR_BGR2RGB)) if ref is not None else None
    if r0 is None:
        ghi("B6", "LỖI", "", f"CHƯA KIỂM ĐƯỢC: không đo được độ mở mắt ở mặt chuẩn KOL ({mc or 'chưa có kol/mat-chuan.png'}) — cần ảnh chính diện, mắt mở", chan=True); return
    ear0 = r0[0]
    LECH = [-6, -3, -1, 0, 1, 2, 3, 6]   # khung: ±0,25 s / ±0,125 s / sát cắt; 0–2 = 3 khung đầu sau cắt (B6b)
    cat = [x for x in ds if x["loai"] not in ("liền", "đầu", "mở đầu")]
    theo_k = {}
    for n, x in enumerate(ds):
        for k in range(x["k_that"], x["k_het"]): theo_k[k] = n
    can = [x["k_that"] + l for x in cat for l in LECH if 0 <= x["k_that"] + l < tong]
    khung = doc_khung_can(video, can)
    loi, so_do, bo, lim = [], 0, 0, []
    for x in cat:
        k = x["k_that"]; nhom = []
        for l in LECH:
            kk = k + l
            if kk not in khung or kk not in theo_k: continue
            dx = ds[theo_k[kk]]; dn = dx["dn"]
            if la_broll(dn): bo += 1; continue
            r = dm.ear(khung[kk])
            if r is None or r[1] < 0.08 * W_SOI: bo += 1; continue
            so_do += 1; ti = r[0] / ear0
            if 0 <= l <= 2 and NGUONG_EAR <= ti < NGUONG_LIM:   # B6b: lim dim ở 3 khung đầu sau cắt (hay gặp ngay sau b-roll)
                lim.append((kk / FPS, f'{kk / FPS:.2f} s (khung {l + 1} sau cắt {x["loai"]} {k / FPS:.2f} s): lim dim {ti:.0%} < {NGUONG_LIM:.0%} — đoạn {theo_k[kk] + 1} {dn["tep"]} tu {dn["tu"]:.2f} → {dn["tu"] + 0.15:.2f}'))
            if ti < NGUONG_EAR:
                t_src = dn["tu"] + (kk - dx["k_that"]) / FPS * td
                nhom.append((kk, ti, theo_k[kk], t_src))
        if nhom:
            kk, ti, ni, t_src = min(nhom, key=lambda z: z[1])
            dn = ds[ni]["dn"]; ben = "TRƯỚC" if kk < k else "SAU"
            if ben == "TRƯỚC":
                goi_y = f'đoạn {ni + 1} {dn["tep"]}: den {dn["den"]:.2f} → {dn["den"] - 0.2:.2f} (cắt trước lúc nhắm, giây gốc {t_src:.2f})'
            else:
                goi_y = f'đoạn {ni + 1} {dn["tep"]}: tu {dn["tu"]:.2f} → {dn["tu"] + 0.2:.2f} (vào sau lúc nhắm, giây gốc {t_src:.2f})'
            if x["loai"] in ("đổi cỡ", "phủ") and ni > 0 and ds[ni - 1]["dn"]["tep"] == dn["tep"] and abs(ds[ni - 1]["dn"]["den"] - ds[x["i"]]["dn"]["tu"]) < 0.02:
                goi_y += f'; hoặc dời cả điểm cắt (den đoạn {x["i"]} = tu đoạn {x["i"] + 1}) ±0,2'
            loi.append((k / FPS, f'{k / FPS:.2f} s ({x["loai"]}): mắt nhắm phía {ben} cắt, EAR {ti:.0%} mặt mở (khung {kk / FPS:.2f} s) — {goi_y}'))
    if loi:
        ghi("B6", "LỖI", ", ".join(f"{g:.2f}" for g, _ in loi), " | ".join(t for _, t in loi) + f" [EAR chuẩn {ear0:.3f}, đo {so_do} khung, bỏ {bo} khung b-roll/không mặt]", chan=True)
    else:
        ghi("B6", "ĐẠT", "", f"{len(cat)} điểm cắt, đo {so_do} khung có mặt, không khung nào < {NGUONG_EAR:.0%} EAR mặt mở (EAR chuẩn {ear0:.3f}); bỏ {bo} khung b-roll/không mặt")
    if lim: ghi("B6b", "LỖI", ", ".join(f"{g:.2f}" for g, _ in lim), " | ".join(t for _, t in lim), chan=True)
    else: ghi("B6b", "ĐẠT", "", f"3 khung đầu sau mọi cắt mở mắt ≥ {NGUONG_LIM:.0%} mặt chuẩn")

# ---------- A2 ----------
_M = {}
def mo_hinh():
    """Whisper: có card NVIDIA thì large-v3 trên card, không thì medium trên CPU (chung.mo_hinh_whisper); nạp một lần cho A2/A4/C3."""
    if "m" not in _M:
        _M["m"] = mo_hinh_whisper()
    return _M["m"]

def nghe_clip(m, p):
    st = p.stat(); khoa = hashlib.md5(f"{p.resolve()}|{st.st_size}|{st.st_mtime_ns}|{WHISPER or 'tu-chon'}".encode()).hexdigest()
    c = TAM_SOAT / "cache" / f"whisper-{khoa}.json"
    if c.exists(): return json.loads(c.read_text(encoding="utf-8"))
    seg, _ = m().transcribe(str(p), language="vi", word_timestamps=True, beam_size=5)
    ws = [[x.word.strip(), float(x.start), float(x.end)] for s in seg for x in s.words if chuan(x.word)]
    c.parent.mkdir(parents=True, exist_ok=True); c.write_text(json.dumps(ws, ensure_ascii=False), encoding="utf-8")
    return ws

def kiem_a2(d, kh, ds, td):
    if not (d / LOI_P).exists():
        ghi("A2", "CẢNH BÁO", "", f"thiếu {LOI_P} — chưa kiểm"); return
    lj = doc_json(d / LOI_P); loi = {c["id"]: c["loi"] for c in lj["canh"]}
    canh = {}   # id → [(x, tep)]
    for x in ds:
        mt = re.match(r"(c\d+)", Path(x["dn"]["tep"]).stem)
        if mt: canh.setdefault(mt.group(1), []).append(x)
    loi_ra, ok = [], []
    for cid, xs in canh.items():
        if cid not in loi: loi_ra.append(f"{cid}: không có trong loi.json"); continue
        nghe = {}
        chon = {}   # (tep, chỉ số chữ) → (độ phủ, x)
        for x in xs:
            dn = x["dn"]; tep = dn["tep"]
            if tep not in nghe: nghe[tep] = nghe_clip(mo_hinh, d / tep)
            den_that = dn["tu"] + round((dn["den"] - dn["tu"]) * FPS) / FPS
            for j, (w, a, b) in enumerate(nghe[tep]):
                phu = min(b, den_that) - max(a, dn["tu"])
                if phu >= 0.15 or (b > a and phu >= 0.5 * (b - a)):
                    if (tep, j) not in chon or phu > chon[(tep, j)][0]: chon[(tep, j)] = (phu, x)
        thu_tu = {id(x): n for n, x in enumerate(xs)}
        cac = sorted(chon.items(), key=lambda kv: (thu_tu[id(kv[1][1])], nghe[kv[0][0]][kv[0][1]][1]))
        chu = [(chuan(nghe[t][j][0]), nghe[t][j], v[1]) for (t, j), v in cac]
        goc = [chuan(w) for w in loi[cid].split() if chuan(w)]
        nghe_ds = [c for c, _, _ in chu]
        sm = difflib.SequenceMatcher(a=goc, b=nghe_ds, autojunk=False); ti = sm.ratio()
        thieu = [" ".join(goc[i1:i2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ("delete", "replace")]
        thua = [" ".join(nghe_ds[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ("insert", "replace")]
        doi_goc = {(goc[i], goc[i + 1]) for i in range(len(goc) - 1) if goc[i] == goc[i + 1]}
        lap = []
        for i in range(1, len(chu)):
            if chu[i][0] == chu[i - 1][0] and (chu[i][0], chu[i][0]) not in doi_goc:
                w, a, b = chu[i][1]; x = chu[i][2]
                t_o = x["k_that"] / FPS + (a - x["dn"]["tu"]) / td
                lap.append(f'"{chu[i][0]} {chu[i][0]}" ~{t_o:.2f} s')
        g = f'{xs[0]["k_that"] / FPS:.2f}'
        if ti < 0.90 or lap:
            ly = f"{cid}: khớp {ti:.0%}" + (f"; thiếu/sai: {', '.join(thieu)[:120]}" if thieu else "") + (f"; nghe thừa: {', '.join(thua)[:80]}" if thua else "") + (f"; LẶP {', '.join(lap)}" if lap else "")
            loi_ra.append((g, ly))
        else:
            ok.append(f"{cid} {ti:.0%}")
    loi_ra = [l if isinstance(l, tuple) else ("", l) for l in loi_ra]
    if loi_ra: ghi("A2", "LỖI", ", ".join(g for g, _ in loi_ra if g), " | ".join(l for _, l in loi_ra) + (f" (đạt: {', '.join(ok)})" if ok else ""), chan=True)
    else: ghi("A2", "ĐẠT", "", "khớp ≥ 90 %, không lặp: " + ", ".join(ok))

# ---------- tiếng giọng của bản (dùng cho C3) ----------
def tieng_ban(d, kh, ds, td, nen):
    """wav 16 kHz mono tiếng GIỌNG theo dòng thời gian bản ra: tách từ nen.mp4 nếu cùng bản; không thì dựng lại từ clip gốc
    (cắt đúng tu/den từng đoạn, bù −16 LUFS như lam_nen, đặt theo khung, rồi atempo toc_do như nen)."""
    import wave
    (TAM_SOAT / "a3").mkdir(parents=True, exist_ok=True)
    if nen is not None:
        st = nen.stat(); khoa = hashlib.md5(f"{nen.resolve()}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest()[:16]
        ra = TAM_SOAT / "a3" / f"nen-{khoa}.wav"
        if not ra.exists():
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(nen), "-vn", "-ac", "1", "-ar", "16000", str(ra)], check=True)
        return ra, "nen.mp4 (cùng bản)"
    vao = json.dumps([[dn["tep"], dn["tu"], dn["den"], dn.get("giu", 0), (d / dn["tep"]).stat().st_mtime_ns] for dn in kh["doan"]]) \
        + f"|{td}|{kh.get('mo_dau')}"
    khoa = hashlib.md5(vao.encode()).hexdigest()[:16]
    ra = TAM_SOAT / "a3" / f"dung-lai-{khoa}.wav"
    if ra.exists(): return ra, "dựng lại từ clip gốc"
    tong = ds[-1]["k0"] + ds[-1]["khung"]
    y = np.zeros(int(tong / FPS * 16000) + 1600, np.float32)
    for x in ds:
        dn = x["dn"]; p = d / dn["tep"]; dai_src = round((dn["den"] - dn["tu"]) * FPS) / FPS
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{dn['tu']:.3f}", "-t", f"{dai_src:.3f}", "-i", str(p), "-vn", "-ac", "1",
                              "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
        s = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0 * (10 ** (gain_clip(p) / 20))
        a = int(x["k0"] / FPS * 16000); s = s[: len(y) - a]; y[a:a + len(s)] = s
    tho = ra.with_name(ra.stem + "-tho.wav")
    with wave.open(str(tho), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    loc = ["-af", f"atempo={td}"] if abs(td - 1) > 1e-3 else []
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tho), *loc, "-ac", "1", "-ar", "16000", str(ra)], check=True)
    return ra, "dựng lại từ clip gốc"

def nghe_wav(p):
    """Whisper có mốc từng chữ trên tệp tiếng; cache theo nội dung."""
    khoa = hashlib.md5(p.read_bytes()).hexdigest()
    c = TAM_SOAT / "cache" / f"whisper-wav-{khoa}.json"
    if c.exists(): return json.loads(c.read_text(encoding="utf-8"))
    seg, _ = mo_hinh().transcribe(str(p), language="vi", word_timestamps=True, beam_size=5)
    ws = [[x.word.strip(), float(x.start), float(x.end)] for s in seg for x in s.words if chuan(x.word)]
    c.parent.mkdir(parents=True, exist_ok=True); c.write_text(json.dumps(ws, ensure_ascii=False), encoding="utf-8")
    return ws

def thu_tu_canh(ds):
    ra = []
    for x in ds:
        m = re.match(r"(c\d+)", Path(x["dn"]["tep"]).stem)
        if m and m.group(1) not in ra: ra.append(m.group(1))
    return ra

def nua_cau(loi):
    """Cắt lời ở , . ? ! ; … → [(chữ gốc, [token chuẩn])]."""
    ra = []
    for m in re.finditer(r"[^,.?!;…]+[,.?!;…]*", loi):
        s = m.group(0).strip(); tk = [chuan(w) for w in s.split() if chuan(w)]
        if tk: ra.append((s, tk))
    return ra

# ---------- A3 vùng miền: máy không đo, nhắc nghe tai ----------
def kiem_a3(d, video):
    """Máy không đo được vùng miền giọng → chỉ nhắc; người giám sát đòi phiếu nghe tai trước khi cho ĐẠT."""
    ds = sorted((d / "phieu").glob("*nghe-tai*.md")) if (d / "phieu").exists() else []
    moi = [p for p in ds if p.stat().st_mtime >= video.stat().st_mtime - 1]
    if moi:
        ghi("A3", "ĐẠT", "", f"có phiếu nghe tai {moi[-1].name} (ghi sau bản dựng này) — người giám sát đọc kết quả trong phiếu")
    else:
        ghi("A3", "CẢNH BÁO", "", f"máy KHÔNG đo vùng miền: nghe tai từng clip + thành phẩm, ghi phieu/vN-nghe-tai.md (bang-kiem.md mục E) trước khi giao")

# ---------- A4 cắt mất chữ ----------
_TIENG = {}
def tieng_ca_clip(p):
    if p not in _TIENG: _TIENG[p] = tieng_dbfs(p) + gain_clip(p)
    return _TIENG[p]

def kiem_a4(d, kh, ds, td):
    """Mỗi mép đoạn ở điểm cắt khối (đổi tệp) / nhảy trong cùng clip / đầu-cuối bài: ô 20 ms sát mép phía GIỮ và 60 ms
    phía BỎ đều > −28 dB (đang có tiếng) + chữ Whisper cụt (vắt qua mép; riêng mép ĐẦU: Whisper đặt đầu chữ ≤ 0,15 s sau mép) → CHẶN.
    Đã thử trên bản lỗi thật: cắt mất chữ đầu câu → bắt; cố ý bỏ nửa câu sau → không chặn nhầm."""
    mep = []   # (x, "đầu"/"cuối", giây gốc)
    het = lambda dn: dn["tu"] + round((dn["den"] - dn["tu"]) * FPS) / FPS
    for n, x in enumerate(ds):
        dn = x["dn"]
        truoc = ds[n - 1]["dn"] if n else None; sau = ds[n + 1]["dn"] if n + 1 < len(ds) else None
        if truoc is None or truoc["tep"] != dn["tep"] or abs(dn["tu"] - het(truoc)) > 0.03 or float(truoc.get("giu", 0)) > 0:
            mep.append((x, "đầu", dn["tu"]))
        if sau is None or sau["tep"] != dn["tep"] or abs(sau["tu"] - het(dn)) > 0.03 or float(dn.get("giu", 0)) > 0:
            mep.append((x, "cuối", het(dn)))
    loi_ra, so = [], 0
    for x, ben, t in mep:
        dn = x["dn"]; p = d / dn["tep"]; s = tieng_ca_clip(p); i = int(round(t / 0.02))
        if i <= 0 or i >= len(s): continue
        so += 1
        if ben == "đầu": giu, bo_ = s[i], s[max(0, i - 3):i].max()
        else: giu, bo_ = s[i - 1], s[i:i + 3].max()
        if not (giu > NGUONG_TIENG and bo_ > NGUONG_TIENG): continue
        ws = nghe_clip(mo_hinh, p); cut = None
        for w, a, b in ws:
            if a < t - 0.01 and b > t + 0.01: cut = (w, a, b, "vắt qua mép"); break
        if cut is None and ben == "đầu":   # Whisper hay đặt đầu chữ trễ; phía CUỐI không suy (tiếng sau mép thường là chữ cố ý BỎ đi)
            for w, a, b in ws:
                if t < a <= t + 0.15: cut = (w, a, b, f"Whisper đặt đầu chữ {a - t:.2f} s sau mép, tiếng đã có trước mép"); break
        if cut is None: continue
        w, a, b, ly = cut
        g_o = x["k_that"] / FPS + (t - dn["tu"]) / td
        sua = f'tu {t:.2f} → ≤ {max(0, a - 0.05):.2f}' if ben == "đầu" else f'den {dn["den"]:.2f} → ≥ {b + 0.1:.2f}'
        loi_ra.append((g_o, f'{g_o:.2f} s {ben} đoạn {x["i"] + 1} {dn["tep"]} giây gốc {t:.2f}: đang có tiếng ({giu:.0f} / {bo_:.0f} dB > {NGUONG_TIENG:.0f}), '
                            f'chữ "{w}" {a:.2f}–{b:.2f} bị cụt ({ly}) — {sua}'))
    if loi_ra: ghi("A4", "LỖI", ", ".join(f"{g:.2f}" for g, _ in loi_ra), " | ".join(m for _, m in loi_ra), chan=True)
    else: ghi("A4", "ĐẠT", "", f"{so} mép đoạn (khối/nhảy/đầu-cuối) không rơi vào chữ đang nói")

# ---------- C3 thẻ kết ----------
def kiem_c3(d, kh, ds, td, video, dur, nen):
    tk = kh.get("the_ket")
    if not tk:
        ghi("C3", "ĐẠT", "", "không có thẻ kết"); return
    import dung_video as dv
    t_ket = dur - float(tk.get("dai", 2.2))
    md = kh.get("mo_dau"); t0 = float(md.get("dai", 0)) if md else 0.0
    moc = [(x["k_that"] / FPS, x["k_that"] / FPS, x["loai"]) for x in ds if x["loai"] in ("khối", "phủ", "đổi cỡ", "mở đầu")]
    moc_khoi = [t0] + [x["k_that"] / FPS for x in ds if x["loai"] == "khối"]
    pd_p = d / "phu-de.json"
    if nen is not None and pd_p.exists() and pd_p.stat().st_mtime <= video.stat().st_mtime + 1:
        pd = doc_json(pd_p); nguon = "phu-de.json"
    else:   # phụ đề không thuộc bản này → mốc chữ Whisper trên tiếng giọng của bản
        wav, _ = tieng_ban(d, kh, ds, td, nen)
        pd = [{"tu": a, "den": b, "chu": [w]} for w, a, b in nghe_wav(wav)]; nguon = "Whisper tiếng giọng của bản (phu-de.json không cùng bản)"
    ds_the = kh.get("the")
    if ds_the is None and (d / LOI_P).exists():
        ds_the = [c[k] for c in doc_json(d / LOI_P)["canh"] for k in ("the", "the2") if c.get(k)]
    chong = []
    for th in ds_the or []:
        g = th.get("tu") if "tu" in th else dv.tim_giay(pd, th["khi_noi"])
        if g is None: continue
        g, _ = dv.doi_sau_cat(g, moc)
        het = min([g + th.get("dai", 1.5)] + [m - 0.04 for m in moc_khoi if m > g + 0.3])
        if het > t_ket + 1e-3: chong.append(f'thẻ "{th["chu"]}" {g:.2f}–{het:.2f} s')
    for x in ds:
        if x["dn"].get("o_anh"):
            a = x["k_that"] / FPS; b = a + float(x["dn"].get("dai_o_anh", 1.9))
            if b > t_ket + 1e-3: chong.append(f'ô ảnh {x["dn"]["o_anh"]} {a:.2f}–{b:.2f} s')
    zoom = []
    for x in ds:
        a, b = x["k_that"] / FPS, x["k_het"] / FPS
        if b <= t_ket + 1e-3: continue
        dn = x["dn"]; z0 = float(dn.get("zoom", 1.0)); z1 = float(dn.get("zoom_cuoi", z0))
        if abs(z1 - z0) > 1e-3: zoom.append(f'đoạn {x["i"] + 1} đẩy chậm {z0}→{z1} ({a:.2f}–{b:.2f} s)')
        if x["loai"] == "đổi cỡ" and a > t_ket + 1e-3: zoom.append(f'đổi cỡ lúc {a:.2f} s')
    if chong or zoom:
        ghi("C3", "LỖI", f"{t_ket:.2f}–{dur:.2f}", f"thẻ kết {t_ket:.2f}–{dur:.2f} s" + (" chồng: " + "; ".join(chong) if chong else "")
            + (" | cỡ đổi dưới thẻ kết: " + "; ".join(zoom) if zoom else "")
            + f" — cảnh kết không thẻ nhấn ý, đoạn cuối một cỡ cố định ≥ {tk.get('dai', 2.2)} s ({nguon})", chan=True)
    else:
        ghi("C3", "ĐẠT", f"{t_ket:.2f}–{dur:.2f}", f"thẻ kết đứng một mình, cỡ không đổi ({nguon})")

# ---------- A9 nguồn: mọi ý sự thật có cụm chữ trong nguon.md ----------
DUNG_A9 = set("và với là thì mà này kia đó đây cho của các những một em anh chị nó rồi cũng đã đang sẽ được ở trong ngoài lên xuống ra vào "
              "nhá nhé đấy thôi luôn cơ chứ nữa ơi cái thật lắm nhiều hơn như ấy ạ còn".split())
TU_SU_THAT = ["phút", "giờ", "km", "mét", "độ", "nghìn", "triệu", "đồng", "giá", "vé", "miễn phí", "mở cửa", "đông", "vắng", "sớm",
              "cao nhất", "lớn nhất", "dài nhất", "đầu tiên", "duy nhất"]
SO_CHU = ["một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười", "mươi", "trăm"]

def bo_dau_a9(s):
    import unicodedata
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()

def cau_su_that(nua):
    """Lý do nửa câu là 'câu sự thật' (cần nguồn) hoặc None: con số/đo lường/giờ-giá-đông, công trình, tên riêng ≥ 2 chữ hoa liền."""
    t = " " + nua.lower() + " "
    w = re.findall(r"[\wÀ-ỹ]+", nua)
    if re.search(r"\d", nua): return "con số"
    for k in TU_SU_THAT:
        if re.search(rf"(?<![\wÀ-ỹ]){k}(?![\wÀ-ỹ])", t):
            if k in ("phút", "giờ", "km", "mét", "độ", "nghìn", "triệu", "đồng") and not any(s in w for s in SO_CHU):
                continue
            return k
    ct = cong_trinh_trong(nua)
    if ct: return ct[0]
    for i in range(1, len(w) - 1):   # bỏ chữ đầu câu
        if w[i][:1].isupper() and w[i + 1][:1].isupper(): return f"tên riêng {w[i]} {w[i + 1]}"
    return None

def kiem_a9(d, nguon_p):
    if not (d / LOI_P).exists():
        ghi("A9", "CẢNH BÁO", "", f"thiếu {LOI_P} — chưa kiểm"); return
    if not nguon_p.exists():
        ghi("A9", "LỖI", "", f"thiếu {nguon_p.name} — mọi ý sự thật phải có nguồn", chan=True); return
    ng = " " + " ".join(re.findall(r"[a-z0-9]+", bo_dau_a9(nguon_p.read_text(encoding="utf-8")))) + " "
    thieu, co = [], 0
    for c in doc_json(d / LOI_P)["canh"]:
        for s, _ in nua_cau(c.get("loi", "")):
            ly = cau_su_that(s)
            if not ly: continue
            goc = re.findall(r"[\wÀ-ỹ]+", s); w = [bo_dau_a9(x) for x in goc]
            dung = [x.lower() in DUNG_A9 for x in goc]   # so trên chữ CÓ dấu ("nhá" đệm ≠ "nhà")
            doi = [f" {w[i]} {w[i + 1]} " for i in range(len(w) - 1) if not dung[i] and not dung[i + 1]]
            if any(p in ng for p in doi): co += 1
            else: thieu.append(f'{c["id"]} "{s}" ({ly})')
    if thieu: ghi("A9", "LỖI", "", "ý sự thật không có cụm 2 chữ nào trong " + nguon_p.name + ": " + " | ".join(thieu)
                  + " — thêm dòng nguồn (trang, ngày tra) hoặc bỏ ý", chan=True)
    else: ghi("A9", "ĐẠT", "", f"{co} nửa câu sự thật đều có cụm chữ trong {nguon_p.name}")

# ---------- B2b ánh mắt 2 s đầu (mắt trừng, nhìn chằm chằm = trông 'hơi AI') ----------
NGUONG_TRUNG_EAR = 1.12    # EAR ≥ 112 % mặt chuẩn (bản bị chê trừng mắt đo 1,18–1,22; bản sửa đạt ≤ 0,97)
NGUONG_TRUNG_WIDE = 0.15   # blendshape eyeWide (bản bị chê 0,21; bản đạt ≤ 0,01)

def kiem_b2b(d, video):
    try:
        import soi_clip_tai as sc
        sc.nap_thu_vien()
        import cv2
        chuan = sc.chuan_mat(d); mp, may = sc.tao_may(True)
    except (Exception, SystemExit) as e:
        ghi("B2b", "LỖI", "", f"CHƯA KIỂM ĐƯỢC: không nạp được mediapipe / mặt chuẩn ({e}) — chạy kiem_may.py", chan=True); return
    cap = cv2.VideoCapture(str(video)); fps = cap.get(cv2.CAP_PROP_FPS) or FPS; i = 0; trung, co_mat, n = [], 0, 0
    while True:
        ok, fr = cap.read()
        if not ok or i / fps > 2.0: break
        kq = may.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(i / fps * 1000))
        dd = sc.doc_kq(kq, fr.shape[1], fr.shape[0]); n += 1
        if dd:
            co_mat += 1
            bs = {c.category_name: c.score for c in kq.face_blendshapes[0]} if kq.face_blendshapes else {}
            wide = (bs.get("eyeWideLeft", 0) + bs.get("eyeWideRight", 0)) / 2; ti = dd["ear"] / chuan["ear"]
            if ti >= NGUONG_TRUNG_EAR or wide >= NGUONG_TRUNG_WIDE: trung.append((i / fps, ti, wide))
        i += 1
    cap.release(); may.close()
    if len(trung) >= 2:
        ghi("B2b", "LỖI", ", ".join(f"{t:.2f}" for t, _, _ in trung[:6]),
            f"ánh mắt TRỪNG trong 2 s đầu ở {len(trung)} khung (EAR {max(x[1] for x in trung):.0%} mặt chuẩn, eyeWide {max(x[2] for x in trung):.2f}; "
            f"ngưỡng {NGUONG_TRUNG_EAR:.0%} / {NGUONG_TRUNG_WIDE}) — người xem thấy 'hơi AI': thay cú mở đầu bằng cú KOL chuyển động, mắt mềm", chan=True)
    else:
        ghi("B2b", "ĐẠT", "", f"2 s đầu: {co_mat}/{n} khung thấy mặt, không khung trừng (ngưỡng EAR {NGUONG_TRUNG_EAR:.0%}, eyeWide {NGUONG_TRUNG_WIDE})"
            + (" — ít khung thấy mặt (toàn thân xa), người soi xem thêm bằng mắt" if co_mat < 0.3 * max(n, 1) else ""))

# ---------- C4 cú toàn thân cùng nền cú trung (không 'nhảy địa điểm') ----------
def _vung_nen(img):
    """Mặt nạ nền: dải trên (12–28 % cao, 40–100 % ngang) + dải phải (28–70 % cao, 85–100 % ngang) — tránh người, ô ảnh trái, phụ đề."""
    import cv2
    h, w = img.shape[:2]; m = np.zeros((h, w), np.uint8)
    m[int(.12 * h):int(.28 * h), int(.40 * w):] = 255; m[int(.28 * h):int(.70 * h), int(.85 * w):] = 255
    return m

def so_nen_2(a, b):
    """(tương quan histogram HSV vùng nền, số điểm ORB khớp sau RANSAC trên nửa trên khung trừ dải giữa)."""
    import cv2
    ha, hb = [cv2.calcHist([cv2.cvtColor(x, cv2.COLOR_RGB2HSV)], [0, 1], _vung_nen(x), [30, 32], [0, 180, 0, 256]) for x in (a, b)]
    for hh in (ha, hb): cv2.normalize(hh, hh)
    corr = float(cv2.compareHist(ha, hb, cv2.HISTCMP_CORREL))
    orb = cv2.ORB_create(3000)
    def kp(x):
        g = cv2.cvtColor(x, cv2.COLOR_RGB2GRAY); h, w = g.shape; m = np.zeros_like(g)
        m[int(.08 * h):int(.62 * h), :int(.30 * w)] = 255; m[int(.08 * h):int(.62 * h), int(.70 * w):] = 255; m[int(.08 * h):int(.20 * h), :] = 255
        return orb.detectAndCompute(g, m)
    (k1, d1), (k2, d2) = kp(a), kp(b)
    if d1 is None or d2 is None or len(k1) < 8 or len(k2) < 8: return corr, 0
    mt = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(d1, d2, k=2)
    tot = [x for x, *y in mt if y and x.distance < 0.8 * y[0].distance]
    if len(tot) < 8: return corr, len(tot)
    A = np.float32([k1[x.queryIdx].pt for x in tot]); B = np.float32([k2[x.trainIdx].pt for x in tot])
    H_, ma = cv2.findHomography(A, B, cv2.RANSAC, 6.0)
    return corr, int(ma.sum()) if ma is not None else 0

NGUONG_C4_CORR = 0.30
NGUONG_C4_ORB = 30   # hiệu chuẩn trên bản lỗi thật: nền nhảy 17 điểm; 6 cú nối đạt 46–391 (màu nền không tách được: 0,51–0,88)

def kiem_c4(ds, video, tong):
    cap = []
    for n, x in enumerate(ds[:-1]):
        y = ds[n + 1]
        if "-tt-" in str(x["dn"].get("video_phu", "")) and y["dn"]["tep"] == x["dn"]["tep"] and not la_broll(y["dn"]) and not y["dn"].get("video_phu"):
            cap.append((x, y))
    if not cap:
        ghi("C4", "ĐẠT", "", "không có cú toàn thân nối thẳng sang cú trung cùng khối"); return
    can = [k for x, y in cap for k in (x["k_het"] - 2, y["k_that"] + 2) if 0 <= k < tong]
    kh_ = doc_khung_can(video, can)
    loi, dat = [], []
    for x, y in cap:
        a, b = kh_.get(x["k_het"] - 2), kh_.get(y["k_that"] + 2)
        if a is None or b is None: continue
        corr, orb_ = so_nen_2(a, b)
        mo = f'{y["k_that"] / FPS:.2f} s {x["dn"]["video_phu"]} → {y["dn"]["tep"]}: tương quan màu nền {corr:.2f}, ORB {orb_} điểm'
        if orb_ < NGUONG_C4_ORB: loi.append((y["k_that"] / FPS, mo))
        else: dat.append(mo)
    if loi: ghi("C4", "LỖI", ", ".join(f"{g:.2f}" for g, _ in loi), " | ".join(m for _, m in loi)
                + f" — nền cú toàn khác cú trung (ORB < {NGUONG_C4_ORB} điểm): tạo lại cú toàn TỪ khung đầu clip nói (viet_lenh.py tt) hoặc đổi điểm nối", chan=True)
    else: ghi("C4", "ĐẠT", "", " | ".join(dat))

# ---------- B2/B3/B5 sau dựng: đo lại bằng soi_clip_tai trên ĐOẠN DÙNG ----------
def doan_co_nguoi(d, ds, td):
    """[(x, nguồn, giây bắt đầu, độ dài, loại)] các cú THẤY KOL: clip nói không bị phủ, và cú toàn thân video_phu '-tt-'."""
    ra = []
    for x in ds:
        dn = x["dn"]; dai = round((dn["den"] - dn["tu"]) * FPS) / FPS
        vp = str(dn.get("video_phu", ""))
        if dn.get("anh_phu"): continue
        if vp and "-tt-" in vp: ra.append((x, d / vp, float(dn.get("video_phu_tu", 0)), dai, "tt"))
        elif not vp: ra.append((x, d / dn["tep"], dn["tu"], dai, "noi"))
    return ra

def kiem_b135(d, ds, td, video):
    try:
        import soi_clip_tai as sc
        sc.nap_thu_vien()
        chuan = sc.chuan_mat(d)
    except (Exception, SystemExit) as e:
        ghi("B3", "LỖI", "", f"CHƯA KIỂM ĐƯỢC B2/B3/B5: không nạp được soi_clip_tai/mediapipe/mặt chuẩn ({e}) — chạy kiem_may.py", chan=True); return
    vj = doc_json(d / "video.json") if (d / "video.json").exists() else {}
    bo_do = (vj.get("bo_do") or "").lower()
    co_mu = ("mũ" in bo_do or "nón" in bo_do) if bo_do else True
    doan = doan_co_nguoi(d, ds, td)
    thu = TAM_SOAT / "b135"; thu.mkdir(parents=True, exist_ok=True)
    b2, b3, b5, cb = [], [], [], []
    for x, src, a, dai, loai in doan:
        st = src.stat(); khoa = hashlib.md5(f"{src.resolve()}|{st.st_mtime_ns}|{a:.3f}|{dai:.3f}".encode()).hexdigest()[:10]
        p = thu / f"s{x['i'] + 1:02d}-{loai}-{khoa}.mp4"
        if not p.exists():
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{dai:.3f}", "-i", str(src), "-an",
                            "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-threads", "2", str(p)], check=True)
        g = x["k_that"] / FPS
        lb = f'{g:.2f} s đoạn {x["i"] + 1} ({x["dn"].get("video_phu") or x["dn"]["tep"]})'
        do, _ = sc.do_clip(p, chuan, kiem_mu=co_mu)
        if co_mu:
            l3, _ = sc.xu_mu(do); b3 += [f"{lb}: {l}" for l in l3]
        if loai == "noi" and g < 3.3:   # móc câu: 3 s đầu video
            l2, _, _ = sc.xu_mat_may(do, True, chuan)
            b2 += [f"{lb}: {l}" for l in l2 if "không thấy mặt" not in l]
        l5, c5, _ = sc.xu_son_hinh(do, loai, chuan)
        b5 += [f"{lb}: {l}" for l in l5]; cb += [f"{lb}: {l}" for l in c5 if "son đổi" in l or "cằm" in l]
    for ma, ds_, ten in (("B2", b2, "mắt/mày móc câu"), ("B3", b3, "mũ đổi trong cú"), ("B5", b5, "son lệch mặt chuẩn")):
        if ds_: ghi(ma, "LỖI", ", ".join(s.split(" s ")[0] for s in ds_[:6]), " | ".join(ds_), chan=True)
        else: ghi(ma, "ĐẠT", "", f"{ten}: {len(doan)} cú thấy KOL (đoạn dùng) không lỗi — soi_clip_tai")
    if cb: ghi("B5", "CẢNH BÁO", "", "người soi xem: " + " | ".join(cb[:6]))
    ghi("B1", "CẢNH BÁO", "", "danh tính KOL (cùng một người mọi cú): máy không đo → agent nd-soi-mat-kol so tờ khoa_mat.py clip")

# ---------- chạy ----------
def in_bang(video, giay_chay):
    print(f"\nMÁY TỰ SOI — {video.name}  ({giay_chay:.0f} giây)")
    print(f"{'mã':<4} | {'kết quả':<9} | {'giây':<22} | lý do")
    print("-" * 110)
    for k in KQ:
        print(f"{k['ma']:<4} | {k['muc'] + (' ⛔' if k['chan'] else ''):<9} | {str(k['giay'])[:22]:<22} | {k['ly_do']}")
    chan = [k for k in KQ if k["chan"]]
    print("-" * 110)
    if chan: print(f"⛔ {len(chan)} LỖI CHẶN: " + ", ".join(sorted({k['ma'] for k in chan})) + " — sửa rồi dựng lại, CHƯA gọi người chấm.")
    else: print("✔ Không còn lỗi chặn máy bắt được — được gọi người chấm.")
    return 1 if chan else 0

def main():
    for _l in (sys.stdout, sys.stderr):
        try:
            _l.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    a = argparse.ArgumentParser(description="Máy tự soi sau dựng (C10 A10 B6 B6b C8 C6 C1 A2 A4 C3 A9 C4 B2b B2/B3/B5; A3 nhắc nghe tai)"); a.add_argument("thu_muc"); a.add_argument("--ke-hoach", default="ke-hoach.json")
    a.add_argument("--video", help="soi tệp này thay cho `ra` (vd bản -nhap)"); a.add_argument("--video-json", default="video.json")
    a.add_argument("--chi", default="", help="chỉ chạy các mã, vd C10,A10,B6,A4,C3 (dung_video.py luôn chạy đủ)")
    a.add_argument("--loi", default="loi.json", help="tệp lời (thử bản lời cũ)")
    a.add_argument("--nguon", default="nguon.md", help="tệp nguồn cho A9")
    x = a.parse_args(); t0 = time.time()
    global LOI_P, TAM_SOAT; LOI_P = x.loi
    d = Path(x.thu_muc).resolve(); kh = doc_json(d / x.ke_hoach)
    TAM_SOAT = thu_muc_tam(d, "tu-soat")
    video = (d / x.video) if x.video else d / kh.get("ra", "thanh-pham.mp4")
    if not video.exists(): sys.exit(f"Không thấy {video}")
    chi = {c.strip().upper() for c in x.chi.split(",") if c.strip()}
    lam = lambda ma: not chi or ma in chi
    dur = do_dai(video)
    ds, _, td = dong_thoi_gian(kh)
    tong = khop_cat_that(ds, video)
    nen = nen_thuoc_ban(d, video)
    print(f"Soi {video.name}: {dur:.2f} s, {len(ds)} đoạn, toc_do {td}, nen.mp4 {'cùng bản' if nen else 'không cùng bản → dựng lại tiếng từ clip gốc'}")
    if lam("C10"): kiem_c10(d, kh, ds, td, video, dur, nen)
    if lam("A10"): kiem_a10(d, kh, ds, td, video, dur, nen)
    if lam("C6"): kiem_c6(ds, td)
    if lam("C8"): kiem_c8(ds)
    if lam("C1"): kiem_c1(d, d / x.video_json)
    if lam("B6"): kiem_b6(d, kh, ds, td, video, tong)
    if lam("A2"): kiem_a2(d, kh, ds, td)
    if lam("A4"): kiem_a4(d, kh, ds, td)
    if lam("C3"): kiem_c3(d, kh, ds, td, video, dur, nen)
    if lam("A3"): kiem_a3(d, video)
    if lam("A9"): kiem_a9(d, d / x.nguon)
    if lam("C4"): kiem_c4(ds, video, tong)
    if lam("B2B"): kiem_b2b(d, video)
    if lam("B135"): kiem_b135(d, ds, td, video)
    rc = in_bang(video, time.time() - t0)
    TAM_SOAT.mkdir(parents=True, exist_ok=True)
    p = TAM_SOAT / f"{d.name}-{video.stem}.json"
    p.write_text(json.dumps({"video": str(video), "luc": time.strftime("%d/%m/%Y %H:%M"), "giay_chay": round(time.time() - t0, 1),
                             "ket_qua": KQ}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Phiếu máy:", p)
    sys.exit(rc)

if __name__ == "__main__":
    main()
