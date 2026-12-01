"""Dựng video từ dự án đã có giọng, lời khớp giờ và bang-nhap.json.
  python lam_video.py "<dự án>" kiem                 lập bảng cảnh và đo độ lệch chữ so với lời
  python lam_video.py "<dự án>" thu-dau              khung thử chữ có dấu cao (chạy khi sửa thành phần chữ)
  python lam_video.py "<dự án>" anh-mau [--khung 45,120]   ảnh mẫu từng cảnh để người dùng duyệt, không xuất video
  python lam_video.py "<dự án>" video [--it-bo-nho]  dựng hình, trộn tiếng, ghép, kiểm
  python lam_video.py "<dự án>" doan --doan 634,683  chỉ dựng lại các khung này rồi ghép lại (video đã dựng bằng --it-bo-nho)
  python lam_video.py "<dự án>" tieng                chỉ đổi nhạc, tiếng: giữ nguyên hình
  python lam_video.py "<dự án>" giao                 chép sang thanh-pham/ (không ghi đè bản cũ)
video, doan, tieng đạt kiểm thì tự giao. Nhạc và tiếng khai trong tieng.json (xem references/bang-canh.md)."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from xuong_chung import GOC, XUONG, chay_day
from chung import ENGINE, chay, doc, tam_rieng
from lap_bang import lap

NGUON = "src-do-hoa"  # thư mục riêng trong bộ dựng của xưởng: không đụng src/ của các skill cũ, dùng chung thư viện đã cài
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
TUY_CHON_TIENG = ("nhac_tu", "phach", "so_phach", "xfade", "tim_vong", "nhac_db", "gap_db")


def dung_hinh(da, ra, *them):
    if not (ENGINE / "node_modules").exists():
        sys.exit("✘ Chưa cài bộ dựng của xưởng. Hãy chạy lại câu lệnh cài Xưởng Video AI.")
    shutil.rmtree(ENGINE / NGUON, ignore_errors=True)
    shutil.copytree(GOC / "assets" / "engine" / "src", ENGINE / NGUON)
    (da / "tu-lieu").mkdir(exist_ok=True)
    chay(["node", GOC / "scripts" / "dung.mjs", "--engine", ENGINE, "--src", NGUON, "--bang", da / "bang.json",
          "--public", da / "tu-lieu", "--ra", ra, *them])


def kiem_moc(da):
    lap(da)
    if chay_day("lech_moc.py", "--bang", da / "bang.json", "--loi", da / "loi-moc.txt", "--tu", da / "moc.json", dung=False):
        sys.exit("✘ Có chữ lệch lời quá 0,5 giây (dòng có !!). Sửa mốc, hoặc khai \"neo\" đúng từ mà chữ minh họa, rồi chạy lại.")


def to_soat(da, tep):
    """Ghép các ảnh mẫu thành tờ soát, mỗi tờ tối đa 8 ảnh."""
    for cu in da.glob("soat-tinh-*.jpg"):
        cu.unlink()
    for k in range(0, len(tep), 8):
        nhom = tep[k:k + 8]
        vao = [x for t in nhom for x in ("-i", t)]
        loc = "".join(f"[{i}:v]scale=360:-1,setsar=1[a{i}];" for i in range(len(nhom)))
        loc += "".join(f"[a{i}]" for i in range(len(nhom))) + (f"hstack=inputs={len(nhom)}" if len(nhom) > 1 else "null")
        chay([*FF, *vao, "-filter_complex", loc, "-frames:v", "1", da / f"soat-tinh-{k // 8 + 1}.jpg"])


def anh_mau(da, khung):
    bang = doc(da / "bang.json")
    if not khung:
        if len(bang["canh"]) > 2:  # nhiều cảnh: gần cuối mỗi cảnh, khi chữ đã hiện đủ
            moc = [c["den"] - min(0.4, (c["den"] - c["tu"]) / 3) for c in bang["canh"]]
        else:  # một cảnh dài: ngay sau khi mỗi lớp hiện đủ
            moc = [c["tu"] + min(l.get("tu", 0) + 0.8, l.get("den", c["den"] - c["tu"]) - 0.3)
                   for c in bang["canh"] for l in c["lop"] if l["loai"] != "nen-video"]
        cuoi = round(bang["giay"] * 30) - 1
        khung = sorted({min(cuoi, max(0, round(m * 30))) for m in moc})
    thu = da / "render" / "anh-tinh"
    shutil.rmtree(thu, ignore_errors=True)
    dung_hinh(da, thu, "--khung", ",".join(map(str, khung)))
    to_soat(da, sorted(thu.glob("khung_*.jpg")))
    print(f"✔ {len(khung)} ảnh mẫu. Tự xem từng ảnh trong render/anh-tinh, rồi cho người dùng xem soat-tinh-*.jpg.")


def ma_hoa_chuoi(da):
    """Ghép chuỗi ảnh thành hình (crf 13, bt709). Số chữ số trong tên ảnh tùy độ dài video nên đọc từ tệp đầu."""
    anh = sorted((da / "render" / "khung").glob("element-*.jpeg"))
    can = round(doc(da / "bang.json")["giay"] * 30)
    if not anh or len(anh) != can:
        sys.exit(f"✘ Có {len(anh)} khung hình nhưng video cần {can}: chạy lại bước video.")
    so = len(anh[0].stem.split("-")[1])
    chay([*FF, "-framerate", "30", "-i", da / "render" / "khung" / f"element-%0{so}d.jpeg", "-c:v", "libx264", "-preset", "slow", "-crf", "13",
          "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", da / "render" / "hinh.mp4"])


def dung_video(da, it_bo_nho, doan):
    khung = da / "render" / "khung"
    if doan:
        if not khung.is_dir():
            sys.exit("✘ Video này chưa giữ khung hình: chạy bước video --it-bo-nho trước.")
        moi = da / "render" / "khung-moi"
        shutil.rmtree(moi, ignore_errors=True)
        dung_hinh(da, moi, "--chuoi-anh", "--concurrency", "1", "--cache-mb", "128", "--doan", doan)
        theo_so = {int(p.stem.split("-")[1]): p for p in khung.glob("element-*.jpeg")}
        for p in moi.glob("element-*.jpeg"):
            p.replace(theo_so[int(p.stem.split("-")[1])])
        shutil.rmtree(moi)
        return ma_hoa_chuoi(da)
    shutil.rmtree(khung, ignore_errors=True)
    if it_bo_nho:
        dung_hinh(da, khung, "--chuoi-anh", "--concurrency", "1", "--cache-mb", "128")
        return ma_hoa_chuoi(da)
    tho = da / "render" / "hinh-tho.mp4"
    dung_hinh(da, tho, "--concurrency", "2")
    # bộ mã hóa của bộ dựng ghi dải màu đầy đủ: đổi sang dải chuẩn để điện thoại, mạng xã hội hiện đúng màu
    chay([*FF, "-i", tho, "-vf", "scale=in_range=full:out_range=tv:flags=accurate_rnd,format=yuv420p", "-c:v", "libx264", "-crf", "15",
          "-preset", "medium", "-color_range", "tv", da / "render" / "hinh.mp4"])
    tho.unlink()


def tron_tieng(da, tam):
    t = doc(da / "tieng.json") if (da / "tieng.json").exists() else {}
    ten = str(t.get("nhac") or "")
    if not ten:
        sys.exit("✘ tieng.json chưa chọn nhạc (mục \"nhac\"): ghi mã trong kho nhạc, ví dụ NH0001, hoặc đường dẫn file của người dùng.")
    import kho_am
    r = kho_am.tim("nhac", ten)
    nhac = Path(r["_file"]) if r else da / ten  # đường dẫn đầy đủ thì phần `da` tự bị bỏ qua
    if not nhac.is_file():
        sys.exit(f"✘ Không thấy nhạc {ten}")
    lenh = ["--giong", da / "giong" / "giong.wav", "--nhac", nhac, "--ra", tam / "tieng.wav"]
    lenh += [f"--{k.replace('_', '-')}={t[k]}" for k in TUY_CHON_TIENG if k in t]
    if t.get("lang_nhac"):
        lenh += ["--lang-nhac=" + ",".join(map(str, t["lang_nhac"]))]
    if "su_kien" in t:  # video giữ lời thật: tự chọn vài mốc; bỏ mục này thì mốc tự lấy từ bảng cảnh
        (tam / "su-kien.json").write_text(json.dumps(t["su_kien"], ensure_ascii=False), encoding="utf-8")
        lenh += ["--su-kien", tam / "su-kien.json"]
    else:
        lenh += ["--bang", da / "bang.json"]
    chay_day("tron_tieng.py", *lenh)
    for duoi in (".wav", ".moc.json", ".do.json"):  # các lớp tiếng riêng để lại trong thư mục tạm cho dọn luôn
        shutil.copy2(tam / f"tieng{duoi}", da / "render" / f"tieng{duoi}")


def ghep(da):
    chay([*FF, "-i", da / "render" / "hinh.mp4", "-i", da / "render" / "tieng.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-af", "apad", "-t", doc(da / "bang.json")["giay"], "-movflags", "+faststart",
          da / "render" / "ra.mp4"])


def kiem_ra(da):
    import nghiem_thu as nt
    ra = str(da / "render" / "ra.mp4")
    nt.kiem_am_hinh(ra)
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets,width,height", "-of", "json", ra], capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    can = round(doc(da / "bang.json")["giay"] * 30)
    nt.kq((s["width"], s["height"]) == (1080, 1920) and abs(int(s["nb_read_packets"]) - can) <= 1,
          f"hình {s['width']}x{s['height']}, {s['nb_read_packets']} khung (cần {can})")
    lech = doc(da / "render" / "tieng.do.json")["lech_moc_toi_da_s"]
    nt.kq(lech <= 0.05, f"tiếng động lệch nhiều nhất {lech} giây (cho phép 0,05)")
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
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("du_an")
    ap.add_argument("buoc", choices=("kiem", "thu-dau", "anh-mau", "video", "doan", "tieng", "giao"))
    ap.add_argument("--khung", help="số thứ tự khung, cách nhau dấu phẩy (30 khung một giây)")
    ap.add_argument("--it-bo-nho", action="store_true", help="máy ít bộ nhớ: chậm hơn, giữ khung hình để sau này sửa từng đoạn")
    ap.add_argument("--doan", help="khung đầu,khung cuối")
    a = ap.parse_args()
    da = Path(a.du_an).resolve()
    if not (da / "loai.txt").is_file():
        sys.exit(f"✘ Không phải dự án của skill này: {da}")
    if (a.buoc == "doan") != bool(a.doan):
        sys.exit("✘ Bước doan phải có --doan <khung đầu>,<khung cuối>; các bước khác thì không.")
    (da / "render").mkdir(exist_ok=True)
    if a.buoc == "tieng" and not ((da / "render" / "hinh.mp4").exists() and (da / "bang.json").exists()):
        sys.exit("✘ Dự án này chưa dựng hình: chạy bước video trước.")
    if a.buoc == "giao":
        if not (da / "render" / "ra.mp4").exists():
            sys.exit("✘ Dự án này chưa có video.")
        return giao(da)
    with tam_rieng() as tam:
        try:
            if a.buoc == "thu-dau":
                return dung_hinh(da, da / "render" / "thu-dau", "--id", "KiemDau", "--khung", "60,150")
            if a.buoc != "tieng":
                kiem_moc(da)
            if a.buoc == "kiem":
                return
            if a.buoc == "anh-mau":
                return anh_mau(da, [int(x) for x in a.khung.split(",")] if a.khung else None)
            if a.buoc in ("video", "doan"):
                dung_video(da, a.it_bo_nho, a.doan)
            tron_tieng(da, tam)
            ghep(da)
            loi = kiem_ra(da)
        except (KeyError, json.JSONDecodeError, FileNotFoundError) as e:
            sys.exit(f"✘ Thiếu hoặc sai mục: {e}")
        except subprocess.CalledProcessError as e:
            sys.exit(f"✘ Dừng giữa chừng (mã {e.returncode}), xem lỗi ở trên.")
    if loi:
        sys.exit(f"✘ CHƯA ĐẠT, {len(loi)} lỗi, chưa chép sang thanh-pham/. Sửa rồi chạy lại (tối đa 3 vòng). "
                 f"Người dùng đã xem và chấp nhận thì chạy: lam_video.py \"{da}\" giao")
    giao(da)


if __name__ == "__main__":
    main()
