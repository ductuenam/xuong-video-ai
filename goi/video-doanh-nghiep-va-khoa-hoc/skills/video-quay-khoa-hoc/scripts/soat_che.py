"""Soát che trên bản quay THÔ, trước khi dựng (người dẫn 11/11/2026: bài 11 phải dựng hai lần vì email lộ 2,6 giây).

  python soat_che.py <thư mục bài> [--chi-bao]

Ảnh mẫu chữ riêng tư (email, tên tài khoản... cắt từ ảnh chụp màn quay, đúng cỡ 150%):
  - <bài>/mau/rieng/*.png       mẫu riêng của bài
  - ~/.video-khoa-hoc/rieng/*.png  mẫu dùng chung mọi bài (email tài khoản quay); KHÔNG đưa vào gói skill
Máy đọc bản quay thô 2 khung mỗi giây, tìm mẫu trên từng khung. Chỗ thấy chữ mà không có vùng che nào trùm lên đúng lúc đó là lộ.
Mặc định tự thêm vùng che cho mọi chỗ lộ vào quay/su-kien.json (rộng thêm 10 px, sớm và trễ thêm nửa giây), bản cũ lưu
      quay/su-kien.truoc-soat.json. Vá xong vẫn phải xem khung che ở bước xem-lai.
--chi-bao: chỉ báo, không vá (thoát 1 nếu lộ). Không có ảnh mẫu nào thì bỏ qua (thoát 0).
"""
import json, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import utf8  # noqa: E402

BUOC_GIAY = 0.5     # 2 khung mỗi giây
NGUONG = 0.82


def mau_rieng(bai):
    ds = sorted((bai / 'mau' / 'rieng').glob('*.png')) + sorted((Path.home() / '.video-khoa-hoc' / 'rieng').glob('*.png'))
    import cv2, numpy as np
    return [(f.name, cv2.imdecode(np.fromfile(str(f), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)) for f in ds]


def trum(z, x, y, w, h):
    """Vùng che z có trùm ít nhất 80% khung chữ không."""
    ox = max(0, min(z['x'] + z['w'], x + w) - max(z['x'], x)); oy = max(0, min(z['y'] + z['h'], y + h) - max(z['y'], y))
    return ox * oy >= 0.8 * w * h


def main():
    utf8()
    import cv2, numpy as np
    bai = Path(sys.argv[1]).resolve(); va = '--chi-bao' not in sys.argv
    q = bai / 'quay'; tho = q / 'tho.mp4'
    mau = mau_rieng(bai)
    if not mau:
        print('soát che: chưa có ảnh mẫu chữ riêng tư (mau/rieng/ hoặc ~/.video-khoa-hoc/rieng/), bỏ qua')
        return
    sk = json.loads((q / 'su-kien.json').read_text(encoding='utf-8'))
    from dung_bai import tim_dong_bo
    lech = tim_dong_bo(tho) - sk['t_chop']
    W, H = 1920, 1080
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(tho), '-vf', f'fps={1 / BUOC_GIAY},scale={W}:{H},format=gray',
                          '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    lo = []   # (t sự kiện, tên mẫu, x, y, w, h)
    i = 0
    while True:
        buf = p.stdout.read(W * H)
        if len(buf) < W * H:
            break
        t = i * BUOC_GIAY - lech; i += 1
        if t < 0:
            continue
        anh = np.frombuffer(buf, dtype=np.uint8).reshape(H, W)
        for ten, m in mau:
            kq = cv2.matchTemplate(anh, m, cv2.TM_CCOEFF_NORMED)
            mh, mw = m.shape
            while True:
                _, tot, _, (x, y) = cv2.minMaxLoc(kq)
                if tot < NGUONG:
                    break
                kq[max(0, y - mh // 2):y + mh // 2 + 1, max(0, x - mw // 2):x + mw // 2 + 1] = -1   # bỏ chỗ này, tìm chỗ khác
                if not any(z['t0'] <= t <= z['t1'] and trum(z, x, y, mw, mh) for z in sk.get('che', [])):
                    lo.append((round(t, 2), ten, x, y, mw, mh))
    p.wait()
    if not lo:
        print(f'✔ soát che: {i} khung, {len(mau)} mẫu, không thấy chữ riêng tư nào lộ')
        return
    # gom các lần thấy liền nhau ở cùng chỗ thành một đoạn
    doan = []
    for t, ten, x, y, w, h in sorted(lo, key=lambda r: (r[2] // 40, r[3] // 40, r[0])):
        d = doan[-1] if doan else None
        if d and abs(d['x'] - x) < 40 and abs(d['y'] - y) < 40 and t - d['t1'] <= BUOC_GIAY + 0.01:
            d['t1'] = t
        else:
            doan.append({'t0': t, 't1': t, 'x': x, 'y': y, 'w': w, 'h': h, 'mau': ten})
    for d in doan:
        print(f"✘ lộ \"{d['mau']}\" lúc {d['t0']:.1f}–{d['t1']:.1f}s (giờ sự kiện) ở x={d['x']} y={d['y']}")
    if not va:
        print('  Bỏ --chi-bao để máy tự thêm vùng che.')
        sys.exit(1)
    shutil.copy(q / 'su-kien.json', q / 'su-kien.truoc-soat.json')
    for d in doan:
        sk.setdefault('che', []).append({'t0': round(d['t0'] - BUOC_GIAY, 3), 't1': round(d['t1'] + BUOC_GIAY, 3), 'x': d['x'] - 10, 'y': d['y'] - 10,
                                         'w': d['w'] + 20, 'h': d['h'] + 20, 'tu_soat': True})
    (q / 'su-kien.json').write_text(json.dumps(sk, ensure_ascii=False), encoding='utf-8')
    print(f'✔ đã thêm {len(doan)} vùng che vào su-kien.json (bản cũ: su-kien.truoc-soat.json). Xem lại khung che ở bước xem-lai.')


if __name__ == '__main__':
    main()
