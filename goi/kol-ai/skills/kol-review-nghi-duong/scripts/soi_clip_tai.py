"""SOI CLIP NGAY KHI TẢI — chặn lỗi Muse tự sinh TRƯỚC khi dựng.

Câu cấm trong lệnh Muse không giữ được các lỗi Muse "bốc thăm" (mắt, mày, mũ, son, nền) → phải ĐO clip ngay khi tải;
clip lỗi bị LOẠI sang `loai/`, không vào dựng. `nhan_tai.py` tự gọi máy này cho mọi clip vừa nhận.

  python -X utf8 soi_clip_tai.py <thư mục video> [clip.mp4 ...] [--loai auto|noi|tt|broll] [--chi-do] [--lai] [--json-do <tệp>]
  Không nêu clip: soi mọi *.mp4 ở gốc thư mục video chưa có <clip>.soi.json.
  Mã thoát: 0 = mọi clip ĐẠT, 1 = có clip bị LOẠI (đã chuyển vào <thư mục video>/loai/), 2 = lỗi chạy (thiếu thư viện, thiếu mặt chuẩn).

Cần: opencv-python, numpy, mediapipe + mô hình assets/models/face_landmarker.task (MediaPipe, giấy phép Apache 2.0).
Mặt chuẩn: ảnh KOL đã duyệt (video.json "kol_chuan", không thì kol/mat-chuan.png của dự án).
Máy nhẹ: chỉ CPU, một clip một lúc, không Whisper.

Các kiểm (clip NÓI = tên có "noi"; clip TOÀN THÂN = tên có "-tt-"; còn lại = b-roll, chỉ kiểm nền):
  1. MẮT + MÀY 3 GIÂY ĐẦU (clip nói) → LOẠI: nhắm/lim dim (độ mở mắt EAR < 60 % mặt chuẩn hoặc eyeBlink > 0,55) ≥ 0,3 s,
     nhíu/chau mày (browDown / browInnerUp cao hơn mặt chuẩn) ≥ 0,3 s, liếc ngang khi đầu thẳng > 0,4 s, quay mặt > 30° ≥ 0,4 s.
  2. ĐOẠN NHẮM / LIM DIM cả clip → chỉ ghi vào <clip>.soi.json mục "doan_nham" để người dựng đặt tu/den TRÁNH các đoạn này.
  3. MŨ ĐỔI / MẤT (khi bộ đồ có mũ/nón): vùng trên trán (theo mốc mặt) so với khung đầu: độ phủ màu mũ < 62 % hoặc ΔE tâm
     màu > 13, kéo dài ≥ 0,4 s → LOẠI. CHƯA đo được: túi, mũ lúc quay lưng → người soi xem bằng mắt.
  4. SON so mặt chuẩn: son trung vị cả clip lệch mặt chuẩn ΔE sắc (a*b*, bỏ độ sáng) > 6 (clip toàn thân > 9) → LOẠI.
     Son đổi giữa các giây trong clip, cằm nhọn/dài hơn, mặt gầy/bè hơn mặt chuẩn → chỉ CẢNH BÁO.
     DANH TÍNH (có phải cùng một người không): máy KHÔNG đo → người soi so tờ `khoa_mat.py clip` bằng mắt.
  5. GIỌNG VÙNG MIỀN: máy KHÔNG đo → người nghe bằng tai (phieu/vN-nghe-tai.md).
  6. NỀN SO ẢNH MỐC: cảnh có "moc" trong video.json → so khung đầu với ảnh mốc (SIFT + RANSAC, che vùng người).
     < 25 điểm khớp → LOẠI nếu ảnh khung đầu đã duyệt (anh_kol) của cảnh khớp mốc ≥ 25 (mốc cùng góc); không thì CẢNH BÁO.
"""
import argparse, json, re, shutil, sys, time
from pathlib import Path

for _l in (sys.stdout, sys.stderr):
    try:
        _l.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chung import MO_HINH_LM, duong_mat_chuan   # noqa: E402

# NGƯỠNG (hiệu chuẩn trên clip đạt và clip lỗi thật của loại video này; xem references/so-loi.md)
N = {
    "dau_giay": 3.0,          # kiểm 1 chỉ trong 3 s đầu clip nói (móc câu)
    "ear_ti": 0.60,           # EAR < 60 % EAR mặt chuẩn = nhắm / lim dim
    "blink": 0.55,            # hoặc blendshape eyeBlink (TB 2 mắt) > 0,55
    "nham_dau_s": 0.30,       # 3 s đầu: nhắm liền ≥ 0,3 s = LOẠI (chớp thường đo được 0,17–0,26 s)
    "nham_ghi_s": 0.12,       # kiểm 2: ghi mọi đoạn ≥ 0,12 s (3 khung 24 fps)
    "may_down": 0.30,         # browDown vượt mặt chuẩn + 0,30 = nhíu mày (clip đạt ≤ 0,05)
    "may_up": 0.45,           # browInnerUp vượt mặt chuẩn + 0,45 = chau mày (nhướn mày vui vẫn dưới mức này)
    "may_s": 0.30,            # nhíu/chau liền ≥ 0,3 s = LOẠI
    "liec": 0.75,             # eyeLookOut/In cùng chiều 2 mắt > 0,75 KHI đầu gần thẳng = liếc ngang
    "liec_xoay": 15.0,        # quay cả đầu theo tay chỉ là tự nhiên → chỉ xét khi |xoay| < 15°
    "liec_s": 0.40,           # liếc liền > 0,4 s = LOẠI
    "xoay_do": 30.0,          # quay mặt > 30° liền ≥ 0,4 s trong 3 s đầu = LOẠI
    "mu_de": 13.0,            # ΔE tâm màu mũ so khung đầu > 13 = mũ đổi màu/chất
    "mu_phu_ti": 0.62,        # độ phủ màu mũ < 62 % khung đầu = mũ mất / đổi (clip đạt ≥ 0,72)
    "mu_s": 0.40,             # lỗi mũ liền ≥ 0,4 s = LOẠI
    "mat_rong_min": 70,       # mặt hẹp hơn 70 px: không đo mũ (toàn thân xa, vùng mũ lẫn nền)
    "son_de": 6.0,            # clip nói: son trung vị lệch chuẩn ΔE sắc > 6 = LOẠI
    "son_de_tt": 9.0,         # clip toàn thân: môi nhỏ, đo kém → ngưỡng 9
    "son_doi": 8.0,           # son giữa các giây trong clip lệch nhau > 8 = CẢNH BÁO
    "cam_dai_ti": 1.15,       # cằm dài hơn mặt chuẩn 15 % = CẢNH BÁO (cằm nhọn kiểu V)
    "ham_hep_ti": 0.92,       # hàm hẹp hơn 8 % = CẢNH BÁO (mặt gầy); rộng hơn 8 % = mặt bè
    "nen_diem": 25,           # số điểm khớp SIFT+RANSAC với ảnh mốc < 25 = nền khác mốc
}

# mốc MediaPipe 478 điểm
MAT_TRAI = [33, 160, 158, 133, 153, 144]
MAT_PHAI = [362, 385, 387, 263, 373, 380]
MOI_NGOAI = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
MOI_TRONG = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]

cv2 = np = None


def in_ra(*a):
    print(*a, flush=True)


def nap_thu_vien():
    """Nạp thư viện; thiếu thì báo cách cài và thoát mã 2 (lỗi chạy — KHÔNG được coi là đạt)."""
    global cv2, np
    thieu = []
    try:
        import cv2 as _c; cv2 = _c
    except ImportError:
        thieu.append("opencv-python")
    try:
        import numpy as _n; np = _n
    except ImportError:
        thieu.append("numpy")
    try:
        import mediapipe  # noqa: F401
    except ImportError:
        thieu.append("mediapipe")
    if thieu:
        in_ra("⚠ Thiếu thư viện: " + ", ".join(thieu) + f" → chạy: python -m pip install --user {' '.join(thieu)} (hoặc kiem_may.py)")
        sys.exit(2)
    if not MO_HINH_LM.exists():
        in_ra(f"⚠ Thiếu mô hình {MO_HINH_LM} — cài lại gói.")
        sys.exit(2)


# ---------------------------------------------------------------- mediapipe
def tao_may(video=True):
    import mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision as mv
    buf = MO_HINH_LM.read_bytes()   # đọc qua bộ nhớ: mediapipe không mở được đường dẫn có dấu
    op = mv.FaceLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_buffer=buf),
                                  running_mode=mv.RunningMode.VIDEO if video else mv.RunningMode.IMAGE,
                                  num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=True,
                                  min_face_detection_confidence=0.4, min_face_presence_confidence=0.4, min_tracking_confidence=0.4)
    return mp, mv.FaceLandmarker.create_from_options(op)


def ear(p, ids):
    a = np.linalg.norm(p[ids[1]] - p[ids[5]]) + np.linalg.norm(p[ids[2]] - p[ids[4]])
    return float(a / (2 * np.linalg.norm(p[ids[0]] - p[ids[3]]) + 1e-6))


def doc_kq(kq, W, H):
    """Từ kết quả FaceLandmarker → dict số đo (None nếu không thấy mặt)."""
    if not kq.face_landmarks:
        return None
    lm = kq.face_landmarks[0]
    p = np.array([[q.x * W, q.y * H] for q in lm])
    bs = {c.category_name: c.score for c in kq.face_blendshapes[0]} if kq.face_blendshapes else {}
    yaw = 0.0
    if kq.facial_transformation_matrixes:
        R = np.array(kq.facial_transformation_matrixes[0])[:3, :3]
        yaw = float(np.degrees(np.arctan2(-R[2, 0], np.hypot(R[2, 1], R[2, 2]))))
    x0, y0 = p.min(0); x1, y1 = p.max(0)
    return {"ear": (ear(p, MAT_TRAI) + ear(p, MAT_PHAI)) / 2,
            "blink": (bs.get("eyeBlinkLeft", 0) + bs.get("eyeBlinkRight", 0)) / 2,
            "down": (bs.get("browDownLeft", 0) + bs.get("browDownRight", 0)) / 2,
            "up": bs.get("browInnerUp", 0),
            "liec_a": (bs.get("eyeLookOutLeft", 0) + bs.get("eyeLookInRight", 0)) / 2,
            "liec_b": (bs.get("eyeLookInLeft", 0) + bs.get("eyeLookOutRight", 0)) / 2,
            "yaw": yaw, "hop": [float(x0), float(y0), float(x1 - x0), float(y1 - y0)],
            "_p": p}


def lab_f(img):
    """BGR uint8 → Lab chuẩn (L 0–100, a, b có dấu)."""
    L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L[..., 0] *= 100 / 255; L[..., 1] -= 128; L[..., 2] -= 128
    return L


def do_hinh(p, fr):
    """Số đo hình dáng: hàm/cằm (chia bề rộng gò má) và màu son (Lab trung vị trong môi)."""
    gm = float(np.linalg.norm(p[454] - p[234])) + 1e-6          # rộng gò má
    r = {"ham": float(np.linalg.norm(p[136] - p[365])) / gm,     # hàm dưới
         "cam_dai": float(np.linalg.norm(p[152] - (p[150] + p[379]) / 2)) / gm}   # cằm nhô dài (cằm V nhọn)
    if fr is not None:
        H, W = fr.shape[:2]
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [p[MOI_NGOAI].astype(np.int32)], 255); cv2.fillPoly(m, [p[MOI_TRONG].astype(np.int32)], 0)
        if m.sum() > 255 * 30:
            x0, y0 = np.maximum(p.min(0).astype(int) - 2, 0); x1, y1 = p.max(0).astype(int) + 2
            L = lab_f(fr[y0:y1, x0:x1])
            sm = L[m[y0:y1, x0:x1] > 0]
            if len(sm) > 20:
                ms = np.median(sm, 0)
                r.update({"son_L": float(ms[0]), "son_a": float(ms[1]), "son_b": float(ms[2])})
    return {k: round(v, 4) for k, v in r.items()}


def vung_mu(p, W, H):
    """Hộp vùng mũ: trên đỉnh trán (mốc 10), rộng ±0,8 bề ngang mặt, cao 0,5 chiều cao mặt."""
    top, cam = p[10], p[152]
    h = float(np.linalg.norm(cam - top)); w = float(np.linalg.norm(p[454] - p[234])); cx = float((p[234][0] + p[454][0]) / 2)
    x0, x1 = int(max(0, cx - 0.8 * w)), int(min(W, cx + 0.8 * w))
    y0, y1 = int(max(0, top[1] - 0.5 * h)), int(max(0, top[1] - 0.04 * h))
    return (x0, y0, x1, y1) if x1 - x0 > 8 and y1 - y0 > 4 else None


def cum_mau(lab, k=3):
    x = lab.reshape(-1, 3).astype(np.float32)
    if len(x) < k * 4:
        return None, None
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5)
    _, nh, tam = cv2.kmeans(x, k, None, crit, 2, cv2.KMEANS_PP_CENTERS)
    ti = np.bincount(nh.ravel(), minlength=k) / len(x)
    return tam, ti


def chon_mau_vat(lab):
    """Màu mũ ở khung đầu: cụm sắc vàng-nâu (cói, rơm) lớn nhất; không có thì cụm lớn nhất không phải tóc đen."""
    tam, ti = cum_mau(lab, 4)
    if tam is None:
        return None
    ung = [(ti[i], tam[i]) for i in range(len(tam)) if tam[i][0] > 25 and tam[i][2] > 8]
    if not ung:
        ung = [(ti[i], tam[i]) for i in range(len(tam)) if tam[i][0] > 25]
    if not ung:
        return None
    return max(ung, key=lambda x: x[0])[1]


def do_phu(lab, mau, nguong=12.0):
    d = np.linalg.norm(lab.reshape(-1, 3) - mau[None, :], axis=1)
    phu = float((d < nguong).mean())
    gan = lab.reshape(-1, 3)[d < 2.2 * nguong]
    tam = gan.mean(0) if len(gan) > 10 else None
    return phu, tam


# ---------------------------------------------------------------- đo 1 clip
def doan_lien(ts, co, dt, toi_thieu):
    """Gom các khung co=True liền nhau thành đoạn (đầu, cuối) dài ≥ toi_thieu giây."""
    out, dau, truoc = [], None, None
    for t, c in zip(ts, co):
        if dau is not None and truoc is not None and t - truoc > 2.5 * dt:   # hở khung (mất mặt): đóng đoạn
            if truoc + dt - dau >= toi_thieu:
                out.append((round(dau, 2), round(truoc + dt, 2)))
            dau = None
        if c and dau is None:
            dau = t
        if not c and dau is not None:
            if t - dau >= toi_thieu:
                out.append((round(dau, 2), round(t, 2)))
            dau = None
        truoc = t
    if dau is not None and ts and ts[-1] + dt - dau >= toi_thieu:
        out.append((round(dau, 2), round(ts[-1] + dt, 2)))
    return out


def do_clip(path, chuan, kiem_mu=True):
    mp, may = tao_may(True)
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    rows, i = [], 0
    mau_mu = None; ref_mu = None; khung0 = None
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        t = i / fps
        if khung0 is None:
            khung0 = fr.copy()
        H, W = fr.shape[:2]
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        d = doc_kq(may.detect_for_video(img, int(t * 1000)), W, H)
        r = {"t": round(t, 3)}
        if d:
            p = d.pop("_p")
            r.update({k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()})
            r["ear_ti"] = round(d["ear"] / chuan["ear"], 3)
            mat_w = float(np.linalg.norm(p[454] - p[234]))
            r["mat_w"] = round(mat_w, 1)
            if abs(d["yaw"]) < 20 and mat_w >= 60:
                r.update(do_hinh(p, fr))
            if kiem_mu and mat_w >= N["mat_rong_min"]:
                h = vung_mu(p, W, H)
                if h:
                    lab = lab_f(cv2.resize(fr[h[1]:h[3], h[0]:h[2]], (48, 20), interpolation=cv2.INTER_AREA))
                    if mau_mu is None and abs(d["yaw"]) < 35:
                        mau_mu = chon_mau_vat(lab)
                        if mau_mu is not None:
                            ref_mu = do_phu(lab, mau_mu)
                    if mau_mu is not None:
                        phu, tam = do_phu(lab, mau_mu)
                        r["mu_phu"] = round(phu / max(ref_mu[0], 1e-3), 3)
                        r["mu_de"] = round(float(np.linalg.norm(tam - ref_mu[1])), 1) if (tam is not None and ref_mu[1] is not None) else 99.0
        rows.append(r)
        i += 1
    cap.release(); may.close()
    return {"fps": fps, "so_khung": i, "do_dai": round(i / fps, 2), "khung": rows}, khung0


# ---------------------------------------------------------------- phán xử
def xu_mat_may(do, la_noi, chuan):
    """Kiểm 1 (3 s đầu, clip nói) + kiểm 2 (đoạn nhắm cả clip)."""
    loi = []
    k = do["khung"]; dt = 1 / do["fps"]
    ts = [r["t"] for r in k]
    nham = [("ear_ti" in r) and (r["ear_ti"] < N["ear_ti"] or r["blink"] > N["blink"]) for r in k]
    doan_nham = doan_lien(ts, nham, dt, N["nham_ghi_s"])
    if la_noi:
        dau = [r for r in k if r["t"] < N["dau_giay"]]
        tsd = [r["t"] for r in dau]
        co_mat = sum("ear_ti" in r for r in dau)
        if dau and co_mat < 0.5 * len(dau):
            loi.append(f"3 s đầu không thấy mặt rõ ở {len(dau) - co_mat}/{len(dau)} khung (quay đi/che mặt)")

        def kt(f, s, ten):
            for a, b in doan_lien(tsd, [("ear_ti" in r) and f(r) for r in dau], dt, s):
                loi.append(f"{ten} {a:.2f}–{b:.2f} s (3 s đầu, móc câu)")
        kt(lambda r: r["ear_ti"] < N["ear_ti"] or r["blink"] > N["blink"], N["nham_dau_s"], "mắt nhắm/lim dim")
        kt(lambda r: r["down"] > chuan["down"] + N["may_down"], N["may_s"], "nhíu mày (browDown)")
        kt(lambda r: r["up"] > chuan["up"] + N["may_up"], N["may_s"], "chau mày lo lắng (browInnerUp)")
        kt(lambda r: max(r["liec_a"], r["liec_b"]) > N["liec"] and abs(r["yaw"]) < N["liec_xoay"], N["liec_s"] + 1e-3,
           "liếc ngang, đầu vẫn thẳng (eyeLook)")
        kt(lambda r: abs(r["yaw"]) > N["xoay_do"], 0.4, f"quay mặt > {N['xoay_do']:.0f}°")
    return loi, [], doan_nham


def xu_mu(do):
    k = do["khung"]; dt = 1 / do["fps"]
    co = [r for r in k if "mu_phu" in r]
    if len(co) < 5:
        return [], ["không đo được mũ (mặt nhỏ/quay đi hoặc không thấy mũ ở khung đầu) → người soi xem bằng mắt"]
    ts = [r["t"] for r in co]
    lech = [r["mu_phu"] < N["mu_phu_ti"] or r.get("mu_de", 0) > N["mu_de"] for r in co]
    return [f"mũ đổi/mất {a:.2f}–{b:.2f} s so với khung đầu" for a, b in doan_lien(ts, lech, dt, N["mu_s"])], []


def xu_son_hinh(do, loai, chuan):
    """Son so mặt chuẩn (LOẠI), son đổi trong clip + cằm/hàm (CẢNH BÁO)."""
    loi, cb, them = [], [], {}
    son = [(r["t"], r["son_a"], r["son_b"]) for r in do["khung"] if "son_a" in r]
    if "son_a" in chuan and len(son) >= 3:
        a = float(np.median([s[1] for s in son])); b = float(np.median([s[2] for s in son]))
        dS = float(np.hypot(a - chuan["son_a"], b - chuan["son_b"]))
        them.update(son_de=round(dS, 1), son_ab=[round(a, 1), round(b, 1)])
        ng = N["son_de"] if loai == "noi" else N["son_de_tt"]
        if dS > ng:
            huong = "cam" if b - chuan["son_b"] > 4 else ("nhạt/hồng" if a < chuan["son_a"] - 4 else "đỏ/lệch")
            loi.append(f"son lệch mặt chuẩn ΔE {dS:.1f} > {ng} (son {huong}: a* {a:.0f}, b* {b:.0f}; chuẩn {chuan['son_a']:.0f}, {chuan['son_b']:.0f})")
        giay = {}
        for t, sa, sb in son:
            giay.setdefault(int(t), []).append((sa, sb))
        tb = [(g, float(np.median([x[0] for x in v])), float(np.median([x[1] for x in v]))) for g, v in sorted(giay.items()) if len(v) >= 3]
        if len(tb) >= 2:
            xa = max(((p, q) for p in tb for q in tb), key=lambda pq: np.hypot(pq[0][1] - pq[1][1], pq[0][2] - pq[1][2]))
            dd = float(np.hypot(xa[0][1] - xa[1][1], xa[0][2] - xa[1][2]))
            if dd > N["son_doi"]:
                cb.append(f"son đổi trong clip ΔE {dd:.1f} giữa giây {xa[0][0]} và {xa[1][0]} → người soi xem cận môi")
    elif "son_a" not in chuan:
        cb.append("không đo được son ở mặt chuẩn (ảnh mặt chuẩn quá nhỏ/che môi) → người soi xem bằng mắt")
    else:
        cb.append("không đo được son (mặt nhỏ/nghiêng) → người soi xem bằng mắt")
    cam = [r["cam_dai"] for r in do["khung"] if "cam_dai" in r]
    ham = [r["ham"] for r in do["khung"] if "ham" in r]
    if len(cam) >= 5 and chuan.get("cam_dai"):
        ti = float(np.median(cam)) / chuan["cam_dai"]; them["cam_ti"] = round(ti, 3)
        if ti > N["cam_dai_ti"]:
            cb.append(f"cằm dài/nhọn hơn mặt chuẩn {ti:.0%} → người soi xem có thành cằm V không")
    if len(ham) >= 5 and chuan.get("ham"):
        ti = float(np.median(ham)) / chuan["ham"]; them["ham_ti"] = round(ti, 3)
        if ti < N["ham_hep_ti"]:
            cb.append(f"hàm hẹp hơn mặt chuẩn ({ti:.0%}) → người soi xem mặt có gầy đi không")
        elif ti > 2 - N["ham_hep_ti"]:
            cb.append(f"hàm rộng hơn mặt chuẩn ({ti:.0%}) → người soi xem mặt có bè ra không")
    return loi, cb, them


# ---------------------------------------------------------------- 6. nền so ảnh mốc
def doc_anh(p):
    return cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)


def so_nen(khung0, anh_moc, hop_mat=None):
    """Số điểm khớp SIFT (tỉ lệ Lowe 0,75) còn lại sau RANSAC homography giữa khung đầu clip và ảnh mốc. Che vùng người."""
    sift = cv2.SIFT_create(nfeatures=4000)

    def chuan_bi(img, che=None):
        s = 1280 / max(img.shape[:2]); img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); m = np.full(g.shape, 255, np.uint8)
        if che is not None:
            x, y, w, h = [v * s for v in che]
            cx = x + w / 2
            m[int(max(0, y - 0.7 * h)):, int(max(0, cx - 1.9 * w)):int(min(g.shape[1], cx + 1.9 * w))] = 0   # che người
        return sift.detectAndCompute(g, m)
    k1, d1 = chuan_bi(khung0, hop_mat); k2, d2 = chuan_bi(anh_moc)
    if d1 is None or d2 is None or len(k1) < 10 or len(k2) < 10:
        return 0
    m = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    tot = [a for a, *b in m if b and a.distance < 0.75 * b[0].distance]
    if len(tot) < 8:
        return len(tot)
    A = np.float32([k1[x.queryIdx].pt for x in tot]); B = np.float32([k2[x.trainIdx].pt for x in tot])
    _, ma = cv2.findHomography(A, B, cv2.RANSAC, 8.0)
    return int(ma.sum()) if ma is not None else 0


# ---------------------------------------------------------------- chung
def chuan_mat(d):
    """Hiệu chuẩn trên ảnh mặt chuẩn KOL của dự án: EAR mắt mở, browDown, browInnerUp, son, cằm, hàm."""
    p = duong_mat_chuan(d)
    if p is None or not p.exists():
        in_ra("⚠ Chưa có mặt chuẩn KOL (kol/mat-chuan.png hoặc video.json \"kol_chuan\") — không soi được.")
        sys.exit(2)
    mp, may = tao_may(False)
    img = doc_anh(p)
    if img is None:
        in_ra(f"⚠ Không đọc được mặt chuẩn {p}"); sys.exit(2)
    kq = may.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
    dd = doc_kq(kq, img.shape[1], img.shape[0]); may.close()
    if not dd:
        in_ra(f"⚠ Không thấy mặt trong ảnh mặt chuẩn {p} (cần ảnh chính diện, đủ sáng)"); sys.exit(2)
    out = {"ear": dd["ear"], "down": dd["down"], "up": dd["up"], "anh": str(p)}
    out.update(do_hinh(dd["_p"], img))
    return out


def loai_clip(n):
    s = n.lower()
    if "-tt-" in s or s.startswith("tt-"):
        return "tt"
    if "noi" in s:
        return "noi"
    return "broll"


def canh_cua(n, vj):
    m = re.search(r"(?:^|[-_])(c\d+)", Path(n).stem)
    if not m or not vj:
        return None
    return next((c for c in vj.get("canh", []) if c.get("id") == m.group(1)), None)


def main():
    ap = argparse.ArgumentParser(description="Soi clip Muse ngay khi tải, loại clip lỗi trước khi dựng")
    ap.add_argument("thu_muc"); ap.add_argument("clip", nargs="*")
    ap.add_argument("--loai", default="auto", choices=["auto", "noi", "tt", "broll"])
    ap.add_argument("--chi-do", action="store_true", help="chỉ đo và in, KHÔNG chuyển clip lỗi vào loai/ (để xem số; mã thoát vẫn 1 khi có lỗi)")
    ap.add_argument("--lai", action="store_true", help="soi lại cả clip đã có <clip>.soi.json")
    ap.add_argument("--json-do", help="ghi số đo từng khung (để hiệu chuẩn)")
    a = ap.parse_args()
    t0 = time.time()
    d = Path(a.thu_muc).resolve()
    vj = json.loads((d / "video.json").read_text(encoding="utf-8")) if (d / "video.json").exists() else {}
    bo_do = (vj.get("bo_do") or "").lower()
    co_mu = ("mũ" in bo_do or "nón" in bo_do) if bo_do else True
    clips = [Path(c).resolve() if Path(c).exists() else (d / c) for c in a.clip] if a.clip else \
        [p for p in sorted(d.glob("*.mp4")) if a.lai or not Path(str(p) + ".soi.json").exists()]
    thieu = [str(c) for c in clips if not c.exists()]
    if a.clip and thieu:   # nêu clip mà không thấy = lỗi chạy, KHÔNG được coi là đạt
        in_ra("⚠ KHÔNG THẤY clip: " + ", ".join(thieu)); return 2
    clips = [c for c in clips if c.exists() and c.suffix.lower() in (".mp4", ".mov", ".webm")]
    if not clips:
        in_ra("Không có clip nào để soi."); return 0
    nap_thu_vien()
    chuan = chuan_mat(d)
    in_ra(f"Mặt chuẩn {Path(chuan['anh']).name}: EAR {chuan['ear']:.3f} · browDown {chuan['down']:.2f} · browInnerUp {chuan['up']:.2f}"
          + (f" · son a*{chuan['son_a']:.0f} b*{chuan['son_b']:.0f}" if "son_a" in chuan else ""))
    kq, do_tat_ca = {}, {}
    for c in clips:
        loai = a.loai if a.loai != "auto" else loai_clip(c.name)
        t1 = time.time()
        do, k0 = do_clip(c, chuan, kiem_mu=co_mu and loai != "broll")
        do_tat_ca[c.name] = do
        loi, cb, them = [], [], {}
        doan_nham = []
        if loai != "broll":
            l1, c1, doan_nham = xu_mat_may(do, loai == "noi", chuan); loi += l1; cb += c1
            if co_mu:
                l3, c3 = xu_mu(do); loi += l3; cb += c3
            l4, c4, them = xu_son_hinh(do, loai, chuan); loi += l4; cb += c4
            cb.append("danh tính (cùng một người?): máy không đo → người soi so tờ khoa_mat.py clip bằng mắt")
        if loai == "noi":
            cb.append("giọng vùng miền: máy không đo → nghe tai, ghi phieu/vN-nghe-tai.md")
        nen = None
        cn = canh_cua(c.name, vj)
        if cn and cn.get("moc") and k0 is not None:
            mc = (vj.get("anh_moc") or {}).get(cn["moc"])
            pm = (d / mc["anh"]) if mc and mc.get("anh") else None
            if pm and pm.exists():
                hop = next((r["hop"] for r in do["khung"] if "hop" in r), None)
                anh_moc = doc_anh(pm)
                nen = so_nen(k0, anh_moc, hop)
                if nen < N["nen_diem"]:
                    pk = d / cn["anh_kol"] if cn.get("anh_kol") else None
                    diem_kol = so_nen(doc_anh(pk), anh_moc) if pk and pk.exists() else None
                    if diem_kol is not None and diem_kol >= N["nen_diem"]:
                        loi.append(f"nền khác ảnh mốc '{cn['moc']}' ({mc.get('ten', '')}): {nen} điểm khớp < {N['nen_diem']}"
                                   f" (khung đầu duyệt {cn['anh_kol']} khớp {diem_kol})")
                    else:
                        cb.append(f"nền: {nen} điểm khớp ảnh mốc '{cn['moc']}', nhưng ảnh mốc khác góc khung đầu "
                                  f"({cn.get('anh_kol')}: {diem_kol}) → máy không phán, người soi so tay với {mc['anh']}")
            else:
                cb.append(f"cảnh {cn['id']} có moc '{cn['moc']}' nhưng thiếu ảnh mốc trong anh_moc")
        kq[c] = {"loai": loai, "loi": loi, "canh_bao": cb, "doan_nham": doan_nham, "nen_diem": nen,
                 "giay_do": round(time.time() - t1, 1), "do_dai": do["do_dai"], **them}
        in_ra(f"  đo {c.name} ({loai}, {do['do_dai']} s) xong {time.time() - t1:.1f} s")
    if a.json_do:
        Path(a.json_do).write_text(json.dumps(do_tat_ca, ensure_ascii=False), encoding="utf-8")
    so_loai = 0
    in_ra("\n=== KẾT QUẢ SOI CLIP KHI TẢI ===")
    for c, r in kq.items():
        kl = "LOẠI" if r["loi"] else "ĐẠT"
        r_ghi = {"clip": c.name, "ket_luan": kl, "soi_luc": time.strftime("%d/%m/%Y %H:%M"), **r,
                 "ghi_chu": "doan_nham: đoạn mắt nhắm/lim dim (giây clip) — KHÔNG đặt điểm cắt tu/den vào đây"}
        in_ra(f"[{kl}] {c.name}  ({r['loai']}, {r['do_dai']} s)")
        for l in r["loi"]:
            in_ra("     ⛔", l)
        for l in r["canh_bao"]:
            in_ra("     ⚠", l)
        if r["doan_nham"]:
            in_ra("     👁 đoạn nhắm/lim dim (tránh cắt vào): " + ", ".join(f"{x}–{y}" for x, y in r["doan_nham"]))
        sj = Path(str(c) + ".soi.json")
        if r["loi"] and not a.chi_do:
            so_loai += 1
            ld = d / "loai"; ld.mkdir(exist_ok=True)
            dich = ld / c.name; k = 0
            while dich.exists():
                k += 1; dich = ld / f"{c.stem}-{k}{c.suffix}"
            shutil.move(str(c), str(dich))
            sj = Path(str(dich) + ".soi.json")
            (ld / (dich.stem + ".ly-do.txt")).write_text(
                f"Clip {c.name} bị LOẠI lúc {time.strftime('%d/%m/%Y %H:%M')} (soi_clip_tai.py)\n" + "\n".join("- " + l for l in r["loi"])
                + "\n\nVIỆC PHẢI LÀM: TẠO LẠI clip này trên Muse (cùng đoạn chat, cùng ảnh khung đầu), thêm vào lệnh câu sửa đúng lỗi trên"
                  " (vd \"mắt mở suốt câu, không nhắm\", \"giữ y chiếc mũ như ảnh\", \"son đúng màu như ảnh tham chiếu\"). Không đưa clip này vào dựng.\n",
                encoding="utf-8")
            in_ra(f"     → ĐÃ CHUYỂN vào {dich}  · VIỆC PHẢI LÀM: tạo lại clip trên Muse (xem {dich.stem}.ly-do.txt)")
        sj.write_text(json.dumps(r_ghi, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    so_loi_clip = sum(bool(r["loi"]) for r in kq.values())
    in_ra(f"\nTỔNG: {len(kq)} clip, {so_loi_clip} LOẠI · {time.time() - t0:.0f} s")
    return 1 if so_loi_clip else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        import traceback; traceback.print_exc()
        sys.exit(2)
