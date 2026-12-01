"""Đặt phụ đề DƯỚI CẰM từng cảnh có mặt người (luật người dẫn chốt 28/11/2026, v9).
  python phu_de_duoi_cam.py <thư mục dự án>
dung.py tự gọi ngay sau vi_tri_phu_de.py ở bước "canh" cho dự án edit. Đo mặt bằng YuNet trên đúng khung engine vẽ
(kể cả cảnh câu chốt phóng 1,06 quanh x 540, y 576), mỗi 0,2 giây; đáy mặt = max (y + h) của mặt lớn nhất.
Ghi "phuDeTop" = đáy mặt + 40 px vào cảnh trong props.json (engine MoHinh.tsx đặt đỉnh khối phụ đề ở đó).
Không còn chỗ dưới cằm (khối phụ đề lố quá y 1840): cảnh phóng thì BỎ PHÓNG rồi đo lại; vẫn không đủ thì đặt phụ đề lên
trên đầu ("cao") nếu dải đó cách đỉnh mặt ≥ 40 px, không thì báo ✘. Không bao giờ đẩy phụ đề lên mặt.
Ghi thêm props "tuKhoa" từ chon.json "tuKhoaPhuDe" (từ khóa tô cam ở kiểu noi-bat) và bảng đo phu-de-mat.json."""
import json
import sys
from pathlib import Path

import cv2

from chung import doc, ghi
from vi_tri_phu_de import bo_do, khung, top_cao, ve_nhu_engine

LE = 40          # lề dưới cằm tối thiểu (px), luật người dẫn
DU_PHONG = 20    # dò mặt trên master và trên bản ra lệch tới 15 px (v9 thử 28/11/2026: đặt 40 đo lại còn 35): đặt 60
DAY_TOI_DA = 1840  # đáy khối phụ đề không quá đây
BUOC = 0.2
PHONG = 1.06     # MoHinh.tsx NguoiToanMan: câu chốt phóng 1,06 quanh 50% 30%
CAO_HANG = {"noi-bat": 60 * 1.42, "vien": 64 * 1.3, "karaoke": 62 * 1.36, "hop": 52 * 1.42}
DEM = {"noi-bat": 8, "vien": 4, "karaoke": 8, "hop": 12}
CO_MAT = {"nguoi", "nguoi-chu", "flow-chu", "ket-comment"}


def mat_lon_nhat(a):
    d = bo_do()
    if d is None:
        return None
    _, m = d.detect(cv2.resize(a, (540, 960)))
    if m is None or not len(m):
        return None
    r = max(m, key=lambda r: r[2] * r[3])
    if r[2] * 2 < 120:  # mặt nhỏ (tranh treo tường) không phải người dẫn
        return None
    return int(r[1] * 2), int((r[1] + r[3]) * 2)


def phong_y(y, k):
    return 576 + (y - 576) * k


def do_mat(da, c, phong):
    """(đỉnh mặt nhỏ nhất, đáy mặt lớn nhất, số khung có mặt, số khung đo) trên khung engine vẽ."""
    la_clip = c["loai"] == "flow-chu" or (c["loai"] == "ket-comment" and c.get("clip"))
    if la_clip:
        ten = c.get("ten") if c["loai"] == "flow-chu" else c.get("clip")
        f, dau = da / "public" / "canh" / f"{ten}.mp4", float(c.get("tuGiay") or 0)
    else:
        f, dau = da / "render" / "master.mp4", float(c.get("nguon", c["tu"]))
    den = c["den"] if isinstance(c["den"], (int, float)) else c["tu"] + 3
    dai = max(0.2, min(den, c.get("hetTieng", den)) - c["tu"])
    tren, duoi, co, n = 1e9, -1, 0, 0
    t = 0.05
    while t < dai:
        a = khung(f, dau + t)
        t += BUOC
        if a is None:
            continue
        n += 1
        m = mat_lon_nhat(ve_nhu_engine(a, la_clip))
        if not m:
            continue
        co += 1
        k = PHONG if phong else 1.0
        tren, duoi = min(tren, phong_y(m[0], k)), max(duoi, phong_y(m[1], k))
    return (int(tren), int(duoi), co, n) if co else (None, None, 0, n)


def main():
    da = Path(sys.argv[1]).resolve()
    props = doc(da / "props.json")
    chon = doc(da / "chon.json") if (da / "chon.json").exists() else {}
    kieu = props.get("kieuPhuDe") or "hop"
    if chon.get("tuKhoaPhuDe") and kieu == "noi-bat":
        props["tuKhoa"] = chon["tuKhoaPhuDe"]
    hang_cao, dem = CAO_HANG.get(kieu, 86), DEM.get(kieu, 12)
    bang, loi = [], 0
    for i, c in enumerate(props["canh"]):
        if c["loai"] not in CO_MAT:
            continue
        den = c["den"] if isinstance(c["den"], (int, float)) else props.get("thoiLuongGiay", c["tu"] + 3)
        cum = [x for x in props["phuDe"] if x["start"] < den and x["end"] > c["tu"]]
        so_hang = max([x["text"].count(" // ") + 1 for x in cum] or [1])
        cao_khoi = round(so_hang * hang_cao + dem)
        phong = bool(c.get("phong"))
        tren, duoi, co, n = do_mat(da, c, phong)
        ghi_chu = ""
        if duoi is None:
            bang.append({"canh": i + 1, "loai": c["loai"], "tu": c["tu"], "den": den, "mat": None, "phuDeTop": None, "khung": n})
            print(f"  cảnh {i + 1} ({c['loai']} {c['tu']:.1f}–{den:.1f}s): không thấy mặt trong {n} khung, giữ chỗ cũ")
            continue
        top = duoi + LE + DU_PHONG
        if top + cao_khoi > DAY_TOI_DA and phong:
            c.pop("phong", None)
            phong = False
            tren, duoi, co, n = do_mat(da, c, False)
            top = duoi + LE + DU_PHONG
            ghi_chu = "bỏ phóng (cận quá, không còn chỗ dưới cằm)"
        if top + cao_khoi <= DAY_TOI_DA:
            c["phuDeTop"] = int(top)
            vi_tri = f"dưới cằm, đỉnh y {top}, đáy ≈ {top + cao_khoi}"
        else:
            c.pop("phuDeTop", None)
            ct = top_cao(c)
            if ct + cao_khoi + LE <= tren:
                c["phuDe"] = "cao"
                top = ct
                vi_tri = f"không đủ chỗ dưới cằm → trên đầu, y {ct}–{ct + cao_khoi} (đỉnh mặt {tren})"
            else:
                loi += 1
                vi_tri = "✘ không có chỗ nào không đè mặt"
                top = None
        bang.append({"canh": i + 1, "loai": c["loai"], "tu": c["tu"], "den": den, "phong": phong, "matTren": tren, "matDuoi": duoi,
                     "phuDeTop": top, "caoKhoi": cao_khoi, "le": None if top is None else top - duoi, "khungCoMat": co, "khung": n,
                     "ghiChu": ghi_chu})
        print(f"  cảnh {i + 1} ({c['loai']}{' phóng' if phong else ''} {c['tu']:.1f}–{den:.1f}s): mặt y {tren}–{duoi} ({co}/{n} khung), "
              f"phụ đề {vi_tri}{(' · ' + ghi_chu) if ghi_chu else ''}")
    # Cảnh không có mặt (thẻ đồ họa, clip không người): phụ đề cùng chỗ với cảnh người nói (trung vị), khỏi nhảy lên nhảy xuống
    # và không đè mục thứ 5 của danh sách (bản v9 thử 28/11/2026: dải mặc định đáy 1290 đè "Theo dõi thu chi").
    tops = sorted(b_["phuDeTop"] for b_ in bang if b_.get("phuDeTop") and props["canh"][b_["canh"] - 1].get("phuDeTop"))
    if tops:
        chung_top = tops[len(tops) // 2]
        for i, c in enumerate(props["canh"]):
            if "phuDeTop" not in c and c.get("phuDe") != "cao" and c["loai"] not in CO_MAT | {"ket-comment", "ket-phe", "nguoi-so"}:
                c["phuDeTop"] = chung_top
                print(f"  cảnh {i + 1} ({c['loai']} {c['tu']:.1f}s, không có mặt người): phụ đề y {chung_top} như cảnh người nói")
            elif "phuDeTop" not in c and c["loai"] == "flow-chu" and not any(b_["canh"] == i + 1 and b_.get("matDuoi") for b_ in bang):
                c["phuDeTop"] = chung_top
                print(f"  cảnh {i + 1} (clip không thấy mặt {c['tu']:.1f}s): phụ đề y {chung_top} như cảnh người nói")
    ghi(da / "props.json", props)
    ghi(da / "phu-de-mat.json", bang)
    if loi:
        sys.exit(f"✘ {loi} cảnh không đặt được phụ đề mà không đè mặt: giảm cỡ cận hoặc đổi cảnh")
    print(f"✔ phụ đề dưới cằm: {sum(1 for b in bang if b.get('phuDeTop'))} cảnh có mặt, lề ≥ {LE} px")


if __name__ == "__main__":
    main()
