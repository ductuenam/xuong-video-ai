"""Cắt video tự quay theo đúng lời thật: hình và tiếng cắt cùng một chỗ, đúng ranh giới khung hình.
  1. python cat_loi.py nghe "<file quay>" --ten "<tên video>" [--tam 0.5]
       đổi về 30 khung/giây (bản sao, file gốc giữ nguyên), nghe lời, ghi nghe.txt: từng câu có giờ và các khoảng lặng
       --tam: file không phải khung dọc thì giữ phần nào của hình (0 = mép trái, 0.5 = giữa, 1 = mép phải)
  2. AI chọn lần nói tốt, người dùng duyệt lời, ghi vào dự án:
       cat.json       {"doan": [[giây đầu, giây cuối], ...], "bo": [[giây đầu, giây cuối, "lý do"], ...], "chinh_mau": ""}
       loi-duyet.txt  lời sau khi cắt, đã sửa đúng chính tả và tên riêng
  3. python cat_loi.py cat "<dự án>"
       cắt, chỉnh màu (nếu khai), khớp giờ từng từ với lời đã duyệt và đo lại từ đầu câu trên sóng âm
  python cat_loi.py so-mau "<dự án>"   ảnh trước/sau ở 3 chỗ để xem phần chỉnh màu
"chinh_mau" là chuỗi bộ lọc màu cho cả video, để trống là giữ nguyên màu gốc (xem references/quy-trinh.md mục 3)."""
import argparse
import subprocess
import sys
from pathlib import Path

def _tim_skill(goc_skill: Path, ten_skill: str) -> Path:
    ngang = goc_skill.parent / ten_skill
    if (ngang / "SKILL.md").is_file():
        return ngang
    if len(goc_skill.parents) >= 3:
        for p in sorted(goc_skill.parents[2].glob(f"*/skills/{ten_skill}")):
            if (p / "SKILL.md").is_file():
                return p
    return ngang


sys.path.insert(0, str(_tim_skill(Path(__file__).resolve().parent.parent, "bo-dung-do-hoa") / "scripts"))
from xuong_chung import khop_loi, tao_du_an
from chung import chay, doc, ghi, tam_rieng

FPS = 30
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
MA = ["-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p"]


def nghe(a):
    f = Path(a.file).resolve()
    if not f.is_file():
        sys.exit(f"✘ Không thấy file {f}")
    if not 0 <= a.tam <= 1:
        sys.exit("✘ --tam phải từ 0 đến 1")
    da = tao_du_an(a.ten, "edit", f"{f}|{a.tam}")
    nguon = da / "nguon"
    nguon.mkdir(exist_ok=True)
    with tam_rieng():
        if not (nguon / "goc30.mp4").exists():
            khung = f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*{a.tam}:(ih-1920)/2,setsar=1"
            chay([*FF, "-i", f, "-vf", f"fps={FPS}:round=near,{khung}", "-an", "-crf", "9", *MA, "-color_primaries", "bt709", "-color_trc", "bt709",
                  "-colorspace", "bt709", nguon / "dang-lam.mp4"])
            (nguon / "dang-lam.mp4").replace(nguon / "goc30.mp4")
        chay([*FF, "-i", f, "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", nguon / "goc.wav"])
        from whisper_vi import nghe as nghe_loi
        cau = nghe_loi(str(nguon / "goc.wav"), vad=False)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(nguon / "goc.wav"), "-af", "silencedetect=n=-40dB:d=0.2", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    dong = ["LỜI NGHE ĐƯỢC (giây của file quay)"]
    for s in cau:
        dong.append(f"[{s['start']:.2f} -> {s['end']:.2f}] {s['text'].strip()}")
        dong.append("    " + " ".join(f"{w['word'].strip()}({w['start']:.2f})" for w in s["words"]))
    dong.append("\nKHOẢNG LẶNG (nên cắt ở đây)")
    for x in r.splitlines():
        if "silence_end" in x:
            het, dai = x.split("silence_end:")[1].split("| silence_duration:")
            dong.append(f"{float(het) - float(dai):.2f} -> {float(het):.2f}")
    (da / "nghe.txt").write_text("\n".join(dong) + "\n", encoding="utf-8")
    print("\n".join(dong))


def so_khung(x):
    """Giây -> số khung, làm tròn giống hệt khi làm video mẫu."""
    return round(x * FPS)


def cat(da):
    c = doc(da / "cat.json")
    for f in (da / "loi-duyet.txt", da / "nguon" / "goc30.mp4", da / "nguon" / "goc.wav"):
        if not f.is_file():
            sys.exit(f"✘ Thiếu {f.name}")
    doan = [(so_khung(x[0]), so_khung(x[1])) for x in c["doan"]]
    if not doan or any(b - a < 3 for a, b in doan) or any(doan[i][0] < doan[i - 1][1] for i in range(1, len(doan))):
        sys.exit("✘ cat.json: cần ít nhất một đoạn, mỗi đoạn dài từ 0,1 giây, xếp theo thứ tự nói và không chồng nhau.")
    loc, n = [], len(doan)
    for k, (a, b) in enumerate(doan):
        dai = (b - a) / FPS
        vao, ra = (0.01 if k == 0 else 0.015), (0.03 if k == n - 1 else 0.02)  # nối mềm, không nghe tiếng "tách"
        loc.append(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}]")
        loc.append(f"[1:a]atrim=start={a / FPS:.5f}:end={b / FPS:.5f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d={vao},afade=t=out:st={dai - ra:.5f}:d={ra}[a{k}]")
    loc.append("".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[v]")
    loc.append("".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1[a]")
    for t in ("giong", "tu-lieu"):
        (da / t).mkdir(exist_ok=True)
    with tam_rieng() as tam:
        (tam / "cat.txt").write_text(";".join(loc), encoding="utf-8")
        tho = da / "nguon" / "cat-tho.mkv"
        chay([*FF, "-i", da / "nguon" / "goc30.mp4", "-i", da / "nguon" / "goc.wav", "-filter_complex_script", tam / "cat.txt",
              "-map", "[v]", "-map", "[a]", "-crf", "9", *MA, "-r", str(FPS), "-c:a", "pcm_s16le", tho])
        mau = (c.get("chinh_mau") or "").strip()
        chay([*FF, "-i", tho, "-an", *(["-vf", mau] if mau else []), "-crf", "10", *MA, "-r", str(FPS), da / "tu-lieu" / "cat.mp4"])
        chay([*FF, "-i", tho, "-vn", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", da / "giong" / "giong.wav"])
        khop_loi(da, "--do-song")
    ghi(da / "cat-ket-qua.json", {"doan_khung": doan, "giay": round(sum(b - a for a, b in doan) / FPS, 4)}, 1)
    print(f"✔ Còn {sum(b - a for a, b in doan) / FPS:.2f} giây, {n} đoạn. Dùng đúng số này cho \"giay\" trong bang-nhap.json. Nghe lại từng chỗ nối.")


def so_mau(da):
    tho, sau = da / "nguon" / "cat-tho.mkv", da / "tu-lieu" / "cat.mp4"
    if not (tho.is_file() and sau.is_file()):
        sys.exit("✘ Chạy bước cat trước.")
    giay = doc(da / "cat-ket-qua.json")["giay"]
    vao = [x for f in (tho, sau) for t in (0.1, 0.5, 0.8) for x in ("-ss", f"{giay * t:.2f}", "-i", f)]
    loc = "".join(f"[{i}:v]scale=540:-1,setsar=1[a{i}];" for i in range(6)) + "[a0][a1][a2]hstack=inputs=3[t];[a3][a4][a5]hstack=inputs=3[s];[t][s]vstack"
    chay([*FF, *vao, "-filter_complex", loc, "-frames:v", "1", "-q:v", "2", da / "so-mau.jpg"])
    print("✔ so-mau.jpg: hàng trên là màu gốc, hàng dưới là sau khi chỉnh.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="viec", required=True)
    n = sub.add_parser("nghe")
    n.add_argument("file")
    n.add_argument("--ten", required=True)
    n.add_argument("--tam", type=float, default=0.5)
    for v in ("cat", "so-mau"):
        sub.add_parser(v).add_argument("du_an")
    a = ap.parse_args()
    try:
        if a.viec == "nghe":
            nghe(a)
        else:
            (cat if a.viec == "cat" else so_mau)(Path(a.du_an).resolve())
    except subprocess.CalledProcessError as e:
        sys.exit(f"✘ Dừng giữa chừng (mã {e.returncode}), xem lỗi ở trên.")
    except (KeyError, IndexError, ValueError, FileNotFoundError) as e:
        sys.exit(f"✘ Thiếu hoặc sai mục: {e}")


if __name__ == "__main__":
    main()
