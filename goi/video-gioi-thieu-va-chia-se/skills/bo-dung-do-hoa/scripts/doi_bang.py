"""Dời mốc của các cảnh từ giây T0 trở đi một khoảng DELTA (dùng khi chèn hoặc thay một đoạn giọng ở đầu).

  python -X utf8 doi_bang.py --vao bang.json --ra bang-moi.json --tu 8.08 --delta 0.22

Chỉ dời `tu`, `den` của cảnh và `giay` toàn bảng; thời gian bên trong lớp tính từ đầu cảnh nên giữ nguyên.
Không phải đáp án cuối: luôn chạy lech_moc.py sau đó, vì từng chữ vẫn có thể lệch so với lời mới.
Các cảnh trước T0 phải tự canh lại bằng tay theo giọng mới.
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vao", required=True)
    ap.add_argument("--ra", required=True)
    ap.add_argument("--tu", type=float, required=True, help="dời các cảnh có tu >= giá trị này (giây)")
    ap.add_argument("--delta", type=float, required=True, help="số giây dời (dương = muộn hơn)")
    a = ap.parse_args()
    b = json.load(open(a.vao, encoding="utf-8"))
    n = 0
    for c in b["canh"]:
        if c["tu"] >= a.tu - 1e-6:
            c["tu"] = round(c["tu"] + a.delta, 3)
            c["den"] = round(c["den"] + a.delta, 3)
            n += 1
    b["giay"] = round(b["giay"] + a.delta, 3)
    b["_ghi_chu"] = f"{b.get('_ghi_chu', '')} | Dời {n} cảnh từ {a.tu} s thêm {a.delta:+} s bằng doi_bang.py."
    json.dump(b, open(a.ra, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"đã dời {n}/{len(b['canh'])} cảnh; giay = {b['giay']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
