"""In ra độ lệch giữa mốc chữ trong bảng cảnh và lời đọc.

  python -X utf8 lech_moc.py --bang <bang.json> --loi <loi.txt> [--tu <moc_giong.json>] [--nguong 0.5]

--loi: tệp lời có mốc câu, dòng dạng  [00:05.80 -> 00:11.68] nội dung  (mm:ss.xx). moc_giong.py --loi-ra ghi tệp này.
--tu (không bắt buộc): mốc từng từ do moc_giong.py ghi (dùng "tu_chuan", là lời đúng gióng vào mốc máy nghe; không có thì dùng "tu").
   Có tệp này thì mỗi chữ trong bảng được so với từ nói tương ứng gần nhất (trong ±4 giây):
   lệch = giây chữ hiện - giây từ được nói (âm = chữ hiện sớm).
   Không có thì chỉ so với CÂU: báo chữ rơi ở đâu trong câu và báo "NGOÀI CÂU" nếu mốc cách mọi câu quá --nguong giây.
Neo: mặc định chữ được so với TỪ ĐẦU của nó. Chữ minh họa một từ khác trong lời thì khai "neo": "<từ>" ở từ, lớp hoặc nút
   trong bảng (ví dụ nhãn phụ đề đứng cạnh từ "thuê"). "neo": "" nghĩa là chữ trang trí, không có lời tương ứng, bỏ qua.
Mã thoát: 0 = không có mốc nào vượt ngưỡng, 1 = có mốc lệch/ngoài câu, 2 = lỗi đầu vào. Chỉ đọc tệp, không ghi gì.
"""
import argparse
import json
import re
import sys
import unicodedata

SO_THANH_CHU = {"2": "hai", "3": "ba", "4": "bon", "5": "nam"}  # "2D" đọc là "hai chiều"


def chuan(s):
    """Chữ thường, bỏ dấu và ký tự không phải chữ/số: để so được cả khi máy nhận tiếng đọc sai dấu."""
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


def dang_tu(w):
    """Các dạng chuẩn hóa chấp nhận được cho một từ trong bảng ("3D" khớp cả "3" và "ba")."""
    c = chuan(w)
    if len(c) > 1 and c[:-1].isdigit() and c.endswith("d"):
        c = c[:-1]
        return {c + "d", c, SO_THANH_CHU.get(c, c)}
    return {c, SO_THANH_CHU.get(c, c)}


def doc_loi(p):
    ds = []
    for d in open(p, encoding="utf-8"):
        m = re.match(r"\s*\[(\d+):(\d+\.\d+)\s*->\s*(\d+):(\d+\.\d+)\]\s*(.*)", d)
        if m:
            a = int(m[1]) * 60 + float(m[2])
            b = int(m[3]) * 60 + float(m[4])
            ds.append((a, b, m[5].strip()))
    return ds


def cac_moc(bang):
    """Trả danh sách (giây tuyệt đối, chữ, nhãn cảnh, neo) cho mọi chữ trong bảng. neo: None = từ đầu; "" = bỏ qua."""
    ra = []
    for c in bang["canh"]:
        for l in c["lop"]:
            t0 = c["tu"] + l.get("tu", 0)
            nhan = f"{c['id']}"
            loai = l["loai"]
            neo_l = l.get("neo")
            if loai == "tieu-de":
                dem = 0
                for d in l["dong"]:
                    ws = d["tu"].split(" ") if isinstance(d["tu"], str) else d["tu"]
                    for w in ws:
                        w = {"t": w} if isinstance(w, str) else w
                        if w.get("tu") is not None:
                            tw = w["tu"]
                        else:
                            tw = l.get("tu_dau", 0) + dem * l.get("nhip", 0.16)
                            dem += 1
                        ra.append((t0 + tw, w["t"], nhan, w.get("neo", neo_l)))
            elif loai == "phu-de":
                ra.append((t0, " ".join(x if isinstance(x, str) else x["t"] for x in l["chu"]), nhan + " (phụ đề)", neo_l))
            elif loai == "the" and l.get("tieu_de"):
                ra.append((t0, l["tieu_de"], nhan + " (thẻ)", neo_l))
            elif loai == "trich-dan":
                moc = l.get("moc")
                bd = moc[0][0] if moc else l.get("go_tu", 0)
                kt = moc[-1][0] if moc else l.get("go_tu", 0) + len(l["van_ban"]) / l.get("toc_do", 36)
                ra.append((t0 + bd, "[bắt đầu gõ] " + l["van_ban"][:30], nhan, neo_l))
                ra.append((t0 + kt, "[gõ xong] " + l["van_ban"][-24:], nhan, "sức" if neo_l is None else neo_l))
            elif loai == "so-do":
                for n in l["nut"]:
                    lab = n.get("nhan") or n.get("tieu")
                    if lab:
                        ra.append((t0 + n.get("tu", 0), lab, nhan + " (nút)", n.get("neo", neo_l)))
    return sorted(ra, key=lambda r: r[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bang", required=True)
    ap.add_argument("--loi", required=True)
    ap.add_argument("--tu")
    ap.add_argument("--nguong", type=float, default=0.5)
    a = ap.parse_args()
    try:
        bang = json.load(open(a.bang, encoding="utf-8"))
        loi = doc_loi(a.loi)
        tu = json.load(open(a.tu, encoding="utf-8")) if a.tu else None
        if isinstance(tu, dict):  # tệp do moc_giong.py ghi
            tu = tu.get("tu_chuan") or tu["tu"]
    except (OSError, ValueError, KeyError) as e:
        print(f"Lỗi đầu vào: {e}")
        return 2
    xau = 0
    print(f"{'giây':>7}  {'chữ':<34} {'lệch/vị trí':<26} câu lời gần nhất")
    for t, chu, nhan, neo in cac_moc(bang):
        if neo == "":
            print(f"{t:7.2f}  {chu[:33]:<34} {'(trang trí, bỏ qua)':<26}")
            continue
        ghi, canh_bao = "", False
        if tu:
            # So với từ neo (nếu khai) hoặc từ ĐẦU của chữ; không thấy thì thử các từ kế tiếp.
            for tok in ([neo] if neo else chu.split()):
                dang = dang_tu(tok) - {""}
                if not dang:
                    continue
                ung = [x for x in tu if chuan(x["w"]) in dang and abs(x["t"] - t) <= 4]
                if ung:
                    x = min(ung, key=lambda x: abs(x["t"] - t))
                    lech = t - x["t"]
                    ghi = f"{lech:+.2f} s so với '{tok}'"
                    canh_bao = abs(lech) > a.nguong
                    break
        c = next((s for s in loi if s[0] - 0.05 <= t <= s[1] + 0.05), None)
        if c is None:
            gan = min(loi, key=lambda s: min(abs(s[0] - t), abs(s[1] - t)), default=None)
            kc = min(abs(gan[0] - t), abs(gan[1] - t)) if gan else 0
            if not ghi:
                ghi = f"NGOÀI CÂU ({kc:.1f} s)"
                canh_bao = kc > a.nguong
            c = gan
        elif not ghi:
            ghi = f"{(t - c[0]) / max(0.01, c[1] - c[0]) * 100:3.0f}% trong câu"
        xau += canh_bao
        cau = f"[{c[0]:.1f}-{c[1]:.1f}] {c[2][:48]}" if c else ""
        print(f"{t:7.2f}  {chu[:33]:<34} {('!! ' if canh_bao else '') + ghi:<26} {cau}")
    print(f"\n{xau} mốc vượt ngưỡng {a.nguong} s")
    return 1 if xau else 0


if __name__ == "__main__":
    sys.exit(main())
