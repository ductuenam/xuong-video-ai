"""Bước 5: đóng 3 gói zip cho một phiên bản tài nguyên và ghi mã kiểm vào PHIEN_BAN.json.

    python -I -X utf8 cong-cu/dong_goi.py --phien-ban v2            # đóng gói vào _kho-nang/goi/v2/
    python -I -X utf8 cong-cu/dong_goi.py --phien-ban v2 --ghi-phien-ban   # và cập nhật PHIEN_BAN.json

Luật:
- Mỗi phiên bản một thư mục goi/vN; thư mục đã có thì DỪNG (bản đã phát hành là khóa, không đóng đè).
- Zip kiểu store (không nén lại), gốc trong zip là tai-nguyen/..., ngày giờ cố định nên đóng lại ra đúng sha256.
- kho-canh-du: mọi cảnh + ảnh xem trước. kho-canh-nhe: cảnh có goi chứa 'nhe'. nhac-am: nhạc + tiếng.
- Chỉ đóng dòng chu=kho, trang_thai=dung. Không đưa chỉ mục vào zip (chỉ mục đi theo GitHub).
- Từ v2: đóng thêm bo-sung-<bản trước>-<bản này>.zip, chỉ tệp mới hoặc đã đổi; --ghi-phien-ban ghi vào mục goi_bo_sung.
  Học viên đang ở bản trước chỉ tải gói này (vài chục MB) thay vì tải lại gói đủ (thêm 25/11/2026). Tải lên R2 cả gói này.
"""
import argparse
import hashlib
import json
import sys
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import BAN_CHUAN, CHI_MUC, GOI, PHIEN_BAN, doc_csv  # noqa: E402

NGAY = (2026, 11, 25, 0, 0, 0)


def dong(p, ds):
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_STORED) as z:
        for t in ds:
            zi = zipfile.ZipInfo(t, NGAY)
            zi.external_attr = 0o644 << 16
            z.writestr(zi, (BAN_CHUAN.parent / t).read_bytes())
    return hashlib.sha256(p.read_bytes()).hexdigest()


TEN_NGANH = {
    'cong-nghe-ai': 'Công nghệ & AI',
    'cay-canh': 'Cây cảnh & Bonsai',
    'van-tai': 'Vận tải & Kho vận',
    'ban-le': 'Bán lẻ, thời trang & bán online',
    'lam-dep': 'Làm đẹp, mỹ phẩm & spa',
    'suc-khoe': 'Sức khỏe, đông y & yoga',
    'y-te': 'Y tế & dược phẩm',
    'dao-tao': 'Đào tạo, giáo dục & coach',
    'tai-chinh': 'Tài chính, bảo hiểm & kế toán',
    'bat-dong-san': 'Bất động sản, xây dựng & nội thất',
    'san-xuat': 'Sản xuất, kỹ thuật & máy móc',
    'an-uong': 'Ăn uống & thực phẩm',
    'khach-san': 'Khách sạn, du lịch & sự kiện',
    'nong-nghiep': 'Nông nghiệp, chăn nuôi & thú cưng',
    'van-phong': 'Văn phòng, dịch vụ & tư vấn',
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phien-ban', required=True, help='ví dụ v3')
    ap.add_argument('--ghi-phien-ban', action='store_true')
    a = ap.parse_args()
    v = a.phien_ban
    ra = GOI / v
    if ra.exists():
        sys.exit('DỪNG: %s đã có. Bản đã phát hành không đóng đè; dùng số phiên bản mới.' % ra)

    def dong_kho(loai):
        p = CHI_MUC / loai / 'chi-muc.csv'
        if not p.is_file():
            return []
        return [r for r in doc_csv(p) if r.get('chu') == 'kho' and r.get('trang_thai', 'dung') == 'dung']
    canh = dong_kho('canh')
    anh = dong_kho('anh')
    thieu = [r['ma'] for r in canh if not (BAN_CHUAN / 'canh' / r['tep']).exists() or not (BAN_CHUAN / 'canh' / r['xem_truoc']).exists()]
    thieu += [r['ma'] for r in anh if not (BAN_CHUAN / 'anh' / r['tep']).exists() or (r.get('xem_truoc') and not (BAN_CHUAN / 'anh' / r['xem_truoc']).exists())]
    am = [('nhac', r) for r in dong_kho('nhac')] + [('am', r) for r in dong_kho('am')]
    thieu += [r['ma'] for l, r in am if not (BAN_CHUAN / l / r['tep']).exists()]
    if thieu:
        sys.exit('DỪNG: chỉ mục trỏ tới tệp không có: %s' % thieu)

    def ds_loai(loai, rs):
        out = []
        for r in rs:
            out.append(f'tai-nguyen/{loai}/{r["tep"]}')
            if r.get('xem_truoc'):
                out.append(f'tai-nguyen/{loai}/{r["xem_truoc"]}')
        return sorted(out)

    canh_chung = [r for r in canh if not r.get('goi', '').startswith('nganh/')]
    anh_chung = [r for r in anh if not r.get('goi', '').startswith('nganh/')]
    goi = {'kho-canh-du': ds_loai('canh', canh_chung),
           'kho-canh-nhe': ds_loai('canh', [r for r in canh_chung if 'nhe' in r.get('goi', '')]),
           # nhạc trước, tiếng sau, mỗi loại xếp theo tên (giữ đúng thứ tự của v1)
           'nhac-am': [t for l in ('nhac', 'am') for t in sorted('tai-nguyen/%s/%s' % (l, r['tep']) for ll, r in am if ll == l)]}
    if anh_chung:
        goi['anh-cot-loi'] = ds_loai('anh', anh_chung)

    # Các gói mở rộng theo ngành (gồm cả ảnh + cảnh của ngành đó, ví dụ nganh/cong-nghe-ai, nganh/lam-dep...)
    nganh_map = {}
    for loai, rs in (('canh', canh), ('anh', anh)):
        for r in rs:
            g = r.get('goi', '')
            if g.startswith('nganh/'):
                ma_ng = g.split('/', 1)[1]
                nganh_map.setdefault(ma_ng, {'canh': [], 'anh': []})[loai].append(r)

    ra.mkdir(parents=True)
    ket = {}
    for ten, ds in goi.items():
        p = ra / ('%s-%s.zip' % (ten, v))
        h = dong(p, ds)
        mb = max(1, round(p.stat().st_size / 1e6))
        ket[ten] = (p.name, h, mb)
        print('%-26s %4d tệp %5d MB  %s' % (p.name, len(ds), mb, h))

    ket_nganh = {}
    for ma_ng, nh in sorted(nganh_map.items()):
        ds = sorted(ds_loai('canh', nh['canh']) + ds_loai('anh', nh['anh']))
        p = ra / ('nganh-%s-%s.zip' % (ma_ng, v))
        h = dong(p, ds)
        mb = max(1, round(p.stat().st_size / 1e6))
        ket_nganh[ma_ng] = (p.name, h, mb, len(nh['anh']), len(nh['canh']))
        print('%-26s %4d tệp %5d MB  %s  (ngành: %s)' % (p.name, len(ds), mb, h, ma_ng))

    # Gói bổ sung cốt lõi: chỉ tệp mới/đổi của kho chung so với bản trước (không nhồi gói ngành tùy chọn vào đây).
    pb0 = json.loads(PHIEN_BAN.read_text(encoding='utf-8'))
    truoc = pb0.get('phien_ban_tai_nguyen')
    bo_sung = None
    if truoc and truoc != v and (GOI / truoc).is_dir():
        cu = {}
        for z in (GOI / truoc).glob('*.zip'):
            if z.name.startswith('bo-sung-'):
                continue
            with zipfile.ZipFile(z) as zf:
                cu.update({i.filename: (i.CRC, i.file_size) for i in zf.infolist()})
        tat_ca = sorted(set(goi['kho-canh-du']) | set(goi['nhac-am']) | set(goi.get('anh-cot-loi', [])))
        moi = []
        for t in tat_ca:
            b = (BAN_CHUAN.parent / t).read_bytes()
            if cu.get(t) != (zlib.crc32(b), len(b)):
                moi.append(t)
        p = ra / ('bo-sung-%s-%s.zip' % (truoc, v))
        h = dong(p, moi)
        mb = max(1, round(p.stat().st_size / 1e6))
        bo_sung = (truoc, p.name, h, mb)
        print('%-26s %4d tệp %5d MB  %s  (chỉ tệp mới/đổi so với %s)' % (p.name, len(moi), mb, h, truoc))
        ket_bs = {p.name: h}
    else:
        ket_bs = {}
    (ra / 'SHA256SUMS.txt').write_text(
        ''.join('%s  %s\n' % (h, n) for n, h, _ in ket.values())
        + ''.join('%s  %s\n' % (h, n) for n, h, *_ in ket_nganh.values())
        + ''.join('%s  %s\n' % (h, n) for n, h in ket_bs.items()), encoding='utf-8', newline='\n')

    if a.ghi_phien_ban:
        pb = json.loads(PHIEN_BAN.read_text(encoding='utf-8'))
        goc_url = pb['goi_tai_nguyen']['nhac-am']['url'].rsplit('/', 2)[0]
        for ten, (n, h, mb) in ket.items():
            g = pb['goi_tai_nguyen'].setdefault(ten, {'giai_nen_vao': '08_XUONG_VIDEO/'})
            g['url'] = '%s/%s/%s' % (goc_url, v, n)
            g['sha256'], g['mb'] = h, mb
        if ket_nganh:
            gn = pb.setdefault('goi_nganh', {})
            for ma_ng, (n, h, mb, so_anh, so_canh) in ket_nganh.items():
                gn[ma_ng] = {
                    'ten': TEN_NGANH.get(ma_ng, ma_ng),
                    'phien_ban': v,
                    'url': '%s/%s/%s' % (goc_url, v, n),
                    'sha256': h,
                    'mb': mb,
                    'so_anh': so_anh,
                    'so_canh': so_canh,
                }
        if bo_sung:
            tu, n, h, mb = bo_sung
            pb.setdefault('goi_bo_sung', {})['%s-%s' % (tu, v)] = {
                'tu': tu, 'den': v, 'url': '%s/%s/%s' % (goc_url, v, n), 'sha256': h, 'mb': mb}
        pb['phien_ban_tai_nguyen'] = v
        PHIEN_BAN.write_text(json.dumps(pb, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
        print('Đã cập nhật PHIEN_BAN.json sang', v)


if __name__ == '__main__':
    main()
