"""Tạo giọng cho từng bước của bài bằng scripts/giong.py (ElevenLabs bằng khóa của khách, không có khóa thì giọng Microsoft miễn phí).

  python tao_giong_buoc.py <thư mục bài>             tạo bước nào chưa có file giọng
  python tao_giong_buoc.py <thư mục bài> --lai b3 b5  tạo lại đúng các bước này (sửa từ đọc sai)

loi.json: {"b1": "lời đọc bước 1", ...}. Lời đọc viết số bằng chữ, có ít nhất một câu cảm thán hoặc câu hỏi và tiểu từ
(đọc tự nhiên hơn). Chữ hiện trên màn để ở phu-de.json, viết chữ số.
"""
import argparse, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import cau_hinh, do_dai, utf8  # noqa: E402


def main():
    utf8()
    ap = argparse.ArgumentParser(); ap.add_argument('bai'); ap.add_argument('--lai', nargs='*', default=[])
    ap.add_argument('--khong-nghe', action='store_true')
    a = ap.parse_args()
    cau_hinh(); sc = Path(__file__).resolve().parent
    bai = Path(a.bai).resolve(); (bai / 'giong').mkdir(exist_ok=True)
    loi = json.loads((bai / 'loi.json').read_text(encoding='utf-8'))
    # lỗi 51: sửa lời trong loi.json mà file giọng cũ còn đó thì máy bỏ qua, giọng vẫn là lời cũ.
    # Ghi lời đã đọc của từng bước vào giong/_da-doc.json; lời khác thì tự tạo lại bước đó.
    so = bai / 'giong' / '_da-doc.json'
    da = json.loads(so.read_text(encoding='utf-8')) if so.exists() else {}
    for k, chu in loi.items():
        f = bai / 'giong' / f'{k}.mp3'
        if f.exists() and k not in a.lai and da.get(k, chu) == chu:
            da[k] = chu
            continue
        if f.exists() and k not in a.lai:
            print(f'  lời bước {k} đã đổi: tạo lại giọng', flush=True)
        r = subprocess.run([sys.executable, str(sc / 'giong.py'), '--chu', chu, '--ra', str(bai / 'giong' / f'{k}.mp3')])
        if r.returncode:
            sys.exit(f'✘ Tạo giọng bước {k} lỗi')
        da[k] = chu; so.write_text(json.dumps(da, ensure_ascii=False, indent=1), encoding='utf-8')
    so.write_text(json.dumps(da, ensure_ascii=False, indent=1), encoding='utf-8')
    tong = 0
    for k in loi:
        d = do_dai(bai / 'giong' / f'{k}.mp3'); tong += d
        print(f'  {k}: {d:.1f}s')
    print(f'Tổng giọng: {tong:.1f}s', flush=True)
    if a.khong_nghe:
        return
    print('Nghe thử vài tệp giong/*.mp3; chữ đọc sai thì sửa loi.json rồi chạy lại (máy tự tạo lại bước đã đổi).', flush=True)


if __name__ == '__main__':
    main()
