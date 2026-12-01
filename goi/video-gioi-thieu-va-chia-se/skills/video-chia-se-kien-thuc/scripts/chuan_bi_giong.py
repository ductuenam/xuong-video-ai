"""Chuẩn bị giọng và khớp giờ từng dòng lời đã duyệt.
  python chuan_bi_giong.py nghe "<file thu âm>"
      chỉ in lời nghe được để AI chép ra, sửa chính tả rồi cho người dùng duyệt
  python chuan_bi_giong.py lam --ten "<tên video>" --loi "<tệp lời đã duyệt .txt>" [--thu-am "<file thu âm>"] [--giong nu|nam] [--toc 1.0]
      có --thu-am thì dùng đúng giọng thật; không có thì tạo giọng đọc miễn phí (cần mạng, không cần tài khoản)
Ra: giong/giong.wav, loi-duyet.txt, moc.json (giờ từng từ) và loi-moc.txt. Dùng lại tao_giong.py (tự đọc đúng chữ viết tắt) và bộ nghe của xưởng."""
import argparse
import shutil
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
from xuong_chung import chay_cu, khop_loi, tao_du_an
from chung import chay, doc, ghi, tam_rieng

GIONG = {"nu": "vi-VN-HoaiMyNeural", "nam": "vi-VN-NamMinhNeural"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="viec", required=True)
    n = sub.add_parser("nghe")
    n.add_argument("file")
    k = sub.add_parser("lam")
    k.add_argument("--ten", required=True)
    k.add_argument("--loi", required=True)
    k.add_argument("--thu-am")
    k.add_argument("--giong", choices=GIONG, default="nu")
    k.add_argument("--toc", type=float, default=1.0)
    a = ap.parse_args()
    for f in (getattr(a, "file", None), getattr(a, "loi", None), getattr(a, "thu_am", None)):
        if f and not Path(f).is_file():
            sys.exit(f"✘ Không thấy file {f}")
    if a.viec == "nghe":
        from whisper_vi import nghe
        return print("\n".join(s["text"] for s in nghe(a.file)))

    loi = Path(a.loi).read_text(encoding="utf-8-sig").strip()
    if not loi:
        sys.exit("✘ Tệp lời đang trống.")
    thu = Path(a.thu_am).resolve() if a.thu_am else None
    da = tao_du_an(a.ten, "chia-se", thu or "giong-doc")
    (da / "giong").mkdir(exist_ok=True)
    (da / "loi-duyet.txt").write_text(loi, encoding="utf-8")
    with tam_rieng():
        if thu:
            giong = da / "giong" / f"thu-am{thu.suffix.lower()}"
            shutil.copy2(thu, giong)
        else:
            giong = da / "giong" / "ca-bai.mp3"
            rieng = doc(da / "kenh-rieng.json") if (da / "kenh-rieng.json").exists() else {}
            rieng["giongAI"] = {"provider": "edge", "voice_id": GIONG[a.giong], "toc": a.toc}
            ghi(da / "kenh-rieng.json", rieng, 1)
            # cùng lời, cùng giọng, cùng tốc độ thì dùng lại, khỏi tạo lại
            dau = da / "giong" / "ca-bai.dau.txt"
            nay = f"{GIONG[a.giong]}|{a.toc}|{loi}"
            if not (giong.exists() and dau.exists() and dau.read_text(encoding="utf-8") == nay):
                chay_cu("tao_giong.py", da, f"--chu={' '.join(loi.split())}", "--ra", "giong/ca-bai")
                dau.write_text(nay, encoding="utf-8")
            # giọng máy hay nghỉ 0,9 giây giữa câu: rút còn 0,4 giây (cùng bộ lọc với bni.py). Giọng người thật thì giữ nguyên nhịp.
            gon = da / "giong" / "ca-bai-gon.wav"
            chay(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", giong, "-af",
                  "silenceremove=stop_periods=-1:stop_duration=0.4:stop_threshold=-40dB:stop_silence=0.4", "-ar", "48000", gon])
            giong = gon
        try:
            chay(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", giong, "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", da / "giong" / "giong.wav"])
        except subprocess.CalledProcessError as e:
            sys.exit(f"✘ Không đọc được tệp giọng (mã {e.returncode}).")
        khop_loi(da, "--do-song")
    print("Tiếp theo: soạn bang-nhap.json và tieng.json trong dự án.")


if __name__ == "__main__":
    main()
