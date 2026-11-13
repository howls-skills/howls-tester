"""Sinh báo cáo kết quả kiểm thử (Markdown) từ file checklist / test case .xlsx đã chạy test.

Chỉ đọc file .xlsx, không ghi. Cột A (Testcase_ID) và Q (Kết quả hiện tại) là công thức, file sinh
bằng script không có giá trị cache → Testcase_ID tính lại bằng testcase_id.py (cùng thư mục), kết quả tính lại từ
các cột "Lần 1/2/3" giống công thức cột Q: mỗi môi trường lấy lần test cuối, ưu tiên Fail > N/A > Untested > Pass.
Giá trị ngoài Pass / Fail / Untested / N/A (VD "Failed", "Blocked") → coi là Untested và liệt kê ở dòng cảnh báo.

Cách dùng:
    python build_report.py <checklist.xlsx> [--out report.md] [--screenshots <thư mục bằng chứng>] [--config .howls-tester.json]

Mặc định: bằng chứng (ảnh, .txt/.json request + response API) tìm đệ quy trong <thư mục checklist>/Screenshots/, báo cáo ghi cạnh checklist với tên theo
"report_name" của config (mặc định Report_{feature}_{date}.md); file đã có → thêm _v2, _v3…
"""
import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testcase_id import testcase_ids  # noqa: E402

STATUSES = ["Pass", "Fail", "Untested", "N/A", "Chưa test"]
PRIORITIES = ["High", "Medium", "Low"]
KNOWN = {"pass", "fail", "untested", "n/a"}
MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".webm", ".txt", ".json"}  # ảnh / video (web), request + response (API)


def norm(v):
    return re.sub(r"\s+", " ", str(v or "")).strip().lower()


def last_run(values):
    """Lần test cuối có giá trị trong một môi trường (Lần 3 > Lần 2 > Lần 1)."""
    for v in reversed(values):
        if str(v or "").strip():
            return str(v).strip()
    return ""


def combine(envs):
    """Gộp kết quả các môi trường như công thức cột Q; '' = chưa test; giá trị lạ = Untested."""
    for s in ("Fail", "N/A"):
        if any(e.lower() == s.lower() for e in envs):
            return s
    if any(e and e.lower() != "pass" for e in envs):   # Untested hoặc giá trị lạ
        return "Untested"
    return "Pass" if any(envs) else ""


def header_map(rows):
    """Tìm dòng tiêu đề (ô 'Testcase_ID'), trả (dòng, {tiêu đề: [cột 0-based]}, [nhóm cột Lần 1/2/3])."""
    for i, r in enumerate(rows[:20]):
        if r and norm(r[0]) == "testcase_id":
            cols = {}
            for c, v in enumerate(r):
                if norm(v):
                    cols.setdefault(norm(v), []).append(c)
            sub = rows[i + 1] if i + 1 < len(rows) else ()
            runs = [c for c, v in enumerate(sub) if re.fullmatch(r"lần \d+", norm(v))]
            groups = [runs[k:k + 3] for k in range(0, len(runs), 3)]
            return i, cols, groups
    return None


def col(cols, name, after=None):
    """Cột có tiêu đề `name`; `after`: lấy lần xuất hiện đầu tiên nằm sau cột đó."""
    found = cols.get(norm(name), [])
    if after is not None:
        found = [c for c in found if c > after]
    return found[0] if found else None


def read_sheet(path, ws, name):
    rows = [tuple(r) for r in ws.iter_rows(values_only=True)]
    hdr = header_map(rows)
    if not hdr:
        return None
    _, cols, groups = hdr
    if not groups:
        return None
    get = lambda r, c: (r[c] if c is not None and c < len(r) else None)  # noqa: E731
    c_name, c_pri, c_sev = col(cols, "Tên Test case"), col(cols, "Độ ưu tiên"), col(cols, "Mức độ nghiêm trọng lỗi")
    c_note, c_bug = col(cols, "Ghi chú"), col(cols, "Tên lỗi")
    c_desc = col(cols, "Mô tả lỗi")
    c_steps = col(cols, "Các bước thực hiện", after=c_bug) if c_bug is not None else None
    c_tester, c_date = col(cols, "Người test"), col(cols, "Ngày test")
    cases = []
    for row_no, tc_id, case_name in testcase_ids(path, name):
        r = rows[row_no - 1]
        envs = [last_run([get(r, c) for c in g]) for g in groups]
        date = get(r, c_date)
        if isinstance(date, (datetime.date, datetime.datetime)):
            date = date.strftime("%d/%m/%Y")
        cases.append(dict(
            id=tc_id, name=str(case_name or ""), result=combine(envs),
            unknown=[e for e in envs if e and e.lower() not in KNOWN],
            priority=str(get(r, c_pri) or "").strip(), severity=str(get(r, c_sev) or "").strip(),
            note=str(get(r, c_note) or "").strip(), bug=str(get(r, c_bug) or "").strip(),
            desc=str(get(r, c_desc) or "").strip(), steps=str(get(r, c_steps) or "").strip(),
            tester=str(get(r, c_tester) or "").strip(), date=str(date or "").strip()))
    title = rows[1][2] if len(rows) > 1 and len(rows[1]) > 2 and rows[1][2] else name
    return dict(sheet=name, title=str(title), cases=cases)


def note_qa_count(wb):
    """Số câu hỏi – trả lời trong bảng của sheet Note (dòng sau tiêu đề STT | Chức năng | … | Trả lời)."""
    ws = next((wb[n] for n in wb.sheetnames if norm(n) == "note"), None)
    if ws is None:
        return 0
    count, inside = 0, False
    for r in ws.iter_rows(max_col=8, values_only=True):
        r = tuple(r) + (None,) * (8 - len(r))
        if norm(r[0]) == "stt" and norm(r[5]) == "trả lời":
            inside = True
        elif inside and any(str(v or "").strip() for v in r):
            count += 1
        else:
            inside = False
    return count


def index_media(root):
    idx = {}
    if root and os.path.isdir(root):
        for p in sorted(Path(root).rglob("*")):
            if p.is_file() and p.suffix.lower() in MEDIA:
                idx.setdefault(p.stem, []).append(p)
    return idx


def media_for(idx, tc_id):
    pat = re.compile(re.escape(tc_id) + r"[a-z]?")
    return sorted(p for stem, ps in idx.items() if pat.fullmatch(stem) for p in ps)


def cell(v):
    s = str(v or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return s.replace("|", "\\|").replace("\r", "").replace("\n", "<br>")


def pct(a, b):
    return f"{a / b * 100:.1f}%" if b else "—"


def free_path(p):
    if not p.exists():
        return p
    n = 2
    while (q := p.with_name(f"{p.stem}_v{n}{p.suffix}")).exists():
        n += 1
    return q


def build(path, out=None, screenshots=None, config=None):
    path = Path(path).resolve()
    cfg = {}
    if config and Path(config).is_file():
        cfg = json.loads(Path(config).read_text(encoding="utf-8"))
    feature = re.sub(r"^.*?(Checklist|TestCase)_", "", path.stem, flags=re.I) or path.stem
    today = datetime.date.today()
    if out:
        out = Path(out).resolve()
    else:
        name = cfg.get("report_name") or "Report_{feature}_{date}.md"
        out = free_path(path.parent / name.format(feature=feature, date=today.strftime("%Y%m%d")))
    shots = Path(screenshots).resolve() if screenshots else path.parent / "Screenshots"

    wb = openpyxl.load_workbook(path, read_only=True)
    sheets = [s for s in (read_sheet(path, wb[n], n) for n in wb.sheetnames) if s and s["cases"]]
    project = cfg.get("project") or (wb["Tổng quan"]["D6"].value if "Tổng quan" in wb.sheetnames else "") or ""
    qa = note_qa_count(wb)
    wb.close()
    if not sheets:
        raise SystemExit(f"{path}: không thấy sheet checklist nào (cần dòng tiêu đề Testcase_ID + các cột Lần 1/2/3).")

    media = index_media(shots)
    allc = [c for s in sheets for c in s["cases"]]
    key = lambda c: c["result"] or "Chưa test"  # noqa: E731
    testers = sorted({c["tester"] for c in allc if c["tester"]}) or ([cfg["tester"]] if cfg.get("tester") else [])
    dates = sorted({c["date"] for c in allc if c["date"]})

    L = [f"# Báo cáo kết quả kiểm thử: {feature}", "",
         f"- **Dự án:** {project or '—'}",
         f"- **Chức năng:** {', '.join(s['title'] for s in sheets)}",
         f"- **File:** `{path.name}`",
         f"- **Tester:** {', '.join(testers) or '—'}",
         f"- **Ngày test:** {', '.join(dates) or '—'}",
         f"- **Ngày lập báo cáo:** {today.strftime('%d/%m/%Y')}", "",
         "## 1. Tổng hợp theo sheet", "",
         "| Sheet | Chức năng | " + " | ".join(STATUSES) + " | Tổng | % đã test | % pass |",
         "|---|---|" + "---:|" * (len(STATUSES) + 3)]

    def stats_row(label, title, cases):
        n = {s: sum(key(c) == s for c in cases) for s in STATUSES}
        done = n["Pass"] + n["Fail"] + n["N/A"]
        return (f"| {cell(label)} | {cell(title)} | " + " | ".join(str(n[s]) for s in STATUSES)
                + f" | {len(cases)} | {pct(done, len(cases))} | {pct(n['Pass'], done)} |")

    for s in sheets:
        L.append(stats_row(s["sheet"], s["title"], s["cases"]))
    L.append(stats_row("**Tổng**", "", allc))
    L += ["", "% đã test = (Pass + Fail + N/A) / Tổng; % pass = Pass / (Pass + Fail + N/A).", "",
          "## 2. Theo độ ưu tiên", "",
          "| Độ ưu tiên | " + " | ".join(STATUSES) + " | Tổng |", "|---|" + "---:|" * (len(STATUSES) + 1)]
    for p in PRIORITIES + ["(trống)"]:
        cs = [c for c in allc if (c["priority"] or "(trống)") == p]
        if cs or p != "(trống)":
            L.append(f"| {p} | " + " | ".join(str(sum(key(c) == s for c in cs)) for s in STATUSES) + f" | {len(cs)} |")

    fails = [(s, c) for s in sheets for c in s["cases"] if c["result"] == "Fail"]
    confirm = [(s, c) for s, c in fails if norm(c["note"]).startswith("cần xác nhận")]
    bugs = [x for x in fails if x not in confirm]

    def bug_table(items):
        rows = ["| STT | Testcase_ID | Tên lỗi | Mô tả lỗi | Các bước thực hiện | Mức độ | Bằng chứng |",
                "|---:|---|---|---|---|---|---|"]
        missing = 0
        for i, (_, c) in enumerate(items, 1):
            files = media_for(media, c["id"])
            if files:
                img = "<br>".join(f"[{p.name}](<{os.path.relpath(p, out.parent).replace(os.sep, '/')}>)" for p in files)
            else:
                img, missing = "**THIẾU BẰNG CHỨNG**", missing + 1
            rows.append(f"| {i} | {c['id']} | {cell(c['bug'] or c['name'])} | {cell(c['desc'] or c['note'])} | "
                        f"{cell(c['steps'])} | {cell(c['severity'])} | {img} |")
        return rows, missing

    L += ["", f"## 3. Danh sách lỗi ({len(bugs)})", ""]
    if bugs:
        rows, missing = bug_table(bugs)
        L += rows
        if missing:
            L += ["", f"{missing} lỗi chưa có bằng chứng (ảnh / request + response) trong `{shots}`."]
    else:
        L.append("Không có case Fail.")
    L += ["", f"## 4. Cần xác nhận ({len(confirm)})", ""]
    L += bug_table(confirm)[0] if confirm else ["Không có."]

    pending = [(s, c) for s in sheets for c in s["cases"] if c["result"] in ("", "Untested")]
    L += ["", f"## 5. Case chưa test ({len(pending)})", ""]
    if pending:
        L += ["| Sheet | Testcase_ID | Tên case | Kết quả |", "|---|---|---|---|"]
        L += [f"| {cell(s['sheet'])} | {c['id']} | {cell(c['name'])} | {c['result'] or 'Chưa test'} |" for s, c in pending]
    else:
        L.append("Không có.")
    odd = [f"{c['id']} ({', '.join(c['unknown'])})" for c in allc if c["unknown"]]
    if odd:
        L += ["", "**Cảnh báo:** giá trị kết quả không hợp lệ, đã tính là Untested: " + cell(", ".join(odd))]
    L += ["", "## 6. Câu hỏi phân tích tài liệu", "",
          f"Sheet Note có {qa} câu hỏi – trả lời đã ghi.", ""]

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
    return out, dict(total=len(allc), bugs=len(bugs), confirm=len(confirm), pending=len(pending), qa=qa, odd=odd)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx")
    ap.add_argument("--out")
    ap.add_argument("--screenshots", help="thư mục bằng chứng (ảnh, .txt/.json)")
    ap.add_argument("--config", default=".howls-tester.json")
    a = ap.parse_args()
    out, st = build(a.xlsx, a.out, a.screenshots, a.config)
    print(f"Đã tạo {out}: {st['total']} case, {st['bugs']} lỗi, {st['confirm']} cần xác nhận, "
          f"{st['pending']} chưa test, {st['qa']} câu hỏi – trả lời trong Note")
    if st["odd"]:
        print("Cảnh báo: giá trị kết quả không hợp lệ, đã tính là Untested: " + ", ".join(st["odd"]), file=sys.stderr)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()
