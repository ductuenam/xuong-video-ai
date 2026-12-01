"""Lập bang.json từ bang-nhap.json: đổi mốc ghi bằng LỜI NÓI sang giây, thêm phụ đề, rồi kiểm bảng.
  python lap_bang.py "<dự án>"

Trong bang-nhap.json, mốc giờ (tu, den, tu_giay, tu_dau, go_tu) là số giây như bảng cảnh thường, hoặc một chuỗi:
  "@cụm từ"         lúc bắt đầu nói cụm từ đó            "@cụm từ|het"   lúc nói xong cụm từ
  "@cụm từ#2"       lần nói thứ hai                       "@cụm từ+0.2"   muộn hơn 0,2 giây ("-0.1" là sớm hơn)
Chuỗi luôn tính theo lời trong moc.json, nên đổi giọng thì chỉ cần khớp lời lại và chạy lại tệp này.
Script tự đổi sang đúng gốc giờ: cảnh tính từ đầu video, lớp tính từ đầu cảnh, từ hoặc nút trong lớp tính từ đầu lớp.
Riêng "man-hinh"/"nen-video" có tu_giay là giây của chính tư liệu, "nen-video" có doan tính từ đầu lớp: hai chỗ này chỉ ghi số.

"phu_de": [["dòng 1", "dòng 2"], ["dòng 1"], ...] (không bắt buộc, chỉ cho bảng một cảnh): mỗi mục một lần hiện, tối đa 2 dòng,
đúng thứ tự và đúng lời đã duyệt. Hiện sớm 0,03 giây, tắt sau câu tối đa 0,15 giây, không chồng câu sau.
"""
import json
import re
import sys
from pathlib import Path

from xuong_chung import GOC
from chung import doc, ghi
from moc_giong import chuan

MOC = {"tu", "den", "tu_giay", "tu_dau", "go_tu"}
NEN = {"kem", "den", "do", "xanh", "hoang-hon", "trang"}
CHUYEN = {"cat", "mo", "quet", "quet-xuong"}
TEP = re.compile(r"(?i)\.(mp4|mov|webm|mkv|jpe?g|png|webp)$")


def tim(tu, cum, lan=1, tu_vi_tri=0):
    """Vị trí (đầu, cuối) của cụm từ. So trên chữ ghép liền nên "5.000" khớp cả khi máy tách thành "5" và "000"."""
    dich, dem = chuan(cum), 0
    for i in range(tu_vi_tri, len(tu)):
        s, k = "", i
        while k < len(tu) and len(s) < len(dich) and dich.startswith(s):
            s += chuan(tu[k]["w"])
            k += 1
        if dich and s == dich:
            dem += 1
            if dem == lan:
                return i, k - 1
    sys.exit(f"✘ Không thấy cụm \"{cum}\"{f' (lần {lan})' if lan > 1 else ''} trong lời đã khớp. Ghi đúng chữ trong loi-duyet.txt.")


def giay(v, tu):
    m = re.fullmatch(r"@(.+?)(?:#(\d+))?(\|het)?([+-]\d+(?:\.\d+)?)?", v)
    if not m:
        sys.exit(f"✘ Mốc không hiểu được: {v}")
    i, k = tim(tu, m[1], int(m[2] or 1))
    return (tu[k]["e"] if m[3] else tu[i]["t"]) + float(m[4] or 0)


def doi(x, goc, tu):
    """Đổi các mốc @ trong một khối về giây tính từ `goc`."""
    if isinstance(x, list):
        return [doi(v, goc, tu) for v in x]
    if not isinstance(x, dict):
        return x
    return {k: round(giay(v, tu) - goc, 2) if k in MOC and isinstance(v, str) and v.startswith("@") else doi(v, goc, tu)
            for k, v in x.items()}


def phu_de(ds, tu):
    ra, vi_tri, moc = [], 0, []
    for dong in ds:
        if not 1 <= len(dong) <= 2:
            sys.exit(f"✘ Phụ đề chỉ 1 đến 2 dòng: {dong}")
        i, k = tim(tu, " ".join(dong), 1, vi_tri)
        moc.append((tu[i]["t"], tu[k]["e"], dong))
        vi_tri = k + 1
    for n, (a, b, dong) in enumerate(moc):
        sau = moc[n + 1][0] if n + 1 < len(moc) else 99999
        ra.append({"loai": "phu-de-dong", "tu": round(a - 0.03, 2), "den": round(min(b + 0.15, sau - 0.03), 2), "thoat": 0.1,
                   "dong": dong, "y": 1470, "co": 54, "x": 120, "w": 840})
    return ra


def kiem(bang, da):
    ma = (GOC / "assets" / "engine" / "src" / "DoHoa.tsx").read_text(encoding="utf-8")
    khoi = ma[ma.index("const DANH_SACH"):]
    cac_lop = set(re.findall(r"(?:'([\w-]+)'|\b(\w+)): [A-Z]\w+[,\s}]", khoi[:khoi.index("};")]))
    cac_lop = {a or b for a, b in cac_lop}
    net = (GOC / "assets" / "engine" / "src" / "thanh-phan" / "netBieuTuong.ts").read_text(encoding="utf-8")
    bieu_tuong = set(re.findall(r"^  (\w+): \[", net, re.M))
    loi, truoc = [], 0.0

    def quet(x, noi, loai):
        if isinstance(x, list):
            for v in x:
                quet(v, noi, loai)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k in MOC and isinstance(v, (int, float)) and v < 0:
                    loi.append(f"{noi}: {k} = {v}, mốc rơi trước khi cảnh hoặc lớp bắt đầu")
                if isinstance(v, str):
                    if k in ("nguon", "anh") and TEP.search(v) and not (da / "tu-lieu" / v).is_file():
                        loi.append(f"{noi}: không thấy {v} trong thư mục tu-lieu")
                    if (k == "bieu_tuong" or (k == "ten" and loai == "bieu-tuong")) and v not in bieu_tuong:
                        loi.append(f"{noi}: không có biểu tượng {v}. Dùng một trong: {', '.join(sorted(bieu_tuong))}")
                quet(v, noi, loai)

    for c in bang["canh"]:
        noi = f"cảnh {c['id']}"
        if abs(c["tu"] - truoc) > 0.02:
            loi.append(f"{noi}: bắt đầu {c['tu']} nhưng cảnh trước kết thúc {truoc}")
        if c["den"] <= c["tu"]:
            loi.append(f"{noi}: kết thúc trước khi bắt đầu")
        truoc = c["den"]
        if c.get("nen") not in NEN:
            loi.append(f"{noi}: nền {c.get('nen')} không có. Dùng: {', '.join(sorted(NEN))}")
        if c.get("chuyen", "cat") not in CHUYEN:
            loi.append(f"{noi}: chuyển cảnh {c['chuyen']} không có. Dùng: {', '.join(sorted(CHUYEN))}")
        for l in c["lop"]:
            if l.get("loai") not in cac_lop:
                loi.append(f"{noi}: loại hình {l.get('loai')} không có. Dùng: {', '.join(sorted(cac_lop))}")
                continue
            if "den" in l and l["den"] <= l.get("tu", 0):
                loi.append(f"{noi}: lớp {l['loai']} kết thúc ({l['den']}) trước khi bắt đầu ({l.get('tu', 0)})")
            quet(l, f"{noi}, lớp {l['loai']}", l["loai"])
    if abs(truoc - bang["giay"]) > 0.02:
        loi.append(f"cảnh cuối kết thúc {truoc} nhưng video dài {bang['giay']}")
    return loi


def lap(da):
    nhap = doc(da / "bang-nhap.json")
    moc = doc(da / "moc.json")
    tu = moc.get("tu_chuan") or moc["tu"]
    canh = []
    for c in nhap["canh"]:
        dau = doi({k: v for k, v in c.items() if k != "lop"}, 0, tu)
        lop = []
        for l in c["lop"]:
            vo = doi({k: v for k, v in l.items() if k in ("tu", "den")}, dau["tu"], tu)
            lop.append({**doi({k: v for k, v in l.items() if k not in vo}, dau["tu"] + vo.get("tu", 0), tu), **vo})
        canh.append({**dau, "lop": lop})
    if nhap.get("phu_de"):
        if len(canh) != 1:
            sys.exit("✘ phu_de chỉ dùng khi bảng có đúng một cảnh.")
        canh[0]["lop"] += phu_de(nhap["phu_de"], tu)
    bang = {"giay": nhap["giay"], "canh": canh}
    loi = kiem(bang, da)
    if loi:
        sys.exit("✘ Bảng cảnh có lỗi:\n  - " + "\n  - ".join(loi))
    ghi(da / "bang.json", bang, 1)
    print(f"✔ Bảng cảnh: {len(canh)} cảnh, {sum(len(c['lop']) for c in canh)} lớp, {bang['giay']} giây")
    return bang


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        lap(Path(sys.argv[1]).resolve())
    except (KeyError, json.JSONDecodeError, FileNotFoundError) as e:
        sys.exit(f"✘ Thiếu hoặc sai mục: {e}")
