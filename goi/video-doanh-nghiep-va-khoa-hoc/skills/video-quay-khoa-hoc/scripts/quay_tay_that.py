"""Quay bằng chuột, bàn phím thật trên Chrome bình thường (mặc định từ 10/11/2026, lỗi 19).

  python quay_tay_that.py <thư mục bài>

Cùng kich-ban.json và cùng định dạng quay/su-kien.json như quay_thao_tac.py, nên dung_bai.py giữ nguyên.
Khác: không đọc được DOM của trang đang quay. Vị trí phần tử lấy từ:
  - trang minh họa của bài (đường-dẫn-tệp-cục-bộ...): máy mở bản sao ẩn bằng Playwright để đo, không đụng cửa sổ đang quay;
  - claude.ai: vị trí đo sẵn trong CLAUDE_AI bên dưới (khổ 1280×720 phóng 150%, thanh bên đã thu); ô nhập đã có chữ
    thì đo bằng ảnh màn hình.
Che: vùng cố định (tọa độ CSS), "giu": true giữ tới lệnh che_het; máy không dò được chữ trên trang thật, phải soát bằng mắt.
Chọn phần tử: "anh:mau/x.png" (ảnh mẫu), "claude:<tên>" (số đo sẵn), "xy:x,y" (điểm CSS cố định).
Không hỗ trợ: khoanh vùng trong câu trả lời của AI
(đặt "tuy_chon": true thì bỏ qua). Gặp trang kiểm tra chống máy tự động thì dừng, báo người dẫn, không lách.
"""
import json, math, os, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import cau_hinh, do_dai, utf8, ma_hoa_quay  # noqa: E402
from tay_that import Tay  # noqa: E402

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
COCCOC = r'C:\Program Files\CocCoc\Browser\Application\browser.exe'
# Cốc Cốc (14/11/2026, khóa Facebook): quay trong hồ sơ Cốc Cốc người dẫn đã đăng nhập sẵn (Claude không nhập mật khẩu).
# Trình duyệt đang chạy nên cờ dòng lệnh (khổ chữ, tắt tiện ích) không có tác dụng: phóng trang bằng Ctrl+= ba nấc (150%),
# mỗi trang mới mở đều phóng; xong bài trả mọi tab về 100% (Ctrl+0) để không đổi thói quen của người dẫn.
TD = {'exe': CHROME, 'coccoc': False, 'args': [], 'oy': 0, 'vw': 1280, 'vh': 720}   # oy: px từ đỉnh màn quay tới đỉnh trang (hiện thanh địa chỉ)


def dat_trinh_duyet(ch, kb):
    if kb.get('trinh_duyet') == 'coccoc':
        TD.update(exe=COCCOC, coccoc=True, args=[f"--profile-directory={kb.get('ho_so_coccoc') or ch.get('hoSoCocCoc', 'Profile 7')}"])
    else:
        TD.update(exe=CHROME, coccoc=False, args=[f"--user-data-dir={ch['hoSoTrinhDuyet']}"])
O = '[data-testid="chat-input"]'; GUI = '[data-testid="chat-input-send"]'
# px thật trong khung 1920×1080, đo từ bài 04 (10/11/2026)
CLAUDE_AI = {
    'o_moi': (477, 496, 978, 105),       # ô nhập ở trang cuộc trò chuyện mới, chưa có chữ
    'gui_moi': (1419, 615),             # nút gửi khi ô mới có 1 dòng chữ
    'o_tra_loi': (390, 957, 1095, 62),   # ô trả lời ở đáy trang sau khi đã gửi
    'gui_tra_loi': (1503, 987),
    'vung_chu_o_moi': (480, 230, 1450, 800),  # vùng tìm chữ khi ô mới đã có nhiều dòng
    # đo 10/11/2026 ở trang cuộc trò chuyện mới, thanh bên đóng; "claude:<tên>" trong kịch bản
    'the_nhap': (468, 494, 984, 154),   # cả thẻ ô nhập (gồm hàng nút)
    'nut_cong': (500, 614),             # nút + (thêm file, kết nối)
    'mic': (1340, 614), 'giong_noi': (1418, 614),
    'project': (484, 668, 112, 30), 'chon_model': (1134, 668, 196, 30), 'che_do_duyet': (1350, 668, 84, 30),
    'an_danh': (1886, 34),              # nút trò chuyện ẩn danh (góc phải trên)
    'thanh_ben': (38, 34),              # nút mở, đóng thanh bên
    # thanh bên khi mở (khổ 1280 nên nổi đè lên trang)
    'tb_new': (12, 74, 400, 46), 'tb_search': (12, 126, 400, 46), 'tb_projects': (12, 178, 400, 46),
    'tb_artifacts': (12, 228, 400, 46), 'tb_scheduled': (12, 280, 400, 46), 'tb_customize': (12, 330, 400, 46),
    'tb_tai_khoan': (12, 1026, 400, 40),
}
CHE_LICH_SU = [8, 300, 273, 373]   # vùng CSS danh sách chat gần đây trong thanh bên: luôn che khi mở thanh bên
TRANG_DONG_BO = """<!doctype html><html><head><title>Dong bo quay</title></head><body style="margin:0;background:#fff;cursor:none">
<script>addEventListener('keydown',()=>{document.body.style.background='#FF00FF';setTimeout(()=>document.body.style.background='#fff',400)})</script>
</body></html>"""


def mo_cua_so(ch, url, tien_ich=False):
    """Mở Chrome thường (tắt tiện ích để khỏi bật cửa sổ lạ), đặt phủ kín màn quay bằng lệnh Windows, bấm F11 toàn màn hình.
    tien_ich=True (bài dạy tiện ích, ví dụ Claude in Chrome): bật tiện ích, KHÔNG toàn màn hình để thấy thanh công cụ."""
    import ctypes
    u32 = ctypes.windll.user32; man = ch['manQuay']
    if TD['coccoc']:
        subprocess.Popen([TD['exe'], *TD['args'], '--new-window', url])
    else:
        from san_khau import tat_chinh_ta
        tat_chinh_ta(ch['hoSoTrinhDuyet'])   # tắt gạch chính tả, khung dịch trang, hộp "Restore pages?"
        subprocess.Popen([CHROME, f"--user-data-dir={ch['hoSoTrinhDuyet']}", f"--force-device-scale-factor={ch.get('tiLe', 1.5)}",
                          *([] if tien_ich else ['--disable-extensions']), '--lang=en-US', '--no-first-run', '--no-default-browser-check', '--new-window', url])
    # tìm cửa sổ Chrome có tiêu đề là trang đồng bộ ("Dong bo quay")
    hw = 0
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    for _ in range(60):
        time.sleep(0.25); tim = []
        def cb(h, _):
            if u32.IsWindowVisible(h):
                n = u32.GetWindowTextLengthW(h); t = ctypes.create_unicode_buffer(n + 1); u32.GetWindowTextW(h, t, n + 1)
                if 'Dong bo quay' in t.value:
                    tim.append(h)
            return True
        u32.EnumWindows(WNDENUMPROC(cb), 0)
        if tim:
            hw = tim[0]; break
    if not hw:
        raise RuntimeError('Không thấy cửa sổ Chrome mới mở')
    u32.ShowWindow(hw, 1); u32.SetWindowPos(hw, 0, man['x'], man['y'], man['w'], man['h'], 0x0040)
    time.sleep(1)
    ta = Tay(man); ta.dat(960, 540); ta.bam(); time.sleep(0.5)   # bấm vào trang để cửa sổ nhận phím
    if TD['coccoc']:
        phong_trang(ta)
    if not tien_ich:
        ta.phim(0x7A); time.sleep(5)   # F11; chờ thông báo "giữ Esc để thoát" tắt
    else:
        u32.ShowWindow(hw, 3); time.sleep(1.5)   # phóng to cửa sổ, giữ thanh địa chỉ và thanh tiện ích
        # 15/11: đo chỗ trang bắt đầu: trang đồng bộ chớp hồng khi bấm phím; hàng đầu tiên màu hồng là đỉnh trang
        import numpy as np
        ta.dat(960, 700); ta.bam(); time.sleep(0.4)
        for _ in range(4):
            ta.phim(0x20); t0 = time.time(); thay_hong = None
            while time.time() - t0 < 0.38:
                a = np.asarray(chup(man).convert('RGB')).astype(int)
                hong = (a[..., 0] > 220) & (a[..., 1] < 60) & (a[..., 2] > 220)
                hang = np.where(hong.sum(axis=1) > 300)[0]
                if len(hang):
                    cot = np.where(hong[hang[len(hang) // 2]])[0]
                    thay_hong = (int(hang[0]), int(hang[-1]) + 1, int(cot[0]), int(cot[-1]) + 1); break
            if thay_hong:
                break
            time.sleep(0.6)
        if not thay_hong:
            raise RuntimeError('không đo được chỗ trang bắt đầu (trang đồng bộ không chớp hồng)')
        TD['oy'] = thay_hong[0]
        TD['vw'] = round((thay_hong[3] - thay_hong[2]) / ch.get('tiLe', 1.5)); TD['vh'] = round((thay_hong[1] - thay_hong[0]) / ch.get('tiLe', 1.5))
        print(f"đỉnh trang ở {TD['oy']} px, trang {TD['vw']}×{TD['vh']} CSS (thanh địa chỉ hiện)", flush=True); time.sleep(0.6)
    return hw


def phong_trang(ta, ve=False):
    """Cốc Cốc: đưa tab đang mở về 100% rồi (nếu không ve) phóng 150% (Ctrl+= ba nấc 110, 125, 150)."""
    ta.phim(0x30, giu=(0x11,)); time.sleep(0.25)
    if not ve:
        for _ in range(3):
            ta.phim(0xBB, giu=(0x11,)); time.sleep(0.25)
    time.sleep(0.4)


def chuan_bi_phong(m, urls, ve=False):
    """Cốc Cốc nhớ mức phóng theo tên miền: trước khi quay mở từng trang, phóng 150%, đóng tab; sau khi quay (ve=True)
    mở lại từng trang, trả về 100%, đóng tab. Nhờ vậy lúc quay không có cú giật phóng trang."""
    for u in urls:
        subprocess.Popen([TD['exe'], *TD['args'], u]); time.sleep(7)
        import ctypes
        ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(m.hw)); time.sleep(0.3)
        phong_trang(m.tay, ve=ve); time.sleep(0.6)
        m.tay.phim(0x57, giu=(0x11,)); time.sleep(0.8)   # Ctrl+W


def chup(man):
    from PIL import ImageGrab
    return ImageGrab.grab(bbox=(man['x'], man['y'], man['x'] + man['w'], man['y'] + man['h']), all_screens=True)


class MayThat:
    def __init__(self, ch, t0):
        self.ch = ch; self.man = ch['manQuay']; self.tl = ch.get('tiLe', 1.5)
        self.tay = Tay(self.man); self.t0 = t0
        self.duong = []; self.bam = []; self.khoanh = []; self.phong = []; self.buoc = []; self.tua = []
        self.url = ''; self.trang_thai = 'moi'; self._do = {}; self.cuon = 0; self.che = []

    def t(self):
        return round(time.perf_counter() - self.t0, 3)

    # ---- vị trí phần tử
    def tim_anh(self, ten, cho=12, nguong=0.85):
        """Tìm ảnh mẫu (cắt từ lần quay trước, cùng khổ 150%) trên màn quay; nhiều chỗ khớp thì lấy chỗ thấp nhất (mới nhất).
        Trả về (x, y, w, h) px thật hoặc None nếu hết giờ chờ. Thay cho DOM khi quay bằng chuột thật (lỗi 46)."""
        import cv2, numpy as np
        mau = cv2.imdecode(np.fromfile(str(self.bai / ten), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)   # imread không đọc được đường dẫn có dấu
        if mau is None:
            raise RuntimeError(f'không có ảnh mẫu {ten}')
        han = time.time() + cho
        while True:
            anh = cv2.cvtColor(np.asarray(chup(self.man).convert('RGB')), cv2.COLOR_RGB2GRAY)
            kq = cv2.matchTemplate(anh, mau, cv2.TM_CCOEFF_NORMED)
            tot = float(kq.max())
            if tot >= nguong:
                # lỗi 48: chữ giống mẫu nhưng khác kiểu (ví dụ "Open Content to read" màu xám) cũng khớp trên 0,85;
                # chỉ xét các chỗ khớp gần bằng chỗ tốt nhất, rồi mới lấy chỗ thấp nhất (thẻ mới nhất)
                ys, xs = np.where(kq >= max(nguong, tot - 0.02))
                i = int(np.argmax(ys)); return (int(xs[i]), int(ys[i]), mau.shape[1], mau.shape[0])
            if time.time() > han:
                return None
            time.sleep(0.4)

    def hop(self, chon):
        if chon.startswith('anh:'):
            b = self.tim_anh(chon[4:])
            if not b:
                raise RuntimeError(f'không thấy {chon} trên màn quay')
            return b
        if chon.startswith('xy:'):   # điểm cố định theo khung CSS 1280×720, ví dụ dấu + của một thẻ kết nối
            x, y = (float(v) * self.tl for v in chon[3:].split(',')); y += TD['oy']
            return (x - 14, y - 14, 28, 28)
        if chon.startswith('claude:'):
            v = CLAUDE_AI[chon[7:]]
            return v if len(v) == 4 else (v[0] - 14, v[1] - 14, 28, 28)
        if not ('claude.ai' in self.url):
            # trang minh họa (file:) và trang công khai (claude.com...): đo trên bản ẩn cùng khổ, cùng số lần cuộn phím
            k = (self.url, chon, self.cuon)
            if k not in self._do:
                from playwright.sync_api import sync_playwright
                with sync_playwright() as p:
                    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': TD['vw'], 'height': TD['vh']}, locale='en-US')
                    pg.goto(self.url, wait_until='domcontentloaded'); pg.wait_for_timeout(2500 if self.url.startswith('http') else 800)
                    for _ in range(abs(self.cuon)):
                        pg.keyboard.press('ArrowDown' if self.cuon > 0 else 'ArrowUp')
                    pg.wait_for_timeout(600)
                    bb = pg.locator(chon).first.bounding_box(); b.close()
                if not bb:
                    raise RuntimeError(f'Không thấy {chon} trên {self.url}')
                self._do[k] = tuple(round(v * self.tl) for v in (bb['x'], bb['y'], bb['width'], bb['height']))
                self._do[k] = (self._do[k][0], self._do[k][1] + TD['oy'], self._do[k][2], self._do[k][3])
            return self._do[k]
        if 'claude.ai' in self.url:
            if chon == GUI:
                x, y = CLAUDE_AI['gui_moi' if self.trang_thai == 'moi' else 'gui_tra_loi']; return (x - 14, y - 14, 28, 28)
            if chon.startswith(O):
                if self.trang_thai == 'tra_loi':
                    return CLAUDE_AI['o_tra_loi']
                return self.do_o_moi()
        raise RuntimeError(f'Chưa biết vị trí "{chon}" trên {self.url} khi điều khiển bằng chuột thật')

    def do_o_moi(self):
        """Ô nhập ở trang mới: rỗng thì dùng số đo sẵn; có chữ thì tìm khung chữ trên ảnh màn hình."""
        x0, y0, x1, y1 = CLAUDE_AI['vung_chu_o_moi']
        anh = chup(self.man).convert('L').crop((x0, y0, x1, y1))
        w, h = anh.size; px = anh.load(); dong = [y for y in range(h) if any(px[x, y] < 110 for x in range(0, w, 3))]
        if len(dong) < 8:
            return CLAUDE_AI['o_moi']
        return (x0 - 3, y0 + dong[0] - 14, x1 - x0 + 6, dong[-1] - dong[0] + 28)

    # ---- chuột
    def di_toi(self, x, y, giay=None):
        x0, y0 = self.tay.x, self.tay.y; kc = math.hypot(x - x0, y - y0)
        giay = giay or min(1.1, max(0.35, kc / 2100))
        cx = (x0 + x) / 2 + (y - y0) * 0.12; cy = (y0 + y) / 2 - (x - x0) * 0.12
        n = max(2, int(giay * 60)); bd = time.perf_counter()
        for i in range(1, n + 1):
            u = i / n; e = u * u * (3 - 2 * u)
            px = (1 - e) ** 2 * x0 + 2 * (1 - e) * e * cx + e * e * x; py = (1 - e) ** 2 * y0 + 2 * (1 - e) * e * cy + e * e * y
            self.tay.dat(px, py); self.duong.append([self.t(), round(px, 1), round(py, 1)])
            con = bd + giay * i / n - time.perf_counter()
            if con > 0:
                time.sleep(con)

    def toi_hop(self, chon, giay=None):
        x, y, w, h = self.hop(chon); self.di_toi(x + w / 2, y + h / 2, giay)
        if chon.startswith('anh:'):   # lỗi 50: trang còn dịch trong lúc chuột di tới; dò lại, nút đã dịch thì chỉnh rồi mới bấm
            for _ in range(3):
                time.sleep(0.25)
                b = self.tim_anh(chon[4:], cho=1.5)
                if not b:
                    raise RuntimeError(f'nút {chon} biến mất trước khi bấm')
                if abs(b[0] - x) <= 3 and abs(b[1] - y) <= 3:
                    break
                x, y, w, h = b; self.di_toi(x + w / 2, y + h / 2, 0.3)

    def cu_bam(self):
        self.bam.append({'t': self.t(), 'x': round(self.tay.x), 'y': round(self.tay.y)}); self.tay.bam()

    # ---- mở trang
    def mo(self, url, cho=1.5):
        subprocess.Popen([TD['exe'], *TD['args'], url])
        self.so_tab = getattr(self, 'so_tab', 1) + 1
        self.cac_tab = getattr(self, 'cac_tab', []) + [(self.url, self.trang_thai, self.cuon)]   # mở url = tab mới
        self.url = url; self.trang_thai = 'moi'; self.cuon = 0
        time.sleep(0.8)
        if getattr(self, 'hw', 0):
            import ctypes
            ctypes.windll.user32.SetForegroundWindow(self.hw)
        time.sleep(cho)
        if 'claude.ai' in url:
            # trang kiểm tra của Cloudflare có chữ "claude.ai" rất to ở góc trái; trang Claude thật (thanh bên đã thu) để trống chỗ đó
            vung = chup(self.man).convert('L').crop((280, 190, 620, 270)); toi = sum(1 for p in vung.getdata() if p < 100)
            if toi > 1500:
                # trang kiểm tra chống máy tự động: Claude không tự bấm; kêu bíp, chờ người dẫn tự tích (tối đa 3 phút)
                winsound = __import__('winsound') if sys.platform == 'win32' else None
                print('⚠ claude.ai đang hỏi xác minh: người dẫn tích ô "Verify you are human" trên màn quay', flush=True)
                han = time.time() + 180
                while time.time() < han:
                    winsound and winsound.Beep(880, 300); time.sleep(4)
                    vung = chup(self.man).convert('L').crop((280, 190, 620, 270)); toi = sum(1 for p in vung.getdata() if p < 100)
                    if toi <= 1500:
                        time.sleep(3); break
                else:
                    raise RuntimeError('claude.ai vẫn hỏi xác minh sau 3 phút. Dừng lại, báo người dẫn (lỗi 19).')

    def lam(self, h):
        if h.get('tuy_chon'):
            try:
                return self._lam(dict(h, tuy_chon=False))
            except Exception:
                return
        return self._lam(h)

    def _lam(self, h):
        l = h['lenh']
        if l == 'goto':
            self.mo(h['url'], h.get('cho', 1500) / 1000 + (1.5 if 'claude.ai' in h['url'] else 0))
        elif l == 'di':
            if 'xy' in h:
                self.di_toi(h['xy'][0] * self.tl, h['xy'][1] * self.tl + TD['oy'], h.get('giay'))
            else:
                self.toi_hop(h['chon'], h.get('giay'))
        elif l == 'bam':
            self.toi_hop(h['chon'], h.get('giay')); time.sleep(0.12)
            if h['chon'] == GUI:      # gửi tin bằng Enter: nút gửi đổi chỗ theo số dòng chữ
                self.bam.append({'t': self.t(), 'x': round(self.tay.x), 'y': round(self.tay.y)}); self.tay.enter()
                self.trang_thai = 'tra_loi'
            else:
                self.cu_bam()
            time.sleep(h.get('cho', 600) / 1000)
            if h.get('sau_thay') and not self.tim_anh(h['sau_thay'][4:], cho=h.get('sau_thay_giay', 12)):
                raise RuntimeError(f"bấm {h['chon']} xong không thấy {h['sau_thay']}: bấm trượt, dừng quay (lỗi 42)")
            if h.get('sau_mat'):
                han = time.time() + h.get('sau_thay_giay', 12)
                while time.time() < han and self.tim_anh(h['sau_mat'][4:], cho=0):
                    time.sleep(0.4)
                if self.tim_anh(h['sau_mat'][4:], cho=0):
                    raise RuntimeError(f"bấm {h['chon']} xong {h['sau_mat']} vẫn còn: bấm trượt, dừng quay (lỗi 42)")
        elif l in ('go', 'dan'):
            if 'chon' in h:
                x, y, w, hh = self.hop(h['chon']); self.di_toi(x + min(80, w / 2), y + hh / 2); self.cu_bam(); time.sleep(0.25)
            if l == 'go':
                self.tay.go(h['chu'], h.get('toc', 14))
            else:
                self.tay.dan(h['chu'])
            time.sleep(h.get('cho', 500) / 1000)
        elif l == 'phim':
            if '+' in h['phim']:   # tổ hợp phím, ví dụ Control+Shift+O (mở chat mới)
                *giu, chinh = h['phim'].split('+')
                ma = {'Control': 0x11, 'Shift': 0x10, 'Alt': 0x12}
                self.tay.phim(ord(chinh.upper()) if len(chinh) == 1 else {'Enter': 0x0D}[chinh], giu=tuple(ma[g] for g in giu))
                if h['phim'].lower() == 'control+shift+o':
                    self.trang_thai = 'moi'
                if h['phim'].lower() == 'control+w' and getattr(self, 'cac_tab', []):
                    # lỗi 53: đóng tab trang minh họa thì quay về tab trước; không trả lại url, máy tưởng vẫn ở trang minh họa
                    self.url, self.trang_thai, self.cuon = self.cac_tab.pop()
            else:
                self.tay.phim({'Escape': 0x1B, 'Enter': 0x0D, 'Tab': 0x09, 'Delete': 0x2E, 'Backspace': 0x08}[h['phim']])
            time.sleep(h.get('cho', 400) / 1000)
        elif l == 'phim_cuon':   # cuộn bằng phím mũi tên: mỗi lần 40 px CSS, đo được chính xác trên bản ẩn
            n = h['lan']
            for _ in range(abs(n)):
                self.tay.phim(0x28 if n > 0 else 0x26); time.sleep(h.get('giay', 1.0) / abs(n))
            self.cuon += n; time.sleep(0.4)
        elif l == 'cuon':
            if self.tay.y > 1000 or self.tay.y < 80:
                self.di_toi(960, 540, 0.4)
            dy, giay = h['dy'] * self.tl, h.get('giay', 1.0); n = max(1, int(giay * 10))
            for _ in range(n):
                self.tay.lan(dy / n / self.tl); time.sleep(giay / n)
            time.sleep(0.3)
        elif l in ('khoanh', 'phong'):
            if 'vung' in h:
                x, y, w, hh = (v * self.tl for v in h['vung']); y += TD['oy']
            else:
                x, y, w, hh = self.hop(h['chon'])
            dem = h.get('le', 10) * self.tl
            muc = {'t0': self.t(), 't1': self.t() + h.get('giay', 3), 'x': round(x - dem), 'y': round(y - dem),
                   'w': round(w + 2 * dem), 'h': round(hh + 2 * dem)}
            if l == 'khoanh':
                muc['ghi'] = h.get('ghi', ''); self.khoanh.append(muc)
            else:
                muc['he_so'] = h.get('he_so', 1.6); self.phong.append(muc)
            if h.get('doi'):
                time.sleep(h.get('giay', 3))
        elif l == 'cho_xong':
            t0 = self.t(); time.sleep(h.get('dau', 1.5)); on_dinh = h.get('on_dinh', 3.0); bd = time.perf_counter()
            truoc, luc = None, time.perf_counter()
            import numpy as np
            while time.perf_counter() - bd < h.get('toi_da', 150):
                g = chup(self.man).convert('L')
                a = np.asarray(g.resize((192, 108)), dtype=np.int16)
                # lỗi 34 ở chế độ chuột thật: lúc Claude "Thinking" màn hình đứng yên; nút gửi ở đáy trang thành ô vuông đặc (Stop) thì vẫn đang trả lời
                dung = int((np.asarray(g.crop((1490, 972, 1518, 1000))) < 90).sum()) > 120
                if dung:
                    truoc, luc = a, time.perf_counter(); time.sleep(0.5); continue
                # lỗi 47: con trỏ nhấp nháy trong ô nhập làm ảnh luôn khác; chỉ coi là thay đổi khi hơn 12 điểm ảnh đổi rõ
                if truoc is not None and int((np.abs(a - truoc) > 18).sum()) <= 12:
                    if time.perf_counter() - luc >= on_dinh:
                        break
                else:
                    truoc, luc = a, time.perf_counter()
                time.sleep(0.5)
            t1 = self.t() - on_dinh + 0.5
            if t1 - t0 > 3:
                self.tua.append({'t0': round(t0 + 0.8, 3), 't1': round(t1, 3), 'he_so': int(min(16, max(2, round((t1 - t0) / 3.5))))})
        elif l == 'cho':
            time.sleep(h['giay'])
        elif l == 'cho_anh':
            # chờ một ảnh mẫu hiện ra (ví dụ thẻ "Claude wants to use" lúc Claude hỏi quyền). Không dùng cho_xong được vì lúc chờ
            # duyệt nút Stop vẫn hiện, cho_xong sẽ chờ tới hết giờ. Đoạn chờ dài hơn 3 giây được tua nhanh như cho_xong.
            t0 = self.t(); b = self.tim_anh(h['chon'][4:], cho=h.get('toi_da', 120)); t1 = self.t()
            if not b and not h.get('tuy_chon'):
                raise RuntimeError(f"chờ {h.get('toi_da', 120)}s không thấy {h['chon']}")
            if t1 - t0 > 3:
                self.tua.append({'t0': round(t0 + 0.8, 3), 't1': round(t1 - 0.3, 3), 'he_so': int(min(16, max(2, round((t1 - t0) / 3.5))))})
            time.sleep(h.get('cho', 600) / 1000)
        elif l == 'cho_mat':
            # chờ tới khi ảnh mẫu biến mất (ví dụ nút Stop trong khung Claude in Chrome: còn nút là Claude còn làm). Tự tua đoạn dài.
            t0 = self.t(); time.sleep(h.get('dau', 1.5)); han = time.time() + h.get('toi_da', 120)
            while time.time() < han and self.tim_anh(h['chon'][4:], cho=0):
                time.sleep(0.5)
            time.sleep(h.get('on_dinh', 1.5)); t1 = self.t()
            if t1 - t0 > 3:
                self.tua.append({'t0': round(t0 + 0.8, 3), 't1': round(t1 - 0.5, 3), 'he_so': int(min(16, max(2, round((t1 - t0) / 3.5))))})
        elif l == 'che_het':
            # tắt các vùng che "giu" đang mở (ví dụ rời khỏi trang đăng nhập Google có email)
            for z in self.che:
                if z.get('giu'):
                    z['t1'] = self.t() + h.get('tre', 0.1); z.pop('giu')
        elif l == 'che':
            # che một vùng cố định (tọa độ CSS 1280×720), ví dụ danh sách chat cũ khi mở thanh bên
            if 'chon' in h:   # 14/11: che theo ảnh mẫu (trang đổi bố cục, ví dụ dải thông báo lúc có lúc không)
                px, py, pw, ph = self.hop(h['chon']); le = h.get('le', 4)
                x, y, w, hh = px / self.tl - le, py / self.tl - le, pw / self.tl + 2 * le, ph / self.tl + 2 * le
            else:
                x, y, w, hh = h['vung']; y += TD['oy'] / self.tl
            z = {'t0': self.t() - 0.2, 't1': self.t() + h.get('giay', 5), 'x': round(x * self.tl), 'y': round(y * self.tl),
                 'w': round(w * self.tl), 'h': round(hh * self.tl)}
            if h.get('giu'):   # giữ tới lệnh che_het (không biết trước trang riêng tư đứng bao lâu)
                z['giu'] = True; z['t1'] = 1e9
            self.che.append(z)
        else:
            raise ValueError(f'Lệnh lạ: {l}')


def tien_trinh_ho_so(ho_so):
    """Các tiến trình Chrome chính (không --type=) chạy hồ sơ quay. Dùng psutil, KHÔNG dùng Get-CimInstance/WMI (treo máy người dẫn)."""
    import psutil
    ten = Path(ho_so).name.lower(); kq = []
    for p in psutil.process_iter(['name', 'cmdline']):
        try:
            if (p.info['name'] or '').lower() == 'chrome.exe':
                cl = ' '.join(p.info['cmdline'] or []).lower()
                if ten in cl and '--type=' not in cl:
                    kq.append(p.pid)
        except Exception:
            pass
    return kq


def dong_cua_so(hw):
    import ctypes
    ctypes.windll.user32.PostMessageW(ctypes.c_void_p(hw), 0x0010, 0, 0)   # WM_CLOSE: đóng nhẹ đúng một cửa sổ


def dong_chrome(ho_so, hw=None):
    """Cốc Cốc: chỉ đóng cửa sổ quay (hw), không đụng các cửa sổ khác người dẫn đang dùng.
    Chrome hồ sơ quay: đóng nhẹ mọi cửa sổ của tiến trình chạy hồ sơ đó."""
    import ctypes
    u32 = ctypes.windll.user32
    if TD['coccoc']:
        # 14/11: WM_CLOSE cửa sổ nhiều thẻ thì Cốc Cốc hỏi "Bạn đang đóng N thẻ. Bạn có muốn tiếp tục?" và cửa sổ đứng đó.
        # Đóng từng thẻ bằng Ctrl+W tới khi cửa sổ mất hẳn; cuối cùng còn hộp hỏi thì bấm Enter (nút Có, chỉ cho cửa sổ quay).
        if hw:
            from tay_that import Tay
            u32.SetForegroundWindow(ctypes.c_void_p(hw)); time.sleep(0.4)
            ta = Tay({'x': 0, 'y': 0})
            for _ in range(15):
                if not u32.IsWindow(ctypes.c_void_p(hw)):
                    break
                u32.SetForegroundWindow(ctypes.c_void_p(hw)); time.sleep(0.2)
                ta.phim(0x57, giu=(0x11,)); time.sleep(0.7)
            if u32.IsWindow(ctypes.c_void_p(hw)):
                dong_cua_so(hw); time.sleep(1.5)
                if u32.IsWindow(ctypes.c_void_p(hw)):
                    ta.phim(0x0D); time.sleep(1.5)
            print('đã đóng cửa sổ quay' if not u32.IsWindow(ctypes.c_void_p(hw)) else '⚠ cửa sổ quay vẫn còn, người dẫn tự đóng giúp', flush=True)
        return
    ds = set(tien_trinh_ho_so(ho_so))
    if not ds:
        return
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(h, _):
        pid = ctypes.c_ulong(); u32.GetWindowThreadProcessId(ctypes.c_void_p(h), ctypes.byref(pid))
        if pid.value in ds and u32.IsWindowVisible(ctypes.c_void_p(h)):
            dong_cua_so(h)
        return True
    u32.EnumWindows(WNDENUMPROC(cb), 0); time.sleep(3)


def do_truoc(m, kb):
    """Lỗi 49: đo vị trí phần tử trên trang minh họa (file:) mỗi lần mở một trình duyệt ẩn mất 2–3 giây ngay giữa lúc quay,
    làm thao tác dài hơn lời. Đo hết một lượt trước khi bật quay, mỗi trang một lần."""
    can = {}
    url = kb.get('url_dau'); ds_url = []   # Control+W đóng tab thì quay về trang trước; trang đầu cũng đo sẵn (14/11)
    for b in kb['buoc']:
        for h in b.get('lam', []):
            if h['lenh'] == 'goto':
                ds_url.append(url); url = h['url']
            elif h['lenh'] == 'phim' and h.get('phim', '').lower() == 'control+w' and ds_url:
                url = ds_url.pop()
            elif h['lenh'] in ('cho_xong', 'cho_anh', 'cho'):
                continue
            elif url and not url.startswith('https://claude.ai') and isinstance(h.get('chon'), str) and not h['chon'].startswith(('claude:', 'anh:', 'xy:')):
                can.setdefault(url, set()).add(h['chon'])
    if not can:
        return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(channel='chrome')
        for u, ds in can.items():
            pg = br.new_page(viewport={'width': TD['vw'], 'height': TD['vh']}, locale='en-US')
            pg.goto(u, wait_until='domcontentloaded'); pg.wait_for_timeout(2500 if u.startswith('http') else 800)
            for c in ds:
                bb = pg.locator(c).first.bounding_box()
                if bb:
                    m._do[(u, c, 0)] = tuple(round(v * m.tl) for v in (bb['x'], bb['y'], bb['width'], bb['height']))
                    m._do[(u, c, 0)] = (m._do[(u, c, 0)][0], m._do[(u, c, 0)][1] + TD['oy'], m._do[(u, c, 0)][2], m._do[(u, c, 0)][3])
            pg.close()
        br.close()
    print(f'đo sẵn {len(m._do)} phần tử trên {len(can)} trang minh họa')


def chay(bai, tu=None, den=None, dien_tap=False):
    """tu, den: tên đoạn (bước có "doan"). Có thì chỉ quay các đoạn đó vào quay/lai/, rồi ghep_doan.py ghép vào bản cũ
    (lỗi 43 cho chế độ chuột thật, 11/11/2026). dien_tap: chạy thử không quay, xem chung.loc_dien_tap."""
    utf8()
    from chung import loc_dien_tap
    from quay_thao_tac import doan_cua
    ch = cau_hinh(); man = ch['manQuay']; tl = ch.get('tiLe', 1.5)
    bai = Path(bai).resolve(); kb = json.loads((bai / 'kich-ban.json').read_text(encoding='utf-8'))
    from quay_thao_tac import doi_url_tuong_doi
    kb = doi_url_tuong_doi(kb, bai)
    if kb.get('ho_so'):   # 21/11/2026: hồ sơ Chrome riêng của bài (ví dụ hồ sơ sạch chưa đăng nhập để quay trang đăng nhập)
        ch['hoSoTrinhDuyet'] = kb['ho_so']
    dat_trinh_duyet(ch, kb)
    ra = bai / 'quay'; ra.mkdir(exist_ok=True)
    url_dau = kb['url_dau']
    if tu:
        ds = doan_cua(kb); ten = [d[0] for d in ds]
        if tu not in ten or (den and den not in ten):
            sys.exit(f'✘ không có đoạn {tu} / {den}; các đoạn: {", ".join(ten)}')
        i0 = ds[ten.index(tu)][1]; i1 = ds[ten.index(den or ten[-1])][2]
        vao = kb['buoc'][i0].get('vao')
        if vao and vao != '@':
            url_dau = vao
        elif (ra / 'su-kien.json').exists():
            cu = json.loads((ra / 'su-kien.json').read_text(encoding='utf-8')).get('doan', [])
            url_dau = next((d.get('url') for d in cu if d['ten'] == tu and d.get('url')), url_dau)
        kb['buoc'] = kb['buoc'][i0:i1]
        ra = ra / 'lai'; ra.mkdir(exist_ok=True)
        print(f'Quay lại đoạn {tu}{" → " + den if den else " → hết"}: {len(kb["buoc"])} bước, vào {url_dau}', flush=True)
    if dien_tap:
        kb = loc_dien_tap(kb); ra = bai / 'quay' / 'dien-tap'; ra.mkdir(parents=True, exist_ok=True)
        print(f'DIỄN TẬP (không quay, không gửi tin cho Claude): {len(kb["buoc"])} bước', flush=True)
    for b in kb['buoc']:
        b['dai'] = do_dai(bai / b['giong']) if b.get('giong') else b.get('dai', 3)
    dong_bo = ra / 'dong-bo.html'; dong_bo.write_text(TRANG_DONG_BO, encoding='utf-8')
    try:
        hw = mo_cua_so(ch, dong_bo.as_uri(), kb.get('tien_ich', False))
    except Exception as e:
        dong_chrome(ch['hoSoTrinhDuyet']); sys.exit(f'✘ {e}')
    m = MayThat(ch, time.perf_counter()); m.url = dong_bo.as_uri(); m.hw = hw; m.bai = bai
    try:
        do_truoc(m, kb)
    except Exception as e:   # lỗi 53: đo trước hỏng thì cửa sổ quay còn mở, lần chạy sau bị kiem chặn
        dong_chrome(ch['hoSoTrinhDuyet'], hw); sys.exit(f'✘ đo trước trang minh họa lỗi: {e}')
    if TD['coccoc'] and kb.get('phong_truoc'):
        chuan_bi_phong(m, kb['phong_truoc'])
    m.tay.dat(960, 600)
    ff = None
    if not dien_tap:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f"ddagrab=output_idx={man['ddagrab']}:draw_mouse=0:framerate=30",
                               *ma_hoa_quay(), '-movflags', '+frag_keyframe+empty_moov', str(ra / 'tho.mp4')],
                              stdin=subprocess.PIPE)
        time.sleep(1.5)
        if ff.poll() is not None:
            dong_chrome(ch['hoSoTrinhDuyet'], hw); sys.exit('✘ ffmpeg không quay được màn hình')
    m.t0 = time.perf_counter(); m.tay.phim(0x20); t_chop = 0.0   # phím cách: trang đồng bộ chớp hồng
    time.sleep(1.0)
    nk = open(ra / 'nhat-ky.txt', 'w', encoding='utf-8')
    loi_tai = None; doan_ghi = []; hong = []; bo = False; b = {'id': '?'}
    try:
        m.mo(url_dau, kb.get('cho_dau', 5000) / 1000)
        if 'claude.ai' in url_dau and not kb.get('tien_ich'):   # có thanh công cụ thì góc trái là thanh tab, không phải thanh bên
            # lỗi 52: claude.ai nhớ thanh bên đang mở từ lần chạy khô; kịch bản tính theo thanh bên thu, nên cú bấm thanh_ben đầu
            # tiên lại đóng nó và cả bài lệch. Thấy chữ "Claude" ở góc trái (chỉ có khi thanh bên mở) thì đóng trước khi vào bài.
            g = chup(man).convert('L').crop((70, 12, 170, 56))
            if sum(1 for v in g.getdata() if v < 100) > 150:
                print('thanh bên đang mở: đóng trước khi vào bài', flush=True)
                m.di_toi(*CLAUDE_AI['thanh_ben'], 0.4); m.tay.bam(); time.sleep(1.2)
        for b in kb['buoc']:
            if b.get('doan') or (dien_tap and (b.get('lam') or [{}])[0].get('lenh') == 'goto'):
                bo = False
            if bo:
                continue
            bd = m.t()
            if b is kb['buoc'][0] or b.get('doan'):
                doan_ghi.append({'ten': b.get('doan') or (tu or '1'), 'id': b['id'], 't0': bd, 'url': m.url})
            try:
                for h in b.get('lam', []):
                    nk.write(f"{m.t():7.1f} {b['id']} {h['lenh']} {str(h.get('chon') or h.get('url') or '')[:60]}" + chr(10)); nk.flush()
                    m.lam(h)
            except Exception as e:
                if not dien_tap:
                    raise
                hong.append((b['id'], str(e)[:200])); print(f"  ✘ {b['id']}: {e}", flush=True); bo = True   # sang đoạn sau
                continue
            if dien_tap:
                chup(man).save(ra / f"{b['id']}.png")   # ảnh cuối bước: soát chỗ khoanh, che trước khi quay thật
                print(f"  ✔ {b['id']}" + ('  (tới cú gửi tin: bỏ phần sau của đoạn)' if b.get('bo_sau') else ''), flush=True)
                bo = bool(b.get('bo_sau'))
                continue
            tk = sum((z['t1'] - z['t0']) * (1 - 1 / z['he_so']) for z in m.tua if z['t0'] >= bd)
            con = bd + b['dai'] + b.get('nghi', 0.35) - (m.t() - tk)
            if con > 0:
                time.sleep(con)
            tk = sum((z['t1'] - z['t0']) * (1 - 1 / z['he_so']) for z in m.tua if z['t0'] >= bd)
            m.buoc.append({'id': b['id'], 't0': bd, 't1': m.t(), 'giong': b.get('giong'), 'dai_giong': b['dai'],
                           'tran': round(m.t() - bd - tk - b['dai'], 2)})
        time.sleep(0.8)
    except Exception as e:
        # lỗi 43: giữ các bước đã quay xong để chỉ quay lại từ đoạn lỗi
        nk.write(f'LỖI: {e}' + chr(10)); loi_tai = {'buoc': b['id'], 'loi': str(e)[:300]}
    nk.close()
    if ff:
        ff.stdin.write(b'q'); ff.stdin.flush(); ff.wait(timeout=30)
    if TD['coccoc']:   # trả các tên miền đã phóng về 100% trước khi đóng
        try:
            import ctypes
            ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(hw))
            phong_trang(m.tay, ve=True)
            chuan_bi_phong(m, kb.get('phong_truoc', []), ve=True)
        except Exception as e:
            print('⚠ chưa trả được mức phóng về 100%:', e)
    dong_chrome(ch['hoSoTrinhDuyet'], hw)
    if dien_tap:
        if loi_tai:
            hong.append((loi_tai['buoc'], loi_tai['loi']))
        print(f"Diễn tập xong: {len(hong)} bước hỏng" + (': ' + '; '.join(f'{x} ({y[:80]})' for x, y in hong) if hong else ', mọi nút bấm trúng'))
        sys.exit(1 if hong else 0)
    for z in m.che:
        if z.pop('giu', None):
            z['t1'] = m.t()
    for ds_ in (m.khoanh, m.phong):
        for h in ds_:
            for bc in m.buoc:
                if bc['t0'] <= h['t0'] < bc['t1']:
                    h['t1'] = min(h['t1'], bc['t1'] + 0.2)
    sk = {'t_chop': t_chop, 'tiLe': tl, 'che_do': 'tay_that', 'mau_dong_bo': '#FF00FF', 'buoc': m.buoc, 'duong': m.duong,
          'bam': m.bam, 'khoanh': m.khoanh, 'phong': m.phong, 'che': m.che, 'tua': m.tua, 'doan': doan_ghi}
    if loi_tai:
        sk['loi_tai'] = loi_tai
    (ra / 'su-kien.json').write_text(json.dumps(sk, ensure_ascii=False), encoding='utf-8')
    if loi_tai:
        xong = {x['id'] for x in m.buoc}
        dang = next((d[0] for d in doan_cua(kb) if any(kb['buoc'][i]['id'] not in xong for i in range(d[1], d[2]))), '?')
        print(f"✘ Dừng ở bước {loi_tai['buoc']}: {loi_tai['loi']}")
        print(f"  Đã giữ {len(m.buoc)} bước quay xong. Sửa lỗi rồi chạy: chay_bai.py <bài> --tu-doan {dang}  (chỉ quay lại từ đoạn {dang})")
        sys.exit(1)
    print(f"xong (chuột thật): {len(m.buoc)} bước, {len(m.bam)} cú bấm, dài {m.t():.1f}s")
    for b in m.buoc:
        if b['tran'] > 1.0:
            print(f"  ⚠ bước {b['id']} thao tác dài hơn giọng {b['tran']}s")


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('bai'); ap.add_argument('--tu-doan'); ap.add_argument('--den-doan')
    ap.add_argument('--dien-tap', action='store_true')
    a = ap.parse_args()
    chay(a.bai, a.tu_doan, a.den_doan, a.dien_tap)
