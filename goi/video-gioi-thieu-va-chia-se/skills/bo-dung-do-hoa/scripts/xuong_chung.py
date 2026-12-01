"""Nối vào phần đã có của xưởng: bước nghe lời, tạo giọng, kho nhạc, dọn thư mục tạm và kiểm video đều gọi lại script của
skill video-ngan-nguoi-noi, không chép sang đây. Tìm skill theo vị trí của tệp này nên chạy được ở cả .claude/skills
lẫn .agents/skills. Nhập tệp này trước, rồi mới nhập các mô-đun của xưởng (chung, kho_am, whisper_vi...)."""
import datetime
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


GOC = Path(__file__).resolve().parent.parent
CU = _tim_skill(GOC, "video-ngan-nguoi-noi") / "scripts"
if not (CU / "chung.py").is_file():
    sys.exit("✘ Thiếu phần gốc của xưởng (video-ngan-nguoi-noi). Hãy chạy lại câu lệnh cài Xưởng Video AI.")
sys.path.insert(0, str(CU))

from chung import XUONG, chay  # noqa: E402
from kho_am import khong_dau  # noqa: E402


def tao_du_an(ten, loai, nguon):
    """<Xưởng>/du-an/<YYYY-MM-DD>_<ten-video>/. Cùng ngày, cùng tên, cùng nguồn thì dùng lại để làm tiếp;
    khác nguồn thì thêm số phía sau, không bao giờ ghi đè dự án khác."""
    if not XUONG or not (XUONG / "ho-so-kenh.json").is_file():
        sys.exit("✘ Chưa cài Xưởng Video AI ở bộ não này. Hãy chạy lại câu lệnh cài Xưởng Video AI.")
    goc = f"{datetime.date.today():%Y-%m-%d}_{khong_dau(ten)[:40].strip('-') or 'video'}"
    for i in range(1, 100):
        da = XUONG / "du-an" / (goc if i == 1 else f"{goc}-{i}")
        dau = da / "nguon.txt"
        if da.exists() and not (dau.is_file() and dau.read_text(encoding="utf-8") == f"{loai}|{nguon}"):
            continue
        da.mkdir(parents=True, exist_ok=True)
        dau.write_text(f"{loai}|{nguon}", encoding="utf-8")
        (da / "loai.txt").write_text(loai, encoding="utf-8")
        print("dự án:", da)
        return da
    sys.exit("✘ Quá nhiều dự án trùng tên trong hôm nay: đặt tên khác.")


def chay_cu(ten, *tham_so):
    """Chạy một script của video-ngan-nguoi-noi; script đó tự in lỗi, ở đây chỉ dừng gọn."""
    try:
        chay([sys.executable, CU / ten, *tham_so], cwd=CU)
    except subprocess.CalledProcessError as e:
        sys.exit(f"✘ Dừng ở bước {ten} (mã {e.returncode}), xem lỗi ở trên.")


def chay_day(ten, *tham_so, dung=True):
    """Chạy một script trong thư mục này. dung=False thì trả mã thoát để nơi gọi tự xử lý."""
    r = subprocess.run([sys.executable, "-X", "utf8", str(GOC / "scripts" / ten), *map(str, tham_so)])
    if r.returncode and (dung or r.returncode not in (0, 1)):
        sys.exit(f"✘ Dừng ở bước {ten} (mã {r.returncode}), xem lỗi ở trên.")
    return r.returncode


def khop_loi(da, *them):
    """Nghe giong/giong.wav rồi khớp giờ từng từ với loi-duyet.txt. Ghi moc.json và loi-moc.txt."""
    chay_day("moc_giong.py", "--giong", da / "giong" / "giong.wav", "--kich-ban", da / "loi-duyet.txt",
             "--ra", da / "moc.json", "--loi-ra", da / "loi-moc.txt", *them)
