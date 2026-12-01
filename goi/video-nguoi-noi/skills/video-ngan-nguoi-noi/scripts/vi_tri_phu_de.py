"""Chọn chỗ đặt phụ đề cho từng cảnh có mặt người, để phụ đề không đè mắt, miệng (khuôn an toàn 25/11/2026).
  python vi_tri_phu_de.py <thư mục dự án>
Chạy ngay sau lap_canh.py (dung.py tự gọi ở bước "canh"). Đọc props.json, dò mặt bằng OpenCV trên đúng khung hình engine sẽ vẽ
(clip Flow phóng 1,16 neo mép trên; master giữ nguyên), rồi ghi "phuDe": "duoi" | "cao" vào từng cảnh trong props.json:
  duoi  neo đáy y 1290 (tới 3 dòng: dải 1055–1300), mặc định
  cao   ngay dưới chữ trên đầu cảnh (xem topPhuDeCao trong engine/src/MoHinh.tsx)
Cảnh trong canh.json đã ghi sẵn "phuDe" thì giữ nguyên, không dò.
Đã gặp ở 01-rag bản TikTok/YT (25/11/2026): phụ đề dải dưới đè kính, mắt anh ở cảnh Flow, đè miệng ở thẻ kết."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from chung import doc, ghi

DUOI = (1055, 1300)  # phụ đề neo đáy 1290, tính tới 3 dòng (cỡ 52, dòng cao 1,42)
CO_MAT = {"flow-chu", "nguoi", "nguoi-chu", "nguoi-so", "ket-comment", "ket-phe"}
CAO_PHU_DE = 235  # tới 3 dòng cỡ 52


def co_uoc(tren, duoi):
    return min(92, int(700 / (max(len(tren or ""), len(duoi or ""), 1) * 0.78)))


def cao_chu_lon(co, duoi, nen):
    return round(co * 1.3 * (2 if duoi else 1) + (13 if nen else 0))


def top_cao(c):
    """Khớp topPhuDeCao trong MoHinh.tsx."""
    co = c.get("coChu") or co_uoc(c.get("tren"), c.get("duoi"))
    if c["loai"] == "flow-chu":
        return 360 + cao_chu_lon(co, c.get("duoi"), c.get("nen")) + 30
    if c["loai"] == "nguoi-chu":
        return 310 + cao_chu_lon(co, c.get("duoi"), True) + 30
    return {"ket-comment": 710, "ket-phe": 610, "nguoi-so": 560}.get(c["loai"], 320)


MO_HINH = Path(__file__).resolve().parent / ".." / "assets" / "models" / "face_detection_yunet_2023mar.onnx"  # YuNet (opencv_zoo, LICENSE-yunet.txt)
_bo_do = None


def bo_do():
    """Bộ dò mặt YuNet của OpenCV (OpenCV 5 bỏ Haar cascade). Không có thì trả None: phụ đề để dưới, có ⚠."""
    global _bo_do
    if _bo_do is None:
        try:
            _bo_do = cv2.FaceDetectorYN.create(str(MO_HINH), "", (540, 960), 0.7, 0.3, 50)
        except Exception as e:  # noqa: BLE001
            print(f"⚠ không mở được bộ dò mặt ({type(e).__name__}: {e}); phụ đề để dưới, soát bằng mắt")
            _bo_do = False
    return _bo_do or None


def khung(file, giay):
    v = cv2.VideoCapture(str(file))
    v.set(cv2.CAP_PROP_POS_MSEC, max(0.0, giay) * 1000)
    ok, a = v.read()
    v.release()
    return a if ok else None


def ve_nhu_engine(a, la_clip):
    """Trả về khung 1080×1920 đúng như engine vẽ: clip objectFit cover rồi phóng 1,16 neo mép trên; master giữ nguyên."""
    h, w = a.shape[:2]
    k = max(1080 / w, 1920 / h)
    b = cv2.resize(a, (round(w * k), round(h * k)))
    y0, x0 = (b.shape[0] - 1920) // 2, (b.shape[1] - 1080) // 2
    b = b[y0:y0 + 1920, x0:x0 + 1080]
    if la_clip:
        p = cv2.resize(b, (round(1080 * 1.16), round(1920 * 1.16)))
        x = (p.shape[1] - 1080) // 2
        b = p[0:1920, x:x + 1080]
    return b


def dai_mat(a):
    """Danh sách (trên, dưới) theo trục y của vùng mắt-miệng mỗi mặt, trên khung 1080×1920.
    Từ 5 điểm mốc YuNet (2 mắt, mũi, 2 khóe miệng): nới 12% chiều cao mặt lên trên (lông mày, kính), 9% xuống dưới miệng."""
    d = bo_do()
    if d is None:
        return []
    _, m = d.detect(cv2.resize(a, (540, 960)))
    ra = []
    for r in (m if m is not None else []):
        hm = r[3]
        mat_y = min(r[5], r[7]) - 0.12 * hm
        mieng_y = max(r[11], r[13]) + 0.09 * hm
        ra.append((int(mat_y * 2), int(mieng_y * 2)))
    return ra


def chong(a, b):
    return max(0, min(a[1], b[1]) - max(a[0], b[0]))


def nguon_hinh(da, c):
    """(file, giây bắt đầu, là clip) của hình nền có người trong cảnh."""
    ten = c.get("ten") if c["loai"] == "flow-chu" else c.get("clip") if c["loai"] == "ket-comment" else None
    if ten:
        return da / "public" / "canh" / f"{ten}.mp4", float(c.get("tuGiay") or 0), True
    return da / "render" / "master.mp4", float(c.get("nguon", c["tu"])), False


def chon(da, c):
    f, dau, la_clip = nguon_hinh(da, c)
    if not f.exists():
        return None, f"không thấy {f.name}"
    dai = max(0.3, min(c["den"], c.get("hetTieng", c["den"])) - c["tu"])
    mat = []
    for r in (0.15, 0.5, 0.85):
        a = khung(f, dau + dai * r)
        if a is not None:
            mat += dai_mat(ve_nhu_engine(a, la_clip))
    if not mat:
        return "duoi", "không thấy mặt"
    cao = (top_cao(c), top_cao(c) + CAO_PHU_DE)
    d_duoi = max(chong(m, DUOI) for m in mat)
    d_cao = max(chong(m, cao) for m in mat)
    if d_duoi == 0:
        return "duoi", f"mặt y {min(m[0] for m in mat)}–{max(m[1] for m in mat)}, dải dưới trống"
    if d_cao < d_duoi:
        return "cao", f"mặt y {min(m[0] for m in mat)}–{max(m[1] for m in mat)} trùng dải dưới {d_duoi}px, dải cao {cao[0]}–{cao[1]} trùng {d_cao}px"
    return "duoi", f"mặt trùng cả hai dải (dưới {d_duoi}px, cao {d_cao}px): giữ dưới, soát bằng mắt"


def main():
    da = Path(sys.argv[1]).resolve()
    props = doc(da / "props.json")
    goc = doc(da / "canh.json")["canh"] if (da / "canh.json").exists() else []
    doi = 0
    for i, c in enumerate(props["canh"]):
        if c["loai"] not in CO_MAT:
            continue
        if i < len(goc) and goc[i].get("phuDe") in ("cao", "duoi"):
            c["phuDe"] = goc[i]["phuDe"]
            print(f"  cảnh {i + 1} ({c['loai']}): phụ đề {c['phuDe']} (canh.json đặt sẵn)")
            continue
        vt, ly_do = chon(da, c)
        if vt is None:
            print(f"⚠ cảnh {i + 1} ({c['loai']}): {ly_do}, để phụ đề dưới")
            vt = "duoi"
        c["phuDe"] = vt
        doi += vt == "cao"
        print(f"  cảnh {i + 1} ({c['loai']}, {c['tu']:.1f}–{c['den']:.1f}s): phụ đề {vt} ({ly_do})")
    ghi(da / "props.json", props)
    print(f"vị trí phụ đề: {doi} cảnh lên cao để tránh mặt")


if __name__ == "__main__":
    main()
