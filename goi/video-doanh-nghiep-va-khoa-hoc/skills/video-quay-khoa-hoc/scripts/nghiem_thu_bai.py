"""Nghiệm thu thành phẩm bài học. Có ✘ là không giao.

  python nghiem_thu_bai.py <thư mục bài>

Kiểm: khung 1920x1080 30fps; âm lượng -14 LUFS (±1), đỉnh ≤ -1 dBTP; dấu bản quyền không hở quá 20 giây;
bước nào thao tác dài hơn giọng quá 1,5 giây; số vùng đã che; chỗ lặng dài. Xuất lưới khung mỗi 4 giây ra
<bài>/dung/soat-khung.jpg để Claude xem bằng mắt (khoanh, phóng, phụ đề, con trỏ, chỗ lộ thông tin máy chưa dò được).
"""
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import cau_hinh, do_dai, utf8  # noqa: E402


def main():
    utf8()
    bai = Path(sys.argv[1]).resolve(); tp = bai / 'thanh-pham.mp4'; loi = 0
    def bao(dat, s):
        nonlocal loi
        print(('✔ ' if dat else '✘ ') + s); loi += 0 if dat else 1
    if not tp.exists():
        sys.exit('✘ Chưa có thanh-pham.mp4')
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-of', 'csv=p=0', str(tp)], capture_output=True, text=True)
    bao(r.stdout.strip().startswith('1920,1080,30'), f'khung hình {r.stdout.strip()}')
    dai = do_dai(tp); print(f'  thời lượng {dai:.1f}s')
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(tp), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr)
    if i:
        bao(abs(float(i[-1]) + 14) <= 1, f'âm lượng {i[-1]} LUFS')
    if pk:
        bao(float(pk[-1]) <= -0.9, f'đỉnh {pk[-1]} dBTP')
    lich = bai / 'dung' / 'than-dau.lich-dau.json'
    _ch = cau_hinh()
    _meta = json.loads((bai / 'bai.json').read_text(encoding='utf-8')) if (bai / 'bai.json').exists() else {}
    _co_dau = (not _meta.get('khongThuongHieu')) and bool((_ch.get('dauChu') or '').strip() or (_ch.get('nhanDien') and (Path(_ch['nhanDien']) / 'dau-ban-quyen.png').exists()))
    if lich.exists():
        d = json.loads(lich.read_text(encoding='utf-8'))
        doan = d['doan']; bd = doan[0][0] if doan else 0
        ho = max([bd - 3.5] + [b[0] - a[1] for a, b in zip(doan, doan[1:])] + [0])
        lon = max((x[1] - x[0] for x in doan), default=0)
        bao(ho <= 20 and lon <= 20, f'dấu bản quyền: {len(doan)} đoạn, đoạn dài nhất {lon:.1f}s, hở lớn nhất {ho:.1f}s')
    elif _co_dau:
        bao(False, 'không thấy lịch dấu bản quyền')
    else:
        print('  • dấu bản quyền: tắt (không đặt dauChu / dau-ban-quyen.png)')
    sk = json.loads((bai / 'quay' / 'su-kien.json').read_text(encoding='utf-8'))
    # bước có đoạn chờ Claude trả lời (đã tua nhanh) được dư tới 6 giây: lúc đó màn hình vẫn đang hiện chữ chạy, có nhạc nền
    co_tua = lambda b: any(b['t0'] <= z['t0'] < b['t1'] for z in sk.get('tua', []))
    tran = [b for b in sk['buoc'] if b['tran'] > (6 if co_tua(b) else 1.5)]
    bao(not tran, 'thao tác khớp giọng' + ('' if not tran else ': ' + ', '.join(f"{b['id']} dư {b['tran']}s" for b in tran)))
    print(f"  vùng che thông tin: {len(sk.get('che', []))} (máy chỉ dò chữ trong trang; ảnh, video trong trang phải xem bằng mắt)")
    r = subprocess.run(['ffmpeg', '-i', str(tp), '-af', 'silencedetect=n=-45dB:d=1.5', '-f', 'null', '-'], capture_output=True, text=True)
    lang = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r.stderr)]
    lang = [x for x in lang if x < dai - 5]
    bao(not lang, 'không có đoạn lặng trên 1,5 giây' + ('' if not lang else f': {lang}'))
    n = max(1, int(dai / 4))
    cot = 5; hang = (n + cot - 1) // cot
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tp), '-vf', f'fps=1/4,scale=384:-1,tile={cot}x{hang}', '-frames:v', '1',
                    str(bai / 'dung' / 'soat-khung.jpg')])
    print(f'  lưới khung: {bai / "dung" / "soat-khung.jpg"} (Claude phải xem trước khi giao)')
    print('✔ Nghiệm thu máy đạt' if not loi else f'✘ {loi} mục chưa đạt, sửa rồi dựng lại')
    sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
