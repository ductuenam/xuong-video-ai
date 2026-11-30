"""Nối vào phần đã có của xưởng: mọi bước nghe lời, ghép đoạn, phụ đề, trộn tiếng, kiểm video đều gọi lại script của
skill video-ngan-nguoi-noi, không chép sang đây. Tìm skill theo vị trí của tệp này nên chạy được ở cả .claude/skills
lẫn .agents/skills. Nhập tệp này trước, rồi mới nhập các mô-đun của xưởng (chung, edit, dung, kho_am...)."""
import datetime
import subprocess
import sys
from pathlib import Path

CU = Path(__file__).resolve().parents[2] / "video-ngan-nguoi-noi" / "scripts"
if not (CU / "chung.py").is_file():
    sys.exit("✘ Thiếu phần gốc của xưởng (video-ngan-nguoi-noi). Hãy chạy lại câu lệnh cài Xưởng Video AI.")
sys.path.insert(0, str(CU))

from chung import XUONG, chay, ghi  # noqa: E402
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


def ghep_va_khop(da, doan, dong):
    """Ghi doan.json, loi.txt rồi gọi script cũ: lap_master.py (ghép đoạn, chuẩn âm lượng), lap_phu_de.py (khớp giờ từng dòng)."""
    ghi(da / "doan.json", doan)
    (da / "loi.txt").write_text("\n".join(dong) + "\n", encoding="utf-8")
    for ten in ("lap_master.py", "lap_phu_de.py"):
        chay_cu(ten, da)
    print(f"✔ Đã khớp {len(dong)} dòng lời. Số đầu dòng ở trên dùng cho \"tu\", \"luc\", \"het\" trong y-canh.json.")
