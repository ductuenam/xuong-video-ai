"""Phần dùng chung: tìm hồ sơ kênh, đường dẫn engine, chạy lệnh ngoài."""
import contextlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
GOC_SKILL = Path(__file__).resolve().parent.parent


def cau_hinh_xuong():
    """Đọc cấu hình xưởng: ưu tiên XUONG_VIDEO_JSON -> .claude/xuong-video.json -> .agents/xuong-video.json.
    Thêm thư mục ffmpeg, node của xưởng vào đầu PATH của tiến trình này."""
    ung_vien = []
    if os.environ.get("XUONG_VIDEO_JSON"):
        ung_vien.append(Path(os.environ["XUONG_VIDEO_JSON"]))
    for goc in (Path(__file__).resolve(), Path.cwd().resolve()):
        for p in (goc, *goc.parents):
            ung_vien.append(p / ".claude" / "xuong-video.json")
            ung_vien.append(p / ".agents" / "xuong-video.json")
    for f in ung_vien:
        if f.is_file():
            c = json.loads(f.read_text(encoding="utf-8"))
            for d in reversed(c.get("bin", [])):
                if d and d not in os.environ.get("PATH", "").split(os.pathsep):
                    os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
            return c
    return {}


CFG = cau_hinh_xuong()
XUONG = Path(CFG["xuong"]) if CFG.get("xuong") else None
ENGINE = Path(CFG.get("engine") or Path.home() / ".video-ngan" / "engine")


def kiem_so_dong(canh, so_dong):
    """Kiểm số dòng trong canh.json: tu = dòng đầu của cảnh (đếm từ 1, 0 là đầu video), den = dòng đầu của cảnh sau.
    Bắt cảnh hở hoặc chồng nhau, và mốc ghi bằng số dòng nằm ngoài cảnh. Lệch đều cả bài một dòng thì không bắt được:
    xem cột "dòng … «câu đầu»" lap_canh.py in ra cạnh chữ trên hình. Trả về danh sách lỗi."""
    sai = []
    for k, x in enumerate(canh):
        dau, sau = max(1, x["tu"]), (so_dong + 1 if x["den"] == "het" else x["den"])
        if k + 1 < len(canh) and x["den"] != canh[k + 1]["tu"]:
            sai.append(f"cảnh {k + 1} ({x['loai']}) den={x['den']} nhưng cảnh sau tu={canh[k + 1]['tu']}")
        for m in x.get("moc", []) + ([x["at"]] if "at" in x else []):
            dong = m[0] if isinstance(m, list) else (m if isinstance(m, int) and not isinstance(m, bool) and m > 0 else None)
            if dong is not None and not (dau <= dong < sau):
                sai.append(f"cảnh {k + 1} ({x['loai']}, dòng {dau} đến {sau - 1}) có mốc dòng {dong} nằm ngoài cảnh")
    return sai


def _dung_luong(p):
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


@contextlib.contextmanager
def tam_rieng():
    """Remotion chép nguyên liệu vào thư mục Temp mỗi lần dựng và không tự xóa (đo 08/11/2026: 325 thư mục, 24 GB).
    Trỏ TEMP của các lệnh con vào %TEMP%\\video-ngan\\<lần chạy>, xong thì xóa đúng thư mục đó.
    Chỉ đụng vào thư mục của chính mình: lần dựng khác, phiên khác (video quần áo...) dùng Temp chung, không bị ảnh hưởng.
    Đường dẫn ở ổ hệ thống, chữ không dấu, vì Chrome của Remotion có thể lỗi với đường dẫn có dấu."""
    goc = Path(os.environ.get("VIDEO_NGAN_TEMP_GOC") or tempfile.gettempdir()) / "video-ngan"
    goc.mkdir(parents=True, exist_ok=True)
    for cu in goc.iterdir():  # sót lại từ lần chạy bị ngắt giữa chừng, quá 6 giờ
        try:
            if time.time() - cu.stat().st_mtime > 6 * 3600:
                shutil.rmtree(cu, ignore_errors=True)
        except OSError:
            pass
    tam = goc / f"{os.getpid()}-{int(time.time())}"
    tam.mkdir()
    cu_env = {k: os.environ.get(k) for k in ("TEMP", "TMP", "TMPDIR")}
    os.environ.update({"TEMP": str(tam), "TMP": str(tam), "TMPDIR": str(tam), "VIDEO_NGAN_TEMP_GOC": str(goc.parent)})
    try:
        yield tam
    finally:
        for k, v in cu_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        mb = _dung_luong(tam) / 2 ** 20
        shutil.rmtree(tam, ignore_errors=True)
        print(f"(dọn thư mục tạm {mb:.0f} MB{'' if not tam.exists() else ', còn sót: ' + str(tam)})")


def doc(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def ghi(p, x, thut=None):
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=thut), encoding="utf-8")


def ho_so(du_an):
    """Tìm ho-so-kenh.json ở thư mục dự án hoặc các thư mục cha.
    <dự án>/kenh-rieng.json (nếu có) đè vài khóa cho riêng dự án đó (vd "ten", "giongAI" của video BNI), không sửa hồ sơ của học viên."""
    d = Path(du_an).resolve()
    h = None
    for x in [d, *d.parents]:
        f = x / "ho-so-kenh.json"
        if f.exists():
            h = doc(f)
            h["_goc"] = str(x)
            break
    if h is None and XUONG and (XUONG / "ho-so-kenh.json").exists():
        h = doc(XUONG / "ho-so-kenh.json")
        h["_goc"] = str(XUONG)
    if h is not None:
        if (d / "kenh-rieng.json").exists():
            h.update({k: v for k, v in doc(d / "kenh-rieng.json").items() if not k.startswith("_")})
        return h
    sys.exit(f"✘ Không thấy ho-so-kenh.json ở {d} hoặc thư mục cha. Chưa cài Xưởng Video AI: hãy chạy lại câu lệnh cài Xưởng Video AI.")


def goc_kho_canh(h):
    """Gốc kho cảnh: <xưởng>/tai-nguyen/canh (có cả cua-toi/). Chưa có cấu hình xưởng thì lấy theo hồ sơ."""
    if XUONG:
        return XUONG / "tai-nguyen" / "canh"
    return duong_dan(h, (h.get("khoCanh") or {}).get("thuMuc") or "tai-nguyen/canh")


def goc_kho_anh(h):
    """Gốc kho ảnh minh họa dọc 9:16: <xưởng>/tai-nguyen/anh."""
    if XUONG:
        return XUONG / "tai-nguyen" / "anh"
    return duong_dan(h, "tai-nguyen/anh")


def kho_canh(h):
    """Đọc kho cảnh + kho ảnh minh họa: trả về (gốc kho cảnh, {mã: {"ma", "nhom", "mo_ta", "tu_khoa", "loai_nguon", "file"}}).
    Ưu tiên cột `tep` của chi-muc.csv (bỏ dòng trang_thai=an) ở cả tai-nguyen/canh và tai-nguyen/anh; thêm tệp riêng trong cua-toi/."""
    import csv
    kho = goc_kho_canh(h)
    kho_a = goc_kho_anh(h)
    cac, an = {}, set()
    for loai_ng, goc in (("canh", kho), ("anh", kho_a)):
        cm = goc / "chi-muc.csv"
        if cm.is_file():
            with cm.open(encoding="utf-8-sig") as f:
                for r in csv.DictReader(f):
                    ma = (r.get("ma") or "").strip()
                    if not ma:
                        continue
                    if (r.get("trang_thai") or "").strip() == "an":
                        an.add(ma)
                        continue
                    p = goc / (r.get("tep") or "")
                    if r.get("tep") and p.is_file():
                        tk = ";".join(filter(None, [r.get("tu_khoa", ""), r.get("nganh", "")]))
                        cac[ma] = {"ma": ma, "nhom": r.get("nhom", ""), "mo_ta": r.get("mo_ta", ""),
                                   "tu_khoa": tk, "loai_nguon": loai_ng, "file": p}
    if kho.is_dir():
        for p in kho.rglob("*.mp4"):
            ma = p.stem.split("_")[0]
            if ma not in cac and ma not in an:
                cac[ma] = {"ma": ma, "nhom": p.parent.name, "mo_ta": "", "tu_khoa": "", "loai_nguon": "canh", "file": p}
    if kho_a.is_dir():
        for p in kho_a.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".webp", ".jpg", ".jpeg", ".png"} and "xem-truoc" not in p.parts:
                ma = p.stem.split("_")[0]
                if ma not in cac and ma not in an:
                    cac[ma] = {"ma": ma, "nhom": p.parent.name, "mo_ta": "", "tu_khoa": "", "loai_nguon": "anh", "file": p}
    return kho, cac


def anh_thanh_clip(nguon: Path, dich: Path, giay: int = 8):
    """Biến ảnh minh họa dọc 9:16 (ANxxxx.webp/.jpg/.png) thành clip dọc 1080×1920 zoom chậm mượt để dựng chung Remotion."""
    dich.parent.mkdir(parents=True, exist_ok=True)
    d_frames = giay * 25
    vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
          f"zoompan=z='1+0.05*on/{d_frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
          f"d={d_frames}:s=1080x1920:fps=25,format=yuv420p")
    chay(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-loop", "1", "-i", nguon,
          "-t", str(giay), "-vf", vf, "-an", "-c:v", "libx264", "-threads", "4", "-preset", "fast", "-crf", "18", dich])


def duong_dan(h, gia_tri):
    """Đường dẫn trong hồ sơ có thể tuyệt đối hoặc tính từ thư mục chứa hồ sơ."""
    p = Path(gia_tri)
    return p if p.is_absolute() else Path(h["_goc"]) / p


def chay(cmd, **k):
    return subprocess.run([str(x) for x in cmd], check=True, **k)


def ffmpeg_ma_hoa():
    """h264_nvenc khi có GPU NVIDIA dùng được, không thì libx264."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True)
    if r.returncode == 0:
        return ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-b:v", "30M"]
    return ["-c:v", "libx264", "-preset", "medium", "-crf", "14"]


_CO_NVENC = None


def co_nvenc() -> bool:
    global _CO_NVENC
    if _CO_NVENC is None:
        if os.environ.get("MA_HOA_CPU") == "1":
            _CO_NVENC = False
        else:
            try:
                r = subprocess.run(
                    ["ffmpeg", "-hide_banner", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.2",
                     "-c:v", "h264_nvenc", "-f", "null", "-"],
                    capture_output=True, timeout=20
                )
                _CO_NVENC = (r.returncode == 0)
            except Exception:
                _CO_NVENC = False
    return _CO_NVENC


def chon_ma_hoa(crf=18, loc=False, nhanh=False, yeu=False) -> list[str]:
    crf_i = int(float(crf))
    them = ["-filter_threads", "4"] if loc else []
    if co_nvenc():
        return ["-c:v", "h264_nvenc", "-preset", "p4" if nhanh else "p5", "-rc", "vbr", "-cq", str(crf_i + 1), "-b:v", "0"] + them
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf_i), "-threads", "2" if yeu else "4"] + them
