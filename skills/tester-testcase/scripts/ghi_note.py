"""Ghi bảng "Câu hỏi phân tích tài liệu – Trả lời" vào sheet Note của file checklist / test case .xlsx.

Sửa trực tiếp XML trong file .xlsx (không lưu lại bằng openpyxl) nên giữ nguyên ảnh, định dạng,
công thức và các ghi chú tester đã viết trong sheet Note. Bảng được đặt bên dưới ghi chú cũ.
Bản trước khi ghi được sao lưu thành <file>.bak.

Cách dùng:
    python ghi_note.py qa.json            # ghi mới / cập nhật
    python ghi_note.py --doc file.xlsx    # đọc các câu hỏi – trả lời đã ghi (in JSON)

qa.json là một object (hoặc danh sách object, mỗi object một file):
{
  "file": "<testlog_dir>/<business-group>/<file_prefix>Checklist_<TenChucNang>.xlsx",
  "qa": [
    {"chuc_nang": "Khu dân cư văn hóa > Phê duyệt khu dân cư văn hóa > Xem danh sách",
     "cau_hoi": "Danh sách sắp xếp theo tiêu chí nào? SRS không ghi.",
     "he_thong": "Đang xếp theo Tên A→Z",
     "de_xuat": "Mới nhất lên đầu (theo Ngày gửi giảm dần)",
     "tra_loi": "Sắp xếp theo Ngày gửi giảm dần",
     "ngay": "02/10/2026",              # bỏ trống = ngày hôm nay
     "case": "XDS-25, XDS-26"}          # Testcase_ID thêm / sửa theo câu trả lời
  ]
}
Câu hỏi đã có trong Note (trùng Chức năng + Câu hỏi) thì cập nhật đúng dòng đó, không thêm dòng mới;
trùng ngay trong qa.json thì ghi một lần (lấy bản sau cùng). File đang mở trong Excel (có file khoá ~$<tên>.xlsx) → dừng.
"""
import datetime
import json
import math
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
TITLE = "CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI"
# (khoá trong JSON, tiêu đề cột, độ rộng cột)
COLS = [("stt", "STT", 6), ("chuc_nang", "Chức năng", 30), ("cau_hoi", "Câu hỏi", 45),
        ("he_thong", "Hệ thống hiện tại", 30), ("de_xuat", "Đề xuất", 30), ("tra_loi", "Trả lời", 45),
        ("ngay", "Ngày trả lời", 14), ("case", "Case liên quan", 18)]
LETTERS = "ABCDEFGH"
ROW_RE = re.compile(r"<row\b[^>]*?/>|<row\b[^>]*>.*?</row>", re.S)


def _norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def _col_num(letters):
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n


def _attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % re.escape(name), tag)
    return m.group(1) if m else None


def _note_part(z):
    """Đường dẫn file XML của sheet Note trong gói .xlsx."""
    wbx = z.read("xl/workbook.xml").decode("utf-8")
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8")
    for tag in re.findall(r"<sheet\b[^>]*>", wbx):
        if _norm(_attr(tag, "name")) == "note":
            rid = _attr(tag, "r:id")
            for rel in re.findall(r"<Relationship\b[^>]*>", rels):
                if _attr(rel, "Id") == rid:
                    target = _attr(rel, "Target")
                    return target.lstrip("/") if target.startswith("/") else "xl/" + target
    raise SystemExit("File không có sheet 'Note' (template cố định luôn có sheet này). Hỏi lại người dùng.")


def _shared_strings(z):
    if "xl/sharedStrings.xml" not in z.namelist():
        return []
    root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    return ["".join(t.text or "" for t in si.iter(NS + "t")) for si in root.iter(NS + "si")]


def _read_rows(sheet_xml, shared):
    """{số dòng: {chữ cột: giá trị}} của các ô có nội dung."""
    rows = {}
    for row in ET.fromstring(sheet_xml.encode("utf-8")).iter(NS + "row"):
        cells = {}
        for c in row.iter(NS + "c"):
            ref, typ, v = c.get("r", ""), c.get("t"), c.find(NS + "v")
            if typ == "inlineStr":
                val = "".join(t.text or "" for t in c.iter(NS + "t"))
            elif v is None or v.text is None:
                val = ""
            elif typ == "s":
                val = shared[int(v.text)]
            else:
                val = v.text
            if val != "":
                cells[re.sub(r"\d", "", ref)] = val
        if cells:
            rows[int(row.get("r"))] = cells
    return rows


def _blocks(rows):
    """Các bảng câu hỏi – trả lời đã có: [(dòng tiêu đề cột, [dòng dữ liệu...])]."""
    out = []
    for r in sorted(rows):
        c = rows[r]
        if _norm(c.get("A")) == "stt" and _norm(c.get("B")) == _norm(COLS[1][1]) and _norm(c.get("F")) == _norm(COLS[5][1]):
            data, k = [], r + 1
            while k in rows and any(rows[k].get(col) for col in LETTERS):
                data.append(k)
                k += 1
            out.append((r, data))
    return out


def _entry(cells, row=None):
    e = {key: cells.get(LETTERS[i], "") for i, (key, _, _) in enumerate(COLS)}
    if row is not None:
        e["row"] = row
    return e


def _drawing_last_row(z, part):
    """Dòng cuối cùng bị ảnh che trong sheet (0 nếu sheet không có ảnh)."""
    rel_path = os.path.dirname(part) + "/_rels/" + os.path.basename(part) + ".rels"
    if rel_path not in z.namelist():
        return 0
    last = 0
    for rel in re.findall(r"<Relationship\b[^>]*>", z.read(rel_path).decode("utf-8")):
        if not (_attr(rel, "Type") or "").endswith("/drawing"):
            continue
        target = _attr(rel, "Target")
        path = target.lstrip("/") if target.startswith("/") else os.path.normpath(
            os.path.join(os.path.dirname(part), target)).replace("\\", "/")
        if path not in z.namelist():
            continue
        dx = z.read(path).decode("utf-8")
        for anchor in re.findall(r"<xdr:(?:twoCellAnchor|oneCellAnchor)\b.*?</xdr:(?:twoCellAnchor|oneCellAnchor)>", dx, re.S):
            rws = [int(n) for n in re.findall(r"<xdr:row>(\d+)</xdr:row>", anchor)]
            cy = re.search(r'<xdr:ext\b[^>]*\bcy="(\d+)"', anchor)
            extra = math.ceil(int(cy.group(1)) / 190500) if cy and len(rws) == 1 else 0   # 190500 EMU = 1 dòng 15pt
            if rws:
                last = max(last, max(rws) + 1 + extra)
    return last


def _append_children(sx, block, child_re, children):
    """Thêm phần tử con vào <block> của styles.xml, trả về (xml mới, chỉ số của phần tử đầu tiên vừa thêm)."""
    m = re.search(r"(<%s\b[^>]*>)(.*?)(</%s>)" % (block, block), sx, re.S)
    if not m:
        raise SystemExit(f"styles.xml không có <{block}>, không thêm được định dạng.")
    first = len(re.findall(child_re, m.group(2)))
    open_tag = m.group(1)
    if _attr(open_tag, "count") is not None:
        open_tag = re.sub(r'\bcount="\d+"', 'count="%d"' % (first + len(children)), open_tag)
    return sx[:m.start()] + open_tag + m.group(2) + "".join(children) + m.group(3) + sx[m.end():], first


def _add_styles(sx):
    """Thêm 4 định dạng (tiêu đề bảng, tiêu đề cột, ô chữ, ô canh giữa) vào styles.xml."""
    sx, f = _append_children(sx, "fonts", r"<font[\s>/]", [
        '<font><b/><sz val="12"/><name val="Times New Roman"/></font>',
        '<font><b/><sz val="11"/><name val="Times New Roman"/></font>',
        '<font><sz val="10"/><name val="Tahoma"/></font>'])
    sx, fl = _append_children(sx, "fills", r"<fill[\s>/]", [
        '<fill><patternFill patternType="solid"><fgColor rgb="FFCCCCCC"/><bgColor indexed="64"/></patternFill></fill>'])
    sx, b = _append_children(sx, "borders", r"<border[\s>/]", [
        '<border><left style="thin"><color auto="1"/></left><right style="thin"><color auto="1"/></right>'
        '<top style="thin"><color auto="1"/></top><bottom style="thin"><color auto="1"/></bottom><diagonal/></border>'])
    base = '<xf numFmtId="0" fontId="%d" fillId="%d" borderId="%d" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">%s</xf>'
    sx, x = _append_children(sx, "cellXfs", r"<xf[\s>/]", [
        '<xf numFmtId="0" fontId="%d" fillId="0" borderId="0" xfId="0" applyFont="1"/>' % f,
        base % (f + 1, fl, b, '<alignment horizontal="center" vertical="center" wrapText="1"/>'),
        base % (f + 2, 0, b, '<alignment vertical="top" wrapText="1"/>'),
        base % (f + 2, 0, b, '<alignment horizontal="center" vertical="top" wrapText="1"/>')])
    return sx, {"title": x, "head": x + 1, "text": x + 2, "center": x + 3}


def _esc(s):
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(s).replace("\r\n", "\n").replace("\r", "\n"))
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _cell(ref, value, style):
    if value in ("", None):
        return f'<c r="{ref}" s="{style}"/>'
    if isinstance(value, int):
        return f'<c r="{ref}" s="{style}"><v>{value}</v></c>'
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{_esc(value)}</t></is></c>'


def _height(values):
    lines = 1
    for (_, _, width), val in zip(COLS, values):
        per_line = max(int(width * 1.15), 6)
        lines = max(lines, sum(max(1, math.ceil(len(part) / per_line)) for part in str(val or "").split("\n")))
    return min(409, max(20, 13.5 * lines + 6))


def _data_row(r, entry, st):
    values = [entry.get(key, "") for key, _, _ in COLS]
    cells = "".join(_cell(f"{LETTERS[i]}{r}", v, st["center"] if i in (0, 6) else st["text"]) for i, v in enumerate(values))
    return f'<row r="{r}" ht="{_height(values):g}" customHeight="1">{cells}</row>'


def _set_cols(xml):
    """Đặt độ rộng cột A..H cho bảng; giữ nguyên các cột ngoài vùng này."""
    want = {i + 1: w for i, (_, _, w) in enumerate(COLS)}
    m = re.search(r"<cols>(.*?)</cols>", xml, re.S)
    items = []
    for tag in (re.findall(r"<col\b[^>]*/>", m.group(1)) if m else []):
        mn, mx = int(_attr(tag, "min")), int(_attr(tag, "max"))
        style = _attr(tag, "style")
        for i in range(mn, min(mx, len(COLS)) + 1):          # phần nằm trong A..H: tách từng cột, đặt lại độ rộng
            if i in want:
                items.append((i, '<col min="%d" max="%d" width="%g" customWidth="1"%s/>'
                              % (i, i, want.pop(i), f' style="{style}"' if style else "")))
        if mx > len(COLS):                                   # phần ngoài A..H: giữ nguyên
            keep_min = max(mn, len(COLS) + 1)
            items.append((keep_min, re.sub(r'\bmin="\d+"', 'min="%d"' % keep_min, tag)))
    items += [(i, '<col min="%d" max="%d" width="%g" customWidth="1"/>' % (i, i, w)) for i, w in want.items()]
    cols = "<cols>" + "".join(t for _, t in sorted(items, key=lambda it: it[0])) + "</cols>"
    if m:
        return xml[:m.start()] + cols + xml[m.end():]
    pos = xml.index("<sheetData")
    return xml[:pos] + cols + xml[pos:]


def _set_dimension(xml, last_row):
    m = re.search(r'<dimension ref="([^"]*)"/>', xml)
    if not m:
        return xml
    end = m.group(1).split(":")[-1]
    col = re.sub(r"\d", "", end) or "A"
    row = int(re.sub(r"\D", "", end) or 1)
    col = col if _col_num(col) > len(COLS) else LETTERS[-1]
    return xml[:m.start()] + f'<dimension ref="A1:{col}{max(row, last_row)}"/>' + xml[m.end():]


def doc_note(path):
    """Đọc các câu hỏi – trả lời đã ghi trong sheet Note."""
    with zipfile.ZipFile(path) as z:
        rows = _read_rows(z.read(_note_part(z)).decode("utf-8"), _shared_strings(z))
    return [_entry(rows[r], r) for _, data in _blocks(rows) for r in data]


def ghi_note(path, qa):
    """Ghi / cập nhật danh sách câu hỏi – trả lời vào sheet Note. Trả về (số dòng thêm, số dòng cập nhật)."""
    key = lambda q: (_norm(q.get("chuc_nang")), _norm(q.get("cau_hoi")))  # noqa: E731
    # trùng Chức năng + Câu hỏi trong cùng qa.json: ghi một lần, lấy bản sau cùng
    qa = list({key(q): q for q in qa if _norm(q.get("cau_hoi"))}.values())
    if not qa:
        return 0, 0
    opened = os.path.exists(os.path.join(os.path.dirname(path), "~$" + os.path.basename(path)))  # file khoá của Excel
    try:
        with open(path, "r+b"):
            pass
    except PermissionError:
        opened = True
    if opened:
        raise SystemExit(f"Không ghi được {path}: file đang mở trong Excel. Đóng file rồi chạy lại.")

    today = datetime.date.today().strftime("%d/%m/%Y")
    with zipfile.ZipFile(path) as z:
        part = _note_part(z)
        xml = z.read(part).decode("utf-8")
        sx = z.read("xl/styles.xml").decode("utf-8")
        rows = _read_rows(xml, _shared_strings(z))
        drawing_last = _drawing_last_row(z, part)

    m = re.search(r"<sheetData\s*/>|<sheetData\b[^>]*>(.*?)</sheetData>", xml, re.S)
    if not m:
        raise SystemExit("Sheet Note không có <sheetData>.")
    raw = {}
    for tag in ROW_RE.findall(m.group(1) or ""):
        raw[int(_attr(tag, "r"))] = tag

    def style_of(r, col):
        mm = re.search(r'<c\b[^>]*\br="%s%d"[^>]*>' % (col, r), raw.get(r, ""))
        return int(_attr(mm.group(0), "s")) if mm and _attr(mm.group(0), "s") else None

    blocks = _blocks(rows)
    st = {}
    for head, data in blocks:                       # dùng lại định dạng của bảng đã có
        if data:
            st = {"title": style_of(head - 1, "A"), "head": style_of(head, "A"),
                  "center": style_of(data[0], "A"), "text": style_of(data[0], "B")}
    new_sx = sx
    if any(st.get(k) is None for k in ("title", "head", "center", "text")):
        new_sx, added = _add_styles(sx)
        st = {k: st.get(k) if st.get(k) is not None else added[k] for k in added}

    existing = {(_norm(rows[r].get("B")), _norm(rows[r].get("C"))): r for _, data in blocks for r in data}
    stt = max([int(float(rows[r]["A"])) for _, data in blocks for r in data
               if re.fullmatch(r"\d+(\.0+)?", str(rows[r].get("A", "")))] or [0])
    last_content = max(rows) if rows else 0
    n_new = n_upd = 0
    pending = []
    for q in qa:
        if key(q) in existing:                      # câu hỏi đã ghi: cập nhật đúng dòng đó
            r = existing[key(q)]
            entry = _entry(rows[r])
            for k, _, _ in COLS[1:]:
                if str(q.get(k) or "").strip():
                    entry[k] = str(q[k]).strip()
            if str(q.get("tra_loi") or "").strip() and not str(q.get("ngay") or "").strip():
                entry["ngay"] = today
            entry["stt"] = int(float(entry["stt"])) if re.fullmatch(r"\d+(\.0+)?", str(entry["stt"])) else entry["stt"]
            raw[r] = _data_row(r, entry, st)
            rows[r] = {LETTERS[i]: str(entry[k]) for i, (k, _, _) in enumerate(COLS) if entry[k] != ""}
            n_upd += 1
        else:
            stt += 1
            entry = {k: str(q.get(k) or "").strip() for k, _, _ in COLS}
            entry["stt"] = stt
            if entry["tra_loi"] and not entry["ngay"]:
                entry["ngay"] = today
            pending.append(entry)
            n_new += 1

    if pending:
        tail = blocks[-1][1][-1] if blocks and blocks[-1][1] else None
        if tail is not None and tail == last_content and tail >= drawing_last:
            r = tail + 1                            # nối tiếp bảng đang có
        else:                                       # bảng mới bên dưới ghi chú / ảnh đã có
            r = max(last_content, drawing_last) + 2 if (last_content or drawing_last) else 1
            title = TITLE + (" (tiếp)" if blocks else "")
            raw[r] = f'<row r="{r}" ht="21" customHeight="1">{_cell(f"A{r}", title, st["title"])}</row>'
            heads = "".join(_cell(f"{LETTERS[i]}{r + 1}", h, st["head"]) for i, (_, h, _) in enumerate(COLS))
            raw[r + 1] = f'<row r="{r + 1}" ht="30" customHeight="1">{heads}</row>'
            r += 2
        for entry in pending:
            raw[r] = _data_row(r, entry, st)
            r += 1

    new_xml = xml[:m.start()] + "<sheetData>" + "".join(raw[k] for k in sorted(raw)) + "</sheetData>" + xml[m.end():]
    if not blocks:                                  # chỉ đặt độ rộng cột khi tạo bảng lần đầu, sau đó giữ theo người dùng chỉnh
        new_xml = _set_cols(new_xml)
    new_xml = _set_dimension(new_xml, max(raw))
    ET.fromstring(new_xml.encode("utf-8"))          # XML phải hợp lệ trước khi ghi
    ET.fromstring(new_sx.encode("utf-8"))

    changed = {part: new_xml.encode("utf-8")}
    if new_sx != sx:
        changed["xl/styles.xml"] = new_sx.encode("utf-8")
    tmp = path + ".tmp_note"
    try:
        with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                zout.writestr(item, changed.get(item.filename, None) or zin.read(item.filename))
        with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp) as zchk:   # phần còn lại phải giữ nguyên từng byte
            if zchk.testzip() is not None or zchk.namelist() != zin.namelist():
                raise SystemExit("File tạm bị lỗi, đã giữ nguyên file gốc.")
            for item in zin.infolist():
                if item.filename not in changed and zchk.getinfo(item.filename).CRC != item.CRC:
                    raise SystemExit(f"Phần {item.filename} bị thay đổi ngoài ý muốn, đã giữ nguyên file gốc.")
        shutil.copy2(path, path + ".bak")           # sao lưu bản trước khi ghi
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return n_new, n_upd


def main(argv):
    if len(argv) == 3 and argv[1] == "--doc":
        print(json.dumps(doc_note(argv[2]), ensure_ascii=False, indent=2))
        return
    if len(argv) != 2:
        raise SystemExit(__doc__)
    with open(argv[1], encoding="utf-8") as f:
        jobs = json.load(f)
    for job in jobs if isinstance(jobs, list) else [jobs]:
        n_new, n_upd = ghi_note(job["file"], job["qa"])
        print(f"Đã ghi sheet Note của {job['file']}: thêm {n_new} câu hỏi – trả lời, cập nhật {n_upd}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main(sys.argv)
