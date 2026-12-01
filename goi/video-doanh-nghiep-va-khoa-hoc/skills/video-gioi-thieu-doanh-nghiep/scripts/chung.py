# -*- coding: utf-8 -*-
"""Hạ tầng kết nối Xưởng Video AI dùng chung (Windows & macOS, Claude & Antigravity)."""
import csv
import json
import os
import site
import subprocess
import sys
from pathlib import Path

GOC_SKILL = Path(__file__).resolve().parent.parent


def tim_xuong_json() -> dict:
    env_p = os.environ.get("XUONG_VIDEO_JSON")
    ung_vien = [Path(env_p)] if env_p else []
    for goc in [Path.cwd(), *Path.cwd().parents, *GOC_SKILL.parents]:
        ung_vien.append(goc / ".claude" / "xuong-video.json")
        ung_vien.append(goc / ".agents" / "xuong-video.json")
    for p in ung_vien:
        if p and p.is_file():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                pass
    return {}


XUONG_CFG = tim_xuong_json()
XUONG_DIR = Path(XUONG_CFG["xuong"]) if XUONG_CFG.get("xuong") else None
MAY_DIR = Path(XUONG_CFG["may"]) if XUONG_CFG.get("may") else None


def nap_moi_truong():
    for b in reversed(XUONG_CFG.get("bin") or []):
        if b and Path(b).exists() and b not in os.environ.get("PATH", ""):
            os.environ["PATH"] = str(b) + os.pathsep + os.environ.get("PATH", "")
    if hasattr(os, "add_dll_directory"):
        try:
            goc = site.getsitepackages() + [site.getusersitepackages()]
        except Exception:
            goc = []
        for sp in goc:
            for sub in ("cublas", "cudnn"):
                d = Path(sp) / "nvidia" / sub / "bin"
                if d.is_dir():
                    try:
                        os.add_dll_directory(str(d))
                    except Exception:
                        pass
                    if str(d) not in os.environ.get("PATH", ""):
                        os.environ["PATH"] = str(d) + os.pathsep + os.environ.get("PATH", "")


nap_moi_truong()
_CO_NVENC = None


def co_nvenc() -> bool:
    global _CO_NVENC
    if _CO_NVENC is None:
        if os.environ.get("MA_HOA_CPU") == "1" or os.environ.get("KHOA_HOC_KHONG_CARD") == "1":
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


def chon_ma_hoa(crf=18, loc=False) -> list[str]:
    crf_i = int(float(crf))
    them = ["-filter_threads", "4"] if loc else []
    if co_nvenc():
        return ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", str(crf_i + 1), "-b:v", "0"] + them
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf_i), "-threads", "4"] + them


def tim_nhac_mac_dinh(ma_uu_tien: str = "NH0001") -> Path | None:
    if not XUONG_DIR:
        return None
    nhac_dir = XUONG_DIR / "tai-nguyen" / "nhac"
    cm = nhac_dir / "chi-muc.csv"
    if cm.is_file():
        with open(cm, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            if r.get("ma") == ma_uu_tien and (nhac_dir / r["tep"]).is_file():
                return nhac_dir / r["tep"]
        for r in rows:
            if r.get("tep") and (nhac_dir / r["tep"]).is_file():
                return nhac_dir / r["tep"]
    return None


def whisper_cpu_model() -> str:
    wm = XUONG_CFG.get("whisper_model") or "small"
    return "small" if wm == "large-v3" else wm


def chay(c, **kw):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        raise SystemExit("✘ Lệnh lỗi: " + " ".join(map(str, c[:6])) + "\n" + (r.stderr or "")[-1200:])
    return r


def dai(p) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
        capture_output=True, text=True, check=True
    )
    return float(r.stdout.strip())


def doc_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def ma_hoa(crf=19):
    return chon_ma_hoa(crf)
