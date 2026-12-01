"""Ghép đoạn quay lại vào bản quay cũ (người dẫn 10/11/2026: lỗi ở đoạn nào chỉ quay lại đoạn đó rồi ghép).

  python ghep_doan.py <thư mục bài>

Vào: quay/tho.mp4 + quay/su-kien.json (bản cũ, có thể chỉ quay được một phần vì lỗi giữa chừng),
     quay/lai/tho.mp4 + quay/lai/su-kien.json (các đoạn vừa quay lại bằng quay_thao_tac.py --tu-doan).
Ra:  quay/tho.mp4 + quay/su-kien.json mới = phần cũ trước đoạn + phần mới + phần cũ sau đoạn (nếu còn).
     Bản cũ cất vào quay/cu-<giờ>/ để quay lại được khi cần.
Giờ sự kiện của phần mới và phần sau được dời cho khớp; khung khoanh, che, tua nằm vắt qua chỗ cắt được cắt gọn.
"""
import json, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import do_dai, utf8, ma_hoa  # noqa: E402
from dung_bai import tim_dong_bo  # noqa: E402

DIEM = ('bam',)                                   # sự kiện một thời điểm: {'t': ...}
KHOANG = ('khoanh', 'phong', 'che', 'tua')        # sự kiện có t0, t1


def cat(sk, tu, den, doi):
    """Lấy sự kiện trong cửa sổ [tu, den), dời giờ bằng hàm doi."""
    ra = {'buoc': [], 'duong': [], 'doan': []}
    for b in sk['buoc']:
        if b['t0'] >= tu - 0.01 and b['t1'] <= den + 0.01:
            ra['buoc'].append(dict(b, t0=doi(b['t0']), t1=doi(b['t1'])))
    ra['duong'] = [[doi(t), x, y] for t, x, y in sk.get('duong', []) if tu <= t < den]
    for k in DIEM:
        ra[k] = [dict(e, t=doi(e['t'])) for e in sk.get(k, []) if tu <= e['t'] < den]
    for k in KHOANG:
        ra[k] = []
        for e in sk.get(k, []):
            a, b = max(e['t0'], tu), min(e['t1'], den)
            if b > a + 0.05:
                ra[k].append(dict(e, t0=doi(a), t1=doi(b)))
    ra['doan'] = [dict(d, t0=doi(d['t0'])) for d in sk.get('doan', []) if tu <= d['t0'] < den]
    return ra


def main():
    utf8()
    bai = Path(sys.argv[1]).resolve(); q = bai / 'quay'
    cu = json.loads((q / 'su-kien.json').read_text(encoding='utf-8'))
    moi = json.loads((q / 'lai' / 'su-kien.json').read_text(encoding='utf-8'))
    if moi.get('loi_tai'):
        sys.exit(f"✘ Lần quay lại cũng dừng ở bước {moi['loi_tai']['buoc']}: {moi['loi_tai']['loi']}")
    lech_cu = tim_dong_bo(q / 'tho.mp4') - cu['t_chop']
    lech_moi = tim_dong_bo(q / 'lai' / 'tho.mp4') - moi['t_chop']
    id_moi = [b['id'] for b in moi['buoc']]
    s0, s1 = moi['buoc'][0]['t0'], moi['buoc'][-1]['t1'] + 0.2
    trung = [b for b in cu['buoc'] if b['id'] in id_moi]
    if trung:   # thay một đoạn ở giữa (hoặc từ đoạn đó tới hết)
        x0 = trung[0]['t0']; x1 = trung[-1]['t1'] + 0.2
    else:       # bản cũ dừng trước đoạn này: nối tiếp vào cuối phần đã quay
        x0 = cu['buoc'][-1]['t1'] + 0.2 if cu['buoc'] else 0.0; x1 = None
    sau = [b for b in cu['buoc'] if x1 is not None and b['t0'] >= x1 - 0.25 and b['id'] not in id_moi]
    if sau:   # 14/11: bước ngay sau đoạn bắt đầu sớm hơn x1 (x1 cộng 0,2 giây) thì cat() loại mất; lấy mốc là đầu bước sau
        x1 = min(x1, sau[0]['t0'])
    tu_dau = not [b for b in cu['buoc'] if b['t1'] <= x0 + 0.01]   # quay lại từ đoạn đầu: lấy luôn khung chớp đồng bộ của bản mới
    if tu_dau:
        A = cat(cu, 0, 0, lambda t: t)
        B = cat(moi, -1e9, s1, lambda t: t)
        C = cat(cu, x1, 1e9, lambda t: round(s1 + (t - x1), 3)) if sau else None
        gop = {'t_chop': moi['t_chop'], 'tiLe': moi.get('tiLe'), 'mau_dong_bo': moi.get('mau_dong_bo')}
    else:
        A = cat(cu, -1e9, x0, lambda t: t)
        B = cat(moi, s0, s1, lambda t: round(x0 + (t - s0), 3))
        lech_sau = (s1 - s0) - ((x1 or x0) - x0)
        C = cat(cu, x1, 1e9, lambda t: round(t + lech_sau, 3)) if sau else None
        gop = {'t_chop': cu['t_chop'], 'tiLe': cu.get('tiLe'), 'mau_dong_bo': cu.get('mau_dong_bo')}
    for k in ('buoc', 'duong', 'doan') + DIEM + KHOANG:
        gop[k] = A[k] + B[k] + (C[k] if C else [])
    # video: [0, x0) của bản cũ + [s0, s1) của bản mới + [x1, hết) của bản cũ
    tam = q / 'tho-ghep.mp4'
    vao = ['-i', str(q / 'tho.mp4'), '-i', str(q / 'lai' / 'tho.mp4')]
    if tu_dau:
        loc = f"[1:v]trim=0:{lech_moi + s1:.3f},setpts=PTS-STARTPTS,fps=30[b];"
        loc += (f"[0:v]trim=start={lech_cu + x1:.3f},setpts=PTS-STARTPTS,fps=30[c];[b][c]concat=n=2:v=1:a=0[v]" if C else "[b]null[v]")
    else:
        loc = (f"[0:v]trim=0:{lech_cu + x0:.3f},setpts=PTS-STARTPTS,fps=30[a];"
               f"[1:v]trim={lech_moi + s0:.3f}:{lech_moi + s1:.3f},setpts=PTS-STARTPTS,fps=30[b];")
        if C:
            loc += f"[0:v]trim=start={lech_cu + x1:.3f},setpts=PTS-STARTPTS,fps=30[c];[a][b][c]concat=n=3:v=1:a=0[v]"
        else:
            loc += "[a][b]concat=n=2:v=1:a=0[v]"
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *vao, '-filter_complex', loc, '-map', '[v]', *ma_hoa('18'), str(tam)])
    if r.returncode or not tam.exists():
        sys.exit('✘ ghép video không được')
    cat_ = q / f"cu-{time.strftime('%H%M%S')}"; cat_.mkdir()
    for f in ('tho.mp4', 'su-kien.json', 'nhat-ky.txt'):
        if (q / f).exists():
            shutil.move(str(q / f), str(cat_ / f))
    shutil.move(str(tam), str(q / 'tho.mp4'))
    (q / 'su-kien.json').write_text(json.dumps(gop, ensure_ascii=False), encoding='utf-8')
    shutil.move(str(q / 'lai'), str(cat_ / 'lai'))
    print(f"✔ ghép: giữ {len(A['buoc'])} bước cũ, thay {len(B['buoc'])} bước mới, {len(C['buoc']) if C else 0} bước cũ phía sau; "
          f"bản cũ cất ở {cat_.name}; video {do_dai(q / 'tho.mp4'):.1f}s")


if __name__ == '__main__':
    main()
