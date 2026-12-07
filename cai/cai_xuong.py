"""Phần chính của bộ cài Xưởng Video AI (chung Windows và Mac). cai.ps1 / cai.sh gọi tệp này bằng Python riêng của xưởng.

    python -X utf8 cai_xuong.py --bo-nao <Bộ Não AI> --may <nơi đặt phần mềm> --nguon <mã xưởng> --uv <uv> [--goi nhe|du]

Chạy lại = cập nhật. Luật không đổi: mọi thứ có chữ `cua-toi` hoặc dòng `chu=hoc-vien` là của học viên, không bao giờ ghi đè;
tệp học viên tự thêm vào skill (ảnh KOL, brands riêng, cau-hinh.json) được giữ vì bộ cài chỉ chép đè tệp của kho, không xóa tệp lạ.
Bước nào hỏng mà không bắt buộc thì ghi ⚠ và cài tiếp; bước bắt buộc hỏng thì DỪNG kèm cách sửa.
"""
import argparse
import csv
import ctypes
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile
import zlib
from pathlib import Path

import an_toan  # cùng thư mục cai/: sao lưu tệp học viên đã sửa, Thùng rác, dò và dọn bộ cài cũ

WIN = sys.platform == 'win32'
MAC = sys.platform == 'darwin'
NODE_BAN = 'v22.12.0'
# ctranslate2 ghim 4.8.2: bản 4.9.1 mới ra bị Smart App Control chặn DLL (thử 25/11/2026), 4.8.2 chạy được.
# av ghim 19.0.2: av 18 bị Smart App Control chặn DLL; av 19 cần vá faster-whisper (va_faster_whisper). Thử 25/11/2026.
THU_VIEN = ['faster-whisper', 'ctranslate2==4.8.2', 'av==19.0.2', 'opencv-python', 'mediapipe', 'psutil', 'numpy', 'edge-tts', 'requests', 'google-auth', 'playwright', 'pillow']
DAU, CUOI = '<!-- XUONG-VIDEO:BEGIN -->', '<!-- XUONG-VIDEO:END -->'
canh_bao = []


def dung(loi):
    print(f'\nDỪNG: {loi}', flush=True)
    sys.exit(1)


def buoc(s):
    print(f'\n== {s}', flush=True)


def cb(s):
    canh_bao.append(s)
    print(f'⚠ {s}', flush=True)


def chay(cmd, **k):
    return subprocess.run([str(x) for x in cmd], **k)


# ---------------------------------------------------------------- máy

def ram_gb():
    try:
        if WIN:
            class M(ctypes.Structure):
                _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong), ('ullTotalPhys', ctypes.c_ulonglong),
                            ('ullAvailPhys', ctypes.c_ulonglong), ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                            ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
            m = M()
            m.dwLength = ctypes.sizeof(M)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return round(m.ullTotalPhys / 2 ** 30)
        if MAC:
            return round(int(subprocess.check_output(['sysctl', '-n', 'hw.memsize'])) / 2 ** 30)
    except Exception:
        pass
    return 8


def co_gpu():
    nv = shutil.which('nvidia-smi')
    return bool(nv) and chay([nv, '-L'], capture_output=True).returncode == 0


# ---------------------------------------------------------------- tải

def tai(url, dich: Path, sha=None, ten=''):
    """Tải có nối tiếp (đứt mạng thì chạy lại sẽ tải tiếp), kiểm sha256 nếu có."""
    dich.parent.mkdir(parents=True, exist_ok=True)
    if dich.exists() and sha and sha256(dich) == sha:
        return dich
    part = dich.with_name(dich.name + '.part')
    for lan in range(5):
        da = part.stat().st_size if part.exists() else 0
        req = urllib.request.Request(url, headers={'User-Agent': 'xuong-video-ai-cai/1.0', **({'Range': f'bytes={da}-'} if da else {})})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                if da and r.status != 206:
                    da = 0
                tong = da + int(r.headers.get('Content-Length') or 0)
                moc = time.time()
                with open(part, 'ab' if da else 'wb') as f:
                    while True:
                        k = r.read(1 << 20)
                        if not k:
                            break
                        f.write(k)
                        da += len(k)
                        if tong and time.time() - moc > 3:
                            moc = time.time()
                            print(f'   {ten or dich.name}: {da / 1e6:,.0f}/{tong / 1e6:,.0f} MB', flush=True)
            break
        except Exception as e:
            print(f'   mạng chập chờn ({e}), thử lại {lan + 1}/5...', flush=True)
            time.sleep(3 * (lan + 1))
    else:
        dung(f'Không tải được {url}. Kiểm mạng rồi dán lại câu lệnh (phần đã tải được giữ, sẽ tải tiếp).')
    if sha and sha256(part) != sha:
        part.unlink()
        dung(f'Tệp {dich.name} tải về bị hỏng (sai mã kiểm). Dán lại câu lệnh để tải lại.')
    part.replace(dich)
    return dich


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for k in iter(lambda: f.read(1 << 20), b''):
            h.update(k)
    return h.hexdigest()


def khop_tep_zip(d: Path, m: zipfile.ZipInfo) -> bool:
    """Khớp cả kích thước lẫn CRC32: tệp kho đã đổi nội dung (kể cả trùng đúng số byte) luôn được ghi đè."""
    if not d.is_file() or d.stat().st_size != m.file_size:
        return False
    crc = 0
    with open(d, 'rb') as f:
        for k in iter(lambda: f.read(1 << 20), b''):
            crc = zlib.crc32(k, crc)
    return (crc & 0xFFFFFFFF) == m.CRC


def giai_nen(goi: Path, dich: Path):
    if goi.suffix == '.zip':
        with zipfile.ZipFile(goi) as z:
            z.extractall(dich)
    else:
        with tarfile.open(goi) as t:
            t.extractall(dich)


# ---------------------------------------------------------------- phần mềm

def ffmpeg_node(may: Path):
    """Dùng ffmpeg/node có sẵn trên máy nếu chạy được; thiếu thì tải bản chạy ngay vào thư mục xưởng."""
    bin_ = []
    # ffmpeg
    fdir = may / 'ffmpeg'
    tim = next(iter(fdir.rglob('ffmpeg.exe' if WIN else 'ffmpeg')), None) if fdir.exists() else None
    if not tim and shutil.which('ffmpeg') and shutil.which('ffprobe'):
        cand = Path(shutil.which('ffmpeg'))
        rv = chay([cand, '-version'], capture_output=True, text=True)
        mv = re.search(r'ffmpeg version (\d+)', rv.stdout or '') if rv.returncode == 0 else None
        if mv is None or int(mv.group(1)) >= 7:
            tim = cand
    if not tim:
        print('Tải FFmpeg (khoảng 100 MB)...', flush=True)
        if WIN:
            giai_nen(tai('https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip', may / 'tai-ve' / 'ffmpeg.zip', ten='ffmpeg'), fdir)
        elif MAC:
            for ten in ('ffmpeg', 'ffprobe'):
                giai_nen(tai(f'https://evermeet.cx/ffmpeg/getrelease/{ten}/zip', may / 'tai-ve' / f'{ten}.zip', ten=ten), fdir / 'bin')
                os.chmod(fdir / 'bin' / ten, 0o755)
        tim = next(iter(fdir.rglob('ffmpeg.exe' if WIN else 'ffmpeg')), None)
    if not tim or chay([tim, '-version'], capture_output=True).returncode:
        dung(f'Không chạy được FFmpeg ({tim}). Máy có thể đang chặn (Smart App Control, diệt virus). Chụp màn hình gửi người hướng dẫn.')
    bin_.append(str(tim.parent))
    # node
    ndir = may / 'node'
    node = next(iter(ndir.glob('*/node.exe' if WIN else '*/bin/node')), None) if ndir.exists() else None
    if not node and shutil.which('node'):
        r = chay(['node', '-v'], capture_output=True, text=True)
        if r.returncode == 0 and int(re.sub(r'\D.*', '', r.stdout.strip().lstrip('v')) or 0) >= 18:
            node = Path(shutil.which('node'))
    if not node:
        print(f'Tải Node {NODE_BAN} (khoảng 30 MB)...', flush=True)
        kien = 'arm64' if platform.machine().lower() in ('arm64', 'aarch64') else 'x64'
        ten = f'node-{NODE_BAN}-win-x64.zip' if WIN else f'node-{NODE_BAN}-darwin-{kien}.tar.gz'
        giai_nen(tai(f'https://nodejs.org/dist/{NODE_BAN}/{ten}', may / 'tai-ve' / ten, ten='node'), ndir)
        node = next(iter(ndir.glob('*/node.exe' if WIN else '*/bin/node')), None)
    if not node or chay([node, '-v'], capture_output=True).returncode:
        dung(f'Không chạy được Node ({node}). Chụp màn hình gửi người hướng dẫn.')
    bin_.append(str(node.parent))
    for d in reversed(bin_):
        os.environ['PATH'] = d + os.pathsep + os.environ['PATH']
    print(f'✔ FFmpeg: {tim}\n✔ Node: {node}')
    return bin_


def thu_vien(uv, gpu):
    goi = THU_VIEN + (['nvidia-cublas-cu12', 'nvidia-cudnn-cu12'] if gpu else [])
    r = chay([uv, 'pip', 'install', '--python', sys.executable, '-q', *goi])
    if r.returncode:
        dung('Không cài được thư viện Python. Kiểm mạng rồi dán lại câu lệnh.')
    print('✔ thư viện Python:', ', '.join(goi))
    va_faster_whisper()
    vc_runtime(uv)
    # Kiểm thật: thư viện nạp được DLL không (thiếu Visual C++, bị Smart App Control chặn). Trước đây chỉ ⚠ ở bước Whisper
    # rồi hỏng lúc làm video đầu tiên.
    r = chay([sys.executable, '-c', 'import ctranslate2, onnxruntime, cv2, av, faster_whisper, mediapipe, psutil'], capture_output=True, text=True)
    if r.returncode:
        loi = (r.stderr.strip().splitlines() or ['?'])[-1]
        dung(f'Thư viện của xưởng chưa chạy được trên máy này ({loi}). '
             + ('Nếu có chữ "Application Control" là Windows đang chặn (Smart App Control hoặc diệt virus): chụp màn hình gửi người hướng dẫn. '
                'Nếu có chữ "DLL load failed": cài bộ Visual C++ của Microsoft tại https://aka.ms/vs/17/release/vc_redist.x64.exe '
                '(bấm Có khi Windows hỏi), rồi dán lại câu lệnh.' if WIN else 'Chụp màn hình gửi người hướng dẫn.'))
    print('✔ thư viện nạp được (nghe giọng, xử lý hình, âm thanh)')
    if chay([sys.executable, '-m', 'playwright', 'install', 'chromium'], capture_output=True).returncode:
        cb('Chưa tải được trình duyệt chụp trang web (chỉ cần khi làm video có chụp web); lần dùng đầu sẽ tự tải.')


def va_faster_whisper():
    """faster-whisper 1.2.1 gọi av.open(..., metadata_errors=...), av 19 bỏ tham số này nên transcribe(<tên tệp>) đổ
    TypeError (skill KOL, ab-edit). Không ghim av cũ được: av 18 bị Smart App Control chặn DLL (thử 25/11/2026).
    Vá đúng chỗ đó trong venv của xưởng; chạy lại bộ cài thì vá lại."""
    import importlib.util
    spec = importlib.util.find_spec('faster_whisper')
    if not spec or not spec.submodule_search_locations:
        return
    f = Path(list(spec.submodule_search_locations)[0]) / 'audio.py'
    s = f.read_text(encoding='utf-8')
    if 'metadata_errors="ignore"' in s:
        f.write_text(s.replace(', metadata_errors="ignore"', ''), encoding='utf-8')
        print('✔ vá faster-whisper cho khớp thư viện âm thanh av 19')


# Không chép vcruntime140: Python gốc đã mang bản 14.42 và đang dùng nó (chép đè lỗi WinError 32, thử 25/11/2026);
# msvcp140 14.51 nạp được cùng vcruntime 14.42 (đã đo).
VC_DLL = ('msvcp140', 'concrt140', 'vcomp140')


def vc_runtime(uv):
    """Bộ nghe giọng (ctranslate2) và bộ dò tiếng nói (onnxruntime) cần msvcp140.dll, msvcp140_1.dll của Microsoft; Python
    của xưởng chỉ mang vcruntime140. Máy chưa cài Visual C++ Redistributable thì lỗi DLL (học viên gặp với bộ cài cũ,
    25/11/2026; bộ cài cũ bắt cài vc_redist, hiện bảng hỏi quyền quản trị). Cách không cần quyền: gói msvc-runtime (DLL
    Microsoft có chữ ký) rồi chép CẢ BỘ vào thư mục Python gốc (sys.base_prefix): python.exe của venv chỉ là lối gọi, tiến
    trình thật chạy từ thư mục gốc nên Windows tìm DLL ở đó trước System32 (đã đo GetModuleFileName). Máy đã có
    Visual C++ thì không đụng. XUONG_THU_VCRT=1: ép chạy để thử."""
    if not WIN:
        return
    he = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32'
    goc = Path(sys.base_prefix)
    if (all((he / f'{x}.dll').exists() for x in ('msvcp140', 'msvcp140_1')) or (goc / 'msvcp140_1.dll').exists()) \
            and not os.environ.get('XUONG_THU_VCRT'):
        return
    print('Máy chưa có bộ Visual C++ của Microsoft: chép bản đi kèm cho xưởng (không cần quyền quản trị)...', flush=True)
    chay([uv, 'pip', 'install', '--python', sys.executable, '-q', 'msvc-runtime'])
    nguon = Path(sys.prefix) / 'Scripts'
    dll = [f for f in nguon.glob('*.dll') if f.name.lower().startswith(VC_DLL)]
    if not any(f.name.lower() == 'msvcp140_1.dll' for f in dll):
        return  # bước kiểm thư viện ngay sau sẽ DỪNG kèm cách cài tay
    for f in dll:
        try:
            shutil.copy2(f, goc / f.name)
        except OSError:
            pass  # tệp đang được dùng: bản trong thư mục gốc vẫn chạy; bước kiểm thư viện ngay sau sẽ bắt nếu thiếu
    print(f'✔ Visual C++ cho xưởng: {len(dll)} tệp vào {goc}')


def engine(nguon: Path, may: Path, bo_nao: Path | None = None, tram_0: bool = False):
    src_tram_0 = (bo_nao / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'assets' / 'engine') if (tram_0 and bo_nao) else None
    src = src_tram_0 if (src_tram_0 and src_tram_0.is_dir()) else (nguon / 'goi' / 'video-nguoi-noi' / 'skills' / 'video-ngan-nguoi-noi' / 'assets' / 'engine')
    dich = may / 'engine'
    shutil.copytree(src, dich, dirs_exist_ok=True)
    npm = shutil.which('npm.cmd' if WIN else 'npm')
    npx = shutil.which('npx.cmd' if WIN else 'npx')
    if not (dich / 'node_modules').exists():
        print('Cài Remotion (bộ dựng video, vài phút)...', flush=True)
        if chay([npm, 'install', '--no-audit', '--no-fund', '--loglevel=error'], cwd=dich).returncode:
            dung('Không cài được Remotion (npm install). Kiểm mạng rồi dán lại câu lệnh.')
    if chay([npx, 'remotion', 'browser', 'ensure'], cwd=dich, capture_output=True).returncode:
        cb('Chưa tải được trình duyệt dựng hình của Remotion; lần dựng đầu sẽ tự tải.')
    print('✔ Remotion:', dich)
    return dich


def whisper(ram, gpu):
    # GPU mà RAM dưới 8 GB thì vẫn small: học viên máy 3,9 GB tải large-v3 3 GB rồi không mở được (25/11/2026, bộ cài cũ)
    ten = 'large-v3' if (ram >= 16 or (gpu and ram >= 8)) else 'small'
    print(f'Tải mô hình nghe lời Whisper "{ten}" ({"khoảng 3 GB" if ten == "large-v3" else "khoảng 500 MB"}, chỉ lần đầu)...', flush=True)
    if chay([sys.executable, '-c', f"from faster_whisper.utils import download_model; download_model('{ten}')"]).returncode:
        cb(f'Chưa tải được mô hình Whisper "{ten}"; lần làm video đầu sẽ tự tải.')
    return ten


# ---------------------------------------------------------------- bộ não

def la_tram_zaios(bo_nao: Path):
    """Nhận diện Trạm ZAIOS (2 mặt phẳng: Bộ Não Founder + Bộ Não Thương Hiệu)."""
    return (bo_nao / 'ZAIOS.md').is_file() and ((bo_nao / 'data').is_dir() or (bo_nao / 'workspace').is_dir())


def la_tram_so_0(bo_nao: Path, cu: dict | None = None):
    """Nhận diện Trạm số 0 Chủ quyền (nguồn xuất bản skill gốc trong home/skills/): cờ che_do, biến XUONG_TRAM_SO_0, hoặc dấu
    sop-19 trong source_sops của skill video-ngan-nguoi-noi (nguồn gốc skill ở Trạm 0; bản xuất cho khách đã bỏ dấu này).
    Trạm số 0 không bao giờ bị ghi home/skills, vault_skills, .claude/.agents."""
    if (cu or {}).get('che_do') == 'tram-so-0' or os.environ.get('XUONG_TRAM_SO_0') == '1':
        return True
    sk = bo_nao / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md'
    try:
        return sk.is_file() and 'sop-19' in sk.read_text(encoding='utf-8', errors='ignore')[:4000].lower()
    except OSError:
        return False


NGUON_XUONG = 'xuong-video-ai'
VAI_XUONG_MAC_DINH = 'MARKETING_LEAD'


def _doc_frontmatter(nd: str):
    """Đọc frontmatter đơn giản: trả (danh sách khối top-level [(khóa, [dòng...])], thân). Hiểu >-, |, và khối metadata lồng nhau."""
    nd = nd.replace('\r\n', '\n')
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', nd, re.S)
    if not m:
        return [], nd
    khoi, dong = [], m.group(1).splitlines()
    for d in dong:
        if d and not d[0].isspace() and ':' in d:
            khoi.append((d.split(':', 1)[0].strip(), [d]))
        elif khoi:
            khoi[-1][1].append(d)
    return khoi, m.group(2)


def _gia_tri_khoi(dong_khoi):
    """Giá trị chuỗi của một khối top-level (hiểu JSON, nháy, >-, |)."""
    v = dong_khoi[0].split(':', 1)[1].strip()
    if v in ('>', '>-', '|', '|-', '>+', '|+'):
        phan = [x.strip() for x in dong_khoi[1:] if x.strip()]
        return ' '.join(phan) if v.startswith('>') else '\n'.join(phan)
    if v.startswith('"') and v.endswith('"'):
        try:
            return json.loads(v)
        except ValueError:
            return v[1:-1]
    return v.strip("'")


def _nang_frontmatter_home_zaios(nd: str, ten_skill: str, phien_ban: str, vai: str | None = None) -> str:
    """SKILL.md cài vào home/skills/ trên Trạm ZAIOS Khách: frontmatter agentskills.io + metadata chuẩn SOP-03. Giữ trường có sẵn
    (license, metadata cũ...), thêm metadata.nguon = xuong-video-ai, version theo từng skill, owner_agent chỉ khi vai có trong trạm."""
    khoi, than = _doc_frontmatter(nd) if nd.lstrip().startswith('---') else ([], nd.replace('\r\n', '\n'))
    ten, mo_ta, khac, meta = ten_skill, '', [], {}
    for k, dong in khoi:
        if k == 'name':
            ten = _gia_tri_khoi(dong) or ten_skill
        elif k == 'description':
            mo_ta = _gia_tri_khoi(dong)
        elif k == 'metadata':
            for d in dong[1:]:
                if ':' in d and d.strip():
                    kk, vv = d.strip().split(':', 1)
                    meta[kk.strip()] = vv.strip()
        elif k not in ('source_sops',):
            khac += dong
    ver = phien_ban if re.fullmatch(r'\d+\.\d+\.\d+', str(phien_ban or '')) else '1.0.0'
    meta.update({'skill_id': json.dumps(f'skill-{ten_skill}'), 'version': json.dumps(ver), 'status': '"active"',
                 'scope': '"station-global"', 'nguon': json.dumps(NGUON_XUONG)})
    if vai:
        meta['owner_agent'] = json.dumps(vai)
    dau = ['---', f'name: {json.dumps(ten or ten_skill, ensure_ascii=False)}', f'description: {json.dumps(mo_ta, ensure_ascii=False)}',
           *khac, 'metadata:', *[f'  {k}: {v}' for k, v in meta.items()], '---']
    return '\n'.join(dau) + '\n' + than.lstrip('\n')


def _doc_json(p: Path, mac_dinh=None):
    try:
        return json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception:
        return mac_dinh


def vai_tram(bo_nao: Path) -> set:
    """Mã các vai (agent) đã đăng ký trên trạm (home/agents/registry.json)."""
    reg = _doc_json(bo_nao / 'home' / 'agents' / 'registry.json', {})
    ra = set()
    for a in (reg.get('agents') or []) if isinstance(reg, dict) else []:
        if isinstance(a, dict):
            ra |= {str(a.get(k)) for k in ('code', 'id', 'ma') if a.get(k)}
    return ra


def skill_cua_tram(bo_nao: Path, ten: str, sl) -> str | None:
    """Skill trạm cùng tên (không phải của xưởng) thì trả lý do để KHÔNG đè; của xưởng hoặc chưa có thì None."""
    goc = _doc_json(bo_nao / 'home' / 'skills' / 'goc.lock.json', {})
    if ten in ((goc.get('ky_nang') or {}) if isinstance(goc, dict) else {}):
        return 'là kỹ năng gốc của trạm (goc.lock.json)'
    sk = bo_nao / 'home' / 'skills' / ten / 'SKILL.md'
    if not sk.is_file():
        return None
    try:
        dau = sk.read_text(encoding='utf-8', errors='ignore')[:3000]
    except OSError:
        return 'không đọc được'
    if re.search(r'^\s+nguon:\s*"?' + NGUON_XUONG, dau, re.M) or sl._rel(sk) in sl.cu:
        return None  # của xưởng (bản 0.6.0 hoặc bản cài trước đó có vân tay)
    return 'đã có kỹ năng cùng tên không phải của xưởng'


def chep_skill_home_zaios(src_skill: Path, dich_skill: Path, phien_ban: str, sl, vai: str | None = None):
    """Chép trọn skill (SKILL.md chuẩn hóa metadata + scripts/ + references/ + assets/) vào home/skills/<ten-skill> cho Trạm ZAIOS Khách."""
    for f in sorted(src_skill.rglob('*')):
        rel_f = f.relative_to(src_skill)
        if not f.is_file() or an_toan.co_bo_qua(rel_f):
            continue
        dich = dich_skill / rel_f
        if rel_f.as_posix() != 'SKILL.md':
            sl.chep(f, dich)
            continue
        nd_moi = _nang_frontmatter_home_zaios(f.read_text(encoding='utf-8'), src_skill.name, phien_ban, vai)
        b_moi = nd_moi.encode('utf-8')
        h_moi = hashlib.sha256(b_moi).hexdigest()
        rel = sl._rel(dich)
        if dich.is_file():
            h_cu = an_toan.sha(dich)
            if h_cu != h_moi:
                vt = sl.cu.get(rel)
                if vt is None:
                    sl.chua_ro.append(rel)
                    sl._cat(dich, rel)
                elif h_cu != vt:
                    sl.hv_sua.append(rel)
                    sl._cat(dich, rel)
        if not sl.xem:
            dich.parent.mkdir(parents=True, exist_ok=True)
            dich.write_text(nd_moi, encoding='utf-8', newline='\n')
        sl.moi[rel] = h_moi
    return nd_moi if (src_skill / 'SKILL.md').is_file() else None


def xuat_adapter_tram(bo_nao: Path, ten: str, nd_home: str, src_skill: Path, sl):
    """Ghi .claude/skills/<ten> và .agents/skills/<ten> đúng khuôn bộ sinh của trạm (frontmatter rút gọn + dấu AUTO-GENERATED),
    để lần cập nhật sau trạm nhận là tệp của nó, tự sinh lại, không xóa nhầm. Thư mục tài nguyên chép nguyên."""
    khoi, than = _doc_frontmatter(nd_home)
    meta = {}
    for k, dong in khoi:
        if k == 'metadata':
            for d in dong[1:]:
                if ':' in d and d.strip():
                    kk, vv = d.strip().split(':', 1)
                    meta[kk.strip()] = _gia_tri_khoi([f'{kk}: {vv.strip()}'])
    ten_fm = next((_gia_tri_khoi(d) for k, d in khoi if k == 'name'), ten)
    mo_ta = re.sub(r'\s+', ' ', next((_gia_tri_khoi(d) for k, d in khoi if k == 'description'), '')).strip()
    gt = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731
    ngu = ['---', f'name: {gt(ten_fm)}', f'description: {gt(mo_ta)}']
    for k, d in khoi:
        if k in ('license', 'compatibility'):
            ngu.append(f'{k}: {gt(_gia_tri_khoi(d))}')
    ngu.append('metadata:')
    ngu += [f'  {k}: {gt(v)}' for k, v in sorted(meta.items())]
    ngu.append('---')
    lf = nd_home.replace('\r\n', '\n')
    ma = hashlib.sha256((lf if lf.endswith('\n') else lf + '\n').encode('utf-8')).hexdigest()
    noi = '\n'.join(ngu) + f'\n<!-- AUTO-GENERATED từ home/skills/{ten}/SKILL.md · source_hash: {ma} — không sửa tay -->\n\n' \
        + than.replace('\r\n', '\n').lstrip('\n')
    b = (noi if noi.endswith('\n') else noi + '\n').encode('utf-8')
    for goc in ('.claude', '.agents'):
        dich_dir = bo_nao / goc / 'skills' / ten
        d = dich_dir / 'SKILL.md'
        rel = sl._rel(d)
        if d.is_file() and d.read_bytes() != b and not an_toan.la_tu_sinh(d):
            vt = sl.cu.get(rel)
            if vt is None:
                sl.chua_ro.append(rel)
                sl._cat(d, rel)
            elif an_toan.sha(d) != vt:
                sl.hv_sua.append(rel)
                sl._cat(d, rel)
        if not sl.xem:
            d.parent.mkdir(parents=True, exist_ok=True)
            d.write_bytes(b)
        sl.moi[rel] = hashlib.sha256(b).hexdigest()
        for sub in ('references', 'scripts', 'assets'):
            for f in sorted((src_skill / sub).rglob('*')) if (src_skill / sub).is_dir() else []:
                if f.is_file() and not an_toan.co_bo_qua(f.relative_to(src_skill)):
                    sl.chep(f, dich_dir / f.relative_to(src_skill))


def muc_vault_xuong(ten: str, src: Path, nd_home: str, c: dict, vai: str | None, ver: str) -> dict:
    """Một mục vault_skills cho skill của xưởng: tên/nhóm lấy từ catalog.json của gói (đã làm sạch), nhóm mặc định Marketing & Traffic."""
    khoi, _ = _doc_frontmatter(nd_home)
    mo_ta = re.sub(r'\s+', ' ', next((_gia_tri_khoi(d) for k, d in khoi if k == 'description'), '')).strip()
    cat = dict(c.get('catalog') or {})
    cat.pop('projects', None)
    cat.pop('owner_agent', None)
    cat.setdefault('name', ten)
    cat.setdefault('description', mo_ta[:220])
    cat.setdefault('scope', 1)
    cat.setdefault('workstream', 'marketing_traffic')
    cat.setdefault('workflow', {'input': 'Yêu cầu làm video và tư liệu đầu vào hoặc kho tài nguyên Xưởng Video AI',
                                'steps': 'Đọc CHI_MUC_XUONG ➔ Chọn tư liệu kho chuẩn ➔ Dựng Remotion/FFmpeg ➔ Nghiệm thu hình và âm',
                                'output': 'Thành phẩm video MP4 chuẩn 9:16 tại workspace/xuong-video/thanh-pham/'})
    if vai:
        cat['owner_agent'] = vai
    return {'id': ten, **({'owner_agent': vai} if vai else {}), 'path': f'home/skills/{ten}/SKILL.md',
            'has_references': (src / 'references').is_dir(), 'has_scripts': (src / 'scripts').is_dir(), 'has_evals': False,
            'description': mo_ta, 'catalog': cat, 'status': 'active', 'version': ver, 'nguon': NGUON_XUONG}


def dang_ky_vault_tram(bo_nao: Path, muc: dict, xem: bool = False):
    """Ghi/ cập nhật các mục của xưởng trong home/skills/registry.json › vault_skills (tên, nhóm Marketing & Traffic).
    Chỉ sửa mục của xưởng (có nguon = xuong-video-ai, hoặc chưa có); giữ nguyên mọi mục khác và các khóa khác; ghi nguyên tử rồi đọc lại.
    Trả (đã ghi, lý do nếu không)."""
    p = bo_nao / 'home' / 'skills' / 'registry.json'
    reg = _doc_json(p)
    if not isinstance(reg, dict) or not isinstance(reg.get('vault_skills'), list):
        return 0, 'trạm chưa có home/skills/registry.json hợp lệ'
    ds, so_cu = reg['vault_skills'], len(reg['vault_skills'])
    chi = {x.get('id'): i for i, x in enumerate(ds) if isinstance(x, dict)}
    n = 0
    for sid, m in muc.items():
        if sid in chi and ds[chi[sid]].get('nguon') != NGUON_XUONG:
            continue  # mục của trạm cùng tên: không đụng
        if sid in chi:
            ds[chi[sid]] = m
        else:
            ds.append(m)
        n += 1
    if reg.get('total_vault_skills') == so_cu:
        reg['total_vault_skills'] = len(ds)
    if xem or not n:
        return n, None
    tam = p.with_name(p.name + '.xuong-tmp')
    tam.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    os.replace(tam, p)
    doc = _doc_json(p, {})
    if not all(any(x.get('id') == sid for x in doc.get('vault_skills', [])) for sid in muc):
        return 0, 'đã ghi nhưng đọc lại không thấy đủ mục'
    return n, None


def xuong_da_cai(bo_nao: Path):
    """Ngăn xưởng đã cài: thư mục con có xuong.json của bộ cài (kể cả khi học viên đã đổi tên ngăn), hỗ trợ cả Trạm ZAIOS."""
    if la_tram_zaios(bo_nao):
        wz = bo_nao / 'workspace' / 'xuong-video'
        if (wz / 'xuong.json').is_file() and (wz / 'tai-nguyen').is_dir():
            return wz
    ung = sorted(d for d in bo_nao.iterdir() if d.is_dir() and (d / 'xuong.json').is_file() and (d / 'tai-nguyen').is_dir())
    ung.sort(key=lambda d: not d.name.endswith('_XUONG_VIDEO'))
    return ung[0] if ung else None


def tim_xuong(bo_nao: Path):
    """Ngăn xưởng: dùng lại ngăn đã cài; Trạm ZAIOS đặt ở workspace/xuong-video; Bộ Não Đơn Giản đặt ở 08_XUONG_VIDEO."""
    if (d := xuong_da_cai(bo_nao)):
        return d
    if la_tram_zaios(bo_nao):
        return bo_nao / 'workspace' / 'xuong-video'
    so = {int(m.group(1)) for d in bo_nao.iterdir() if d.is_dir() and (m := re.match(r'^(\d{2})_', d.name))}
    n = 8
    while n in so:
        n += 1
    return bo_nao / f'{n:02d}_XUONG_VIDEO'


def chep_khong_de(src: Path, dich: Path):
    """Chép thư mục mẫu: tệp chưa có thì chép, có rồi thì giữ (của học viên)."""
    for f in src.rglob('*'):
        d = dich / f.relative_to(src)
        if f.is_dir():
            d.mkdir(parents=True, exist_ok=True)
        elif not d.exists():
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, d)


def thay_khoi(tep: Path, khoi: str, tao_moi_dau=''):
    """Ghi khối giữa hai dấu XUONG-VIDEO; lần sau thay đúng khối đó, không đụng phần còn lại."""
    cu = tep.read_text(encoding='utf-8') if tep.exists() else tao_moi_dau
    moi = f'{DAU}\n{khoi.strip()}\n{CUOI}'
    if DAU in cu and CUOI in cu:
        cu = cu[:cu.index(DAU)] + moi + cu[cu.index(CUOI) + len(CUOI):]
    else:
        cu = cu.rstrip() + '\n\n' + moi + '\n'
    tep.write_text(cu, encoding='utf-8', newline='\n')


def chuoi_bo_sung(pb, tu, den):
    """Các gói bổ sung nối từ bản học viên đang có tới bản mới nhất (v1→v2→v3). Thiếu một mắt xích thì None (tải gói đủ)."""
    bs = pb.get('goi_bo_sung') or {}
    chuoi, cur = [], tu
    while cur != den:
        g = next((x for x in bs.values() if isinstance(x, dict) and x.get('tu') == cur), None)
        if not g or len(chuoi) > 50:
            return None
        chuoi.append(g)
        cur = g['den']
    return chuoi or None


def tep_cua_goi(nguon: Path, goi_canh: str):
    """Đường dẫn trong zip (tai-nguyen/<loai>/<tep>) mà máy này cần theo chỉ mục mới: cảnh cốt lõi, ảnh cốt lõi, mọi nhạc, tiếng."""
    hop = set()
    for loai in ('canh', 'anh', 'nhac', 'am'):
        p = nguon / 'tai-nguyen' / loai / 'chi-muc.csv'
        if not p.is_file():
            continue
        with open(p, encoding='utf-8-sig') as f:
            for x in csv.DictReader(f):
                if x.get('chu', 'kho') != 'kho':
                    continue
                g = x.get('goi', '')
                if loai == 'canh' and goi_canh not in g.split(';'):
                    continue
                if loai == 'anh' and g != 'cot-loi':
                    continue
                for cot in ('tep', 'xem_truoc'):
                    if x.get(cot):
                        hop.add(f'tai-nguyen/{loai}/{x[cot]}')
    return hop


def ke_hoach_tai(pb, da, goi_canh):
    """Cần tải gì: ('khong', [], 0) | ('bo-sung', [gói...], MB) | ('du', [tên gói...], MB). da = xuong.json đang có."""
    ptn, cu = pb['phien_ban_tai_nguyen'], da.get('phien_ban_tai_nguyen')
    cung_goi = da.get('may', {}).get('goi_tai_nguyen') == goi_canh
    if cu == ptn and cung_goi:
        return 'khong', [], 0
    chuoi = chuoi_bo_sung(pb, cu, ptn) if cu and cung_goi else None
    if chuoi:
        return 'bo-sung', chuoi, sum(g['mb'] for g in chuoi)
    can = [f'kho-canh-{goi_canh}', 'nhac-am']
    if 'anh-cot-loi' in pb['goi_tai_nguyen']:
        can.append('anh-cot-loi')
    return 'du', can, sum(pb['goi_tai_nguyen'][t]['mb'] for t in can)


def goi_nganh_can_tai(pb, da, them_nganh):
    """Danh sách (ma_ng, thong_tin) cần tải mới (theo yêu cầu) hoặc tự động cập nhật (đã cài trên máy mà có bản mới)."""
    gn = pb.get('goi_nganh') or {}
    da_tai = da.get('goi_da_tai') or {}
    can = []
    for ma_ng in them_nganh:
        if ma_ng not in gn:
            cb(f'Không có gói ngành "{ma_ng}". Dùng XUONG_XEM_NGANH=1 để xem danh sách gói ngành có sẵn.')
            continue
        if da_tai.get(f'nganh/{ma_ng}') != gn[ma_ng].get('phien_ban'):
            can.append((ma_ng, gn[ma_ng]))
    for k, v_cu in da_tai.items():
        if k.startswith('nganh/'):
            ma_ng = k.split('/', 1)[1]
            if ma_ng in gn and gn[ma_ng].get('phien_ban') != v_cu and all(m != ma_ng for m, _ in can):
                can.append((ma_ng, gn[ma_ng]))
    return can


def o_trong_gb(p: Path):
    """Dung lượng trống (GB) của ổ chứa p. XUONG_THU_O_TRONG chỉ để thử."""
    return float(os.environ.get('XUONG_THU_O_TRONG') or shutil.disk_usage(p).free / 2 ** 30)


def kiem_o(may: Path, xuong: Path, mb_tai: int):
    """Trước khi tải: gói zip nằm ở thư mục phần mềm, giải nén vào xưởng. Cùng ổ thì cần gấp đôi. Dư thêm 1 GB."""
    if not mb_tai:
        return
    may.mkdir(parents=True, exist_ok=True)
    cung_o = os.path.splitdrive(str(may.resolve()))[0].lower() == os.path.splitdrive(str(xuong.resolve()))[0].lower() if WIN \
        else os.stat(may).st_dev == os.stat(xuong).st_dev
    for noi, can in ([(xuong, mb_tai * 2)] if cung_o else [(may, mb_tai), (xuong, mb_tai)]):
        con = o_trong_gb(noi)
        if con < can / 1024 + 1:
            dung(f'Ổ chứa {noi} còn {con:.1f} GB, cần khoảng {can / 1024 + 1:.1f} GB để tải và giải nén {mb_tai} MB tài nguyên. '
                 'Dọn bớt ổ (đổ Thùng rác, xóa video cũ không cần) rồi gõ lại lệnh cập nhật. Chưa có gì bị thay đổi.')


def _co_san_4_ngan(xuong: Path):
    """Kiểm tra 4 ngăn canh, anh, nhac, am đã có sẵn tệp hoặc junction chưa."""
    for loai in ('canh', 'anh', 'nhac', 'am'):
        d = xuong / 'tai-nguyen' / loai
        if not d.exists():
            return False
        if d.is_symlink() or getattr(d, 'is_junction', lambda: False)():
            continue
        if not any(f.is_file() and 'cua-toi' not in f.parts and f.name not in ('chi-muc.csv', 'CHI_MUC.md') for f in d.rglob('*')):
            return False
    return True


def tai_nguyen(nguon: Path, may: Path, xuong: Path, goi_canh: str, sl=None, them_nganh=(), tram_0: bool = False):
    pb = json.loads((nguon / 'PHIEN_BAN.json').read_text(encoding='utf-8'))
    da = json.loads((xuong / 'xuong.json').read_text(encoding='utf-8')) if (xuong / 'xuong.json').exists() else {}
    ptn = pb['phien_ban_tai_nguyen']
    bo_qua_r2 = tram_0 or da.get('che_do') == 'tram-so-0'
    if bo_qua_r2:
        da_tai = dict(da.get('goi_da_tai') or {})
        da_tai['cot-loi'] = ptn
        for ma_ng, g_ng in (pb.get('goi_nganh') or {}).items():
            da_tai[f'nganh/{ma_ng}'] = g_ng.get('phien_ban', ptn)
        print(f'✔ Trạm số 0: giữ nguyên kho tài nguyên/junction tại chỗ ({ptn}), không tải zip từ R2')
    else:
        kieu, ds, mb_tai = ke_hoach_tai(pb, da, goi_canh)
        ng_can = goi_nganh_can_tai(pb, da, them_nganh)
        mb_ng = sum(g.get('mb', 0) for _, g in ng_can)
        kiem_o(may, xuong, mb_tai + mb_ng)
        chuoi = ds if kieu == 'bo-sung' else None
        can = ds if kieu == 'du' else []
        if kieu == 'khong':
            print(f'✔ tài nguyên cốt lõi {ptn} đã có, bỏ qua tải')
        elif chuoi:
            # Đang ở bản cũ: chỉ tải gói bổ sung (tệp mới/đổi), lọc theo gói nhẹ/đủ bằng chỉ mục mới của kho
            hop = tep_cua_goi(nguon, goi_canh)
            for g in chuoi:
                print(f'Tải gói bổ sung {g["tu"]} → {g["den"]} ({g["mb"]} MB)...', flush=True)
                z = tai(g['url'], may / 'tai-ve' / Path(g['url']).name, sha=g['sha256'], ten=f'bổ sung {g["den"]}')
                moi = 0
                with zipfile.ZipFile(z) as zf:
                    for m in zf.infolist():
                        if m.is_dir() or 'cua-toi' in m.filename or m.filename not in hop:
                            continue
                        d = xuong / m.filename
                        d.parent.mkdir(parents=True, exist_ok=True)
                        d.unlink(missing_ok=True)  # tệp có thể là liên kết cứng sang bộ não cũ: ghi tệp mới, không sửa tại chỗ
                        with zf.open(m) as s, open(d, 'wb') as o:
                            shutil.copyfileobj(s, o, 1 << 20)
                        moi += 1
                print(f'✔ bổ sung {g["den"]}: {moi} tệp mới hoặc đã đổi')
                z.unlink()
        else:
            for ten in can:
                g = pb['goi_tai_nguyen'][ten]
                print(f'Tải gói {ten} ({g["mb"]} MB)...', flush=True)
                z = tai(g['url'], may / 'tai-ve' / Path(g['url']).name, sha=g['sha256'], ten=ten)
                moi = giu = 0
                with zipfile.ZipFile(z) as zf:
                    for m in zf.infolist():
                        if m.is_dir() or 'cua-toi' in m.filename:
                            continue
                        d = xuong / m.filename
                        if khop_tep_zip(d, m):
                            giu += 1
                            continue
                        d.parent.mkdir(parents=True, exist_ok=True)
                        d.unlink(missing_ok=True)  # tệp có thể là liên kết cứng sang bộ não cũ: ghi tệp mới, không sửa tại chỗ
                        with zf.open(m) as s, open(d, 'wb') as o:
                            shutil.copyfileobj(s, o, 1 << 20)
                        moi += 1
                print(f'✔ {ten}: {moi} tệp mới, {giu} tệp đã có')
                z.unlink()  # gói zip đã giải nén, xóa cho nhẹ máy

        # Gói mở rộng theo ngành (chỉ tải ngành học viên yêu cầu hoặc đã cài trước đó mà có bản mới)
        da_tai = dict(da.get('goi_da_tai') or {})
        da_tai['cot-loi'] = ptn
        for ma_ng, g in ng_can:
            print(f'Tải gói ngành {g.get("ten", ma_ng)} ({g["mb"]} MB)...', flush=True)
            z = tai(g['url'], may / 'tai-ve' / Path(g['url']).name, sha=g['sha256'], ten=f'ngành {ma_ng}')
            moi = giu = 0
            with zipfile.ZipFile(z) as zf:
                for m in zf.infolist():
                    if m.is_dir() or 'cua-toi' in m.filename:
                        continue
                    d = xuong / m.filename
                    if khop_tep_zip(d, m):
                        giu += 1
                        continue
                    d.parent.mkdir(parents=True, exist_ok=True)
                    d.unlink(missing_ok=True)
                    with zf.open(m) as s, open(d, 'wb') as o:
                        shutil.copyfileobj(s, o, 1 << 20)
                    moi += 1
            print(f'✔ ngành {ma_ng}: {moi} tệp mới, {giu} tệp đã có')
            z.unlink()
            da_tai[f'nganh/{ma_ng}'] = g['phien_ban']

    # Chỉ mục: chỉ ghi các dòng của gói cốt lõi + gói ngành đã cài (hoặc tệp đã có sẵn trên máy từ v2) + giữ nguyên đồ học viên
    for loai in ('canh', 'anh', 'nhac', 'am'):
        src_csv = nguon / 'tai-nguyen' / loai / 'chi-muc.csv'
        if not src_csv.is_file():
            continue
        dich = xuong / 'tai-nguyen' / loai
        dich.mkdir(parents=True, exist_ok=True)
        with open(src_csv, encoding='utf-8-sig') as f:
            r = csv.DictReader(f)
            cot = r.fieldnames
            kho = []
            for x in r:
                g = x.get('goi', '')
                if bo_qua_r2:
                    chon = True
                elif loai == 'canh':
                    chon = (goi_canh in g.split(';')) or (g in da_tai) or (dich / x['tep']).exists()
                elif loai == 'anh':
                    chon = (g == 'cot-loi') or (g in da_tai) or (dich / x['tep']).exists()
                else:
                    chon = True
                if chon:
                    kho.append(x)
        hv = []
        if (dich / 'chi-muc.csv').exists():
            # Giữ MỌI dòng không phải của kho (kể cả dòng học viên ghi thiếu nhãn chu=hoc-vien); cất bản cũ trước khi ghi lại
            with open(dich / 'chi-muc.csv', encoding='utf-8-sig') as f:
                ma_kho = {x['ma'] for x in kho}
                hv = [x for x in csv.DictReader(f) if (x.get('chu') or '').strip() != 'kho' and x.get('ma') not in ma_kho]
            if hv and sl:
                sl.cat_truoc_khi_ghi(dich / 'chi-muc.csv')
        with open(dich / 'chi-muc.csv', 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=cot, extrasaction='ignore')
            w.writeheader()
            w.writerows(kho + hv)
        if not bo_qua_r2:
            thieu = [x['ma'] for x in kho if x.get('trang_thai', 'dung') == 'dung' and not (dich / x['tep']).exists()]
            if thieu:
                cb(f'{loai}: {len(thieu)} tệp trong chỉ mục chưa có trên máy ({", ".join(thieu[:5])}...)')
        (dich / 'cua-toi').mkdir(exist_ok=True)
    # Sinh CHI_MUC.md từ chỉ mục vừa ghi, bằng đúng hàm của người làm kho
    os.environ['XUONG_REPO'] = str(xuong)
    sys.path.insert(0, str(nguon / 'cong-cu'))
    import importlib
    import chung as kho_chung
    kho_chung = importlib.reload(kho_chung)  # đường dẫn đọc lúc nạp: nạp lại cho đúng xưởng này
    for loai in ('canh', 'anh', 'nhac', 'am'):
        kho_chung.sinh_md(loai)
    return ptn, da_tai


VAI_THEO_SO = {'01': 'ho-so', '02': 'san-pham', '03': 'khach-hang', '04': 'giong-van', '05': 'quy-trinh', '06': 'media', '07': 'cong-ty'}


def ban_do_bo_nao(bo_nao: Path, xuong: Path):
    """Dò ngăn thật của bộ não (hỗ trợ cả Bộ Não Đơn Giản lẫn Trạm ZAIOS 2 mặt phẳng), ghi BAN_DO_BO_NAO.md; giữ phần tự gán vai."""
    p = xuong / 'BAN_DO_BO_NAO.md'
    giu = ''
    if p.exists() and 'Học viên đã trả lời' in (cu := p.read_text(encoding='utf-8')):
        giu = cu[cu.index('Học viên đã trả lời'):]
    if la_tram_zaios(bo_nao):
        bk = bo_nao / 'data' / 'omnihub' / 'brands_knowledge'
        brands = sorted(d.name for d in bk.iterdir() if d.is_dir()) if bk.is_dir() else []
        ds_th = ', '.join(f'`{b}`' for b in brands) if brands else '(chưa phát hiện thương hiệu trong `data/omnihub/brands_knowledge/`)'
        p.write_text('\n'.join([
            '# BẢN ĐỒ BỘ NÃO — CHẾ ĐỘ TRẠM ZAIOS (2 MẶT PHẲNG: FOUNDER + THƯƠNG HIỆU)', '',
            f'> Ngày dò: {time.strftime("%Y-%m-%d")}. **Loại trạm: ZAIOS.** Tuân thủ tuyệt đối `ZAIOS.md` (không đọc `app/`, `bin/`, `licensing/`, `runtime/`).',
            '> Nguyên tắc Zero Blind Scan: rút 3–5 từ khóa từ lời/chủ đề video, chỉ tra qua chỉ mục và tìm kiếm, không quét mù thư mục.', '',
            '## Lớp A — Bộ Não Founder (cá nhân người nói: câu chuyện, định hướng, thành tích, ảnh cá nhân)',
            '| Vai trò | Nguồn tra cứu nhanh trên ZAIOS | Cách đọc tiết kiệm token |',
            '|---|---|---|',
            '| `ho-so`, `giong-van`, `cau-chuyen` | Founder OS (`ZAIOS.md` mục 2) | Ưu tiên công cụ MCP `zaios_find` nếu phiên có; không thì chạy ở thư mục gốc trạm `python -B -m app.zaios_core daily --ai claude-code/anthropic find "<từ_khóa>"` (hoặc `brief`, `life-map`; trên Antigravity đổi thành `--ai anti-gravity/google`) |',
            '| `media` (ảnh/video cá nhân) | `home/assets/`, `exports/kho_anh/`, `workspace/*/resources/`, `<XUONG>/anh-video-cua-toi/` | Ưu tiên đọc tệp chỉ mục `CHI_MUC_MEDIA.md` (nếu có) trước khi mở ảnh |', '',
            '## Lớp B — Bộ Não Thương Hiệu (9 ngăn tri thức sản phẩm, khóa học, khách hàng, ảnh sự kiện)',
            f'- **Các thương hiệu phát hiện được:** {ds_th}.',
            '- Nếu có từ 2 thương hiệu trở lên, hỏi đúng **1 câu**: *"Video này làm cho thương hiệu nào?"*, rồi kết hợp **Lớp A (Founder) + Lớp B (Thương hiệu đã chọn)**.',
            '| Vai trò | Nguồn tra cứu nhanh trên ZAIOS | Cách đọc tiết kiệm token |',
            '|---|---|---|',
            '| `san-pham`, `khach-hang`, `quy-trinh`, `cong-ty` | `data/omnihub/brands_knowledge/<brand_id>/brain/` | Ưu tiên gọi `GET /api/v1/brands/<brand_id>/brain/search?q=<từ_khóa>`; khi server tắt thì đọc `_index.json` rồi mở đúng 1–3 tệp khớp |',
            '| `media` (ảnh/tư liệu thương hiệu) | `data/omnihub/media_vault/<brand_id>/`, `workspace/<du-an>/resources/` | Ưu tiên đọc chỉ mục `CHI_MUC_MEDIA.md` hoặc tên tệp trước khi mở ảnh |', '',
            giu or 'Học viên đã trả lời gán vai trò (giữ lại khi dò lại):\n| Ngăn | Vai trò | Ngày |\n|---|---|---|\n']), encoding='utf-8', newline='\n')
        return
    idx = (bo_nao / 'INDEX.md').read_text(encoding='utf-8', errors='replace').splitlines() if (bo_nao / 'INDEX.md').exists() else []
    dong = []
    for d in sorted(x for x in bo_nao.iterdir() if x.is_dir() and re.match(r'^\d{2}_', x.name) and x != xuong):
        mo_ta = next((re.sub(r'[`*\[\]|#>-]+', ' ', l).replace(d.name, '').strip(' :—–./') for l in idx if d.name in l), '')
        dong.append(f'| {VAI_THEO_SO.get(d.name[:2], "khac")} | {d.name}/ | {mo_ta[:120]} |')
    p.write_text('\n'.join([
        '# BẢN ĐỒ BỘ NÃO (bộ cài tự dò, AI đọc khi cần lời và dữ liệu cho video)', '',
        f'> Ngày dò: {time.strftime("%Y-%m-%d")}. **Loại trạm: Bộ Não Đơn Giản.** Khi `INDEX.md` của bộ não mới hơn ngày này, AI dò lại trước khi làm video.',
        '> Lời video chỉ lấy từ các ngăn dưới đây, không bịa. Thiếu thì hỏi, rồi đề nghị lưu vào đúng ngăn.', '',
        '| Vai trò | Ngăn thật trong bộ não | Mô tả từ INDEX.md |', '|---|---|---|', *dong, '',
        giu or 'Học viên đã trả lời gán vai trò (giữ lại khi dò lại):\n| Ngăn | Vai trò | Ngày |\n|---|---|---|\n']), encoding='utf-8', newline='\n')


def chi_muc_xuong(src: Path, dich: Path):
    """CHI_MUC_XUONG.md: mục 1–4 của bộ cài (thay mới), mục 5 của học viên (giữ)."""
    moi = src.read_text(encoding='utf-8')
    if dich.exists():
        cu = dich.read_text(encoding='utf-8')
        if '\n## 5.' in cu and '\n## 5.' in moi:
            moi = moi[:moi.index('\n## 5.')] + cu[cu.index('\n## 5.'):]
    dich.write_text(moi, encoding='utf-8', newline='\n')


def khoi_claude(xuong: Path, cfg: dict, bo_nao: Path | None = None):
    py = cfg['python']
    ten = xuong.relative_to(bo_nao).as_posix() if bo_nao else xuong.name
    return f"""## Xưởng Video AI (bộ cài ghi, cập nhật sẽ thay khối này)

- Mọi việc làm video: đọc `{ten}/CHI_MUC_XUONG.md` trước tiên, rồi dùng đúng skill đã cài trong `.claude/skills/` (hoặc `.agents/skills/` trên Antigravity/Codex).
- Chọn cảnh, ảnh minh họa, nhạc, tiếng hiệu ứng qua `{ten}/tai-nguyen/<canh|anh|nhac|am>/CHI_MUC.md`; xem ảnh `tai-nguyen/<canh|anh>/xem-truoc/<mã>.jpg` khi cần nhìn. Không mở lần lượt từng video, không đọc lướt thư mục phần mềm của xưởng.
- Lời trong video lấy từ các ngăn của bộ não (xem `{ten}/BAN_DO_BO_NAO.md`). Không bịa; thiếu thì hỏi.
- Trước việc cần tài khoản, khóa hay máy mạnh: kiểm theo `{ten}/CHUAN_BI_THEM.md`. Đủ thì làm luôn theo ý người dùng; thiếu thì báo cần chuẩn bị gì, có tốn phí không, và đề xuất cách làm được ngay với thứ đang có.
- Chạy script của skill xưởng bằng Python riêng của xưởng: `"{py}"` (ví dụ `"{py}" -X utf8 .claude/skills/video-ngan-nguoi-noi/scripts/bni.py ...`). FFmpeg và Node của xưởng ghi trong `.claude/xuong-video.json` và `.agents/xuong-video.json` mục `bin`.
- Mỗi video một thư mục `{ten}/du-an/<ngày>_<tên>/`; thành phẩm chép ra `{ten}/thanh-pham/`. Cấu hình riêng lưu ở `{ten}/cau-hinh/`.
- Thứ có chữ `cua-toi` hoặc dòng `chu=hoc-vien` là của người dùng: không xóa, không ghi đè. Muốn đổi cách làm thì ghi vào `{ten}/mau-cua-toi/`, không sửa skill gốc.
- Tự động gợi ý gói tài nguyên ngành (học viên không cần nhớ lệnh): mặc định máy có sẵn Kho Chung; khi làm video mà nghề/chủ đề của người dùng khớp 1 trong 15 ngành trong `{ten}/xuong.json › goi_nganh_co_san` nhưng chưa có trong `goi_da_tai`, hãy chủ động gợi ý ngắn 1 câu hỏi người dùng có muốn tải thêm gói ảnh & video ngành đó (~vài chục MB) về dùng luôn hay dựng ngay bằng kho chung.
- Đồng bộ / cập nhật xưởng & gói ngành: khi người dùng nhắn "đồng bộ tài nguyên video", "đồng bộ video", "cập nhật xưởng", "/cap-nhat-xuong", "xem kho ngành" hoặc "tải gói ngành <tên>" → chạy ngay skill `cap-nhat-xuong` (tự xem trước bản mới và các gói ngành từ GitHub/R2, hỏi OK rồi cập nhật, giữ nguyên dữ liệu học viên; lệnh cài dự phòng nằm ở cuối `{ten}/CHI_MUC_XUONG.md`)."""


def dung_thu(xuong: Path, may: Path):
    """Dựng thử 3 giây từ 1 cảnh + nhạc để chắc FFmpeg, kho tài nguyên chạy được."""
    with open(xuong / 'tai-nguyen' / 'canh' / 'chi-muc.csv', encoding='utf-8-sig') as f:
        c = next((x for x in csv.DictReader(f) if (xuong / 'tai-nguyen' / 'canh' / x['tep']).exists()), None)
    with open(xuong / 'tai-nguyen' / 'nhac' / 'chi-muc.csv', encoding='utf-8-sig') as f:
        n = next((x for x in csv.DictReader(f) if (xuong / 'tai-nguyen' / 'nhac' / x['tep']).exists()), None)
    if not c or not n:
        cb('Không dựng thử được: thiếu cảnh hoặc nhạc.')
        return False
    ra = may / 'dung-thu.mp4'
    r = chay(['ffmpeg', '-y', '-v', 'error', '-i', xuong / 'tai-nguyen' / 'canh' / c['tep'], '-i', xuong / 'tai-nguyen' / 'nhac' / n['tep'],
              '-t', '3', '-c:v', 'libx264', '-preset', 'veryfast', '-c:a', 'aac', '-shortest', ra], capture_output=True, text=True)
    if r.returncode or not ra.exists():
        cb(f'Dựng thử hỏng: {r.stderr[-300:]}')
        return False
    ra.unlink()
    return True


# ---------------------------------------------------------------- chính

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bo-nao', required=True)
    ap.add_argument('--may', required=True)
    ap.add_argument('--nguon', required=True)
    ap.add_argument('--uv', required=True)
    ap.add_argument('--goi', choices=['nhe', 'du'])
    a = ap.parse_args()
    bo_nao, may, nguon = Path(a.bo_nao).resolve(), Path(a.may).resolve(), Path(a.nguon).resolve()
    pb = json.loads((nguon / 'PHIEN_BAN.json').read_text(encoding='utf-8'))

    # Cập nhật thường xuyên (/cap-nhat-xuong): đã đúng bản mới nhất và còn nguyên thì báo một dòng, không đụng gì.
    # XUONG_CAI_LAI=1 (người dùng nói "cài lại xưởng") thì chạy đủ các bước để sửa máy.
    # XUONG_XEM=1: chỉ xem trước sẽ làm gì, không thay đổi gì (Claude cho học viên xem rồi hỏi OK).
    # XUONG_DON_BAN_CU=1: học viên đã OK dọn bộ cài cũ ngày 24/11 (cứu đồ học viên trước, rồi Thùng rác).
    xem, don = bool(os.environ.get('XUONG_XEM')), bool(os.environ.get('XUONG_DON_BAN_CU'))
    xem_nganh = bool(os.environ.get('XUONG_XEM_NGANH'))
    them_nganh = [x.strip() for x in (os.environ.get('XUONG_THEM_NGANH') or '').split(',') if x.strip()]
    x0 = xuong_da_cai(bo_nao)
    cu = json.loads((x0 / 'xuong.json').read_text(encoding='utf-8')) if x0 else {}
    if xem_nganh:
        gn = pb.get('goi_nganh') or {}
        da_tai = cu.get('goi_da_tai') or {}
        print('\n== GÓI TÀI NGUYÊN MỞ RỘNG THEO NGÀNH ==')
        if not gn:
            print('(Chưa có gói ngành nào trong phiên bản này.)')
        for ma_ng, g in sorted(gn.items()):
            tt = f'✔ đã tải ({da_tai[f"nganh/{ma_ng}"]})' if f'nganh/{ma_ng}' in da_tai else 'chưa tải'
            print(f'  - {ma_ng:15s} | {g["ten"]:35s} | {g.get("so_anh", 0):3d} ảnh, {g.get("so_canh", 0):3d} cảnh | ~{g["mb"]:3d} MB | {tt}')
        return 0
    ban_cu = cu.get('ngay_cai') and cu.get('phien_ban')
    tram_0 = la_tram_so_0(bo_nao, cu)
    tram_khach = la_tram_zaios(bo_nao) and not tram_0
    # Bộ não cũ (bản cài trước 0.6.0 ở Bộ Não Đơn Giản): chỉ dò (đọc) trên Trạm ZAIOS khách, chưa chuyển và khách chưa bỏ qua
    bo_qua_cu = bool(os.environ.get('XUONG_BO_QUA_BO_NAO_CU')) or bool(cu.get('bo_nao_cu'))
    ung_vien = an_toan.tim_bo_nao_cu(bo_nao, may) if (tram_khach and not bo_qua_cu) else []
    tat_cu = os.environ.get('XUONG_TAT_BO_NAO_CU') == '1'  # khách đã OK tắt xưởng ở bộ não cũ
    ghi_cu = cu.get('bo_nao_cu') or {}
    cho_tat = None
    if tat_cu and tram_khach and ghi_cu.get('tu') and not ghi_cu.get('da_tat') and (x_cu := an_toan._xuong_trong(Path(ghi_cu['tu']))):
        cho_tat = {'bo_nao': Path(ghi_cu['tu']), 'xuong': x_cu, 'nguon': 'đã chuyển lần trước'}
    cfg0 = bo_nao / '.claude' / 'xuong-video.json'
    cfg0_ag = bo_nao / '.agents' / 'xuong-video.json'
    try:
        py_ok = cfg0.is_file() and cfg0_ag.is_file() and Path(json.loads(cfg0.read_text(encoding='utf-8'))['python']).exists()
        if tram_0:
            sk_ok = ((bo_nao / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md').is_file()
                     or (bo_nao / '.agents' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md').is_file())
        else:
            sk_ok = ((bo_nao / '.claude' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md').is_file()
                     and (bo_nao / '.agents' / 'skills' / 'cap-nhat-xuong' / 'SKILL.md').is_file()
                     and (not (la_tram_zaios(bo_nao) and (bo_nao / 'home').is_dir())
                          or (bo_nao / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md').is_file()
                          and (bo_nao / '.claude' / 'rules' / 'xuong-video.md').is_file()))
        con_nguyen = py_ok and sk_ok
    except Exception:
        con_nguyen = False
    vet = an_toan.do_ban_cu(bo_nao, nguon)
    ng_can_truoc = [] if tram_0 else goi_nganh_can_tai(pb, cu, them_nganh)
    moi_nhat = (not os.environ.get('XUONG_CAI_LAI') and not ng_can_truoc and con_nguyen and not ung_vien and not cho_tat and ban_cu == pb['phien_ban']
                and cu.get('phien_ban_tai_nguyen') == pb['phien_ban_tai_nguyen'])
    if xem:
        return xem_truoc(pb, cu, ban_cu, moi_nhat, bo_nao, x0, nguon, vet, a.goi, tram_0=tram_0, ng_can_truoc=ng_can_truoc, ung_vien=ung_vien)
    if moi_nhat:
        print(f'\n✔ ĐÃ LÀ BẢN MỚI NHẤT (mã {pb["phien_ban"]}, tài nguyên {pb["phien_ban_tai_nguyen"]}). Không có gì mới, không cần làm gì.')
        return bao_ban_cu(vet, don, x0, nguon)

    chon_cu = None
    if ung_vien:
        buoc('0/7 Bộ não cũ')
        if len(ung_vien) > 1:
            print('⚠ Máy này có nhiều hơn một bộ não đã cài xưởng bản cũ:')
            for c in ung_vien:
                print('   -', an_toan.mo_ta_bo_nao_cu(c))
            print('CHƯA CÀI GÌ (chưa đổi gì trên máy). Claude: hỏi anh/chị bộ não nào là bộ đang dùng chính, rồi chạy lại đúng lệnh cài với '
                  'XUONG_BO_NAO_CU=<đường dẫn bộ não đó>. Nếu anh/chị không muốn chuyển gì, chạy lại với XUONG_BO_QUA_BO_NAO_CU=1.')
            return 0
        chon_cu = ung_vien[0]
        print('✔ Thấy bộ não cũ đã cài xưởng:', an_toan.mo_ta_bo_nao_cu(chon_cu))
        print('   Sẽ CHÉP sang xưởng mới (dự án, thành phẩm, ảnh riêng, cấu hình, hồ sơ kênh, kho tài nguyên khỏi tải lại). Bộ não cũ giữ nguyên.')

    buoc('1/7 Kiểm máy')
    ram, gpu = ram_gb(), co_gpu()
    trong = shutil.disk_usage(bo_nao).free / 2 ** 30
    # Chọn gói cảnh theo ổ trống, không theo RAM: cảnh chỉ chiếm ổ, mỗi video dùng vài cảnh (đổi 25/11/2026; trước đây
    # máy dưới 16 GB RAM, tức đa số học viên, chỉ nhận 64 cảnh). Đang dùng gói nhẹ mà nay đủ ổ thì lên gói đủ một lần.
    goi_cu = ((chon_cu or {}).get('xuong') and json.loads((chon_cu['xuong'] / 'xuong.json').read_text(encoding='utf-8')).get('may', {}).get('goi_tai_nguyen')) or None
    goi_canh = a.goi or goi_cu or ('du' if trong >= 6 else 'nhe')
    print(f'Hệ điều hành {platform.system()} {platform.release()} · RAM {ram} GB · ổ bộ não còn {trong:.0f} GB · '
          f'{"có" if gpu else "không có"} GPU NVIDIA → kho cảnh gói "{goi_canh}"')
    if trong < 2:
        dung(f'Ổ chứa bộ não chỉ còn {trong:.1f} GB. Cần ít nhất 2 GB trống.')
    if any(k in str(bo_nao).lower() for k in DONG_BO):
        cb('Bộ não đang nằm trong thư mục đồng bộ mây (OneDrive, Google Drive, iCloud, Dropbox). Xưởng sẽ thêm 1–2 GB tài nguyên '
           'và video: đồng bộ chậm, tốn dung lượng mây, có lúc tệp "chỉ trên mây" làm dựng lỗi. Nên chuyển bộ não ra thư mục '
           'thường (ví dụ D:\\Bo-Nao-AI) rồi cập nhật lại. Claude: chỉ giải thích, không tự chuyển.')
    if ram < 8:
        cb(f'Máy có {ram} GB RAM (nên từ 8 GB). Vẫn làm được video BNI, edit video ngắn nhưng chậm: khi dựng hãy đóng bớt '
           f'Chrome và ứng dụng khác. Dùng mô hình nghe giọng nhỏ "small" cho vừa máy.')

    buoc('2/7 Phần mềm (FFmpeg, Node, thư viện Python)')
    bin_ = ffmpeg_node(may)
    thu_vien(a.uv, gpu)

    buoc('3/7 Bộ dựng video Remotion')
    try:
        eng = engine(nguon, may, bo_nao, tram_0)
    except TypeError:
        eng = engine(nguon, may)

    buoc('4/7 Ngăn xưởng trong bộ não')
    xuong = tim_xuong(bo_nao)
    mau = nguon / 'xuong-mau' / '08_XUONG_VIDEO'
    sl = an_toan.SaoLuu(bo_nao, xuong)
    # Trạm ZAIOS khách: kỹ năng trạm cùng tên thì không đè (kể cả khi chuyển đồ từ bộ não cũ)
    xung_dot = {}
    if tram_khach:
        for gj in sorted((nguon / 'goi').glob('*/goi.json')):
            for sk_ten in json.loads(gj.read_text(encoding='utf-8')).get('skills', []):
                if (ly_do := skill_cua_tram(bo_nao, sk_ten, sl)):
                    xung_dot[sk_ten] = ly_do
    kq_cu = None
    if chon_cu:
        kq_cu = an_toan.chuyen_tu_bo_nao_cu(chon_cu, xuong, bo_nao, nguon, (bo_nao / 'home' / 'skills'), tranh_skill=set(xung_dot),
                                            o_trong_gb=o_trong_gb)
        print(f'✔ đã chép từ bộ não cũ: {kq_cu["tep"]} tệp của anh/chị, {kq_cu["dong_chi_muc"]} dòng chỉ mục riêng, '
              f'kho tài nguyên {kq_cu["kho_lien_ket"]} liên kết + {kq_cu["kho_chep"]} chép'
              + (' (khỏi tải lại)' if kq_cu['kho_day_du'] else ''))
        for x in kq_cu['ghi_chu']:
            cb(x)
    chep_khong_de(mau, xuong)
    if kq_cu and kq_cu['kho_day_du'] and kq_cu['xj_cu'].get('phien_ban_tai_nguyen'):
        xjm = json.loads((xuong / 'xuong.json').read_text(encoding='utf-8'))
        xjm.update({'phien_ban_tai_nguyen': kq_cu['xj_cu']['phien_ban_tai_nguyen'], 'goi_da_tai': kq_cu['xj_cu'].get('goi_da_tai') or {},
                    'may': {**(xjm.get('may') or {}), 'goi_tai_nguyen': goi_canh}})
        (xuong / 'xuong.json').write_text(json.dumps(xjm, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    chi_muc_xuong(mau / 'CHI_MUC_XUONG.md', xuong / 'CHI_MUC_XUONG.md')
    sl.chep(mau / 'CHUAN_BI_THEM.md', xuong / 'CHUAN_BI_THEM.md')
    ban_do_bo_nao(bo_nao, xuong)
    for d in ('du-an', 'thanh-pham', 'anh-video-cua-toi', 'cau-hinh'):
        (xuong / d).mkdir(exist_ok=True)
    hs = xuong / 'ho-so-kenh.json'
    if not hs.exists():
        shutil.copy2(nguon / 'goi' / 'video-nguoi-noi' / 'skills' / 'video-ngan-nguoi-noi' / 'references' / 'ho-so-kenh.mau.json', hs)
    print('✔ ngăn xưởng:', xuong)

    buoc('5/7 Kho tài nguyên (cảnh, ảnh, nhạc, tiếng)')
    ptn, da_tai = tai_nguyen(nguon, may, xuong, goi_canh, sl, them_nganh, tram_0=tram_0)

    buoc('6/7 Skill, agent, mô hình nghe lời')
    claude = bo_nao / '.claude'
    agents_dir = bo_nao / '.agents'
    home_skills = (bo_nao / 'home' / 'skills') if tram_khach else None
    goi_da, da_chep, vault_muc, agent_ok, agent_bo = [], [], {}, [], []
    dk_skill = {}
    vai_co = vai_tram(bo_nao) if tram_khach else set()
    for gj in sorted((nguon / 'goi').glob('*/goi.json')):
        g = json.loads(gj.read_text(encoding='utf-8'))
        cat_goi = (_doc_json(gj.parent / 'catalog.json', {}) or {}).get('skills', {})
        for s in g.get('skills', []):
            if not tram_0:
                if tram_khach:
                    if s in xung_dot:
                        cb(f'Kỹ năng "{s}" {xung_dot[s]}: giữ nguyên của trạm, xưởng không ghi đè.')
                        continue
                    c = cat_goi.get(s) or {}
                    vai = (c.get('catalog') or {}).get('owner_agent') or VAI_XUONG_MAC_DINH
                    vai = vai if vai in vai_co else None
                    ver = c.get('version') or pb['phien_ban']
                    nd_home = chep_skill_home_zaios(gj.parent / 'skills' / s, home_skills / s, ver, sl, vai)
                    xuat_adapter_tram(bo_nao, s, nd_home, gj.parent / 'skills' / s, sl)
                    vault_muc[s] = muc_vault_xuong(s, gj.parent / 'skills' / s, nd_home, c, vai, ver)
                else:
                    sl.chep_thu_muc(gj.parent / 'skills' / s, claude / 'skills' / s)
                    sl.chep_thu_muc(gj.parent / 'skills' / s, agents_dir / 'skills' / s)
            da_chep.append(s)
            dk = g.get('dieu_kien_theo_skill', {})
            if dk.get(s) or dk.get('*'):
                dk_skill[s] = dk.get(s) or dk.get('*')
        if not tram_0:
            for f in sorted((gj.parent / 'agents').glob('*.md')):
                dich_ag = claude / 'agents' / f.name
                if tram_khach and an_toan.la_tu_sinh(dich_ag):
                    agent_bo.append(f.stem)  # vai của trạm cùng tên: không đè, không gắn dấu cho agent xưởng
                    continue
                sl.chep(f, dich_ag)
                agent_ok.append(f.stem)
        goi_da.append(g['ma'])
        if not tram_0:
            noi_cai = 'home/skills + .claude/skills + .agents/skills' if tram_khach else 'Claude + Antigravity'
            print(f'✔ gói {g["ma"]}: {len(g.get("skills", []))} skill ({noi_cai}), {len(list((gj.parent / "agents").glob("*.md")))} agent')
    if agent_bo:
        cb(f'{len(agent_bo)} agent của xưởng trùng tên vai của trạm ({", ".join(agent_bo[:3])}...): giữ nguyên vai của trạm, không ghi đè.')
    vault_ghi = 0
    if tram_0:
        print('✔ Trạm số 0: giữ nguyên skill gốc trong home/skills/, .claude/skills/ và .agents/skills/ (không ghi đè ngược)')
    else:
        sl.ghi()
        if tram_khach:
            vault_ghi, vl = dang_ky_vault_tram(bo_nao, vault_muc)
            if vl:
                cb(f'Chưa đăng ký được kỹ năng vào sổ của trạm ({vl}): kỹ năng vẫn chạy được, nhưng màn Quy Trình có thể hiện tên mã.')
            else:
                print(f'✔ đã đăng ký {vault_ghi} kỹ năng vào sổ kỹ năng của trạm (nhóm Marketing & Traffic)')
    if sl.hv_sua:
        cb(f'Anh/chị đã sửa {len(sl.hv_sua)} tệp gốc của xưởng ({", ".join(sl.hv_sua[:3])}{"..." if len(sl.hv_sua) > 3 else ""}). '
           f'Bản mới đã thay; bản anh/chị sửa được cất ở {sl.thu_muc}. Muốn giữ cách làm riêng lâu dài thì nói '
           f'"Lưu kiểu video này của tôi" (cất vào mau-cua-toi, cập nhật không đụng tới).')
    elif sl.chua_ro:
        print(f'✔ cất {len(sl.chua_ro)} tệp bản trước vào {sl.thu_muc} (phòng khi cần lấy lại)')
    wm = whisper(ram, gpu)
    cfg = {'_ghi_chu': 'Bộ cài Xưởng Video AI ghi tệp này; skill đọc để biết xưởng, phần mềm ở đâu. Chạy lại câu lệnh cài sẽ ghi lại.',
           **({'che_do': 'tram-so-0'} if tram_0 else {}),
           'phien_ban': pb['phien_ban'], 'phien_ban_tai_nguyen': ptn, 'xuong': str(xuong), 'may': str(may),
           'python': sys.executable, 'bin': bin_, 'engine': str(eng), 'whisper_model': wm, 'goi_canh': goi_canh, 'ram_gb': ram}
    cfg_txt = json.dumps(cfg, ensure_ascii=False, indent=2) + '\n'
    claude.mkdir(parents=True, exist_ok=True)
    agents_dir.mkdir(parents=True, exist_ok=True)
    (claude / 'xuong-video.json').write_text(cfg_txt, encoding='utf-8', newline='\n')
    (agents_dir / 'xuong-video.json').write_text(cfg_txt, encoding='utf-8', newline='\n')

    buoc('7/7 Ghi sổ, nối vào bộ não, dựng thử')
    xj = json.loads((xuong / 'xuong.json').read_text(encoding='utf-8'))
    dk = {k: v for k, v in xj.get('dieu_kien', {}).items()}
    dk['ram-16gb-nen-co'] = 'co' if ram >= 16 else 'khong'
    dk['quay-man-hinh-windows'] = 'co' if WIN else 'khong'
    for k in ('khoa-google-vertex', 'tai-khoan-muse', 'claude-in-chrome'):
        dk.setdefault(k, 'kiem-khi-lam')
        if dk[k] == 'chua-kiem':
            dk[k] = 'kiem-khi-lam'
    goi_nganh_co_san = {
        ma_ng: {'ten': g_ng.get('ten', ma_ng), 'so_anh': g_ng.get('so_anh', 0),
                'so_canh': g_ng.get('so_canh', 0), 'mb': g_ng.get('mb', 0)}
        for ma_ng, g_ng in sorted((pb.get('goi_nganh') or {}).items())
    }
    xj.update({'phien_ban': pb['phien_ban'], 'phien_ban_tai_nguyen': ptn, 'goi_da_tai': da_tai,
               'goi_nganh_co_san': goi_nganh_co_san,
               'thu_muc_xuong': xuong.name, 'may_video': str(may),
               'may': {'he_dieu_hanh': platform.system(), 'ram_gb': ram, 'goi_tai_nguyen': goi_canh, 'gpu_nvidia': gpu},
               'whisper': wm, 'goi_da_cai': goi_da, 'dieu_kien_theo_skill': dk_skill, 'dieu_kien': dk,
               'ngay_cai': time.strftime('%Y-%m-%d %H:%M')})
    if tram_0:
        xj['che_do'] = 'tram-so-0'
    if tram_khach:
        xj['da_cai_tram'] = {'ngay': time.strftime('%Y-%m-%d %H:%M'), 'skill': sorted(vault_muc), 'skill_bo_qua': xung_dot,
                             'vault_da_ghi': vault_ghi, 'agent': sorted(agent_ok), 'agent_bo_qua': sorted(agent_bo)}
        if chon_cu:
            xj['bo_nao_cu'] = {'tu': str(chon_cu['bo_nao']), 'ngay': time.strftime('%Y-%m-%d %H:%M'), 'da_chuyen': True, 'da_tat': False}
        elif os.environ.get('XUONG_BO_QUA_BO_NAO_CU') and not xj.get('bo_nao_cu'):
            xj['bo_nao_cu'] = {'bo_qua': True, 'ngay': time.strftime('%Y-%m-%d %H:%M')}
    (xuong / 'xuong.json').write_text(json.dumps(xj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    ket_chuyen = []
    if tram_0:
        print('✔ Trạm số 0: bảo toàn che_do="tram-so-0", giữ nguyên ZAIOS.md / AGENTS.md và home/skills/ gốc')
    elif tram_khach:
        # Lời chỉ dẫn xưởng đi qua .claude/rules (không ghi CLAUDE.md/AGENTS.md: trạm tự sinh lại hai tệp đó)
        rules = '# Xưởng Video AI (bộ cài ghi, cập nhật sẽ thay tệp này)\n\n' + khoi_claude(xuong, cfg, bo_nao).split('\n', 2)[2] + '\n'
        for d_rules in (claude / 'rules', an_toan.thu_muc_rules_antigravity(bo_nao)):
            d_rules.mkdir(parents=True, exist_ok=True)
            (d_rules / 'xuong-video.md').write_text(rules, encoding='utf-8', newline='\n')
        sc = may / 'cai-dat.json'
        sc.parent.mkdir(parents=True, exist_ok=True)
        cd = _doc_json(sc, {}) or {}
        nd_ = [x for x in cd.get('noi_da_cai', []) if x.get('bo_nao') != str(bo_nao)]
        nd_.append({'bo_nao': str(bo_nao), 'xuong': str(xuong), 'kieu': 'tram-zaios', 'phien_ban': pb['phien_ban'], 'ngay': time.strftime('%Y-%m-%d %H:%M')})
        sc.write_text(json.dumps({'_ghi_chu': 'Bộ cài ghi: các nơi đã cài xưởng dùng chung phần mềm này (để lần sau dò chắc).', 'noi_da_cai': nd_},
                                 ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
        if kq_cu:
            ket_chuyen.append(f'Đã CHÉP từ bộ não cũ {chon_cu["bo_nao"]}: {kq_cu["tep"]} tệp của anh/chị, {kq_cu["dong_chi_muc"]} dòng chỉ mục riêng, '
                              f'kho tài nguyên {"không phải tải lại" if kq_cu["kho_day_du"] else "tải như cài mới"}. Nhật ký: {kq_cu["nhat_ky"]}')
        doi_tat = chon_cu or cho_tat
        if tat_cu and doi_tat:
            ket_chuyen += ['Tắt xưởng ở bộ não cũ (anh/chị đã đồng ý):'] + ['  ' + d for d in an_toan.tat_bo_nao_cu(doi_tat, xuong.name, bo_nao, nguon)]
            xj['bo_nao_cu'] = {**(xj.get('bo_nao_cu') or {'tu': str(doi_tat['bo_nao'])}), 'da_tat': True}
            (xuong / 'xuong.json').write_text(json.dumps(xj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
        elif doi_tat:
            ket_chuyen.append('Bộ não cũ vẫn còn nguyên xưởng cũ (chưa tắt). Muốn tắt hẳn xưởng cũ (skill/agent cũ vào Thùng rác, dữ liệu cũ giữ nguyên): '
                              'Claude hỏi OK rồi chạy lại đúng lệnh cài với XUONG_TAT_BO_NAO_CU=1.')
        print(f'✔ Trạm ZAIOS Khách: giữ nguyên ZAIOS.md / CLAUDE.md / AGENTS.md gốc, đã cài {len(vault_muc)}/{len(da_chep)} skill vào home/skills/, '
              f'.claude/skills/, .agents/skills/ và sổ kỹ năng; lời chỉ dẫn ở .claude/rules/xuong-video.md')
    else:
        khoi = khoi_claude(xuong, cfg)
        thay_khoi(bo_nao / 'CLAUDE.md', khoi)
        thay_khoi(bo_nao / 'AGENTS.md', khoi)
        thay_khoi(bo_nao / 'INDEX.md', f'- `{xuong.name}/` — Xưởng Video AI: làm video bằng một câu nói. Đọc `{xuong.name}/CHI_MUC_XUONG.md` trước.')
    ok = dung_thu(xuong, may)

    print('\n' + '=' * 60)
    print('XƯỞNG SẴN SÀNG' if ok and not canh_bao else ('XƯỞNG ĐÃ CÀI (có lưu ý bên dưới)' if ok else 'CÀI XONG NHƯNG DỰNG THỬ CHƯA ĐẠT'))
    print('=' * 60)
    print(f'Ngăn xưởng: {xuong}\nPhần mềm: {may}\nKho cảnh gói "{goi_canh}", tài nguyên {ptn}, Whisper "{wm}"')
    print('\nLàm được ngay: Edit video, video giới thiệu bản thân BNI, video người nói, cắt livestream, biến thể quảng cáo.')
    can = []
    if dk['ram-16gb-nen-co'] != 'co':
        can.append('Cắt livestream dài: máy nên có 16 GB RAM (máy này chạy được nhưng chậm, nên cắt từng đoạn).')
    can.append('Ảnh bìa vẽ AI: cần khóa Google Vertex (xem CHUAN_BI_THEM.md).')
    can.append('Video KOL AI, cây cảnh: cần tài khoản Muse + Claude in Chrome (xem CHUAN_BI_THEM.md).')
    print('Muốn làm thêm thì cần chuẩn bị:\n  - ' + '\n  - '.join(can))
    for s in canh_bao:
        print('⚠', s)
    if ban_cu and ban_cu != pb['phien_ban']:
        print(f'\nĐÃ CẬP NHẬT {ban_cu} → {pb["phien_ban"]}. Có gì mới:')
        for d in co_gi_moi(pb, ban_cu):
            print(f'  - {d}')
    rc = bao_ban_cu(vet, don, xuong, nguon)
    for i_kc, d in enumerate(ket_chuyen):
        print(('\n' if i_kc == 0 else '') + d)
    if tram_khach:
        print(f'\nĐÓNG HẲN Claude / Antigravity rồi mở lại ở thư mục GỐC TRẠM ZAIOS ({bo_nao}) để nhận đủ kỹ năng mới (màn Quy Trình sẽ thấy các kỹ năng làm video).')
    else:
        print('\nĐÓNG HẲN Claude / Antigravity rồi mở lại đúng thư mục bộ não để nhận đủ skill và agent mới.')
    print('Kho chung (ảnh + video đời sống + nhạc + tiếng) đã sẵn sàng. Khi cần làm video cho ngành riêng (Spa, BĐS, Ăn uống, Bán lẻ, Cây cảnh...), AI sẽ tự gợi ý tải thêm gói ngành phù hợp (hoặc nhắn "Xem kho ngành").')
    print('Thử ngay: "Dựng video giới thiệu bản thân cho tôi theo cấu trúc BNI".')
    return 2 if not ok else rc


DONG_BO = ('onedrive', 'google drive', 'googledrive', 'my drive', 'icloud', 'mobile documents', 'dropbox')


def co_gi_moi(pb, ban_cu):
    so = lambda s: tuple(int(x) for x in re.findall(r'\d+', s))  # noqa: E731
    moi = [d for b, d in sorted((pb.get('co_gi_moi') or {}).items(), key=lambda x: so(x[0])) if so(b) and so(ban_cu) < so(b)]
    return [x for d in moi for x in (d if isinstance(d, list) else [d])] or ['Sửa lỗi nhỏ, chạy ổn định hơn.']


def bao_ban_cu(vet, don, xuong, nguon):
    """Có dấu vết bộ cài cũ 24/11: chưa được OK thì liệt kê để Claude hỏi học viên; đã OK (XUONG_DON_BAN_CU=1) thì dọn."""
    if not an_toan.co_ban_cu(vet):
        if don:
            print('✔ Không còn dấu vết bộ cài cũ, không cần dọn.')
        return 0
    if don and xuong:
        print('\n== Dọn bộ cài cũ (anh/chị đã đồng ý)')
        bao, loi = an_toan.don_ban_cu(vet, xuong, nguon)
        for d in bao:
            print(('⚠ ' if loi else '✔ ') + d)
        if not loi:
            print('ĐÃ DỌN BẢN CŨ. Đóng hẳn Claude rồi mở lại để chỉ còn skill mới.')
        return 1 if loi else 0
    print('\n⚠ PHÁT HIỆN BẢN CŨ (bộ cài làm video ngày 24/11) trên máy:')
    for d in an_toan.mo_ta_ban_cu(vet):
        print('   -', d)
    print('   Đề xuất: chép giữ video, ảnh, hồ sơ, cấu hình riêng của anh/chị vào xưởng mới, kiểm đủ, rồi chuyển phần còn lại '
          'của bản cũ vào Thùng rác (lấy lại được). Phần mềm đã cài (FFmpeg, Node, Python, mô hình nghe giọng) giữ nguyên để dùng lại.')
    print('   Claude: giải thích danh sách trên cho học viên, hỏi OK. Đồng ý thì chạy lại đúng lệnh cài với biến XUONG_DON_BAN_CU=1.')
    return 0


def xem_truoc(pb, cu, ban_cu, moi_nhat, bo_nao, x0, nguon, vet, goi=None, tram_0=False, ng_can_truoc=(), ung_vien=()):
    """XUONG_XEM=1: in việc sẽ làm, không thay đổi gì."""
    print('\n== XEM TRƯỚC (chưa thay đổi gì trên máy)')
    if moi_nhat:
        print(f'✔ ĐÃ LÀ BẢN MỚI NHẤT (mã {pb["phien_ban"]}, tài nguyên {pb["phien_ban_tai_nguyen"]}). Không có gì mới.')
    else:
        dang = f'mã {ban_cu}, tài nguyên {cu.get("phien_ban_tai_nguyen")}' if ban_cu else 'chưa cài'
        print(f'Bản đang có: {dang} → bản mới: mã {pb["phien_ban"]}, tài nguyên {pb["phien_ban_tai_nguyen"]}')
        if ban_cu and ban_cu != pb['phien_ban']:
            print('Có gì mới:')
            for d in co_gi_moi(pb, ban_cu):
                print(f'  - {d}')
        if ung_vien:
            print('Bộ não cũ đã cài xưởng bản trước (chỉ đọc, không đổi gì ở đó):')
            for c in ung_vien:
                print('   -', an_toan.mo_ta_bo_nao_cu(c))
            if len(ung_vien) > 1:
                print('   Có nhiều hơn một bộ não: Claude hỏi anh/chị bộ nào đang dùng chính, rồi chạy lại với XUONG_BO_NAO_CU=<đường dẫn> '
                      '(hoặc XUONG_BO_QUA_BO_NAO_CU=1 nếu không muốn chuyển gì). Chưa cài gì khi chưa chọn.')
            else:
                print('   Sẽ CHÉP sang xưởng mới: dự án, thành phẩm, ảnh riêng, cấu hình, mẫu riêng, hồ sơ kênh, kho tài nguyên (khỏi tải lại). '
                      'Bộ não cũ giữ nguyên; chỉ tắt xưởng cũ khi anh/chị đồng ý (XUONG_TAT_BO_NAO_CU=1).')
        if tram_0:
            print('Tài nguyên & skill: chế độ Trạm số 0 (giữ nguyên kho tại chỗ và home/skills/ gốc, không tải zip từ R2).')
        else:
            goi_canh = goi or ('du' if o_trong_gb(bo_nao) >= 6 else 'nhe')
            kieu, _, mb_tai = ke_hoach_tai(pb, cu, goi_canh)
            if len(ung_vien) == 1:
                kieu = 'khong'
            print({'khong': 'Tài nguyên cốt lõi: đã đủ, không tải.',
                   'bo-sung': f'Tài nguyên cốt lõi: chỉ tải phần bổ sung khoảng {mb_tai} MB.',
                   'du': f'Tài nguyên cốt lõi: tải gói {"đủ" if goi_canh == "du" else "nhẹ"} khoảng {mb_tai} MB (một lần).'}[kieu])
            if ng_can_truoc:
                mb_ng = sum(g.get('mb', 0) for _, g in ng_can_truoc)
                ten_ng = ', '.join(ma for ma, _ in ng_can_truoc)
                print(f'Gói ngành ({ten_ng}): tải thêm khoảng {mb_ng} MB.')
            if ban_cu and (kieu != 'khong' or ng_can_truoc):
                print('Thay thế tài nguyên cũ: ảnh/tài nguyên gốc của kho có bản mới sẽ được ghi đè bằng bản mới '
                      '(ảnh, video, mẫu riêng trong cua-toi và thanh-pham được giữ nguyên 100%).')
            if la_tram_zaios(bo_nao):
                sl = an_toan.SaoLuu(bo_nao, x0 or (bo_nao / 'workspace' / 'xuong-video'), xem=True)
                xd, ag_t = [], []
                for gj in sorted((nguon / 'goi').glob('*/goi.json')):
                    for s in json.loads(gj.read_text(encoding='utf-8')).get('skills', []):
                        if (ly := skill_cua_tram(bo_nao, s, sl)):
                            xd.append(f'{s} ({ly})')
                    ag_t += [f.stem for f in (gj.parent / 'agents').glob('*.md') if an_toan.la_tu_sinh(bo_nao / '.claude' / 'agents' / f.name)]
                print('Kỹ năng: ghi vào home/skills/, .claude/skills/, .agents/skills/ và đăng ký sổ kỹ năng của trạm (nhóm Marketing & Traffic); '
                      'lời chỉ dẫn ở .claude/rules/xuong-video.md. Không ghi CLAUDE.md, AGENTS.md, ZAIOS.md, settings, hooks, vai của trạm.')
                if xd:
                    print(f'KHÔNG ghi đè (kỹ năng của trạm cùng tên): {", ".join(xd)}')
                if ag_t:
                    print(f'KHÔNG ghi đè (vai của trạm cùng tên): {", ".join(ag_t)}')
            elif x0:
                sl = an_toan.SaoLuu(bo_nao, x0, xem=True)
                for gj in sorted((nguon / 'goi').glob('*/goi.json')):
                    g = json.loads(gj.read_text(encoding='utf-8'))
                    for s in g.get('skills', []):
                        sl.chep_thu_muc(gj.parent / 'skills' / s, bo_nao / '.claude' / 'skills' / s)
                        sl.chep_thu_muc(gj.parent / 'skills' / s, bo_nao / '.agents' / 'skills' / s)
                    for f in sorted((gj.parent / 'agents').glob('*.md')):
                        sl.chep(f, bo_nao / '.claude' / 'agents' / f.name)
                if sl.hv_sua:
                    print(f'Tệp gốc anh/chị đã sửa, sẽ được CẤT vào {x0.name}/.sao-luu/ trước khi thay: {", ".join(sl.hv_sua)}')
        print('Giữ nguyên: video đã làm, ảnh riêng, mẫu riêng, cảnh/nhạc/tiếng anh/chị tự thêm, hồ sơ kênh, các ngăn khác của bộ não.')
    if an_toan.co_ban_cu(vet):
        print('\nBản cũ (bộ cài 24/11) còn trên máy, có thể dọn nếu anh/chị đồng ý:')
        for d in an_toan.mo_ta_ban_cu(vet):
            print('   -', d)
    print('\nClaude: tóm tắt các dòng trên cho học viên và hỏi OK. Đồng ý thì chạy lại đúng lệnh, bỏ biến XUONG_XEM.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
