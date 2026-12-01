import subprocess
"""Đọc cấu hình riêng (<xưởng>/cau-hinh/kol-lookbook.json, tương thích ngược cau-hinh.json). Mọi đường dẫn trong gói lấy từ đây, không ghi cứng.

Cấu hình (tạo từ assets/cau-hinh.mau.json):
  thu_muc_du_an   : nơi mỗi video một thư mục con (để trống = <xưởng>/du-an/kol-lookbook/du-an)
  thu_muc_tai_ve  : thư mục trình duyệt tự lưu tệp tải về (nơi có goi-muse-*.bin)
  thu_muc_tam     : nơi ghi khung soi, tờ soát (nên ở ổ có nhiều chỗ trống, KHÔNG để ổ C nếu ổ C nhỏ)
  kho_thanh_pham  : nơi lưu video đạt kèm clip gốc
  thu_muc_nhac    : nơi anh chị để nhạc có quyền dùng
"""
import json
import os
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent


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


def cau_hinh():
    ung = [os.environ.get("KOL_LOOKBOOK_CAU_HINH")]
    if XUONG.get("xuong"):
        ung.append(Path(XUONG["xuong"]) / "cau-hinh" / f"{GOC.name}.json")
    ung.extend([GOC / "cau-hinh.json", GOC / "assets" / "cau-hinh.mau.json"])
    p = next((Path(x) for x in ung if x and Path(x).is_file()), GOC / "assets" / "cau-hinh.mau.json")
    ch = json.loads(p.read_text(encoding="utf-8"))
    # Mục để trống: mặc định <xưởng>/du-an/kol-lookbook/<mục> khi có xưởng, không thì ~/KOL-LOOKBOOK/<mục> (cách cũ)
    x = XUONG.get("xuong")
    goc = Path(x) / "du-an" / "kol-lookbook" if x else Path.home() / "KOL-LOOKBOOK"
    for k, ten in (("thu_muc_tam", "tam"), ("kho_thanh_pham", "kho"), ("thu_muc_du_an", "du-an"), ("thu_muc_nhac", "nhac")):
        ch[k] = str(Path(ch.get(k) or (goc / ten)).expanduser())
    ch["thu_muc_tai_ve"] = str(Path(ch.get("thu_muc_tai_ve") or (Path.home() / "Downloads")).expanduser())
    return ch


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
