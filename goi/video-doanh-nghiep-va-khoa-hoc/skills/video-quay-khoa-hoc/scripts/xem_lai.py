"""Tự xem lại bài sau khi dựng (luật người dẫn 10/11/2026: xong tự xem lại một lần, lỗi thì sửa luôn).

  python xem_lai.py <thư mục bài>

Máy làm:
  1. Cắt khung từ thân bài (dung/than-dau.mp4) tại các mốc quan trọng: cuối mỗi bước, giữa mỗi khung khoanh,
     lúc mở và tắt mỗi vùng che. Ghép thành dung/xem-lai.jpg, mỗi ô ghi bước, mốc, phụ đề.
  2. Kiểm tự động:
     - khoanh vào vùng trống (trong khung khoanh gần như một màu) → ✘ (lỗi 34: khoanh khi AI chưa trả lời xong)
     - vùng che quá rộng (trên 8% khung) → ✘ (lỗi 37: chỉ che đúng chữ riêng tư)
     - ý nào trong checklist ke-hoach.json mà bước của nó không có trong bản quay → ✘ (quay thiếu nội dung)
  3. Ghi dung/xem-lai.md: checklist từng ý, kèm ảnh khung của các bước thuộc ý đó, để Claude xem bằng mắt
     (lời có khớp đúng điều thấy trên màn không, chữ riêng tư nào còn lộ, che có thừa không) rồi sửa ngay.
Có ✘ thì thoát mã 1.
"""
import json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import utf8  # noqa: E402

F_MOBAI = 105   # khớp dung_bai.py: màn tên bài 3,5 giây ở đầu thân bài


def main():
    utf8()
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    bai = Path(sys.argv[1]).resolve(); dung = bai / 'dung'
    than = dung / 'than-dau.mp4'
    if not than.exists():
        sys.exit('✘ chưa có dung/than-dau.mp4, chạy bước dựng trước')
    sk = json.loads((bai / 'quay' / 'su-kien.json').read_text(encoding='utf-8'))
    pd = json.loads((bai / 'phu-de.json').read_text(encoding='utf-8')) if (bai / 'phu-de.json').exists() else {}
    buoc = sk['buoc']; bat_dau = max(0.0, buoc[0]['t0'] - 0.3)

    def doi(t):   # giờ sự kiện → giờ trên thân bài (khớp dung_bai.doi)
        o = t - bat_dau
        for z in sk.get('tua', []):
            o -= max(0, min(t, z['t1']) - max(bat_dau, z['t0'])) * (1 - 1 / z['he_so'])
        return F_MOBAI / 30 + o

    ra = dung / 'xem-lai'; ra.mkdir(exist_ok=True)
    loi = []
    def hong(s): loi.append(s); print('✘ ' + s)

    def khung(t, ten):
        f = ra / f'{ten}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t):.2f}', '-i', str(than), '-frames:v', '1', '-q:v', '3', str(f)])
        return f if f.exists() else None

    o = []   # (ảnh, nhãn)
    for b in buoc:
        f = khung(doi(b['t1']) - 0.4, f"{b['id']}-cuoi")
        if f:
            o.append((f, f"{b['id']} cuối bước · {pd.get(b['id'], '')}", b['id']))
    # khoanh: soi vùng trong khung khoanh
    for i, h in enumerate(sk.get('khoanh', [])):
        t = doi((h['t0'] + h['t1']) / 2)
        f = khung(t, f'khoanh-{i:02d}')
        if not f:
            continue
        bid = next((b['id'] for b in buoc if b['t0'] <= h['t0'] < b['t1']), '?')
        o.append((f, f"{bid} khoanh \"{h.get('ghi', '')}\"", bid))
        im = np.asarray(Image.open(f).convert('L'), dtype=float)
        x0, y0 = max(0, h['x']), max(0, h['y']); x1, y1 = min(1920, h['x'] + h['w']), min(1080, h['y'] + h['h'])
        cx, cy = (x1 - x0) * 0.15, (y1 - y0) * 0.15   # bỏ viền khung khoanh và nhãn
        if y1 - y0 < 110:   # khung mỏng (một dòng chữ): không cắt theo chiều dọc, không thì lõi chỉ còn nền trắng, báo nhầm
            cy = 6
        vung = im[int(y0 + cy):int(y1 - cy), int(x0 + cx):int(x1 - cx)]
        if vung.size and vung.std() < 4:
            hong(f"bước {bid}: khung khoanh \"{h.get('ghi', '')}\" trùm lên vùng trống (lỗi 34: AI chưa trả lời xong, hoặc khoanh sai chỗ) — ảnh {f.name}")
    # che: lúc mở, lúc tắt; vùng quá rộng
    for i, z in enumerate(sk.get('che', [])):
        if z['w'] * z['h'] > 1920 * 1080 * 0.08:
            hong(f"vùng che {i} rộng {z['w'] * z['h'] * 100 // (1920 * 1080)}% khung: chỉ che đúng chữ riêng tư (lỗi 37)")
        for nhan, t in (('mở', z['t0'] + 0.3), ('tắt', z['t1'] + 0.15)):
            f = khung(doi(t), f'che-{i:02d}-{"mo" if nhan == "mở" else "tat"}')
            if f and i < 12:
                o.append((f, f'che {i} lúc {nhan} (soi chữ riêng tư còn lộ không)', ''))
    # checklist
    kh = bai / 'ke-hoach.json'
    md = [f'# Xem lại bài {bai.name}', '', 'Claude phải mở từng ảnh, đánh dấu từng dòng; sai thì sửa (lời, giọng, su-kien.json) rồi `chay_bai.py --tu dung`.', '']
    co = {b['id'] for b in buoc}
    if kh.exists():
        k = json.loads(kh.read_text(encoding='utf-8'))
        md += [f"Mục tiêu: {k.get('muc_tieu', '')}", '']
        for m in k.get('y', []):
            thieu = [x for x in m.get('buoc', []) if x not in co]
            if thieu:
                hong(f"ý \"{m.get('noi_dung')}\" thiếu bước {', '.join(thieu)} trong bản quay")
            anh = [p.name for p, _, bid in o if bid in m.get('buoc', [])]
            md.append(f"- [ ] [{m.get('loai')}] {m.get('noi_dung')} — bước {', '.join(m.get('buoc', []))} — ảnh: {', '.join(anh[:6])}")
    else:
        hong('không có ke-hoach.json để đối chiếu nội dung')
    md += ['', '## Soi bằng mắt', '- [ ] Lời nói về kết quả khớp đúng điều thấy trên màn (AI mỗi lần trả lời một khác)',
           '- [ ] Không còn chữ riêng tư lộ (tên dự án, tên chat, email, số điện thoại), và không che thừa phần người xem cần thấy',
           '- [ ] Khung khoanh đúng chỗ, nhãn đọc được, không che mất chữ đang nói', '- [ ] Kết quả của AI đứng trên màn đủ lâu để đọc']
    (dung / 'xem-lai.md').write_text('\n'.join(md) + '\n', encoding='utf-8')

    # lưới ảnh có nhãn
    cot, w = 4, 480; h = 270 + 34
    hang = (len(o) + cot - 1) // cot
    tam = Image.new('RGB', (cot * w, max(1, hang) * h), 'white'); ve = ImageDraw.Draw(tam)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 15)
    except Exception:
        font = ImageFont.load_default()
    for i, (f, nhan, _) in enumerate(o):
        x, y = (i % cot) * w, (i // cot) * h
        tam.paste(Image.open(f).convert('RGB').resize((w, 270)), (x, y + 34))
        ve.text((x + 6, y + 8), nhan[:62], fill='black', font=font)
    tam.save(dung / 'xem-lai.jpg', quality=85)
    print(f"  {len(o)} khung: {dung / 'xem-lai.jpg'}; checklist: {dung / 'xem-lai.md'} (Claude phải xem và đánh dấu)")
    print('✔ Tự xem lại: máy không thấy lỗi' if not loi else f'✘ Tự xem lại: {len(loi)} lỗi, sửa rồi dựng lại')
    sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
