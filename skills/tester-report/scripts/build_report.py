"""Sinh báo cáo kết quả kiểm thử (HTML, khung chung assets/doc-shell.html của howls-lib) từ file checklist / test case .xlsx đã chạy test.

Chỉ đọc file .xlsx, không ghi. Cột A (Testcase_ID) và Q (Kết quả hiện tại) là công thức, file sinh
bằng script không có giá trị cache → Testcase_ID tính lại bằng testcase_id.py (howls-lib), kết quả tính lại từ
các cột "Lần 1/2/3" giống công thức cột Q: mỗi môi trường lấy lần test cuối, ưu tiên Fail > N/A > Untested > Pass.
Giá trị ngoài Pass / Fail / Untested / N/A (VD "Failed", "Blocked") → coi là Untested và liệt kê ở dòng cảnh báo.

Cách dùng:
    python build_report.py <checklist.xlsx> [--out report.html] [--screenshots <thư mục bằng chứng>] [--config .howls-tester.json]
                           [--batches .howl/tester/batches]
    python build_report.py --self-check

--batches: đọc mọi bug-NN.md có `checklist:` trùng tên file checklist (+ fix-NN.md cùng số) → mục 7 "Trạng thái bug
theo batch" và mục 8 "Kết luận nghiệm thu" (Đạt / Đạt có điều kiện / Không đạt — luật ở SKILL.md § 3b).
Mã thoát: 0 đã tạo báo cáo · 1 file không phải checklist · 2 sai tham số.

Mặc định: bằng chứng (ảnh, .txt/.json request + response API) tìm đệ quy trong <thư mục checklist>/Screenshots/, báo cáo ghi cạnh checklist với tên theo
"report_name" của config (mặc định Report_{feature}_{date}.html); file đã có → thêm _v2, _v3…
Ảnh bằng chứng (png/jpg/gif/webp) nhúng thành <figure>, file khác (mp4, .txt/.json…) là link; kết luận ghi cả vào <meta name="howl:verdict">.
"""
import argparse
import datetime
import html
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

import _howls_lib  # thêm howls-lib vào sys.path; LIB = thư mục scripts/ của nó
import openpyxl
from batch_table import NUM, batch_checklists, collect
from testcase_id import index_media, media_for, norm, read_sheet, sample_checklist

STATUSES = ["Pass", "Fail", "Untested", "N/A", "Chưa test"]
PRIORITIES = ["High", "Medium", "Low"]
SEVS = ["block", "major", "minor"]
BATCH_STATUSES = ["open", "fixed", "verified", "reopened", "wontdo"]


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


IMG = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
BADGE = {"Đạt": "ok", "Đạt có điều kiện": "warn", "Không đạt": "fail"}


def cell(v):
    return html.escape(str(v or "")).replace("\r", "").replace("\n", "<br>")


def tr(cells, tag="td"):
    return "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in cells) + "</tr>"


def table(head, rows):
    """head: chữ tiêu đề (tự escape); rows: các ô đã là HTML."""
    return ["<table>", tr(map(cell, head), "th"), *map(tr, rows), "</table>"]


def ul(items):
    return ["<ul>", *(f"<li>{i}</li>" for i in items), "</ul>"]


def pct(a, b):
    return f"{a / b * 100:.1f}%" if b else "—"


def free_path(p):
    if not p.exists():
        return p
    n = 2
    while (q := p.with_name(f"{p.stem}_v{n}{p.suffix}")).exists():
        n += 1
    return q


def wrap(body, title, meta):
    """Bọc body bằng khung chung assets/doc-shell.html của howls-lib (giống html-doc.mjs new, không gọi node)."""
    shell = Path(_howls_lib.LIB).parent / "assets/doc-shell.html"
    if not shell.is_file():
        sys.stderr.write(f"Thiếu {shell}: cập nhật skill howls-lib (cần khung HTML dùng chung).\n")
        sys.exit(2)
    vals = {"LANG": "vi", "TITLE": html.escape(title), "BODY": body}
    text = shell.read_text(encoding="utf-8").replace(
        "{{META}}\n", "".join(f'<meta name="howl:{k}" content="{html.escape(v)}">\n' for k, v in meta.items()))
    return re.sub(r"\{\{(LANG|TITLE|BODY)\}\}", lambda m: vals[m[1]], text)


def batch_section(batches, xlsx, allc):
    """Mục 7 + 8 từ bug batch của checklist này. Trả (dòng HTML, kết luận)."""
    bdir = Path(batches).resolve()
    mine = {f"bug-{int(NUM.search(f.name).group(1)):02d}" for f in sorted(bdir.glob("bug-*.md"))
            if xlsx.name in batch_checklists(f.read_text(encoding="utf-8"))}
    ids = {c["id"] for c in allc}                  # batch ghi nhiều checklist: chỉ lấy dòng của checklist này
    rows = [r for r in collect(bdir.parents[2]) if r["Batch"] in mine and r["Testcase_ID"] in ids]
    L = ["<h2>7. Trạng thái bug theo batch</h2>"]
    if rows:
        L += table(["Batch", *SEVS, *BATCH_STATUSES],
                   [[b or "<strong>Tổng</strong>"] + [str(sum(r["Severity"] == s for r in rs)) for s in SEVS]
                    + [str(sum(r["Status"] == s for r in rs)) for s in BATCH_STATUSES]
                    for b in sorted(mine) + [None] for rs in [[r for r in rows if b in (None, r["Batch"])]]])
    else:
        L.append(f"<p>Không có bug batch nào ghi <code>checklist:</code> là <code>{cell(xlsx.name)}</code> trong <code>{cell(bdir)}</code>.</p>")
    pending = [r for r in rows if r["Status"] not in ("verified", "wontdo")]
    wont = [r for r in rows if r["Status"] == "wontdo"]
    L.append(f"<h3>Bug chưa verified ({len(pending)})</h3>")
    L += table(["Batch", "Testcase_ID", "Mức độ", "Status", "Bằng chứng", "Source"],
               [[cell(r[k]) for k in ("Batch", "Testcase_ID", "Severity", "Status", "Evidence", "Source")] for r in pending]
               ) if pending else ["<p>Không có.</p>"]
    L.append(f"<h3>wontdo — không tính vào kết luận ({len(wont)})</h3>")
    L += table(["Batch", "Testcase_ID", "Mức độ", "Lý do (Root cause)"],
               [[cell(r["Batch"]), cell(r["Testcase_ID"]), cell(r["Severity"]), cell(r["Root cause"]) or "—"] for r in wont]
               ) if wont else ["<p>Không có.</p>"]
    block = [r["Testcase_ID"] for r in pending if r["Severity"] == "block"]
    high = [c["id"] for c in allc if c["priority"].lower() == "high" and c["result"] in ("", "Untested")]
    other = [r["Testcase_ID"] for r in pending if r["Severity"] != "block"]
    unbatched = [c["id"] for c in allc if c["result"] == "Fail" and not norm(c["note"]).startswith("cần xác nhận")
                 and c["id"] not in {r["Testcase_ID"] for r in rows}]
    verdict = "Không đạt" if block or high else "Đạt có điều kiện" if other else "Đạt"
    L += ["<h2>8. Kết luận nghiệm thu</h2>", f'<p><span class="badge {BADGE[verdict]}">{verdict}</span></p>']
    reasons = ([f"Bug <code>block</code> chưa verified: {cell(', '.join(block))}"] if block else []) \
        + ([f"Case High chưa test: {cell(', '.join(high))}"] if high else []) \
        + ([f"Bug <code>major</code> / <code>minor</code> chưa verified (người dùng chấp nhận hoặc trả về sửa): {cell(', '.join(other))}"] if other else []) \
        + ([f"Cảnh báo: case Fail chưa vào bug batch nào (chạy gom_bug.py của tester-run): {cell(', '.join(unbatched))}"] if unbatched else [])
    L += (ul(reasons) if reasons else []) + ["<p>Căn cứ cho Gate 2 của pm-orchestrate; người dùng quyết định.</p>"]
    return L, verdict


def build(path, out=None, screenshots=None, config=None, batches=None):
    path = Path(path).resolve()
    cfg = {}
    if config and Path(config).is_file():
        cfg = json.loads(Path(config).read_text(encoding="utf-8"))
    feature = re.sub(r"^.*?(Checklist|TestCase)_", "", path.stem, flags=re.I) or path.stem
    today = datetime.date.today()
    if out:
        out = Path(out).resolve()
    else:
        name = cfg.get("report_name") or "Report_{feature}_{date}.html"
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
    count = lambda cases: {s: sum(key(c) == s for c in cases) for s in STATUSES}  # noqa: E731
    tot = count(allc)
    done = tot["Pass"] + tot["Fail"] + tot["N/A"]

    fails = [(s, c) for s in sheets for c in s["cases"] if c["result"] == "Fail"]
    confirm = [(s, c) for s, c in fails if norm(c["note"]).startswith("cần xác nhận")]
    bugs = [x for x in fails if x not in confirm]
    pending = [(s, c) for s in sheets for c in s["cases"] if c["result"] in ("", "Untested")]
    more, verdict = batch_section(batches, path, allc) if batches else ([], None)

    L = [f"<h1>Báo cáo kết quả kiểm thử: {cell(feature)}</h1>",
         f"<p>Báo cáo tổng hợp kết quả kiểm thử chức năng <strong>{cell(feature)}</strong>: {len(allc)} case, "
         f"đã test {pct(done, len(allc))}, đạt {pct(tot['Pass'], done)} số case đã test. Có {len(bugs)} lỗi cần sửa, "
         f"{len(confirm)} case cần xác nhận với BA và {len(pending)} case chưa test.</p>"]
    if verdict:
        L.append(f'<div class="{"note" if verdict == "Đạt" else "warn"}"><strong>Kết luận nghiệm thu:</strong> '
                 f'<span class="badge {BADGE[verdict]}">{verdict}</span> (lý do ở mục 8).</div>')
    L += ul([f"<strong>Dự án:</strong> {cell(project) or '—'}",
             f"<strong>Chức năng:</strong> {cell(', '.join(s['title'] for s in sheets))}",
             f"<strong>File:</strong> <code>{cell(path.name)}</code>",
             f"<strong>Tester:</strong> {cell(', '.join(testers)) or '—'}",
             f"<strong>Ngày test:</strong> {cell(', '.join(dates)) or '—'}",
             f"<strong>Ngày lập báo cáo:</strong> {today.strftime('%d/%m/%Y')}"])

    def stats_row(label, title, cases):
        n = count(cases)
        d = n["Pass"] + n["Fail"] + n["N/A"]
        return [label, cell(title), *(str(n[s]) for s in STATUSES), str(len(cases)), pct(d, len(cases)), pct(n["Pass"], d)]

    pie = [("Pass", tot["Pass"]), ("Fail", tot["Fail"]), ("N/A", tot["N/A"]), ("Chưa test", tot["Untested"] + tot["Chưa test"])]
    L += ["<h2>1. Tổng hợp theo sheet</h2>",
          "<figure><pre class=\"mermaid\">", "pie title Kết quả theo case",
          *(f'    "{k}" : {v}' for k, v in pie if v),
          "</pre><figcaption>Tỉ lệ case Pass / Fail / N/A / chưa test (gồm Untested) trên toàn checklist; "
          "phần Fail là lỗi cần sửa, phần chưa test là việc còn phải chạy.</figcaption></figure>"]
    L += table(["Sheet", "Chức năng", *STATUSES, "Tổng", "% đã test", "% pass"],
               [stats_row(cell(s["sheet"]), s["title"], s["cases"]) for s in sheets] + [stats_row("<strong>Tổng</strong>", "", allc)])
    L += ["<p>% đã test = (Pass + Fail + N/A) / Tổng; % pass = Pass / (Pass + Fail + N/A).</p>",
          "<h2>2. Theo độ ưu tiên</h2>"]
    prio = []
    for p in PRIORITIES + ["(trống)"]:
        cs = [c for c in allc if (c["priority"] or "(trống)") == p]
        if cs or p != "(trống)":
            prio.append([p, *(str(sum(key(c) == s for c in cs)) for s in STATUSES), str(len(cs))])
    L += table(["Độ ưu tiên", *STATUSES, "Tổng"], prio)

    def bug_table(items):
        rows, figs, missing = [], [], 0
        for i, (_, c) in enumerate(items, 1):
            name = c["bug"] or c["name"]
            links = []
            for p in media_for(media, c["id"]):
                src = html.escape(quote(os.path.relpath(p, out.parent).replace(os.sep, "/")))
                links.append(f'<a href="{src}">{cell(p.name)}</a>')
                if p.suffix.lower() in IMG:
                    figs.append(f'<figure><img src="{src}" alt="{cell(c["id"] + ": " + name)}">'
                                f'<figcaption>{cell(c["id"])}: {cell(name)} ({cell(p.name)})</figcaption></figure>')
            if not links:
                missing += 1
            rows.append([str(i), cell(c["id"]), cell(name), cell(c["desc"] or c["note"]), cell(c["steps"]), cell(c["severity"]),
                         "<br>".join(links) or '<span class="badge fail">THIẾU BẰNG CHỨNG</span>'])
        return table(["STT", "Testcase_ID", "Tên lỗi", "Mô tả lỗi", "Các bước thực hiện", "Mức độ", "Bằng chứng"], rows) + figs, missing

    L.append(f"<h2>3. Danh sách lỗi ({len(bugs)})</h2>")
    if bugs:
        rows, missing = bug_table(bugs)
        L += rows
        if missing:
            L.append(f"<p>{missing} lỗi chưa có bằng chứng (ảnh / request + response) trong <code>{cell(shots)}</code>.</p>")
    else:
        L.append("<p>Không có case Fail.</p>")
    L.append(f"<h2>4. Cần xác nhận ({len(confirm)})</h2>")
    L += bug_table(confirm)[0] if confirm else ["<p>Không có.</p>"]

    L.append(f"<h2>5. Case chưa test ({len(pending)})</h2>")
    L += table(["Sheet", "Testcase_ID", "Tên case", "Kết quả"],
               [[cell(s["sheet"]), cell(c["id"]), cell(c["name"]), cell(c["result"] or "Chưa test")] for s, c in pending]
               ) if pending else ["<p>Không có.</p>"]
    odd = [f"{c['id']} ({', '.join(c['unknown'])})" for c in allc if c["unknown"]]
    if odd:
        L.append('<div class="warn"><strong>Cảnh báo:</strong> giá trị kết quả không hợp lệ, đã tính là Untested: '
                 + cell(", ".join(odd)) + "</div>")
    L += ["<h2>6. Câu hỏi phân tích tài liệu</h2>", f"<p>Sheet Note có {qa} câu hỏi – trả lời đã ghi.</p>", *more]

    meta = {"checklist": path.name, **({"verdict": verdict} if verdict else {})}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(wrap("\n".join(L), f"Báo cáo kết quả kiểm thử: {feature}", meta), encoding="utf-8")
    return out, dict(total=len(allc), bugs=len(bugs), confirm=len(confirm), pending=len(pending), qa=qa, odd=odd, verdict=verdict)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx")
    ap.add_argument("--out")
    ap.add_argument("--screenshots", help="thư mục bằng chứng (ảnh, .txt/.json)")
    ap.add_argument("--config", default=".howls-tester.json")
    ap.add_argument("--batches", help="thư mục .howl/tester/batches → mục trạng thái bug + kết luận nghiệm thu")
    a = ap.parse_args(argv)
    if a.batches and Path(a.batches).resolve().parts[-3:] != (".howl", "tester", "batches"):
        print(f"--batches phải là <gốc dự án>/.howl/tester/batches (fix batch đọc ở .howl/dev/fixes cùng gốc): {a.batches}", file=sys.stderr)
        return 2
    out, st = build(a.xlsx, a.out, a.screenshots, a.config, a.batches)
    print(f"Đã tạo {out}: {st['total']} case, {st['bugs']} lỗi, {st['confirm']} cần xác nhận, "
          f"{st['pending']} chưa test, {st['qa']} câu hỏi – trả lời trong Note"
          + (f" — KẾT LUẬN: {st['verdict']}" if st["verdict"] else ""))
    if st["odd"]:
        print("Cảnh báo: giá trị kết quả không hợp lệ, đã tính là Untested: " + ", ".join(st["odd"]), file=sys.stderr)
    return 0


def self_check():
    root = Path(tempfile.mkdtemp(prefix="build_report-"))
    ck = sample_checklist(root / "Nhom" / "ABC_Checklist_XemDS.xlsx", ("A", "B", "C"))
    wb = openpyxl.load_workbook(ck)
    ws = wb["Xem DS"]
    ws["J12"], ws["J13"], ws["J14"] = "Pass", "Fail", "Fail"
    wb.save(ck)
    bdir = root / ".howl/tester/batches"
    bdir.mkdir(parents=True)
    (root / ".howl/dev/fixes").mkdir(parents=True)
    head = "| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status | Source |\n|---|---|---|---|---|---|---|---|---|\n"
    (bdir / "bug-01.md").write_text(f"---\nchecklist: x/{ck.name}\n---\n{head}| XDS-2 | major | a | s | e | a | p.png | open | - |\n"
                                    "| XDS-3 | block | b | s | e | a | q.png | wontdo | - |\n", encoding="utf-8")
    (bdir / "bug-02.md").write_text(f"---\nchecklist: khac.xlsx\n---\n{head}| XDS-9 | block | z | s | e | a | - | open | - |\n", encoding="utf-8")
    (root / ".howl/dev/fixes/fix-01.md").write_text("| Testcase_ID | Root cause | Status |\n|---|---|---|\n| XDS-3 | đúng SRS | wontdo |\n", encoding="utf-8")
    cfg = root / "none.json"

    def verdict():
        assert main([str(ck), "--config", str(cfg), "--out", str(root / "r.html"), "--batches", str(bdir)]) == 0
        md = (root / "r.html").read_text(encoding="utf-8")
        return md, re.search(r'<meta name="howl:verdict" content="([^"]*)">', md)[1]

    md, v = verdict()
    assert v == "Đạt có điều kiện" and tr(["bug-01", *"11010001"]) in md and "XDS-9" not in md, md
    assert tr(["bug-01", "XDS-3", "block", "đúng SRS"]) in md and '<span class="badge warn">Đạt có điều kiện</span>' in md, md
    (bdir / "bug-01.md").write_text((bdir / "bug-01.md").read_text(encoding="utf-8").replace("| open |", "| verified |"), encoding="utf-8")
    assert verdict()[1] == "Đạt"
    (bdir / "bug-01.md").write_text((bdir / "bug-01.md").read_text(encoding="utf-8").replace("| wontdo |", "| reopened |"), encoding="utf-8")
    assert verdict()[1] == "Không đạt"
    (bdir / "bug-01.md").write_text((bdir / "bug-01.md").read_text(encoding="utf-8").replace("| reopened |", "| verified |"), encoding="utf-8")
    ws["J12"] = None                                     # case High chưa test → Không đạt
    wb.save(ck)
    md, v = verdict()
    assert v == "Không đạt" and "Case High chưa test: XDS-1" in md, md
    assert main([str(ck), "--batches", str(root)]) == 2
    shutil.rmtree(root)
    print("SELF-CHECK OK: build_report HTML --batches (bảng batch, wontdo kèm lý do, Đạt / Đạt có điều kiện / Không đạt)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--self-check"]:
        self_check()
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
