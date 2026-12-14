#!/usr/bin/env python3
"""Ghi kết quả một case vào checklist / test case .xlsx ngay sau khi chạy (tester-run § 4).

Sửa XML trong gói .xlsx (giữ ảnh, định dạng, công thức), sao lưu <file>.bak, dừng khi file đang mở trong Excel (~$).
Cột tìm theo tiêu đề (dòng 'Testcase_ID' + dòng 'Lần 1/2/3' bên dưới), dòng tìm theo Testcase_ID tính từ công thức cột A.

  ghi_ket_qua.py <xlsx> <sheet> <Testcase_ID> --lan N --ket-qua Pass|Fail|N/A
        [--moi-truong K] [--ghi-chu …] [--ten-loi …] [--mo-ta …] [--buoc …] [--muc-do …] [--nguoi-test …] [--ngay dd/mm/yyyy]
  ghi_ket_qua.py --self-check

Luật cưỡng chế: Pass không ghi chú; Fail và N/A bắt buộc --ghi-chu (N/A = lý do người dùng xác nhận);
--ten-loi / --mo-ta / --buoc / --muc-do chỉ đi với Fail. --moi-truong: nhóm cột Lần thứ K (1 = Chrome, mặc định).
--nguoi-test mặc định khoá `tester` của .howls-tester.json; --ngay mặc định hôm nay.
Mã thoát: 0 đã ghi · 1 không tìm thấy sheet / case / cột, file đang mở · 2 sai tham số.
"""
import argparse
import datetime
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import _howls_lib  # noqa: F401  (thêm howls-lib vào sys.path)
import openpyxl
from testcase_id import col, header_map, sample_checklist, testcase_ids
from xlsx_xml import check_closed, col_letter, full_calc_on_load, read_rows, save_parts, set_cells, shared_strings, sheet_part

FIELDS = [("ghi_chu", "Ghi chú", None), ("ten_loi", "Tên lỗi", None), ("mo_ta", "Mô tả lỗi", None),
          ("buoc", "Các bước thực hiện", "Tên lỗi"), ("muc_do", "Mức độ nghiêm trọng lỗi", None),
          ("nguoi_test", "Người test", None), ("ngay", "Ngày test", None)]
FAIL_ONLY = ("ten_loi", "mo_ta", "buoc", "muc_do")


class Loi(Exception):
    pass


def validate(a):
    """Lỗi tham số (exit 2) theo luật ghi kết quả."""
    if a.ket_qua == "Pass" and a.ghi_chu:
        return "Pass không ghi chú (tester-run § 4): bỏ --ghi-chu"
    if a.ket_qua in ("Fail", "N/A") and not (a.ghi_chu or "").strip():
        return f"{a.ket_qua} bắt buộc --ghi-chu ({'thực tế vs mong đợi + tên file bằng chứng' if a.ket_qua == 'Fail' else 'lý do người dùng đã xác nhận'})"
    extra = [f"--{k.replace('_', '-')}" for k in FAIL_ONLY if getattr(a, k) and a.ket_qua != "Fail"]
    if extra:
        return f"{', '.join(extra)} chỉ dùng khi --ket-qua Fail"
    if not 1 <= a.lan <= 3:
        return "--lan chỉ 1..3"
    return None


def plan(path, sheet, tc_id, a):
    """{ô: giá trị} cần ghi."""
    wb = openpyxl.load_workbook(path, read_only=True)
    if sheet not in wb.sheetnames:
        raise Loi(f"không có sheet '{sheet}' (có: {', '.join(wb.sheetnames)})")
    rows = [tuple(r) for r in wb[sheet].iter_rows(values_only=True)]
    wb.close()
    hdr = header_map(rows)
    if not hdr or not hdr[2]:
        raise Loi(f"sheet '{sheet}' không có dòng tiêu đề Testcase_ID + các cột Lần 1/2/3")
    _, cols, groups = hdr
    row = next((r for r, i, _ in testcase_ids(path, sheet) if i == tc_id), None)
    if row is None:
        raise Loi(f"không có case {tc_id} trong sheet '{sheet}' (tra: testcase_id.py)")
    if not 1 <= a.moi_truong <= len(groups) or a.lan > len(groups[a.moi_truong - 1]):
        raise Loi(f"không có cột Lần {a.lan} của môi trường {a.moi_truong} (có {len(groups)} môi trường)")
    out = {f"{col_letter(groups[a.moi_truong - 1][a.lan - 1] + 1)}{row}": a.ket_qua}
    for key, title, after in FIELDS:
        val = getattr(a, key)
        if not val:
            continue
        c = col(cols, title, after=col(cols, after) if after else None)
        if c is None:
            raise Loi(f"không thấy cột '{title}' ở dòng tiêu đề")
        out[f"{col_letter(c + 1)}{row}"] = val
    return out, row


def write(path, sheet, values):
    check_closed(path)
    with zipfile.ZipFile(path) as z:
        part = sheet_part(z, sheet)
        xml = z.read(part).decode("utf-8")
        wbx = z.read("xl/workbook.xml").decode("utf-8")
    changed = {part: set_cells(xml, values).encode("utf-8")}
    new_wbx = full_calc_on_load(wbx)
    if new_wbx != wbx:
        changed["xl/workbook.xml"] = new_wbx.encode("utf-8")
    save_parts(path, changed)


def run(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx")
    ap.add_argument("sheet")
    ap.add_argument("testcase_id")
    ap.add_argument("--lan", type=int, required=True)
    ap.add_argument("--ket-qua", required=True, choices=["Pass", "Fail", "N/A"])
    ap.add_argument("--moi-truong", type=int, default=1)
    for key, _, _ in FIELDS:
        ap.add_argument("--" + key.replace("_", "-"))
    a = ap.parse_args(argv)
    err = validate(a)
    if err:
        print(err, file=sys.stderr)
        return 2
    if not a.nguoi_test:
        from tester_config import load
        a.nguoi_test = load()[0].get("tester")
    a.ngay = a.ngay or datetime.date.today().strftime("%d/%m/%Y")
    try:
        values, row = plan(a.xlsx, a.sheet, a.testcase_id, a)
        write(a.xlsx, a.sheet, values)
    except Loi as e:
        print(f"{a.xlsx}: {e}", file=sys.stderr)
        return 1
    except SystemExit as e:                      # file đang mở / gói hỏng: giữ nguyên file gốc
        print(e, file=sys.stderr)
        return 1
    print(f"Đã ghi {a.testcase_id} (dòng {row}) = {a.ket_qua} lần {a.lan}: " + ", ".join(f"{k}" for k in values))
    return 0


def self_check():
    tmp = Path(tempfile.mkdtemp(prefix="ghi_ket_qua-"))
    ck = str(sample_checklist(tmp / "ABC_Checklist_X.xlsx"))
    with zipfile.ZipFile(ck, "a") as z:                      # "ảnh" giả: phần ngoài sheet phải giữ nguyên
        z.writestr("xl/media/image1.png", b"PNG")
    base = [ck, "Xem DS"]
    assert run(base + ["XDS-1", "--lan", "1", "--ket-qua", "Pass", "--nguoi-test", "T", "--ngay", "01/12/2026"]) == 0
    assert run(base + ["XDS-2", "--lan", "2", "--ket-qua", "Fail", "--ghi-chu", "Lỗi: a — Mong đợi (SRS): b. XDS-2.png",
                       "--ten-loi", "Sai", "--mo-ta", "a vs b", "--buoc", "1. Nhập\n2. Lưu", "--muc-do", "Medium",
                       "--nguoi-test", "T"]) == 0
    with zipfile.ZipFile(ck) as z:
        rows = read_rows(z.read(sheet_part(z, "Xem DS")).decode("utf-8"), shared_strings(z))
        assert z.read("xl/media/image1.png") == b"PNG" and 'fullCalcOnLoad="1"' in z.read("xl/workbook.xml").decode()
    assert rows[12]["J"] == "Pass" and rows[12]["S"] == "T" and rows[12]["T"] == "01/12/2026" and "U" not in rows[12], rows[12]
    r = rows[14]
    assert (r["K"], r["U"], r["V"], r["W"], r["X"], r["H"]) == ("Fail", "Lỗi: a — Mong đợi (SRS): b. XDS-2.png", "Sai",
                                                                 "a vs b", "1. Nhập\n2. Lưu", "Medium"), r
    assert "D" not in r                                       # "Các bước thực hiện" của nhóm lỗi, không phải cột D
    assert Path(ck + ".bak").exists()
    assert run(base + ["XDS-3", "--lan", "1", "--ket-qua", "Pass", "--ghi-chu", "x"]) == 2
    assert run(base + ["XDS-3", "--lan", "1", "--ket-qua", "N/A"]) == 2
    assert run(base + ["XDS-3", "--lan", "1", "--ket-qua", "N/A", "--ghi-chu", "x", "--ten-loi", "y"]) == 2
    assert run(base + ["XDS-9", "--lan", "1", "--ket-qua", "Pass", "--nguoi-test", "T"]) == 1
    assert run(base + ["XDS-3", "--lan", "1", "--moi-truong", "3", "--ket-qua", "Pass", "--nguoi-test", "T"]) == 1
    lock = tmp / "~$ABC_Checklist_X.xlsx"
    lock.write_bytes(b"")
    assert run(base + ["XDS-3", "--lan", "1", "--ket-qua", "Pass", "--nguoi-test", "T"]) == 1
    shutil.rmtree(tmp)
    print("SELF-CHECK OK: ghi_ket_qua (ghi theo tiêu đề, giữ phần khác, .bak, luật Pass/Fail/N/A, chặn file đang mở)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--self-check"]:
        self_check()
        sys.exit(0)
    sys.exit(run(sys.argv[1:]))
