"""An toàn dữ liệu học viên khi cài, cập nhật, dọn bản cũ (25/11/2026, xem docs/KE_HOACH_CAI_CAP_NHAT_AN_TOAN.md).

- SaoLuu: nhớ dấu vân tay mọi tệp của kho đã cài (<Xưởng>/.dau-van-tay.json). Trước khi thay một tệp của kho:
  học viên đã sửa (khác vân tay) hoặc chưa có vân tay (bản cài trước 0.2.7) thì cất bản đang có vào <Xưởng>/.sao-luu/<giờ>/.
- vao_thung_rac: dọn = chuyển vào Thùng rác (Windows Recycle Bin, Mac Trash), không xóa hẳn.
- do_ban_cu / don_ban_cu: dò dấu vết bộ cài cũ ngày 24/11 (chỉ đọc), và khi học viên đã OK thì cứu đồ học viên
  vào Xưởng, kiểm đủ, rồi mới đưa phần của bộ cài cũ vào Thùng rác.

Biến môi trường chỉ để thử trên bộ não giả: XUONG_NHA (thư mục nhà giả), XUONG_THU_RAC (thư mục thay Thùng rác).
"""
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

WIN = sys.platform == 'win32'
MAC = sys.platform == 'darwin'
BO_QUA = ('node_modules', '__pycache__', '.cache')  # tệp sinh ra khi chạy, không phải đồ học viên


def sha(p: Path):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for k in iter(lambda: f.read(1 << 20), b''):
            h.update(k)
    return h.hexdigest()


def co_bo_qua(rel: Path):
    return any(x in BO_QUA for x in rel.parts) or rel.suffix == '.pyc'


def dung_luong(p: Path):
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob('*') if f.is_file()) if p.is_dir() else 0


def mb(n):
    return f'{n / 1e6:,.0f} MB' if n < 1e9 else f'{n / 1e9:,.1f} GB'


def nha():
    return Path(os.environ.get('XUONG_NHA') or Path.home())


# ---------------------------------------------------------------- sao lưu theo dấu vân tay

class SaoLuu:
    def __init__(self, bo_nao: Path, xuong: Path, xem=False):
        self.bo_nao, self.xuong, self.xem = bo_nao, xuong, xem
        self.tep_vt = xuong / '.dau-van-tay.json'
        try:
            self.cu = json.loads(self.tep_vt.read_text(encoding='utf-8')).get('tep', {})
        except Exception:
            self.cu = {}
        self.moi = {}
        self.thu_muc = xuong / '.sao-luu' / time.strftime('%Y-%m-%d_%H%M%S')
        self.hv_sua, self.chua_ro = [], []

    def _rel(self, p: Path):
        try:
            return p.relative_to(self.bo_nao).as_posix()
        except ValueError:
            return p.as_posix()

    def _cat(self, p: Path, rel: str):
        if self.xem:
            return
        d = self.thu_muc / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, d)

    def chep(self, src: Path, dich: Path):
        """Chép một tệp của kho vào chỗ cài; cất bản đang có nếu học viên đã sửa hoặc chưa rõ."""
        rel, h_moi = self._rel(dich), sha(src)
        if dich.is_file():
            h = sha(dich)
            if h != h_moi:
                vt = self.cu.get(rel)
                tu_sinh_zaios = False
                if dich.name == 'SKILL.md':
                    try:
                        tu_sinh_zaios = '<!-- AUTO-GENERATED từ home/skills/' in dich.read_text(encoding='utf-8', errors='ignore')[:600]
                    except OSError:
                        pass
                if not tu_sinh_zaios:
                    if vt is None:
                        self.chua_ro.append(rel)
                        self._cat(dich, rel)
                    elif h != vt:
                        self.hv_sua.append(rel)
                        self._cat(dich, rel)
        if not self.xem:
            dich.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dich)
        self.moi[rel] = h_moi

    def chep_thu_muc(self, src: Path, dich: Path):
        """Chép skill: tệp của kho thay (có sao lưu như trên), tệp học viên tự thêm giữ nguyên."""
        for f in sorted(src.rglob('*')):
            if f.is_file() and not co_bo_qua(f.relative_to(src)):
                self.chep(f, dich / f.relative_to(src))

    def cat_truoc_khi_ghi(self, p: Path):
        """Cất một tệp sắp được ghi lại (ví dụ chỉ mục tài nguyên có dòng của học viên)."""
        if p.is_file():
            self._cat(p, self._rel(p))

    def ghi(self):
        if self.xem:
            return
        self.cu.update(self.moi)
        self.tep_vt.write_text(json.dumps({'_ghi_chu': 'Bộ cài ghi: mã kiểm từng tệp của kho đã cài, để biết tệp nào học viên '
                                           'đã sửa (sẽ được cất vào .sao-luu trước khi thay). Đừng sửa tay.', 'tep': self.cu},
                                          ensure_ascii=False, indent=0), encoding='utf-8')


# ---------------------------------------------------------------- Thùng rác

def vao_thung_rac(p: Path):
    """Chuyển tệp/thư mục vào Thùng rác. Trả True nếu đã đi khỏi chỗ cũ. Windows hỏi lại nếu quá to phải xóa hẳn."""
    p = p.resolve()
    thu = os.environ.get('XUONG_THU_RAC')
    if thu or MAC:
        rac = Path(thu) if thu else nha() / '.Trash'
        rac.mkdir(parents=True, exist_ok=True)
        dich, i = rac / p.name, 1
        while dich.exists():
            dich, i = rac / f'{p.stem} {i}{p.suffix}', i + 1
        shutil.move(str(p), str(dich))
        return not p.exists()
    if not WIN:
        return False
    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [('hwnd', wintypes.HWND), ('wFunc', wintypes.UINT), ('pFrom', wintypes.LPCWSTR), ('pTo', wintypes.LPCWSTR),
                    ('fFlags', ctypes.c_uint16), ('fAnyOperationsAborted', wintypes.BOOL), ('hNameMappings', ctypes.c_void_p),
                    ('lpszProgressTitle', wintypes.LPCWSTR)]
    # FO_DELETE; FOF_ALLOWUNDO (vào Thùng rác) | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI | FOF_WANTNUKEWARNING
    # (quá to không vừa Thùng rác thì Windows hiện hộp hỏi, không lặng lẽ xóa hẳn)
    op = SHFILEOPSTRUCTW(None, 3, str(p) + '\0', None, 0x40 | 0x10 | 0x4 | 0x400 | 0x4000, False, None, None)
    ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    return not p.exists()


# ---------------------------------------------------------------- bộ cài cũ ngày 24/11

def _blob(p: Path):
    """Mã git-blob của tệp, và của bản đổi xuống dòng CRLF → LF (học viên tải bằng git trên Windows)."""
    b = p.read_bytes()
    ra = {hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()}
    if b'\r\n' in b:
        b2 = b.replace(b'\r\n', b'\n')
        ra.add(hashlib.sha1(b'blob %d\0' % len(b2) + b2).hexdigest())
    return ra


def _cua_ban_cu(dv, rel: str, p: Path):
    k = hashlib.sha1(rel.encode()).hexdigest()[:16]
    return bool(set(dv['tep'].get(k, [])) & _blob(p))


def do_ban_cu(bo_nao: Path, nguon: Path):
    """Chỉ đọc. Trả các thứ bộ cài cũ để lại, mỗi thứ kèm dung lượng."""
    dv = json.loads((nguon / 'cai' / 'ban-cu-24-11.json').read_text(encoding='utf-8'))
    h = nha()
    ket = {'skill': [], 'agent': [], 'video_ai': [], 'goi_kho': [], 'sao_luu_cu': [], 'la': [], '_dv': dv}
    for s in dv['skills']:
        d = h / '.claude' / 'skills' / s
        if not (d / 'SKILL.md').is_file():
            continue
        khop = sum(_cua_ban_cu(dv, f'.claude/skills/{s}/{f.relative_to(d).as_posix()}', f)
                   for f in d.rglob('*') if f.is_file() and not co_bo_qua(f.relative_to(d)))
        (ket['skill'] if khop >= 3 else ket['la']).append(d)
    for a in dv['agents']:
        a = a.removesuffix('.md')  # danh sách trong ban-cu-24-11.json ghi kèm đuôi
        f = h / '.claude' / 'agents' / f'{a}.md'
        if f.is_file():
            (ket['agent'] if _cua_ban_cu(dv, f'.claude/agents/{a}.md', f) else ket['la']).append(f)
    for d in dict.fromkeys([bo_nao.parent / 'Video-AI', bo_nao / 'Video-AI']):
        if d.is_dir() and ((d / 'ho-so-kenh.json').is_file() or (d / 'kho-canh').is_dir()):
            ket['video_ai'].append(d)
    for cho in ('Downloads', 'Desktop', 'Documents'):
        if (h / cho).is_dir():
            ket['goi_kho'] += sorted(x for x in (h / cho).iterdir() if x.name.upper().startswith('KHO-HOC-VIEN')
                                     and (x.is_dir() or x.suffix.lower() == '.zip'))
    cl = h / '.claude'
    if cl.is_dir():
        # bộ cài cũ cất bản cũ ở ~/.claude/sao-luu-<tên>/<giờ>/skill|agent/...
        ket['sao_luu_cu'] = sorted(d for d in cl.glob('sao-luu-*') if d.is_dir() and (any(d.glob('*/skill')) or any(d.glob('*/agent'))))
    return ket


def co_ban_cu(ket):
    return any(ket[k] for k in ('skill', 'agent', 'video_ai', 'goi_kho', 'sao_luu_cu'))


def mo_ta_ban_cu(ket):
    """Các dòng mô tả cho học viên (dùng cho cả xem trước và cảnh báo)."""
    d = []
    if ket['skill']:
        d.append(f'{len(ket["skill"])} skill cũ cài chung cả máy ({mb(sum(map(dung_luong, ket["skill"])))}): Claude dùng nhầm bản cũ thay bản mới')
    if ket['agent']:
        d.append(f'{len(ket["agent"])} agent cũ cài chung cả máy')
    for x in ket['video_ai']:
        d.append(f'Thư mục {x} ({mb(dung_luong(x))}): video, ảnh, hồ sơ của anh/chị sẽ được CHUYỂN vào xưởng mới; bản chép kho cũ bỏ đi')
    for x in ket['goi_kho']:
        d.append(f'Gói kho cũ {x} ({mb(dung_luong(x))})')
    if ket['sao_luu_cu']:
        d.append(f'{len(ket["sao_luu_cu"])} thư mục sao lưu của bộ cài cũ (được chép giữ lại trong xưởng trước khi bỏ)')
    for x in ket['la']:
        d.append(f'KHÔNG đụng: {x} trùng tên đồ của bộ cài cũ nhưng nội dung khác (có thể anh/chị tự làm)')
    return d


def _chep_giu(src: Path, dich: Path, ds):
    """Chép, không đè: trùng tên thì thêm ' (ban cu)', ' (ban cu 2)'..."""
    i, d = 1, dich
    while d.exists():
        d = dich.with_name(f'{dich.stem} (ban cu{"" if i == 1 else " " + str(i)}){dich.suffix}')
        i += 1
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, d)
    ds.append((src, d))


def don_ban_cu(ket, xuong: Path, nguon: Path):
    """Học viên đã OK. Cứu đồ học viên vào Xưởng → kiểm đủ → mới đưa phần của bộ cài cũ vào Thùng rác.
    Trả (các dòng báo, có lỗi không). Kiểm không khớp thì không dọn gì."""
    dv, ngay = ket['_dv'], time.strftime('%Y-%m-%d_%H%M%S')
    chuyen = xuong / 'chuyen-tu-ban-cu' / ngay
    da = []  # (nguồn, đích) đã chép
    # 1. Cứu: tệp trong skill cũ không thuộc bộ cài cũ (cấu hình, KOL, video mẫu tự thêm, tệp gốc đã sửa)
    for d in ket['skill']:
        for f in sorted(d.rglob('*')):
            r = f.relative_to(d)
            if f.is_file() and not co_bo_qua(r) and not _cua_ban_cu(dv, f'.claude/skills/{d.name}/{r.as_posix()}', f):
                _chep_giu(f, chuyen / 'skills' / d.name / r, da)
    # Thư mục Video-AI: video, ảnh, hồ sơ về đúng chỗ trong xưởng; bản chép kho cũ thì bỏ
    mau_hs = nguon / 'goi' / 'video-nguoi-noi' / 'skills' / 'video-ngan-nguoi-noi' / 'references' / 'ho-so-kenh.mau.json'
    for d in ket['video_ai']:
        for f in sorted(d.rglob('*')):
            if not f.is_file():
                continue
            r = f.relative_to(d)
            rp = r.as_posix()
            if f.stat().st_size in dv['kho'].get(rp, []):
                continue  # bản chép kho cũ: kho mới đã có
            if r.parts[0] in ('du-an', 'anh-video-cua-toi', 'thanh-pham') and len(r.parts) > 1:
                _chep_giu(f, xuong / r, da)
            elif rp == 'ho-so-kenh.json':
                hs = xuong / 'ho-so-kenh.json'
                mac_dinh = not hs.exists() or (mau_hs.is_file() and hs.read_bytes() == mau_hs.read_bytes())
                if mac_dinh:
                    hs.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, hs)
                    da.append((f, hs))
                else:
                    _chep_giu(f, xuong / 'ho-so-kenh.ban-cu.json', da)
            else:
                _chep_giu(f, chuyen / 'Video-AI' / r, da)
    for d in ket['sao_luu_cu']:
        for f in sorted(d.rglob('*')):
            if f.is_file() and not co_bo_qua(f.relative_to(d)):
                _chep_giu(f, chuyen / 'sao-luu-cu' / d.name / f.relative_to(d), da)
    # 2. Kiểm: mọi tệp đã chép phải có ở đích, đúng cỡ
    hong = [str(s) for s, t in da if not t.is_file() or t.stat().st_size != s.stat().st_size]
    if hong:
        return [f'Chép đồ của anh/chị chưa đủ ({len(hong)} tệp, ví dụ {hong[0]}). Chưa dọn gì.'], True
    # 3. Đưa phần của bộ cài cũ vào Thùng rác
    bo = ket['skill'] + ket['agent'] + ket['video_ai'] + ket['goi_kho'] + ket['sao_luu_cu']
    da_bo, khong_bo, giai_phong = [], [], 0
    for x in bo:
        n = dung_luong(x)
        if vao_thung_rac(x):
            da_bo.append(x)
            giai_phong += n
        else:
            khong_bo.append(x)
    # 4. Nhật ký
    nk = xuong / 'NHAT_KY_DON_BAN_CU.md'
    dong = [f'\n## Dọn bản cũ {ngay}\n', f'Đã chép giữ {len(da)} tệp của anh/chị:']
    dong += [f'- `{s}` → `{t}`' for s, t in da] or ['- (không có)']
    dong += ['', 'Đã chuyển vào Thùng rác (lấy lại được: mở Thùng rác, chuột phải → Restore/Khôi phục):']
    dong += [f'- `{x}`' for x in da_bo] or ['- (không có)']
    if khong_bo:
        dong += ['', 'Chưa chuyển được (tệp đang mở?):'] + [f'- `{x}`' for x in khong_bo]
    nk.write_text((nk.read_text(encoding='utf-8') if nk.exists() else '# Nhật ký dọn bộ cài cũ\n') + '\n'.join(dong) + '\n',
                  encoding='utf-8')
    bao = [f'Đã chép giữ {len(da)} tệp của anh/chị' + (f' (video, ảnh vào du-an/, anh-video-cua-toi/; thứ khác ở {chuyen})' if da else ''),
           f'Đã chuyển {len(da_bo)} mục của bản cũ vào Thùng rác, giải phóng khoảng {mb(giai_phong)}',
           f'Nhật ký: {nk}']
    if khong_bo:
        bao.append(f'{len(khong_bo)} mục chưa chuyển được (đóng các cửa sổ đang mở chúng rồi cập nhật lại): {", ".join(map(str, khong_bo[:3]))}')
    return bao, bool(khong_bo)


# ---------------------------------------------------------------- Trạm ZAIOS: dấu tự sinh, bộ não cũ (0.6.0, 07/12/2026)

DAU_TU_SINH = '<!-- AUTO-GENERATED từ '
TEN_THU_MUC_KHACH = ('du-an', 'thanh-pham', 'anh-video-cua-toi', 'cau-hinh', 'mau-cua-toi')
LOAI_TAI_NGUYEN = ('canh', 'anh', 'nhac', 'am')


def la_tu_sinh(p: Path) -> bool:
    """Tệp .md do bộ sinh của Trạm ZAIOS tạo (có dấu AUTO-GENERATED ở đầu). Tệp chưa có thì False."""
    try:
        return DAU_TU_SINH in p.read_text(encoding='utf-8', errors='ignore')[:4096]
    except OSError:
        return False


def _xuong_trong(bn: Path):
    """Ngăn xưởng đã cài trong một bộ não/trạm (thư mục con có xuong.json + tai-nguyen). None nếu không có."""
    if not bn.is_dir():
        return None
    cand = [bn / 'workspace' / 'xuong-video']
    try:
        cand += sorted((d for d in bn.iterdir() if d.is_dir()), key=lambda d: not d.name.endswith('_XUONG_VIDEO'))
    except OSError:
        return None
    for d in cand:
        if (d / 'xuong.json').is_file() and (d / 'tai-nguyen').is_dir():
            return d
    return None


def _la_tram_so_0_xuong(xuong: Path) -> bool:
    try:
        return json.loads((xuong / 'xuong.json').read_text(encoding='utf-8')).get('che_do') == 'tram-so-0'
    except Exception:
        return False


def tim_bo_nao_cu(bo_nao: Path, may: Path | None = None):
    """Chỉ đọc. Dò bộ não khác trên máy đã cài xưởng bản cũ. Thứ tự: biến XUONG_BO_NAO_CU, <may>/cai-dat.json,
    `projects` trong ~/.claude.json, rồi quét nông Desktop/Documents/thư mục nhà (và gốc ổ đĩa khi không phải máy thử).
    Trả [{'bo_nao': Path, 'xuong': Path, 'nguon': str}], đã bỏ trùng, bỏ chính trạm này, bỏ Trạm số 0."""
    hien = bo_nao.resolve()
    thay, ket = set(), []

    def them(p, nguon):
        try:
            p = Path(p).resolve()
        except OSError:
            return
        if p in thay or p == hien or hien in p.parents or p in hien.parents:
            return
        if (p / 'ZAIOS.md').is_file():
            return  # một Trạm ZAIOS khác không phải "bộ não cũ"
        x = _xuong_trong(p)
        if x and not _la_tram_so_0_xuong(x):
            thay.add(p)
            ket.append({'bo_nao': p, 'xuong': x, 'nguon': nguon})

    ep = (os.environ.get('XUONG_BO_NAO_CU') or '').strip()
    if ep:
        them(ep, 'khách chỉ định')
        return ket
    if may and (may / 'cai-dat.json').is_file():
        try:
            for x in json.loads((may / 'cai-dat.json').read_text(encoding='utf-8')).get('noi_da_cai', []):
                them(x.get('bo_nao', ''), 'sổ cài đặt của xưởng')
        except Exception:
            pass
    h = nha()
    try:
        for k in json.loads((h / '.claude.json').read_text(encoding='utf-8')).get('projects', {}):
            them(k, 'Claude đã từng mở')
    except Exception:
        pass
    goc = [h / 'Desktop', h / 'Documents', h]
    if not os.environ.get('XUONG_NHA') and WIN:
        goc += [Path(f'{c}:/') for c in 'CDEFGH' if Path(f'{c}:/').exists()]
    for g in goc:
        try:
            for d in sorted(g.iterdir()):
                if d.is_dir() and not d.name.startswith(('.', '$')) and d.name not in ('Windows', 'Program Files', 'Program Files (x86)', 'AppData'):
                    them(d, 'tìm thấy trong máy')
        except OSError:
            continue
    return ket


def mo_ta_bo_nao_cu(c) -> str:
    x = c['xuong']
    try:
        xj = json.loads((x / 'xuong.json').read_text(encoding='utf-8'))
    except Exception:
        xj = {}
    return (f'{c["bo_nao"]} (xưởng bản {xj.get("phien_ban", "?")}, tài nguyên {xj.get("phien_ban_tai_nguyen", "?")}, '
            f'video đã làm {dung_luong(x / "thanh-pham") and mb(dung_luong(x / "thanh-pham")) or "chưa có"}; {c["nguon"]})')


def _chep_khong_de(src: Path, dich: Path, kq: dict):
    """Chép một tệp, không đè: đã có thì giữ bản có (đúng cỡ thì coi như đã chép, khác cỡ thì ghi vào 'trung')."""
    if dich.exists():
        if dich.stat().st_size != src.stat().st_size:
            kq['trung'].append(str(dich))
        return
    dich.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dich)
    kq['tep'] += 1


def _chep_cay(src: Path, dich: Path, kq: dict):
    if not src.is_dir():
        return
    for f in sorted(src.rglob('*')):
        if f.is_file() and not co_bo_qua(f.relative_to(src)):
            _chep_khong_de(f, dich / f.relative_to(src), kq)


def _doc_csv(p: Path):
    import csv
    with open(p, encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def _cung_o(a: Path, b: Path) -> bool:
    try:
        return os.stat(a).st_dev == os.stat(b).st_dev if not WIN else a.resolve().drive.lower() == b.resolve().drive.lower()
    except OSError:
        return False


def chuyen_tu_bo_nao_cu(cu: dict, xuong: Path, bo_nao: Path, nguon: Path, home_skills, tranh_skill=(), o_trong_gb=None):
    """Chép (không xóa, không đè) đồ của khách từ bộ não cũ sang xưởng mới. Gọi SAU khi ngăn xưởng mới đã có khung.
    Trả dict kết quả; 'kho_day_du' True khi kho tài nguyên cũ đã sang đủ (khỏi tải lại)."""
    import csv
    cx, cb = cu['xuong'], cu['bo_nao']
    kq = {'tep': 0, 'trung': [], 'kho_lien_ket': 0, 'kho_chep': 0, 'dong_chi_muc': 0, 'skill_them': 0, 'kho_day_du': False,
          'xj_cu': {}, 'ghi_chu': []}
    try:
        kq['xj_cu'] = json.loads((cx / 'xuong.json').read_text(encoding='utf-8'))
    except Exception:
        pass
    for d in TEN_THU_MUC_KHACH:
        _chep_cay(cx / d, xuong / d, kq)
    for loai in LOAI_TAI_NGUYEN:
        _chep_cay(cx / 'tai-nguyen' / loai / 'cua-toi', xuong / 'tai-nguyen' / loai / 'cua-toi', kq)
        # dòng chỉ mục của khách (chu khác 'kho', kể cả dòng quên ghi nhãn)
        pc = cx / 'tai-nguyen' / loai / 'chi-muc.csv'
        if not pc.is_file():
            continue
        cot, rows = _doc_csv(pc)
        hv = [x for x in rows if (x.get('chu') or '').strip() != 'kho']
        if not hv:
            continue
        dc = xuong / 'tai-nguyen' / loai / 'chi-muc.csv'
        cot_moi, dang = (_doc_csv(dc) if dc.is_file() else (cot, []))
        co = {x.get('ma') for x in dang}
        them = [x for x in hv if x.get('ma') not in co]
        if them:
            dc.parent.mkdir(parents=True, exist_ok=True)
            with open(dc, 'w', encoding='utf-8-sig', newline='') as f:
                w = csv.DictWriter(f, fieldnames=cot_moi or cot, extrasaction='ignore')
                w.writeheader()
                w.writerows(dang + them)
            kq['dong_chi_muc'] += len(them)
    # hồ sơ kênh: thay hồ sơ mẫu trống, còn nếu khác thì chép cạnh
    hs_cu, hs = cx / 'ho-so-kenh.json', xuong / 'ho-so-kenh.json'
    mau = nguon / 'goi' / 'video-nguoi-noi' / 'skills' / 'video-ngan-nguoi-noi' / 'references' / 'ho-so-kenh.mau.json'
    if hs_cu.is_file():
        if not hs.exists() or (mau.is_file() and hs.read_bytes() == mau.read_bytes()):
            shutil.copy2(hs_cu, hs)
            kq['tep'] += 1
        elif hs.read_bytes() != hs_cu.read_bytes():
            _chep_khong_de(hs_cu, xuong / 'ho-so-kenh.tu-bo-nao-cu.json', kq)
    # CHI_MUC_XUONG.md: bộ cài thay mục 1–4, giữ mục 5 của khách → chép bản cũ làm nền nếu chưa có
    if (cx / 'CHI_MUC_XUONG.md').is_file() and not (xuong / 'CHI_MUC_XUONG.md').exists():
        shutil.copy2(cx / 'CHI_MUC_XUONG.md', xuong / 'CHI_MUC_XUONG.md')
    # tệp khách tự thêm trong skill cũ → home/skills/<skill>/ (không đè); SKILL.md khách đã sửa → cất ở nhật ký chuyển
    cuu = xuong / 'chuyen-tu-bo-nao-cu' / time.strftime('%Y-%m-%d_%H%M%S')
    for gj in sorted((nguon / 'goi').glob('*/goi.json')):
        for s in json.loads(gj.read_text(encoding='utf-8')).get('skills', []):
            if s in tranh_skill:
                continue
            sc, sg = cb / '.claude' / 'skills' / s, gj.parent / 'skills' / s
            if not sc.is_dir():
                continue
            for f in sorted(sc.rglob('*')):
                if not f.is_file() or co_bo_qua(f.relative_to(sc)):
                    continue
                r = f.relative_to(sc)
                if (sg / r).exists():
                    if r.as_posix() == 'SKILL.md' and '<!-- AUTO-GENERATED' not in f.read_text(encoding='utf-8', errors='ignore')[:4096]:
                        # so với bản kho cũ không biết; cất bản của khách phòng khi họ đã sửa
                        _chep_khong_de(f, cuu / 'skills' / s / 'SKILL.md', kq)
                    continue
                dich = (home_skills / s / r) if home_skills is not None else (cuu / 'skills' / s / r)
                _chep_khong_de(f, dich, kq)
                kq['skill_them'] += 1
    # kho tài nguyên: liên kết cứng nếu cùng ổ, khác ổ thì chép (kiểm chỗ trước) → khỏi tải lại 1–2 GB
    tep_kho = []
    for loai in LOAI_TAI_NGUYEN:
        g = cx / 'tai-nguyen' / loai
        if g.is_dir():
            tep_kho += [(f, xuong / 'tai-nguyen' / loai / f.relative_to(g)) for f in sorted(g.rglob('*'))
                        if f.is_file() and 'cua-toi' not in f.relative_to(g).parts and f.name not in ('chi-muc.csv', 'CHI_MUC.md')]
    can_chep = [(s, d) for s, d in tep_kho if not d.exists()]
    lien_ket = _cung_o(cx, xuong.parent if xuong.parent.exists() else bo_nao)
    if can_chep and not lien_ket:
        can = sum(s.stat().st_size for s, _ in can_chep) / 2 ** 30 + 1
        con = o_trong_gb(xuong.parent) if o_trong_gb else shutil.disk_usage(xuong.parent).free / 2 ** 30
        if con < can:
            kq['ghi_chu'].append(f'Ổ trạm còn {con:.1f} GB, chưa đủ {can:.1f} GB để chép kho tài nguyên cũ: sẽ tải lại như cài mới.')
            can_chep = []
            tep_kho = []
    for s, d in can_chep:
        d.parent.mkdir(parents=True, exist_ok=True)
        try:
            if not lien_ket:
                raise OSError('khác ổ')
            os.link(s, d)
            kq['kho_lien_ket'] += 1
        except OSError:
            shutil.copy2(s, d)
            kq['kho_chep'] += 1
    kq['kho_day_du'] = bool(tep_kho) and all(d.exists() and d.stat().st_size == s.stat().st_size for s, d in tep_kho)
    # nhật ký
    nk = xuong / 'NHAT_KY_CHUYEN_BO_NAO_CU.md'
    dong = [f'\n## Chuyển từ bộ não cũ {time.strftime("%Y-%m-%d_%H%M%S")}\n', f'Nguồn: `{cb}` (ngăn xưởng `{cx}`). Chỉ CHÉP, bộ não cũ không bị đổi.',
            f'- Tệp của khách đã chép: {kq["tep"]} (dự án, thành phẩm, ảnh riêng, cấu hình, mẫu riêng, tệp riêng trong skill)',
            f'- Dòng chỉ mục của khách: {kq["dong_chi_muc"]}', f'- Kho tài nguyên: {kq["kho_lien_ket"]} tệp liên kết, {kq["kho_chep"]} tệp chép'
            + (' (đủ, không cần tải lại)' if kq['kho_day_du'] else '')]
    dong += [f'- Trùng tên khác nội dung, giữ bản mới: `{x}`' for x in kq['trung']] + [f'- {x}' for x in kq['ghi_chu']]
    nk.write_text((nk.read_text(encoding='utf-8') if nk.exists() else '# Nhật ký chuyển từ bộ não cũ\n') + '\n'.join(dong) + '\n', encoding='utf-8')
    kq['nhat_ky'] = nk
    return kq


def tat_bo_nao_cu(cu: dict, ten_xuong_moi: str, bo_nao_moi: Path, nguon: Path):
    """CHỈ gọi khi khách đã OK (XUONG_TAT_BO_NAO_CU=1) và việc chuyển đã xong. Khối xưởng cũ trong CLAUDE.md/AGENTS.md/INDEX.md thành
    lời chuyển hướng; skill/agent xưởng cũ vào Thùng rác; ngăn xưởng cũ (dự án, thành phẩm) giữ nguyên."""
    cb, dong = cu['bo_nao'], []
    dau, cuoi = '<!-- XUONG-VIDEO:BEGIN -->', '<!-- XUONG-VIDEO:END -->'
    loi = (f'{dau}\n## Xưởng Video AI đã chuyển sang Trạm ZAIOS\n\nXưởng Video AI giờ nằm ở `{bo_nao_moi}` (ngăn `workspace/{ten_xuong_moi}`). '
           f'Muốn làm video: mở Claude/Antigravity ở thư mục đó, không dùng thư mục này nữa. Dữ liệu cũ ở đây vẫn còn nguyên.\n{cuoi}')
    for t in ('CLAUDE.md', 'AGENTS.md', 'INDEX.md'):
        p = cb / t
        if p.is_file():
            s = p.read_text(encoding='utf-8')
            if dau in s and cuoi in s:
                p.write_text(s[:s.index(dau)] + loi + s[s.index(cuoi) + len(cuoi):], encoding='utf-8', newline='\n')
                dong.append(f'Khối xưởng cũ trong {t} đã đổi thành lời chuyển hướng')
    skills, agents = set(), set()
    for gj in (nguon / 'goi').glob('*/goi.json'):
        skills |= set(json.loads(gj.read_text(encoding='utf-8')).get('skills', []))
        agents |= {f.stem for f in (gj.parent / 'agents').glob('*.md')}
    for goc, ten in [(cb / '.claude' / 'skills', s) for s in sorted(skills)] + [(cb / '.agents' / 'skills', s) for s in sorted(skills)] \
            + [(cb / '.claude' / 'agents', a + '.md') for a in sorted(agents)]:
        p = goc / ten
        if p.exists():
            dong.append(('Đã vào Thùng rác: ' if vao_thung_rac(p) else 'Chưa chuyển được (đang mở?): ') + str(p))
    return dong


def thu_muc_rules_antigravity(bo_nao: Path) -> Path:
    """Thư mục luật của Antigravity trong dự án: dùng cái đang có (.agents/rules rồi .agent/rules), chưa có thì .agents/rules."""
    for d in ('.agents/rules', '.agent/rules'):
        if (bo_nao / d).is_dir():
            return bo_nao / d
    return bo_nao / '.agents' / 'rules'
