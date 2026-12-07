"""Công cụ xuất bản 1 chiều (Fail-Closed) từ Trạm số 0 sang kho phát hành học viên xuong-video-ai.

    python -X utf8 cong-cu/dong_bo_tram_0.py --xem-truoc [--tram-0 <đường_dẫn>]
    python -X utf8 cong-cu/dong_bo_tram_0.py --ghi [--tram-0 <đường_dẫn>]
    python -X utf8 cong-cu/dong_bo_tram_0.py --kiem-ro-ri

Luật cốt lõi:
1. Fail-Closed: chỉ đọc đúng các skill khai trong cong-cu/ban_ke_dong_bo.json, không bao giờ quét tràn lan home/skills/.
2. Mỗi skill xuất ra chỉ giữ tối đa 4 thành phần chuẩn SOP-03 / agentskills.io: SKILL.md, scripts/, references/, assets/.
3. Làm gọn frontmatter SKILL.md cho học viên (giữ name, description; bỏ metadata/source_sops nội bộ và dòng AUTO-GENERATED).
4. Đồng bộ assets/subagents/*.md ra goi/<goi>/agents/*.md cho bộ cài Claude Code.
5. Cổng Zero-Leakage (--kiem-ro-ri): chặn cứng đường dẫn cá nhân, khóa bí mật và tệp .mp4/.webp nặng nằm nhầm.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BAN_KE_P = Path(__file__).resolve().parent / "ban_ke_dong_bo.json"

# Dòng chỉ dẫn chèn ngay sau frontmatter của mỗi skill xuất cho khách (Trạm 0 không có dòng này; 0.6.0)
DONG_CHI_DAN_XUONG = ("> **Xưởng Video AI:** trước khi làm, đọc `CHI_MUC_XUONG.md` ở ngăn xưởng (đường dẫn ghi ở mục `xuong` trong "
                      "`.claude/xuong-video.json`; trên Trạm ZAIOS là `workspace/xuong-video/`). Cảnh, nhạc, tiếng, ảnh chọn qua "
                      "`tai-nguyen/<loại>/CHI_MUC.md`.")
# Chỉ giữ những khóa này của catalog Trạm 0 cho khách (bỏ projects, owner_agent và mọi thứ nội bộ)
KHOA_CATALOG_GIU = ("name", "description", "scope", "workstream", "workflow")
TU_NOI_BO_CAM = ("duc-tue-nam", "đức tuệ nam", "zenotera-ai-academy", "zenotera ai academy", "projects")

THU_MUC_QUET_RO_RI = ("goi", "cai", "cong-cu", "xuong-mau", "tai-nguyen", "docs")
TEP_GOC_QUET_RO_RI = ("AGENTS.md", "README.md", "PHIEN_BAN.json")
DUOI_NHI_PHAN_BO_QUA_TEXT = {
    ".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac",
    ".mp4", ".mov", ".mkv", ".webm",
    ".webp", ".png", ".jpg", ".jpeg", ".gif", ".ico",
    ".tflite", ".task", ".onnx", ".ttf", ".otf", ".woff", ".woff2",
    ".zip", ".gz", ".tar", ".pyc",
}


def doc_ban_ke() -> dict:
    return json.loads(BAN_KE_P.read_text(encoding="utf-8"))


def do_tram_0(chi_dinh: str | None = None) -> Path:
    """Tìm gốc Trạm số 0 theo tham số --tram-0 hoặc tự dò ngược lên thư mục cha có ZAIOS.md + home/skills/."""
    if chi_dinh:
        p = Path(chi_dinh).resolve()
        if not (p / "home" / "skills").is_dir():
            sys.exit(f"DỪNG: Không thấy thư mục home/skills tại {p}")
        return p
    for p in REPO.parents:
        if (p / "ZAIOS.md").is_file() and (p / "home" / "skills").is_dir():
            return p
    sys.exit("DỪNG: Không tự dò được gốc Trạm số 0. Hãy truyền rõ --tram-0 <đường_dẫn>.")


def _giai_gia_tri_yaml(s: str) -> str:
    s = s.strip()
    if s.startswith('"') and s.endswith('"'):
        try:
            return json.loads(s)
        except Exception:
            return s[1:-1]
    if s.startswith("'") and s.endswith("'"):
        return s[1:-1].replace("''", "'")
    return s


def lam_gon_skill_md(nd: str, ten_skill: str) -> str:
    """Giữ frontmatter sạch (name, description) cho học viên; bỏ metadata/source_sops nội bộ và dòng AUTO-GENERATED."""
    nd = nd.replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", nd, re.S)
    if not m:
        return nd
    fm, than = m.group(1), m.group(2)
    ten, mo_ta = ten_skill, ""
    dong_fm = fm.splitlines()
    i = 0
    while i < len(dong_fm):
        d = dong_fm[i]
        if d.startswith("name:"):
            ten = _giai_gia_tri_yaml(d.split(":", 1)[1]) or ten_skill
        elif d.startswith("description:"):
            phan = d.split(":", 1)[1].strip()
            if phan in (">", "|", ">-", "|-"):
                i += 1
                khuc = []
                while i < len(dong_fm) and (dong_fm[i].startswith("  ") or not dong_fm[i].strip()):
                    khuc.append(dong_fm[i].strip())
                    i += 1
                mo_ta = (" ".join(x for x in khuc if x) if phan.startswith(">") else "\n".join(khuc)).strip()
                continue
            mo_ta = _giai_gia_tri_yaml(phan)
        i += 1
    # Bỏ dòng comment AUTO-GENERATED ngay đầu thân nếu có
    than = re.sub(r"^\s*<!--\s*AUTO-GENERATED[^>]*-->\s*\n?", "", than)
    can_ngoac = any(c in mo_ta for c in (":", "#", '"', "\n")) or mo_ta.startswith(("-", "[", "{", "'"))
    dong_mo_ta = f"description: {json.dumps(mo_ta, ensure_ascii=False)}" if can_ngoac else f"description: {mo_ta}"
    dau = f"---\nname: {ten}\n{dong_mo_ta}\n---\n"
    than = than.lstrip("\n")
    if not than.startswith(DONG_CHI_DAN_XUONG):
        than = DONG_CHI_DAN_XUONG + "\n\n" + than
    return dau + "\n" + than


def co_bo_qua(rel: Path, bk: dict) -> bool:
    cho_phep = set(bk["thanh_phan_cho_phep"])
    if rel.parts[0] not in cho_phep:
        return True
    bo_ten = set(bk["bo_qua_ten"])
    bo_tien_to = tuple(bk["bo_qua_tien_to"])
    bo_duoi = tuple(bk["bo_qua_duoi"])
    for part in rel.parts:
        if part in bo_ten or part.startswith(bo_tien_to):
            return True
    if rel.name.endswith(bo_duoi):
        return True
    return False


def tap_tep_nguon_skill(src_skill: Path, ten_skill: str, bk: dict) -> dict[str, bytes]:
    """Đọc tập tệp hợp lệ của 1 skill từ home/skills/<ten_skill> thành {rel_posix: bytes}."""
    ket = {}
    for f in sorted(src_skill.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(src_skill)
        if co_bo_qua(rel, bk):
            continue
        rp = rel.as_posix()
        if rp == "SKILL.md":
            nd = lam_gon_skill_md(f.read_text(encoding="utf-8"), ten_skill)
            ket[rp] = nd.encode("utf-8")
        elif f.suffix.lower() in {".py", ".md", ".json", ".ts", ".tsx", ".mjs", ".cjs", ".js", ".html", ".css", ".txt", ".sh", ".ps1"}:
            try:
                ket[rp] = f.read_text(encoding="utf-8").replace("\r\n", "\n").encode("utf-8")
            except UnicodeDecodeError:
                ket[rp] = f.read_bytes()
        else:
            ket[rp] = f.read_bytes()
    return ket


def xuat_catalog(tram_0: Path, ghi: bool = False) -> int:
    """Xuất goi/<gói>/catalog.json: tên hiển thị, nhóm, quy trình và phiên bản từng skill, lấy từ home/skills/registry.json của Trạm 0.
    Đã làm sạch (bỏ projects, owner_agent, tên nội bộ) để bộ cài ghi vào sổ kỹ năng của trạm khách, màn Quy Trình hiện đúng tên/nhóm."""
    bk = doc_ban_ke()
    p = tram_0 / "home" / "skills" / "registry.json"
    if not p.is_file():
        print("  (Trạm không có home/skills/registry.json: bỏ qua catalog.json)")
        return 0
    reg = json.loads(p.read_text(encoding="utf-8-sig"))
    muc = {x.get("id"): x for x in reg.get("vault_skills", []) if isinstance(x, dict)}
    for ma_goi, ds in bk["goi"].items():
        ra = {}
        for s in ds:
            x = muc.get(s)
            if not x or not isinstance(x.get("catalog"), dict):
                print(f"DỪNG: skill {s} chưa có mục catalog trong registry Trạm 0.")
                return 1
            c = {k: x["catalog"][k] for k in KHOA_CATALOG_GIU if k in x["catalog"]}
            ra[s] = {"version": str(x.get("version") or ""), "catalog": c}
        nd = json.dumps({"_ghi_chu": "Sinh bởi cong-cu/dong_bo_tram_0.py từ sổ kỹ năng Trạm 0 (đã làm sạch). Đừng sửa tay.",
                         "skills": ra}, ensure_ascii=False, indent=2) + "\n"
        lot = [t for t in TU_NOI_BO_CAM if t in nd.lower()]
        if lot:
            print(f"DỪNG: catalog của gói {ma_goi} còn từ nội bộ {lot}. Chưa ghi.")
            return 1
        if ghi:
            (REPO / "goi" / ma_goi / "catalog.json").write_text(nd, encoding="utf-8", newline="\n")
    print(f"✔ catalog.json: {sum(len(v) for v in bk['goi'].values())} skill, đã làm sạch" + (" (đã ghi)" if ghi else " (xem trước)"))
    return 0


def dong_bo(tram_0: Path, ghi: bool = False) -> int:
    bk = doc_ban_ke()
    tong_so_skill = sum(len(v) for v in bk["goi"].values())
    home_skills = tram_0 / "home" / "skills"
    thieu = []
    for ma_goi, ds_skill in bk["goi"].items():
        for s in ds_skill:
            if not (home_skills / s / "SKILL.md").is_file():
                thieu.append(f"{ma_goi}/{s} (thiếu {home_skills / s / 'SKILL.md'})")
    if thieu:
        print(f"DỪNG: Chưa đủ {tong_so_skill} skill trong home/skills/ của Trạm số 0:")
        for t in thieu:
            print(f"  - {t}")
        return 1

    che_do = "GHI THẬT" if ghi else "XEM TRƯỚC (chưa sửa tệp)"
    print(f"== ĐỒNG BỘ 1 CHIỀU TRẠM #0 → KHO XUONG-VIDEO-AI ({che_do}) ==")
    tong_moi = tong_sua = tong_xoa = tong_giu = 0

    for ma_goi, ds_skill in bk["goi"].items():
        goi_dir = REPO / "goi" / ma_goi
        subagents_goi: dict[str, bytes] = {}
        for s in ds_skill:
            src_skill = home_skills / s
            dich_skill = goi_dir / "skills" / s
            moi_map = tap_tep_nguon_skill(src_skill, s, bk)
            cu_map = {
                f.relative_to(dich_skill).as_posix(): f.read_bytes()
                for f in sorted(dich_skill.rglob("*"))
                if f.is_file() and "__pycache__" not in f.parts and not f.name.endswith(".pyc")
            } if dich_skill.is_dir() else {}

            n_moi = n_sua = n_xoa = n_giu = 0
            for rp, b_moi in moi_map.items():
                if rp not in cu_map:
                    n_moi += 1
                elif hashlib.sha256(cu_map[rp]).digest() != hashlib.sha256(b_moi).digest():
                    n_sua += 1
                else:
                    n_giu += 1
                if ghi and (rp not in cu_map or cu_map[rp] != b_moi):
                    out_f = dich_skill / rp
                    out_f.parent.mkdir(parents=True, exist_ok=True)
                    out_f.write_bytes(b_moi)
                if rp.startswith("assets/subagents/") and rp.endswith(".md") and len(Path(rp).parts) == 3:
                    subagents_goi[Path(rp).name] = b_moi

            for rp in sorted(set(cu_map) - set(moi_map)):
                n_xoa += 1
                if ghi:
                    p_xoa = dich_skill / rp
                    p_xoa.unlink(missing_ok=True)
                    cha = p_xoa.parent
                    while cha != dich_skill and cha.exists() and not any(cha.iterdir()):
                        cha.rmdir()
                        cha = cha.parent

            tong_moi += n_moi
            tong_sua += n_sua
            tong_xoa += n_xoa
            tong_giu += n_giu
            print(f"  [{ma_goi}/{s:24s}] +{n_moi} mới · ~{n_sua} đổi · -{n_xoa} xóa · ={n_giu} giữ")

        # Đồng bộ assets/subagents/*.md ra goi/<ma_goi>/agents/*.md
        if subagents_goi:
            ag_dir = goi_dir / "agents"
            if ghi:
                ag_dir.mkdir(parents=True, exist_ok=True)
                for ten_ag, b_ag in sorted(subagents_goi.items()):
                    (ag_dir / ten_ag).write_bytes(b_ag)
                for f_cu in sorted(ag_dir.glob("*.md")):
                    if f_cu.name not in subagents_goi:
                        f_cu.unlink()

    print(f"Tổng hợp {tong_so_skill} skill: +{tong_moi} mới, ~{tong_sua} đổi, -{tong_xoa} xóa, ={tong_giu} giữ nguyên.")
    rc_cat = xuat_catalog(tram_0, ghi)
    if rc_cat:
        return rc_cat
    if ghi:
        return kiem_ro_ri(REPO)
    return 0


def _mau_kiem_ro_ri():
    """Tạo danh sách biểu thức chặn rò rỉ (ghép động để tệp này không tự khớp chính nó)."""
    p_dtn = r"(?i)[a-z]:[\\/]+" + "duc" + "tuenam"
    p_gd = r"(?i)[a-z]:[\\/]+" + "my" + r"\s+" + "drive"
    p_zv = "ZAIOS" + "_VAULT"
    p_ab = r"(?i)\ban[\s_-]*" + "bình\\s+ai\\b|" + "anthony" + "8689"
    p_r2_gan = "R2_SECRET" + r"_ACCESS_KEY\s*[:=]\s*['\"]?[A-Za-z0-9_/+=]{12,}"
    p_r2_ten = "R2_SECRET" + "_ACCESS_KEY"
    p_akia = "AK" + r"IA[0-9A-Z]{16}"
    p_gh = r"(?:ghp|github_pat)_[A-Za-z0-9_]{20,}"
    p_sk = r"\bsk-[A-Za-z0-9_-]{24,}\b"
    p_ai = "AI" + r"za[0-9A-Za-z_-]{32,}"
    p_pk = "-----BEGIN " + r"(?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    return [
        ("duong-dan-ca-nhan-tram-0", re.compile(p_dtn), set()),
        ("duong-dan-google-drive-ca-nhan", re.compile(p_gd), set()),
        ("bien-ket-noi-bo-zaios-vault", re.compile(p_zv), set()),
        ("thuong-hieu-cong-tac-vien-ngoai", re.compile(p_ab), set()),
        ("gan-khoa-bi-mat-r2", re.compile(p_r2_gan), set()),
        ("nhac-ten-khoa-r2-ngoai-cong-cu", re.compile(p_r2_ten), {"cong-cu/tai_len_r2.py"}),
        ("khoa-aws-akia", re.compile(p_akia), set()),
        ("token-github", re.compile(p_gh), set()),
        ("khoa-api-sk", re.compile(p_sk), set()),
        ("khoa-google-aiza", re.compile(p_ai), set()),
        ("private-key-pem", re.compile(p_pk), set()),
    ]


def kiem_ro_ri(goc_repo: Path = REPO) -> int:
    """Quét Zero-Leakage trên goi/, cai/, cong-cu/, xuong-mau/, tai-nguyen/."""
    bk = doc_ban_ke()
    nhac_cho_phep = tuple(bk.get("nhac_mau_cho_phep") or ())
    tran_mb = float(bk.get("gioi_han_nhac_mau_mb") or 2.0)
    mau_chan = _mau_kiem_ro_ri()
    cho_phep_skill = set(bk["thanh_phan_cho_phep"])
    loi = []

    # 1. Kiểm cấu trúc cấp 1 của mọi skill trong goi/*/skills/*/
    for sk in sorted((goc_repo / "goi").glob("*/skills/*")):
        if not sk.is_dir():
            continue
        la = sorted(p.name for p in sk.iterdir() if p.name not in cho_phep_skill)
        if la:
            loi.append(f"cau-truc-skill: {sk.relative_to(goc_repo).as_posix()} chứa mục ngoài chuẩn SOP-03: {la}")

    # 2. Quét tệp media nặng & nội dung văn bản nhạy cảm
    ds_tep_quet = []
    for ten_goc in TEP_GOC_QUET_RO_RI:
        fg = goc_repo / ten_goc
        if fg.is_file():
            ds_tep_quet.append(fg)
    for tm in THU_MUC_QUET_RO_RI:
        goc_tm = goc_repo / tm
        if goc_tm.is_dir():
            ds_tep_quet.extend(sorted(goc_tm.rglob("*")))

    so_tep = 0
    for p in ds_tep_quet:
        if not p.is_file() or any(x in p.parts for x in ("__pycache__", "node_modules", ".git")):
            continue
        so_tep += 1
        rel = p.relative_to(goc_repo).as_posix()
        duoi = p.suffix.lower()

        if duoi in {".mp4", ".webp", ".mov", ".mkv", ".avi", ".kdbx"}:
            loi.append(f"tep-nang-cam: {rel} ({p.stat().st_size / 1e6:.2f} MB)")
            continue
        if duoi in {".mp3", ".wav", ".m4a", ".flac"}:
            co_mb = p.stat().st_size / 1e6
            if not rel.startswith(nhac_cho_phep) or co_mb > tran_mb:
                loi.append(f"am-thanh-ngoai-mau: {rel} ({co_mb:.2f} MB)")
            continue
        if duoi in DUOI_NHI_PHAN_BO_QUA_TEXT:
            continue

        try:
            nd = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for nhan, rx, ngoai_le in mau_chan:
            if rel in ngoai_le:
                continue
            for so_dong, dong in enumerate(nd.splitlines(), 1):
                if rx.search(dong):
                    loi.append(f"{nhan}: {rel}:L{so_dong}")
                    break

    if loi:
        print(f"✘ KIỂM RÒ RỈ THẤT BẠI ({len(loi)} lỗi trên {so_tep} tệp):")
        for d in loi:
            print(f"  - {d}")
        return 1
    print(f"✔ KIỂM RÒ RỈ XANH (0 lỗi trên {so_tep} tệp trong toàn kho)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tram-0", help="đường dẫn gốc Trạm số 0 (mặc định tự dò thư mục cha có ZAIOS.md + home/skills)")
    ap.add_argument("--xem-truoc", action="store_true", help="so sánh 13 skill từ home/skills/ mà không ghi đè")
    ap.add_argument("--ghi", action="store_true", help="xuất 1 chiều 13 skill từ home/skills/ sang goi/*/skills/")
    ap.add_argument("--chi-catalog", action="store_true", help="chỉ xuất goi/*/catalog.json từ registry Trạm 0 (cùng --ghi để ghi thật)")
    ap.add_argument("--kiem-ro-ri", action="store_true", help="chạy cổng Zero-Leakage quét đường dẫn cá nhân, khóa và media nặng")
    a = ap.parse_args()

    if a.chi_catalog:
        return xuat_catalog(do_tram_0(a.tram_0), ghi=a.ghi)
    if not (a.xem_truoc or a.ghi or a.kiem_ro_ri):
        ap.print_help()
        return 1
    if a.xem_truoc and a.ghi:
        sys.exit("DỪNG: Chỉ chọn một trong hai: --xem-truoc hoặc --ghi.")

    rc = 0
    if a.xem_truoc or a.ghi:
        tram_0 = do_tram_0(a.tram_0)
        rc = dong_bo(tram_0, ghi=a.ghi)
        if rc or a.ghi:
            return rc
    if a.kiem_ro_ri:
        rc = kiem_ro_ri(REPO)
    return rc


if __name__ == "__main__":
    sys.exit(main())
