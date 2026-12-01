"""Soát bản quay THÔ ngay sau khi quay, TRƯỚC khi dựng (người dẫn 11/11/2026: bài 3 phút làm hơn một tiếng vì lỗi chỉ lộ ra
sau khi dựng xong 4 phút, rồi mới quay lại).

  python xem_tho.py <thư mục bài>

Máy làm trong khoảng 30 giây:
  1. Cắt khung cuối mỗi bước và giữa mỗi khung khoanh từ quay/tho.mp4, vẽ sẵn khung khoanh (đỏ) và vùng che (xanh),
     ghép thành quay/xem-tho.jpg, mỗi ô ghi id bước + phụ đề (điều lời sẽ nói).
  2. Tự bắt: khung khoanh trùm vùng trống (AI chưa xong / khoanh sai chỗ), bước có lỗi tràn giờ lớn.
Claude PHẢI mở quay/xem-tho.jpg, đối chiếu phụ đề với màn hình từng ô (lời nói "xong rồi" thì màn phải thấy kết quả).
Sai ở đâu thì quay lại đúng đoạn đó (chay_bai.py --tu-doan <đoạn>), đúng hết mới dựng (chay_bai.py --tu dung).
Có ✘ thì thoát 1.
"""
import json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import utf8  # noqa: E402


def main():
    utf8()
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    bai = Path(sys.argv[1]).resolve(); q = bai / 'quay'; tho = q / 'tho.mp4'
    sk = json.loads((q / 'su-kien.json').read_text(encoding='utf-8'))
    pd = json.loads((bai / 'phu-de.json').read_text(encoding='utf-8')) if (bai / 'phu-de.json').exists() else {}
    kb = json.loads((bai / 'kich-ban.json').read_text(encoding='utf-8'))
    doan_cua_buoc = {}; ten = None
    for b in kb['buoc']:
        ten = b.get('doan') or ten or '1'; doan_cua_buoc[b['id']] = ten
    from dung_bai import tim_dong_bo
    lech = tim_dong_bo(tho) - sk['t_chop']
    ra = q / 'xem-tho'; ra.mkdir(exist_ok=True)
    loi = []
    def hong(s): loi.append(s); print('✘ ' + s)

    def khung(t, ten):
        f = ra / f'{ten}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t + lech):.2f}', '-i', str(tho), '-frames:v', '1', '-q:v', '3', str(f)])
        return f if f.exists() else None

    o = []   # (ảnh, nhãn, thời điểm sự kiện)
    for b in sk['buoc']:
        f = khung(b['t1'] - 0.4, f"{b['id']}-cuoi")
        if f:
            o.append((f, f"{b['id']} [{doan_cua_buoc.get(b['id'], '?')}] {pd.get(b['id'], '')}", b['t1'] - 0.4))
        if b.get('tran', 0) > 2.5:
            hong(f"bước {b['id']}: thao tác dài hơn giọng {b['tran']} giây (sẽ có khoảng lặng)")
    for i, h in enumerate(sk.get('khoanh', [])):
        t = (h['t0'] + h['t1']) / 2
        f = khung(t, f'khoanh-{i:02d}')
        if not f:
            continue
        bid = next((b['id'] for b in sk['buoc'] if b['t0'] <= h['t0'] < b['t1']), '?')
        o.append((f, f"{bid} khoanh \"{h.get('ghi', '')}\" · {pd.get(bid, '')}", t))
        im = np.asarray(Image.open(f).convert('L'), dtype=float)
        x0, y0 = max(0, h['x']), max(0, h['y']); x1, y1 = min(1920, h['x'] + h['w']), min(1080, h['y'] + h['h'])
        cx, cy = (x1 - x0) * 0.15, ((y1 - y0) * 0.15 if y1 - y0 >= 110 else 6)
        vung = im[int(y0 + cy):int(y1 - cy), int(x0 + cx):int(x1 - cx)]
        if vung.size and vung.std() < 4:
            hong(f"bước {bid}: khung khoanh \"{h.get('ghi', '')}\" trùm vùng trống (AI chưa xong hoặc khoanh sai chỗ) — {f.name}")
    # vẽ khoanh, che lên ảnh, ghép lưới
    cot, w = 4, 480; hh = 270 + 34
    tam = Image.new('RGB', (cot * w, max(1, (len(o) + cot - 1) // cot) * hh), 'white'); ve = ImageDraw.Draw(tam)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 14)
    except Exception:
        font = ImageFont.load_default()
    for i, (f, nhan, t) in enumerate(o):
        im = Image.open(f).convert('RGB'); d = ImageDraw.Draw(im)
        for h in sk.get('khoanh', []):
            if h['t0'] <= t <= h['t1']:
                d.rectangle([h['x'], h['y'], h['x'] + h['w'], h['y'] + h['h']], outline=(230, 40, 20), width=6)
        for z in sk.get('che', []):
            if z['t0'] <= t <= z['t1']:
                d.rectangle([z['x'], z['y'], z['x'] + z['w'], z['y'] + z['h']], outline=(30, 90, 230), width=6)
        x, y = (i % cot) * w, (i // cot) * hh
        tam.paste(im.resize((w, 270)), (x, y + 34))
        ve.text((x + 6, y + 4), nhan[:66], fill='black', font=font); ve.text((x + 6, y + 19), nhan[66:132], fill='black', font=font)
    tam.save(q / 'xem-tho.jpg', quality=85)
    print(f"  {len(o)} khung: {q / 'xem-tho.jpg'} (đỏ = khoanh, xanh = che). Claude phải xem: phụ đề từng ô có khớp màn hình không.")
    print('  Sai ở đoạn nào thì: chay_bai.py <bài> --tu-doan <đoạn> (tên đoạn ghi trong [ ]); đúng hết thì: chay_bai.py <bài> --tu dung')
    print('✔ Soát bản thô: máy không thấy lỗi' if not loi else f'✘ Soát bản thô: {len(loi)} lỗi')
    sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
