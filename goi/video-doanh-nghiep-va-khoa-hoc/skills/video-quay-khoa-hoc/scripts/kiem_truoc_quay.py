"""Kiểm một bài trước khi quay, dựa trên sổ lỗi đã gặp (references/loi-da-gap.md). Có ✘ thì không quay.

  python kiem_truoc_quay.py <thư mục bài>

Mỗi mục kiểm ghi số lỗi trong sổ mà nó chặn. Gặp lỗi mới khóa được bằng máy thì thêm một mục kiểm ở đây.
"""
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from chung import cau_hinh, do_dai, utf8  # noqa: E402

KY_TU_GIAY = 20.0      # giọng đọc tốc ~1,09 đọc khoảng 20 ký tự mỗi giây (đo ở bài mẫu); đổi giọng thì đo lại
PHU_GIAY = 25          # màn tên bài, tổng kết, intro, outro, đoạn tua chờ


def main():
    utf8()
    bai = Path(sys.argv[1]).resolve()
    loi, nhac = [], []
    def hong(s): loi.append(s); print('✘ ' + s)
    def dat(s): print('✔ ' + s)
    def canh(s): print('⚠ ' + s)

    ch = cau_hinh()
    (dat if ch.get('tiLe', 1) >= 1.5 else hong)(f"phóng giao diện {ch.get('tiLe')} (lỗi 8: chữ nhỏ)")
    for f in ('bai.json', 'loi.json', 'phu-de.json', 'kich-ban.json'):
        if not (bai / f).exists():
            hong(f'thiếu {f}')
    if loi:
        sys.exit(1)
    meta = json.loads((bai / 'bai.json').read_text(encoding='utf-8'))
    lo = json.loads((bai / 'loi.json').read_text(encoding='utf-8'))
    pd = json.loads((bai / 'phu-de.json').read_text(encoding='utf-8'))
    kb = json.loads((bai / 'kich-ban.json').read_text(encoding='utf-8'))
    ids = [b['id'] for b in kb['buoc']]

    thieu = [i for i in ids if i not in lo] + [i for i in ids if i not in pd]
    (hong if thieu else dat)('lời và phụ đề đủ cho mọi bước' + (f': thiếu {sorted(set(thieu))}' if thieu else ''))
    so = [k for k, v in lo.items() if re.search(r'\d', v)]
    (hong if so else dat)('lời đọc không có chữ số (máy đọc sai số)' + (f': {so}' if so else ''))

    # thời lượng so với kế hoạch (lỗi 10)
    ky_tu = sum(len(v) for v in lo.values())
    co_giong = all((bai / b['giong']).exists() for b in kb['buoc'] if b.get('giong'))
    giay_loi = sum(do_dai(bai / b['giong']) for b in kb['buoc'] if b.get('giong')) if co_giong else ky_tu / KY_TU_GIAY
    du_kien = giay_loi + PHU_GIAY
    ke_hoach = meta.get('phutKeHoach')
    mo_ta = f"dự kiến {du_kien / 60:.1f} phút ({'đo giọng thật' if co_giong else 'ước theo ' + str(ky_tu) + ' ký tự'})"
    if ke_hoach:
        ti = du_kien / (ke_hoach * 60)
        if ti < 0.7 or ti > 1.4:
            canh(f'{mo_ta}, kế hoạch {ke_hoach} phút: lệch nhiều, phải báo người dẫn trước khi quay (lỗi 10)')
            nhac.append(f'Thời lượng lệch kế hoạch: {du_kien / 60:.1f} so với {ke_hoach} phút')
        else:
            dat(f'{mo_ta}, kế hoạch {ke_hoach} phút')
    else:
        canh(f'{mo_ta}; bai.json chưa có "phutKeHoach" để so')

    # checklist nội dung (luật người dẫn 10/11/2026): lập trước khi quay, quay theo đúng checklist để không thiếu ý
    kh = bai / 'ke-hoach.json'
    ids = [b['id'] for b in kb['buoc']]
    if not kh.exists():
        hong('thiếu ke-hoach.json: lập checklist nội dung (mục tiêu, từng ý → bước nào, che gì) trước khi quay (lỗi 36)')
    else:
        k = json.loads(kh.read_text(encoding='utf-8'))
        y = k.get('y', [])
        print('Checklist nội dung: ' + k.get('muc_tieu', '(chưa ghi mục tiêu)'))
        for m in y:
            thieu = [x for x in m.get('buoc', []) if x not in ids]
            (hong if thieu or not m.get('buoc') else dat)(f"[{m.get('loai')}] {m.get('noi_dung')} → {', '.join(m.get('buoc', [])) or 'chưa gắn bước'}"
                                                          + (f" (không có bước {', '.join(thieu)})" if thieu else ''))
        loai = {m.get('loai') for m in y}
        for can in ('vi-sao', 'lam-that', 'ket-qua'):
            if can not in loai:
                hong(f'checklist thiếu ý loại "{can}" (bài phải có: vì sao cần, làm thật, kết quả thấy trên màn)')
        # người dẫn 10/11/2026: bài ngắn quá, chỉ một ví dụ → bài thực hành bắt buộc thêm ví dụ nghề khác và lỗi hay gặp (lỗi 41)
        if not k.get('bai_tong_quan'):
            for can in ('vi-du-khac', 'loi-hay-gap'):
                if can not in loai:
                    hong(f'checklist thiếu ý loại "{can}": bài thực hành phải có ví dụ cho nghề khác và lỗi hay gặp, cách sửa '
                         f'(bài tổng quan thì ghi "bai_tong_quan": true) (lỗi 41)')
        for nen in ('truoc-sau', 'luu-y'):
            if nen not in loai:
                canh(f'checklist chưa có ý loại "{nen}": thêm nếu bài cần cho đủ ý')
        if not k.get('muc_tieu'):
            hong('ke-hoach.json chưa ghi muc_tieu (sau bài người học làm được gì)')
        bo = [i for i in ids if not any(i in m.get('buoc', []) for m in y)]
        if bo:
            canh(f"bước không thuộc ý nào trong checklist: {', '.join(bo)} (bước thừa hay checklist thiếu?)")

    # lỗi 45: tự đọc sổ lỗi, nhắc đúng những lỗi cũ liên quan tới lệnh bài này dùng (người dẫn: lỗi đã ghi thì không được lặp)
    LIEN_QUAN = {'che': (35, 37, 39, 40), 'chu_trong': (37, 40), 'cho_xong': (13, 33, 34), 'sau_thay': (42,), 'bam': (39, 42),
                 'thanh_ben': (40,), 'gui_file': (28,), 'khung:': (29,), 'goto_claude': (7, 38), 'dan': (31,)}
    dung = set()
    for b in kb['buoc']:
        for h in b.get('lam', []):
            dung.add(h['lenh'])
            if 'chu_trong' in h: dung.add('chu_trong')
            if 'claude:thanh_ben' == h.get('chon'): dung.add('thanh_ben')
            if str(h.get('chon', '')).startswith('khung:'): dung.add('khung:')
            if h['lenh'] == 'goto' and 'claude.ai' in h.get('url', ''): dung.add('goto_claude')
    so = sorted({n for k in dung for n in LIEN_QUAN.get(k, ())})
    so_loi = Path(__file__).resolve().parent.parent / 'references' / 'loi-da-gap.md'
    if so and so_loi.exists():
        dong = {}
        for l in so_loi.read_text(encoding='utf-8').splitlines():
            o = [x.strip() for x in l.split('|')]
            if len(o) > 6 and o[1].isdigit():
                dong[int(o[1])] = o
        print('Nhắc từ sổ lỗi (bài này dùng ' + ', '.join(sorted(dung & set(LIEN_QUAN))) + '):')
        for n in so:
            if n in dong:
                print(f"  • lỗi {n}: {dong[n][4][:90]} → {dong[n][6][:150]}")

    # 11/11/2026 (người dẫn: bài 3 phút làm hơn một tiếng vì quay đi quay lại)
    # (a) cho_anh chỉ để chờ một thứ HIỆN RA (thẻ xin phép, trang mới); chờ Claude LÀM XONG phải dùng cho_xong / cho_mat
    #     (lỗi 58: chờ ảnh dấu tích, máy nhận nhầm nút cam giống hình, lời "xong rồi" phát khi Claude còn đang làm)
    for b in kb['buoc']:
        for h in b.get('lam', []):
            if h['lenh'] == 'cho_anh' and h.get('cho_gi') != 'hien':
                hong(f"bước {b['id']}: cho_anh phải ghi \"cho_gi\": \"hien\" (chờ thứ gì hiện ra). Chờ Claude làm xong thì dùng "
                     f"cho_xong (claude.ai) hoặc cho_mat với ảnh nút Stop (lỗi 58)")
    # (b) mỗi đoạn chỉ một lần chờ Claude: hỏng thì chỉ quay lại khoảng nửa phút, không phải cả mạch dài
    doan_ten = None; dem = {}
    for b in kb['buoc']:
        doan_ten = b.get('doan') or doan_ten or '1'
        if any(h['lenh'] in ('cho_xong', 'cho_mat') for h in b.get('lam', [])):
            dem.setdefault(doan_ten, []).append(b['id'])
    for ten_d, ds_b in dem.items():
        if len(ds_b) > 1:
            canh(f"đoạn \"{ten_d}\" có {len(ds_b)} lần chờ Claude ({', '.join(ds_b)}): nếu lần sau mở chat mới hoặc trang mới thì đặt "
                 f"\"doan\" ở bước đó, để hỏng chỉ phải quay lại một khúc ngắn")
    # thao tác
    for b in kb['buoc']:
        lam = b.get('lam', [])
        cho = any(h['lenh'] in ('cho_xong', 'cho_anh', 'cho_mat') for h in lam)   # cho_anh: chờ một ảnh mẫu hiện ra (chế độ chuột thật)
        if cho and co_giong and b.get('giong') and do_dai(bai / b['giong']) < 6.5:
            canh(f"bước {b['id']} chờ Claude trả lời nhưng lời chỉ {do_dai(bai / b['giong']):.1f}s, nên 7–10 giây (lỗi 13)")
        if cho:   # lỗi 33: lời nói về kết quả phát lúc AI còn đang soạn, kết quả hiện ra thì lời đã hết, người xem không kịp đọc
            sau = lam[[i for i, h in enumerate(lam) if h['lenh'] in ('cho_xong', 'cho_anh', 'cho_mat')][0] + 1:]
            if any(h['lenh'] in ('khoanh', 'phong') for h in sau):
                hong(f"bước {b['id']} có khoanh/phóng sau cho_xong/cho_anh: tách ra bước sau (bước chờ chỉ nói 'đang soạn, tua nhanh'; bước sau mới nói và khoanh kết quả) (lỗi 33)")
            i = kb['buoc'].index(b)
            if i + 1 < len(kb['buoc']) and co_giong:
                nx = kb['buoc'][i + 1]
                doc = (do_dai(bai / nx['giong']) if nx.get('giong') else 0) + sum(h.get('giay', 0) for h in nx.get('lam', []) if h['lenh'] == 'cho')
                if doc < 6:
                    canh(f"bước {nx['id']} ngay sau lúc AI trả lời xong chỉ {doc:.1f}s: kết quả cần đứng trên màn ít nhất 6 giây để người xem đọc (lỗi 33)")
        if not cho and co_giong and b.get('giong'):   # lỗi 31: thao tác ước lượng dài hơn lời quá 1,5 giây thì nghiệm thu báo dư
            uoc = sum({'goto': 2.5, 'bam': 1.0, 'dan': 1.0, 'go': 1.5, 'cuon': 1.2}.get(h['lenh'], 0) + (h.get('cho', 0) / 1000 if h['lenh'] != 'goto' else 0)
                      + (h.get('giay', 0) if h['lenh'] == 'khoanh' and h.get('doi') else 0) for h in lam)
            if uoc - do_dai(bai / b['giong']) > 1.5:
                canh(f"bước {b['id']} thao tác ước {uoc:.1f}s mà lời chỉ {do_dai(bai / b['giong']):.1f}s: viết lời dài thêm (lỗi 31)")
        for h in lam:
            chon = str(h.get('chon', ''))
            # luật người dẫn 10/11/2026: chỉ che đúng phần riêng tư (tên, chữ), còn lại để hiện cho người xem dễ hình dung
            if h['lenh'] == 'che' and 'vung' in h and h['vung'][2] * h['vung'][3] > 1280 * 720 * 0.08 and not h.get('rong'):
                hong(f"bước {b['id']} che vùng {h['vung']} quá rộng ({h['vung'][2] * h['vung'][3] * 100 // (1280 * 720)}% khung): chỉ che đúng chữ riêng tư bằng \"chu_trong\", "
                     f"vùng rộng thật sự cần thì ghi \"rong\": \"lý do\" (lỗi 37)")
            if h['lenh'] == 'goto' and h.get('url', '').rstrip('/') == 'https://claude.ai/new' and kb['buoc'].index(b) > 0 and not h.get('ly_do'):
                canh(f"bước {b['id']} mở chat mới bằng địa chỉ: nên bấm New chat cho người xem thấy (lỗi 38)")
            elif h['lenh'] == 'goto' and 'claude.ai' in h.get('url', '') and kb['buoc'].index(b) > 0 and not h.get('ly_do'):
                hong(f"bước {b['id']} nhảy thẳng địa chỉ {h['url']}: người xem không thấy bấm vào đâu. Bấm qua giao diện (thanh bên, nút, menu); "
                     f"chỉ goto khi có \"ly_do\" (lỗi 38)")
            if h['lenh'] == 'goto' and 'claude.ai' in h.get('url', '') and not h.get('cho_thay'):
                hong(f"bước {b['id']}: goto claude.ai thiếu \"cho_thay\" (lỗi 7)")
            if chon.startswith('main ') and not h.get('tuy_chon'):
                hong(f"bước {b['id']}: \"{chon}\" phụ thuộc câu trả lời của Claude, phải đặt \"tuy_chon\": true (lỗi 14)")
    # trang minh họa (lỗi 12)
    for f in (bai / 'minh-hoa').glob('*.html') if (bai / 'minh-hoa').exists() else []:
        s = f.read_text(encoding='utf-8', errors='replace')
        (dat if 'notranslate' in s else hong)(f'{f.name} chặn khung dịch của Chrome (lỗi 12)')
    # hồ sơ quay đang mở thì Playwright không mở được
    from quay_tay_that import tien_trinh_ho_so   # psutil, không dùng Get-CimInstance (treo máy)
    dem = lambda: str(len(tien_trinh_ho_so(ch['hoSoTrinhDuyet'])))
    if dem() not in ('', '0'):   # lỗi 53: chạy khô, diễn tập để cửa sổ hồ sơ quay mở; máy tự đóng nhẹ thay vì bắt chạy lại
        from quay_tay_that import dong_chrome
        print('  cửa sổ Chrome hồ sơ quay còn mở: máy tự đóng', flush=True); dong_chrome(ch['hoSoTrinhDuyet'])
    (hong if dem() not in ('', '0') else dat)('cửa sổ Chrome hồ sơ quay đã đóng')

    print('\nNhắc trước khi quay (máy không kiểm được):')
    for s in ['Báo người dẫn để trống màn quay trong lúc quay (lỗi 11)',
              'Tài khoản quay đang tắt "Search and reference chats" và "Generate memory", trừ bài dạy Memory (lỗi 6)',
              'Ví dụ trong bài không dùng tên, địa chỉ, số điện thoại doanh nghiệp thật'] + nhac:
        print('  • ' + s)
    print('\n✔ Đạt, được quay' if not loi else f'\n✘ {len(loi)} mục chưa đạt, sửa rồi kiểm lại')
    sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
