"""Cổng thử trước MỖI lần phát hành: cài, cập nhật, dọn bản cũ trên thế giới tí hon trong %TEMP%\\zaios_thu_cap_nhat\\.
Không đụng kho thật, R2, thư mục nhà thật, Thùng rác thật. Xem docs/KE_HOACH_CAI_CAP_NHAT_AN_TOAN.md mục 6.

    python -X utf8 cong-cu/thu_cap_nhat.py

Cần mạng một lần (tải mã bộ cài cũ 24/11 từ GitHub để dựng máy có bản cũ). Các bước nặng (thư viện, Remotion, Whisper,
dựng thử) được thay bằng bản giả; phần đó thử thật riêng khi cài trên bộ não giả. In ĐẠT/HỎNG từng mục, cuối cùng ĐẠT HẾT.
"""
import contextlib
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):  # chạy qua ống dẫn trên Windows (cp1252) vẫn in được tiếng Việt
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KHO = Path(__file__).resolve().parents[1]
T = Path(os.environ.get('XUONG_THU_GOC') or Path(os.environ.get('TEMP', '/tmp')) / 'zaios_xuong06')
if T.exists():
    shutil.rmtree(T)
R, KN, MAY, NHA, RAC = T / 'repo', T / 'kn', T / 'may', T / 'nha', T / 'rac'
B = T / 'Bộ Não Thử'
os.environ.update(XUONG_NHA=str(NHA), XUONG_THU_RAC=str(RAC))
for k in ('XUONG_XEM', 'XUONG_DON_BAN_CU', 'XUONG_CAI_LAI', 'XUONG_THU_O_TRONG', 'XUONG_TRAM_SO_0'):
    os.environ.pop(k, None)
for d in ('cai', 'cong-cu', 'goi', 'xuong-mau', 'third_party'):
    shutil.copytree(KHO / d, R / d, ignore=shutil.ignore_patterns('__pycache__', 'node_modules'))
shutil.copy2(KHO / 'PHIEN_BAN.json', R / 'PHIEN_BAN.json')
BC_THAT = KHO / '_kho-nang' / 'ban-chuan' / 'tai-nguyen'
BC = KN / 'ban-chuan' / 'tai-nguyen'
ok = True


def kiem(dk, ten):
    global ok
    print(('ĐẠT  ' if dk else 'HỎNG ') + ten, flush=True)
    ok &= bool(dk)


def doc(p):
    with open(p, encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def ghi(p, cot, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, cot)
        w.writeheader()
        w.writerows(rows)


def anh_chup(goc: Path):
    """Ảnh chụp cây thư mục: {đường dẫn: (cỡ, thời điểm sửa)} để chứng minh 'không thay đổi gì'."""
    return {str(p): (p.stat().st_size, p.stat().st_mtime_ns) for p in goc.rglob('*') if p.is_file()}


# ---- thế giới tí hon: 2 cảnh nhẹ (+1 để dành cho v2), 2 ảnh cốt lõi + 1 ảnh ngành lam-dep, 1 nhạc, 1 tiếng
chon = {}
for loai, n in (('canh', 3), ('nhac', 1), ('am', 1)):
    cot, rows = doc(KHO / 'tai-nguyen' / loai / 'chi-muc.csv')
    rows = [r for r in rows if r['chu'] == 'kho' and 'nhe' in r['goi'].split(';') and r['trang_thai'] == 'dung'][:n]
    chon[loai] = (cot, rows)
    for r in rows:
        for c in ('tep', 'xem_truoc'):
            if r.get(c):
                (BC / loai / r[c]).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(BC_THAT / loai / r[c], BC / loai / r[c])
if (KHO / 'tai-nguyen' / 'anh' / 'chi-muc.csv').is_file():
    cot_a, rows_a = doc(KHO / 'tai-nguyen' / 'anh' / 'chi-muc.csv')
    a_cl = [r for r in rows_a if r['chu'] == 'kho' and r['goi'] == 'cot-loi' and r['trang_thai'] == 'dung'][:2]
    a_ng = [r for r in rows_a if r['chu'] == 'kho' and r['goi'] == 'nganh/lam-dep' and r['trang_thai'] == 'dung'][:1]
    chon['anh'] = (cot_a, a_cl + a_ng)
    for r in a_cl + a_ng:
        for c in ('tep', 'xem_truoc'):
            if r.get(c):
                (BC / 'anh' / r[c]).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(BC_THAT / 'anh' / r[c], BC / 'anh' / r[c])
canh3 = chon['canh'][1].pop()
for loai, (cot, rows) in chon.items():
    ghi(R / 'tai-nguyen' / loai / 'chi-muc.csv', cot, rows)
env = dict(os.environ, XUONG_REPO=str(R), XUONG_KHO_NANG=str(KN))
pbp = R / 'PHIEN_BAN.json'


def sua_pb(**k):
    pb = json.loads(pbp.read_text(encoding='utf-8'))
    pb.update(k)
    pbp.write_text(json.dumps(pb, ensure_ascii=False, indent=2), encoding='utf-8')
    return pb


def dong_goi(v):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(R / 'cong-cu' / 'dong_goi.py'), '--phien-ban', v, '--ghi-phien-ban'],
                       env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    pb = json.loads(pbp.read_text(encoding='utf-8'))
    for g in (list(pb['goi_tai_nguyen'].values())
              + list((pb.get('goi_nganh') or {}).values())
              + [x for x in pb.get('goi_bo_sung', {}).values() if isinstance(x, dict)]):
        g['url'] = (KN / 'goi' / g['url'].rsplit('/', 2)[1] / g['url'].rsplit('/', 1)[1]).as_uri()
    pbp.write_text(json.dumps(pb, ensure_ascii=False, indent=2), encoding='utf-8')
    return pb


sua_pb(phien_ban_tai_nguyen='v0', phien_ban='0.9.0', goi_nganh={}, co_gi_moi={'0.9.1': 'Dòng thử có gì mới của bản 0.9.1.'})
dong_goi('v1')

# ================= T0 Chuẩn hóa cấu trúc skill (SOP-03) & Cổng Zero-Leakage
CHO_PHEP_SKILL = {'SKILL.md', 'scripts', 'references', 'assets'}
bk_dong_bo = json.loads((KHO / 'cong-cu' / 'ban_ke_dong_bo.json').read_text(encoding='utf-8'))
SO_SKILL_CHUAN = sum(len(v) for v in bk_dong_bo['goi'].values())
ds_skill_kho = sorted((KHO / 'goi').glob('*/skills/*'))
kiem(len(ds_skill_kho) == SO_SKILL_CHUAN and all({p.name for p in sk.iterdir()} <= CHO_PHEP_SKILL for sk in ds_skill_kho),
     f'T0 SOP-03: đủ {SO_SKILL_CHUAN} skill trong goi/*/skills/*/ chỉ chứa {{SKILL.md, scripts, references, assets}}')
r_rori = subprocess.run([sys.executable, '-X', 'utf8', str(KHO / 'cong-cu' / 'dong_bo_tram_0.py'), '--kiem-ro-ri'],
                        capture_output=True, text=True, encoding='utf-8')
kiem(r_rori.returncode == 0 and 'KIỂM RÒ RỈ XANH' in r_rori.stdout,
     'T0 Zero-Leakage: dong_bo_tram_0.py --kiem-ro-ri đạt XANH')
ds_skill_co_vm = [sk for sk in ds_skill_kho if (sk / 'references').is_dir() and list((sk / 'references').glob('doi-chieu-VM*.md'))]
kiem(len(ds_skill_co_vm) >= 11 and all((sk / 'assets' / 'mau' / 'to-khung-mau.jpg').is_file() for sk in ds_skill_co_vm),
     f'T0 Tờ lưới ảnh tham chiếu: đủ {len(ds_skill_co_vm)}/{len(ds_skill_co_vm)} skill có doi-chieu-VM*.md đều kèm assets/mau/to-khung-mau.jpg')

# ---- nạp bộ cài, thay các bước nặng bằng bản giả
sys.path.insert(0, str(R / 'cai'))
import cai_xuong as cx  # noqa: E402
import an_toan  # noqa: E402
ffmpeg_node_that, engine_that, thu_vien_gia = cx.ffmpeg_node, cx.engine, lambda uv, gpu: None
cx.ffmpeg_node = lambda may: {}
cx.thu_vien = lambda uv, gpu: None
cx.engine = lambda nguon, may, *a, **k: MAY / 'engine'
cx.whisper = lambda ram, gpu: 'small'
cx.dung_thu = lambda xuong, may: True
cx.ram_gb = lambda: 8
B.mkdir(parents=True)
(B / 'INDEX.md').write_text('# Bộ não thử\n', encoding='utf-8')
(B / '01_THUONG_HIEU').mkdir()
(B / '01_THUONG_HIEU' / 'ho-so.md').write_text('Hồ sơ của học viên', encoding='utf-8')


def chay(**bien):
    for k in ('XUONG_XEM', 'XUONG_DON_BAN_CU', 'XUONG_CAI_LAI', 'XUONG_THU_O_TRONG'):
        os.environ.pop(k, None)
    os.environ.update(bien)
    sys.argv = ['cai_xuong.py', '--bo-nao', str(B), '--may', str(MAY), '--nguon', str(R), '--uv', 'uv', '--goi', 'nhe']
    cx.canh_bao.clear()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = cx.main()
    except SystemExit as e:
        rc = e.code
    except RuntimeError as e:  # lỗi giả "mất điện" của mục T10
        rc = f'loi: {e}'
    finally:
        for k in bien:
            os.environ.pop(k, None)
    return rc, buf.getvalue()


# ================= T1 cài mới, T2 không có gì mới
rc, out = chay()
X = cx.xuong_da_cai(B)
kiem(rc == 0 and X and 'Tải gói kho-canh-nhe' in out, 'T1 cài mới: tải gói đủ, xưởng sẵn sàng')
kiem((B / '.agents' / 'skills' / 'cap-nhat-xuong' / 'SKILL.md').is_file()
     and (B / '.claude' / 'xuong-video.json').is_file()
     and (B / '.agents' / 'xuong-video.json').is_file()
     and (X / 'cau-hinh').is_dir()
     and (B / 'AGENTS.md').is_file()
     and 'đồng bộ tài nguyên video' in (B / 'AGENTS.md').read_text(encoding='utf-8'),
     'T1 Antigravity + Đa trạm: đồng bộ đủ .agents/skills/, xuong-video.json kép, cau-hinh/ và AGENTS.md')
kiem((X / '.dau-van-tay.json').is_file(), 'T3 chuẩn bị: bộ cài ghi dấu vân tay tệp đã cài')
rc, out = chay()
kiem('ĐÃ LÀ BẢN MỚI NHẤT' in out and 'Kiểm máy' not in out, 'T2 không có gì mới: báo một dòng, không chạy bước nào')

# ---- học viên tự thêm đồ, tự sửa skill gốc
rieng = X / 'tai-nguyen' / 'canh' / 'cua-toi' / 'canh-rieng.mp4'
rieng.parent.mkdir(parents=True, exist_ok=True)
rieng.write_bytes(b'video rieng')
cot, rows = doc(X / 'tai-nguyen' / 'canh' / 'chi-muc.csv')
rows.append({**rows[0], 'ma': 'HV0001', 'chu': 'hoc-vien', 'tep': 'cua-toi/canh-rieng.mp4'})
rows.append({**rows[0], 'ma': 'HV0002', 'chu': '', 'tep': 'cua-toi/canh-rieng.mp4'})  # quên ghi nhãn
ghi(X / 'tai-nguyen' / 'canh' / 'chi-muc.csv', cot, rows)
(X / 'thanh-pham' / 'video-cua-lan.mp4').write_bytes(b'thanh pham')
sk = B / '.claude' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md'
sk.write_text(sk.read_text(encoding='utf-8') + '\nLuật riêng của học viên: luôn dùng màu hồng.\n', encoding='utf-8')
(B / '.claude' / 'skills' / 'video-ngan-nguoi-noi' / 'ghi-chu-rieng.md').write_text('tệp học viên tự thêm', encoding='utf-8')

# ================= Founder ra bản mới: thêm 1 cảnh, sửa 1 tiếng, sửa skill gốc; mã 0.9.1
cot, rows = chon['canh']
ghi(R / 'tai-nguyen' / 'canh' / 'chi-muc.csv', cot, rows + [canh3])
am = BC / 'am' / chon['am'][1][0]['tep']
am.write_bytes(am.read_bytes() + b'\0' * 64)
skr = R / 'goi' / 'video-nguoi-noi' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md'
skr.write_text(skr.read_text(encoding='utf-8') + '\n<!-- sửa của bản 0.9.1 -->\n', encoding='utf-8')
sua_pb(phien_ban='0.9.1')
pb = dong_goi('v2')
with zipfile.ZipFile(KN / 'goi' / 'v2' / 'bo-sung-v1-v2.zip') as z:
    kiem(len(z.namelist()) == 3, 'dong_goi: gói bổ sung chỉ 3 tệp mới/đổi')
for z in list((KN / 'goi' / 'v2').glob('kho-*.zip')) + [KN / 'goi' / 'v2' / 'nhac-am-v2.zip']:
    z.unlink()  # chứng minh chỉ tải gói bổ sung

# ================= T8 xem trước: không thay đổi gì
truoc = anh_chup(B)
rc, out = chay(XUONG_XEM='1')
kiem(rc == 0 and 'XEM TRƯỚC' in out and 'bổ sung khoảng' in out and 'Dòng thử có gì mới' in out, 'T8 xem trước: báo bản mới, có gì mới, tải bao nhiêu')
kiem('video-ngan-nguoi-noi/SKILL.md' in out, 'T8 xem trước: báo trước tệp gốc học viên đã sửa sẽ được cất')
kiem(anh_chup(B) == truoc, 'T8 xem trước: không một tệp nào trong bộ não thay đổi')

# ================= T11 ổ đầy: DỪNG trước khi tải, không đụng gì
rc, out = chay(XUONG_THU_O_TRONG='0.5')
kiem(rc == 1 and 'DỪNG' in out and 'Chưa có gì bị thay đổi' in out, 'T11 ổ không đủ chỗ: DỪNG trước khi tải, nói rõ cần bao nhiêu')
kiem(not (X / 'tai-nguyen' / 'canh' / canh3['tep']).exists(), 'T11: chưa giải nén gì')

# ================= T10 đứt giữa chừng (sau khi tải tài nguyên), chạy lại thì đi tiếp
giu = cx.whisper
cx.whisper = lambda ram, gpu: (_ for _ in ()).throw(RuntimeError('mất điện giả'))
rc, out_dut = chay()
cx.whisper = giu
kiem(str(rc).startswith('loi') and 'Anh/chị đã sửa 1 tệp gốc' in out_dut, 'T3 có ⚠ báo học viên tệp gốc đã sửa được cất')
rc, out = chay()
kiem(rc == 0 and 'bổ sung v2: 3 tệp' in out, 'T10 + T4 đứt giữa chừng rồi chạy lại: tải tiếp gói bổ sung, xong')

# ================= kiểm sau cập nhật
kiem((X / 'tai-nguyen' / 'canh' / canh3['tep']).exists(), 'T4 cảnh mới nằm đúng chỗ')
kiem((X / 'tai-nguyen' / 'am' / chon['am'][1][0]['tep']).read_bytes() == am.read_bytes(), 'T4 tiếng đã sửa được thay bản mới')
kiem(rieng.read_bytes() == b'video rieng' and (X / 'thanh-pham' / 'video-cua-lan.mp4').exists(), 'T6 cảnh riêng, thành phẩm còn nguyên')
ma = {r['ma'] for r in doc(X / 'tai-nguyen' / 'canh' / 'chi-muc.csv')[1]}
kiem({'HV0001', 'HV0002', canh3['ma']} <= ma, 'T6 dòng học viên còn (cả dòng quên ghi nhãn), có dòng cảnh mới')
cat = list((X / '.sao-luu').rglob('video-ngan-nguoi-noi/SKILL.md'))
kiem(cat and 'màu hồng' in cat[0].read_text(encoding='utf-8'), 'T3 skill gốc học viên đã sửa: bản sửa được cất vào .sao-luu')
kiem('sửa của bản 0.9.1' in sk.read_text(encoding='utf-8'), 'T3 skill gốc đã lên bản mới (Claude)')
kiem('sửa của bản 0.9.1' in (B / '.agents' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md').read_text(encoding='utf-8'), 'T3 skill gốc đã lên bản mới (Antigravity)')
kiem((B / '.claude' / 'skills' / 'video-ngan-nguoi-noi' / 'ghi-chu-rieng.md').exists(), 'T7 tệp học viên tự thêm trong skill còn nguyên')
kiem('ĐÃ CẬP NHẬT 0.9.0 → 0.9.1' in out and 'Dòng thử có gì mới' in out, 'in "Có gì mới" đúng bản')
kiem((B / '01_THUONG_HIEU' / 'ho-so.md').read_text(encoding='utf-8') == 'Hồ sơ của học viên', 'ngăn khác của bộ não không bị đụng')
rc, out = chay()
kiem('ĐÃ LÀ BẢN MỚI NHẤT (mã 0.9.1, tài nguyên v2)' in out, 'T2 sau cập nhật: lại báo mới nhất')

# ================= T13 học viên đổi tên ngăn xưởng
X2 = B / '08_VIDEO_CUA_TOI'
X.rename(X2)
sua_pb(phien_ban='0.9.2')
rc, out = chay()
kiem(rc == 0 and cx.xuong_da_cai(B) == X2 and not list(B.glob('*_XUONG_VIDEO')), 'T13 đổi tên ngăn xưởng: vẫn nhận đúng, không tạo xưởng thứ hai')
X = X2

# ================= T9 máy có bộ cài cũ 24/11
goc = re.search(r'github\.com/([\w.-]+/[\w.-]+)`, commit `(\w+)`', (KHO / 'third_party' / 'NGUON_GOC.md').read_text(encoding='utf-8'))
CU = T / 'ma-cu'
with urllib.request.urlopen(f'https://codeload.github.com/{goc[1]}/tar.gz/{goc[2]}', timeout=60) as r:
    with tarfile.open(fileobj=io.BytesIO(r.read())) as t:
        t.extractall(CU, filter='data')
CU = next(CU.iterdir())
cl = NHA / '.claude'
shutil.copytree(CU / '.claude' / 'skills', cl / 'skills')
shutil.copytree(CU / '.claude' / 'agents', cl / 'agents')
(cl / 'skills' / 'video-ngan-nguoi-noi' / 'engine' / 'node_modules' / 'x').mkdir(parents=True)
(cl / 'skills' / 'video-ngan-nguoi-noi' / 'engine' / 'node_modules' / 'x' / 'rac.js').write_text('rác', encoding='utf-8')
(cl / 'skills' / 'kol-ban-quan-ao' / 'kol.json').write_text('{"ten": "KOL của học viên"}', encoding='utf-8')
cfg = next((cl / 'skills' / 'ab-edit').glob('config.json'))
cfg.write_text(cfg.read_text(encoding='utf-8') + '\n', encoding='utf-8')  # học viên sửa tệp gốc
la = cl / 'skills' / 'anh-bia-video'
shutil.rmtree(la)
la.mkdir()
(la / 'SKILL.md').write_text('skill của chính học viên, trùng tên', encoding='utf-8')
(cl / 'sao-luu-cu' / '20261124-120000' / 'skill' / 'ab-edit').mkdir(parents=True)
(cl / 'sao-luu-cu' / '20261124-120000' / 'skill' / 'ab-edit' / 'SKILL.md').write_text('bản cũ', encoding='utf-8')
(cl / 'skills' / 'skill-khac-cua-hoc-vien').mkdir()
(cl / 'skills' / 'skill-khac-cua-hoc-vien' / 'SKILL.md').write_text('không liên quan', encoding='utf-8')
dv = json.loads((R / 'cai' / 'ban-cu-24-11.json').read_text(encoding='utf-8'))
VA = T / 'Video-AI'
for rel in ('du-an/01-bni/render/thanh-pham.mp4', 'anh-video-cua-toi/1-mo_cua-hang.jpg', 'ho-so-bni.md'):
    (VA / rel).parent.mkdir(parents=True, exist_ok=True)
    (VA / rel).write_bytes(b'do cua hoc vien ' + rel.encode())
(VA / 'ho-so-kenh.json').write_text('{"ten": "Kênh của học viên"}', encoding='utf-8')
mau_kho = sorted(dv['kho'])[:3]
for rel in mau_kho:  # bản chép kho cũ: đúng tên, đúng cỡ
    (VA / rel).parent.mkdir(parents=True, exist_ok=True)
    (VA / rel).write_bytes(b'\0' * dv['kho'][rel][0])
(VA / 'kho-canh' / 'canh-tu-them.mp4').write_bytes(b'canh hoc vien tu them')
(NHA / 'Downloads').mkdir(parents=True)
(NHA / 'Downloads' / 'KHO-HOC-VIEN (1).zip').write_bytes(b'zip gia')
(NHA / 'Downloads' / 'anh-gia-dinh.jpg').write_bytes(b'khong lien quan')

truoc_nha, truoc_va = anh_chup(NHA), anh_chup(VA)
rc, out = chay(XUONG_XEM='1')
kiem('Bản cũ (bộ cài 24/11)' in out and '8 skill cũ' in out and 'KHÔNG đụng' in out, 'T9 xem trước: liệt kê bản cũ (8 skill, 1 skill lạ không đụng)')
kiem(anh_chup(NHA) == truoc_nha and anh_chup(VA) == truoc_va, 'T9 xem trước: không đụng gì')
rc, out = chay()
kiem('PHÁT HIỆN BẢN CŨ' in out and anh_chup(NHA) == truoc_nha, 'T9 cập nhật thường: chỉ báo bản cũ, chưa dọn khi chưa OK')
rc, out = chay(XUONG_DON_BAN_CU='1')
kiem(rc == 0 and 'ĐÃ DỌN BẢN CŨ' in out, 'T9 dọn khi đã OK: xong')
chuyen = next((X / 'chuyen-tu-ban-cu').iterdir())
kiem((chuyen / 'skills' / 'kol-ban-quan-ao' / 'kol.json').is_file(), 'T9 cứu cấu hình KOL học viên tự tạo')
kiem((chuyen / 'skills' / 'ab-edit' / 'config.json').is_file(), 'T9 cứu tệp gốc học viên đã sửa')
kiem(not list(chuyen.rglob('node_modules')), 'T9 không chép rác node_modules')
kiem((X / 'du-an' / '01-bni' / 'render' / 'thanh-pham.mp4').is_file() and (X / 'anh-video-cua-toi' / '1-mo_cua-hang.jpg').is_file(),
     'T9 video, ảnh cũ chuyển vào đúng chỗ trong xưởng')
kiem('Kênh của học viên' in (X / 'ho-so-kenh.json').read_text(encoding='utf-8'), 'T9 hồ sơ kênh cũ thay hồ sơ mẫu trống')
kiem((chuyen / 'Video-AI' / 'kho-canh' / 'canh-tu-them.mp4').is_file() and not (chuyen / 'Video-AI' / mau_kho[0]).exists(),
     'T9 cảnh học viên tự thêm được cứu; bản chép kho cũ không chép')
kiem(not VA.exists() and not (NHA / 'Downloads' / 'KHO-HOC-VIEN (1).zip').exists(), 'T9 Video-AI, gói kho cũ vào Thùng rác')
kiem(not (cl / 'skills' / 'ab-edit').exists() and not (cl / 'agents' / 'video-dung.md').exists(), 'T9 skill, agent cũ vào Thùng rác')
kiem((la / 'SKILL.md').is_file() and (cl / 'skills' / 'skill-khac-cua-hoc-vien').is_dir() and (NHA / 'Downloads' / 'anh-gia-dinh.jpg').is_file(),
     'T9 skill trùng tên nội dung lạ, skill khác, tệp khác của học viên: không đụng')
kiem((RAC / 'Video-AI').is_dir() and (X / 'NHAT_KY_DON_BAN_CU.md').is_file(), 'T9 có trong Thùng rác (lấy lại được) và có nhật ký')
rc, out = chay()
kiem('PHÁT HIỆN BẢN CŨ' not in out, 'T9 lần sau: không còn dấu vết bản cũ')

# ================= XUONG_CAI_LAI
rc, out = chay(XUONG_CAI_LAI='1')
kiem(rc == 0 and 'Kiểm máy' in out and 'đã có, bỏ qua tải' in out, 'cài lại: chạy đủ bước, không tải lại tài nguyên')

# ================= T14 Trạm ZAIOS Khách hàng (ZAIOS.md + home/ + workspace/)
dong_goi('v3')  # dựng gói đủ v3 để thử cài mới trên Trạm ZAIOS
Z = T / 'Tram-ZAIOS'
(Z / 'data' / 'omnihub' / 'brands_knowledge' / 'zenotera' / 'brain').mkdir(parents=True)
(Z / 'home' / 'skills').mkdir(parents=True)
(Z / 'workspace').mkdir(parents=True)
(Z / 'ZAIOS.md').write_text('# ZAIOS Test Station\n', encoding='utf-8')
(Z / 'AGENTS.md').write_text('<!-- GENERATED FILE - DO NOT EDIT -->\n', encoding='utf-8')
sys.argv = ['cai_xuong.py', '--bo-nao', str(Z), '--may', str(MAY), '--nguon', str(R), '--uv', 'uv', '--goi', 'nhe']
cx.canh_bao.clear()
buf_z = io.StringIO()
with contextlib.redirect_stdout(buf_z):
    rc_z = cx.main()
xz = cx.xuong_da_cai(Z)
bdz = (xz / 'BAN_DO_BO_NAO.md').read_text(encoding='utf-8') if xz else ''
kiem(rc_z == 0 and xz == Z / 'workspace' / 'xuong-video' and (xz / 'cau-hinh').is_dir(),
     'T14 ZAIOS Khách: đặt xưởng gọn trong workspace/xuong-video kèm cau-hinh/')
kiem('Lớp A — Bộ Não Founder' in bdz and 'Lớp B — Bộ Não Thương Hiệu' in bdz and '`zenotera`' in bdz,
     'T14 ZAIOS Khách: sinh BAN_DO_BO_NAO.md 2 lớp Founder + Thương hiệu')
kiem((Z / '.claude' / 'skills' / 'cap-nhat-xuong' / 'SKILL.md').is_file()
     and (Z / '.agents' / 'skills' / 'cap-nhat-xuong' / 'SKILL.md').is_file()
     and (Z / '.claude' / 'xuong-video.json').is_file()
     and (Z / '.agents' / 'xuong-video.json').is_file()
     and (Z / 'AGENTS.md').read_text(encoding='utf-8') == '<!-- GENERATED FILE - DO NOT EDIT -->\n',
     'T14 ZAIOS Khách: đồng bộ skill + xuong-video.json cho cả Claude & Antigravity, không sửa AGENTS.md gốc')
ten_13_skill = {sk.name for sk in ds_skill_kho}
da_home_z = {d.name for d in (Z / 'home' / 'skills').iterdir() if d.is_dir() and (d / 'SKILL.md').is_file()}
fm_home = (Z / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md').read_text(encoding='utf-8')
kiem(da_home_z == ten_13_skill
     and 'scope: "station-global"' in fm_home
     and (Z / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'assets' / 'engine' / 'package.json').is_file(),
     f'T14 ZAIOS Khách: chép đủ {SO_SKILL_CHUAN} skill vào home/skills/ (có metadata station-global + bảo toàn assets/)')

# ================= T15 Gói mở rộng theo ngành (xem + tải theo yêu cầu + ghi nhớ goi_da_tai)
if 'anh' in chon:
    os.environ['XUONG_XEM_NGANH'] = '1'
    buf_x = io.StringIO()
    with contextlib.redirect_stdout(buf_x):
        rc_x = cx.main()
    os.environ.pop('XUONG_XEM_NGANH', None)
    kiem(rc_x == 0 and 'lam-dep' in buf_x.getvalue() and 'chưa tải' in buf_x.getvalue(), 'T15 Gói ngành: XUONG_XEM_NGANH liệt kê đúng gói ngành')
    os.environ['XUONG_THEM_NGANH'] = 'lam-dep'
    buf_t = io.StringIO()
    with contextlib.redirect_stdout(buf_t):
        rc_t = cx.main()
    os.environ.pop('XUONG_THEM_NGANH', None)
    xj_z = json.loads((xz / 'xuong.json').read_text(encoding='utf-8'))
    kiem(rc_t == 0 and 'nganh/lam-dep' in (xj_z.get('goi_da_tai') or {}) and 'lam-dep' in (xz / 'tai-nguyen' / 'anh' / 'CHI_MUC.md').read_text(encoding='utf-8'),
         'T15 Gói ngành: XUONG_THEM_NGANH tải đúng gói lam-dep, lưu goi_da_tai và cập nhật CHI_MUC.md')

    # T15b Nâng cấp gói v3 -> v4: ảnh đổi nội dung nhưng TRÙNG ĐÚNG SỐ BYTE vẫn phải được ghi đè qua CRC32, giữ nguyên cua-toi/
    anh_rieng_z = xz / 'tai-nguyen' / 'anh' / 'cua-toi' / 'anh-rieng-khach.jpg'
    anh_rieng_z.write_bytes(b'anh rieng cua hoc vien')
    r_ng = next(r for r in chon['anh'][1] if r['goi'] == 'nganh/lam-dep')
    r_cl = next(r for r in chon['anh'][1] if r['goi'] == 'cot-loi')
    p_ng_src = BC / 'anh' / r_ng['tep']
    p_cl_src = BC / 'anh' / r_cl['tep']
    b_ng_cu, b_cl_cu = p_ng_src.read_bytes(), p_cl_src.read_bytes()
    b_ng_moi = bytes([b_ng_cu[0] ^ 0xFF]) + b_ng_cu[1:]
    b_cl_moi = bytes([b_cl_cu[0] ^ 0xFF]) + b_cl_cu[1:]
    p_ng_src.write_bytes(b_ng_moi)
    p_cl_src.write_bytes(b_cl_moi)
    sua_pb(phien_ban='0.9.3')
    dong_goi('v4')
    os.environ['XUONG_XEM'] = '1'
    buf_x4 = io.StringIO()
    with contextlib.redirect_stdout(buf_x4):
        rc_x4 = cx.main()
    os.environ.pop('XUONG_XEM', None)
    kiem(rc_x4 == 0 and 'Thay thế tài nguyên cũ:' in buf_x4.getvalue() and 'Gói ngành (lam-dep)' in buf_x4.getvalue(),
         'T15b Xem trước v3→v4: báo rõ thay thế tài nguyên cũ và tự nhận gói ngành lam-dep đã cài')
    buf_u4 = io.StringIO()
    with contextlib.redirect_stdout(buf_u4):
        rc_u4 = cx.main()
    kiem(rc_u4 == 0
         and (xz / 'tai-nguyen' / 'anh' / r_ng['tep']).read_bytes() == b_ng_moi
         and (xz / 'tai-nguyen' / 'anh' / r_cl['tep']).read_bytes() == b_cl_moi
         and anh_rieng_z.read_bytes() == b'anh rieng cua hoc vien',
         'T15b Ghi đè CRC32 v3→v4: ảnh ngành & ảnh cốt lõi đổi nội dung cùng số byte đều được ghi đè chuẩn, giữ nguyên cua-toi/')

# ================= T16 Chế độ Trạm số 0 (che_do="tram-so-0") & Xuất 1 chiều dong_bo_tram_0.py
Z0 = T / 'Tram-So-0'
(Z0 / 'ZAIOS.md').parent.mkdir(parents=True, exist_ok=True)
(Z0 / 'ZAIOS.md').write_text('# ZAIOS Station 0\n', encoding='utf-8')
(Z0 / 'workspace' / 'xuong-video' / 'tai-nguyen').mkdir(parents=True)
(Z0 / 'workspace' / 'xuong-video' / 'xuong.json').write_text(
    json.dumps({'che_do': 'tram-so-0', 'phien_ban': '0.1.0', 'phien_ban_tai_nguyen': 'v1'}), encoding='utf-8')
shutil.copytree(Z / 'home' / 'skills', Z0 / 'home' / 'skills')
dau_tram_0 = '\n<!-- DẤU CHỦ QUYỀN TRẠM SỐ 0 KHÔNG ĐƯỢC GHI ĐÈ -->\n'
sk_t0 = Z0 / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md'
sk_t0.write_text(sk_t0.read_text(encoding='utf-8') + dau_tram_0, encoding='utf-8')
(Z0 / 'home' / 'skills' / 'skill-noi-bo-rieng' / 'evals').mkdir(parents=True)
(Z0 / 'home' / 'skills' / 'skill-noi-bo-rieng' / 'SKILL.md').write_text('---\nname: skill-noi-bo-rieng\ndescription: Nội bộ\n---\n', encoding='utf-8')

sys.argv = ['cai_xuong.py', '--bo-nao', str(Z0), '--may', str(MAY), '--nguon', str(R), '--uv', 'uv', '--goi', 'nhe']
cx.canh_bao.clear()
buf_z0 = io.StringIO()
with contextlib.redirect_stdout(buf_z0):
    rc_z0 = cx.main()
xj_z0 = json.loads((Z0 / 'workspace' / 'xuong-video' / 'xuong.json').read_text(encoding='utf-8'))
kiem(rc_z0 == 0
     and dau_tram_0 in sk_t0.read_text(encoding='utf-8')
     and not (Z0 / '.claude' / 'skills' / 'video-ngan-nguoi-noi').exists()
     and xj_z0.get('che_do') == 'tram-so-0'
     and 'Tải gói' not in buf_z0.getvalue()
     and (Z0 / '.claude' / 'xuong-video.json').is_file()
     and (Z0 / '.agents' / 'xuong-video.json').is_file(),
     'T16 Trạm số 0: không tải zip R2, không ghi đè ngược home/skills/ hay .claude/.agents/skills/, giữ che_do="tram-so-0"')

r_db = subprocess.run([sys.executable, '-X', 'utf8', str(R / 'cong-cu' / 'dong_bo_tram_0.py'), '--tram-0', str(Z0), '--ghi'],
                      capture_output=True, text=True, encoding='utf-8')
sk_xuat = (R / 'goi' / 'video-nguoi-noi' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md').read_text(encoding='utf-8')
kiem(r_db.returncode == 0
     and dau_tram_0 in sk_xuat
     and 'scope: "station-global"' not in sk_xuat
     and not list((R / 'goi').rglob('skill-noi-bo-rieng')),
     f'T16 Xuất 1 chiều dong_bo_tram_0.py: xuất đúng {SO_SKILL_CHUAN} skill từ home/skills/, lọc sạch metadata nội bộ và chặn skill ngoài bản kê')

# ================= 0.6.0 · T17–T22: Trạm ZAIOS kiểu khách (một câu lệnh cho mọi khách, kể cả khách đã cài ở bộ não cũ)
# Mọi trạm giả nằm dưới thư mục thử (%TEMP%\zaios_xuong06), không đụng trạm thật. Mã trạm tham chiếu chỉ đọc.
import hashlib  # noqa: E402

MA_TRAM = Path(os.environ.get('XUONG_MA_TRAM') or (KHO.parents[2] / 'zaios' / 'repos' / 'zaios'))
CO_MA_TRAM = (MA_TRAM / 'tools' / 'bootstrap' / 'gen_workforce_adapters.py').is_file() and (MA_TRAM / 'zaios_app' / 'playbooks.py').is_file()
TEN_17 = sorted(s for v in bk_dong_bo['goi'].values() for s in v)
CAT = {}
for _cj in sorted((R / 'goi').glob('*/catalog.json')):
    CAT.update(json.loads(_cj.read_text(encoding='utf-8'))['skills'])
AGENT_XUONG = sorted({f.name for f in (R / 'goi').glob('*/agents/*.md')})
kiem(set(CAT) == set(TEN_17) and all(not set(c['catalog']) - {'name', 'description', 'scope', 'workstream', 'workflow'} for c in CAT.values())
     and 'duc-tue-nam' not in json.dumps(CAT, ensure_ascii=False).lower(),
     'T17 catalog.json: đủ 17 skill, chỉ giữ tên/nhóm/quy trình, không lọt projects hay tên nội bộ')
sua_pb(phien_ban='0.6.0')


def bam(p):
    p = Path(p)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def bam_cay(goc, bo=()):
    return {f.relative_to(goc).as_posix(): bam(f) for f in sorted(Path(goc).rglob('*'))
            if f.is_file() and not any(f.relative_to(goc).as_posix().startswith(x) for x in bo)}


def viet(p, nd):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(nd, bytes):
        p.write_bytes(nd)
    else:
        p.write_text(nd, encoding='utf-8', newline='\n')


DAU_TAY = '<!-- AUTO-GENERATED từ home/agents/ZENO.md · source_hash: abc — không sửa tay -->'
CAI_DAT_TRAM = '.claude/' + 'settings.json'
PROT = ['ZAIOS.md', 'CLAUDE.md', 'AGENTS.md', CAI_DAT_TRAM, '.claude/hooks/chan.py', 'home/agents/registry.json',
        '.claude/agents/zeno.md', 'app/x.py', 'bin/x.cmd', 'licensing/giay-phep.json', 'runtime/nhat-ky.log',
        'home/skills/dieu-phoi-phien-chinh/SKILL.md', 'home/skills/goc.lock.json']


def tram_gia(ten, co_vai=True, skill_tram=(), goc_ten=(), vai_trung=()):
    """Trạm ZAIOS giả kiểu khách: CLAUDE/AGENTS/ZAIOS.md, cài đặt, hooks, vai trạm, một kỹ năng trạm, sổ kỹ năng, sổ gốc."""
    z = T / ten
    for d in ('data', 'workspace', 'app', 'bin', 'licensing', 'runtime'):
        (z / d).mkdir(parents=True, exist_ok=True)
    viet(z / 'ZAIOS.md', '# ZAIOS trạm thử\n')
    viet(z / 'CLAUDE.md', '@ZAIOS.md\n')
    viet(z / 'AGENTS.md', '<!-- GENERATED FILE - DO NOT EDIT -->\n')
    viet(z / CAI_DAT_TRAM, '{"hooks": {}}\n')
    viet(z / '.claude' / 'hooks' / 'chan.py', 'print(1)\n')
    for d in ('app/x.py', 'bin/x.cmd', 'licensing/giay-phep.json', 'runtime/nhat-ky.log'):
        viet(z / d, 'x\n')
    vai = [{'id': 'ZENO', 'code': 'ZENO'}] + ([{'id': 'MARKETING_LEAD', 'code': 'MARKETING_LEAD'}] if co_vai else [])
    viet(z / 'home' / 'agents' / 'registry.json', json.dumps({'format_version': 1, 'agents': vai}, ensure_ascii=False))
    viet(z / '.claude' / 'agents' / 'zeno.md', f'---\nname: "zeno"\ndescription: "vai trạm"\n---\n{DAU_TAY}\nvai trạm\n')
    for ten_ag in vai_trung:
        viet(z / '.claude' / 'agents' / ten_ag, f'---\nname: "{ten_ag[:-3]}"\ndescription: "vai của trạm"\n---\n{DAU_TAY}\nvai trạm\n')
    muc = []
    for sid in ('dieu-phoi-phien-chinh', *skill_tram):
        viet(z / 'home' / 'skills' / sid / 'SKILL.md',
             f'---\nname: "{sid}"\ndescription: "Kỹ năng của trạm {sid}"\nmetadata:\n  version: "0.3.0"\n  status: "active"\n---\n\n# {sid}\n')
        muc.append({'id': sid, 'owner_agent': 'ZENO', 'path': f'home/skills/{sid}/SKILL.md', 'description': f'Kỹ năng của trạm {sid}',
                    'catalog': {'name': f'Kỹ năng trạm {sid}', 'workstream': 'operations_legal'}, 'status': 'active', 'version': '0.3.0'})
    viet(z / 'home' / 'skills' / 'registry.json', json.dumps(
        {'format_version': 1, 'kind': 'founder-skills', 'customer_id': 'khach-thu', 'total_vault_skills': len(muc), 'vault_skills': muc,
         'skills': [{'id': 'founder.x', 'state': 'current'}], 'updated_at': '2026-12-07T00:00:00Z'}, ensure_ascii=False, indent=2))
    viet(z / 'home' / 'skills' / 'goc.lock.json', json.dumps(
        {'format_version': 1, 'kind': 'zaios-lop-goc', 'ky_nang': {k: {'phien_ban_goc': '0.3.0'} for k in ('dieu-phoi-phien-chinh', *skill_tram, *goc_ten)}}))
    return z


def bao_ve(z, them=()):
    return {rel: bam(z / rel) for rel in (*PROT, *them)}


MOI_TRUONG_XUONG = ('XUONG_XEM', 'XUONG_BO_NAO_CU', 'XUONG_BO_QUA_BO_NAO_CU', 'XUONG_TAT_BO_NAO_CU', 'XUONG_CAI_LAI', 'XUONG_DON_BAN_CU',
                    'XUONG_THU_O_TRONG', 'XUONG_XEM_NGANH', 'XUONG_THEM_NGANH')


def chay_tram(z, may, goi='nhe', **bien):
    for k in MOI_TRUONG_XUONG:
        os.environ.pop(k, None)
    os.environ.update(bien)
    sys.argv = ['cai_xuong.py', '--bo-nao', str(z), '--may', str(may), '--nguon', str(R), '--uv', 'uv'] + (['--goi', goi] if goi else [])
    cx.canh_bao.clear()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = cx.main()
    except SystemExit as e:
        rc = e.code
    finally:
        for k in bien:
            os.environ.pop(k, None)
    return rc, buf.getvalue()


def ma_tram(code, root):
    """Chạy mã Trạm ZAIOS thật (chỉ đọc mã; chỉ ghi vào trạm giả) và trả JSON in ra."""
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', code, str(root)], cwd=MA_TRAM, capture_output=True, text=True, encoding='utf-8',
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=str(MA_TRAM)))
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {'loi': (r.stdout + r.stderr)[-600:]}


MA_GENERATE = ("import sys, json\nfrom pathlib import Path\nfrom tools.bootstrap.gen_workforce_adapters import run_generate\n"
               "rc, kq = run_generate(Path(sys.argv[1]), Path(sys.argv[1]), quiet=True, preserve_user_edits=True)\n"
               "print(json.dumps({'rc': rc, 'removed': kq['removed'], 'skills': kq['skills_count'], 'preserved': kq['preserved_user_files']}))\n")
MA_PLAYBOOKS = ("import sys, json\nfrom zaios_app.playbooks import list_playbooks\n"
                "print(json.dumps([{k: p[k] for k in ('id', 'name', 'workstream', 'workstream_name')} for p in list_playbooks(sys.argv[1])], ensure_ascii=False))\n")


def kiem_tram_chay_duoc(z, nhan):
    """Chạy generate của trạm (đường cập nhật thật) rồi hỏi màn Quy Trình: xưởng không bị xóa, đủ 17 kỹ năng, đúng nhóm."""
    if not CO_MA_TRAM:
        print(f'BỎ QUA {nhan}: không thấy mã Trạm ZAIOS tại {MA_TRAM} (đặt XUONG_MA_TRAM để kiểm)')
        return
    ag_truoc = [a for a in AGENT_XUONG if (z / '.claude' / 'agents' / a).exists()]
    g = ma_tram(MA_GENERATE, z)
    mat = [s for s in TEN_17 if not (z / '.claude' / 'skills' / s / 'SKILL.md').is_file() or not (z / '.agents' / 'skills' / s / 'SKILL.md').is_file()]
    xoa = [x for x in g.get('removed', []) if '/skills/' in x and any(f'/skills/{s}/' in x for s in TEN_17)]
    kiem(g.get('rc') == 0 and not mat and not xoa and g.get('skills', 0) >= 17,
         f'{nhan}: chạy generate của trạm (mã Z thật) xong: 17 kỹ năng xưởng còn nguyên ở .claude và .agents, trạm không xóa gì của xưởng {g.get("loi", "")}')
    kiem(ag_truoc and all((z / '.claude' / 'agents' / a).exists() for a in ag_truoc),
         f'{nhan}: generate của trạm giữ {len(ag_truoc)} agent của xưởng (không có dấu AUTO-GENERATED nên trạm không xóa)')
    pb_ = ma_tram(MA_PLAYBOOKS, z)
    if isinstance(pb_, dict):
        kiem(False, f'{nhan}: màn Quy Trình (list_playbooks) đọc được: {pb_.get("loi")}')
        return
    thay = {p['id']: p for p in pb_}
    kiem(all(s in thay and thay[s]['workstream'] == 'marketing_traffic' and thay[s]['workstream_name'] == 'Marketing & Traffic'
             and thay[s]['name'] == CAT[s]['catalog']['name'] for s in TEN_17),
         f'{nhan}: màn Quy Trình (list_playbooks) thấy đủ 17 kỹ năng, nhóm "Marketing & Traffic", tên đẹp theo catalog')


def kiem_vault(z, truoc_reg, nhan, bo_qua=()):
    reg = json.loads((z / 'home' / 'skills' / 'registry.json').read_text(encoding='utf-8'))
    ids = {x['id']: x for x in reg['vault_skills']}
    cai = [s for s in TEN_17 if s not in bo_qua]
    khac_truoc = [x for x in truoc_reg['vault_skills'] if x['id'] not in cai]
    kiem(all(s in ids and ids[s]['catalog']['name'] == CAT[s]['catalog']['name'] and ids[s]['catalog']['workstream'] == 'marketing_traffic'
             and 'projects' not in ids[s]['catalog'] and ids[s].get('nguon') == 'xuong-video-ai' for s in cai)
         and [x for x in reg['vault_skills'] if x['id'] not in cai] == khac_truoc
         and all(reg[k] == truoc_reg[k] for k in ('format_version', 'kind', 'customer_id', 'skills', 'updated_at'))
         and reg['total_vault_skills'] == len(reg['vault_skills']),
         f'{nhan}: sổ kỹ năng của trạm có {len(cai)} mục của xưởng đúng tên/nhóm, các mục và khóa khác giữ nguyên')


# ---------------- T17 khách A: trạm sạch, chưa từng cài xưởng
ZA = tram_gia('Tram-A-sach')
a_truoc, reg_truoc = bao_ve(ZA), json.loads((ZA / 'home' / 'skills' / 'registry.json').read_text(encoding='utf-8'))
MAY17 = T / 'may17'
rc, out = chay_tram(ZA, MAY17)
XA = ZA / 'workspace' / 'xuong-video'
kiem(rc == 0 and 'XƯỞNG SẴN SÀNG' in out and (XA / 'xuong.json').is_file(), 'T17 khách A sạch: cài một lệnh xong, XƯỞNG SẴN SÀNG (mã thoát 0)')
if 'XƯỞNG SẴN SÀNG' not in out:
    print(out[-1500:])
home_a = {d.name for d in (ZA / 'home' / 'skills').iterdir() if d.is_dir() and (d / 'SKILL.md').is_file()}
fm_a = (ZA / 'home' / 'skills' / 'kol-noi' / 'SKILL.md').read_text(encoding='utf-8')
kiem(home_a == set(TEN_17) | {'dieu-phoi-phien-chinh'} and 'nguon: "xuong-video-ai"' in fm_a and 'owner_agent: "MARKETING_LEAD"' in fm_a
     and 'version: "0.4.0"' in fm_a and 'sop-19' not in fm_a.lower(),
     'T17 17 kỹ năng vào home/skills (metadata nguon + phiên bản từng skill + owner_agent vì trạm có vai đó), skill trạm giữ nguyên')
kiem_vault(ZA, reg_truoc, 'T17')
dau_ok = all('<!-- AUTO-GENERATED từ home/skills/%s/SKILL.md' % s in (ZA / g / 'skills' / s / 'SKILL.md').read_text(encoding='utf-8')
             for s in TEN_17 for g in ('.claude', '.agents'))
kiem(dau_ok and not any('source_sops' in (ZA / '.claude' / 'skills' / s / 'SKILL.md').read_text(encoding='utf-8') for s in TEN_17),
     'T17 .claude/skills và .agents/skills ghi đúng khuôn trạm (có dấu AUTO-GENERATED)')
kiem(bao_ve(ZA) == a_truoc and (ZA / '.claude' / 'rules' / 'xuong-video.md').is_file()
     and 'workspace/xuong-video/CHI_MUC_XUONG.md' in (ZA / '.claude' / 'rules' / 'xuong-video.md').read_text(encoding='utf-8'),
     'T17 không đổi băm: ZAIOS.md, CLAUDE.md, AGENTS.md, cài đặt, hooks, vai trạm, app, bin, licensing, runtime; lời chỉ dẫn ở .claude/rules')
bd_a = (XA / 'BAN_DO_BO_NAO.md').read_text(encoding='utf-8')
kiem('claude-code/anthropic' in bd_a and 'zaios_find' in bd_a and 'anti-gravity/google find' not in bd_a, 'T17 BAN_DO_BO_NAO: lệnh Core đúng harness Claude, ưu tiên MCP zaios_find')
kiem_tram_chay_duoc(ZA, 'T17')
sl_a = json.loads((XA / 'xuong.json').read_text(encoding='utf-8'))
kiem(len(sl_a['da_cai_tram']['skill']) == 17 and (MAY17 / 'cai-dat.json').is_file() and 'GỐC TRẠM ZAIOS' in out,
     'T17 xuong.json ghi da_cai_tram, có cai-dat.json, lời kết dặn mở lại ở gốc trạm')

# ---------------- T18 khách B: đã cài xưởng ở Bộ Não AI cũ (kèm phần mềm trên máy), nay cài vào Trạm ZAIOS
OLD = NHA / 'Documents' / 'Bộ Não AI Cũ'
MAY18 = T / 'may18'
viet(OLD / 'INDEX.md', '# Bộ não cũ\n')
viet(OLD / '01_THUONG_HIEU' / 'ho-so.md', 'Hồ sơ cũ của khách')
rc_cu, _ = chay_tram(OLD, MAY18)
XO = cx.xuong_da_cai(OLD)
kiem(rc_cu == 0 and XO and XO.name == '08_XUONG_VIDEO', 'T18 chuẩn bị: dựng bộ não cũ đã cài xưởng (bản trước) bằng chính bộ cài')
for rel, nd in (('du-an/2026-12-01_bni/render/cuoi.mp4', b'video khach'), ('thanh-pham/a.mp4', b'thanh pham a'), ('anh-video-cua-toi/1.jpg', b'anh rieng'),
                ('cau-hinh/kol-ban-quan-ao.json', '{"ten": "KOL của khách"}'), ('mau-cua-toi/mau.json', '{"mau": 1}'),
                ('tai-nguyen/canh/cua-toi/canh-rieng.mp4', b'canh rieng'), ('ho-so-kenh.json', '{"ten": "Kênh của khách B"}')):
    viet(XO / rel, nd)
cot_o, rows_o = doc(XO / 'tai-nguyen' / 'canh' / 'chi-muc.csv')
ghi(XO / 'tai-nguyen' / 'canh' / 'chi-muc.csv', cot_o, rows_o + [{**rows_o[0], 'ma': 'HV0001', 'chu': 'hoc-vien', 'tep': 'cua-toi/canh-rieng.mp4'},
                                                                 {**rows_o[0], 'ma': 'HV0002', 'chu': '', 'tep': 'cua-toi/canh-rieng.mp4'}])
(XO / 'CHI_MUC_XUONG.md').write_text((XO / 'CHI_MUC_XUONG.md').read_text(encoding='utf-8') + '\n- Ghi chú riêng của khách B ở mục 5\n', encoding='utf-8')
viet(OLD / '.claude' / 'skills' / 'kol-noi' / 'kol.json', '{"kol": "mặt KOL của khách"}')
viet(OLD / '.claude' / 'skills' / 'kol-noi' / 'ghi-chu.md', 'tệp khách tự thêm')
# máy giả đã có phần mềm của bản cũ
exe_ff, exe_node = ('ffmpeg.exe', 'node.exe') if cx.WIN else ('ffmpeg', 'node')
for rel in (f'ffmpeg/bin/{exe_ff}', f'node/node-v22/{exe_node}', 'venv/Scripts/python.exe', 'engine/node_modules/x/rac.js', 'uv/uv.exe'):
    viet(MAY18 / rel, b'phan mem cua may ' + rel.encode())
may_truoc = bam_cay(MAY18)
ZB = tram_gia('Tram-B-khach-cu')
b_truoc, old_truoc, reg_b = bao_ve(ZB), anh_chup(OLD), json.loads((ZB / 'home' / 'skills' / 'registry.json').read_text(encoding='utf-8'))
lenh, goi_tai = [], []


class _Kq:
    returncode, stdout, stderr = 0, 'ffmpeg version 7.0', ''


chay_that, tai_that, path_that = cx.chay, cx.tai, os.environ['PATH']
cx.chay = lambda cmd, **k: (lenh.append([str(x) for x in cmd]), _Kq())[1]
cx.tai = lambda *a, **k: goi_tai.append(a) or (_ for _ in ()).throw(AssertionError('tải lại'))
cx.ffmpeg_node, cx.engine = ffmpeg_node_that, engine_that
try:
    rc, out = chay_tram(ZB, MAY18, goi=None)
finally:
    cx.chay, cx.tai, os.environ['PATH'] = chay_that, tai_that, path_that
    cx.ffmpeg_node, cx.engine = (lambda may: {}), (lambda nguon, may, *a, **k: MAY / 'engine')
XB = ZB / 'workspace' / 'xuong-video'
kiem(rc == 0 and 'Thấy bộ não cũ' in out and not goi_tai and 'Tải gói' not in out and 'khỏi tải lại' in out,
     'T18 khách B: thấy bộ não cũ, chép sang, 0 lần tải lại kho tài nguyên')
if rc != 0 or goi_tai:
    print(out[-1500:])
kiem(not any('install' in c for c in lenh) and all(bam(MAY18 / rel) == h for rel, h in may_truoc.items()) and (MAY18 / 'engine' / 'node_modules' / 'x' / 'rac.js').is_file(),
     'T18 khách B: phần mềm (FFmpeg, Node, venv, node_modules) dùng lại nguyên, không cài lại')
kiem(bam(XB / 'du-an/2026-12-01_bni/render/cuoi.mp4') == bam(XO / 'du-an/2026-12-01_bni/render/cuoi.mp4')
     and (XB / 'thanh-pham' / 'a.mp4').read_bytes() == b'thanh pham a' and (XB / 'anh-video-cua-toi' / '1.jpg').read_bytes() == b'anh rieng'
     and 'KOL của khách' in (XB / 'cau-hinh' / 'kol-ban-quan-ao.json').read_text(encoding='utf-8')
     and (XB / 'mau-cua-toi' / 'mau.json').is_file() and (XB / 'tai-nguyen' / 'canh' / 'cua-toi' / 'canh-rieng.mp4').read_bytes() == b'canh rieng'
     and 'Kênh của khách B' in (XB / 'ho-so-kenh.json').read_text(encoding='utf-8')
     and 'Ghi chú riêng của khách B' in (XB / 'CHI_MUC_XUONG.md').read_text(encoding='utf-8'),
     'T18 khách B: đồ khách đủ (dự án, thành phẩm, ảnh riêng, cấu hình, mẫu riêng, cảnh riêng, hồ sơ kênh, mục 5 chỉ mục)')
ma_b = {r['ma'] for r in doc(XB / 'tai-nguyen' / 'canh' / 'chi-muc.csv')[1]}
kho_tep = next(r['tep'] for r in doc(XO / 'tai-nguyen' / 'canh' / 'chi-muc.csv')[1] if r.get('chu') == 'kho')
kiem({'HV0001', 'HV0002'} <= ma_b and (XB / 'tai-nguyen' / 'canh' / kho_tep).is_file() and os.path.samefile(XB / 'tai-nguyen' / 'canh' / kho_tep, XO / 'tai-nguyen' / 'canh' / kho_tep)
     and (ZB / 'home' / 'skills' / 'kol-noi' / 'kol.json').is_file() and (ZB / 'home' / 'skills' / 'kol-noi' / 'ghi-chu.md').is_file(),
     'T18 khách B: dòng chỉ mục của khách còn (cả dòng quên nhãn), kho tài nguyên liên kết cứng (khỏi tải lại), tệp khách tự thêm trong skill sang home/skills')
kiem(anh_chup(OLD) == old_truoc, 'T18 khách B: bộ não cũ KHÔNG đổi (chưa được OK tắt)')
xb = json.loads((XB / 'xuong.json').read_text(encoding='utf-8'))
kiem(xb['may']['goi_tai_nguyen'] == 'nhe' and xb['bo_nao_cu']['da_chuyen'] and not xb['bo_nao_cu']['da_tat'] and (XB / 'NHAT_KY_CHUYEN_BO_NAO_CU.md').is_file(),
     'T18 khách B: gói cảnh lấy theo máy cũ, ghi dấu đã chuyển + nhật ký chuyển')
kiem_vault(ZB, reg_b, 'T18')
kiem(bao_ve(ZB) == b_truoc, 'T18 khách B: vai trạm, CLAUDE.md, AGENTS.md, ZAIOS.md, cài đặt, hooks, app, bin, licensing, runtime không đổi băm')
kiem_tram_chay_duoc(ZB, 'T18')

# ---------------- T19 chạy lại
snap_b = anh_chup(ZB)
rc, out = chay_tram(ZB, MAY18, goi=None)
kiem(rc == 0 and 'ĐÃ LÀ BẢN MỚI NHẤT' in out and 'Bộ não cũ' not in out and anh_chup(ZB) == snap_b, 'T19 chạy lại sau khi đã chuyển: báo mới nhất, không đổi gì trên trạm')
ZC, MAY19, NHA_TRONG = tram_gia('Tram-C-chua-chuyen'), T / 'may19', T / 'nha-trong'
NHA_TRONG.mkdir(exist_ok=True)
os.environ['XUONG_NHA'] = str(NHA_TRONG)
rc_c1, out_c1 = chay_tram(ZC, MAY19)
os.environ['XUONG_NHA'] = str(NHA)
kiem(rc_c1 == 0 and 'Bộ não cũ' not in out_c1 and (ZC / 'workspace' / 'xuong-video' / 'xuong.json').is_file(), 'T19 chuẩn bị: trạm đã cài xưởng lúc chưa thấy bộ não cũ')
rc, out = chay_tram(ZC, MAY19)
kiem(rc == 0 and 'ĐÃ LÀ BẢN MỚI NHẤT' not in out and 'Thấy bộ não cũ' in out
     and 'Kênh của khách B' in (ZC / 'workspace' / 'xuong-video' / 'ho-so-kenh.json').read_text(encoding='utf-8'),
     'T19 trạm đã cài mà chưa chuyển bộ não cũ: KHÔNG báo "mới nhất", chuyển đồ khi thấy bộ não cũ')

# ---------------- T18b hai bộ não: dừng hỏi, chưa đổi gì; chọn rồi chạy lại thì chuyển
OLD2 = NHA / 'Desktop' / 'Bộ Não Thứ Hai'
shutil.copytree(OLD, OLD2, ignore=shutil.ignore_patterns('node_modules'))
ZD = tram_gia('Tram-D-hai-bo-nao')
d_truoc = anh_chup(ZD)
rc, out = chay_tram(ZD, T / 'may18b')
kiem(rc == 0 and 'nhiều hơn một bộ não' in out and 'CHƯA CÀI GÌ' in out and anh_chup(ZD) == d_truoc and not (T / 'may18b' / 'cai-dat.json').exists(),
     'T18b hai bộ não: dừng hỏi khách, liệt kê cả hai, chưa đổi gì trên trạm')
rc, out = chay_tram(ZD, T / 'may18b', XUONG_BO_NAO_CU=str(OLD))
kiem(rc == 0 and 'Thấy bộ não cũ' in out and (ZD / 'workspace' / 'xuong-video' / 'du-an' / '2026-12-01_bni' / 'render' / 'cuoi.mp4').is_file(),
     'T18b khách chọn bộ não (XUONG_BO_NAO_CU): chạy lại thì chuyển đúng bộ đó')
rc, out = chay_tram(tram_gia('Tram-D2-bo-qua'), T / 'may18b2', XUONG_BO_QUA_BO_NAO_CU='1')
kiem(rc == 0 and 'Thấy bộ não cũ' not in out and 'nhiều hơn một bộ não' not in out, 'T18b khách không muốn chuyển (XUONG_BO_QUA_BO_NAO_CU=1): cài sạch, không chuyển gì')
shutil.rmtree(OLD2)

# ---------------- T21 trùng tên + T22 xem trước không đổi gì
ZG = tram_gia('Tram-G-trung-ten', co_vai=False, skill_tram=('ab-edit',), goc_ten=('kol-noi',), vai_trung=(AGENT_XUONG[0],))
them_g = ('home/skills/ab-edit/SKILL.md', f'.claude/agents/{AGENT_XUONG[0]}')
g_truoc, reg_g = bao_ve(ZG, them_g), json.loads((ZG / 'home' / 'skills' / 'registry.json').read_text(encoding='utf-8'))
MAY21 = T / 'may21'
toan_truoc = anh_chup(T)
rc, out = chay_tram(ZG, MAY21, XUONG_XEM='1')
kiem(rc == 0 and 'XEM TRƯỚC' in out and 'Bộ não cũ' in out and 'KHÔNG ghi đè' in out and 'ab-edit' in out and 'kol-noi' in out and AGENT_XUONG[0][:-3] in out
     and anh_chup(T) == toan_truoc and not MAY21.exists(),
     'T22 xem trước: nêu bộ não cũ, kỹ năng/vai trạm trùng tên sẽ không ghi đè; không một tệp nào trên máy thay đổi')
rc, out = chay_tram(ZG, MAY21)
bo = ('ab-edit', 'kol-noi')
kiem(rc == 0 and bao_ve(ZG, them_g) == g_truoc
     and not (ZG / '.claude' / 'skills' / 'ab-edit').exists() and not (ZG / 'home' / 'skills' / 'kol-noi').exists() and not (ZG / '.claude' / 'skills' / 'kol-noi').exists()
     and all((ZG / 'home' / 'skills' / s / 'SKILL.md').is_file() for s in TEN_17 if s not in bo)
     and '⚠ Kỹ năng "ab-edit"' in out and '⚠ Kỹ năng "kol-noi"' in out and 'trùng tên vai của trạm' in out,
     'T21 trùng tên: kỹ năng và vai của trạm cùng tên không bị đè (băm giữ nguyên), kỹ năng khác vẫn cài, có ⚠')
kiem_vault(ZG, reg_g, 'T21', bo_qua=bo)
kiem(all('owner_agent' not in (ZG / 'home' / 'skills' / s / 'SKILL.md').read_text(encoding='utf-8') for s in TEN_17 if s not in bo)
     and (ZG / '.claude' / 'agents' / AGENT_XUONG[1]).is_file() and DAU_TAY[:20] not in (ZG / '.claude' / 'agents' / AGENT_XUONG[1]).read_text(encoding='utf-8'),
     'T21 trạm không có vai MARKETING_LEAD: không gắn owner_agent; agent xưởng không gắn dấu của trạm; tệp khách trong skill trùng tên không bị chép nhầm')

# ---------------- T20 Trạm số 0 giả (nhận ra bằng dấu sop-19, không có cờ che_do)
Z0g = tram_gia('Tram-0-gia')
viet(Z0g / 'home' / 'skills' / 'video-ngan-nguoi-noi' / 'SKILL.md',
     '---\nname: "video-ngan-nguoi-noi"\ndescription: "gốc"\nmetadata:\n  source_sops: "sop-19-san-xuat-va-dong-goi-xuong-video-ai@1.3.0#abc"\n---\n\n# gốc Trạm 0\n')
viet(Z0g / 'home' / 'skills' / 'kol-noi' / 'SKILL.md', '---\nname: "kol-noi"\ndescription: "gốc Trạm 0"\n---\n\n# gốc\n')
z0_prot, z0_home = bao_ve(Z0g), bam_cay(Z0g / 'home')
rc, out = chay_tram(Z0g, T / 'may20')
kiem(rc == 0 and 'Trạm số 0' in out and bam_cay(Z0g / 'home') == z0_home and bao_ve(Z0g) == z0_prot and 'Tải gói' not in out
     and not (Z0g / '.claude' / 'skills').exists() and not (Z0g / '.claude' / 'rules').exists(),
     'T20 Trạm số 0 (dấu sop-19): home/skills, sổ kỹ năng, vai, CLAUDE.md, cài đặt, hooks không bị ghi, không tải kho từ R2')

# ---------------- T18c khách đồng ý tắt xưởng ở bộ não cũ
old_hv = bam(OLD / '08_XUONG_VIDEO' / 'du-an' / '2026-12-01_bni' / 'render' / 'cuoi.mp4')
rc, out = chay_tram(ZB, MAY18, goi=None, XUONG_TAT_BO_NAO_CU='1')
cl_cu = (OLD / 'CLAUDE.md').read_text(encoding='utf-8')
kiem(rc == 0 and 'Tắt xưởng ở bộ não cũ' in out and not any((OLD / '.claude' / 'skills' / s).exists() for s in TEN_17)
     and 'đã chuyển sang Trạm ZAIOS' in cl_cu and 'CHI_MUC_XUONG' not in cl_cu and (RAC / 'kol-noi').exists(),
     'T18c tắt bộ não cũ khi khách OK: khối cũ thành lời chuyển hướng, skill/agent xưởng cũ vào Thùng rác')
kiem(bam(OLD / '08_XUONG_VIDEO' / 'du-an' / '2026-12-01_bni' / 'render' / 'cuoi.mp4') == old_hv and (OLD / '01_THUONG_HIEU' / 'ho-so.md').is_file()
     and json.loads((XB / 'xuong.json').read_text(encoding='utf-8'))['bo_nao_cu']['da_tat'],
     'T18c ngăn xưởng cũ (dự án, thành phẩm) và các ngăn khác giữ nguyên; xuong.json ghi đã tắt')
rc, out = chay_tram(ZB, MAY18, goi=None)
kiem('ĐÃ LÀ BẢN MỚI NHẤT' in out, 'T18c sau khi tắt: chạy lại báo mới nhất')


# ---------------- cai.ps1: tìm lại phần mềm đã có trước khi áp quy tắc ổ C
def thu_ps1():
    ps = shutil.which('powershell') if cx.WIN else None
    host = shutil.which('hostname')
    if not ps or not host:
        print('BỎ QUA T18d cai.ps1: không có PowerShell Windows để thử')
        return
    nguon_gia = T / 'ps1-nguon'
    viet(nguon_gia / 'cai' / 'cai_xuong.py', 'import sys\nprint("ARGS|" + "|".join(sys.argv[1:]))\n')
    shutil.copy2(KHO / 'cai' / 'cai-chinh.ps1', nguon_gia / 'cai' / 'cai-chinh.ps1')

    def may_gia(goc):
        subprocess.run([sys.executable, '-m', 'venv', '--without-pip', str(goc / 'venv')], check=True, capture_output=True)
        (goc / 'uv').mkdir(parents=True, exist_ok=True)
        shutil.copy2(host, goc / 'uv' / 'uv.exe')
        return goc

    def chay_ps1(z, **env):
        r = subprocess.run([ps, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command',
                            "Get-Content -Raw -Encoding UTF8 '%s' | iex" % (KHO / 'cai' / 'cai-chinh.ps1')],
                           cwd=z, capture_output=True, text=True, encoding='utf-8', errors='replace',
                           env=dict(os.environ, XUONG_NGUON=str(nguon_gia), **env))
        return r.returncode, r.stdout + r.stderr

    la = T / 'localappdata'
    may_la = may_gia(la / 'XuongVideoAI')
    zps = tram_gia('Tram-ps1')
    rc, out = chay_ps1(zps, LOCALAPPDATA=str(la))
    arg = next((x for x in out.splitlines() if x.startswith('ARGS|')), '')
    kiem(rc == 0 and f'--may|{may_la}' in arg and 'dùng lại' in out, 'T18d cai.ps1: máy đã có phần mềm ở %LOCALAPPDATA%\\XuongVideoAI thì dùng lại, không tải uv/Python lại')
    if rc != 0 or not arg:
        print(out[-800:])
    may_tuy = may_gia(T / 'may-tuy-chon')
    viet(OLD / '.claude' / 'xuong-video.json', json.dumps({'may': str(may_tuy)}))
    rc, out = chay_ps1(zps, LOCALAPPDATA=str(T / 'localappdata-trong'), XUONG_BO_NAO_CU=str(OLD))
    arg = next((x for x in out.splitlines() if x.startswith('ARGS|')), '')
    kiem(rc == 0 and f'--may|{may_tuy}' in arg, 'T18d cai.ps1: đọc mục "may" trong .claude/xuong-video.json của bộ não cũ để dùng lại phần mềm')
    sai = T / 'khong-phai-tram'
    sai.mkdir(exist_ok=True)
    rc, out = chay_ps1(sai, LOCALAPPDATA=str(la))
    kiem(rc != 0 and 'Trạm ZAIOS' in out, 'T18d cai.ps1: thư mục không phải trạm/bộ não thì DỪNG, lời nói cả hai loại thư mục')

    # ---- 0.6.1: tệp khởi động cai.ps1 (ASCII, không BOM) + bỏ chỗ phần mềm trong gói MSIX / Python hỏng
    raw = (KHO / 'cai' / 'cai.ps1').read_bytes()
    kiem(not raw.startswith(b'\xef\xbb\xbf') and all(b < 128 for b in raw), 'T18e cai.ps1 là tệp khởi động chỉ chữ ASCII, không BOM (lệnh irm|iex không vấp dòng đỏ)')
    kiem((KHO / 'cai' / 'cai-chinh.ps1').read_bytes().startswith(b'\xef\xbb\xbf'), 'T18e cai-chinh.ps1 giữ BOM UTF-8 (chạy từ tệp trên PowerShell 5.1 đúng dấu tiếng Việt)')
    # lệnh khách (Get-Content | iex giả lập irm | iex) đi qua cai.ps1 → cai-chinh.ps1 chạy như tệp
    r = subprocess.run([ps, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command',
                        "Get-Content -Raw -Encoding UTF8 '%s' | iex" % (KHO / 'cai' / 'cai.ps1')],
                       cwd=zps, capture_output=True, text=True, encoding='utf-8', errors='replace',
                       env=dict(os.environ, XUONG_NGUON=str(nguon_gia), LOCALAPPDATA=str(la)))
    out = r.stdout + r.stderr
    arg = next((x for x in out.splitlines() if x.startswith('ARGS|')), '')
    kiem(r.returncode == 0 and f'--may|{may_la}' in arg and 'dùng lại' in out and 'DUNG' not in out and 'not recognized' not in out,
         'T18e lệnh khách qua cai.ps1 → tải cai-chinh.ps1 thành tệp → chạy tiếp, không dòng đỏ')
    ao = T / 'AppData-ao' / 'Local' / 'Packages' / 'Claude_pzs8sxrjxfjjc' / 'LocalCache' / 'Local'
    may_ao = may_gia(ao / 'XuongVideoAI')
    viet(OLD / '.claude' / 'xuong-video.json', json.dumps({'may': str(may_ao)}))
    nha_that = T / 'nha-that'
    rc, out = chay_ps1(zps, LOCALAPPDATA=str(ao), USERPROFILE=str(nha_that), XUONG_BO_NAO_CU=str(OLD))
    arg = next((x for x in out.splitlines() if x.startswith('ARGS|')), '')
    may_dung = arg.split('--may|')[-1].split('|')[0]
    kiem(rc == 0 and 'Bỏ qua phần mềm xưởng cũ' in out and may_dung != str(may_ao) and '\\Packages\\' not in may_dung and '\\LocalCache\\' not in may_dung,
         'T18e mục "may" trỏ vào ...\\Packages\\...\\LocalCache\\ (gói Claude cửa hàng) → bỏ qua, báo 1 dòng, không dùng lại')
    kiem(may_dung == str(nha_that / 'XuongVideoAI'), 'T18e %LOCALAPPDATA% bị ảo hóa thì mặc định đặt ở thư mục người dùng, không rơi vào LocalCache')
    hong = T / 'may-hong'
    (hong / 'venv' / 'Scripts').mkdir(parents=True, exist_ok=True)
    (hong / 'venv' / 'Scripts' / 'python.exe').write_text('khong phai python', encoding='utf-8')
    viet(OLD / '.claude' / 'xuong-video.json', json.dumps({'may': str(hong)}))
    rc, out = chay_ps1(zps, LOCALAPPDATA=str(T / 'localappdata-trong'), XUONG_BO_NAO_CU=str(OLD))
    arg = next((x for x in out.splitlines() if x.startswith('ARGS|')), '')
    kiem(rc == 0 and f'--may|{hong}' not in arg and 'Python ở đó không chạy được' in out, 'T18e venv có python.exe nhưng không chạy được → bỏ qua, báo 1 dòng, không dừng')


thu_ps1()

print('\nKẾT QUẢ:', 'ĐẠT HẾT' if ok else 'CÓ MỤC HỎNG')
sys.exit(0 if ok else 1)
