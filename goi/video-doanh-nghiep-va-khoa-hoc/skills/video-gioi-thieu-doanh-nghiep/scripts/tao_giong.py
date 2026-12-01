# -*- coding: utf-8 -*-
"""Tạo giọng tự động cho từng đoạn [sNN] trong loi.txt (hỗ trợ ElevenLabs qua biến môi trường hoặc giọng Microsoft edge-tts miễn phí).

  python -X utf8 tao_giong.py <thư mục dự án> [--giong nu|nam] [--toc +5%]
"""
import argparse
import asyncio
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chung  # noqa: E402


def _eleven(chu: str, ra: Path):
    khoa = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    vid = os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    body = json.dumps({
        "text": chu,
        "model_id": os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"),
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 1.03},
    }).encode("utf-8")
    rq = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
        data=body,
        headers={"xi-api-key": khoa, "Content-Type": "application/json", "Accept": "audio/mpeg"},
    )
    with urllib.request.urlopen(rq, timeout=180) as r:
        ra.write_bytes(r.read())


def _edge(chu: str, ra: Path, voice: str, toc: str):
    import edge_tts
    for lan in range(4):
        try:
            asyncio.run(edge_tts.Communicate(chu, voice, rate=toc).save(str(ra)))
            if ra.exists() and ra.stat().st_size > 800:
                return
        except Exception:
            time.sleep(2 + 2 * lan)
    sys.exit(f"✘ Không tạo được giọng cho {ra.name}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("du_an")
    ap.add_argument("--giong", choices=("nu", "nam"), default="nu")
    ap.add_argument("--toc", default="+5%")
    ap.add_argument("--edge", action="store_true", help="ép dùng giọng Microsoft miễn phí")
    a = ap.parse_args()

    da = Path(a.du_an).resolve()
    loi_p = da / "loi.txt"
    if not loi_p.is_file():
        sys.exit(f"✘ Không thấy {loi_p}")
    gdir = da / "giong"
    gdir.mkdir(parents=True, exist_ok=True)
    dung_el = bool(os.environ.get("ELEVENLABS_API_KEY") and os.environ.get("ELEVENLABS_VOICE_ID") and not a.edge)
    voice = "vi-VN-HoaiMyNeural" if a.giong == "nu" else "vi-VN-NamMinhNeural"

    doan = re.findall(r"^\[(\w+)\]\s*(.+)$", loi_p.read_text(encoding="utf-8"), re.M)
    if not doan:
        sys.exit("✘ Không tìm thấy dòng [sNN] nào trong loi.txt")
    for ma, raw in doan:
        chu = re.sub(r"\[[^\]]+\]", "", raw).strip() if not dung_el else raw.strip()
        ra = gdir / f"{ma}.mp3"
        if dung_el:
            _eleven(chu, ra)
        else:
            _edge(chu, ra, voice, a.toc)
        print(f"✔ {ra.name} ({'ElevenLabs' if dung_el else voice})")


if __name__ == "__main__":
    main()
