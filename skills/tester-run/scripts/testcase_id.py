"""Tra Testcase_ID (cột A) của checklist để đặt tên ảnh bug.

Cột A là công thức kiểu =IF(F13="","",($F$2&"-"&ROW()-11-COUNTBLANK($F$12:F13))) nên file
sinh bằng script không có giá trị cache — script này tự tính lại theo đúng công thức từng dòng.

Ví dụ:
  python testcase_id.py <checklist.xlsx> "Xem DS"              # liệt kê toàn bộ ID của sheet
  python testcase_id.py <checklist.xlsx> "Xem DS" "khoảng trắng" # lọc theo tên case / dòng
"""
import re
import sys

import openpyxl

FORMULA = re.compile(r'IF\(F(\d+)="","",\(\$F\$2&"-"&ROW\(\)-(\d+)-COUNTBLANK\(\$F\$(\d+):F(\d+)\)\)\)')


def is_blank(v):
    return v is None or (isinstance(v, str) and v == "")


def testcase_ids(path, sheet):
    ws = openpyxl.load_workbook(path, read_only=True)[sheet]
    rows = list(ws.iter_rows(max_col=6, values_only=True))
    prefix = rows[1][5] if len(rows) > 1 else ""
    col_f = [r[5] if len(r) > 5 else None for r in rows]
    out = []
    for i, r in enumerate(rows, start=1):
        a = r[0]
        if isinstance(a, str) and a.startswith("="):
            m = FORMULA.search(a)
            if not m or is_blank(col_f[int(m.group(1)) - 1]):
                continue
            offset, start, end = int(m.group(2)), int(m.group(3)), int(m.group(4))
            blanks = sum(is_blank(col_f[k - 1]) for k in range(start, end + 1))
            out.append((i, f"{prefix}-{i - offset - blanks}", r[1]))
        elif a not in (None, "", "Testcase_ID"):
            out.append((i, str(a), r[1]))  # ID nhập tay
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    path, sheet = sys.argv[1], sys.argv[2]
    key = sys.argv[3].lower() if len(sys.argv) > 3 else None
    for row, tc_id, name in testcase_ids(path, sheet):
        if key and key not in str(name).lower() and key != str(row):
            continue
        print(f"dòng {row}\t{tc_id}\t{name}")


if __name__ == "__main__":
    main()
