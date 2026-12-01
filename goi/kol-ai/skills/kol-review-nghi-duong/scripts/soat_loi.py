"""Soát kịch bản loi.json trước khi gửi Muse (máy soát; sau đó agent nd-soi-loi-giong chấm theo references/bang-kiem.md mục B).

  soat_loi.py <thư mục video>
Chặn (thoát mã 1): cảnh quá 40 chữ, cả bài ngoài 170–235 chữ, ước ngoài 45–55 giây (4,3 chữ/giây ở toc_do 1,15),
cụm hứa hẹn/tuyệt đối, chữ viết tắt, KOL kể trải nghiệm đã ở thật, thiếu tự nhận người mẫu ảo (khi không có nhãn trên hình),
thiếu kêu gọi, mỗi cụm "tu_khoa" phải có LIỀN trong lời cảnh đó (so không dấu), "khi_noi" của thẻ phải có trong lời.
Mọi con số: bảng SỐ LIỆU CHUẨN ở references/khuon-loi.md.
Cảnh báo: cảnh không có chữ đệm khẩu ngữ, chữ đệm lặp quá 3 lần, câu dài quá 28 chữ (mẫu dài nhất 25), từ văn viết.
"""
import re, sys
from pathlib import Path
from collections import Counter
from chung import doc_json

CAM = ["cam kết", "đảm bảo", "chắc chắn", "100%", "một trăm phần trăm", "rẻ nhất", "tốt nhất", "đẹp nhất", "duy nhất",
       "số một", "kín phòng", "cháy phòng", "triệu view", "giảm giá", "khuyến mãi", "sắp hết", "chỉ còn", "miễn phí"]
TRAI_NGHIEM = ["em ngủ", "tối qua", "hôm qua em", "em đã ở", "em ở đây mấy", "em ăn thử", "em tắm"]
VAN_VIET = ["tọa lạc", "sở hữu", "mang đến", "trải nghiệm tuyệt vời", "đẳng cấp", "hoàn hảo", "lý tưởng", "không gian sang trọng"]
DEM = ["nhá", "nhé", "đấy", "thôi", "luôn", "cơ chứ", "nữa", "nha", "ơi", "á", "mà", "đâu", "chứ", "nè", "đó", "hen", "ha", "ạ"]   # cả chữ đệm miền Bắc và miền Nam

def chu(s):
    return re.findall(r"[\wÀ-ỹ%]+", s.lower())

def khong_dau(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d").replace("Đ", "d"))
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")

def co_cum(cum, loi):
    """Cụm có LIỀN trong lời (so không dấu)."""
    a = [khong_dau(w) for w in chu(cum)]; b = [khong_dau(w) for w in chu(loi)]
    return bool(a) and any(b[i:i + len(a)] == a for i in range(len(b) - len(a) + 1))

if __name__ == "__main__":
    d = Path(sys.argv[1]); lj = doc_json(d / "loi.json")
    chan, bao = [], []
    tong, dem = 0, Counter()
    canh = lj["canh"]
    for c in canh:
        t = c["loi"]; n = len(chu(t)); tong += n
        if n > 40: chan.append(f"{c['id']}: {n} chữ (tối đa 40 để Muse nói xong trước giây 8,5)")
        if n < 14: bao.append(f"{c['id']}: chỉ {n} chữ, cảnh sẽ ngắn hoặc trống tiếng")
        tl = " " + t.lower() + " "
        for k in CAM:
            if k in tl: chan.append(f"{c['id']}: có cụm hứa hẹn/tuyệt đối '{k}'")
        for k in TRAI_NGHIEM:
            if k in tl: chan.append(f"{c['id']}: KOL ảo kể trải nghiệm thật '{k}'")
        for k in VAN_VIET:
            if k in tl: bao.append(f"{c['id']}: văn viết '{k}' (nói như người thật thì đổi)")
        if [w for w in re.findall(r"\b[A-ZĐ]{2,}\b", t) if w not in ("AI", "UNESCO", "ASEAN", "VIP")]:  # tên quen Muse đọc đúng
            chan.append(f"{c['id']}: có chữ viết tắt in hoa, Muse đọc sai — viết theo cách đọc")
        if re.search(r"\d", t): chan.append(f"{c['id']}: có chữ số — viết bằng chữ theo cách đọc")
        co_dem = [k for k in DEM if re.search(rf"(?<![\wÀ-ỹ]){k}(?![\wÀ-ỹ])", t.lower())]
        if not co_dem: bao.append(f"{c['id']}: không có chữ đệm khẩu ngữ — dễ nghe như đọc")
        dem.update(co_dem)
        tk = c.get("tu_khoa")
        if not tk: bao.append(f"{c['id']}: chưa có tu_khoa (phụ đề vàng sẽ không có từ khóa)")
        else:
            thieu_tk = [k for k in ([tk] if isinstance(tk, str) else tk) if not co_cum(str(k), t)]
            if thieu_tk: chan.append(f"{c['id']}: tu_khoa không có trong lời cảnh này: {', '.join(repr(k) for k in thieu_tk)} — sửa tu_khoa theo lời mới (phụ đề vàng sẽ trống)")
        for kt in ("the", "the2"):
            kn = (c.get(kt) or {}).get("khi_noi", "")
            if kn and not co_cum(kn, t):
                chan.append(f"{c['id']}: {kt}.khi_noi \"{kn}\" không trùng nguyên văn một cụm trong lời — thẻ sẽ không hiện đúng giờ")
        for cau in re.split(r"[.?!]", t):
            if len(chu(cau)) > 28: bao.append(f"{c['id']}: câu dài {len(chu(cau))} chữ: '{cau.strip()[:50]}…'")
    for k, v in dem.items():
        if v > 3 and k not in ("mà", "ơi"): bao.append(f"chữ đệm '{k}' lặp {v} lần cả bài")
    if not 170 <= tong <= 235: chan.append(f"cả bài {tong} chữ (cần 170–235, và ước 45–55 giây ở 4,3 chữ/giây)")
    # đo thật ở toc_do 1,15: ~4,3 chữ/giây thành phẩm (194 chữ → 46,5 s; 189 chữ → 43,6 s)
    giay = tong / 4.3
    # đã có thành phẩm thì dùng độ dài ĐO THẬT thay số ước (số ước lệch ±1 s có thể chặn nhầm)
    do_that = None
    try:
        import json as _j, subprocess as _sp
        _kh = _j.loads((d / "ke-hoach.json").read_text(encoding="utf-8"))
        _tp = d / _kh.get("ra", "")
        if _kh.get("ra") and _tp.exists():
            do_that = float(_sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(_tp)],
                                    capture_output=True, text=True).stdout)
    except Exception:
        do_that = None
    if do_that is not None:
        if not 45 <= do_that <= 55: chan.append(f"thành phẩm đo thật {do_that:.1f} giây (cần 45–55)")
        elif not 45 <= giay <= 55: bao.append(f"ước {giay:.1f} giây nhưng thành phẩm đo thật {do_that:.1f} giây (đạt)")
    elif not 45 <= giay <= 55: chan.append(f"ước {giay:.1f} giây thành phẩm (cần 45–55; 4,3 chữ/giây ở tốc độ 1,15) → thêm/bớt lời hoặc cảnh")
    if len(canh) < 7: chan.append(f"chỉ {len(canh)} cảnh (khuôn mẫu: 7 bối cảnh + quay lại chỗ đầu)")
    toan = " ".join(c["loi"].lower() for c in canh)
    if "người mẫu ảo" not in toan and not lj.get("nhan_ai_tren_hinh", True):
        chan.append("không tự nhận người mẫu ảo và không có nhãn AI trên hình")
    kg = ["link", "nhắn", "bình", "luận", "đăng", "ký", "kí", "inbox", "gọi", "đặt"]
    if lj.get("loai") == "review-dia-diem": kg += ["lưu", "rủ", "chia", "sẻ", "tag"]   # điểm du lịch công cộng
    if not any(k in chu(canh[-1]["loi"]) for k in kg):
        chan.append("cảnh cuối không có lời kêu gọi (đăng ký / nhắn / bình luận / đặt phòng)")
    print(f"Cả bài {tong} chữ, {len(canh)} cảnh, ước {tong/4.3:.1f} giây thành phẩm. Chữ đệm: {dict(dem)}")
    for b in bao: print("  cảnh báo:", b)
    if chan:
        print("CHẶN:"); [print("  -", c) for c in chan]; sys.exit(1)
    print("QUA máy soát lời (vẫn phải qua cham_kich_ban.py và agent nd-soi-loi-giong).")
