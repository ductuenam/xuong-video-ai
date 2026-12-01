"""Phần dùng chung: đọc cau-hinh.json, in tiếng Việt không lỗi, chạy lệnh không treo."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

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


XUONG = cau_hinh_xuong()


def in_utf8():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _mac_dinh_thu_muc(cfg):
    """Mục thư mục để trống thì lấy mặc định: <xưởng>/du-an/<tên skill>/video|kol|kho khi có xưởng, không thì chỗ cũ."""
    x = XUONG.get("xuong")
    goc = Path(x) / "du-an" / GOC_SKILL.name if x else Path("D:/KOL-LIVESTREAM")
    for k, ten in (("thu_muc_lam_viec", "video"), ("thu_muc_kol", "kol"), ("thu_muc_kho", "kho")):
        if not cfg.get(k):
            cfg[k] = str(goc / ten)
    return cfg


def doc_cau_hinh(duong_dan=None, bat_buoc=True):
    """Tìm cấu hình theo thứ tự: tham số -> KOL_CAU_HINH -> <XUONG>/cau-hinh/kol-ban-quan-ao.json -> GOC_SKILL/cau-hinh.json -> GOC_SKILL/assets/cau-hinh.mau.json."""
    ung = [duong_dan, os.environ.get("KOL_CAU_HINH")]
    if XUONG.get("xuong"):
        ung.append(Path(XUONG["xuong"]) / "cau-hinh" / f"{GOC_SKILL.name}.json")
    ung.extend([GOC_SKILL / "cau-hinh.json", GOC_SKILL / "assets" / "cau-hinh.mau.json"])
    for p in ung:
        if p and Path(p).is_file():
            return _mac_dinh_thu_muc(json.loads(Path(p).read_text(encoding="utf-8")))
    if bat_buoc:
        dich = (Path(XUONG["xuong"]) / "cau-hinh" / f"{GOC_SKILL.name}.json") if XUONG.get("xuong") else (GOC_SKILL / "cau-hinh.json")
        sys.exit(f"Chưa có cấu hình. Chép {GOC_SKILL / 'assets' / 'cau-hinh.mau.json'} thành {dich} rồi điền.")
    return None


def thu_muc(cfg, khoa):
    """Đọc một đường dẫn thư mục trong cấu hình, trả Path."""
    v = (cfg or {}).get(khoa, "")
    if not v:
        sys.exit(f"cau-hinh.json chưa có mục {khoa}.")
    return Path(os.path.expandvars(os.path.expanduser(v)))


def can(cmd):
    if not shutil.which(cmd):
        sys.exit(f"Không tìm thấy {cmd}. Windows: winget install Gyan.FFmpeg rồi mở lại cửa sổ lệnh.")
    return cmd


def chay(args, **kw):
    """Chạy lệnh, không bao giờ chờ bàn phím (tránh treo)."""
    return subprocess.run(args, stdin=subprocess.DEVNULL, **kw)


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
