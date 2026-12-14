"""Sinh báo cáo kết quả kiểm thử (Markdown) từ file checklist / test case .xlsx đã chạy test.

Chỉ đọc file .xlsx, không ghi. Cột A (Testcase_ID) và Q (Kết quả hiện tại) là công thức, file sinh
bằng script không có giá trị cache → Testcase_ID tính lại bằng testcase_id.py (howls-lib), kết quả tính lại từ
các cột "Lần 1/2/3" giống công thức cột Q: mỗi môi trường lấy lần test cuối, ưu tiên Fail > N/A > Untested > Pass.
Giá trị ngoài Pass / Fail / Untested / N/A (VD "Failed", "Blocked") → coi là Untested và liệt kê ở dòng cảnh báo.

Cách dùng:
    python build_report.py <checklist.xlsx> [--out report.md] [--screenshots <thư mục bằng chứng>] [--config .howls-tester.json]
                           [--batches .howl/tester/batches]
    python build_report.py --self-check

--batches: đọc mọi bug-NN.md có `checklist:` trùng tên file checklist (+ fix-NN.md cùng số) → mục 7 "Trạng thái bug
theo batch" và mục 8 "Kết luận nghiệm thu" (Đạt / Đạt có điều kiện / Không đạt — luật ở SKILL.md § 3b).
Mã thoát: 0 đã tạo báo cáo · 1 file không phải checklist · 2 sai tham số.

Mặc định: bằng chứng (ảnh, .txt/.json request + response API) tìm đệ quy trong <thư mục checklist>/Screenshots/, báo cáo ghi cạnh checklist với tên theo
"report_name" của config (mặc định Report_{feature}_{date}.md); file đã có → thêm _v2, _v3…
"""
import argparse
import datetime
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

import _howls_lib  # noqa: F401  (thêm howls-lib vào sys.path)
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


def batch_section(batches, xlsx, allc):
    """Mục 7 + 8 từ bug batch của checklist này. Trả (dòng markdown, kết luận)."""
    bdir = Path(batches).resolve()
    mine = {f"bug-{int(NUM.search(f.name).group(1)):02d}" for f in sorted(bdir.glob("bug-*.md"))
            if xlsx.name in batch_checklists(f.read_text(encoding="utf-8"))}
    ids = {c["id"] for c in allc}                  # batch ghi nhiều checklist: chỉ lấy dòng của checklist này
    rows = [r for r in collect(bdir.parents[2]) if r["Batch"] in mine and r["Testcase_ID"] in ids]
    L = ["", "## 7. Trạng thái bug theo batch", ""]
    if rows:
        L += ["| Batch | " + " | ".join(SEVS + BATCH_STATUSES) + " |", "|---|" + "---:|" * (len(SEVS) + len(BATCH_STATUSES))]
        for b in sorted(mine) + ["**Tổng**"]:
            rs = [r for r in rows if r["Batch"] == b or b == "**Tổng**"]
            L.append(f"| {b} | " + " | ".join(str(sum(r["Severity"] == s for r in rs)) for s in SEVS)
                     + " | " + " | ".join(str(sum(r["Status"] == s for r in rs)) for s in BATCH_STATUSES) + " |")
    else:
        L.append(f"Không có bug batch nào ghi `checklist:` là `{xlsx.name}` trong `{bdir}`.")
    pending = [r for r in rows if r["Status"] not in ("verified", "wontdo")]
    wont = [r for r in rows if r["Status"] == "wontdo"]
    L += ["", f"### Bug chưa verified ({len(pending)})", ""]
    L += (["| Batch | Testcase_ID | Mức độ | Status | Bằng chứng | Source |", "|---|---|---|---|---|---|"]
          + [f"| {r['Batch']} | {cell(r['Testcase_ID'])} | {cell(r['Severity'])} | {cell(r['Status'])} | {cell(r['Evidence'])} | {cell(r['Source'])} |"
             for r in pending]) if pending else ["Không có."]
    L += ["", f"### wontdo — không tính vào kết luận ({len(wont)})", ""]
    L += (["| Batch | Testcase_ID | Mức độ | Lý do (Root cause) |", "|---|---|---|---|"]
          + [f"| {r['Batch']} | {cell(r['Testcase_ID'])} | {cell(r['Severity'])} | {cell(r['Root cause']) or '—'} |" for r in wont]) if wont else ["Không có."]
    block = [r["Testcase_ID"] for r in pending if r["Severity"] == "block"]
    high = [c["id"] for c in allc if c["priority"].lower() == "high" and c["result"] in ("", "Untested")]
    other = [r["Testcase_ID"] for r in pending if r["Severity"] != "block"]
    unbatched = [c["id"] for c in allc if c["result"] == "Fail" and not norm(c["note"]).startswith("cần xác nhận")
                 and c["id"] not in {r["Testcase_ID"] for r in rows}]
    verdict = "Không đạt" if block or high else "Đạt có điều kiện" if other else "Đạt"
    L += ["", "## 8. Kết luận nghiệm thu", "", f"**{verdict}**", ""]
    if block:
        L.append(f"- Bug `block` chưa verified: {', '.join(block)}")
    if high:
        L.append(f"- Case High chưa test: {', '.join(high)}")
    if other:
        L.append(f"- Bug `major` / `minor` chưa verified (người dùng chấp nhận hoặc trả về sửa): {', '.join(other)}")
    if unbatched:
        L.append(f"- Cảnh báo: case Fail chưa vào bug batch nào (chạy gom_bug.py của tester-run): {', '.join(unbatched)}")
    L += ["", "Căn cứ cho Gate 2 của pm-orchestrate; người dùng quyết định.", ""]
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
    verdict = None
    if batches:
        more, verdict = batch_section(batches, path, allc)
        L += more

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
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
        assert main([str(ck), "--config", str(cfg), "--out", str(root / "r.md"), "--batches", str(bdir)]) == 0
        md = (root / "r.md").read_text(encoding="utf-8")
        return md, md.split("## 8. Kết luận nghiệm thu")[1].split("**")[1]

    md, v = verdict()
    assert v == "Đạt có điều kiện" and "| bug-01 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 |" in md and "XDS-9" not in md, md
    assert "| bug-01 | XDS-3 | block | đúng SRS |" in md, md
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
    print("SELF-CHECK OK: build_report --batches (bảng batch, wontdo kèm lý do, Đạt / Đạt có điều kiện / Không đạt)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--self-check"]:
        self_check()
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
