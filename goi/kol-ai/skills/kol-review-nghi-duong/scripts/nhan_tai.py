"""Chuyển tệp vừa tải từ Muse về thư mục video, bỏ tiền tố, đổi webp → png; clip vừa nhận được SOI NGAY.

  nhan_tai.py <thư mục video> --tien-to vNN- [--tai-ve <thư mục Tải xuống, mặc định ~/Downloads>] [--vao boi-canh|kol|anh-kol|.]
Ảnh (.webp/.png/.jpg) vào thư mục --vao (mặc định: ảnh → anh-kol, video → thư mục video).
Không xóa gì ngoài tệp đã chuyển; trùng tên thì giữ tệp cũ, đặt tệp mới thêm -b, -c.
Clip video vừa nhận tự qua soi_clip_tai.py (mắt/mày 3 giây đầu, đoạn mắt nhắm, mũ đổi/mất, son lệch mặt chuẩn, nền so ảnh mốc).
Clip lỗi bị chuyển vào <thư mục video>/loai/ kèm lý do. Mã thoát 1 = có clip bị loại → TẠO LẠI clip đó, KHÔNG dựng.
Mã 2 = máy soi lỗi chạy → chưa được dựng tới khi soi xong. Không có cờ bỏ soi.
"""
import argparse, shutil, os, subprocess, sys
from pathlib import Path
from PIL import Image

if __name__ == "__main__":
    for _l in (sys.stdout, sys.stderr):
        try:
            _l.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    a = argparse.ArgumentParser(); a.add_argument("thu_muc"); a.add_argument("--tien-to", required=True)
    a.add_argument("--tai-ve", default=os.environ.get("RV_TAI_VE", str(Path.home() / "Downloads"))); a.add_argument("--vao")
    x = a.parse_args(); d = Path(x.thu_muc); clip_moi = []
    for f in sorted(Path(x.tai_ve).glob(x.tien_to + "*")):
        ten = f.name[len(x.tien_to):]
        anh = f.suffix.lower() in (".webp", ".png", ".jpg", ".jpeg")
        dich = d / (x.vao or ("anh-kol" if anh else "."))
        dich.mkdir(parents=True, exist_ok=True)
        goc = Path(ten).stem; duoi = ".png" if anh else f.suffix
        ra = dich / (goc + duoi); k = 0
        while ra.exists():
            k += 1; ra = dich / f"{goc}-{'bcdefgh'[k - 1]}{duoi}"
        if anh:
            Image.open(f).convert("RGB").save(ra); f.unlink()
        else:
            shutil.move(str(f), ra)
            if ra.suffix.lower() in (".mp4", ".mov", ".webm"):
                clip_moi.append(ra)
        print(f.name, "→", ra)
    if clip_moi:
        soi = Path(__file__).resolve().parent / "soi_clip_tai.py"
        lenh = [sys.executable, "-X", "utf8", str(soi), str(d.resolve()), *(str(c.resolve()) for c in clip_moi)]
        print(f"\nSOI {len(clip_moi)} clip vừa tải (soi_clip_tai.py)…", flush=True)
        ma = subprocess.run(lenh).returncode
        if ma == 1:
            print("⛔ CÓ CLIP BỊ LOẠI (đã chuyển vào", d / "loai", ") → tạo lại trên Muse, KHÔNG dựng clip đó.")
        elif ma != 0:
            print("⚠ soi_clip_tai.py lỗi chạy (mã", ma, ") → chưa được dựng tới khi soi xong (chạy kiem_may.py xem thiếu gì).")
        sys.exit(ma)
