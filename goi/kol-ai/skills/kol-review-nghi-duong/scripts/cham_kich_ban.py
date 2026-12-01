"""MÁY CHẤM KỊCH BẢN: chấm MÓC + CHẠM của loi.json, dưới 8/10 thì KHÔNG gửi Muse.

Mọi video phải có cú MÓC trong 3 giây đầu và CHẠM vào người xem (nỗi đau / ước muốn), không viết câu sáo.
Công thức: references/cong-thuc-cham.md.

Dùng:
  cham_kich_ban.py <thư mục video | loi.json | tệp .txt> [--the-loai review-dia-diem|review-khach|chao-dich-vu] [--nguong 8] [--json]
  cham_kich_ban.py kiem <thư mục video>      # CỔNG: lời hiện tại đã chấm ≥ ngưỡng chưa (lời sửa sau khi chấm → chặn)
  cham_kich_ban.py --tu-thu                  # máy tự thử với câu mẫu tốt/xấu

Thể loại đọc từ "loai" trong loi.json (mặc định review-khach). Giọng đọc từ video.json "giong" (bac/nam):
chữ miền Nam chỉ bị chặn khi KOL giọng Bắc.
Bảng 10 điểm: MÓC 3 giây 3 · CHẠM 2,5 · CỤ THỂ 2 · KHẨU NGỮ 1,5 · KÊU GỌI 1.
CHẶN thẳng (dù tổng điểm cao): câu sáo cấm; mở đầu bằng chào/giới thiệu bản thân/"hôm nay"; câu đầu không có kiểu móc nào.
Mỗi lần chấm ghi <thư mục>/CHAM-KICH-BAN.json (lần MỚI NHẤT — cổng `kiem` đọc tệp này: điểm + mã băm lời) VÀ bản lưu
<thư mục>/phieu/cham-kich-ban-lanN.json (N tăng dần, không ghi đè lần trước). Sửa lời là mã băm đổi → `kiem` chặn tới khi chấm lại.
--khong-ghi: chỉ in, không ghi tệp nào (agent soi lời dùng cờ này để không đụng tệp của người làm).
Kêu gọi: MỘT hành động là tốt nhất, tối đa HAI (vd "lưu lại" + "bình luận"); > 2 bị trừ điểm.
Máy là SÀN: qua máy vẫn phải qua người soi lời (agent nd-soi-loi-giong). Máy nhẹ: chỉ đọc chữ, không mạng, < 1 giây.
"""
import hashlib, json, re, sys, time
from pathlib import Path

NGUONG = 8.0
TEP_DAU = "CHAM-KICH-BAN.json"

# ---------------------------------------------------------------- từ điển (tiếng Việt có dấu, viết thường)
# Câu sáo CẤM: video top không dùng; nghe là biết quảng cáo/AI viết. Gặp câu sáo mới thì thêm vào đây.
SAO_CAM = [
    "chào mừng các bạn", "chào mừng mọi người", "chào mừng anh chị", "hôm nay mình sẽ", "hôm nay em sẽ",
    "hãy cùng", "cùng em khám phá", "cùng mình khám phá", "cùng khám phá", "không thể bỏ lỡ", "đừng bỏ lỡ",
    "trải nghiệm tuyệt vời", "tuyệt vời nhất", "điểm đến lý tưởng", "thiên đường", "đẹp như tranh", "đẹp như trong phim",
    "đẹp như phim", "như bước ra từ", "lung linh huyền ảo", "đốn tim", "sống ảo", "view triệu đô", "hòa mình vào thiên nhiên",
    "không khí trong lành", "đáng đồng tiền bát gạo", "đẳng cấp", "sang trọng bậc nhất", "hoàn hảo", "tọa lạc", "sở hữu",
    "mang đến trải nghiệm", "mang lại trải nghiệm", "để thấy lòng mình", "chạm đến trái tim", "khó quên", "đáng nhớ nhất",
    "còn chần chừ gì nữa", "nhanh tay", "săn ngay", "chốt đơn ngay", "giá cực sốc", "siêu phẩm", "hot hit", "cực phẩm",
    "xin chào các bạn", "xin chào mọi người",
]
MO_DAU_CAM = [r"^(xin )?chào\b", r"^hôm nay\b", r"^(mình|em|tôi) (là|tên là)\b", r"^[\wÀ-ỹ]+ đây\b", r"^video (này|hôm nay)\b",
              r"^xin giới thiệu\b", r"^sau đây\b"]
VAN_VIET = ["tọa lạc", "sở hữu", "mang đến", "mang lại", "đẳng cấp", "hoàn hảo", "lý tưởng", "tuyệt vời", "rực rỡ", "lung linh",
            "thơ mộng", "hùng vĩ", "nên thơ", "bình yên", "thanh bình", "tuyệt đẹp", "ấn tượng", "độc đáo", "hấp dẫn", "đa dạng"]
NAM_BO = ["kẹt xe", "dzô", "dô đây", "nhen", "hông có", "hổng", "ổng", "bả", "tụi mình", "mắc quá", "xài", "bự", "dễ thương dữ", "dữ lắm", "quá trời"]
DEM = ["nhá", "nhé", "đấy", "thôi", "luôn", "cơ chứ", "nữa", "nha", "ơi", "á", "mà", "đâu", "chứ", "ạ", "nhỉ", "cơ", "đó", "hả", "thế", "luôn ấy", "ấy"]

# Kiểu móc: (tên, mẫu regex trên câu đầu đã viết thường). Ví dụ đầy đủ ở references/cong-thuc-cham.md mục 1.
KIEU_MOC = [
    ("phủ định niềm tin", r"\b(đừng|sai|nhầm|chưa chắc|không phải|thôi đừng|phí|uổng|lãng phí|bỏ ngay|đâu phải)\b"),
    ("câu hỏi xoáy", r"\?|\b(tại sao|vì sao|có ai|ai đã từng|bao giờ chưa|đúng không|có biết|làm sao|bao nhiêu|bao lâu rồi|đã bao giờ|có khi nào)\b"),
    ("con số", r"\d|\b(một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|mươi|trăm|nghìn|ngàn|triệu|nửa)\s+(phút|giờ|ngày|đêm|tuần|tháng|năm|độ|cây số|mét|bộ|set|căn|người|lần|bước|cách|chỗ|góc|nơi|món|nghìn|ngàn|triệu|trăm|mươi|lý do|sai lầm|điều|mẹo|kiểu|tầng|tiếng)\b"),
    ("chỉ mặt người xem", r"\b(ai đang|ai sắp|ai từng|ai hay|ai mà|nhà nào|bạn nào|người nào|chị em nào|anh chị nào|nếu (anh chị|bạn|mọi người|chị|em|cả nhà)|dân văn phòng|mẹ bỉm|bố mẹ nào|cô nàng)\b"),
    ("bí mật / ít ai biết", r"\b(ít ai biết|không ai (nói|biết|chỉ)|bí mật|mẹo|chỗ này|góc này|người ta không|dân địa phương|chỉ người|thật ra)\b"),
    ("hậu quả / sợ mất", r"\b(mất|hối hận|tiếc|đừng để|kẻo|toi|hỏng|thiệt|tốn|phí cả|bị lừa|không giống ảnh)\b"),
    ("tương phản / trước-sau", r"\b(tưởng|hóa ra|nhưng mà|thế mà|vậy mà|trước đây|bây giờ thì|từ .{1,25} thành|mà lại|ai ngờ|không ngờ)\b"),
    ("kể chuyện cá nhân", r"\b(hồi|lần đầu|có lần|năm ngoái|hôm trước|hôm qua|tuần trước|mẹ em|bố em|khách hỏi|có chị|có anh|có bạn)\b"),
    ("cảnh gợi cảm giác", r"\b(chỉ cần|tưởng tượng|thử nghĩ|có những nơi|có một nơi|sáng nào cũng|mở cửa ra là|đứng ở đây|mỗi sáng|mở mắt|thức dậy|sớm mai)\b"),
    # 3 kiểu móc thắng thêm (học từ video top)
    ("câu hỏi người mua tự hỏi", r"\b(có nên|nên chọn|nên mua|có đáng|đáng không|mua cái nào|chọn cái nào)\b"),
    ("dịp / mùa", r"\b(mùa hè|hè này|tết|noel|giáng sinh|cuối năm|nghỉ lễ|mùa mưa|mùa đông|năm nay)\b"),
    ("giá + lời hứa trọn gói", r"\b(trọn gói|gồm cả|chưa tới|dưới \w+ (nghìn|triệu)|bằng \w+ (bữa|ly|cốc))\b"),
]
DAU = ["sợ", "lo", "mệt", "ngại", "đông", "chen", "nóng", "tốn", "phí", "chán", "khổ", "áp lực", "đau đầu", "mất công", "vất vả",
       "lấy đâu ra", "không có thời gian", "bận", "ngột", "kẹt xe", "tắc đường", "ồn", "xa", "đắt", "không giống ảnh", "thất vọng",
       "bực", "báo thức", "deadline", "loay hoay", "mãi mà", "vẫn sai", "không biết", "khó", "xấu hổ", "tự ti", "béo", "lộ"]
MUON = ["muốn", "mơ", "ước", "thèm", "thảnh thơi", "nhẹ người", "yên tĩnh", "ngủ ngon", "tự hào", "khen", "được nghỉ", "trốn",
        "ngủ một giấc", "bố mẹ", "con nhỏ", "trẻ con", "cả nhà", "người yêu", "gia đình", "kỷ niệm", "xinh", "gọn", "trẻ ra", "tự tin", "tiết kiệm", "rảnh"]
DONG_CAM = ["ai cũng", "chắc anh chị", "chắc mọi người", "chắc bạn", "em hiểu", "em biết", "đúng không", "phải không", "từng", "giống em",
            "như em", "em cũng", "mình cũng", "ai mà chả", "ai chẳng"]
BAT_NGO = ["không ngờ", "hóa ra", "thật ra", "ít ai", "ai ngờ", "bất ngờ", "lạ lắm", "lạ ở chỗ", "mà lại"]
GOI = ["anh chị", "mọi người", "các bạn", "bạn", "cả nhà", "chị em", "cả lớp", "nhà mình", "ông bà", "các mẹ"]
GIAC_QUAN = ["nghe", "mùi", "thơm", "lạnh", "mát", "ấm", "gió", "sương", "nắng", "ướt", "mềm", "giòn", "cay", "ngọt", "chạm",
             "tiếng", "chân trần", "hít", "rét", "nóng hổi", "lạnh buốt", "ướt sũng", "khét", "lạo xạo", "rì rào", "bếp lửa", "khói", "đèn dầu", "chăn"]
THOI_GIAN = [r"\b(\d+|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)\s*(giờ|phút|tiếng)\b", r"\b(sáng sớm|chiều muộn|lúc bình minh|hoàng hôn|nửa đêm|cuối tuần|mùa hè|mùa đông|tháng \w+)\b"]
KEU_GOI = ["lưu", "rủ", "tag", "gắn thẻ", "chia sẻ", "bình luận", "comment", "nhắn", "đặt", "gọi", "đăng ký", "theo dõi", "follow",
           "bấm", "ghé", "xem tiếp", "kể cho", "inbox", "link", "hẹn", "để lại", "trả lời", "ghé thử", "thử"]
LY_DO_KG = ["để", "kẻo", "vì", "cho", "đỡ", "mùa", "trước khi", "lúc nào", "khi nào", "lần sau", "nhé", "nhá"]

# Thể loại (đọc "loai" trong loi.json, hoặc --the-loai): hệ số tốc độ (chữ/giây) để lấy "3 giây đầu"; có cần kêu gọi bằng lời không.
THE_LOAI = {
    "review-dia-diem": dict(cps=4.3, keu_goi=True),   # điểm du lịch / địa danh công cộng: kêu gọi lưu lại, rủ, chia sẻ
    "review-khach": dict(cps=4.3, keu_goi=True),      # khu nghỉ / homestay của khách: kêu gọi nhắn, đặt phòng
    "chao-dich-vu": dict(cps=4.3, keu_goi=True),      # video chào dịch vụ làm video cho chủ khu
}
GIONG_BAC = True   # đặt theo video.json "giong" (bac/nam): chữ miền Nam chỉ chặn khi KOL giọng Bắc


def chu(s):
    return re.findall(r"[\wÀ-ỹ%]+", s.lower())


def co(t, k):
    return re.search(rf"(?<![\wÀ-ỹ]){re.escape(k)}(?![\wÀ-ỹ])", t) is not None


# ---------------------------------------------------------------- đọc lời
def doc_loi(duong, the_loai=None):
    p = Path(duong)
    if p.is_dir():
        for ten in ("loi.json",):
            if (p / ten).exists():
                return doc_loi(p / ten, the_loai)
        sys.exit(f"Không thấy loi.json trong {p}")
    if p.suffix.lower() in (".txt", ".md"):
        dong = [x.strip(" -*\t") for x in p.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
        return [{"id": f"d{i+1}", "loi": x} for i, x in enumerate(dong)], the_loai or "review-khach"
    j = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(j, dict) and "canh" in j:
        loai = the_loai or j.get("the_loai") or j.get("loai") or "review-khach"
        if loai not in THE_LOAI: loai = "review-khach"
        return [{"id": c.get("id") or c.get("ten"), "loi": c["loi"]} for c in j["canh"]], loai
    sys.exit(f"Không hiểu định dạng {p}")


def tim_nguon(duong):
    """nguon.md cạnh lời (hoặc thư mục cha), hoặc trường "nguon"/"nguon_su_that" trong JSON."""
    p = Path(duong); d = p if p.is_dir() else p.parent
    try:
        j = json.loads(p.read_text(encoding="utf-8")) if p.is_file() and p.suffix == ".json" else {}
        if isinstance(j, dict):
            for k in ("nguon", "nguon_su_that"):
                if j.get(k):
                    q = (d / j[k].split(" (")[0].strip())
                    if q.exists(): return q
    except Exception:
        pass
    for q in (d / "nguon.md", d.parent / "nguon.md"):
        if q.exists(): return q
    return None


def soat_nguon(canh, nguon):
    """Kiểm cả chỗ nguồn dặn 'KHÔNG nói …' và khu GIẢ ĐỊNH (bối cảnh minh họa) không được mời đặt chỗ."""
    if not nguon: return [], ["chưa có nguon.md cạnh lời — mọi ý phải có nguồn (máy không kiểm được)"]
    n = nguon.read_text(encoding="utf-8").lower(); chan = []
    for c in canh:
        t = c["loi"].lower()
        if re.search(r"không nói (con )?số|không viết số|không nói con số", n) and re.search(KIEU_MOC[2][1].replace("phút|giờ|", ""), t)                 and re.search(r"\b(độ|°|mét|cây số|km)\b", t):
            chan.append(f"NGUỒN: {c['id']} nói con số đo (độ/mét/cây số) nhưng {nguon.name} dặn KHÔNG nói con số")
        if re.search(r"không (nói|ghi) giá", n) and re.search(r"\b(giá|nghìn đồng|triệu|trăm nghìn|\d+k)\b", t):
            chan.append(f"NGUỒN: {c['id']} nói giá nhưng {nguon.name} dặn KHÔNG nói giá")
        if re.search(r"giả định|gia dinh|giả lập", n) and re.search(r"\b(đặt phòng|đặt chỗ|đặt lịch|book|cuối tuần này|nhắn .{0,20}đặt|còn phòng)\b", t):
            chan.append(f"NGUỒN: {c['id']} mời đặt chỗ ở khu GIẢ ĐỊNH (người xem tưởng thật) — kết bằng lời hứa cảm giác, không mời đặt")
    return chan, []


def bam(canh):
    return hashlib.sha1("\n".join(c["loi"].strip() for c in canh).encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- chấm
def cham(canh, loai):
    tl = THE_LOAI.get(loai, THE_LOAI["review-khach"])
    toan = " ".join(c["loi"] for c in canh)
    t = toan.lower()
    t_dau = re.sub(r"\b(thu đông|mùa đông|phía đông|đông y|đông nam|đông bắc)\b", " ", t)  # "đông" ≠ đông người
    cau = [x.strip() for x in re.split(r"(?<=[.?!…])\s+", toan) if x.strip()]
    tu = chu(toan)
    chan, goi_y, ct = [], [], {}

    # --- 3 giây đầu: câu đầu, nhưng không quá số chữ nói được trong 3,5 giây
    n3 = max(8, round(tl["cps"] * 3.5))
    dau_cau = cau[0] if cau else ""
    w = dau_cau.split()
    moc = " ".join(w[:n3]) if len(w) > n3 else dau_cau
    # nếu câu đầu quá ngắn (vd "Cả nhà ơi,") thì ghép thêm tới đủ n3 chữ
    if len(chu(moc)) < 6 and len(cau) > 1:
        moc = " ".join((dau_cau + " " + cau[1]).split()[:n3])
    m = moc.lower()

    # ===== MÓC (3)
    kieu = [ten for ten, mau in KIEU_MOC if re.search(mau, m)]
    # câu móc trọn (câu đầu, ghép câu 2 nếu câu đầu chỉ là lời gọi): có kiểu móc nhưng rơi SAU giây 3 → điểm thấp, không chặn
    tron = (dau_cau + " " + cau[1]) if len(chu(dau_cau)) < 6 and len(cau) > 1 else dau_cau
    kieu_muon = [ten for ten, mau in KIEU_MOC if re.search(mau, tron.lower()) and ten not in kieu]
    d_moc = 0.0
    if kieu: d_moc += 1.5 + (0.5 if len(kieu) >= 2 else 0)
    elif kieu_muon:
        d_moc += 0.75
        goi_y.append(f"MÓC: có móc ({', '.join(kieu_muon)}) nhưng rơi SAU giây 3 — đưa chữ móc lên đầu câu")
    if len(chu(dau_cau)) <= 16: d_moc += 0.5
    else: goi_y.append(f"MÓC: câu đầu {len(chu(dau_cau))} chữ — cắt còn ≤ 14 chữ (nói xong trong 3 giây)")
    if re.search(KIEU_MOC[2][1], m) or any(ch.isupper() for x in moc.split()[1:] for ch in x[:1]) or any(co(m, g) for g in GIAC_QUAN):
        d_moc += 0.5
    else: goi_y.append("MÓC: 3 giây đầu chưa có gì cụ thể (con số, tên chỗ, vật thấy/nghe được)")
    mo = m.lstrip(" \"'“")
    for mau in MO_DAU_CAM:
        if re.search(mau, mo):
            loi_chao = f"MÓC: mở đầu bằng chào/giới thiệu \"{moc[:40]}…\" — người xem lướt ở giây 1. Vào thẳng móc."
            chan.append(loi_chao); d_moc = min(d_moc, 0.5)
            break
    if re.match(r"^(cả nhà|mọi người|các bạn|anh chị|chị em)\s*ơi[,!]?\s*$", " ".join(dau_cau.lower().split()[:3])) or re.match(r"^(cả nhà|mọi người|các bạn|anh chị) ơi", mo):
        d_moc -= 0.5
        goi_y.append("MÓC: \"…ơi\" đầu câu ăn mất ~1 giây — chuyển lời gọi ra sau cú móc, hoặc gọi đúng người (\"Nhà nào có con nhỏ…\")")
    if not kieu and not kieu_muon:
        chan.append(f"MÓC: 3 giây đầu \"{moc}\" không thuộc kiểu móc nào (phủ định, hỏi xoáy, con số, chỉ mặt, bí mật, sợ mất, tương phản, kể chuyện, cảnh gợi cảm giác)")
    d_moc = max(0.0, min(3.0, d_moc))
    ct["moc"] = dict(diem=round(d_moc, 2), toi_da=3, ba_giay=moc, kieu=kieu)

    # ===== CHẠM (2,5)
    dau = [k for k in DAU if co(t_dau, k)]
    muon = [k for k in MUON if co(t, k)]
    dc = [k for k in DONG_CAM if co(t, k)]
    bn = [k for k in BAT_NGO if co(t, k)]
    goi = sum(len(re.findall(rf"(?<![\wÀ-ỹ]){g}(?![\wÀ-ỹ])", t)) for g in GOI)
    loai_cham = sum(1 for x in (dau, muon, dc, bn) if x)
    d_cham = 0.0
    if dau or muon: d_cham += 1.0
    else: goi_y.append("CHẠM: chưa nói trúng nỗi đau (sợ đông, nóng, tốn, mệt…) hay ước muốn (cả nhà, ngủ ngon, được khen…) của người xem")
    d_cham += 0.5 * min(2, max(0, loai_cham - 1))
    if dc or re.search(r"\?", toan): d_cham += 0.25
    else: goi_y.append("CHẠM: thêm 1 câu đồng cảm/hỏi người xem (\"chắc anh chị cũng từng…\", \"đúng không?\")")
    if goi >= 2: d_cham += 0.25
    else: goi_y.append("CHẠM: nói với người xem (anh chị / mọi người / bạn) ít nhất 2 lần, đừng tả cảnh cho không ai")
    d_cham = min(2.5, d_cham)
    ct["cham"] = dict(diem=round(d_cham, 2), toi_da=2.5, noi_dau=dau, uoc_muon=muon, dong_cam=dc, bat_ngo=bn, goi_nguoi_xem=goi)

    # ===== CỤ THỂ (2)
    so = len(re.findall(KIEU_MOC[2][1], t))
    gio = sum(len(re.findall(x, t)) for x in THOI_GIAN)
    rieng = 0
    for c_ in cau:
        ws = c_.split()
        rieng += sum(1 for x in ws[1:] if x[:1].isupper() and x.strip(",.?!…") not in ("AI",))
    gq = [k for k in GIAC_QUAN if co(t, k)]
    vv = [k for k in VAN_VIET if co(t, k)]
    d_ct = min(0.7, 0.35 * (so + gio)) + min(0.6, 0.2 * rieng) + min(0.7, 0.175 * len(gq))
    d_ct -= 0.25 * len(vv)
    if so + gio == 0: goi_y.append("CỤ THỂ: không có con số/giờ giấc nào (vd \"hai mươi phút cáp treo\", \"sáu giờ sáng\")")
    if len(gq) < 2: goi_y.append("CỤ THỂ: ít chi tiết giác quan (lạnh, gió, mùi, tiếng…) — tả cái người xem cảm được, không tả tính từ chung")
    if vv: goi_y.append(f"CỤ THỂ: tính từ chung/văn viết {vv} — thay bằng chi tiết thấy được")
    d_ct = max(0.0, min(2.0, d_ct))
    ct["cu_the"] = dict(diem=round(d_ct, 2), toi_da=2, con_so=so + gio, ten_rieng=rieng, giac_quan=gq, tinh_tu_chung=vv)

    # ===== KHẨU NGỮ (1,5)
    dem = [k for k in DEM if co(t, k)]
    dai = [len(chu(x)) for x in cau] or [0]
    tb = sum(dai) / len(dai)
    d_kn = 0.0
    if True:
        so_canh_dem = sum(1 for c_ in canh if any(co(c_["loi"].lower(), k) for k in DEM))
        d_kn += 0.75 * (so_canh_dem / max(1, len(canh)))
        d_kn += 0.5 if tb <= 18 else (0.25 if tb <= 24 else 0)
        d_kn += 0.25 if max(dai) <= 28 else 0
        if so_canh_dem < len(canh): goi_y.append(f"KHẨU NGỮ: {len(canh)-so_canh_dem}/{len(canh)} cảnh thiếu chữ đệm (nhé, đấy, ạ, luôn…)")
    if tb > 22: goi_y.append(f"KHẨU NGỮ: câu trung bình {tb:.0f} chữ — người thật nói câu ngắn hơn (≤ 18)")
    # câu cụt kiểu AI cuối câu = CHẶN; chữ miền Nam khi KOL giọng Bắc = CHẶN
    if True:
        for c_ in canh:
            for x in re.split(r"(?<=[.!?…])\s+", c_["loi"].strip()):
                if re.fullmatch(r"[\wÀ-ỹ]+ lắm[.!]?|(đẹp|vui|mát|yên|hay|xinh|ngon) (lắm|cực|xỉu)( luôn)?[.!]?", x.strip().lower()) or \
                        re.search(r",\s*(vui|đẹp|mát|yên|hay|ngon) lắm[.!]?$", x.strip().lower()):
                    chan.append(f"KHẨU NGỮ: {c_['id']} câu cụt kiểu AI \"{x.strip()}\" — nói đủ chủ ngữ (\"các cụ thích lắm đấy anh chị ạ\")")
    if GIONG_BAC:
        for k in NAM_BO:
            if co(t, k):
                chan.append(f"GIỌNG: có chữ miền Nam \"{k}\" — KOL giọng Bắc nói khác (kẹt xe → tắc đường), Muse dễ đọc giọng Nam")
    d_kn = min(1.5, d_kn)
    ct["khau_ngu"] = dict(diem=round(d_kn, 2), toi_da=1.5, chu_dem=dem, cau_tb=round(tb, 1))

    # ===== KÊU GỌI (1)
    cuoi = canh[-1]["loi"].lower() if canh else ""
    if not tl["keu_goi"]:
        d_kg = 1.0
    else:
        kg = [k for k in KEU_GOI if co(cuoi, k)]
        d_kg = 0.0
        if kg: d_kg += 0.6
        else: goi_y.append("KÊU GỌI: cảnh cuối chưa có MỘT hành động rõ (lưu, rủ, nhắn, bình luận, đặt)")
        if kg and any(co(cuoi, k) for k in LY_DO_KG): d_kg += 0.2
        if kg and (re.search(KIEU_MOC[2][1], cuoi) or any(co(cuoi, g) for g in GOI)): d_kg += 0.2
        if len(kg) > 2: d_kg -= 0.3; goi_y.append(f"KÊU GỌI: {len(kg)} hành động một lúc ({kg}) — tối đa HAI (vd lưu + bình luận), tốt nhất MỘT")
    d_kg = max(0.0, min(1.0, d_kg))
    ct["keu_goi"] = dict(diem=round(d_kg, 2), toi_da=1)

    # ===== câu sáo cấm
    sao = [k for k in SAO_CAM if k in t]
    for k in sao:
        chan.append(f"CÂU SÁO CẤM: \"{k}\" — video top không nói thế; viết lại bằng chi tiết thật")

    tong = round(d_moc + d_cham + d_ct + d_kn + d_kg, 2)
    return dict(diem=tong, the_loai=loai, chi_tiet=ct, chan=chan, goi_y=goi_y, so_chu=len(tu))


def in_ket_qua(kq, nguong):
    c = kq["chi_tiet"]
    print(f"ĐIỂM KỊCH BẢN: {kq['diem']}/10 (thể loại {kq['the_loai']}, {kq['so_chu']} chữ, ngưỡng {nguong})")
    print(f"  Móc 3 giây {c['moc']['diem']}/3 — \"{c['moc']['ba_giay']}\" — kiểu: {', '.join(c['moc']['kieu']) or 'KHÔNG CÓ'}")
    print(f"  Chạm {c['cham']['diem']}/2,5 — đau {c['cham']['noi_dau']} · muốn {c['cham']['uoc_muon']} · đồng cảm {c['cham']['dong_cam']} · bất ngờ {c['cham']['bat_ngo']} · gọi người xem {c['cham']['goi_nguoi_xem']} lần")
    print(f"  Cụ thể {c['cu_the']['diem']}/2 — số/giờ {c['cu_the']['con_so']} · tên riêng {c['cu_the']['ten_rieng']} · giác quan {c['cu_the']['giac_quan']} · tính từ chung {c['cu_the']['tinh_tu_chung']}")
    print(f"  Khẩu ngữ {c['khau_ngu']['diem']}/1,5 — chữ đệm {c['khau_ngu']['chu_dem']} · câu TB {c['khau_ngu']['cau_tb']} chữ")
    print(f"  Kêu gọi {c['keu_goi']['diem']}/1")
    for g in kq["goi_y"]: print("  sửa:", g)
    for x in kq["chan"]: print("  CHẶN:", x)


def dat(kq, nguong):
    return kq["diem"] >= nguong and not kq["chan"]


def kiem(thu_muc, nguong=NGUONG):
    """Cổng cho script khác: trả (ok, lý do). ok khi CHAM-KICH-BAN.json khớp mã băm lời hiện tại và đạt ngưỡng."""
    d = Path(thu_muc)
    canh, loai = doc_loi(d)
    dau = d / TEP_DAU
    if not dau.exists():
        return False, f"chưa chấm kịch bản: chạy cham_kich_ban.py \"{d}\" (cần ≥ {nguong}/10, không câu CHẶN)"
    j = json.loads(dau.read_text(encoding="utf-8"))
    if j.get("bam") != bam(canh):
        return False, "lời đã sửa sau lần chấm — chấm lại cham_kich_ban.py"
    if j.get("diem", 0) < nguong or j.get("chan"):
        return False, f"kịch bản {j.get('diem')}/10 < {nguong} hoặc còn CHẶN — viết lại theo references/cong-thuc-cham.md"
    return True, f"kịch bản {j['diem']}/10 đạt"


def tu_thu():
    tot = [{"id": "c1", "loi": "Lên Bà Nà mà chỉ chụp Cầu Vàng thì phí lắm đấy. Sáu giờ sáng, cáp treo còn vắng, mây lạnh lướt qua mặt luôn."},
           {"id": "c2", "loi": "Anh chị sợ đông đúng không? Đi chuyến đầu tiên là đỡ chen nhé, nhà có con nhỏ càng nên đi sớm."},
           {"id": "c3", "loi": "Lưu lại đi nhé, để lần sau đi Đà Nẵng mọi người khỏi mất cả buổi xếp hàng."}]
    xau = [{"id": "c1", "loi": "Xin chào các bạn, hôm nay mình sẽ cùng các bạn khám phá một điểm đến lý tưởng tuyệt vời."},
           {"id": "c2", "loi": "Nơi đây có không khí trong lành, cảnh đẹp như tranh, mang đến trải nghiệm khó quên."},
           {"id": "c3", "loi": "Đừng bỏ lỡ nhé."}]
    a, b = cham(tot, "review-dia-diem"), cham(xau, "review-dia-diem")
    print("Mẫu TỐT:"); in_ket_qua(a, NGUONG)
    print("\nMẫu XẤU:"); in_ket_qua(b, NGUONG)
    ok = dat(a, NGUONG) and not dat(b, NGUONG)
    print("\nTỰ THỬ:", "ĐẠT (tốt qua, xấu bị chặn)" if ok else "HỎNG — sửa thước")
    sys.exit(0 if ok else 1)



def dat_giong(duong):
    """Đọc video.json cạnh lời: giong = nam thì không chặn chữ miền Nam."""
    global GIONG_BAC
    p = Path(duong); d = p if p.is_dir() else p.parent
    try:
        vj = json.loads((d / "video.json").read_text(encoding="utf-8"))
        GIONG_BAC = str(vj.get("giong", "bac")).lower() != "nam"
    except Exception:
        GIONG_BAC = True


if __name__ == "__main__":
    for _l in (sys.stdout, sys.stderr):
        try:
            _l.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); sys.exit(0)
    if a[0] == "--tu-thu": tu_thu()
    nguong = float(a[a.index("--nguong") + 1]) if "--nguong" in a else NGUONG
    if a[0] == "kiem":
        dat_giong(a[1])
        ok, ly_do = kiem(a[1], nguong)
        print(("QUA" if ok else "CHẶN") + ": " + ly_do); sys.exit(0 if ok else 1)
    dat_giong(a[0])
    tl = a[a.index("--the-loai") + 1] if "--the-loai" in a else None
    canh, loai = doc_loi(a[0], tl)
    kq = cham(canh, loai)
    _c, _g = soat_nguon(canh, tim_nguon(a[0])); kq["chan"] += _c; kq["goi_y"] += _g
    if "--json" in a: print(json.dumps(kq, ensure_ascii=False, indent=1))
    else: in_ket_qua(kq, nguong)
    p = Path(a[0]); thu_muc = p if p.is_dir() else p.parent
    if "--khong-ghi" not in a and (p.is_dir() or p.name == "loi.json"):
        noi_dung = json.dumps(dict(kq, bam=bam(canh), nguong=nguong, luc=time.strftime("%Y-%m-%d %H:%M")), ensure_ascii=False, indent=1)
        (thu_muc / TEP_DAU).write_text(noi_dung, encoding="utf-8")
        lan = thu_muc / "phieu"; lan.mkdir(exist_ok=True)
        n = 1 + max([int(m.group(1)) for f in lan.glob("cham-kich-ban-lan*.json") for m in [re.search(r"lan(\d+)", f.stem)] if m] or [0])
        (lan / f"cham-kich-ban-lan{n}.json").write_text(noi_dung, encoding="utf-8")
        print(f"Ghi {TEP_DAU} (mới nhất) + phieu/cham-kich-ban-lan{n}.json (lưu vết, không ghi đè)")
    if dat(kq, nguong):
        print(f"QUA máy chấm kịch bản ({kq['diem']}/10). Vẫn phải qua người soi lời."); sys.exit(0)
    print(f"CHẶN: kịch bản {kq['diem']}/10 (cần ≥ {nguong}, không câu CHẶN) — KHÔNG gửi Muse. Viết lại theo references/cong-thuc-cham.md."); sys.exit(1)
