"""Phần dùng chung cho mọi công cụ làm kho: đường dẫn, đọc/ghi chỉ mục, sinh CHI_MUC.md.
Chạy riêng tệp này = sinh lại CHI_MUC.md của cả 3 loại từ chi-muc.csv:
    python -I -X utf8 cong-cu/chung.py
"""
import csv
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]           # thư mục kho mã xuong-video-ai
# Hai biến môi trường XUONG_KHO_NANG, XUONG_REPO chỉ dùng khi chạy thử trên bản sao trong %TEMP%\zaios_<việc>\
_GOC = Path(os.environ.get('XUONG_REPO', REPO))
KHO_NANG = Path(os.environ.get('XUONG_KHO_NANG', REPO / '_kho-nang'))  # lối tắt sang E:\xuong-video-ai-kho
BAN_CHUAN = KHO_NANG / 'ban-chuan' / 'tai-nguyen'     # video, nhạc, tiếng đã chuẩn
GOI = KHO_NANG / 'goi'                                # goi/v1, goi/v2 ...
BAO_CAO = KHO_NANG / 'bao-cao'
NGUON_MOI = KHO_NANG / 'nguon-moi'
CHI_MUC = _GOC / 'tai-nguyen'                         # chỉ mục (đi lên GitHub)
PHIEN_BAN = _GOC / 'PHIEN_BAN.json'
LOAI = {'canh': 'CA', 'anh': 'AN', 'nhac': 'NH', 'am': 'AM'}


def doc_csv(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def ghi_csv(p, rows, cols):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def cot_cua(p):
    with open(p, encoding='utf-8-sig') as f:
        return next(csv.reader(f))


def ffprobe_giay(p):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'default=nw=1:nk=1', str(p)], capture_output=True, text=True).stdout
    return float(out.strip())


# ---------- Sinh CHI_MUC.md (AI đọc tệp này để chọn tài nguyên) ----------

DAU = {
    'canh': ['# CHỈ MỤC CẢNH TRÁM (video dọc 9:16, 8–10 giây, không có mặt người thật)', '',
             '> AI đọc tệp này để chọn cảnh, không mở lần lượt video. Muốn nhìn thì mở `xem-truoc/<mã>.jpg`.'],
    'anh': ['# CHỈ MỤC ẢNH MINH HỌA ĐA NGÀNH (ảnh dọc 9:16, WebP 1080×1920, thoáng đầu/chân đặt chữ)', '',
            '> AI đọc tệp này để chọn ảnh theo **Ngành**, **Nhóm/Nhịp** và **Khung** (`can`/`vua`/`rong`). Muốn nhìn nhanh thì mở `xem-truoc/<mã>.jpg`. Lưu ý: ảnh `ai_tao=co` chỉ dùng minh họa không khí, không giả làm khách thật hay chủ kênh thật.'],
    'nhac': ['# CHỈ MỤC NHẠC NỀN', '',
             '> Giấy phép từng bài ở cột `giay_phep` của `chi-muc.csv` (`cc0`, `pixabay`): dùng trong video được, **không phát lại nguyên tệp**. Chi tiết: `NGUON.md`.',
             '> Chọn bài theo **Tâm trạng** (từ điển cố định: vui, am-ap, soi-dong, tin-cay, sang-trong, thu-gian, cam-xuc, truyen-cam-hung, a-dong, thanh-tinh) và **Hợp video**; ghi mã bài vào `nhac.txt`. Máy tự cắt đúng độ dài video, tự bắt đầu ở cột Bắt đầu, bài ngắn thì tự nối vòng.'],
    'am': ['# CHỈ MỤC TIẾNG HIỆU ỨNG', '',
           '> AI đọc tệp này để chọn tiếng theo **Nhóm**, **Điểm nhấn** và **Dùng khi**; đặt giây mạnh nhất trùng lúc hình hoặc chữ xuất hiện.'],
}
CHU_GIAI = {
    'canh': 'Cột: **Gói** (`★` = gói cốt lõi/nhẹ; tên ngành = gói mở rộng theo ngành) · **Máy** = chuyển động máy quay · **Chữ** = chỗ trống đặt phụ đề · **Dấu** = chữ/dấu in sẵn (`khong` = sạch). Đầy đủ cột ở `chi-muc.csv`.',
    'anh': 'Cột: **Gói** (`★` = gói cốt lõi dùng chung; tên ngành = gói mở rộng theo ngành) · **Ngành** = ngành nghề phù hợp · **Khung** = `can`/`vua`/`rong` · **Chữ** = vùng trống đặt chữ. Đầy đủ cột ở `chi-muc.csv`.',
    'nhac': 'Cột: **Nhịp** = số nhịp/phút ước bằng máy · **Sức** = `vua`/`manh`/`tang-dan` · **Bắt đầu** = giây nên bắt đầu cắt nhạc. Các đoạn của bài và độ lớn ở `chi-muc.csv` (cột `doan`, `do_lon_lufs`). Nhạc tự đặt thấp hơn giọng nói (mặc định 10 LU) và tự nén khi có giọng, nên không cần chỉnh to nhỏ bằng tay.',
    'am': 'Cột: **Giây** = độ dài · **Điểm nhấn** = giây mạnh nhất, đặt trùng lúc hình đổi · **Dùng khi** = tình huống hợp. Độ lớn và lời khuyên tăng/giảm ở `chi-muc.csv` (cột `do_lon`).',
}
BANG = {  # (tiêu đề cột, hàm lấy giá trị)
    'canh': [('Mô tả', lambda r: r['mo_ta'].replace('|', '/') + (' *(đổi cảnh %s)*' % r['doi_noi_dung'][3:] if r.get('doi_noi_dung', 'khong') not in ('', 'khong') else '')),
             ('Từ khóa', lambda r: r['tu_khoa'].replace(';', ', ')),
             ('Máy', lambda r: r.get('chuyen_dong', '')), ('Chữ', lambda r: r.get('cho_chu', '')),
             ('Dấu', lambda r: r.get('co_dau_chu', ''))],
    'anh': [('Mô tả', lambda r: r['mo_ta'].replace('|', '/')),
            ('Ngành', lambda r: r.get('nganh', '')),
            ('Khung', lambda r: r.get('khung', '')),
            ('Từ khóa', lambda r: r['tu_khoa'].replace(';', ', ')),
            ('Chữ', lambda r: r.get('cho_chu', '')),
            ('Màu', lambda r: r.get('mau', '').replace(';', ', '))],
    'nhac': [('Mô tả', lambda r: r['mo_ta']), ('Tâm trạng', lambda r: r.get('tam_trang', '').replace(';', ', ')),
             ('Từ khóa', lambda r: r['tu_khoa'].replace(';', ', ')),
             ('Nhịp', lambda r: r.get('nhip_bpm', '')), ('Sức', lambda r: r.get('nang_luong', '')),
             ('Hợp video', lambda r: r.get('hop_video', '').replace(';', ', ')), ('Bắt đầu', lambda r: r.get('bat_dau_goi_y', ''))],
    'am': [('Mô tả', lambda r: r['mo_ta']), ('Từ khóa', lambda r: r['tu_khoa'].replace(';', ', ')),
           ('Giây', lambda r: r.get('giay', '')), ('Điểm nhấn', lambda r: r.get('diem_nhan_s', '')),
           ('Dùng khi', lambda r: r.get('dung_khi', ''))],
}


def nhan_goi(g):
    if 'nhe' in g or g == 'cot-loi':
        return '★'
    if g.startswith('nganh/'):
        return g.split('/', 1)[1]
    return ''


def sinh_md(loai):
    csv_p = CHI_MUC / loai / 'chi-muc.csv'
    if not csv_p.is_file():
        return 0
    tat_ca = [r for r in doc_csv(csv_p) if r.get('trang_thai', 'dung') == 'dung']
    rows = [r for r in tat_ca if r.get('chu') != 'hoc-vien']
    cua_hv = [r for r in tat_ca if r.get('chu') == 'hoc-vien']
    nhom = {}
    for r in rows:
        nhom.setdefault((r['nhom'], r['ten_nhom']), []).append(r)
    thu_tu = sorted(nhom.items(), key=lambda x: (-len(x[1]), x[0][0]))
    out = DAU[loai] + ['', 'Tổng: %d. Cột "Gói": ★ = có trong gói cốt lõi/nhẹ; tên ngành = gói mở rộng theo ngành. Tên tệp = `<mã>_<mô-tả-ngắn>`; AI tìm theo mã và mô tả trong bảng này, không đoán theo tên tệp.' % len(rows), '',
                       '| Nhóm | Ý nghĩa | Số |', '|---|---|---|']
    out += ['| `%s` | %s | %d |' % (k, ten, len(rs)) for (k, ten), rs in thu_tu]
    out += ['', CHU_GIAI[loai], '']
    cot = BANG[loai]
    for (k, ten), rs in thu_tu:
        out += ['## %s (`%s`)' % (ten, k), '',
                '| Mã | Gói | ' + ' | '.join(c for c, _ in cot) + ' |',
                '|---|---|' + '---|' * len(cot)]
        for r in rs:
            out.append('| %s | %s | ' % (r['ma'], nhan_goi(r.get('goi', ''))) + ' | '.join(f(r) for _, f in cot) + ' |')
        out.append('')
    out += ['## Của riêng học viên',
            'Nằm ở `cua-toi/<nhom>/`, mã có thêm chữ `U` phía trước (ví dụ `U%s0001`), dòng có `chu=hoc-vien`. Bản cập nhật không ghi đè.' % LOAI[loai], '']
    if cua_hv:  # máy học viên: bộ cài sinh lại tệp này mỗi lần cập nhật, nên phải liệt kê lại cả đồ học viên đã thêm
        cot = BANG[loai]
        out += ['| Mã | Nhóm | ' + ' | '.join(c for c, _ in cot) + ' |', '|---|---|' + '---|' * len(cot)]
        out += ['| %s | %s | ' % (r['ma'], r.get('nhom', '')) + ' | '.join(str(f(r) or '').replace('|', '/') for _, f in cot) + ' |'
                for r in cua_hv]
        out.append('')
    (CHI_MUC / loai / 'CHI_MUC.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')
    return len(rows)


if __name__ == '__main__':
    for l in LOAI:
        print(l, sinh_md(l), 'dong')
