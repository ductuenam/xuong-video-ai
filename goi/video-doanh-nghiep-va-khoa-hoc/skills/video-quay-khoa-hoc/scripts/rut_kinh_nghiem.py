"""Rút kinh nghiệm sau mỗi bài: ghi nhật ký bài, thêm lỗi mới, kinh nghiệm mới, góp ý của người dẫn.

  python rut_kinh_nghiem.py <thư mục bài> [--loi "hiện tượng | nguyên nhân | cách sửa | khóa bằng"]...
                            [--kinh-nghiem "mục | nội dung"]... [--gop-y "..."] [--ket-qua "Chờ duyệt|Duyệt|Sửa"]

Sổ nằm ở references/ của gói (hoặc thư mục "nguonSkill" trong cấu hình nếu khách giữ bản nguồn riêng).
In so sánh với bài trước: thời lượng, số lần quay, giờ máy, số lỗi mới. Mục tiêu: bài sau ít lỗi mới, ít lần quay lại hơn bài trước.
"""
import argparse, csv, datetime, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import chung  # noqa: E402
from chung import SKILL, cau_hinh, do_dai, utf8, ma_hoa  # noqa: E402


def phut_giay(s):
    return f'{int(s // 60)}:{int(round(s % 60)):02d}'


def main():
    utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument('bai'); ap.add_argument('--loi', action='append', default=[])
    ap.add_argument('--kinh-nghiem', action='append', default=[]); ap.add_argument('--gop-y', default='')
    ap.add_argument('--ket-qua', default='Chờ duyệt'); ap.add_argument('--khong-dong-goi', action='store_true')
    a = ap.parse_args()
    ch = cau_hinh()
    if ch.get('nguonSkill') or chung.XUONG_CFG.get('che_do') == 'tram-so-0':
        ref = Path(ch.get('nguonSkill') or SKILL) / 'references'
    elif chung.XUONG_DIR:
        ref = chung.XUONG_DIR / 'cau-hinh' / 'video-quay-khoa-hoc'
        ref.mkdir(parents=True, exist_ok=True)
        for _fn in ('loi-da-gap.md', 'kinh-nghiem.md', 'nhat-ky-bai.md'):
            if not (ref / _fn).exists() and (SKILL / 'references' / _fn).exists():
                __import__('shutil').copy2(SKILL / 'references' / _fn, ref / _fn)
    else:
        ref = SKILL / 'references'
    bai = Path(a.bai).resolve()
    meta = __import__('json').loads((bai / 'bai.json').read_text(encoding='utf-8'))
    ten = f"{bai.parent.name}/{meta.get('so', bai.name)}"
    hom_nay = datetime.date.today().strftime('%d/%m/%Y')

    # số đo
    tp = bai / 'thanh-pham.mp4'
    dai = do_dai(tp) if tp.exists() else 0
    lan_quay, giay_may = 0, 0.0
    nk = bai / 'nhat-ky-chay.csv'
    if nk.exists():
        for r in csv.DictReader(nk.open(encoding='utf-8')):
            giay_may += float(r['giay'])
            lan_quay += r['buoc'] == 'quay'
    kh = meta.get('phutKeHoach')

    # lỗi mới
    sl = ref / 'loi-da-gap.md'
    s = sl.read_text(encoding='utf-8')
    so = max([int(x) for x in re.findall(r'^\| (\d+) \|', s, re.M)] + [0])
    so_moi = []
    for l in a.loi:
        p = [x.strip() for x in l.split('|')] + ['', '', '', '']
        so += 1; so_moi.append(so)
        s = s.rstrip('\n') + f"\n| {so} | {hom_nay} | {meta.get('so', '')} | {p[0]} | {p[1]} | {p[2]} | {p[3] or 'luật'} |\n"
    sl.write_text(s, encoding='utf-8')

    # kinh nghiệm mới
    if a.kinh_nghiem:
        kn = ref / 'kinh-nghiem.md'
        t = kn.read_text(encoding='utf-8')
        if '## Bổ sung' not in t:
            t = t.rstrip('\n') + '\n\n## Bổ sung (chờ xếp vào mục)\n'
        for k in a.kinh_nghiem:
            t = t.rstrip('\n') + f"\n- ({hom_nay}, bài {meta.get('so', '')}) {k}"
        kn.write_text(t + '\n', encoding='utf-8')

    # nhật ký bài
    nb = ref / 'nhat-ky-bai.md'
    t = nb.read_text(encoding='utf-8')
    truoc = [x for x in t.splitlines() if x.startswith('| ') and not x.startswith('| Ngày') and not x.startswith('|---')]
    loi_txt = f"{len(so_moi)}" + (f" (lỗi {so_moi[0]}–{so_moi[-1]})" if so_moi else '')
    dong = (f"| {hom_nay} | {ten} | {phut_giay(dai)} | {str(kh) + ':00' if kh else '–'} | {lan_quay} | "
            f"{round(giay_may / 60)} | {loi_txt} | {a.gop_y or '–'} | {a.ket_qua} |")
    nb.write_text(t.rstrip('\n') + '\n' + dong + '\n', encoding='utf-8')

    # bản nhẹ để xem trên điện thoại
    if tp.exists() and tp.stat().st_size > 25 * 1024 * 1024:
        nhe = bai / 'ban-xem-nhe-720p.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tp), '-vf', 'scale=1280:-2', *ma_hoa('28'), '-c:a', 'aac', '-b:a', '128k', str(nhe)])
        print(f'✔ bản nhẹ: {nhe} ({nhe.stat().st_size // 1024 // 1024} MB)')

    print(f'✔ Đã ghi nhật ký: {dong}')
    if truoc:
        print(f'  Bài trước: {truoc[-1]}')
    print(f'  Lỗi mới: {len(so_moi)}; kinh nghiệm mới: {len(a.kinh_nghiem)}')
    if so_moi:
        print('  Lỗi nào khóa được bằng máy thì thêm mục kiểm vào kiem_truoc_quay.py hoặc nghiem_thu_bai.py ngay bây giờ.')


if __name__ == '__main__':
    main()
