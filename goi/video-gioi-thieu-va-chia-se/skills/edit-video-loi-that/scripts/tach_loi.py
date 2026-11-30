"""Bước 1: nghe file quay, bỏ chỗ ậm ừ, nói hỏng, chia thành câu đánh số. Không đổi, không thêm lời.
  python tach_loi.py "<file quay>" --ten "<tên video>" [--tam 0.5]
--tam: file quay ngang thì giữ phần nào của hình (0 = mép trái, 0.5 = giữa, 1 = mép phải).
Ghi vào dự án: cau.txt (câu đánh số), bo-cat.txt (phần đã bỏ), chon.json (câu giữ lại, sửa được).
Dùng nguyên bước nghe và lọc của edit.py, chỉ khác nơi lưu và không tạo nền mờ."""
import argparse
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bo-dung-do-hoa" / "scripts"))
from xuong_chung import XUONG, tao_du_an
import cv2
import edit
from chung import chay, ffmpeg_ma_hoa


def khung_doc(da, f, tam):
    """File đã dọc 9:16 thì dùng thẳng. Khác tỉ lệ thì cắt vừa khung dọc, hình giữ nguyên, không thêm nền mờ."""
    c = cv2.VideoCapture(str(f))
    ok, a = c.read()
    c.release()
    if not ok:
        sys.exit(f"✘ Không đọc được hình trong file {f}")
    cao, rong = a.shape[:2]
    if abs(rong / cao - 9 / 16) < 0.01:
        return f
    ra = da / f"nguon-doc-{round(tam * 100)}.mp4"
    if not ra.exists():
        print(f"• Hình gốc {rong}x{cao} không phải khung dọc: cắt vừa khung, phần thừa hai bên hoặc trên dưới sẽ mất.")
        tam_ra = ra.with_suffix(".dang-lam.mp4")
        chay(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f, "-vf",
              f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*{tam}:(ih-1920)/2,format=yuv420p",
              *ffmpeg_ma_hoa(), "-c:a", "aac", "-b:a", "320k", tam_ra])
        tam_ra.replace(ra)
    return ra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--ten", required=True)
    ap.add_argument("--tam", type=float, default=0.5)
    a = ap.parse_args()
    f = Path(a.file).resolve()
    if not f.is_file():
        sys.exit(f"✘ Không thấy file {f}")
    if not 0 <= a.tam <= 1:
        sys.exit("✘ --tam phải từ 0 đến 1")
    da = tao_du_an(a.ten, "edit", f)
    edit.lam_du_an = lambda _: (XUONG, f, da)
    edit.nguon_doc = lambda d, g: khung_doc(d, g, a.tam)
    in_ra = io.StringIO()
    try:
        with contextlib.redirect_stdout(in_ra):
            edit.buoc_1(argparse.Namespace(kenh=str(XUONG), file=str(f), ten=a.ten, tieu_de="", dai=None))
    finally:  # bỏ lời nhắc bước 2 của luồng cũ, giữ các dòng còn lại
        print("\n".join(x for x in in_ra.getvalue().splitlines() if not x.startswith("BƯỚC 2") and "edit.py" not in x))
    print("Tiếp theo: cho người dùng xem lời (cau.txt) và phần đã bỏ (bo-cat.txt). Họ đồng ý rồi mới chạy cat_ghep.py.")


if __name__ == "__main__":
    main()
