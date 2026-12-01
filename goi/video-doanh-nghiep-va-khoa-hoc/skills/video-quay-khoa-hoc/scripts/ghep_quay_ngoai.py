"""Ghép bài từ bản quay web có sẵn + video quay ngoài (máy ảo, máy người dẫn) + ảnh tĩnh, đọc lời bằng scripts/giong.py (cùng giọng với bài).
(21/11/2026, khóa cài đặt: người dẫn quay phần chạy file cài trên máy ảo, Claude ghép vào giữa bài.)

  python ghep_quay_ngoai.py <bài> <ke-hoach-ghep.json>

ke-hoach-ghep.json:
{
  "ban_ghi": "quay-cu-2",                       # thư mục bản quay web (tho.mp4 + su-kien.json) trong bài
  "giong": "<tùy chọn: tên giọng Microsoft, vd vi-VN-NamMinhNeural>",
  "doan": [
    {"id": "a1", "loai": "ghi", "buoc": "a1", "tu": 0, "den": null, "loi": "...", "phu_de": "..."},
    {"id": "v1", "loai": "ngoai", "file": "C:/.../clip.mp4", "tu": 3.0, "den": 20.0,
       "tua": [[5, 15, 4]],                            # giây trong clip gốc, hệ số tua
       "khoanh": [[t0, t1, x, y, w, h, "nhãn"]],       # giây trong clip gốc; toạ độ khung 1920x1080
       "phong": [[t0, t1, x, y, w, h, he_so]], "dung_hinh": [[giây, số giây]], "loi": "...", "phu_de": "..."},
       # "dung_hinh": giữ đứng khung tại giây đó (hộp thoại chỉ hiện 1–2 giây mà lời dài hơn); khúc "ghi" tính giây từ đầu bước,
       # khúc "ghi" có thêm "bo_che": true (bỏ vùng che của bản quay) và "che_them": [[t0, t1, x, y, w, h]] (giây từ đầu bước)
    {"id": "s1", "loai": "anh", "file": "minh-hoa/x.png", "khoanh": [[t0, t1, x, y, w, h, "nhãn"]], "loi": "...", "phu_de": "..."}
  ]
}
"ghi": lấy đúng khúc bước đó trong bản quay web (kèm chuột ảo, khoanh, phóng, che, bấm), "tu"/"den" tính từ đầu bước.
Lời dài hơn hình thì giữ khung cuối (đứng hình) cho đủ; hình dài hơn lời quá 1 giây và không còn thao tác thì cắt bớt đuôi.
Ra: <bài>/quay/tho.mp4 + su-kien.json mới (bản cũ dời sang quay-truoc-ghep-<giờ>), giong/<id>.mp3, loi.json, phu-de.json.
Sau đó: python chay_bai.py <bài> --tu dung
"""
import json, shutil, subprocess, sys, time
from pathlib import Path
from chung import chon_ma_hoa  # luật 30/11/2026: mã hóa bằng card NVIDIA nếu có

GIONG = str(Path(__file__).resolve().parent / 'giong.py')
MA = [*chon_ma_hoa(16), '-pix_fmt', 'yuv420p', '-r', '30', '-an']


def dai(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True)
    return float(r.stdout.strip())


def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def dung_hinh(p, ds, goc0):
    """Chèn đứng hình giữa khúc. ds: [[giây nguồn, số giây]]; goc0: giây nguồn ở đầu khúc. Trả về hàm dời giờ."""
    ds = sorted([d for d in ds if d[1] > 0])
    if not ds:
        return lambda t: t
    tam = p.with_suffix(''); tam.mkdir(exist_ok=True); phan = []; tr = 0.0
    for i, (t, g) in enumerate(ds + [[None, 0]]):
        q = tam / f'{i}.mp4'; a = ['-ss', f'{tr:.3f}']
        if t is not None:
            a += ['-t', f'{t - goc0 - tr:.3f}']
        vf = 'fps=30' + (f',tpad=stop_mode=clone:stop_duration={g:.3f}' if t is not None else '')
        ff(*a, '-i', str(p), '-vf', vf, *MA, str(q)); phan.append(q)
        if t is not None:
            tr = t - goc0
    (tam / 'ds.txt').write_text(''.join(f"file '{x.as_posix()}'\n" for x in phan), encoding='utf-8')
    ff('-f', 'concat', '-safe', '0', '-i', str(tam / 'ds.txt'), '-c', 'copy', str(p.with_name(p.stem + 'd.mp4')))
    p.with_name(p.stem + 'd.mp4').replace(p); shutil.rmtree(tam, ignore_errors=True)
    return lambda t: t + sum(g for x, g in ds if x < t)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    bai = Path(sys.argv[1]).resolve(); kh = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
    goc = bai / kh['ban_ghi']; sk = json.loads((goc / 'su-kien.json').read_text(encoding='utf-8'))
    from importlib import import_module
    sys.path.insert(0, str(Path(__file__).parent))
    tim_dong_bo = import_module('dung_bai').tim_dong_bo
    lech = round(tim_dong_bo(goc / 'tho.mp4') - sk['t_chop'], 3)
    buoc_goc = {b['id']: b for b in sk['buoc']}
    tam = bai / 'quay-ghep-tam'; shutil.rmtree(tam, ignore_errors=True); tam.mkdir()
    (bai / 'giong').mkdir(exist_ok=True)

    # 1. giọng từng đoạn
    for d in kh['doan']:
        ra = bai / 'giong' / f"{d['id']}.mp3"
        lenh = [sys.executable, GIONG, '--chu', d['loi'], '--ra', str(ra)]
        if kh.get('giong'):
            lenh += ['--edge-giong', kh['giong']]
        subprocess.run(lenh, check=True)
        d['_v'] = dai(ra)
        print(f"giọng {d['id']}: {d['_v']:.1f}s", flush=True)

    # 2. dựng từng khúc hình + sự kiện
    dau = buoc_goc[kh['doan'][0]['buoc']]['t0'] if kh['doan'][0]['loai'] == 'ghi' else sk['buoc'][0]['t0']
    ff('-i', str(goc / 'tho.mp4'), '-t', f'{dau + lech:.3f}', '-vf', 'scale=1920:1080,fps=30', *MA, str(tam / '000.mp4'))
    C = dai(tam / '000.mp4') - lech   # giờ sự kiện ở đầu khúc tiếp theo
    moi = {'t_chop': sk['t_chop'], 'tiLe': sk.get('tiLe', 1.5), 'che_do': sk.get('che_do'), 'mau_dong_bo': sk.get('mau_dong_bo'),
           'buoc': [], 'duong': [], 'bam': [], 'khoanh': [], 'phong': [], 'che': [], 'tua': [], 'an_chuot': [], 'doan': []}
    # chuột ảo đứng yên ở chỗ cũ trong phần đầu
    moi['duong'] += [p for p in sk['duong'] if p[0] <= dau]
    for i, d in enumerate(kh['doan'], 1):
        p = tam / f'{i:03d}.mp4'; V = d['_v']
        if d['loai'] == 'ghi':
            b = buoc_goc[d['buoc']]; s0 = b['t0'] + d.get('tu', 0); s1 = b['t0'] + d['den'] if d.get('den') is not None else b['t1']
            # thao tác cuối cùng trong khúc (để cắt đuôi thừa an toàn)
            cuoi = s0
            for k in ('khoanh', 'phong'):
                for h in sk[k]:
                    if s0 <= h['t0'] < s1:
                        cuoi = max(cuoi, min(h['t1'], s1))
            cuoi = max([cuoi] + [x['t'] + 1.0 for x in sk['bam'] if s0 <= x['t'] < s1])
            s1 = min(s1, max(s0 + V + 0.8, cuoi + 0.3))
            L = s1 - s0
            ff('-ss', f'{s0 + lech:.3f}', '-i', str(goc / 'tho.mp4'), '-t', f'{L:.3f}', '-vf', 'scale=1920:1080,fps=30', *MA, str(p))
            dg = d.get('dung_hinh', []); dg = [[b['t0'] + x, g] for x, g in dg]
            doi = dung_hinh(p, dg, s0); L = dai(p)
            dich = C - s0; F = lambda t: round(doi(t) + dich, 3)
            moi['duong'] += [[F(q[0]), q[1], q[2]] for q in sk['duong'] if s0 <= q[0] < s1]
            moi['bam'] += [dict(x, t=F(x['t'])) for x in sk['bam'] if s0 <= x['t'] < s1]
            for k in ('khoanh', 'phong', 'che'):
                if k == 'che' and d.get('bo_che'):
                    continue
                for h in sk.get(k, []):
                    if h['t1'] > s0 and h['t0'] < s1:
                        t1 = F(min(h['t1'], s1)) if h['t1'] < s1 else round(C + L, 3)
                        moi[k].append(dict(h, t0=F(max(h['t0'], s0)), t1=t1, _cuoi=h['t1'] >= s1))
            for t0, t1, x, y, w, h in d.get('che_them', []):
                moi['che'].append({'t0': F(b['t0'] + t0), 't1': F(b['t0'] + t1), 'x': x, 'y': y, 'w': w, 'h': h})
            ra_dai = L
        else:
            if d['loai'] == 'ngoai':
                s0, s1 = d.get('tu', 0), d['den']
                ff('-ss', f'{s0:.3f}', '-i', d['file'], '-t', f'{s1 - s0:.3f}', '-vf', 'scale=1920:1080:flags=lanczos,fps=30', *MA, str(p))
            else:   # ảnh tĩnh: dài đúng bằng lời + 0,8 giây
                s0, s1 = 0.0, V + 0.8
                anh = d['file'] if Path(d['file']).is_absolute() else str(bai / d['file'])
                ff('-loop', '1', '-i', anh, '-t', f'{s1:.3f}', '-vf', 'scale=1920:1080,fps=30', *MA, str(p))
            doi = dung_hinh(p, d.get('dung_hinh', []), s0) if d['loai'] == 'ngoai' else (lambda t: t)
            L = dai(p); dich = C - s0
            tk = 0.0
            for a, b2, k in d.get('tua', []):
                moi['tua'].append({'t0': round(doi(a) + dich, 3), 't1': round(doi(b2) + dich, 3), 'he_so': k}); tk += (b2 - a) * (1 - 1 / k)
            for t0, t1, x, y, w, h, ghi in d.get('khoanh', []):
                moi['khoanh'].append({'t0': round(doi(t0) + dich, 3), 't1': round(doi(t1) + dich, 3) if t1 not in [x for x, _ in d.get('dung_hinh', [])] else round(doi(t1 + 0.001) + dich, 3), 'x': x, 'y': y, 'w': w, 'h': h, 'ghi': ghi})
            for t0, t1, x, y, w, h, hs in d.get('phong', []):
                moi['phong'].append({'t0': round(doi(t0) + dich, 3), 't1': round(doi(t1 + 0.001) + dich, 3), 'x': x, 'y': y, 'w': w, 'h': h, 'he_so': hs})
            moi['an_chuot'].append({'t0': round(C - 0.05, 3), 't1': round(C + L + 30, 3)})
            ra_dai = L - tk
        # lời dài hơn hình: đứng hình khung cuối
        thieu = V + 0.5 - ra_dai
        if thieu > 0:
            q = tam / f'{i:03d}b.mp4'
            ff('-i', str(p), '-vf', f'tpad=stop_mode=clone:stop_duration={thieu:.3f}', *MA, str(q)); q.replace(p)
            for h in moi['che']:
                if h.pop('_cuoi', False):
                    h['t1'] = round(C + L + thieu, 3)
            L += thieu
        moi['buoc'].append({'id': d['id'], 't0': round(C, 3), 't1': round(C + L, 3), 'giong': f"giong/{d['id']}.mp3", 'dai_giong': round(V, 3), 'tran': 0.35})
        if moi['an_chuot'] and moi['an_chuot'][-1]['t1'] > C + L and d['loai'] != 'ghi':
            moi['an_chuot'][-1]['t1'] = round(C + L + 0.05, 3)
        for h in moi['che']:   # cờ 'cuối khúc' chỉ dùng trong khúc này (lỗi 21/11: vùng che khúc trước bị kéo dài sang khúc sau)
            h.pop('_cuoi', None)
        print(f"khúc {d['id']} ({d['loai']}): hình {L:.1f}s, lời {V:.1f}s", flush=True)
        C += L
    # 3. nối
    ds = sorted(tam.glob('[0-9][0-9][0-9].mp4'))
    (tam / 'ds.txt').write_text(''.join(f"file '{x.as_posix()}'\n" for x in ds), encoding='utf-8')
    quay = bai / 'quay'
    if quay.exists():
        quay.rename(bai / f"quay-truoc-ghep-{time.strftime('%H%M%S')}")
    quay.mkdir()
    ff('-f', 'concat', '-safe', '0', '-i', str(tam / 'ds.txt'), '-c', 'copy', str(quay / 'tho.mp4'))
    for h in moi['che']:
        h.pop('_cuoi', None)
    moi['doan'] = [{'ten': '1', 'id': moi['buoc'][0]['id'], 't0': moi['buoc'][0]['t0'], 'url': ''}]
    (quay / 'su-kien.json').write_text(json.dumps(moi, ensure_ascii=False), encoding='utf-8')
    (bai / 'loi.json').write_text(json.dumps({d['id']: d['loi'] for d in kh['doan']}, ensure_ascii=False, indent=1), encoding='utf-8')
    (bai / 'phu-de.json').write_text(json.dumps({d['id']: d['phu_de'] for d in kh['doan']}, ensure_ascii=False, indent=1), encoding='utf-8')
    shutil.rmtree(tam, ignore_errors=True)
    print(f'✔ bản ghép {dai(quay / "tho.mp4"):.1f}s, {len(moi["buoc"])} bước. Tiếp: chay_bai.py <bài> --tu dung')


if __name__ == '__main__':
    main()
