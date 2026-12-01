"""Điều khiển bằng chuột, bàn phím thật của Windows trên cửa sổ Chrome bình thường (không chế độ máy điều khiển).

Dùng cho trang có lớp chống máy tự động (claude.ai): trình duyệt chạy y như người dùng, Claude bấm, gõ qua Windows
như người ngồi máy. Gặp trang kiểm tra chống máy tự động thì DỪNG và báo người dẫn, không tìm cách lách.
Tọa độ ở đây là px thật trong màn quay (1920×1080), gốc ở góc trên trái màn quay.
"""
import ctypes, math, subprocess, sys, time
if sys.platform == 'win32':
    from ctypes import wintypes
    u32 = ctypes.windll.user32
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
else:
    u32 = None
    class wintypes:
        LONG = ctypes.c_long; DWORD = ctypes.c_uint32; WORD = ctypes.c_uint16

INPUT_MOUSE, INPUT_KEYBOARD = 0, 1
MOVE, ABS, VDESK = 0x0001, 0x8000, 0x4000
LDOWN, LUP, WHEEL = 0x0002, 0x0004, 0x0800
KEYUP, UNICODE = 0x0002, 0x0004


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD), ('dwFlags', wintypes.DWORD),
                ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD), ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD),
                ('dwExtraInfo', ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [('mi', MOUSEINPUT), ('ki', KEYBDINPUT), ('pad', ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _fields_ = [('type', wintypes.DWORD), ('u', _U)]


def _gui(*ds):
    arr = (INPUT * len(ds))(*ds)
    u32.SendInput(len(ds), arr, ctypes.sizeof(INPUT))


def _chuot(flags, dx=0, dy=0, data=0):
    i = INPUT(type=INPUT_MOUSE); i.u.mi = MOUSEINPUT(dx, dy, data, flags, 0, 0); return i


def _phim(vk=0, scan=0, flags=0):
    i = INPUT(type=INPUT_KEYBOARD); i.u.ki = KEYBDINPUT(vk, scan, flags, 0, 0); return i


class Tay:
    def __init__(self, man):
        self.ox, self.oy = man['x'], man['y']           # góc màn quay trong hệ màn hình Windows
        self.vx, self.vy = u32.GetSystemMetrics(76), u32.GetSystemMetrics(77)
        self.vw, self.vh = u32.GetSystemMetrics(78), u32.GetSystemMetrics(79)
        self.x, self.y = 960.0, 600.0

    def dat(self, x, y):
        sx, sy = self.ox + x, self.oy + y
        nx = round((sx - self.vx) * 65535 / (self.vw - 1)); ny = round((sy - self.vy) * 65535 / (self.vh - 1))
        _gui(_chuot(MOVE | ABS | VDESK, nx, ny)); self.x, self.y = x, y

    def bam(self):
        _gui(_chuot(LDOWN)); time.sleep(0.05); _gui(_chuot(LUP))

    def lan(self, dy_px):
        # một nấc bánh xe = 120; Chrome cuộn khoảng 100 px CSS mỗi nấc
        _gui(_chuot(WHEEL, data=ctypes.c_uint32(int(-dy_px * 1.2)).value))

    def phim(self, vk, giu=()):
        for g in giu:
            _gui(_phim(g))
        _gui(_phim(vk)); time.sleep(0.03); _gui(_phim(vk, flags=KEYUP))
        for g in reversed(giu):
            _gui(_phim(g, flags=KEYUP))

    def go(self, chu, toc=16):
        for c in chu:
            if c == chr(10):
                continue  # Enter là gửi tin, không gõ xuống dòng khi gõ tay
            b = c.encode('utf-16-le')
            for k in range(0, len(b), 2):
                code = b[k] | (b[k + 1] << 8)
                _gui(_phim(0, code, UNICODE), _phim(0, code, UNICODE | KEYUP))
            time.sleep(1.0 / toc)

    def dan(self, chu):
        dat_clipboard(chu)
        self.phim(0x56, giu=(0x11,))  # Ctrl+V

    def enter(self):
        self.phim(0x0D)


def dat_clipboard(chu):
    import os, tempfile
    f = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8'); f.write(chu); f.close()
    try:
        subprocess.run(['powershell', '-NoProfile', '-c', f"Set-Clipboard -Value (Get-Content -Raw -Encoding UTF8 '{f.name}')"], check=True)
    finally:
        os.unlink(f.name)
