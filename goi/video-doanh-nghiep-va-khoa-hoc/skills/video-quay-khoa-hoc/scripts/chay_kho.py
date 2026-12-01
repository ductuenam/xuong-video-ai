"""Chạy khô trên Cốc Cốc (hồ sơ người dẫn đã đăng nhập): mở cửa sổ quay, phóng 150%, lần lượt làm từng việc, chụp màn quay
để đo vị trí và cắt ảnh mẫu (mau/*.png). Xong tự trả mức phóng về 100% và đóng cửa sổ quay (từng thẻ).
  python chay_kho.py <thư mục ra> <việc 1> <việc 2> ...
Việc: một địa chỉ (mở thẻ mới), 'bam:x,y' (bấm, px thật trong màn quay), 'di:x,y' (rê chuột), 'cuon:400' (lăn 400 px CSS),
'phim:Escape'. Thêm '|giây' để chờ sau việc đó, ví dụ 'https://adsmanager.facebook.com/|9'. Ảnh chụp: <ra>/00.png, 01.png...
Đặt KHO_TIEN_ICH=1 nếu bài quay có hiện thanh địa chỉ ("tien_ich": true). Hồ sơ Cốc Cốc lấy từ cấu hình "hoSoCocCoc" (mặc định Profile 7) hoặc biến môi trường KHO_HO_SO.
KHÔNG dùng để bấm nút làm đổi tài khoản thật (Đăng, Xóa, Bỏ bản nháp, Nhân bản...). Sau khi chạy khô trong Trình quản lý
quảng cáo, chụp lại danh sách chiến dịch để chắc không có gì bị đổi.
"""
import os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chung import cau_hinh, utf8
import quay_tay_that as q

utf8()
ra = Path(sys.argv[1]); ra.mkdir(parents=True, exist_ok=True)
ch = cau_hinh(); q.dat_trinh_duyet(ch, {'trinh_duyet': 'coccoc', 'ho_so_coccoc': os.environ.get('KHO_HO_SO')})
db = ra / 'dong-bo.html'; db.write_text(q.TRANG_DONG_BO, encoding='utf-8')
hw = q.mo_cua_so(ch, db.as_uri(), os.environ.get('KHO_TIEN_ICH') == '1')   # KHO_TIEN_ICH=1: hiện thanh địa chỉ như lúc quay
m = q.MayThat(ch, time.perf_counter()); m.hw = hw; m.bai = ra; m.url = db.as_uri()
web = sorted({u.split('|')[0] for u in sys.argv[2:] if u.startswith('http')})
q.chuan_bi_phong(m, web)
try:
    for i, u in enumerate(sys.argv[2:]):
        cho = 6.0
        if '|' in u:
            u, c = u.split('|'); cho = float(c)
        if u.startswith('cuon:'):
            m.lam({'lenh': 'cuon', 'dy': float(u[5:]), 'giay': 1.0}); time.sleep(cho)
        elif u.startswith('bam:'):
            x, y = map(float, u[4:].split(',')); m.di_toi(x, y, 0.4); m.tay.bam(); time.sleep(cho)
        elif u.startswith('di:'):
            x, y = map(float, u[3:].split(',')); m.di_toi(x, y, 0.4); time.sleep(cho)
        elif u.startswith('phim:'):
            m.lam({'lenh': 'phim', 'phim': u[5:]}); time.sleep(cho)
        else:
            m.mo(u, cho)
        q.chup(ch['manQuay']).save(ra / f'{i:02d}.png'); print('chụp', i, u, flush=True)
finally:
    try:
        import ctypes
        ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(hw))
        q.phong_trang(m.tay, ve=True); q.chuan_bi_phong(m, web, ve=True)
    except Exception as e:
        print('chưa trả được mức phóng:', e)
    q.dong_chrome(ch['hoSoTrinhDuyet'], hw)
print('xong')
