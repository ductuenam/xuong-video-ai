"""Đổi y-canh.json (AI soạn theo số dòng lời) thành bảng cảnh có giây, và chép ảnh, cảnh cần dùng vào public/do-hoa/.
Khuôn y-canh.json: references/bang-canh.md. lam_video.py gọi tệp này, không cần chạy riêng.
Ghi props.json, timeline.json, moc.txt, moc-net.txt, nhac.txt, kenh-rieng.json đúng khuôn mà dung.py, tron_am.py đang đọc."""
import json
import re
import shutil
import sys
from pathlib import Path

from xuong_chung import CU  # noqa: F401 - thêm đường dẫn tới script của xưởng
import kho_am
from chung import doc, ghi, ho_so, kho_canh

GOC = Path(__file__).resolve().parents[1]
BIEU_TUONG = set(re.findall(r"^  '([a-z-]+)': 'M", (GOC / "engine" / "src" / "BieuTuong.tsx").read_text(encoding="utf-8"), re.M))
DUOI_ANH = {".jpg", ".jpeg", ".png", ".webp"}
DAI_TOI_DA = {"dong": 24, "tieu_de": 28, "ten": 24, "phu": 34, "chu": 32, "y": 30}  # số ký tự để chữ vẫn đủ lớn trên điện thoại
NEN = ("nguoi", "mau", "anh", "canh")
VI_TRI = ("tren", "giua", "duoi")


def tuong_phan(a, b):
    def sang(m):
        c = [int(m[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    x, y = sorted((sang(a), sang(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def lap(da):
    da = Path(da)
    loi = []
    y = doc(da / "y-canh.json")
    P = doc(da / "phu-de.json")
    co_nguoi = "giong" not in doc(da / "doan.json")
    het = P[-1]["end"]
    # Video người nói dừng đúng lúc hết hình (không kéo dài bằng khung đứng yên); video đồ họa giữ thêm 1,2 giây.
    tong = doc(da / "edl-master.json")[-1][1] if co_nguoi else het + 1.2
    tong = int(tong * 30) / 30
    h = ho_so(da)

    def giay(x):
        """Số dòng (đếm từ 1) hoặc [số dòng, giây cộng thêm] -> giây của video."""
        so, them = x if isinstance(x, list) else (x, 0)
        if not isinstance(so, int) or not 1 <= so <= len(P):
            loi.append(f"không có dòng lời số {so} (lời có {len(P)} dòng)")
            return 0.0
        return P[so - 1]["start"] + them

    def kiem_chu(ten, chu, cho):
        for t in chu if isinstance(chu, list) else [chu]:
            t = str(t).replace("*", "")
            if len(t) > DAI_TOI_DA[ten]:
                loi.append(f"{cho}: «{t}» dài {len(t)} ký tự (tối đa {DAI_TOI_DA[ten]}), rút gọn hoặc tách dòng")

    # Phong cách và màu
    f_pc = GOC / "phong-cach" / f"{y.get('phong_cach', 'sang-am')}.json"
    if not f_pc.is_file():
        sys.exit(f"✘ Không có phong cách '{f_pc.stem}'. Đang có: {', '.join(sorted(p.stem for p in f_pc.parent.glob('*.json')))}")
    mau = doc(f_pc)
    if y.get("mau_nhan"):
        mau["nhan"] = y["mau_nhan"]
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", mau["nhan"]):
        loi.append(f"mau_nhan '{mau['nhan']}' phải có dạng #RRGGBB")
    else:
        for nen, ten in ((mau["nen"], "nền"), (mau["nen_2"], "nền"), (mau["the"], "thẻ"), ("#FFFFFF", "biểu tượng trắng")):
            if tuong_phan(mau["nhan"], nen) < 3:
                loi.append(f"màu nhấn {mau['nhan']} khó nhìn cạnh {ten} ({tuong_phan(mau['nhan'], nen):.1f}:1, cần từ 3:1): chọn màu khác hoặc bỏ mau_nhan")
                break

    # Cảnh
    ra = da / "public" / "do-hoa"
    shutil.rmtree(ra, ignore_errors=True)
    ra.mkdir(parents=True)
    ds, kho = y["canh"], None
    if ds[0]["tu"] != 1:
        loi.append("cảnh đầu phải có \"tu\": 1")
    dau = [0.0] + [giay(c["tu"]) for c in ds[1:]]
    cuoi = dau[1:] + [tong]
    canh = []
    for i, (c, t0, t1) in enumerate(zip(ds, dau, cuoi), 1):
        cho, nen = f"cảnh {i}", c.get("nen", "nguoi" if co_nguoi else "mau")
        if t1 - t0 < 0.5:
            loi.append(f"{cho}: chỉ dài {t1 - t0:.1f} giây hoặc đặt sai thứ tự (\"tu\" phải tăng dần)")
        x = {"nen": nen, "tu": round(t0, 3), "den": round(t1, 3), "phu_de": c.get("phu_de", True), "lop": []}
        x.update({k: c[k] for k in ("fx", "fy", "am") if k in c})
        if nen not in NEN or nen == "nguoi" and not co_nguoi:
            loi.append(f"{cho}: nền '{nen}' không dùng được ở video này")
        elif nen == "nguoi":
            x.update(tep="master.mp4", tu_giay=x["tu"])
        elif nen == "anh":
            p = Path(c.get("tep", ""))
            p = p if p.is_absolute() else da / p
            if not p.is_file() or p.suffix.lower() not in DUOI_ANH:
                loi.append(f"{cho}: không thấy ảnh '{p}' hoặc không phải ảnh jpg, png, webp")
            else:
                x["tep"] = f"do-hoa/anh-{i}{p.suffix.lower()}"
                shutil.copy2(p, da / "public" / x["tep"])
        elif nen == "canh":
            kho = kho or kho_canh(h)[1]
            k = kho.get(c.get("ma"))
            dai = kho_am.do_dai(k["file"]) if k else None
            if not k:
                loi.append(f"{cho}: kho cảnh không có mã '{c.get('ma')}' (xem tai-nguyen/canh/CHI_MUC.md)")
            elif dai and t1 - t0 > dai:
                loi.append(f"{cho}: dài {t1 - t0:.1f} giây nhưng cảnh {c['ma']} chỉ có {dai:.1f} giây, chia cảnh ngắn lại")
            else:
                x["tep"] = f"do-hoa/canh-{i}.mp4"
                shutil.copy2(k["file"], da / "public" / x["tep"])
                # cùng vị trí, cùng ý nghĩa với nhãn của video-ngan-nguoi-noi: nói rõ cảnh AI, che dấu ở góc
                ten = str(h.get("ten", "")).strip()
                x["nhan_ai"] = [t for t in ("" if ten.upper() == "TÊN KÊNH" else ten[:16], h.get("nhanCanhAI") or "Cảnh AI minh họa") if t]
        for l in c.get("lop", []):
            loai = l.get("loai")
            z = {k: v for k, v in l.items() if k not in ("luc", "het")}
            z["tu"] = round(max(0.0, giay(l["luc"]) - t0), 3) if "luc" in l else 0.0
            z["den"] = round(min(t1, giay(l["het"])) - t0, 3) if "het" in l else round(t1 - t0, 3)
            if z["den"] - z["tu"] < 0.5 or "luc" in l and not t0 - 0.05 <= giay(l["luc"]) < t1:
                loi.append(f"{cho}, lớp {loai}: \"luc\"/\"het\" nằm ngoài cảnh hoặc lớp ngắn hơn 0,5 giây")

            def moc(m):
                g = giay(m["luc"])
                if not t0 - 0.05 <= g < t1:
                    loi.append(f"{cho}: «{m.get('ten')}» hiện ở dòng {m['luc']}, nằm ngoài cảnh")
                return {**m, "luc": round(max(0.0, g - t0 - z["tu"]), 3)}

            if l.get("vi_tri", "giua") not in VI_TRI:
                loi.append(f"{cho}: vi_tri phải là một trong {', '.join(VI_TRI)}")
            elif nen == "nguoi" and (loai in ("cac-buoc", "so-sanh") or l.get("vi_tri", "giua") == "giua"):
                loi.append(f"{cho}: lớp {loai} che mặt người nói; dùng vi_tri \"tren\"/\"duoi\", hoặc đổi cảnh sang nền màu")
            if loai == "chu":
                kiem_chu("dong", l["dong"], cho)
                if not 1 <= len(l["dong"]) <= 3:
                    loi.append(f"{cho}: lớp chu có 1–3 dòng")
            elif loai == "so":
                kiem_chu("chu", l.get("chu", ""), cho)
                if isinstance(l.get("so"), bool) or not isinstance(l.get("so"), (int, float)):
                    loi.append(f"{cho}: \"so\" phải là số, phần chữ (%, giờ...) để ở \"hau_to\"")
            elif loai == "cac-buoc":
                if not 2 <= len(l["muc"]) <= 5:
                    loi.append(f"{cho}: cac-buoc có 2–5 mục")
                kiem_chu("tieu_de", l.get("tieu_de", ""), cho)
                for m in l["muc"]:
                    kiem_chu("ten", m["ten"], cho)
                    kiem_chu("phu", m.get("phu", ""), cho)
                    if m.get("bieu_tuong") and m["bieu_tuong"] not in BIEU_TUONG:
                        loi.append(f"{cho}: không có biểu tượng '{m['bieu_tuong']}'. Đang có: {', '.join(sorted(BIEU_TUONG))}")
                z["muc"] = [moc(m) for m in l["muc"]]
            elif loai == "so-sanh":
                if len(l["ben"]) != 2 or any(not 1 <= len(b["y"]) <= 4 for b in l["ben"]):
                    loi.append(f"{cho}: so-sanh có đúng 2 bên, mỗi bên 1–4 ý")
                kiem_chu("tieu_de", l.get("tieu_de", ""), cho)
                for b in l["ben"]:
                    kiem_chu("ten", b["ten"], cho)
                    kiem_chu("y", b["y"], cho)
                z["ben"] = [moc(b) for b in l["ben"]]
            else:
                loi.append(f"{cho}: không có loại lớp '{loai}' (chu, so, cac-buoc, so-sanh)")
            x["lop"].append(z)
        canh.append(x)

    # Phụ đề: giữ dòng tới lúc dòng sau vào nếu chỉ hở ngắn, để chữ không chớp tắt
    phu = [dict(p) for p in P]
    for a, b in zip(phu, phu[1:]):
        if b["start"] - a["end"] < 0.6:
            a["end"] = b["start"]
    phu[-1]["end"] = min(tong, phu[-1]["end"] + 0.5)
    phu_y = y.get("phu_de_y", 1500 if co_nguoi else 1390)  # người nói: đặt ở vùng áo, dưới cằm
    if not 1360 <= phu_y <= 1580:
        loi.append("phu_de_y phải từ 1360 (cao) đến 1580 (thấp) để không đè hình và không lọt vào vùng nút của ứng dụng")
    for i, p in enumerate(P, 1):
        if len(p["text"].split()) < 2 or len(p["text"]) > 34:
            loi.append(f"dòng lời {i} «{p['text']}» " + ("quá dài" if len(p["text"]) > 34 else "chỉ có một chữ") +
                       ": sửa chỗ xuống dòng trong loi.txt (2 chữ trở lên, tối đa 34 ký tự) rồi chạy bước khop")

    # Nhạc: chỉ nhận bài có trong kho và rõ quyền dùng; "khong" là chỉ có giọng
    nhac = str(y.get("nhac") or "").strip()
    rieng = doc(da / "kenh-rieng.json") if (da / "kenh-rieng.json").exists() else {}
    rieng["nhacDuoiGiong"] = y.get("nhac_duoi_giong", 20)
    rieng["tiengChuyenCanh"] = ""  # chỉ phát tiếng ở cảnh có khai "am", không tự thêm
    if nhac == "khong":
        # tron_am.py luôn cần một bài: hạ tới mức không nghe thấy
        nhac, rieng["nhacDuoiGiong"] = next((r["ma"] for r in kho_am.doc_chi_muc("nhac") if not kho_am.quyen(r)), "NH0001"), 120
    r = kho_am.tim("nhac", nhac)
    if not r or not r["_file"].is_file() or kho_am.quyen(r):
        loi.append(f"nhạc '{nhac}': " + (kho_am.quyen(r) or "thiếu tệp" if r else "không có trong tai-nguyen/nhac/CHI_MUC.md") + "; chọn bài khác, hoặc ghi \"khong\"")
    for x in canh:
        if x.get("am"):
            a = kho_am.tim("am", x["am"])
            if not a or kho_am.quyen(a):
                loi.append(f"tiếng '{x['am']}': " + (kho_am.quyen(a) if a else "không có trong tai-nguyen/am/CHI_MUC.md"))

    if loi:
        sys.exit("✘ BẢNG CẢNH CHƯA ĐÚNG, chưa dựng:\n  " + "\n  ".join(dict.fromkeys(loi)))
    (da / "nhac.txt").write_text(nhac, encoding="utf-8")
    ghi(da / "kenh-rieng.json", rieng, 1)
    ghi(da / "props.json", {"giay": tong, "mau": mau, "canh": canh, "phuDe": phu, "phuDeY": phu_y})
    ghi(da / "timeline.json", {"tong": tong, "het_tieng": het, "moc": [x["tu"] for x in canh if x.get("am")]})
    (da / "moc.txt").write_text(",".join(str(round((x["tu"] + x["den"]) / 2, 1)) for x in canh), encoding="utf-8")
    net = [round((x["tu"] + x["den"]) / 2, 1) for x in canh if x["nen"] == "nguoi"]
    (da / "moc-net.txt").write_text(",".join(map(str, net)), encoding="utf-8")
    print(f"✔ bảng cảnh: {len(canh)} cảnh, {tong:.1f} giây, nhạc {y['nhac']}")


if __name__ == "__main__":
    try:
        lap(sys.argv[1])
    except (KeyError, json.JSONDecodeError) as e:
        sys.exit(f"✘ y-canh.json thiếu hoặc sai mục: {e}")
