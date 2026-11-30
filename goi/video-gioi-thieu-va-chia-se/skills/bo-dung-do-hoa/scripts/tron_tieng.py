"""Trộn tiếng cho video đồ họa hướng dẫn: giọng + nhạc nền (tự hạ khi có giọng) + tiếng động nhẹ tự tổng hợp, mốc lấy từ bảng cảnh.

  python -X utf8 tron_tieng.py --bang bang.json --giong giong.wav --nhac nhac.mp3 --ra ra.wav
         [--nhac-tu 4.274 --phach 0.4839 --so-phach 48 --xfade 0.97 | --tim-vong 2.5]
         [--nhac-db -20] [--gap-db 3] [--seed 7]

Ra (cạnh --ra): ra.wav (đã chuẩn -16 LUFS, đỉnh dưới -1 dBTP), ra.tho.wav (trước chuẩn), ra.giong.wav / ra.nhac.wav / ra.sfx.wav
(từng lớp, cùng mức với bản trộn, để đo), ra.moc.json (danh sách mốc tiếng động + độ lệch đo lại), ra.do.json (số đo từng lớp).

- Nhạc: lặp theo phách có hòa dần (crossfade công suất đều) để không nghe chỗ nối. Có --phach thì vòng lặp dài đúng --so-phach phách
  bắt đầu từ --nhac-tu; không có thì tìm điểm lặp giống nhất về phổ (--tim-vong = độ dài hòa dần, giây). Vào dần 3 s, ra dần 4 s.
- Tự hạ (sidechain): khi giọng đang nói nhạc thấp hơn giọng --nhac-db dB (RMS); lúc nghỉ nhích lên --gap-db dB, vào chậm 60 ms, ra chậm 500 ms
  và nối các khoảng nghỉ dưới 250 ms để không phập phồng.
- Tiếng động (đều tổng hợp bằng mã, không lấy từ nguồn ngoài): vút ở chỗ đổi nền cảnh, gõ phím theo từng ký tự của thẻ trích dẫn,
  tích khi từng nút sơ đồ hiện, nhấn khi số đếm chạm đích. Mỗi tiếng nhỏ hơn giọng (RMS thấp hơn 12-16 dB).
Cần numpy và ffmpeg. Không ghi gì ngoài các tệp ra.*.
"""
import argparse
import json
import re
import subprocess
import sys

import numpy as np

SR = 48000


def doc_am(p, stereo=True, ss=None):
    c = ["ffmpeg", "-v", "error", "-i", p, "-ar", str(SR), "-ac", "2" if stereo else "1", "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, 2) if stereo else x


def ghi_am(p, x, codec="pcm_f32le"):
    c = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", codec, p]
    subprocess.run(c, input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-9))


# ---------------------------------------------------------------- tiếng động tổng hợp
def _chuan(x):
    return x / max(1e-9, np.max(np.abs(x)))


def vut(rng, dai=0.9):
    """Vút: nhiễu qua bộ lọc dải quét từ trầm lên cao; đỉnh ở 55% độ dài."""
    n = int(dai * SR)
    z = rng.standard_normal(n)
    B, h = 1024, 512
    w = np.hanning(B)
    f = np.fft.rfftfreq(B, 1 / SR)
    out = np.zeros(n + B)
    for s in range(0, n - B, h):
        fc = 300 + 3200 * (s / n) ** 1.5
        sp = np.fft.rfft(z[s:s + B] * w) * np.exp(-0.5 * ((np.log(f + 1) - np.log(fc)) / 0.5) ** 2)
        out[s:s + B] += np.fft.irfft(sp) * w
    out = out[:n]
    t = np.arange(n) / SR
    pk = 0.55 * dai
    env = np.where(t < pk, (t / pk) ** 2, np.cos(0.5 * np.pi * np.clip((t - pk) / (dai - pk), 0, 1)) ** 2)
    x = _chuan(out * env)
    return x, int(np.argmax(np.abs(np.convolve(np.abs(x), np.ones(960) / 960, "same"))))


def phim(rng):
    """Một tiếng gõ phím: cú lách tách rất ngắn + tiếng thịch trầm."""
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    click = np.diff(rng.standard_normal(n), prepend=0) * np.exp(-t / 0.0018)
    thud = np.sin(2 * np.pi * rng.uniform(150, 230) * t) * np.exp(-t / 0.012) * 0.5
    x = _chuan(click / max(1e-9, np.max(np.abs(click))) + thud)
    return x, int(np.argmax(np.abs(x)))


def tich(f):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.018) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.01)
    x *= np.minimum(1, t / 0.002)
    x = _chuan(x)
    return x, int(np.argmax(np.abs(x)))


def nhan():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((261.6, 1.0, 0.35), (392.0, 0.6, 0.3), (523.3, 0.45, 0.25), (1046.5, 0.15, 0.15)))
    x *= np.minimum(1, t / 0.006)
    x = _chuan(x)
    return x, int(np.argmax(np.abs(x)))


# ---------------------------------------------------------------- mốc từ bảng cảnh
def su_kien(bang):
    """Mốc tiếng động suy ra từ bảng cảnh (không gõ tay). t = giây tuyệt đối mà tiếng phải đạt đỉnh."""
    ev = []
    cs = bang["canh"]
    for i, c in enumerate(cs):
        if i and c["nen"] != cs[i - 1]["nen"]:
            ev.append({"loai": "vut", "t": c["tu"], "nguon": c["id"]})
        for l in c["lop"]:
            t0 = c["tu"] + l.get("tu", 0)
            if l["loai"] == "trich-dan":
                moc = l.get("moc") or [[l.get("go_tu", 0), 0], [l.get("go_tu", 0) + len(l["van_ban"]) / l.get("toc_do", 36), len(l["van_ban"])]]
                ts, ns = [m[0] for m in moc], [m[1] for m in moc]
                for k, ch in enumerate(l["van_ban"], 1):
                    if ch.isspace() or k > ns[-1]:
                        continue
                    ev.append({"loai": "phim", "t": t0 + float(np.interp(k, ns, ts)), "nguon": c["id"]})
            elif l["loai"] == "so-do":
                for j, n in enumerate(l["nut"]):
                    ev.append({"loai": "tich", "t": t0 + n.get("tu", 0), "nguon": f"{c['id']}/{n['id']}", "bac": j})
            elif l["loai"] == "so-dem":
                ev.append({"loai": "nhan", "t": t0 + l.get("tu_giay", 0) + l.get("dai", 1.4), "nguon": c["id"]})
    return sorted(ev, key=lambda e: e["t"])


# ---------------------------------------------------------------- nhạc lặp theo phách
def vong_nhac(nhac, a, tong):
    """Trả nhạc stereo dài >= tong giây, lặp có hòa dần."""
    nt, ph, np_, xf, tim = a.nhac_tu, a.phach, a.so_phach, a.xfade, a.tim_vong
    s0 = int(nt * SR)
    if len(nhac) - s0 >= int(tong * SR):  # bài đủ dài thì phát thẳng, không lặp
        return nhac[s0: s0 + int(tong * SR)], tong
    if ph:
        L = int(round(np_ * ph * SR))
        X = int(xf * SR)
    else:
        X = int(tim * SR)
        # tìm điểm cuối e cho đoạn [s0, e) lặp mượt nhất: so phổ log của X giây sau e với X giây sau s0
        def pho(x):
            fr = x[: len(x) // 2048 * 2048].mean(1).reshape(-1, 2048) * np.hanning(2048)
            m = np.log(np.abs(np.fft.rfft(fr, axis=1))[:, 4:200] + 1e-6)
            return (m - m.mean()) / (m.std() + 1e-9)
        ref = pho(nhac[s0:s0 + X])
        best, e_best = -9, None
        for e in range(s0 + int(18 * SR), min(len(nhac) - X, s0 + int(34 * SR)), 2048):
            c = float((pho(nhac[e:e + X])[: len(ref)] * ref[: len(pho(nhac[e:e + X]))]).mean())
            if c > best:
                best, e_best = c, e
        L = e_best - s0
    seg = nhac[s0:s0 + L + X]
    n_rep = int(np.ceil(tong * SR / L)) + 1
    out = np.zeros((n_rep * L + X, 2), np.float32)
    u = np.linspace(0, 1, X, dtype=np.float32)[:, None]
    vao, ra = np.sin(0.5 * np.pi * u), np.cos(0.5 * np.pi * u)
    for i in range(n_rep):
        s = seg.copy()
        if i:
            s[:X] *= vao
        s[-X:] *= ra
        out[i * L:i * L + len(s)] += s
    return out[: int(tong * SR)], L / SR


# ---------------------------------------------------------------- tự hạ
def duong_gain(giong, nhac_db, gap_db):
    """Gain (dB) theo từng mẫu cho nhạc: thấp hơn giọng nhac_db khi giọng nói, nhích lên gap_db khi nghỉ."""
    hop = SR // 100
    n = len(giong) // hop
    e = db(np.sqrt((giong[: n * hop].reshape(n, hop) ** 2).mean(1)))
    tham_chieu = np.percentile(e[e > -60], 90)
    act = (e > tham_chieu - 28).astype(float)
    w = 25  # nối các khoảng nghỉ ngắn hơn 250 ms
    dil = np.array([act[max(0, i - w):i + w + 1].max() for i in range(n)])
    tau_xuong, tau_len = 0.06, 0.5
    g = np.zeros(n)
    cur = gap_db
    for i in range(n):
        muc_tieu = 0.0 if dil[i] else gap_db
        tau = tau_xuong if muc_tieu < cur else tau_len
        cur += (muc_tieu - cur) * (1 - np.exp(-0.01 / tau))
        g[i] = cur
    x = (np.arange(n) + 0.5) * hop
    return np.interp(np.arange(len(giong)), x, g), act.astype(bool), hop


def chuan_luot(vao, ra, I=-16.0, TP=-1.5):
    c1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", vao, "-af", f"loudnorm=I={I}:TP={TP}:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    t = c1.stderr
    j = json.loads(t[t.rfind("{"): t.index("}", t.rfind("{")) + 1])
    a = f"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vao, "-af", f"loudnorm=I={I}:TP={TP}:LRA=11:{a}:linear=true,aformat=sample_fmts=s16:sample_rates={SR}:channel_layouts=stereo", ra], check=True)
    return j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bang", help="bảng cảnh; bỏ qua khi đã có --su-kien")
    ap.add_argument("--su-kien", help="tệp json danh sách mốc tiếng động [{loai: vut|phim|tich|nhan, t: giây, nguon: ...}], thay cho mốc suy từ bảng cảnh")
    ap.add_argument("--lang-nhac", default="", help="các đoạn nhạc gần như im, dạng a,b[,c,d...] (giây); vào/ra mềm 0,4 s")
    ap.add_argument("--giong", required=True)
    ap.add_argument("--nhac", required=True)
    ap.add_argument("--ra", required=True)
    ap.add_argument("--nhac-tu", type=float, default=0.0)
    ap.add_argument("--phach", type=float, default=0.0)
    ap.add_argument("--so-phach", type=int, default=32)
    ap.add_argument("--xfade", type=float, default=1.0)
    ap.add_argument("--tim-vong", type=float, default=2.5)
    ap.add_argument("--nhac-db", type=float, default=-20.0)
    ap.add_argument("--gap-db", type=float, default=3.0)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    bang = json.load(open(a.bang, encoding="utf-8")) if a.bang else None
    g = doc_am(a.giong, stereo=False)
    tong = len(g) / SR
    rng = np.random.default_rng(a.seed)

    # nhạc
    nhac, chu_ky = vong_nhac(doc_am(a.nhac), a, tong + 1)
    nhac = nhac[: len(g)]
    gdb, act, hop = duong_gain(g, a.nhac_db, a.gap_db)
    voice_rms = db(np.sqrt((g[: len(act) * hop].reshape(-1, hop)[act] ** 2).mean()))
    m_mono = nhac.mean(1)
    music_rms = db(np.sqrt((m_mono[: len(act) * hop].reshape(-1, hop)[act] ** 2).mean()))
    nhac = nhac * 10 ** ((voice_rms + a.nhac_db - music_rms) / 20)
    t = np.arange(len(g)) / SR
    lang = [float(x) for x in a.lang_nhac.split(",") if x.strip()]
    for k in range(0, len(lang) - 1, 2):  # đoạn nhạc gần như im: hạ thêm 30 dB, vào/ra mềm 0,4 s
        c0, c1 = lang[k], lang[k + 1]
        m = np.clip(np.minimum((t - (c0 - 0.4)) / 0.4, ((c1 + 0.4) - t) / 0.4), 0, 1)
        gdb = gdb - 30.0 * np.sin(0.5 * np.pi * m)
    nhac = nhac * (10 ** (gdb / 20))[:, None]
    vao_dan = np.clip(t / 3.0, 0, 1)
    ra_dan = np.clip((tong - t) / 4.0, 0, 1)
    nhac = nhac * (np.sin(0.5 * np.pi * vao_dan) * np.sin(0.5 * np.pi * ra_dan))[:, None].astype(np.float32)

    # tiếng động
    # vút và nhấn đặt theo RMS (thấp hơn RMS giọng 14 và 12 dB); gõ phím và tích rất ngắn nên đặt theo ĐỈNH (thấp hơn RMS giọng 6 và 8 dB,
    # tức thấp hơn đỉnh giọng khoảng 16-20 dB)
    muc = {"vut": voice_rms - 14, "nhan": voice_rms - 12}
    dinh = {"phim": voice_rms - 6, "tich": voice_rms - 8}
    sfx = np.zeros(len(g), np.float32)
    ev = sorted(json.load(open(a.su_kien, encoding="utf-8")), key=lambda e: e["t"]) if a.su_kien else su_kien(bang)
    nhom = {}
    for e in ev:
        if e["loai"] == "vut":
            x, pk = vut(rng)
        elif e["loai"] == "phim":
            x, pk = phim(rng)
            x = x * rng.uniform(0.7, 1.0)
        elif e["loai"] == "tich":
            x, pk = tich(1500 + 110 * (e.get("bac", 0) % 8))
        else:
            x, pk = nhan()
        if e["loai"] in muc:
            x = x * 10 ** ((muc[e["loai"]] - db(np.sqrt((x ** 2).mean()))) / 20)
        else:
            x = x * 10 ** (dinh[e["loai"]] / 20)
        s = int(round(e["t"] * SR)) - pk
        a0, a1 = max(0, s), min(len(sfx), s + len(x))
        if a1 > a0:
            sfx[a0:a1] += x[a0 - s:a1 - s].astype(np.float32)

    giong_st = np.stack([g, g], 1)
    sfx_st = np.stack([sfx, sfx], 1)
    tho = giong_st + nhac + sfx_st
    base = a.ra[:-4]
    ghi_am(base + ".giong.wav", giong_st)
    ghi_am(base + ".nhac.wav", nhac)
    ghi_am(base + ".sfx.wav", sfx_st)
    ghi_am(base + ".tho.wav", tho)
    j = chuan_luot(base + ".tho.wav", a.ra)

    # kiểm mốc tiếng động: đỉnh đo lại trên lớp sfx so với mốc bảng cảnh
    nv = np.convolve(np.abs(sfx), np.ones(96) / 96, "same")
    lech = []
    for e in ev:
        r = 0.02 if e["loai"] in ("phim", "tich") else 0.06
        a0, a1 = int((e["t"] - r) * SR), int((e["t"] + r) * SR)
        a0, a1 = max(0, a0), min(len(nv), a1)
        d = (a0 + int(np.argmax(nv[a0:a1]))) / SR - e["t"]
        e["lech_s"] = round(float(d), 4)
        lech.append(abs(d))
    json.dump(ev, open(base + ".moc.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # số đo từng lớp trong các đoạn có giọng
    def rms_lop(x):
        m = x.mean(1) if x.ndim == 2 else x
        fr = m[: len(act) * hop].reshape(-1, hop)
        sel = act & (np.abs(fr).max(1) > 1e-5)
        return float(db(np.sqrt((fr[sel] ** 2).mean()))) if sel.any() else None
    do = {"tong_giay": round(tong, 2), "chu_ky_lap_nhac_giay": round(chu_ky, 3), "so_su_kien": {k: sum(1 for e in ev if e["loai"] == k) for k in ("vut", "phim", "tich", "nhan")},
          "rms_db_khi_co_giong": {"giong": rms_lop(giong_st), "nhac_da_ha": rms_lop(nhac), "tieng_dong": rms_lop(sfx_st)},
          "lech_moc_toi_da_s": round(max(lech), 4) if lech else 0, "loudnorm_truoc_chuan": j}
    json.dump(do, open(base + ".do.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: do[k] for k in ("tong_giay", "chu_ky_lap_nhac_giay", "so_su_kien", "rms_db_khi_co_giong", "lech_moc_toi_da_s")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
