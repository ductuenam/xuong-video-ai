"""Dựng video từ dự án đã có lời khớp giờ (phu-de.json) và y-canh.json.
  python lam_video.py "<dự án>" khop      sau khi sửa chỗ xuống dòng, chính tả trong loi.txt: khớp lại giờ, không ghép lại hình
  python lam_video.py "<dự án>" anh-mau  chụp mỗi cảnh một ảnh (soat-tinh-*.jpg) để người dùng duyệt
  python lam_video.py "<dự án>" video     xuất hình, trộn tiếng, kiểm, chép sang thanh-pham/ khi đạt
  python lam_video.py "<dự án>" tieng     chỉ đổi nhạc, tiếng: giữ nguyên hình, không xuất lại
  python lam_video.py "<dự án>" giao      chép bản hiện tại sang thanh-pham/ khi người dùng đã xem và chấp nhận lỗi nhỏ
Chụp ảnh, xuất hình, trộn tiếng, kiểm: gọi lại các bước của video-ngan-nguoi-noi. Ở đây chỉ thêm phần hình mới."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from xuong_chung import XUONG, chay_cu
import dung
from chung import ENGINE, chay, doc, tam_rieng
from lap_bang import GOC, lap

BUOC = ("khop", "anh-mau", "video", "tieng", "giao")
NGUON = "src-do-hoa"  # thư mục riêng trong bộ dựng của xưởng: không đụng src/ của các skill cũ, dùng chung thư viện đã cài


def dong_goi(da):
    if not (ENGINE / "node_modules").exists():
        sys.exit("✘ Chưa cài bộ dựng của xưởng. Hãy chạy lại câu lệnh cài Xưởng Video AI.")
    shutil.rmtree(ENGINE / NGUON, ignore_errors=True)
    shutil.copytree(GOC / "engine" / "src", ENGINE / NGUON)
    chay([dung.NPX, "remotion", "bundle", f"{NGUON}/index.tsx", f"--public-dir={da / 'public'}", f"--out-dir={da / 'render' / 'bundle'}", "--log=error"], cwd=ENGINE)


def kiem(da, chi_tieng=False):
    """Dùng các phép kiểm của nghiem_thu.py. Trả về danh sách lỗi."""
    import nghiem_thu as nt
    ra, master = str(da / "render" / "ra.mp4"), str(da / "render" / "master.mp4")
    nt.kiem_am_hinh(ra)
    if chi_tieng:
        return nt.loi
    if (da / "goi-y.txt").exists():
        nt.GOI_Y = (da / "goi-y.txt").read_text(encoding="utf-8").strip()
    nt.kiem_mau(ra)
    nt.kiem_du_loi(ra, doc(da / "phu-de.json"))
    d = doc(da / "doan.json")
    if "giong" in d:
        nt.kiem_cau_ket(da)
    else:  # lời thật: giữ nhịp thở tự nhiên, chỉ bắt khoảng lặng quá dài; kiểm chỗ cắt và độ nét khuôn mặt
        edl = doc(da / "edl-master.json")
        nt.kiem_lap(master, edl, nt.lien_nguon(d["doan"]) if len(d["doan"]) == len(edl) else ())
        nt.kiem_khoang_lang(master, 1.0)
        nt.kiem_net(ra, master, nt.so_list(da / "moc-net.txt"))
    return nt.loi


def giao(da):
    """Chép sang thanh-pham/, không ghi đè bản cũ: lần sau thành -v2, -v3."""
    thu = XUONG / "thanh-pham"
    thu.mkdir(exist_ok=True)
    f, i = thu / f"{da.name}.mp4", 2
    while f.exists():
        f, i = thu / f"{da.name}-v{i}.mp4", i + 1
    shutil.copy2(da / "render" / "ra.mp4", f)
    print(f"✔ Thành phẩm: {f}")


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in BUOC:
        sys.exit(__doc__)
    da, buoc = Path(sys.argv[1]).resolve(), sys.argv[2]
    if buoc == "khop":
        if not (da / "render" / "master.mp4").exists():
            sys.exit("✘ Dự án này chưa ghép lời.")
        return chay_cu("lap_phu_de.py", da)
    if buoc != "giao":
        for f in ("doan.json", "phu-de.json", "y-canh.json"):
            if not (da / f).exists():
                sys.exit(f"✘ Dự án thiếu {f}")
    if buoc in ("tieng", "giao") and not (da / "render" / ("hinh-cam.mp4" if buoc == "tieng" else "ra.mp4")).exists():
        sys.exit("✘ Dự án này chưa xuất video: chạy bước video trước.")
    if buoc == "giao":
        return giao(da)
    bundle = da / "render" / "bundle"
    with tam_rieng():
        try:
            lap(da)
            if buoc != "tieng":
                dong_goi(da)
            if buoc == "anh-mau":
                dung.b_anh_tinh(da)
                return print("Cho người dùng xem soat-tinh-*.jpg. Được duyệt thì chạy bước video.")
            if buoc == "video":
                dung.b_render(da)
            dung.b_script("tron_am.py", da)
            dung.b_soat(da)
            loi = kiem(da, buoc == "tieng")
        except (KeyError, json.JSONDecodeError) as e:
            sys.exit(f"✘ y-canh.json thiếu hoặc sai mục: {e}")
        except subprocess.CalledProcessError as e:
            sys.exit(f"✘ Dừng giữa chừng (mã {e.returncode}), xem lỗi ở trên.")
        finally:
            for x in (bundle, da / "render" / "anh-tinh"):  # bản đóng gói chứa cả video nguồn, dựng lại được nên không giữ
                shutil.rmtree(x, ignore_errors=True)
    if loi:
        sys.exit(f"✘ CHƯA ĐẠT, {len(loi)} lỗi, chưa chép sang thanh-pham/. Sửa rồi chạy lại (tối đa 3 vòng). "
                 f"Người dùng đã xem và chấp nhận thì chạy: lam_video.py \"{da}\" giao")
    giao(da)


if __name__ == "__main__":
    main()
