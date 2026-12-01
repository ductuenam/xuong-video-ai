"""Tạo giọng đọc cho một đoạn lời. Không chứa khóa: khóa của KHÁCH đặt trong biến môi trường.

  python giong.py --chu "lời đọc" --ra giong/b1.mp3 [--edge-giong vi-VN-NamMinhNeural]

Chọn nguồn (cấu hình ~/.video-khoa-hoc/cau-hinh.json, mục "giong": {"nguon": "tu-dong" | "elevenlabs" | "edge"}):
- elevenlabs: giọng nhân bản của chính khách. Cần 2 biến môi trường do khách tự đặt:
    ELEVENLABS_API_KEY   = khóa API của tài khoản ElevenLabs của khách
    ELEVENLABS_VOICE_ID  = mã giọng (giọng khách tự nhân bản trong ElevenLabs)
  (tùy chọn ELEVENLABS_MODEL, mặc định eleven_multilingual_v2)
- edge: giọng Microsoft miễn phí (thư viện edge-tts, cần mạng), mặc định vi-VN-HoaiMyNeural (nữ) / vi-VN-NamMinhNeural (nam).
- tu-dong: có đủ 2 biến ElevenLabs thì dùng ElevenLabs, không thì edge.
"""
import argparse, asyncio, json, os, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


import chung  # noqa: E402
def cau_hinh_giong():
    return dict(chung.cau_hinh().get('giong') or {"nguon": "tu-dong", "edgeGiong": "vi-VN-HoaiMyNeural", "toc": "+9%"})


def eleven(chu, ra):
    khoa = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    giong = os.environ.get('ELEVENLABS_VOICE_ID', '').strip()
    if not khoa or not giong:
        sys.exit('✘ Thiếu biến môi trường ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID (xem SKILL.md mục "Giọng").')
    than = json.dumps({"text": chu, "model_id": os.environ.get('ELEVENLABS_MODEL', 'eleven_multilingual_v2'),
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 1.05}}).encode('utf-8')
    rq = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{giong}?output_format=mp3_44100_128', data=than,
                                headers={'xi-api-key': khoa, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
    try:
        with urllib.request.urlopen(rq, timeout=180) as r:
            ra.write_bytes(r.read())
    except Exception as e:  # không in khóa
        sys.exit(f'✘ ElevenLabs lỗi: {getattr(e, "code", "")} {getattr(e, "reason", e)} (hết lượt, sai khóa hay sai mã giọng?)')


def edge(chu, ra, ten, toc):
    try:
        import edge_tts
    except ImportError:
        sys.exit('✘ Chưa có thư viện edge-tts: python -m pip install --user edge-tts')
    import time
    for lan in range(4):   # dịch vụ miễn phí đôi khi trả rỗng (NoAudioReceived): thử lại
        try:
            asyncio.run(edge_tts.Communicate(chu, ten, rate=toc).save(str(ra)))
            if ra.exists() and ra.stat().st_size > 1000:
                return
        except Exception as e:
            print(f'  giọng Microsoft lỗi lần {lan + 1}: {type(e).__name__}, thử lại...', flush=True)
        time.sleep(2 + 3 * lan)
    sys.exit('✘ Giọng Microsoft không trả âm thanh sau 4 lần (mạng?). Thử lại sau hoặc dùng ElevenLabs.')


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    ap = argparse.ArgumentParser(); ap.add_argument('--chu', required=True); ap.add_argument('--ra', required=True)
    ap.add_argument('--edge-giong', default=None)
    a = ap.parse_args()
    g = cau_hinh_giong(); ra = Path(a.ra); ra.parent.mkdir(parents=True, exist_ok=True)
    nguon = g.get('nguon', 'tu-dong')
    if nguon == 'tu-dong':
        nguon = 'elevenlabs' if os.environ.get('ELEVENLABS_API_KEY') and os.environ.get('ELEVENLABS_VOICE_ID') else 'edge'
    if nguon == 'elevenlabs' and not a.edge_giong:
        eleven(a.chu, ra)
    else:
        edge(a.chu, ra, a.edge_giong or g.get('edgeGiong', 'vi-VN-HoaiMyNeural'), g.get('toc', '+9%'))
    if not ra.exists() or ra.stat().st_size < 1000:
        sys.exit(f'✘ Không tạo được giọng: {ra}')
    print(f'  giọng ({nguon}): {ra.name}')


if __name__ == '__main__':
    main()
