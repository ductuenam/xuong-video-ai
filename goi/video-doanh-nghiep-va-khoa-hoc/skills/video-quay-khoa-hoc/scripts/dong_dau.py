"""Đóng dấu bản quyền chạy quanh khung cho video khóa học 16:9.

Dấu (ảnh PNG trong suốt chữ thương hiệu của khách) đổi chỗ mỗi 8–15 giây, trôi chậm trong lúc đứng,
mờ dần khi chuyển chỗ, tránh vùng đang bấm chuột. Thêm vài lần dấu lớn chéo rất mờ.

Dùng:
  python dong_dau.py vao.mp4 ra.mp4 --dau dau-ban-quyen.png [--bam thao-tac.json] [--seed 7]

--bam: JSON danh sách {"t": giây, "x": px, "y": px} (mốc cú bấm, tọa độ theo khung video)
       hoặc {"t0":..,"t1":..,"x0":..,"y0":..,"x1":..,"y1":..} (vùng phóng to). Dấu không đè lên các điểm này.
In ra lich-dau.json cạnh file ra để bước nghiệm thu kiểm.
"""
import argparse, json, math, os, random, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chung import ma_hoa  # noqa: E402

def thoi_luong(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height',
                        '-select_streams', 'v:0', '-of', 'json', p], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    return float(j['format']['duration']), j['streams'][0]['width'], j['streams'][0]['height']

def doc_bam(p):
    if not p:
        return []
    ds = json.load(open(p, encoding='utf-8'))
    out = []
    for d in ds:
        if 't' in d:
            out.append((d['t'] - 1.0, d['t'] + 1.5, d['x'] - 40, d['y'] - 40, d['x'] + 40, d['y'] + 40))
        else:
            out.append((d['t0'], d['t1'], d['x0'], d['y0'], d['x1'], d['y1']))
    return out

def giao(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])

def lap_lich(dai, W, H, mw, mh, bam, rng, le=40, bat_dau=0.0):
    """Trả về danh sách đoạn: t0, t1, x0, y0, x1, y1 (góc trên trái dấu)."""
    doan, t, truoc = [], bat_dau, None
    while t < dai - 0.01:
        d = rng.uniform(8, 15)
        t1 = min(dai, t + d)
        if dai - t1 < 4:  # đoạn cuối quá ngắn thì gộp
            t1 = dai
        bam_doan = [b for b in bam if b[1] >= t and b[0] <= t1]
        tot = None
        for _ in range(400):
            x0 = rng.uniform(le, W - mw - le); y0 = rng.uniform(le, H - mh - le)
            goc = rng.uniform(0, 2 * math.pi); tr = rng.uniform(60, 140)
            x1 = min(max(le, x0 + math.cos(goc) * tr), W - mw - le)
            y1 = min(max(le, y0 + math.sin(goc) * tr), H - mh - le)
            hop = (min(x0, x1) - 30, min(y0, y1) - 30, max(x0, x1) + mw + 30, max(y0, y1) + mh + 30)
            if any(giao(hop, (b[2], b[3], b[4], b[5])) for b in bam_doan):
                continue
            if truoc and math.hypot(x0 - truoc[0], y0 - truoc[1]) < min(W, H) * 0.45:
                continue
            tot = (x0, y0, x1, y1); break
        if tot is None:  # không tìm được chỗ trống thì chọn góc xa vùng bấm nhất
            goc4 = [(le, le), (W - mw - le, le), (le, H - mh - le), (W - mw - le, H - mh - le)]
            def xa(p):
                return min([math.hypot(p[0] - (b[2] + b[4]) / 2, p[1] - (b[3] + b[5]) / 2) for b in bam_doan] or [1e9])
            p = max(goc4, key=xa); tot = (p[0], p[1], p[0], p[1])
        doan.append((round(t, 3), round(t1, 3)) + tuple(round(v, 1) for v in tot))
        truoc = (tot[2], tot[3]); t = t1
    return doan

def bieu_thuc(doan, i_bd, i_kt):
    phan = []
    for d in doan:
        t0, t1 = d[0], d[1]
        a, b = d[i_bd], d[i_kt]
        phan.append(f"between(t,{t0},{t1})*({a}+({b - a:.1f})*(t-{t0})/{max(0.001, t1 - t0):.3f})")
    return '+'.join(phan)

def lenh_mo(doan, op, mo=0.45, fps=30):
    """Lệnh sendcmd đổi độ mờ: mờ dần ra trước khi chuyển chỗ, rõ dần sau khi tới chỗ mới."""
    dong = []
    buoc = 1.0 / fps
    for d in doan:
        t0, t1 = d[0], d[1]
        k = 0.0
        while k <= mo + 1e-6:
            v = op * min(1.0, k / mo)
            dong.append((t0 + k, v))
            dong.append((max(t0, t1 - k), v))
            k += buoc
    dong.sort()
    return '\n'.join(f"{t:.3f} colorchannelmixer@m aa {v:.3f};" for t, v in dong)

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument('vao'); ap.add_argument('ra')
    ap.add_argument('--dau', required=True)
    ap.add_argument('--bam')
    ap.add_argument('--rong', type=int, default=380, help='bề ngang dấu chạy, px trên khung 1920')
    ap.add_argument('--mo', type=float, default=0.4, help='độ đậm dấu chạy 0..1')
    ap.add_argument('--cheo', type=float, default=90, help='giây giữa hai lần dấu lớn chéo, 0 để tắt')
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--bo-dau', type=float, default=0, help='giây đầu không đóng dấu (màn mở bài)')
    ap.add_argument('--crf', type=int, default=20)
    a = ap.parse_args()

    dai, W, H = thoi_luong(a.vao)
    k = W / 1920
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', a.dau], capture_output=True, text=True)
    dw, dh = map(int, r.stdout.strip().split(',')[:2])
    mw = round(a.rong * k); mh = round(mw * dh / dw)
    rng = random.Random(a.seed)
    doan = lap_lich(dai, W, H, mw, mh, doc_bam(a.bam), rng, bat_dau=a.bo_dau)

    tmp = tempfile.mkdtemp()
    cmd = os.path.join(tmp, 'mo.txt')
    open(cmd, 'w', encoding='utf-8').write(lenh_mo(doan, a.mo))
    ex = bieu_thuc(doan, 2, 4); ey = bieu_thuc(doan, 3, 5)
    open(os.path.join(tmp, 'x.txt'), 'w').write(ex); open(os.path.join(tmp, 'y.txt'), 'w').write(ey)

    cmd_ff = cmd.replace('\\', '/').replace(':', '\\:')
    loc = (f"[1:v]scale={mw}:-1,format=rgba,sendcmd=f='{cmd_ff}',colorchannelmixer@m=aa=0[m];"
           f"[0:v][m]overlay=x='{ex}':y='{ey}':eval=frame:shortest=1")
    cheo_lich = []
    if a.cheo > 0:
        lw = round(W * 0.9)
        t = a.cheo / 2
        while t + 4 < dai:
            cheo_lich.append(t); t += a.cheo
        if cheo_lich:
            en = '+'.join(f"between(t,{c:.2f},{c + 4:.2f})" for c in cheo_lich)
            loc += (f"[v1];[2:v]scale={lw}:-1,format=rgba,colorchannelmixer=aa=0.07,rotate=-0.35:c=none:ow=rotw(-0.35):oh=roth(-0.35)[c];"
                    f"[v1][c]overlay=x=(W-w)/2:y=(H-h)/2:enable='{en}':shortest=1")
    loc += '[v]'
    loc_file = os.path.join(tmp, 'loc.txt')
    open(loc_file, 'w', encoding='utf-8').write(loc)

    lenh = ['ffmpeg', '-v', 'error', '-y', '-i', a.vao, '-loop', '1', '-i', a.dau]
    if cheo_lich:
        lenh += ['-loop', '1', '-i', a.dau]
    lenh += ['-filter_complex_script', loc_file, '-map', '[v]', '-map', '0:a?',
             *ma_hoa(str(a.crf)), '-pix_fmt', 'yuv420p', '-c:a', 'copy', a.ra]
    try:
        r = subprocess.run(lenh)
    finally:
        import shutil as _sh; _sh.rmtree(tmp, ignore_errors=True)
    if r.returncode:
        sys.exit('ffmpeg lỗi')
    json.dump({'khung': [W, H], 'dau': [mw, mh], 'doan': doan, 'cheo': cheo_lich},
              open(os.path.splitext(a.ra)[0] + '.lich-dau.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lon = max(d[1] - d[0] for d in doan)
    print(f'xong: {len(doan)} đoạn, đoạn dài nhất {lon:.1f}s, {len(cheo_lich)} lần dấu chéo')

if __name__ == '__main__':
    main()
