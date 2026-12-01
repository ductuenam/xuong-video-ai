"""Hàm dùng chung cho skill ab-edit (Windows): đường dẫn, FFmpeg, thương hiệu, luật an toàn file."""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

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
SKILL = Path(__file__).resolve().parent.parent
XUONG_GOC = Path(XUONG["xuong"]) if XUONG.get("xuong") else None


def doc_config():
    """Đọc cấu hình riêng: ưu tiên AB_EDIT_CONFIG -> <XUONG>/cau-hinh/ab-edit.json -> SKILL/cau-hinh.json (hoặc config.json cũ) -> SKILL/assets/config.mau.json."""
    mau_p = SKILL / "assets" / "config.mau.json"
    mau = json.loads(mau_p.read_text(encoding="utf-8")) if mau_p.is_file() else {}
    ung = [os.environ.get("AB_EDIT_CONFIG")]
    if XUONG_GOC:
        ung.append(XUONG_GOC / "cau-hinh" / "ab-edit.json")
    ung.extend([SKILL / "cau-hinh.json", SKILL / "config.json"])
    for p in ung:
        if p and Path(p).is_file():
            return {**mau, **json.loads(Path(p).read_text(encoding="utf-8"))}
    return mau


CFG = doc_config()
# Thư mục làm việc. Ưu tiên: AVS_STUDIO > cấu hình "studio" (đặt rõ thì dùng bố cục cũ 02/05/06/07) >
# xưởng (xuong-video.json, bố cục mới) > "video-studio" (cách cũ khi không có xưởng).
_RIENG = os.environ.get("AVS_STUDIO") or CFG.get("studio")
if _RIENG or not XUONG_GOC:
    STUDIO = Path(_RIENG or "video-studio")
    SOURCE_THO = STUDIO / "02-source-tho"
    TAI_NGUYEN = STUDIO / "05-tai-nguyen"
    THANH_PHAM = STUDIO / "06-thanh-pham"
    DU_AN = STUDIO / "07-du-an"
    BACKUP = STUDIO / "_backup"
else:
    STUDIO = XUONG_GOC / "du-an" / "ab-edit"                # dự án + file làm việc của ab-edit
    SOURCE_THO = STUDIO / "_nguon-tho"                       # file gốc, chỉ đọc
    TAI_NGUYEN = STUDIO / "_tai-nguyen"                      # tài nguyên riêng của ab-edit
    THANH_PHAM = XUONG_GOC / "thanh-pham"                    # video xuất
    DU_AN = STUDIO
    BACKUP = STUDIO / "_backup"
# Nhạc/tiếng dùng chung của xưởng: <xưởng>/tai-nguyen/nhac|am/ (tra tệp trong chi-muc.csv, cột `tep`)
KHO_CHUNG = (XUONG_GOC / "tai-nguyen") if XUONG_GOC else None
THU_MUC_BRANDS = ([XUONG_GOC / "cau-hinh" / "brands"] if XUONG_GOC else []) + [SKILL / "brands", SKILL / "assets" / "brands"]
BRANDS = (XUONG_GOC / "cau-hinh" / "brands") if XUONG_GOC else (SKILL / "assets" / "brands")

# Đuôi file KHÔNG BAO GIỜ được xoá bằng script (bài học sự cố 14/10/2026)
MEDIA_EXT = {".mp4", ".mov", ".mkv", ".mxf", ".avi", ".mp3", ".wav", ".m4a", ".aac", ".flac", ".png", ".jpg", ".jpeg", ".webp"}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def tim_ffmpeg(ten: str = "ffmpeg") -> str:
    """Tìm ffmpeg/ffprobe: PATH → lối tắt winget → thư mục gói winget."""
    p = shutil.which(ten)
    if p:
        return p
    la = Path(os.environ.get("LOCALAPPDATA", ""))
    link = la / "Microsoft" / "WinGet" / "Links" / f"{ten}.exe"
    if link.exists():
        return str(link)
    for f in (la / "Microsoft" / "WinGet" / "Packages").glob(f"Gyan.FFmpeg*/**/bin/{ten}.exe"):
        return str(f)
    raise SystemExit(f"Không tìm thấy {ten}. Cài: winget install Gyan.FFmpeg")


_NVENC = None


def ma_hoa(bitrate: str = "40M") -> list:
    """Tham số mã hoá H.264: NVENC nếu driver hỗ trợ (FFmpeg 9 cần driver NVIDIA ≥ 610), không thì libx264 (CPU)."""
    global _NVENC
    if _NVENC is None:
        r = subprocess.run([tim_ffmpeg(), "-v", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"],
                           capture_output=True)
        _NVENC = r.returncode == 0
    if _NVENC:
        return ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-b:v", bitrate, "-pix_fmt", "yuv420p"]
    return ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p"]


def doc_brand(ten_hoac_file: str | None = None) -> dict:
    """Đọc hồ sơ thương hiệu từ <XUONG>/cau-hinh/brands/<tên>.json -> SKILL/brands/ -> SKILL/assets/brands/ (hoặc đường dẫn file)."""
    ten = ten_hoac_file or CFG.get("brand_mac_dinh", "_mau")
    p = Path(ten)
    if not p.is_file():
        ten_tep = ten if ten.endswith(".json") else f"{ten}.json"
        for tm in THU_MUC_BRANDS:
            if (tm / ten_tep).is_file():
                p = tm / ten_tep
                break
    if not p.is_file():
        co = sorted({x.stem for tm in THU_MUC_BRANDS if tm.is_dir() for x in tm.glob("*.json")})
        raise SystemExit(f"Không thấy thương hiệu: {ten_hoac_file}. Có: {', '.join(co)}")
    return json.loads(p.read_text(encoding="utf-8"))


def thoi_luong(file: Path) -> float:
    out = subprocess.run(
        [tim_ffmpeg("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "json", str(file)],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(json.loads(out)["format"]["duration"])


def chan_ghi_source(file: Path) -> None:
    """Không bao giờ ghi/xoá trong thư mục nguồn thô (02-source-tho hoặc _nguon-tho)."""
    f = Path(file).resolve()
    if f == SOURCE_THO.resolve() or SOURCE_THO.resolve() in f.parents:
        raise SystemExit(f"Từ chối: không được ghi vào thư mục nguồn thô {SOURCE_THO.name} ({f.name}).")


def sao_luu(file: Path) -> None:
    """Sao lưu bản cũ vào _backup trước khi ghi đè."""
    file = Path(file)
    if file.exists() and file.is_file():
        BACKUP.mkdir(parents=True, exist_ok=True)
        dich = BACKUP / f"{datetime.now():%Y%m%d_%H%M%S}_{file.name}"
        shutil.copy2(file, dich)


def xoa_tam(file: Path) -> None:
    """Chỉ xoá file tạm KHÔNG phải media; media thì giữ lại (dồn vào _backup)."""
    file = Path(file)
    chan_ghi_source(file)
    if not file.exists():
        return
    if file.suffix.lower() in MEDIA_EXT:
        sao_luu(file)
    file.unlink()
