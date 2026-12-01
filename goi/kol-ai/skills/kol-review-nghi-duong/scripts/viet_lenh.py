"""Sinh MỌI lệnh Muse của gói từ video.json + loi.json — mỗi lệnh qua cổng của nó trước (không có cờ bỏ qua).

Chạy từ THƯ MỤC LÀM VIỆC (nơi có review-du-lich/), gọi script bằng đường dẫn gói:
  python -X utf8 "<goi>/scripts/viet_lenh.py" <lệnh> review-du-lich/<ten-video>
(<goi> = ~/.claude/skills/kol-review-nghi-duong). Thứ tự lệnh trong một video:

  kol   → lenh/K1.txt (3 phương án mặt) hoặc lenh/K2.txt (khóa mặt 3 góc, khi PHIEU.md đã có "khách chọn phương án: kol/pa-N.png")
  l1    → lenh/L1.txt (3 bộ đồ; --kieu bien|nui|pho|dong|he hoặc video.json "l1": {"kieu": …})
  l0    → lenh/L0-<n>.txt (bối cảnh minh họa, CHỈ khi không có ảnh thật; mỗi tin ≤ 4 ảnh)
  moc   → lenh/M-<khóa>.txt (ảnh mốc cho mỗi địa danh khai trong "anh_moc" mà chưa có tệp; --lai để sinh lại cả mốc đã có)
  anh   → lenh/L2-<n>.txt (đặt KOL vào bối cảnh; ảnh đính đánh SỐ, mỗi tin ≤ 4 ảnh)
  clip  → lenh/L3-<n>.txt (clip nói, --nhom 2; đính khung đầu + ảnh mốc + mặt chuẩn CUỐI, mỗi tin ≤ 4 ảnh)
  tt    → lenh/TT-<n>.txt + ke-hinh.json (cú toàn thân TỪ khung đầu clip nói, --tien-to kol)
  Mỗi lệnh có tệp kèm lenh/<tên>.dinh.txt = danh sách ảnh đính THEO ĐÚNG SỐ THỨ TỰ (ảnh 1, ảnh 2…).
  Thêm --canh c3,c4 (anh|clip|tt) để chỉ sinh lệnh cho cảnh cần làm lại (cổng vẫn soát CẢ bài);
  --phieu <tệp> nếu phiếu không ở <video>/PHIEU.md.

CỔNG theo lệnh (sai một cổng là thoát mã 1, không sinh lệnh):
  | lệnh            | cổng chạy trước                                                                          |
  | kol (K1)        | đọc sổ; chưa có KOL đã duyệt (có rồi thì dùng lại, không tạo mới); video.json "kol_moi"  |
  | kol (K2)        | đọc sổ; PHIEU.md "khách chọn phương án: kol/pa-N.png" + ảnh đó dò được mặt              |
  | l1              | đọc sổ + MẶT CHUẨN                                                                        |
  | l0, moc         | đọc sổ + LỜI (soat_loi, cham_kich_ban ≥ 8, nguon.md) + HÌNH (mốc C1, động tác, toàn thân)  |
  | anh, clip, tt   | đọc sổ + LỜI + MẶT CHUẨN + BỘ ĐỒ + HÌNH + đủ tệp ảnh (bối cảnh, mốc; clip/tt: khung đầu)   |
  ĐỌC SỔ   = cong_phieu.py: PHIEU.md có "đã đọc bảng lỗi: references/so-loi.md, BAI-HOC.md lúc …", sổ chưa sửa sau giờ đó.
  MẶT CHUẨN = kol/mat-chuan.png nằm trong kol/, máy DÒ ĐƯỢC MẶT người thật (mô hình YuNet trong scripts/mo-hinh),
             video.json "mo_ta_mat" là mô tả thật (không "CHỜ…"), PHIEU.md hoặc kol/KOL.md có dòng
             khách duyệt mặt: "<lời khách>" — <tên> lúc YYYY-MM-DD HH:MM   (ảnh sửa SAU giờ duyệt → chặn).
  BỘ ĐỒ    = ảnh bộ đồ (video.json "anh_bo_do", mặc định kol/bo-do-duyet.png) dò được mặt; "bo_do" không "CHỜ/NHÁP";
             dòng   khách duyệt bộ đồ: "<lời khách>" — <tên> lúc YYYY-MM-DD HH:MM
  HÌNH     = cảnh nói tên công trình (tháp, cầu, chùa, phủ, đền, miếu, nhà hát, bảo tàng…; tên hồ/sông/núi không bắt) có "moc" + anh_moc
             (hoặc "khong_moc": "<lý do>" khi chỉ nhắc tên); mỗi cảnh có "dong_tac" và "toan_than"/"khong_toan_than".

video.json: "bo_do", "mo_ta_mat", "giong" bac|nam, "gioi" nu|nam, "anh_moc" {khóa: {ten, anh, mo_ta}}, "kol_moi" {tuoi, toc},
"l1" {kieu}, "l0" {noi, dac_diem, cho: {"boi-canh/bcN.png": "<chỗ, giờ>"}}; mỗi cảnh: id, boi_canh, anh_kol, clip, tu_the,
dong_tac, toan_than|khong_toan_than, moc (nếu có). Cảnh địa danh khi KHÔNG có ảnh thật: "boi_canh" = chính ảnh mốc (moc/<khóa>.png).
"""
import argparse, datetime as dt, hashlib, json, re, subprocess, sys
from pathlib import Path
from chung import doc_json, duong_mat_chuan

PHIEU_ARG = None   # --phieu
MAX_ANH = 4        # Muse nhận tối đa 4 ảnh mỗi tin (references/lam-tren-muse.md)

GIONG = {
    ("nu", "bac"): "giọng nữ Hà Nội trẻ",
    ("nu", "nam"): "giọng nữ Sài Gòn trẻ",
    ("nam", "bac"): "giọng nam Hà Nội trẻ",
    ("nam", "nam"): "giọng nam Sài Gòn trẻ",
}
CHO_GIU = re.compile(r"chờ|chưa|nháp|todo|tbd|xxx|<|>|\.\.\.", re.I)
DUYET = r'{nhan}\s*:\s*["“](?P<loi>[^"”\n]{{2,}})["”][^\n]*?lúc\s+(?P<gio>\d{{4}}-\d{{2}}-\d{{2}}\s+\d{{1,2}}:\d{{2}})'
PHU_KIEN = ["mũ", "nón", "kính", "khăn", "túi", "áo khoác", "găng tay", "vòng", "đồng hồ", "ô", "ba lô"]


def cach_noi(vj):
    gioi = vj.get("gioi", "nu"); vung = vj.get("giong", "bac")
    nguoi = "cô gái trẻ" if gioi == "nu" else "chàng trai trẻ"
    dem = "nhá, đấy, thôi" if vung == "bac" else "nha, nè, đó"
    return (f"Cách nói: như {nguoi} đang đi chơi quay vlog kể chuyện với người quen, {GIONG[(gioi, vung)]} "
            "(CÙNG MỘT GIỌNG cho mọi video), nhanh nhẹn, hoạt bát, tươi, thân thiện, tự nhiên, có lên xuống giọng, nhấn nhẹ chữ quan trọng, "
            f"chữ đệm cuối câu như {dem} nói nhẹ và ngắn; ngắt hơi ngắn ở dấu phẩy và dấu chấm; tốc độ khoảng 4,8 chữ mỗi giây như video "
            "review thật, câu kể chậm hơn câu liệt kê, không như kể chuyện; KHÔNG giọng đọc quảng cáo, không giọng livestream bán hàng, không điệu, "
            "không kéo dài cuối câu; nói ngay từ khung đầu, đọc đúng từng chữ như lời, không thêm không bớt, không lặp chữ. "
            "QUAN TRỌNG: nói hết lời trước giây 8,5, chữ cuối rõ trọn; sau chữ cuối KHÔNG cười, KHÔNG nhoẻn miệng: môi khép tự nhiên, nét mặt "
            "bình thường như đang chờ nói câu tiếp, mắt vẫn nhìn máy, đầu giữ yên đến hết video. "
            "Da mặt mịn, đều màu nhưng vẫn là da người thật, không bóng nhựa. Nét mặt: tươi, có lúc cười tự nhiên theo nội dung câu (không cười "
            "suốt), kể cả câu than thở vẫn dịu, không mếu, không nhíu mày, không nheo mắt, lông mày thả lỏng. Mắt mở tự nhiên nhìn thẳng máy suốt câu, "
            "chỉ chớp nhanh hai mắt cùng lúc, chớp thưa, không nhắm, không liếc ngang. "
            "Tay có động tác theo lời, đổi khoảng mỗi 1,5–2 giây, tay đủ năm ngón.")


def mat(vj):
    m = vj.get("mo_ta_mat", "").strip()
    if not m:
        sys.exit("video.json thiếu \"mo_ta_mat\": chép đoạn mô tả mặt trong kol/KOL.md vào.")
    return m


def phu_kien(bo_do):
    """Phụ kiện CÓ trong bộ đồ đã duyệt (để lệnh không nhắc món không có — nhắc 'mũ' khi không có mũ là Muse vẽ thêm mũ)."""
    t = " " + bo_do.lower() + " "
    return [k for k in PHU_KIEN if re.search(rf"(?<![\wÀ-ỹ]){k}(?![\wÀ-ỹ])", t)]


def giu_do(vj):
    pk = phu_kien(vj["bo_do"])
    return "áo, quần/váy, giày" + (", " + ", ".join(pk) if pk else "") + " như ảnh, không thêm món nào bộ đồ không có"


def minh_hoa(vj):
    return bool(vj.get("minh_hoa", bool(vj.get("l0"))))


def ghi_lenh(d, ten, t, dinh):
    """Ghi lenh/<ten>.txt + lenh/<ten>.dinh.txt (ảnh đính theo đúng số thứ tự)."""
    p = d / "lenh" / f"{ten}.txt"; p.parent.mkdir(exist_ok=True); p.write_text(t, encoding="utf-8")
    if dinh:
        (d / "lenh" / f"{ten}.dinh.txt").write_text(
            "Đính ĐÚNG thứ tự này (ảnh 1 đính đầu tiên):\n" + "\n".join(f"ảnh {i}: {a}" for i, a in enumerate(dinh, 1)) + "\n",
            encoding="utf-8")
    print(f"{p.name} ({len(t)} ký tự)" + (" — đính: " + " | ".join(f"ảnh {i} = {a}" for i, a in enumerate(dinh, 1)) if dinh else " — không đính ảnh"))


def rel(d, p):
    try: return Path(p).resolve().relative_to(d.resolve()).as_posix()
    except ValueError:
        try: return "../" + Path(p).resolve().relative_to(d.resolve().parent).as_posix()
        except ValueError: return str(p)


# ---------------------------------------------------------------- cổng
def cong_doc_so(d):
    """Đọc sổ: phiếu dự án đã đọc sổ lỗi + bài học mới nhất."""
    from cong_phieu import kiem, dong_mau
    kq = kiem(PHIEU_ARG or d)
    if kq["ket_qua"] != "QUA":
        print(f"Phiếu {kq['phieu']}:")
        for x in kq["ly_do"]: print("  -", x)
        sys.exit("CHẶN (cổng đọc sổ). ĐỌC references/so-loi.md + BAI-HOC.md của gói rồi ghi vào PHIEU.md dòng\n  "
                 + dong_mau() + "\nKHÔNG gửi Muse.")
    print(f"✔ cổng đọc sổ: đã đọc sổ lúc {kq['gio_doc']}")


def cong_kich_ban(d):
    """Lời đã qua máy soát + máy chấm, có nguon.md."""
    day = Path(__file__).parent
    r = subprocess.run([sys.executable, "-X", "utf8", str(day / "soat_loi.py"), str(d)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        print(r.stdout); sys.exit("CHẶN: lời chưa qua soat_loi.py (số cảnh / số giây / từ cấm / từ khóa) — sửa loi.json trước, KHÔNG gửi Muse.")
    r = subprocess.run([sys.executable, "-X", "utf8", str(day / "cham_kich_ban.py"), "kiem", str(d)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        print(r.stdout); sys.exit("CHẶN: kịch bản chưa chấm hoặc chưa đủ MÓC + CHẠM (< 8/10, câu sáo, lời sửa sau khi chấm) — chạy cham_kich_ban.py, "
                                  "viết lại theo references/cong-thuc-cham.md, KHÔNG gửi Muse.")
    if not (d / "nguon.md").exists():
        sys.exit("CHẶN: chưa có nguon.md (mỗi ảnh thấy gì, mỗi ý sự thật + nguồn + ngày tra) — Bước 3.")
    print("✔ cổng lời: soat_loi QUA, cham_kich_ban đạt, có nguon.md")


def _phieu_text(d):
    t = ""
    for p in [Path(PHIEU_ARG) if PHIEU_ARG else d / "PHIEU.md"]:
        if p.exists(): t += p.read_text(encoding="utf-8-sig", errors="replace") + "\n"
    return t


def _kol_text(d):
    mc = duong_mat_chuan(d)
    for p in ([mc.parent / "KOL.md"] if mc else []) + [d / "kol" / "KOL.md", d.parent / "kol" / "KOL.md"]:
        if p.exists(): return p.read_text(encoding="utf-8-sig", errors="replace")
    return ""


def dong_duyet(d, nhan):
    """Dòng duyệt mới nhất trong PHIEU.md hoặc kol/KOL.md: trả (lời, giờ) hoặc None."""
    ms = list(re.finditer(DUYET.format(nhan=re.escape(nhan)), _phieu_text(d) + "\n" + _kol_text(d), re.I))
    if not ms: return None
    m = max(ms, key=lambda m: m.group("gio"))
    try: return m.group("loi").strip(), dt.datetime.strptime(re.sub(r"\s+", " ", m.group("gio")), "%Y-%m-%d %H:%M")
    except ValueError: return None


def do_mat(p, ti_le_min):
    """Dò mặt người thật bằng YuNet (scripts/mo-hinh). Trả (ok, lý do)."""
    try:
        from chung import doc_anh_cv, tim_mat
        img = doc_anh_cv(p)
    except ImportError as e:
        sys.exit(f"CHẶN: thiếu thư viện để dò mặt ({e}) — chạy kiem_may.py.")
    except Exception as e:
        return False, f"không đọc được ảnh ({e})"
    if img is None: return False, "không đọc được ảnh"
    m = tim_mat(img)
    if m is None: return False, "máy KHÔNG dò được mặt người (ảnh xám/giả, mặt quá nhỏ hoặc nghiêng)"
    w = img.shape[1]
    if m[2] < max(48, ti_le_min * w):
        return False, f"mặt chỉ rộng {m[2]} px = {m[2] / w:.0%} bề ngang (cần ≥ {ti_le_min:.0%})"
    return True, f"dò được mặt {m[2]}×{m[3]} px"


def cong_mat(d, vj):
    """MẶT CHUẨN: ảnh đã duyệt trong kol/, dò được mặt, mo_ta_mat thật, có dòng khách duyệt mặt (ảnh không sửa sau đó)."""
    mc = duong_mat_chuan(d)
    if mc is None or not mc.exists():
        sys.exit("CHẶN: chưa có mặt chuẩn KOL (kol/mat-chuan.png hoặc video.json \"kol_chuan\") — làm K1/K2 (viet_lenh.py kol) hoặc chép ảnh KOL của khách.")
    if mc.parent.name.lower() != "kol":
        sys.exit(f"CHẶN: mặt chuẩn {mc} không nằm trong thư mục kol/. Tham chiếu mặt CHỈ dùng ảnh đã duyệt trong kol/, "
                 "CẤM dùng khung cắt từ clip hay ảnh khung đầu.")
    ok, ly = do_mat(mc, 0.10)
    if not ok: sys.exit(f"CHẶN (cổng mặt chuẩn): {rel(d, mc)}: {ly}. Mặt chuẩn phải là ảnh chính diện rõ, mặt ≥ 10% bề ngang.")
    mo = vj.get("mo_ta_mat", "").strip()
    if len(mo) < 25 or CHO_GIU.search(mo):
        sys.exit(f"CHẶN (cổng mặt chuẩn): video.json \"mo_ta_mat\" chưa phải mô tả thật (\"{mo[:60]}\") — chép mô tả mặt "
                 "(khuôn mặt, mắt, mũi, môi, tóc, màu son) từ kol/KOL.md sau khi khách duyệt.")
    du = dong_duyet(d, "khách duyệt mặt")
    if not du:
        sys.exit('CHẶN (cổng mặt chuẩn): PHIEU.md (hoặc kol/KOL.md) chưa có dòng\n  khách duyệt mặt: "<nguyên văn lời khách>" — <tên khách> lúc YYYY-MM-DD HH:MM\n'
                 "Gửi khách tờ khoa-mat/to-kol.jpg (cửa 2), chỉ ghi khi khách đã trả lời.")
    if dt.datetime.fromtimestamp(mc.stat().st_mtime) > du[1] + dt.timedelta(seconds=59):
        sys.exit(f"CHẶN (cổng mặt chuẩn): {rel(d, mc)} sửa SAU giờ khách duyệt ({du[1]:%Y-%m-%d %H:%M}) → khách duyệt lại.")
    print(f"✔ cổng mặt chuẩn: {rel(d, mc)} ({ly}), khách duyệt lúc {du[1]:%Y-%m-%d %H:%M}")


def anh_bo_do(d, vj):
    if vj.get("anh_bo_do"):
        p = Path(vj["anh_bo_do"]); return p if p.is_absolute() else d / p
    mc = duong_mat_chuan(d)
    return (mc.parent if mc else d / "kol") / "bo-do-duyet.png"


def cong_bo_do(d, vj):
    bd = vj.get("bo_do", "").strip()
    if len(bd) < 20 or re.search(r"chờ|nháp|todo|<", bd, re.I):
        sys.exit(f"CHẶN (cổng bộ đồ): video.json \"bo_do\" chưa phải mô tả bộ khách duyệt (\"{bd[:60]}\") — làm L1 (viet_lenh.py l1), khách chọn 1 bộ, chép NGUYÊN VĂN mô tả.")
    p = anh_bo_do(d, vj)
    if not p.exists(): sys.exit(f"CHẶN (cổng bộ đồ): không thấy ảnh bộ đồ đã duyệt {rel(d, p)}.")
    ok, ly = do_mat(p, 0.05)
    if not ok: sys.exit(f"CHẶN (cổng bộ đồ): {rel(d, p)}: {ly}.")
    du = dong_duyet(d, "khách duyệt bộ đồ")
    if not du:
        sys.exit('CHẶN (cổng bộ đồ): PHIEU.md (hoặc kol/KOL.md) chưa có dòng\n  khách duyệt bộ đồ: "<nguyên văn lời khách>" — <tên khách> lúc YYYY-MM-DD HH:MM')
    if dt.datetime.fromtimestamp(p.stat().st_mtime) > du[1] + dt.timedelta(seconds=59):
        sys.exit(f"CHẶN (cổng bộ đồ): {rel(d, p)} sửa SAU giờ khách duyệt ({du[1]:%Y-%m-%d %H:%M}) → khách duyệt lại.")
    print(f"✔ cổng bộ đồ: {rel(d, p)} ({ly}), khách duyệt lúc {du[1]:%Y-%m-%d %H:%M}")


def cong_hinh(d, vj):
    """Kịch bản hình: mốc địa danh (C1), động tác tay, cú toàn thân."""
    sai_moc = [c["id"] for c in vj["canh"] if c.get("moc") and c["moc"] not in vj.get("anh_moc", {})]
    if sai_moc: sys.exit(f"CHẶN: cảnh {', '.join(sai_moc)} có \"moc\" nhưng video.json thiếu anh_moc tương ứng (ten, anh, mo_ta).")
    if (d / "loi.json").exists():
        from tu_soat_review import thieu_moc
        tm = thieu_moc(doc_json(d / "loi.json"), vj)
        if tm: sys.exit("CHẶN (C1 địa danh): " + "; ".join(f'cảnh {i} nói "{", ".join(ct)}" nhưng video.json thiếu "moc" (+ anh_moc: ten, anh, mo_ta)' for i, ct in tm)
                        + ". Thêm ảnh mốc (viet_lenh.py moc) rồi khai trong video.json; cảnh CHỈ NHẮC TÊN, không đứng trước công trình thì khai \"khong_moc\": \"<lý do>\".")
    kbh = [c["id"] for c in vj["canh"] if not c.get("toan_than") and not c.get("khong_toan_than")]
    if kbh: sys.exit(f"CHẶN (kịch bản hình): cảnh {', '.join(kbh)} chưa có \"toan_than\" (cú toàn thân sẽ quay) hoặc \"khong_toan_than\" (lý do) trong video.json.")
    thieu = [c["id"] for c in vj["canh"] if not str(c.get("dong_tac", "")).strip()]
    if thieu: sys.exit(f"CHẶN: cảnh {', '.join(thieu)} chưa có dong_tac (động tác tay khớp câu) trong video.json — người mẫu sẽ đứng đơ.")
    print("✔ cổng hình: mốc địa danh, động tác, cú toàn thân đủ")


def cong_tep(d, vj, canh, khung=False):
    thieu = [m for m, v in vj.get("anh_moc", {}).items() if not (d / v.get("anh", "-")).exists()]
    if thieu: sys.exit(f"CHẶN: ảnh mốc {', '.join(thieu)} khai trong anh_moc nhưng chưa có tệp — chạy viet_lenh.py moc, tải ảnh về moc/.")
    tb = sorted({c["boi_canh"] for c in canh if not (d / c["boi_canh"]).exists()})
    if tb: sys.exit(f"CHẶN: chưa có ảnh bối cảnh {', '.join(tb)} — cắt ảnh thật (cat_916.py) hoặc làm L0 (viet_lenh.py l0).")
    if khung:
        tk = [c["anh_kol"] for c in canh if not (d / c["anh_kol"]).exists()]
        if tk: sys.exit(f"CHẶN: chưa có ảnh khung đầu {', '.join(tk)} — làm L2 (viet_lenh.py anh) trước.")


def cong_day_du(d, vj, canh, khung=False):
    cong_doc_so(d); cong_kich_ban(d); cong_mat(d, vj); cong_bo_do(d, vj); cong_hinh(d, vj); cong_tep(d, vj, canh, khung)


# ---------------------------------------------------------------- chia tin ≤ 4 ảnh
def chia_tin(canh, anh_cua, co_dinh, toi_da_canh):
    """Gom cảnh thành từng tin sao cho số ảnh đính (co_dinh + ảnh riêng của các cảnh, không lặp) ≤ MAX_ANH."""
    tin, cur, anh = [], [], []
    for c in canh:
        moi = [a for a in anh_cua(c) if a not in anh]
        if cur and (len(cur) >= toi_da_canh or co_dinh + len(anh) + len(moi) > MAX_ANH):
            tin.append(cur); cur, anh = [], []
            moi = anh_cua(c)
        if co_dinh + len(moi) > MAX_ANH:
            sys.exit(f"CHẶN: cảnh {c['id']} cần {co_dinh + len(moi)} ảnh đính (> {MAX_ANH}, Muse không nhận).")
        cur.append(c); anh += [a for a in moi if a not in anh]
    if cur: tin.append(cur)
    return tin


def moc_cua(vj, c):
    return [vj["anh_moc"][c["moc"]]["anh"]] if c.get("moc") else []


# ---------------------------------------------------------------- K1, K2
def lenh_kol(d, vj):
    cong_doc_so(d)
    mc = duong_mat_chuan(d)
    if mc and mc.exists() and dong_duyet(d, "khách duyệt mặt"):
        sys.exit(f"Đã có KOL đã duyệt ({rel(d, mc)}): DÙNG LẠI, không tạo KOL mới. Thiếu góc thì sửa tay K2 với ảnh đó.")
    kol = (mc.parent if mc else d.parent / "kol")
    m = re.findall(r"khách chọn phương án\s*:\s*(\S+\.(?:png|jpe?g|webp))", _phieu_text(d) + "\n" + _kol_text(d), re.I)
    if m:   # K2
        p = Path(m[-1]); p = p if p.is_absolute() else (d / p if (d / p).exists() else kol.parent / p)
        if not p.exists(): sys.exit(f"CHẶN: không thấy ảnh phương án khách chọn {m[-1]}.")
        ok, ly = do_mat(p, 0.08)
        if not ok: sys.exit(f"CHẶN: ảnh phương án {m[-1]}: {ly}.")
        t = ("Giữ CHÍNH XÁC gương mặt, kiểu tóc, màu tóc, màu da, trang điểm và tuổi của người trong ảnh 1, không được thành người khác. "
             "Tạo 3 ảnh riêng, khung dọc 9:16, cùng áo, cùng nền, ánh sáng ban ngày mềm đều trên mặt: ẢNH 1: chính diện cận mặt từ vai trở lên, "
             "nhìn thẳng máy, cười mỉm. ẢNH 2: xoay mặt ba phần tư sang trái, mắt nhìn máy. ẢNH 3: nửa người từ hông trở lên, đứng thoải mái "
             "nhìn thẳng máy. Mỗi ảnh một cảnh lấp đầy khung, không ghép ô, không chữ, không logo.")
        ghi_lenh(d, "K2", t, [rel(d, p)])
        print("Lưu ra: kol/goc-1-chinh-dien.png, kol/goc-2-ba-phan-tu.png, kol/goc-3-nua-nguoi.png; chép goc-1 thành kol/mat-chuan.png; "
              "khoa_mat.py kol → agent soi mặt → khách duyệt → ghi dòng 'khách duyệt mặt' + mô tả mặt vào kol/KOL.md.")
        return
    km = vj.get("kol_moi") or {}
    if not km.get("toc"):
        sys.exit('CHẶN: video.json thiếu "kol_moi": {"tuoi": "23–27", "toc": "<kiểu tóc, màu tóc>"} (+ "gioi") để viết K1.')
    nguoi = "nữ" if vj.get("gioi", "nu") == "nu" else "nam"
    t = (f"Tạo 3 ảnh riêng, khung dọc 9:16, mỗi ảnh là MỘT người khác nhau: {nguoi} người Việt khoảng {km.get('tuoi', '22–28')} tuổi, "
         "gương mặt xinh, sáng, thân thiện, khuôn mặt đầy đặn cân đối (không gầy hóp, không cằm nhọn), da mịn đều màu nhưng vẫn là da người "
         f"thật không bóng nhựa, trang điểm nhẹ tự nhiên, {km['toc']}. Chân dung nửa người, nhìn thẳng máy, cười mỉm, mặc áo sơ mi trắng trơn, "
         "nền hiên gỗ có cây xanh, ánh sáng ban ngày mềm. Mỗi ảnh một người, lấp đầy khung, không ghép ô, không chữ, không logo, "
         "không giống người nổi tiếng nào.")
    ghi_lenh(d, "K1", t, [])
    print('Lưu ra: kol/pa-1.png, kol/pa-2.png, kol/pa-3.png (cỡ thật). Khách chọn → ghi PHIEU.md: khách chọn phương án: kol/pa-N.png — rồi chạy lại "kol" để ra K2.')


# ---------------------------------------------------------------- L1
L1_NU = {
    "bien": ("hiên gỗ khu nghỉ có cây xanh, ánh sáng ban ngày mềm", [
        "áo hai dây linen màu kem cổ chữ V kín đáo, sơ mi linen trắng rộng khoác ngoài mở cúc (khoác ngay ngắn trên hai vai), chân váy linen màu be dài quá gối, kính râm gọng nâu cài trên đầu, dép sandal quai mảnh màu be",
        "đầm maxi linen trắng dáng suông có tay, mũ cói rộng vành màu nâu nhạt đội trên đầu, dép sandal màu be",
        "áo dệt kim màu kem tay ngắn, quần ống rộng linen màu be cạp cao, sơ mi linen trắng khoác ngoài, túi cói TRÒN nhỏ đeo chéo"]),
    "nui": ("hiên nhà gỗ trên đồi thông, sương nhẹ, ánh sáng ban ngày mềm", [
        "áo len mỏng cổ tròn màu kem, áo khoác gió mỏng màu xanh rêu khoác ngay ngắn, quần jean ống suông màu xanh nhạt, giày thể thao trắng",
        "áo sơ mi flannel kẻ caro nâu kem, áo thun trắng bên trong, quần kaki ống đứng màu be, giày đi bộ màu nâu",
        "áo hoodie mỏng màu be, áo khoác dạ ngắn màu nâu nhạt, chân váy dài quá gối màu nâu đất, bốt cổ thấp màu nâu"]),
    "pho": ("vỉa hè phố có hàng cây và mặt tiền nhà cũ, không biển hiệu, ánh sáng ban ngày mềm", [
        "áo sơ mi trắng đóng thùng, quần âu ống suông màu be, giày lười màu nâu, túi da nhỏ màu nâu đeo vai",
        "đầm midi cotton kẻ caro nhỏ màu nâu kem tay ngắn, giày búp bê màu kem",
        "áo thun trơn màu kem, chân váy chữ A màu nâu dài quá gối, giày thể thao trắng, túi vải tote màu be"]),
    "dong": ("đường ven hồ mùa đông trời xám nhẹ, hàng cây trụi lá, ánh sáng ban ngày dịu", [
        "áo len cổ tròn màu kem, áo khoác dạ dáng dài màu be khoác ngay ngắn trên hai vai, chân váy dạ màu nâu nhạt dài quá gối, khăn quàng len mỏng màu nâu đất, bốt cổ thấp màu nâu",
        "áo len cổ lọ màu nâu đất, áo khoác phao ngắn màu trắng kem, quần ống rộng màu be, giày thể thao trắng",
        "áo len mỏng màu trắng, áo blazer dạ kẻ nhỏ màu nâu nhạt, quần ống suông màu nâu, bốt cổ thấp màu đen"]),
    "he": ("lối đi lát gạch có bóng cây, nắng sáng dịu", [
        "đầm suông cotton màu trắng tay cộc dài quá gối, dép sandal quai mảnh màu nâu",
        "áo sơ mi linen cộc tay màu xanh nhạt, quần short vải màu be dài ngang gối, giày vải trắng",
        "áo thun cổ tròn màu vàng nhạt, chân váy linen màu trắng dài quá gối, giày búp bê màu be"]),
}
L1_NAM = {
    "bien": ["sơ mi linen trắng cộc tay mở cúc cổ, quần short kaki màu be dài ngang gối, dép quai màu nâu",
             "áo thun cổ tròn màu kem, sơ mi linen màu be khoác ngoài, quần linen ống suông màu trắng, giày vải trắng",
             "áo polo màu xanh nhạt, quần kaki màu be, kính râm gọng nâu cài cổ áo, dép quai màu nâu"],
    "nui": ["áo len mỏng màu xám, áo khoác gió màu xanh rêu, quần jean xanh, giày thể thao trắng",
            "sơ mi flannel kẻ caro nâu, áo thun trắng bên trong, quần kaki màu be, giày đi bộ màu nâu",
            "áo hoodie màu be, áo khoác dạ ngắn màu nâu, quần jean tối màu, bốt cổ thấp màu nâu"],
    "pho": ["sơ mi trắng đóng thùng, quần âu màu be, giày lười màu nâu",
            "áo polo màu xanh than, quần kaki màu kem, giày thể thao trắng",
            "áo thun trơn màu kem, sơ mi kẻ nhỏ khoác ngoài, quần jean xanh nhạt, giày vải trắng"],
    "dong": ["áo len cổ tròn màu kem, áo khoác dạ dáng dài màu xám, quần âu màu than, khăn quàng len mỏng màu nâu, giày da màu nâu",
             "áo len cổ lọ màu nâu, áo khoác phao ngắn màu đen, quần jean tối màu, giày thể thao trắng",
             "áo sơ mi trắng, áo len gile màu be, áo khoác blazer dạ màu nâu, quần âu màu xám, giày da đen"],
    "he": ["áo sơ mi linen cộc tay màu xanh nhạt, quần short kaki màu be dài ngang gối, giày vải trắng",
           "áo thun cổ tròn màu trắng, quần linen màu be, dép quai màu nâu",
           "áo polo màu vàng nhạt, quần kaki màu trắng, giày lười màu nâu"],
}


def lenh_l1(d, vj, kieu):
    cong_doc_so(d); cong_mat(d, vj)
    kieu = kieu or (vj.get("l1") or {}).get("kieu")
    if kieu not in L1_NU:
        sys.exit(f"CHẶN: chọn kiểu bộ đồ --kieu {'|'.join(L1_NU)} (hoặc video.json \"l1\": {{\"kieu\": …}}): biển, núi lạnh, đi phố, mùa đông, mùa hè.")
    nen, bo = L1_NU[kieu]
    if vj.get("gioi", "nu") == "nam": bo = L1_NAM[kieu]
    nen = (vj.get("l1") or {}).get("boi_canh") or nen
    mc = duong_mat_chuan(d); goc = mc.parent / "goc-3-nua-nguoi.png"
    nguon = goc if goc.exists() else mc
    t = ("Sửa ảnh 1. Giữ CHÍNH XÁC gương mặt, kiểu tóc, màu tóc, màu da, trang điểm, tuổi và vóc dáng của người trong ảnh 1; không được "
         f"thành người khác: {mat(vj)}. Đổi bối cảnh thành {nen}. Tạo 3 ảnh riêng, khung dọc 9:16, từ đầu gối trở lên, đứng thoải mái nhìn "
         "thẳng máy cười mỉm, mỗi ảnh một bộ đồ, mỗi món đúng màu, đúng kiểu như tả, kín đáo: "
         + " ".join(f"ẢNH {i}: {b}." for i, b in enumerate(bo, 1))
         + " Không hình xăm, không vòng cổ to, không thêm món nào ngoài lời tả, không chữ, không logo. Mỗi ảnh lấp đầy khung, không ghép ô.")
    ghi_lenh(d, "L1", t, [rel(d, nguon)])
    print("Lưu ra: kol/bo-1.png… → khoa_mat.py kol → agent soi mặt → khách chọn 1 bộ → kol/bo-do-duyet.png + chép NGUYÊN VĂN mô tả bộ đó vào "
          "video.json \"bo_do\" + ghi dòng 'khách duyệt bộ đồ'.")


# ---------------------------------------------------------------- L0
def lenh_l0(d, vj):
    cong_doc_so(d); cong_kich_ban(d); cong_hinh(d, vj)
    l0 = vj.get("l0") or {}
    tep_moc = {v["anh"] for v in vj.get("anh_moc", {}).values()}
    can = []
    for c in vj["canh"]:
        b = c["boi_canh"]
        if b in tep_moc or b in can or (d / b).exists(): continue
        can.append(b)
    if not can:
        print("Không còn bối cảnh nào thiếu (cảnh địa danh dùng chính ảnh mốc làm bối cảnh: viet_lenh.py moc)."); return
    if (d / "anh-goc").exists() and any((d / "anh-goc").iterdir()) and not l0:
        sys.exit("CHẶN: có ảnh thật trong anh-goc/ — dùng ảnh thật (cat_916.py), KHÔNG tạo bối cảnh minh họa.")
    thieu = [b for b in can if not (l0.get("cho") or {}).get(b)]
    if not l0.get("noi") or not l0.get("dac_diem") or thieu:
        sys.exit('CHẶN: video.json "l0" chưa đủ: {"noi": "<địa điểm, tỉnh>", "dac_diem": "<đặc điểm THẬT có trong nguon.md>", '
                 '"cho": {"boi-canh/bcN.png": "<chỗ, giờ trong ngày>"}}' + (f" — thiếu mô tả cho {', '.join(thieu)}" if thieu else ""))
    for k, g in enumerate([can[i:i + 4] for i in range(0, len(can), 4)], 1):
        t = (f"Tạo {len(g)} ảnh riêng, mỗi ảnh khung dọc 9:16, là ảnh chụp bằng điện thoại ở {l0['noi']}: {l0['dac_diem']}. "
             "Ảnh không có người, không chữ, không logo, không biển hiệu, không vẽ công trình có tên (đền, chùa, tháp…) vì công trình có tên "
             "lấy từ ảnh mốc riêng. Ánh sáng tự nhiên, màu thật, không thêm đồ vật hay tiện ích nơi đó không có. "
             + " ".join(f"ẢNH {i}: {l0['cho'][b]}." for i, b in enumerate(g, 1))
             + f" Mỗi ảnh một cảnh lấp đầy khung, không ghép ô. {'Các ảnh' if len(g) > 1 else 'Ảnh'} phải cùng một nơi, cùng màu sắc, cùng mùa.")
        ghi_lenh(d, f"L0-{k}", t, [])
        print("   lưu: " + ", ".join(f"ẢNH {i} → {b}" for i, b in enumerate(g, 1)))
    print('Ô ảnh góc ghi "Bối cảnh minh họa"; báo khách đây là bối cảnh minh họa, không phải ảnh thật.')


# ---------------------------------------------------------------- M
def lenh_moc(d, vj, lai):
    cong_doc_so(d); cong_kich_ban(d); cong_hinh(d, vj)
    noi = (vj.get("l0") or {}).get("noi", "")
    bc = {c["boi_canh"] for c in vj["canh"]}
    n = 0
    for k, v in vj.get("anh_moc", {}).items():
        if (d / v["anh"]).exists() and not lai: continue
        lam_nen = v["anh"] in bc
        t = (f"Tạo 1 ảnh dọc 9:16, không có người: {v['ten']}{f' ({noi})' if noi else ''} đúng như thật — {v['mo_ta']}. "
             + ("Bố cục để sau này đặt một người đứng trung cảnh phía trước: công trình ở nửa trên khung, chếch một bên, tiền cảnh là sân hoặc "
                "lối đi trống, máy ngang ngực. " if lam_nen else "")
             + "Ánh sáng ban ngày tự nhiên, như ảnh chụp điện thoại; giữ đúng biển chữ vốn có của công trình như ảnh mốc (nếu có), không thêm chữ, logo, biển hiệu nào khác, không thêm công trình khác.")
        ghi_lenh(d, f"M-{k}", t, []); n += 1
        print(f"   lưu: {v['anh']}" + ("  (dùng luôn làm bối cảnh của cảnh địa danh)" if lam_nen else ""))
    if not n: print("Mọi ảnh mốc đã có tệp (thêm --lai để sinh lại).")
    else: print("Đối chiếu từng ảnh mốc với ảnh báo chí / trang chính thức (chỉ để so, không dùng ảnh người khác) trước khi dùng.")


# ---------------------------------------------------------------- L2
def lenh_anh(d, vj):
    bd = rel(d, anh_bo_do(d, vj)); mh = minh_hoa(vj)
    tep_moc = {v["anh"]: k for k, v in vj.get("anh_moc", {}).items()}

    def rieng(c):   # ảnh mốc là chính bối cảnh thì không đính thêm
        return [c["boi_canh"]] + [m for m in moc_cua(vj, c) if m != c["boi_canh"]]
    for k, g in enumerate(chia_tin(vj["canh"], rieng, 1, 3), 1):
        dinh = [bd]
        for c in g:
            for a in rieng(c):
                if a not in dinh: dinh.append(a)
        so = {a: i for i, a in enumerate(dinh, 1)}
        chu = "ABC"
        loai = "ảnh bối cảnh minh họa đúng nơi thật" if mh else "ảnh chụp THẬT của nơi review"
        gt = []
        for i, c in enumerate(g):
            s = f"ảnh {so[c['boi_canh']]} là bối cảnh của ẢNH {chu[i]}"
            if c["boi_canh"] in tep_moc: s += f" (cũng là ẢNH MỐC {vj['anh_moc'][tep_moc[c['boi_canh']]]['ten']})"
            gt.append(s)
        mocs = []
        for c in g:
            if c.get("moc"):
                v = vj["anh_moc"][c["moc"]]
                mocs.append(f"ẢNH {chu[g.index(c)]} có {v['ten']} — phải GIỐNG Y ảnh {so[v['anh']]} (ảnh mốc {v['ten']}: {v['mo_ta']}), "
                            "đúng hình dáng, màu, tỉ lệ, chi tiết như ảnh mốc, không vẽ kiểu khác, không thêm người đứng trên công trình.")
        them = [f"ảnh {so[a]} là ẢNH MỐC {vj['anh_moc'][tep_moc[a]]['ten']} (chỉ để đối chiếu công trình, không phải bối cảnh)"
                for a in dinh[1:] if a in tep_moc and a not in {c["boi_canh"] for c in g}]
        t = (f"Ảnh 1 là người mẫu (giữ CHÍNH XÁC gương mặt, trang điểm, kiểu tóc, màu da, vóc dáng và TOÀN BỘ trang phục như ảnh 1: {vj['bo_do']}). "
             f"Các ảnh sau là {loai}: " + "; ".join(gt + them) + ". "
             f"Tạo {len(g)} ảnh riêng, khung dọc 9:16, mỗi ảnh một cảnh lấp đầy khung, không ghép ô. Đặt người mẫu vào đúng bối cảnh của từng ảnh, "
             "GIỮ NGUYÊN bối cảnh như ảnh gốc (đồ vật, màu sắc, kiến trúc, ánh sáng), không thêm đồ vật, tiện ích hay người khác. Như ảnh bạn đi cùng "
             "chụp bằng điện thoại cầm tay ngang ngực. Ánh sáng trên người khớp ánh sáng của chỗ đó, có bóng đổ thật, người đúng tỉ lệ với cảnh vật "
             "và đồ vật xung quanh. " + " ".join(f"ẢNH {chu[i]}: {c['tu_the']}." for i, c in enumerate(g)) + " " + " ".join(mocs) + " "
             f"Giữ đúng gương mặt ảnh 1: {mat(vj)}; không đổi màu tóc, không đổi khuôn mặt, không làm mặt gầy hay bè đi. TRUNG CẢNH GẦN từ hông trở lên, "
             "mặt rộng khoảng một phần năm bề ngang khung, không chụp toàn thân. Mặt nhìn thẳng máy, mắt mở, cười mỉm vừa phải; "
             f"ánh sáng ban ngày dịu trên mặt; da người thật không bóng nhựa; tay đủ năm ngón; giữ y {giu_do(vj)}. "
             "Không hình xăm, không chữ, không logo.")
        ghi_lenh(d, f"L2-{k}", re.sub(r"\s{2,}", " ", t), dinh)
        print("   lưu: " + ", ".join(f"ẢNH {chu[i]} → {c['anh_kol']}" for i, c in enumerate(g)))


# ---------------------------------------------------------------- L3
def lenh_clip(d, vj, lj, n):
    loi = {c["id"]: c["loi"] for c in lj["canh"]}
    mc = rel(d, duong_mat_chuan(d))
    for k, g in enumerate(chia_tin(vj["canh"], lambda c: [c["anh_kol"]] + moc_cua(vj, c), 1, n), 1):
        dinh = [c["anh_kol"] for c in g]
        for c in g:
            for m in moc_cua(vj, c):
                if m not in dinh: dinh.append(m)
        dinh.append(mc)
        so = {a: i for i, a in enumerate(dinh, 1)}
        ten = ", ".join(f"video {i + 1} → {c['id']}-noi.mp4" for i, c in enumerate(g))
        gt = [f"ảnh {i + 1} là khung hình đầu tiên của VIDEO {i + 1}" for i in range(len(g))]
        gt += [f"ảnh {so[v['anh']]} là ẢNH MỐC {v['ten']} (chỉ để đối chiếu, không dùng làm khung)"
               for v in {c["moc"]: vj["anh_moc"][c["moc"]] for c in g if c.get("moc")}.values()]
        gt.append(f"ảnh {len(dinh)} (ảnh cuối) CHỈ là ảnh tham chiếu gương mặt chuẩn, không dùng làm khung")
        moc_c = [f"VIDEO {i + 1} có {vj['anh_moc'][c['moc']]['ten']} ở nền: giữ y như ảnh {so[vj['anh_moc'][c['moc']]['anh']]} suốt clip, không vẽ lại công trình"
                 for i, c in enumerate(g) if c.get("moc")]
        than = " ".join(f"VIDEO {i + 1}: {c['dong_tac']}. Lời VIDEO {i + 1}: \"{loi[c['id']]}\"" for i, c in enumerate(g))
        t = (f"Tạo {len(g)} video riêng bằng Muse Video, mỗi video 10 giây, một cảnh liền, giữ nguyên tỉ lệ dọc 9:16. Ảnh đính: " + "; ".join(gt) + ". "
             f"Giữ CHÍNH XÁC khuôn mặt, trang điểm, tóc, trang phục ({vj['bo_do']}) và bối cảnh như khung đầu. Đặt tên tệp: {ten}. "
             "MÁY CỐ ĐỊNH như đặt trên chân máy ngang ngực, khoảng cách giữ nguyên suốt 10 giây, KHÔNG đẩy vào mặt, không xoay, không cắt cảnh, "
             "bối cảnh giữ nguyên y như khung đầu, trong khung không thêm người lạ. Ánh sáng ban ngày dịu trung tính trên mặt, không nắng chiều chiếu xiên. "
             + (" ".join(moc_c) + ". " if moc_c else "")
             + f"Giữ đúng gương mặt như ảnh tham chiếu suốt clip: {mat(vj)}; giữ y {giu_do(vj)}, không đổi màu son. {cach_noi(vj)} "
             f"Không nhạc nền, không chữ, không phụ đề. {than} Gửi đủ {len(g)} video, xong chỉ báo kích thước và thời lượng.")
        ghi_lenh(d, f"L3-{k}", t, dinh)


# ---------------------------------------------------------------- TT
def lenh_tt(d, vj, tien_to):
    """Cú toàn thân KOL không nói, tạo TỪ CHÍNH khung đầu của clip nói cùng cảnh (cùng nền, chỗ đứng, đồ) — không thì
    cú toàn thân ở chỗ khác cú trung, người xem thấy "nhảy địa điểm". Ghi ke-hinh.json để dung_video.py kiểm:
    video_phu "-tt-" phải có trong ke-hinh.json và khung nguồn chưa đổi."""
    kh_p = d / "ke-hinh.json"
    kh = json.loads(kh_p.read_text(encoding="utf-8")) if kh_p.exists() else {}
    ds = [c for c in vj["canh"] if c.get("toan_than")]
    if not ds: sys.exit("Không cảnh nào có \"toan_than\" trong video.json (vd \"toan_than\": \"đi bộ vào cảnh về phía máy\").")
    mc = rel(d, duong_mat_chuan(d))
    pk = phu_kien(vj["bo_do"])
    for k, g in enumerate(chia_tin(ds, lambda c: [c["anh_kol"]] + moc_cua(vj, c), 1, 3), 1):
        dinh = [c["anh_kol"] for c in g]
        for c in g:
            for m in moc_cua(vj, c):
                if m not in dinh: dinh.append(m)
        dinh.append(mc)
        so = {a: i for i, a in enumerate(dinh, 1)}
        phan = []
        for i, c in enumerate(g, 1):
            ten = f"{tien_to}-tt-{c['id']}.mp4"
            kh[c["id"]] = {"toan": ten, "tu_khung": c["anh_kol"], "md5_khung": hashlib.md5((d / c["anh_kol"]).read_bytes()).hexdigest(),
                           "trung": c.get("clip", f"{c['id']}-noi.mp4"), "dong_tac_toan": c["toan_than"]}
            m = (f" Công trình nền ({vj['anh_moc'][c['moc']]['ten']}) giữ y như ảnh {so[vj['anh_moc'][c['moc']]['anh']]}." if c.get("moc") else "")
            phan.append(f"VIDEO {i} → {ten}: dùng ảnh {i} (khung đầu của cảnh nói) làm GỐC: CÙNG nền, CÙNG chỗ đứng, CÙNG bộ đồ; "
                        f"máy lùi xa để thấy toàn thân (người cao 40–50% khung), {c['toan_than']}.{m}")
        gt = "; ".join([f"ảnh 1–{len(g)} là khung gốc của VIDEO 1–{len(g)}" if len(g) > 1 else "ảnh 1 là khung gốc của VIDEO 1"]
                       + [f"ảnh {so[a]} là ẢNH MỐC (chỉ để đối chiếu công trình)" for a in dinh[len(g):-1]]
                       + [f"ảnh {len(dinh)} (ảnh cuối) là MẶT CHUẨN: mặt phải giống ảnh cuối"])
        t = (f"Tạo {len(g)} video CẢNH TOÀN THÂN, dọc 9:16, mỗi video 5 giây, người mẫu KHÔNG nói (miệng khép hoặc cười nhẹ), "
             f"quay như bạn đi cùng cầm điện thoại. Ảnh đính: {gt}. Không chữ, không logo, không nhạc. "
             "Mỗi video: lùi máy từ chính ảnh khung tương ứng — KHÔNG đổi sang chỗ khác. "
             f"KHÓA ĐỒ SUỐT CLIP: giữ y {vj['bo_do']} như ảnh khung từ đầu tới cuối, không đổi màu"
             + (f", {', '.join(pk)} không đổi hình, không mất" if pk else "") + ", không mọc thêm món nào bộ đồ không có. "
             f"KHÓA MẶT: {mat(vj)}; không cằm nhọn, không cúi gằm mặt; mắt mở tự nhiên, có chớp, nhìn quanh rồi nhìn máy, không trừng mắt nhìn chằm chằm, "
             "người có cử động nhẹ, không đứng đơ. " + " ".join(phan) + f" Gửi đủ {len(g)} video.")
        ghi_lenh(d, f"TT-{k}", t, dinh)
    kh_p.write_text(json.dumps(kh, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ghi ke-hinh.json")


if __name__ == "__main__":
    for _l in (sys.stdout, sys.stderr):
        try:
            _l.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    a = argparse.ArgumentParser(description="Sinh lệnh Muse (kol | l1 | l0 | moc | anh | clip | tt) — mỗi lệnh qua cổng của nó trước")
    a.add_argument("lenh", choices=["kol", "l1", "l0", "moc", "anh", "clip", "tt"]); a.add_argument("thu_muc"); a.add_argument("--nhom", type=int, default=2)
    a.add_argument("--tien-to", default="kol", help="tt: tiền tố tên tệp cú toàn thân, vd kol → kol-tt-c1.mp4")
    a.add_argument("--kieu", help="l1: bien | nui | pho | dong | he")
    a.add_argument("--lai", action="store_true", help="moc: sinh lại cả ảnh mốc đã có tệp")
    a.add_argument("--phieu", help="phiếu dự án .md (mặc định <thư mục video>/PHIEU.md)")
    a.add_argument("--canh", help="anh|clip|tt: chỉ sinh lệnh cho các cảnh này (vd c3,c4); cổng vẫn soát CẢ bài")
    x = a.parse_args(); d = Path(x.thu_muc).resolve(); PHIEU_ARG = x.phieu
    if not (d / "video.json").exists(): sys.exit(f"Không thấy {d / 'video.json'} — đưa đường dẫn thư mục video (vd review-du-lich/<ten-video>).")
    vj = doc_json(d / "video.json")
    if x.lenh == "kol": lenh_kol(d, vj)
    elif x.lenh == "l1": lenh_l1(d, vj, x.kieu)
    elif x.lenh == "l0": lenh_l0(d, vj)
    elif x.lenh == "moc": lenh_moc(d, vj, x.lai)
    else:
        canh = vj["canh"]
        if x.canh:
            chon = set(x.canh.split(",")); canh = [c for c in canh if c["id"] in chon]
        cong_day_du(d, vj, canh, khung=x.lenh in ("clip", "tt"))   # cổng soát CẢ bài, tệp chỉ cảnh đang làm
        vj = dict(vj, canh=canh)
        if x.lenh == "anh": lenh_anh(d, vj)
        elif x.lenh == "clip": lenh_clip(d, vj, doc_json(d / "loi.json"), x.nhom)
        else: lenh_tt(d, vj, x.tien_to)
