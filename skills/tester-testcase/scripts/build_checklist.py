"""Sinh file checklist / test case .xlsx theo template của tester từ một file JSON spec.

Cách dùng:
    python build_checklist.py spec.json

Cấu trúc spec.json (xem references/build-xlsx.md; project/author lấy từ .howls-tester.json):
{
  "mode": "checklist",            # hoặc "testcase" (bắt buộc steps; dùng pre/testdata thay cho data)
  "output": "<testlog_dir>/<business-group>/<file_prefix>Checklist_<TenChucNang>.xlsx",
  "overwrite": false,             # tuỳ chọn: file đích đã có thì dừng, true = ghi đè (chỉ khi người dùng đồng ý)
  "project": "<tên dự án>",
  "version": "Ver 1",
  "srs": "SRS_<ten>.pdf",
  "author": "<tên tester>",
  "date": "29/09/2026",
  "sheets": [
    {
      "name": "Xem DS",               # tên sheet (<= 31 ký tự)
      "title": "Xem danh sách ...",   # Tên chức năng (C2)
      "code": "XDS",                  # mã viết tắt (F2) -> ID XDS-1, XDS-2...
      "precondition": "Người dùng đăng nhập ...",
      "rows": [
        {"h1": "LUỒNG CHÍNH CHỨC NĂNG: Tìm kiếm"},
        {"h2": "Các trường text: Từ khóa"},
        {"case": "Tên test case", "data": "", "steps": "", "expected": "- ...", "priority": "High"}
      ]
    }
  ],
  "qa": [                             # tuỳ chọn: câu hỏi phân tích tài liệu đã được trả lời -> sheet Note (xem ghi_note.py)
    {"chuc_nang": "...", "cau_hoi": "...", "he_thong": "", "de_xuat": "...", "tra_loi": "...", "ngay": "dd/mm/yyyy", "case": "XDS-25"}
  ]
}
"""
import copy
import json
import math
import os
import sys

import openpyxl
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

MAXC = 24  # A..X
FIRST_ROW = 12
LAST_FORMULA_ROW = 718
# Template CỐ ĐỊNH của tester (Tổng quan, Báo cáo kiểm thử, sheet chức năng mẫu, Note, Giao diện):
# toàn bộ ô, công thức, định dạng, ô gộp, độ rộng cột được nhúng sẵn (JSON nén zlib + base64).
# Sheet "TEMPLATE": dòng 1-11 là phần đầu sheet chức năng; dòng 12/13/14 là mẫu định dạng H1 / H2 / dòng case.
TEMPLATE_B64 = (
    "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"
    "jtxFZgyvbP81fHhVlgTGq4pYQ/QRA8QQsWjhlIaj2tkf7C3UNb3PC4M5y0L5iP9lI9FHvHHujP+c9lSyK8Ksqog1RB8xQAwRixZO"
    "gTjKroiD6g8e9tPaxFPWDx/GFvMaxQaDaFgcPtx8rBxsHvKOiA+LrD71eXcxTIsCp0yINUQfMUAMEYsWTpk4ymZviR3d3vbgcDf1"
    "w0z8kGO77A4jb0b7e6Kn5W5u8R5QVPsXI+ZZ5kkTczf1DqdeiDVEHzFADC3yTBGnXhzTJs/nYY29D1PXrNi1pC8WLqRFlDsxn0nK"
    "TDQ8Pj7yIlc+GH+hRFHj/cBzGp8+X3KnvuMEziJPQcljUPIclDwIxQmchRM4xBJiGbGCWEWsIfqIAWKYwfs5dbe3/7C3rXr8eahX"
    "4tOisu5VReBNxyuLScq645XEv5bulUXfsK57JXGO65X4uLNe8EoFrp/5cLA96otH7WXVs42rlplTK6pn6FfzTk6tql4+L375LK3A"
    "jn6cU/s9LlUX1+iqp+evOvmcashfpvxlyV95+cuWvxz5qyB/ufKXrqU/01z0NBs9zUdPM9LTnPQ0Kz3NS08z09PcjDQ3I+NTmpuR"
    "5makuRlpbkaam5HmZqS5GWluZpqbmeZmZkKY5mamuZlpbmaam5nmZqa5mWluVpqbleZmpblZmRJLc7OS3D5mRb4+frbH2+iefFjN"
    "2vCLJRUZ6+Mnbb6n0lbqweT4H5tK158cf8PasXFSV1EHagA1gVpAbaDODK0GKjDqQA2gJlALqA3UmaHqQK1GHagB1ARqAbWBOjP0"
    "H6jqqAM1gJpALaA2UOcVlSKo6qgDNYCaQC2gNlBnnlLk2s8y4qGf/Q1PS8Ui5CBPM02pEUH5iHJTPMjkcgmUjpj5RDuiqjHUwY4G"
    "UBOoBdQG6syTnFDfnKzShPrmxDqI6umqExOlJqadaE24Y85JcUkdqAHUBGoBtYE68wQr1M1CVrFC3Swkbs7Sr8SOFtDRBK2TKpU6"
    "UAOoCdQCagN15ihfMg0HN3JxH/cVhSx1oAZQE6gF1Abq/ATEMXXEBmITsYXYRuxMkd2owdV4U3EdlS5CYZOIFWONoXgu9ItDLuSA"
    "QTO6wYWJcOo6GUrJWEoGUzKakuF0rrwnGxLcwkasIFYRa4hLKXjqiA3EJmILsY3YWUAbJLYtdS2VA4mHHdktBNQEdTYPDlAGVN0c"
    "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"
)


def _color(v):
    from openpyxl.styles.colors import Color
    if v is None:
        return None
    return Color(rgb=v) if isinstance(v, str) else Color(theme=v[0], tint=v[1])


def build_template():
    import base64
    import zlib
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    data = json.loads(zlib.decompress(base64.b64decode("".join(TEMPLATE_B64))).decode("utf-8"))
    styles = []
    for name, sz, b, i, fcol, fill, bd, bcol, h, v, wrap, fmt in data["styles"]:
        side = lambda st: Side(style=st, color=_color(bcol)) if st else Side()
        styles.append(dict(
            font=Font(name=name, sz=sz, b=b, i=i, color=_color(fcol)),
            fill=PatternFill("solid", fgColor=_color(fill)) if fill else PatternFill(),
            border=Border(left=side(bd[0]), right=side(bd[1]), top=side(bd[2]), bottom=side(bd[3])),
            alignment=Alignment(horizontal=h, vertical=v, wrap_text=wrap),
            number_format=fmt))
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sname in ("Tổng quan", "Báo cáo kiểm thử", "TEMPLATE"):
        sd = data["sheets"][sname]
        ws = wb.create_sheet(sname)
        for col, wdt in sd["widths"].items():
            ws.column_dimensions[col].width = wdt
        for row, hgt in sd["heights"].items():
            ws.row_dimensions[int(row)].height = hgt
        for coord, value, si in sd["cells"]:
            cell = ws[coord]
            cell.value = value
            st = styles[si]
            cell.font, cell.fill, cell.border = st["font"], st["fill"], st["border"]
            cell.alignment, cell.number_format = st["alignment"], st["number_format"]
        for rng in sd["merged"]:
            ws.merge_cells(rng)
    wb.create_sheet("Note")
    wb.create_sheet("Giao diện")
    return wb

Q_FORMULA = (
    '=IF(OR(IF(L{r}="",IF(K{r}="",IF(J{r}="","",J{r}),K{r}),L{r})="Fail",IF(O{r}="",IF(N{r}="",IF(M{r}="","",M{r}),N{r}),O{r})="Fail")=TRUE,"Fail",\n'
    'IF(OR(IF(L{r}="",IF(K{r}="",IF(J{r}="","",J{r}),K{r}),L{r})="N/A",IF(O{r}="",IF(N{r}="",IF(M{r}="","",M{r}),N{r}),O{r})="N/A")=TRUE,"N/A",\n'
    'IF(OR(IF(L{r}="",IF(K{r}="",IF(J{r}="","",J{r}),K{r}),L{r})="Untested",IF(O{r}="",IF(N{r}="",IF(M{r}="","",M{r}),N{r}),O{r})="Untested")=TRUE,"Untested",\n'
    'IF(AND(IF(L{r}="",IF(K{r}="",IF(J{r}="","",J{r}),K{r}),L{r})="",IF(O{r}="",IF(N{r}="",IF(M{r}="","",M{r}),N{r}),O{r})="")=TRUE,"","Pass"))))'
)



def setv(ws, coord, value):
    cell = ws[coord]
    if not isinstance(cell, MergedCell):
        cell.value = value


def est_lines(text, width):
    if not text:
        return 1
    chars = max(int(width * 1.1), 10)
    return sum(max(1, math.ceil(len(line) / chars)) for line in str(text).split("\n"))


def fill_sheet(ws, spec, styles, author, date, mode):
    ws["C2"] = spec["title"]
    ws["F2"] = spec["code"]
    ws["C3"] = author
    ws["C4"] = date
    ws["C11"] = spec.get("precondition", "")

    # xóa 3 dòng mẫu
    for r in range(FIRST_ROW, FIRST_ROW + 3):
        for c in range(1, MAXC + 1):
            setv(ws, ws.cell(r, c).coordinate, None)

    widths = {k: (v.width or 10) for k, v in ws.column_dimensions.items()}
    r = FIRST_ROW
    for row in spec["rows"]:
        kind = "h1" if "h1" in row else "h2" if "h2" in row else "case"
        for c in range(1, MAXC + 1):
            ws.cell(r, c)._style = copy.copy(styles[kind][c - 1])
        ws[f"A{r}"] = f'=IF(F{r}="","",($F$2&"-"&ROW()-{FIRST_ROW - 1}-COUNTBLANK($F${FIRST_ROW}:F{r})))'
        if kind == "case":
            ws[f"B{r}"] = row.get("case", "")
            if mode == "testcase":
                if not row.get("steps"):
                    raise SystemExit(f"[{spec['name']}] case thiếu 'steps' (bắt buộc ở chế độ testcase): {row.get('case')}")
                ws[f"C{r}"] = row.get("pre") or None
                ws[f"D{r}"] = row["steps"]
                ws[f"E{r}"] = row.get("testdata") or None
            else:
                if row.get("steps"):
                    print(f"CẢNH BÁO [{spec['name']}] checklist không ghi bước, đã bỏ cột D: {row.get('case')}")
                ws[f"C{r}"] = row.get("data") or None
            ws[f"F{r}"] = row["expected"]
            ws[f"F{r}"].fill = PatternFill()  # dòng mẫu của template tô vàng cột F: bỏ, kết quả mong đợi không tô màu
            ws[f"I{r}"] = row.get("priority", "High")
            ws[f"Q{r}"] = Q_FORMULA.format(r=r)
            lines = max(est_lines(row.get(col_key), widths.get(col, 20))
                        for col, col_key in (("B", "case"), ("C", "pre" if mode == "testcase" else "data"),
                                             ("D", "steps" if mode == "testcase" else None),
                                             ("E", "testdata" if mode == "testcase" else None), ("F", "expected"))
                        if col_key)
            ws.row_dimensions[r].height = max(15.75, 15 * lines)
        else:
            ws[f"B{r}"] = row.get(kind)
            ws.row_dimensions[r].height = 15.75
        r += 1
    last = max(r - 1, FIRST_ROW)

    # bảng thống kê: đúng công thức của template gốc (N = LAST_FORMULA_ROW)
    N = LAST_FORMULA_ROW
    for status_row in (3, 4, 6):
        for col in "HIJ":
            ws[f"{col}{status_row}"] = f"=COUNTIFS($I$12:$I${N},${col}$2,$Q$12:$Q${N},$G{status_row})"
    for col in "HIJ":
        ws[f"{col}5"] = f"={col}7-{col}3-{col}4-{col}6"
        ws[f"{col}7"] = f'=COUNTIFS(F12:F{N}, "<>" & "",I12:I{N},{col}2)'
    for r_ in range(3, 8):
        ws[f"K{r_}"] = f"=SUM(H{r_}:J{r_})" if r_ < 7 else "=SUM(K3:K6)"
        ws[f"L{r_}"] = f"=K{r_}/C7" if r_ < 7 else "=SUM(L3:L6)"
    ws["C7"] = "=K7"
    for col in "VWX":
        ws[f"{col}4"] = f"=COUNTIF(I10:I{N},{col}3)"

    ws.data_validations.dataValidation = []
    dv_res = DataValidation(type="list", formula1='"Pass,Fail,Untested,N/A"', allow_blank=True)
    dv_res.add(f"J{FIRST_ROW}:O{LAST_FORMULA_ROW}")
    dv_pri = DataValidation(type="list", formula1='"High,Medium,Low"', allow_blank=True)
    dv_pri.add(f"I{FIRST_ROW}:I{LAST_FORMULA_ROW}")
    ws.add_data_validation(dv_res)
    ws.add_data_validation(dv_pri)
    return last


def main(spec_path):
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    if os.path.exists(spec["output"]) and not spec.get("overwrite"):
        raise SystemExit(f"{spec['output']} đã tồn tại: đặt tên _v<n+1> hoặc thêm \"overwrite\": true vào spec nếu người dùng đồng ý ghi đè.")
    os.makedirs(os.path.dirname(os.path.abspath(spec["output"])), exist_ok=True)
    wb = build_template()
    tpl = wb["TEMPLATE"]
    styles = {k: [copy.copy(tpl.cell(r, c)._style) for c in range(1, MAXC + 1)]
              for k, r in (("h1", 12), ("h2", 13), ("case", 14))}

    mode = spec.get("mode", "checklist")
    if mode not in ("checklist", "testcase"):
        raise SystemExit("mode phải là 'checklist' hoặc 'testcase'")
    author = spec.get("author", "")
    date = spec.get("date", "")
    names = []
    for i, sh in enumerate(spec["sheets"]):
        ws = wb.copy_worksheet(tpl)
        ws.title = sh["name"][:31]
        if mode == "testcase":
            ws.column_dimensions["D"].width = 45
            ws.column_dimensions["E"].width = 22
        fill_sheet(ws, sh, styles, author, date, mode)
        names.append(ws.title)
    del wb["TEMPLATE"]
    # thứ tự: Tổng quan, Báo cáo kiểm thử, các sheet chức năng, Note, Giao diện
    order = ["Tổng quan", "Báo cáo kiểm thử", *names, "Note", "Giao diện"]
    wb._sheets = [wb[n] for n in order]

    # Tổng quan
    t = wb["Tổng quan"]
    t["D6"], t["F6"], t["D7"], t["F7"], t["D9"] = spec.get("project", ""), author, spec.get("version", "Ver 1"), author, spec.get("srs", "")
    t["F9"] = date
    t["B14"] = "=F9"
    t["C14"], t["D14"], t["E14"], t["F14"], t["G14"], t["H14"] = "V1.0", "Tất cả", "T", "Tạo mới test case", spec.get("srs", ""), author
    for i, n in enumerate(names):
        r = 31 + i
        t[f"B{r}"], t[f"C{r}"] = i + 1, n
        t[f"D{r}"] = f"=HYPERLINK(\"#'{n}'!A1\",\"{n}\")"

    # Báo cáo kiểm thử
    b = wb["Báo cáo kiểm thử"]
    q = lambda n: "'" + n + "'"
    for i, n in enumerate(names[:15]):
        r = 14 + i
        b[f"B{r}"] = i + 1
        b[f"C{r}"] = f"={q(n)}!C2"
        for col, src in zip("DEFG", ("K3", "K4", "K5", "K6")):
            b[f"{col}{r}"] = f"={q(n)}!{src}"
        b[f"H{r}"] = f"=SUM(D{r}:G{r})"
    for j, (label, srow) in enumerate((("Pass", 3), ("Fail", 4), ("Untested", 5), ("N/A", 6))):
        r = 14 + j
        b[f"K{r}"] = label
        for col, src in (("L", "H"), ("M", "I"), ("N", "J")):
            b[f"{col}{r}"] = "=" + "+".join(f"{q(n)}!{src}{srow}" for n in names)
        b[f"O{r}"] = f"=SUM(L{r}:N{r})"
    b["H6"] = b["H7"] = author
    b["K18"] = "Tổng"
    for col in "LMNO":
        b[f"{col}18"] = f"=SUM({col}14:{col}17)"

    wb.active = 0
    wb.save(spec["output"])
    total = sum(1 for sh in spec["sheets"] for r in sh["rows"] if "case" in r)
    print(f"[{mode}] Đã tạo {spec['output']}: {len(names)} sheet, {total} test case")

    # sheet Note: bảng câu hỏi phân tích tài liệu – trả lời (ghi_note.py đặt cùng thư mục)
    if spec.get("qa"):
        from ghi_note import ghi_note
        n_new, _ = ghi_note(spec["output"], spec["qa"])
        print(f"Đã ghi {n_new} câu hỏi – trả lời vào sheet Note")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main(sys.argv[1])
