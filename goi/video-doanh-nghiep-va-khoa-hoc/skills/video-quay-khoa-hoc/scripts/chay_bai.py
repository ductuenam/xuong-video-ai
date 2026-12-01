"""Chạy trọn một bài: giọng → kiểm trước khi quay → quay → dựng → nghiệm thu. Dừng ở bước đầu tiên bị lỗi.

  python chay_bai.py <thư mục bài> [--tu quay|dung|nghiem-thu|xem-lai]
  python chay_bai.py <thư mục bài> --tu-doan <tên đoạn> [--den-doan <tên đoạn>]
  python chay_bai.py <thư mục bài> --dien-tap

--dien-tap: kiểm rồi chạy thử mọi thao tác KHÔNG quay, KHÔNG gửi tin cho Claude, báo bước nào bấm trượt (khoảng 1 phút).
  Làm trước mỗi lần quay thật khi bài có thao tác mới (người dẫn 11/11/2026: quay hỏng nhiều lần làm bài rất lâu).
  Bước, thao tác làm đổi tài khoản thật (cấp quyền, xóa...) đặt "khong_dien_tap": true.
Sau soat-che là xem-tho: cắt khung cuối mỗi bước từ bản thô, máy DỪNG để Claude xem quay/xem-tho.jpg (khoảng 1 phút);
  đúng hết mới chạy --tu dung. Lỗi thấy ở đây thì quay lại đúng đoạn đó, không phải dựng rồi mới biết.
Sau bước quay có bước soat-che: dò chữ riêng tư (ảnh mẫu trong mau/rieng/) trên bản quay thô, chỗ nào chưa che thì dừng
  trước khi dựng (đỡ dựng hai lần).

--tu-doan: chỉ quay lại từ đoạn đó (tới hết, hoặc tới --den-doan), ghép vào bản quay cũ rồi dựng, nghiệm thu, xem lại.
  Đoạn khai trong kich-ban.json: bước nào có "doan": "<tên>" là đầu một đoạn; "vao": url hoặc "@" (vào lại đúng trang lúc đoạn
  bắt đầu ở bản cũ). Lần quay nào dừng giữa chừng vẫn giữ phần đã quay, máy in sẵn lệnh --tu-doan cần chạy (lỗi 43).

--tu: bắt đầu từ bước đó (chỉ sửa chữ, phụ đề, tổng kết thì --tu dung, không phải quay lại; bị ngắt giữa lúc dựng cũng vậy).
Mỗi bước ghi vào <bài>/nhat-ky-chay.csv (giờ, bước, số giây, kết quả) để rut_kinh_nghiem.py đếm số lần quay và giờ máy.
"""
import csv, datetime, subprocess, sys, time
from pathlib import Path

SC = Path(__file__).resolve().parent
BUOC = [('giong', 'tao_giong_buoc.py'), ('kiem', 'kiem_truoc_quay.py'), ('quay', 'quay_thao_tac.py'),
        ('soat-che', 'soat_che.py'), ('xem-tho', 'xem_tho.py'), ('dung', 'dung_bai.py'), ('nghiem-thu', 'nghiem_thu_bai.py'), ('xem-lai', 'xem_lai.py')]


def ghi(bai, buoc, giay, kq):
    f = Path(bai) / 'nhat-ky-chay.csv'
    moi = not f.exists()
    with f.open('a', encoding='utf-8', newline='') as h:
        w = csv.writer(h)
        if moi:
            w.writerow(['luc', 'buoc', 'giay', 'ket_qua'])
        w.writerow([datetime.datetime.now().strftime('%d/%m/%Y %H:%M'), buoc, round(giay), kq])


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    bai = sys.argv[1]
    tu = sys.argv[sys.argv.index('--tu') + 1] if '--tu' in sys.argv else ('kiem' if ('--tu-doan' in sys.argv or '--dien-tap' in sys.argv) else 'giong')
    if tu == 'quay':
        tu = 'kiem'  # quay lúc nào cũng kiểm trước
    sys.path.insert(0, str(SC))
    from chung import cau_hinh
    if cau_hinh().get('vaiTro') == 'laptop-quay':
        # laptop chỉ quay (11/11/2026): giọng làm ở máy chính; dừng sau bước xem bản thô, dựng ở máy chính
        if tu == 'giong':
            tu = 'kiem'
        if tu in ('dung', 'nghiem-thu', 'xem-lai'):
            sys.exit('✘ Laptop chỉ quay. Dựng, nghiệm thu làm ở máy chính.')
    bat = False
    for ten, f in BUOC:
        bat = bat or ten == tu
        if not bat:
            continue
        if ten == 'quay':  # mặc định Playwright (không chiếm chuột); "che_do": "tay_that" khi trang chặn máy điều khiển mà người dẫn chưa xác minh
            import json
            kb = json.loads((Path(bai) / 'kich-ban.json').read_text(encoding='utf-8'))
            f = 'quay_tay_that.py' if kb.get('che_do') == 'tay_that' else 'quay_thao_tac.py'  # mặc định không chiếm chuột của người dẫn
        g = time.time()
        if ten == 'quay' and '--dien-tap' in sys.argv:   # chạy thử không quay rồi dừng
            r = subprocess.run([sys.executable, str(SC / f), bai, '--dien-tap'])
            ghi(bai, 'dien-tap', time.time() - g, 'dat' if r.returncode == 0 else 'loi')
            sys.exit(0 if r.returncode == 0 else '✘ Diễn tập có bước hỏng: sửa kịch bản rồi diễn tập lại, đạt mới quay thật')
        if ten == 'quay' and '--tu-doan' in sys.argv:   # chỉ quay lại các đoạn lỗi rồi ghép vào bản cũ (cả hai chế độ quay)
            them = ['--tu-doan', sys.argv[sys.argv.index('--tu-doan') + 1]]
            if '--den-doan' in sys.argv:
                them += ['--den-doan', sys.argv[sys.argv.index('--den-doan') + 1]]
            r = subprocess.run([sys.executable, str(SC / f), bai, *them])
            if r.returncode == 0:
                r = subprocess.run([sys.executable, str(SC / 'ghep_doan.py'), bai])
        else:
            r = subprocess.run([sys.executable, str(SC / f), bai])
        giay = time.time() - g
        ghi(bai, ten, giay, 'dat' if r.returncode == 0 else 'loi')
        print(f'── {ten}: {giay:.0f}s', flush=True)
        if r.returncode:
            sys.exit(f'✘ Dừng ở bước {ten}')
        if ten == 'xem-tho':
            # 11/11/2026: dừng ở đây để Claude xem quay/xem-tho.jpg trước khi dựng (lỗi phát hiện sau khi dựng tốn 4 phút mỗi vòng)
            sys.exit('⏸ Dừng chờ xem quay/xem-tho.jpg. Đúng hết: chay_bai.py <bài> --tu dung · Sai đoạn nào: --tu-doan <đoạn>')
    print('Xong. Soát khung, giao bài, rồi chạy rut_kinh_nghiem.py để ghi nhật ký và lỗi mới.')


if __name__ == '__main__':
    main()
