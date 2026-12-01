"""Quay màn hình theo kịch bản thao tác, khớp độ dài giọng từng bước ("giọng trước, thao tác sau").

  python quay_thao_tac.py <thư mục bài>

Đọc <bài>/kich-ban.json:
{
  "url_dau": "https://...",
  "truoc": [ ...thao tác chạy trước khi bật quay, cùng cú pháp... ],
  "buoc": [
    {"id": "b1", "giong": "giong/b1.mp3", "lam": [
        {"lenh": "goto", "url": "https://..."},
        {"lenh": "di", "chon": "text=Pro", "giay": 0.9},          # di chuột tới phần tử (Playwright selector) hoặc "xy": [x, y]
        {"lenh": "bam", "chon": "text=Team & Enterprise"},
        {"lenh": "go", "chon": "textarea", "chu": "...", "toc": 14},  # gõ chữ, ký tự/giây; "xoa": true chọn hết rồi gõ đè
        # "chon": "khung:<selector>" tìm phần tử trong khung trang con (Artifact của claude.ai)
        {"lenh": "cuon", "dy": 600, "giay": 1.2},
        {"lenh": "khoanh", "chon": "...", "ghi": "nhãn", "giay": 3},   # khung chú thích vẽ ở bước dựng
        {"lenh": "phong", "chon": "...", "he_so": 1.6, "giay": 4},     # phóng to ở bước dựng
        {"lenh": "che", "chon": "..."},                                # làm mờ thêm một vùng (ngoài phần máy tự dò); "vung" + "giay" che vùng cố định
        {"lenh": "che", "chu_trong": "main a[href*='/project/'] span.truncate", "tru": ["How to use Claude"], "giay": 60},  # che đúng chữ riêng tư, giữ phần còn lại
        {"lenh": "che_het"},                                           # dừng mọi vùng che cố định đang chạy
        # "bam" thêm "het_che_khi_doi_trang": true: bấm xong chờ trang chuyển hẳn rồi mới dừng các vùng che (che "giay" đặt dư, ví dụ 60)
        {"lenh": "dan", "chon": "div[contenteditable]", "chu": "..."}, # dán cả đoạn dài vào ô (không gõ từng chữ)
        {"lenh": "cho_xong", "chon": "main", "toi_da": 150},          # chờ trang ngừng thay đổi (Claude trả lời xong), tua nhanh đoạn chờ
        {"lenh": "cho", "giay": 1.5},
        {"lenh": "gui_file", "file": "tai-lieu/x.xlsx", "qua": "[role=menuitem]:has-text(\"Files\")"}  # "qua": bấm mục mở hộp chọn file
        # thêm "tuy_chon": true vào thao tác nào cũng được: không tìm thấy phần tử thì bỏ qua thay vì dừng quay
    ]}
  ]
}
Ra: <bài>/quay/tho.mp4 (màn quay, không con trỏ), <bài>/quay/su-kien.json (đường chuột, cú bấm, khoanh, phóng, che, mốc bước).
Con trỏ, gợn bấm, phóng to, chú thích, che mờ vẽ ở bước dựng nên luôn mượt và đổi được mà không quay lại.
Máy tự dò chữ trên trang sau mỗi thao tác: email, số điện thoại, key (sk-..., ghp_..., AIza...) đều được ghi vị trí để che.
"""
import json, math, os, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import cau_hinh, do_dai, utf8, ma_hoa_quay  # noqa: E402
from san_khau import mo, goc_noi_dung  # noqa: E402

CSS_SACH = "::-webkit-scrollbar{display:none!important} html{scrollbar-width:none!important}"
MAU_DONG_BO = '#FF00FF'
# Dò chữ nhạy cảm trong trang, trả về hộp bao (tọa độ màn hình) của từng nút chữ khớp mẫu
JS_DO = r"""() => {
  const mau = [/[\w.+-]+@[\w-]+\.[\w.-]+/, /(?:\+?84|0)(?:[\s.]?\d){9,10}/, /\b(?:sk-(?:ant-)?[\w-]{12,}|ghp_\w{20,}|AIza[\w-]{20,}|xox[bp]-[\w-]{10,})/];
  const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) {
    const s = n.textContent; if (!s || s.length < 6) continue;
    if (!mau.some(m => m.test(s))) continue;
    const r = document.createRange(); r.selectNodeContents(n); const b = r.getBoundingClientRect();
    if (b.width < 2 || b.bottom < 0 || b.top > innerHeight) continue;
    out.push([Math.round(b.x - 6), Math.round(b.y - 4), Math.round(b.width + 12), Math.round(b.height + 8)]);
  }
  for (const el of document.querySelectorAll('input[type=password], input[type=email]')) {
    const b = el.getBoundingClientRect(); if (b.width > 2 && b.bottom > 0 && b.top < innerHeight) out.push([b.x, b.y, b.width, b.height].map(Math.round));
  }
  return out.slice(0, 40);
}"""


JS_DANG_TRA_LOI = r"""() => [...document.querySelectorAll('button')].some(b => /^stop/i.test(b.getAttribute('aria-label') || '') && b.offsetParent)
  || document.querySelectorAll('[data-is-streaming="true"]').length > 0"""


JS_CHE_CHU = r"""([sel, tru, chi]) => [...document.querySelectorAll(sel)].filter(e => {
    if (!e.offsetParent || tru.includes(e.textContent.trim())) return false;
    if (chi.length && (!chi.some(c => e.textContent.includes(c)) || [...e.children].some(k => chi.some(c => k.textContent.includes(c))))) return false;
    const b = e.getBoundingClientRect(); if (b.width < 2 || b.bottom < 0 || b.top > innerHeight) return false;
    const c = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
    return !(c && c.closest('[role=dialog]') && !c.closest('[role=dialog]').contains(e)); })
  .map(e => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })"""


def doi_url_tuong_doi(kb, bai):
    """url "minh-hoa/x.html" (tương đối, không có ://) -> đường-dẫn-tệp-cục-bộ tuyệt đối trong thư mục bài: kịch bản chép sang máy khác vẫn chạy."""
    def doi(u):
        return (bai / u).resolve().as_uri() if isinstance(u, str) and u and '://' not in u and u != '@' else u
    for b in kb.get('buoc', []):
        for h in b.get('lam', []):
            if 'url' in h:
                h['url'] = doi(h['url'])
        if 'vao' in b:
            b['vao'] = doi(b['vao'])
    for h in kb.get('truoc', []):
        if isinstance(h, dict) and 'url' in h:
            h['url'] = doi(h['url'])
    if kb.get('url_dau'):
        kb['url_dau'] = doi(kb['url_dau'])
    return kb


def cho_xac_minh(tr, chon, giay=30):
    """Chờ phần tử hiện ra. Nếu trang đang ở bước kiểm tra chống máy tự động thì Claude KHÔNG tự lách:
    kêu bíp, chờ người dẫn tự bấm xác minh trong cửa sổ quay (tối đa 3 phút)."""
    try:
        tr.locator(chon).first.wait_for(timeout=giay * 1000); return
    except Exception:
        pass
    if 'verif' in tr.content().lower() or 'cloudflare' in tr.content().lower():
        print('⚠ Trang kiểm tra chống máy tự động: chờ người dẫn tự bấm xác minh trong cửa sổ quay (3 phút)...', flush=True)
        try:
            winsound = __import__('winsound') if sys.platform == 'win32' else None; winsound.MessageBeep()
        except Exception:
            pass
        tr.locator(chon).first.wait_for(timeout=180000); return
    raise RuntimeError(f'Không thấy {chon}')


class May:
    def __init__(self, trang, t0):
        self.tr = trang; self.t0 = t0
        self.x, self.y = 640.0, 400.0
        self.duong = []; self.bam = []; self.khoanh = []; self.phong = []; self.buoc = []
        self.che = []; self._che_mo = {}; self.tua = []

    def do_che(self, them=()):
        """Ghi lại vùng nhạy cảm đang hiện; vùng mất đi thì đóng khoảng thời gian của nó."""
        try:
            hien = {tuple(h) for h in self.tr.evaluate(JS_DO)}
        except Exception:
            return
        hien |= {tuple(h) for h in them}
        t = self.t()
        for h in list(self._che_mo):
            if h not in hien:
                self.che.append({'t0': self._che_mo.pop(h), 't1': t + 0.3, 'x': h[0], 'y': h[1], 'w': h[2], 'h': h[3]})
        for h in hien:
            self._che_mo.setdefault(h, max(0.0, t - 0.5))

    def dong_che(self):
        t = self.t()
        for h, t0 in self._che_mo.items():
            self.che.append({'t0': t0, 't1': t + 1, 'x': h[0], 'y': h[1], 'w': h[2], 'h': h[3]})
        self._che_mo = {}

    def t(self):
        return round(time.perf_counter() - self.t0, 3)

    def hop(self, chon):
        if chon.startswith('claude:'):   # nút giao diện Claude đo sẵn (px thật) → đổi về px CSS
            from quay_tay_that import CLAUDE_AI
            v = CLAUDE_AI[chon[7:]]; tl = self.tr.evaluate('devicePixelRatio')
            v = v if len(v) == 4 else (v[0] - 14, v[1] - 14, 28, 28)
            return {'x': v[0] / tl, 'y': v[1] / tl, 'width': v[2] / tl, 'height': v[3] / tl}
        if chon.startswith('khung:'):     # phần tử nằm trong khung trang con (Artifact, trang nhúng): tìm qua mọi khung
            ch = chon[6:]; han = time.time() + 15
            while time.time() < han:
                for f in self.tr.frames:
                    if f == self.tr.main_frame:   # chỉ tìm trong khung con: trang chính cũng có ô nhập, nút trùng tên
                        continue
                    try:
                        el = f.locator(ch).first
                        if el.count() and el.is_visible():
                            b = el.bounding_box(timeout=3000)
                            if b:
                                return b
                    except Exception:
                        pass
                time.sleep(0.5)
            raise RuntimeError(f'Không thấy phần tử trong khung con: {ch}')
        el = self.tr.locator(chon).first
        el.scroll_into_view_if_needed(timeout=8000)
        b = el.bounding_box(timeout=8000)
        if not b:
            raise RuntimeError(f'Không thấy phần tử: {chon}')
        return b

    def di_toi(self, x, y, giay=None):
        x0, y0 = self.x, self.y
        kc = math.hypot(x - x0, y - y0)
        giay = giay or min(1.1, max(0.35, kc / 1400))
        # đường cong nhẹ như tay người
        cx = (x0 + x) / 2 + (y - y0) * 0.12; cy = (y0 + y) / 2 - (x - x0) * 0.12
        n = max(2, int(giay * 60)); bd = time.perf_counter()
        for i in range(1, n + 1):
            u = i / n; e = u * u * (3 - 2 * u)
            px = (1 - e) ** 2 * x0 + 2 * (1 - e) * e * cx + e * e * x
            py = (1 - e) ** 2 * y0 + 2 * (1 - e) * e * cy + e * e * y
            self.tr.mouse.move(px, py)
            self.duong.append([self.t(), round(px, 1), round(py, 1)])
            con = bd + giay * i / n - time.perf_counter()
            if con > 0:
                time.sleep(con)
        self.x, self.y = x, y

    def che_chu(self, h, t0=None):
        """Che đúng chữ riêng tư theo selector; nhớ lại để tính lại vị trí khi thanh bên đóng mở (lỗi 40)."""
        hop = self.tr.evaluate(JS_CHE_CHU, [h['chu_trong'], h.get('tru', []), h.get('chi', [])])
        bd = t0 if t0 is not None else ((getattr(self, 'lan_goto', self.t()) if h.get('tu_goto') else getattr(self, 'lan_bam', self.t()) if h.get('tu_bam') else self.t()) - 0.2)
        moi = []
        for x, y, w, hh in hop:
            z = {'t0': bd, 't1': self.t() + h.get('giay', 60), 'x': round(x - 6), 'y': round(y - 4), 'w': round(w + 12), 'h': round(hh + 8)}
            self.che.append(z); moi.append(z)
        if not hop and not h.get('tuy_chon') and t0 is None:
            raise RuntimeError(f"che chu_trong không thấy phần tử nào: {h['chu_trong']}")
        self.che_dong = [c for c in getattr(self, 'che_dong', []) if c[0] is not h] + [(h, moi)]

    def tinh_lai_che(self, t_bam):
        """Bố cục vừa đổi (đóng mở thanh bên): giữ vùng cũ thêm 0,3 giây, thêm vùng theo vị trí mới tính từ lúc bấm."""
        time.sleep(0.7)
        cu = getattr(self, 'che_dong', [])
        for h, ds in cu:
            for z in ds:
                if z['t1'] > self.t():
                    z['t1'] = self.t() + 0.3
        for h, _ in cu:
            self.che_chu(h, t0=t_bam - 0.1)

    def lam(self, h):
        if h.get('tuy_chon'):  # thao tác không bắt buộc: trang không có phần tử đó (Claude trả lời khác lần trước) thì bỏ qua
            try:
                return self._lam(dict(h, tuy_chon=False))
            except Exception:
                return
        return self._lam(h)

    def _lam(self, h):
        l = h['lenh']
        if l == 'goto':
            self.lan_goto = self.t()   # mốc mở trang: vùng che "tu_goto" tính từ đây, để chữ riêng tư không lộ lúc trang vừa hiện
            for lan in range(2):  # trang ứng dụng (claude.ai) có lúc tải chậm: chờ tới khi bắt đầu nhận trang, thử lại một lần
                try:
                    self.tr.goto(h['url'], wait_until='commit', timeout=60000); break
                except Exception:
                    if lan:
                        raise
            self.tr.wait_for_timeout(h.get('cho', 1500))
            if h.get('cho_thay'):
                cho_xac_minh(self.tr, h['cho_thay'])
        elif l == 'di':
            if 'xy' in h:
                self.di_toi(*h['xy'], h.get('giay'))
            else:
                b = self.hop(h['chon']); self.di_toi(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, h.get('giay'))
        elif l == 'bam':
            if 'chon' in h:
                b = self.hop(h['chon']); self.di_toi(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, h.get('giay'))
            self.tr.wait_for_timeout(120)
            self.bam.append({'t': self.t(), 'x': round(self.x), 'y': round(self.y)})
            dia_chi = lambda: self.tr.evaluate('location.href')   # lỗi 39: tr.url có lúc không cập nhật khi trang đổi kiểu SPA
            url0 = dia_chi()
            self.lan_bam = self.t()   # mốc bấm: vùng che "tu_bam" tính từ đây (trang mới hiện chữ riêng tư ngay sau cú bấm)
            self.tr.mouse.click(self.x, self.y)
            if h.get('het_che_khi_doi_trang'):   # lỗi 35: vùng che cố định phải kéo tới đúng lúc trang chuyển, đoán giờ thì lọt khung
                # lỗi 39: có trang đổi nội dung mà địa chỉ chưa đổi kịp → chờ thêm phần tử của trang mới ("het_che_khi_thay")
                han = time.time() + 15; moi = h.get('het_che_khi_thay')
                while time.time() < han:
                    try:
                        if dia_chi() != url0:
                            break
                    except Exception:
                        pass
                    if moi:
                        try:
                            if self.tr.locator(moi).first.is_visible():
                                break
                        except Exception:
                            pass
                    time.sleep(0.05)
                else:
                    print('⚠ bấm xong 15 giây chưa thấy trang chuyển:', h.get('chon'))
                time.sleep(0.1)
                for z in self.che:
                    if z['t1'] > self.t() or z.get('cho_doi_trang'):
                        z['t1'] = self.t()
            if h.get('sau_thay'):   # lỗi 42: bấm trượt nút mà vẫn quay tiếp thì video nói sai; phải thấy kết quả mới đi tiếp
                try:
                    self.tr.locator(h['sau_thay']).first.wait_for(state='visible', timeout=h.get('sau_thay_giay', 12) * 1000)
                except Exception:
                    raise RuntimeError(f"bấm {h.get('chon')} xong không thấy {h['sau_thay']}: dừng quay để khỏi ra video nói sai (lỗi 42)")
            if h.get('sau_mat'):    # phải thấy phần tử này biến mất (ví dụ nút Update hết hiện sau khi bấm trúng)
                han = time.time() + h.get('sau_thay_giay', 12)
                while time.time() < han and self.tr.locator(h['sau_mat']).count():
                    time.sleep(0.2)
                if self.tr.locator(h['sau_mat']).count():
                    raise RuntimeError(f"bấm {h.get('chon')} xong {h['sau_mat']} vẫn còn: bấm trượt, dừng quay (lỗi 42)")
            if h.get('chon') == 'claude:thanh_ben' and getattr(self, 'che_dong', None):
                self.tinh_lai_che(self.lan_bam)
            self.tr.wait_for_timeout(h.get('cho', 600))
        elif l == 'go':
            if 'chon' in h:
                b = self.hop(h['chon']); self.di_toi(b['x'] + 30, b['y'] + b['height'] / 2)
                self.bam.append({'t': self.t(), 'x': round(self.x), 'y': round(self.y)})
                self.tr.mouse.click(self.x, self.y)
            if h.get('xoa'):   # ô đang có sẵn giá trị (ví dụ số 0): chọn hết rồi gõ đè
                self.tr.keyboard.press('Control+A'); self.tr.wait_for_timeout(150)
            self.tr.keyboard.type(h['chu'], delay=1000 / h.get('toc', 14))
        elif l == 'cuon':
            dy = h['dy']; giay = h.get('giay', 1.0); n = max(1, int(giay * 30))
            for i in range(n):
                self.tr.mouse.wheel(0, dy / n); time.sleep(giay / n)
            self.tr.wait_for_timeout(300)
        elif l in ('khoanh', 'phong'):
            if 'vung' in h:   # vùng cố định CSS 1280×720, ví dụ khung xem file bên phải
                x, y, w, hh = h['vung']; b = {'x': x, 'y': y, 'width': w, 'height': hh}
            else:
                b = self.hop(h['chon'])
            dem = h.get('le', 10)
            muc = {'t0': self.t(), 't1': self.t() + h.get('giay', 3), 'x': round(b['x'] - dem), 'y': round(b['y'] - dem),
                   'w': round(b['width'] + 2 * dem), 'h': round(b['height'] + 2 * dem)}
            if l == 'khoanh':
                muc['ghi'] = h.get('ghi', ''); self.khoanh.append(muc)
            else:
                muc['he_so'] = h.get('he_so', 1.6); self.phong.append(muc)
            if h.get('doi', False):
                time.sleep(h.get('giay', 3))
        elif l == 'dan':
            b = self.hop(h['chon']); self.di_toi(b['x'] + min(80, b['width'] / 2), b['y'] + b['height'] / 2)
            self.bam.append({'t': self.t(), 'x': round(self.x), 'y': round(self.y)})
            self.tr.mouse.click(self.x, self.y); self.tr.wait_for_timeout(250)
            self.tr.keyboard.insert_text(h['chu']); self.tr.wait_for_timeout(h.get('cho', 500))
        elif l == 'cho_xong':
            # đợi nội dung vùng chọn ngừng thay đổi trong `on_dinh` giây; đoạn chờ được tua nhanh khi dựng
            t0 = self.t(); time.sleep(h.get('dau', 1.5))
            vung = h.get('chon', 'body'); on_dinh = h.get('on_dinh', 3.0); toi_da = h.get('toi_da', 150)
            truoc, tu = None, time.perf_counter()
            while time.perf_counter() - tu < toi_da:
                try:
                    n = self.tr.locator(vung).first.inner_text(timeout=3000)
                except Exception:
                    n = None
                # lỗi 34: lúc Claude "Thinking" chữ trên trang đứng yên vài giây, chỉ đo chữ thì tưởng đã xong;
                # còn nút dừng (Stop response) đang hiện là AI vẫn đang trả lời
                try:
                    dang_tra_loi = self.tr.evaluate(JS_DANG_TRA_LOI)
                except Exception:
                    dang_tra_loi = False
                if dang_tra_loi:
                    truoc, lan_cuoi = None, time.perf_counter()
                elif n == truoc and n is not None:
                    if time.perf_counter() - lan_cuoi >= on_dinh:
                        break
                else:
                    truoc, lan_cuoi = n, time.perf_counter()
                self.do_che(); time.sleep(0.5)
            t1 = self.t() - on_dinh + 0.5
            dai = t1 - t0
            if dai > 3:
                self.tua.append({'t0': round(t0 + 0.8, 3), 't1': round(t1, 3), 'he_so': int(min(16, max(2, round(dai / 3.5))))})
        elif l == 'che':
            if 'chu_trong' in h:   # che ĐÚNG CHỮ riêng tư (tên dự án, tên chat...), giữ mục "tru"; "chi": chỉ phần tử chứa các chữ này
                self.che_chu(h)   # luật người dẫn 10/11/2026: chỉ che phần chính, còn lại để hiện
            elif 'vung' in h:   # vùng cố định CSS, ví dụ danh sách chat cũ trong thanh bên
                x, y, w, hh = h['vung']
                self.che.append({'t0': self.t() - 0.2, 't1': self.t() + h.get('giay', 5), 'x': x, 'y': y, 'w': w, 'h': hh})
            else:
                b = self.hop(h['chon']); self.do_che([(round(b['x']), round(b['y']), round(b['width']), round(b['height']))])
        elif l == 'che_het':     # kết thúc ngay mọi vùng che cố định đang chạy (ví dụ hộp thoại vừa mở đè lên vùng đang che)
            # lỗi 40: chỉ che_het khi đã RỜI trang có chữ riêng tư; đang ở trang đó mà che_het là lộ chữ
            self.che_dong = []
            for z in self.che:
                if z['t1'] > self.t():
                    z['t1'] = self.t()
        elif l == 'gui_file':    # đính kèm file (đường dẫn tính từ thư mục bài) vào ô nhập, không mở hộp chọn file của Windows
            if 'qua' in h:       # bấm mục menu mở hộp chọn file (ví dụ "Files" trong Upload from device của Projects), bắt hộp chọn rồi đưa file vào
                b = self.hop(h['qua']); self.di_toi(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, h.get('giay'))
                self.bam.append({'t': self.t(), 'x': round(self.x), 'y': round(self.y)})
                with self.tr.expect_file_chooser(timeout=15000) as fc:
                    self.tr.mouse.click(self.x, self.y)
                fc.value.set_files(str(self.bai / h['file']))
            else:
                self.tr.locator('input[type=file]').first.set_input_files(str(self.bai / h['file']))
            time.sleep(h.get('cho', 2500) / 1000)
        elif l == 'phim':        # bấm một phím, ví dụ Escape để đóng menu
            self.tr.keyboard.press(h['phim']); time.sleep(h.get('cho', 400) / 1000)
        elif l == 'phim_cuon':   # mỗi lần 40 px CSS
            n = h['lan']
            for _ in range(abs(n)):
                self.tr.keyboard.press('ArrowDown' if n > 0 else 'ArrowUp'); time.sleep(h.get('giay', 1.0) / abs(n))
            time.sleep(0.4)
        elif l == 'cho':
            time.sleep(h['giay'])
        else:
            raise ValueError(f'Lệnh lạ: {l}')
        if l != 'che':
            self.do_che()


def doan_cua(kb):
    """Chia bài thành đoạn: bước nào có "doan" là đầu một đoạn mới. Trả về [(tên, chỉ số đầu, chỉ số cuối + 1)]."""
    dau = [i for i, b in enumerate(kb['buoc']) if i == 0 or b.get('doan')]
    return [(kb['buoc'][i].get('doan') or '1', i, (dau + [len(kb['buoc'])])[j + 1]) for j, i in enumerate(dau)]


def chay(bai, tu=None, den=None, dien_tap=False):
    """tu, den: tên đoạn. Không có thì quay cả bài. Có thì chỉ quay các đoạn từ `tu` tới `den` vào quay/lai/,
    rồi ghep_doan.py ghép vào bản quay cũ (người dẫn 10/11/2026: lỗi ở đoạn nào quay lại đoạn đó, không quay lại từ đầu)."""
    utf8()
    man = cau_hinh()['manQuay']
    bai = Path(bai).resolve()
    kb = json.loads((bai / 'kich-ban.json').read_text(encoding='utf-8'))
    kb = doi_url_tuong_doi(kb, bai)
    ra = bai / 'quay'; ra.mkdir(exist_ok=True)
    ds_doan = doan_cua(kb)
    url_vao = None
    if tu:
        ten = [d[0] for d in ds_doan]
        if tu not in ten or (den and den not in ten):
            sys.exit(f'✘ không có đoạn {tu} / {den}; các đoạn: {", ".join(ten)}')
        i0 = ds_doan[ten.index(tu)][1]; i1 = ds_doan[ten.index(den or ten[-1])][2]
        vao = kb['buoc'][i0].get('vao')
        if vao == '@' or not vao:   # vào lại đúng trang lúc đoạn này bắt đầu ở bản quay cũ
            cu = ra / 'su-kien.json'
            if cu.exists():
                url_vao = next((d.get('url') for d in json.loads(cu.read_text(encoding='utf-8')).get('doan', []) if d['ten'] == tu), None)
        else:
            url_vao = vao
        kb['buoc'] = kb['buoc'][i0:i1]
        ra = ra / 'lai'; ra.mkdir(exist_ok=True)
        print(f'Quay lại đoạn {tu}{" → " + den if den else " → hết"}: {len(kb["buoc"])} bước, vào {url_vao or "(trang đầu)"}')
    if dien_tap:   # chạy thử không quay, không gửi tin cho Claude (chung.loc_dien_tap)
        from chung import loc_dien_tap
        kb = loc_dien_tap(kb); ra = bai / 'quay' / 'dien-tap'; ra.mkdir(parents=True, exist_ok=True)
        print(f'DIỄN TẬP (không quay, không gửi tin cho Claude): {len(kb["buoc"])} bước', flush=True)
    for b in kb['buoc']:
        b['dai'] = do_dai(bai / b['giong']) if b.get('giong') else b.get('dai', 3)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx, tr = mo(p, toan_man=kb.get('toan_man', True))
        ctx.add_init_script(f"addEventListener('DOMContentLoaded',()=>{{const s=document.createElement('style');s.textContent={json.dumps(CSS_SACH)};document.head.appendChild(s)}})")
        dau = url_vao if (tu and url_vao) else kb['url_dau']   # quay lại một đoạn: vào thẳng trang của đoạn, không mở trang đầu bài
        tr.goto(dau, wait_until='domcontentloaded'); tr.wait_for_timeout(kb.get('cho_dau', 4500))  # chờ thông báo toàn màn hình tắt
        if 'claude.ai' in dau:
            cho_xac_minh(tr, '[data-testid="chat-input"]')
        tr.add_style_tag(content=CSS_SACH)
        tr.mouse.move(640, 400)
        # thao tác chuẩn bị trước khi bật quay (thu gọn thanh bên, đóng thông báo...)
        m0 = May(tr, time.perf_counter())
        truoc = kb.get('truoc', []) if not tu else []   # quay lại một đoạn: đã vào thẳng trang của đoạn ở trên
        for h in truoc:
            try:
                m0.lam(h)
            except Exception as e:
                print('⚠ bước chuẩn bị lỗi:', h, e)
        tr.mouse.move(640, 400)
        goc = goc_noi_dung(tr)
        if round(goc['w'] * goc['dpr']) != 1920 or round(goc['h'] * goc['dpr']) != 1080:  # vị trí x, y khi phóng không tin được, chỉ kiểm cỡ
            print('⚠ vùng trang không phủ đủ màn quay:', goc)
        ff = None if dien_tap else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f"ddagrab=output_idx={man['ddagrab']}:draw_mouse=0:framerate=30",
                               *ma_hoa_quay(), '-movflags', '+frag_keyframe+empty_moov', str(ra / 'tho.mp4')],
                              stdin=subprocess.PIPE)
        time.sleep(0 if dien_tap else 1.5)
        if ff and ff.poll() is not None:
            ctx.close(); sys.exit('✘ ffmpeg không quay được màn hình')
        t0 = time.perf_counter()
        # khung chớp hồng để khớp giờ: chờ trình duyệt vẽ xong (2 lần requestAnimationFrame) rồi mới ghi giờ, giữ 0,8 giây
        # (lỗi 30: giữ 0,4 giây có lần máy quay không bắt được, bước dựng dừng)
        tr.evaluate(f"""()=>new Promise(r=>{{const d=document.createElement('div');d.id='__dongbo';d.style.cssText='position:fixed;inset:0;z-index:2147483647;background:{MAU_DONG_BO}';document.body.appendChild(d);requestAnimationFrame(()=>requestAnimationFrame(()=>r()));setTimeout(()=>d.remove(),800)}})""")
        t_chop = time.perf_counter() - t0
        time.sleep(0.4)
        time.sleep(0.8)
        m = May(tr, t0); m.bai = bai
        m.do_che()
        nk = open(ra / 'nhat-ky.txt', 'w', encoding='utf-8')
        doan_ghi = []
        loi_tai = None; hong = []; bo = False
        try:
          for b in kb['buoc']:
            if b.get('doan') or (dien_tap and (b.get('lam') or [{}])[0].get('lenh') == 'goto'):
                bo = False
            if bo:
                continue
            bd = m.t()
            if b is kb['buoc'][0] or b.get('doan'):
                doan_ghi.append({'ten': b.get('doan') or (tu or '1'), 'id': b['id'], 't0': bd, 'url': tr.url})
            try:
                for h in b.get('lam', []):
                    nk.write(f"{m.t():7.1f} {b['id']} {h['lenh']} {str(h.get('chon') or h.get('url') or '')[:60]}" + chr(10)); nk.flush()
                    m.lam(h)
            except Exception as e:
                if not dien_tap:
                    raise
                hong.append((b['id'], str(e)[:200])); print(f"  ✘ {b['id']}: {str(e)[:200]}", flush=True); bo = True   # sang đoạn sau
                continue
            if dien_tap:
                print(f"  ✔ {b['id']}" + ('  (tới cú gửi tin: bỏ phần sau của đoạn)' if b.get('bo_sau') else ''), flush=True)
                bo = bool(b.get('bo_sau'))
                continue
            tiet_kiem = sum((z['t1'] - z['t0']) * (1 - 1 / z['he_so']) for z in m.tua if z['t0'] >= bd)
            con = bd + b['dai'] + b.get('nghi', 0.35) - (m.t() - tiet_kiem)
            if con > 0:
                time.sleep(con)
            tiet_kiem = sum((z['t1'] - z['t0']) * (1 - 1 / z['he_so']) for z in m.tua if z['t0'] >= bd)
            m.buoc.append({'id': b['id'], 't0': bd, 't1': m.t(), 'giong': b.get('giong'), 'dai_giong': b['dai'],
                           'tran': round(m.t() - bd - tiet_kiem - b['dai'], 2)})
          time.sleep(0.8)
        except Exception as e:
            # lỗi 43: giữ phần đã quay (các bước xong trọn) để chỉ quay lại từ đoạn lỗi
            nk.write(f'LỖI: {e}' + chr(10))
            loi_tai = {'buoc': b['id'], 'loi': str(e)[:300]}
        nk.close()
        m.dong_che()
        if ff:
            ff.stdin.write(b'q'); ff.stdin.flush(); ff.wait(timeout=30)
        ctx.close()
    if dien_tap:
        if loi_tai:
            hong.append((loi_tai['buoc'], loi_tai['loi']))
        print(f"Diễn tập xong: {len(hong)} bước hỏng" + (': ' + '; '.join(f'{x} ({y[:80]})' for x, y in hong) if hong else ', mọi nút bấm trúng'))
        sys.exit(1 if hong else 0)
    # khung khoanh, phóng không được kéo sang bước sau (trang có thể đã đổi)
    for ds in (m.khoanh, m.phong):
        for h in ds:
            for bc in m.buoc:
                if bc['t0'] <= h['t0'] < bc['t1']:
                    h['t1'] = min(h['t1'], bc['t1'] + 0.2)
    # tọa độ trong trang là px CSS; khung quay là px thật = CSS × tỉ lệ phóng
    k = goc['dpr']
    m.duong = [[t, round(x * k, 1), round(y * k, 1)] for t, x, y in m.duong]
    for b in m.bam:
        b['x'] = round(b['x'] * k); b['y'] = round(b['y'] * k)
    for ds in (m.khoanh, m.phong, m.che):
        for h in ds:
            for f in ('x', 'y', 'w', 'h'):
                h[f] = round(h[f] * k)
    sk = {'t_chop': round(t_chop, 3), 'tiLe': k, 'mau_dong_bo': MAU_DONG_BO, 'buoc': m.buoc, 'duong': m.duong, 'bam': m.bam,
          'khoanh': m.khoanh, 'phong': m.phong, 'che': m.che, 'tua': m.tua, 'doan': doan_ghi}
    if loi_tai:
        sk['loi_tai'] = loi_tai
    (ra / 'su-kien.json').write_text(json.dumps(sk, ensure_ascii=False), encoding='utf-8')
    if loi_tai:
        xong = {x['id'] for x in m.buoc}
        dang = next((d[0] for d in doan_cua(kb) if any(kb['buoc'][i]['id'] not in xong for i in range(d[1], d[2]))), '?')
        print(f"✘ Dừng ở bước {loi_tai['buoc']}: {loi_tai['loi']}")
        print(f"  Đã giữ {len(m.buoc)} bước quay xong. Sửa lỗi rồi chạy: chay_bai.py <bài> --tu-doan {dang}  (chỉ quay lại từ đoạn {dang})")
        sys.exit(1)
    tran = [b for b in m.buoc if b['tran'] > 1.0]
    print(f"xong: {len(m.buoc)} bước, {len(m.bam)} cú bấm, {len(m.che)} vùng che, dài {m.t():.1f}s")
    for b in tran:
        print(f"  ⚠ bước {b['id']} thao tác dài hơn giọng {b['tran']}s, sẽ có khoảng lặng")


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('bai'); ap.add_argument('--tu-doan'); ap.add_argument('--den-doan')
    ap.add_argument('--dien-tap', action='store_true')
    a = ap.parse_args()
    chay(a.bai, a.tu_doan, a.den_doan, a.dien_tap)
