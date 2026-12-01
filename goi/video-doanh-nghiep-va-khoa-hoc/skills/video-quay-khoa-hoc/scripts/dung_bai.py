"""Dựng bài học 16:9 từ bản quay thô và sự kiện.

  python dung_bai.py <thư mục bài>

Cần trong <bài>: bai.json (khoa, so, ten, tongKet{y, baiTap}, nhac?), quay/tho.mp4, quay/su-kien.json,
giong/*.mp3, phu-de.json (chữ trên màn theo id bước; thiếu thì lấy loi.json).
Tùy chọn: quay-that/mo.<mp4|mov> và quay-that/ket.<mp4|mov> là đoạn người dẫn quay thật, đặt sau intro và trước outro.
Ra: <bài>/dung/than.mp4 → than-dau.mp4 (dấu bản quyền) → <bài>/thanh-pham.mp4 (-14 LUFS).
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import chung  # noqa: E402
from chung import SKILL, cau_hinh, do_dai, utf8, ma_hoa  # noqa: E402

F_MOBAI = 105


def tim_dong_bo(video, mau=(255, 0, 255), toi_da_giay=6):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(toi_da_giay), '-i', str(video), '-vf', 'crop=200:200:860:440,scale=1:1,format=rgb24',
                        '-f', 'rawvideo', '-'], capture_output=True)
    b = r.stdout
    for i in range(0, len(b) - 2, 3):
        if abs(b[i] - mau[0]) < 60 and abs(b[i + 1] - mau[1]) < 70 and abs(b[i + 2] - mau[2]) < 60:
            return (i // 3) / 30
    sys.exit('✘ Không thấy khung đồng bộ màu hồng trong bản quay')


def chay(lenh, **kw):
    r = subprocess.run(lenh, **kw)
    if r.returncode:
        sys.exit(f'✘ Lỗi: {" ".join(map(str, lenh[:4]))}')


def tim_quay_that(bai, ten):
    for duoi in ('mp4', 'mov', 'MP4', 'MOV', 'mkv'):
        f = bai / 'quay-that' / f'{ten}.{duoi}'
        if f.exists():
            return f
    return None


def chuan_hoa_quay_that(vao, ra, thanh_ten=None):
    """Đưa đoạn quay thật về 1920x1080 30fps, lọc ồn nhẹ; đoạn mở bài có thanh tên trượt vào."""
    loc = '[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p,setsar=1[v]'
    vao_ds = ['-i', str(vao)]
    if thanh_ten:
        vao_ds += ['-i', str(thanh_ten)]
        loc += ';[v][1:v]overlay=0:0:eof_action=pass[v]'
    loc += ';[0:a]afftdn=nr=10,aresample=48000[a]'
    chay(['ffmpeg', '-v', 'error', '-y', *vao_ds, '-filter_complex', loc, '-map', '[v]', '-map', '[a]',
          *ma_hoa('18'), '-c:a', 'aac', '-b:a', '192k', str(ra)])


def anh_dau_ban_quyen(ch, nhan_dien, dung):
    """Ảnh dấu bản quyền: nhanDien/dau-ban-quyen.png của khách; không có mà cấu hình có "dauChu" thì tự vẽ chữ trắng viền tối
    (nền trong suốt). Không có cả hai thì không đóng dấu."""
    if nhan_dien and (nhan_dien / 'dau-ban-quyen.png').exists():
        return nhan_dien / 'dau-ban-quyen.png'
    chu = (ch.get('dauChu') or '').strip()
    if not chu:
        return None
    from PIL import Image, ImageDraw, ImageFont
    phong = None
    for f in (SKILL / 'assets' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf', Path('C:/Windows/Fonts/arialbd.ttf'),
              Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf'), Path('/Library/Fonts/Arial Bold.ttf')):
        if f.exists():
            phong = ImageFont.truetype(str(f), 64); break
    phong = phong or ImageFont.load_default()
    nhap = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    x0, y0, x1, y1 = nhap.textbbox((0, 0), chu, font=phong, stroke_width=3)
    anh = Image.new('RGBA', (x1 - x0 + 20, y1 - y0 + 20), (0, 0, 0, 0))
    ImageDraw.Draw(anh).text((10 - x0, 10 - y0), chu, font=phong, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(20, 14, 10, 220))
    ra = dung / 'dau-ban-quyen.png'; anh.save(ra)
    return ra


def main():
    utf8()
    ch = cau_hinh()
    nhan_dien = Path(ch['nhanDien']) if ch.get('nhanDien') else None
    tai_nguyen = Path(ch['taiNguyen']) if ch.get('taiNguyen') else None
    bai = Path(sys.argv[1]).resolve()
    meta = json.loads((bai / 'bai.json').read_text(encoding='utf-8'))
    sk = json.loads((bai / 'quay' / 'su-kien.json').read_text(encoding='utf-8'))
    pd_file = bai / 'phu-de.json'
    phu_de = json.loads((pd_file if pd_file.exists() else bai / 'loi.json').read_text(encoding='utf-8'))
    khung = tim_dong_bo(bai / 'quay' / 'tho.mp4')
    lech = round(khung - sk['t_chop'], 3)
    buoc = [{'id': b['id'], 't0': b['t0'], 't1': b['t1'], 'giong': b['giong'].replace('\\', '/'), 'dai': b['dai_giong'],
             'phuDe': phu_de.get(b['id'], '')} for b in sk['buoc']]
    bat_dau = max(0.0, buoc[0]['t0'] - 0.3); ket_thuc = buoc[-1]['t1'] + 0.2

    dung = bai / 'dung'; dung.mkdir(exist_ok=True)
    du_an = dung / '_remotion'
    if du_an.exists():
        shutil.rmtree(du_an, ignore_errors=True)
    (du_an / 'public' / 'giong').mkdir(parents=True)
    shutil.copytree(SKILL / 'assets' / 'engine' / 'src', du_an / 'src')
    for f in ('package.json', 'remotion.config.ts', 'tsconfig.json'):
        shutil.copy(SKILL / 'assets' / 'engine' / f, du_an)
    if not Path(ch['engineNodeModules']).exists():
        sys.exit(f"✘ Chưa có bộ dựng Remotion ở {ch['engineNodeModules']}: chạy python scripts/kiem_may.py --cai-remotion")
    subprocess.run(['node', '-e', f"require('fs').symlinkSync({json.dumps(ch['engineNodeModules'])},{json.dumps(str(du_an / 'node_modules'))},'junction')"], check=True)
    pub = du_an / 'public'
    shutil.copy(bai / 'quay' / 'tho.mp4', pub / 'tho.mp4')
    for b in buoc:
        shutil.copy(bai / b['giong'], pub / b['giong'])
    p = {'khoa': meta['khoa'], 'so': meta['so'], 'ten': meta['ten'], 'lech': lech, 'batDau': bat_dau, 'ketThuc': ket_thuc,
         'buoc': buoc, 'duong': sk['duong'], 'bam': sk['bam'], 'khoanh': sk['khoanh'], 'phong': sk['phong'],
         'che': sk.get('che', []), 'tua': sk.get('tua', []), 'anChuot': sk.get('an_chuot', []), 'tongKet': meta['tongKet']}
    nhac = meta.get('nhac', ch.get('nhacMacDinh'))
    _nhac_p = (tai_nguyen / 'nhac' / f'{nhac}.mp3') if (nhac and tai_nguyen and (tai_nguyen / 'nhac' / f'{nhac}.mp3').exists()) else (chung.tim_nhac_mac_dinh(str(nhac)) if nhac else None)
    if _nhac_p and _nhac_p.exists():
        shutil.copy(_nhac_p, pub / 'nhac.mp3'); p['nhac'] = 'nhac.mp3'
    elif nhac:
        print(f'⚠ Không thấy nhạc "{nhac}": dựng không nhạc nền')
    if meta.get('tiengBam', True) and tai_nguyen and (tai_nguyen / 'am-ui' / 'bam.mp3').exists():
        shutil.copy(tai_nguyen / 'am-ui' / 'bam.mp3', pub / 'bam.mp3'); p['tiengBam'] = 'bam.mp3'
    # 21/11/2026: bai.json "khongThuongHieu": true (video làm cho khách) → bỏ intro, outro, dấu bản quyền, logo màn tên bài
    kth = bool(meta.get('khongThuongHieu')); p['khongThuongHieu'] = kth; p['thuongHieu'] = ch.get('thuongHieu', '')
    (dung / 'props.json').write_text(json.dumps(p, ensure_ascii=False), encoding='utf-8')
    print(f'đồng bộ: khung {khung:.3f}s, lệch {lech}s; màn hình {ket_thuc - bat_dau:.1f}s; {len(p["che"])} vùng che')

    than = dung / 'than.mp4'
    _rem_bin = Path(ch['engineNodeModules']) / '.bin' / ('remotion.cmd' if os.name == 'nt' else 'remotion')
    _cmd_rem = [str(_rem_bin)] if _rem_bin.exists() else [shutil.which('npx.cmd' if os.name == 'nt' else 'npx') or 'npx', 'remotion']
    try:
        chay([*_cmd_rem, 'render', 'src/index.ts', 'ThanBai', str(than), f'--props={dung / "props.json"}', '--codec=h264',
              '--crf=18', '--log=error', f"--concurrency={os.environ.get('KHOA_HOC_LUONG', '2')}"], cwd=str(du_an))
    finally:
        shutil.rmtree(du_an, ignore_errors=True)

    # dấu bản quyền: tránh vùng bấm, khoanh (đổi sang giờ của thân bài)
    def doi(t):  # giờ sự kiện → giờ trên thân bài (đã trừ phần tua nhanh), khớp raTuSuKien trong BaiHoc.tsx
        o = t - bat_dau
        for z in sk.get('tua', []):
            o -= max(0, min(t, z['t1']) - max(bat_dau, z['t0'])) * (1 - 1 / z['he_so'])
        return F_MOBAI / 30 + o
    tranh = [{'t': doi(b['t']), 'x': b['x'], 'y': b['y']} for b in sk['bam']]
    tranh += [{'t0': doi(h['t0']), 't1': doi(h['t1']), 'x0': h['x'], 'y0': h['y'], 'x1': h['x'] + h['w'], 'y1': h['y'] + h['h']}
              for h in sk['khoanh']]
    # 21/11/2026: bài hiện thanh địa chỉ (tien_ich) thì dấu chạy né dải trên cùng, không đè lên link đang dạy
    if json.loads((bai / 'kich-ban.json').read_text(encoding='utf-8')).get('tien_ich'):
        tranh.append({'t0': 0, 't1': 1e6, 'x0': 0, 'y0': 0, 'x1': 1920, 'y1': 140})
    (dung / 'tranh.json').write_text(json.dumps(tranh), encoding='utf-8')
    than_dau = dung / 'than-dau.mp4'
    anh_dau = anh_dau_ban_quyen(ch, nhan_dien, dung)
    if kth or not anh_dau:
        shutil.copy(than, than_dau)
    else:
        d = ch['dau']
        chay([sys.executable, '-I', str(Path(__file__).parent / 'dong_dau.py'), str(than), str(than_dau),
              '--dau', str(anh_dau), '--bam', str(dung / 'tranh.json'), '--bo-dau', str(F_MOBAI / 30),
              '--rong', str(d['rong']), '--mo', str(d['mo']), '--cheo', str(d['cheo'])])

    # ghép: intro, (mở bài quay thật), thân, (kết bài quay thật), outro
    def tep_td(ten):   # tệp thương hiệu tùy chọn của khách trong nhanDien/
        f = nhan_dien / ten if nhan_dien else None
        return f if (f and f.exists() and not kth) else None
    phan = [tep_td('intro.mp4')] if tep_td('intro.mp4') else []
    mo = tim_quay_that(bai, 'mo'); ket = tim_quay_that(bai, 'ket')
    if mo:
        chuan_hoa_quay_that(mo, dung / 'mo.mp4', tep_td('thanh-ten.mov')); phan.append(dung / 'mo.mp4')
    phan.append(than_dau)
    if ket:
        chuan_hoa_quay_that(ket, dung / 'ket.mp4'); phan.append(dung / 'ket.mp4')
    if tep_td('outro.mp4'):
        phan.append(tep_td('outro.mp4'))
    vao, loc, noi = [], '', ''
    for i, f in enumerate(phan):
        vao += ['-i', str(f)]
        loc += f'[{i}:v]fps=30,format=yuv420p,setsar=1[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];'
        noi += f'[v{i}][a{i}]'
    loc += f'{noi}concat=n={len(phan)}:v=1:a=1[v][a];[a]loudnorm=I=-14:TP=-1.5:LRA=11[an]'
    ra = bai / 'thanh-pham.mp4'
    chay(['ffmpeg', '-v', 'error', '-y', *vao, '-filter_complex', loc, '-map', '[v]', '-map', '[an]', *ma_hoa('19'),
          '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', str(ra)])
    print(f'✔ {ra} ({do_dai(ra):.1f}s){" có mở bài quay thật" if mo else ""}{" có kết bài quay thật" if ket else ""}')


if __name__ == '__main__':
    main()
