"""Sân khấu quay: Chrome hồ sơ riêng, toàn màn hình trên màn quay (cấu hình manQuay).

Chạy riêng để người dẫn đăng nhập các công cụ cần dạy (một lần, Claude không nhập mật khẩu):
  python san_khau.py --dang-nhap [url]
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import cau_hinh, utf8  # noqa: E402


def mo(p, toan_man=True):
    """toan_man: cả màn quay là nội dung trang (không thanh địa chỉ, không taskbar).
    Bài cần thấy giao diện trình duyệt (cài tiện ích...) thì toan_man=False."""
    ch = cau_hinh(); man = ch['manQuay']; ho_so = ch['hoSoTrinhDuyet']; tl = ch.get('tiLe', 1.5)
    os.makedirs(ho_so, exist_ok=True)
    tat_chinh_ta(ho_so)
    ctx = p.chromium.launch_persistent_context(
        ho_so, channel='chrome', headless=False, no_viewport=True,
        # khi phóng giao diện, Chrome tính vị trí và cỡ cửa sổ theo đơn vị đã phóng nên phải chia cho tỉ lệ
        args=[f"--window-position={round(man['x'] / tl)},{round(man['y'] / tl)}", f"--window-size={round(man['w'] / tl)},{round(man['h'] / tl)}",
              '--start-fullscreen' if toan_man else '--start-maximized', '--disable-notifications',
              '--no-first-run', '--no-default-browser-check', '--hide-crash-restore-bubble', f"--force-device-scale-factor={ch.get('tiLe', 1.5)}"],
        ignore_default_args=['--enable-automation', '--no-sandbox'], locale=ch.get('ngonNgu', 'en-US'))
    # dự phòng: ô nhập nào được chọn cũng tắt kiểm chính tả (gạch đỏ dưới chữ tiếng Việt, lỗi 32)
    ctx.add_init_script("document.addEventListener('focusin', e => { try { e.target.spellcheck = false } catch (_) {} }, true)")
    trang = ctx.pages[0] if ctx.pages else ctx.new_page()
    return ctx, trang


def tat_chinh_ta(ho_so):
    """Tắt kiểm chính tả của Chrome trong hồ sơ quay: Chrome kiểm theo tiếng Anh nên gạch đỏ dưới chữ tiếng Việt (lỗi 32)."""
    f = Path(ho_so) / 'Default' / 'Preferences'
    if not f.exists():
        return
    try:
        d = json.loads(f.read_text(encoding='utf-8'))
        if d.get('browser', {}).get('enable_spellchecking') is False and d.get('profile', {}).get('exit_type') == 'Normal'                 and d.get('translate', {}).get('enabled') is False:
            return
        d.setdefault('browser', {})['enable_spellchecking'] = False
        # 11/11/2026: giao diện tiếng Anh mở trang tiếng Việt thì Chrome bật khung "dịch trang" của Google đè lên màn quay
        d.setdefault('translate', {})['enabled'] = False
        # lỗi 44: Chrome bị tắt ngang (dừng quay giữa chừng) thì lần sau hiện "Restore pages?" đè lên màn quay
        d.setdefault('profile', {})['exit_type'] = 'Normal'; d['profile']['exited_cleanly'] = True
        f.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
    except Exception as e:
        print('⚠ không tắt được kiểm chính tả:', e)


def goc_noi_dung(trang):
    """Góc trên trái vùng nội dung trang trong màn quay (px). Toàn màn hình thì phải là 0,0,1920,1080."""
    man = cau_hinh()['manQuay']
    g = trang.evaluate("""() => ({sx: window.screenX, sy: window.screenY, ow: window.outerWidth, oh: window.outerHeight,
                                  iw: window.innerWidth, ih: window.innerHeight, dpr: window.devicePixelRatio})""")
    vien = (g['ow'] - g['iw']) / 2
    k = g['dpr']
    return {'x': round((g['sx'] + vien) * k - man['x']), 'y': round((g['sy'] + (g['oh'] - g['ih']) - vien) * k - man['y']),
            'w': g['iw'], 'h': g['ih'], 'dpr': g['dpr']}


if __name__ == '__main__':
    utf8()
    from playwright.sync_api import sync_playwright
    url = next((a for a in sys.argv[1:] if a.startswith('http')), 'https://claude.ai')
    with sync_playwright() as p:
        ctx, trang = mo(p, toan_man='--dang-nhap' not in sys.argv)
        trang.goto(url)
        print(json.dumps(goc_noi_dung(trang), ensure_ascii=False))
        if '--dang-nhap' in sys.argv:
            print('Đăng nhập xong thì đóng cửa sổ Chrome.')
            trang.wait_for_event('close', timeout=0)
        ctx.close()
