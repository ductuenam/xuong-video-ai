"""Lấy mốc từng từ và từng câu của một tệp giọng bằng bộ nghe của xưởng (whisper_vi.py, mô hình đã cài sẵn).

  python -X utf8 moc_giong.py --giong <tệp âm thanh> --ra <tep.json> [--kich-ban <lời đọc.txt>] [--loi-ra <loi.txt>] [--do-song]
  python -X utf8 moc_giong.py --co-san <tep.json> --kich-ban <lời đọc.txt> --ra <tep-moi.json>   (không nhận tiếng lại)

Ra: {"thoi_luong": giây, "tu": [{"t","e","w"}] (chữ máy nghe được), "cau": [{"t","e","van"}],
     "tu_chuan": [{"t","e","w"}] (khi có --kich-ban)}.
--kich-ban: lời đọc ĐÚNG (bản người viết). Máy nghe nhầm dấu hoặc từ (chuyển -> truyền, 2 chiều -> 2 triệu) nên gióng
các từ của lời đúng vào mốc máy nghe được (so khớp theo dãy; đoạn nghe sai được chia đều theo thời gian). lech_moc.py ưu tiên
dùng "tu_chuan".
--do-song: máy hay báo từ đầu câu sớm hơn tiếng thật vài phần mười giây. Với từ đứng sau khoảng nghỉ từ 0,25 giây, đo lại
chỗ tiếng bắt đầu trên sóng âm và lấy mốc đó (mốc máy nghe giữ ở "t_goc"). Cần --giong và --kich-ban. Chỉ đọc tệp giọng và lời, không sửa chúng.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
import unicodedata

import numpy as np

import xuong_chung  # noqa: F401  (thêm đường dẫn tới script của xưởng)
from whisper_vi import doc_am_thanh, nghe


def chuan(s):
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)))


def gióng(tu, kich_ban):
    """Gióng các từ của lời đúng vào mốc của máy. tu = [{"t","e","w"}]; trả list cùng dạng với từ của lời đúng."""
    s_goc = re.findall(r"[^\W_]+(?:[.,][^\W_]+)*", kich_ban, flags=re.UNICODE)
    a_n = [chuan(x["w"]) for x in tu]
    s_n = [chuan(x) for x in s_goc]
    ra = [None] * len(s_goc)
    sm = difflib.SequenceMatcher(None, a_n, s_n, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(j2 - j1):
                ra[j1 + k] = {"t": tu[i1 + k]["t"], "e": tu[i1 + k]["e"], "w": s_goc[j1 + k]}
        elif tag in ("replace", "insert"):
            if i2 > i1:
                t0, t1 = tu[i1]["t"], tu[i2 - 1]["e"]
            else:  # lời đúng có từ mà máy bỏ sót: lấy khoảng giữa hai từ kề
                t0 = tu[i1 - 1]["e"] if i1 > 0 else 0.0
                t1 = tu[i1]["t"] if i1 < len(tu) else t0 + 0.3 * (j2 - j1)
            n = j2 - j1
            for k in range(n):
                ra[j1 + k] = {"t": round(t0 + (t1 - t0) * k / n, 2), "e": round(t0 + (t1 - t0) * (k + 1) / n, 2), "w": s_goc[j1 + k]}
    return [x for x in ra if x]


def do_song(tu, giong):
    """Từ sau khoảng nghỉ >= 0,25 s: tìm chỗ sóng âm vượt -42 dB sau ít nhất 80 ms dưới -48 dB, trong khoảng -0,15..+0,55 s."""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", giong, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32)
    hop = 480
    n = len(x) // hop
    e = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)

    def bat_dau(t):
        for i in range(int(max(0, (t - 0.15) * 100)), min(int((t + 0.55) * 100), n - 1)):
            truoc = e[max(0, i - 8):i]
            if e[i] < -42 <= e[i + 1] and len(truoc) and truoc.max() < -48:
                return i * 0.01 + 0.01

    ra = []
    for i, w in enumerate(tu):
        sau_nghi = w["t"] - (tu[i - 1]["e"] if i else -9) >= 0.25
        moi = bat_dau(w["t"]) if sau_nghi else None
        moi = w["t"] if moi is None else round(float(moi), 2)
        if abs(moi - w["t"]) > 0.02:
            print(f"  {w['w']}: máy nghe {w['t']:.2f} -> sóng âm {moi:.2f}")
        ra.append({**w, "t": moi, "t_goc": w["t"]})
    return ra


def nhan_tieng(a):
    tu, cau = [], []
    for s in nghe(a.giong, vad=False):
        cau.append({"t": round(s["start"], 2), "e": round(s["end"], 2), "van": s["text"].strip()})
        for w in s["words"]:
            tu.append({"t": round(w["start"], 2), "e": round(w["end"], 2), "w": w["word"].strip()})
    return {"thoi_luong": round(len(doc_am_thanh(a.giong)) / 16000, 2), "tu": tu, "cau": cau}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--giong")
    ap.add_argument("--co-san", help="tệp json đã có (bỏ qua bước nhận tiếng)")
    ap.add_argument("--ra", required=True)
    ap.add_argument("--kich-ban", help="lời đọc đúng, để gióng lại từ")
    ap.add_argument("--loi-ra", help="ghi thêm tệp lời dạng [mm:ss.xx -> mm:ss.xx] câu")
    ap.add_argument("--do-song", action="store_true", help="đo lại mốc từ đầu câu trên sóng âm")
    a = ap.parse_args()
    if a.do_song and not (a.giong and a.kich_ban):
        ap.error("--do-song cần cả --giong và --kich-ban")
    if a.co_san:
        d = json.load(open(a.co_san, encoding="utf-8"))
    elif a.giong:
        d = nhan_tieng(a)
    else:
        print("Cần --giong hoặc --co-san")
        return 2
    if a.kich_ban:
        d["tu_chuan"] = gióng(d["tu"], open(a.kich_ban, encoding="utf-8").read())
    if a.do_song:
        d["tu_chuan"] = do_song(d["tu_chuan"], a.giong)
    json.dump(d, open(a.ra, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.loi_ra:  # cùng dạng với loi_thoai.txt để đưa thẳng cho lech_moc.py --loi
        m = lambda x: f"{int(x // 60):02d}:{x % 60:05.2f}"
        with open(a.loi_ra, "w", encoding="utf-8") as f:
            for c in d["cau"]:
                f.write(f"[{m(c['t'])} -> {m(c['e'])}] {c['van']}\n")
    print(f"{len(d['cau'])} câu, {len(d['tu'])} từ nghe được" + (f", {len(d['tu_chuan'])} từ lời đúng" if "tu_chuan" in d else "") + f", {d['thoi_luong']:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
