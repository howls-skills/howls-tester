#!/usr/bin/env python3
"""Chuẩn bị `retest <fix-NN>` (tester-run § 6): đọc fix batch + bug batch nó trả lời, in danh sách case cần chạy lại.

  retest_prep.py <fix-NN | đường dẫn fix-NN.md> [--root .] [--apply] [--set ID=verified|reopened ...]
  retest_prep.py --self-check

In: case `fixed` cần chạy lại (sheet, dòng, cột Lần kế tiếp, bước), case `wontdo` (không chạy, kèm lý do),
dòng bug batch fix không nhắc tới (giữ `open`, báo PM), dòng fix không có trong bug batch.
--apply: ghi Status vào bug batch — `fixed` / `wontdo` theo fix batch (không đè `verified`), và các --set
(Pass khi retest → verified, vẫn Fail → reopened). Không --apply thì chỉ in.
Mã thoát: 0 xong · 1 thiếu file fix / bug batch · 2 sai tham số.
"""
import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

import _howls_lib  # noqa: F401  (thêm howls-lib vào sys.path)
import openpyxl
from batch_table import BUG_HEADERS, FIX_HEADERS, NUM, frontmatter, parse_table
from testcase_id import read_sheet, sample_checklist

PIPE = re.compile(r"(?<!\\)\|")
STATUSES = {"open", "fixed", "verified", "reopened", "wontdo"}


def set_status(text, updates):
    """Đổi cột Status của bảng bug (bảng đầu tiên có Testcase_ID) theo {ID: status}; giữ nguyên phần còn lại của dòng."""
    out, idx, done = [], None, set()
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("|") and len(done) < len(updates):
            parts = PIPE.split(line.rstrip("\r\n"))
            names = [p.strip().lower() for p in parts]
            if idx is None and "testcase_id" in names:
                idx, id_idx = names.index("status"), names.index("testcase_id")
            elif idx is not None and parts[id_idx].strip() in updates:
                tc = parts[id_idx].strip()
                parts[idx] = f" {updates[tc]} "
                done.add(tc)
                line = "|".join(parts) + line[len(line.rstrip("\r\n")):]
        out.append(line)
    return "".join(out)


def next_runs(xlsx, ids):
    """{ID: (sheet, dòng, lần kế tiếp của môi trường 1)} đọc từ checklist."""
    out = {}
    if not xlsx or not Path(xlsx).is_file():
        return out
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    for n in wb.sheetnames:
        s = read_sheet(xlsx, wb[n], n)
        for c in (s or {}).get("cases", []):
            if c["id"] in ids:
                filled = [i for i, v in enumerate(c["runs"][0]) if str(v or "").strip()]
                out[c["id"]] = (n, c["row"], (filled[-1] + 2) if filled else 1)
    wb.close()
    return out


def prep(fix_path, root, sets=None, apply=False):
    """Trả về (các dòng báo cáo, mã thoát)."""
    fix_text = Path(fix_path).read_text(encoding="utf-8")
    answers = frontmatter(fix_text).get("answers") or f"bug-{int(NUM.search(Path(fix_path).name).group(1)):02d}"
    bug_path = Path(root) / ".howl/tester/batches" / f"{answers}.md"
    if not bug_path.is_file():
        return [f"không thấy bug batch {bug_path} (answers: {answers})"], 1
    bug_text = bug_path.read_text(encoding="utf-8")
    bugs = {r["Testcase_ID"]: r for r in parse_table(bug_text, BUG_HEADERS)}
    fixes = {r["Testcase_ID"]: r for r in parse_table(fix_text, FIX_HEADERS)}   # vòng sau nối thêm dòng: dòng cuối thắng
    fixed = [i for i, r in fixes.items() if r.get("Fix status") == "fixed" and i in bugs]
    wontdo = [i for i, r in fixes.items() if r.get("Fix status") == "wontdo" and i in bugs]
    stray = [i for i in fixes if i not in bugs]
    untouched = [i for i, r in bugs.items() if i not in fixes and r.get("Status") in ("open", "reopened")]
    runs = next_runs(frontmatter(bug_text).get("checklist"), set(fixed))
    out = [f"fix: {fix_path} → bug batch: {bug_path}", "", "Chạy lại (ghi vào cột Lần kế tiếp):"]
    for i in fixed:
        sheet, row, lan = runs.get(i, ("?", "?", "?"))
        warn = " — HẾT cột Lần (đã đủ 3 lần)" if lan == 4 else ""
        out.append(f"- {i} | sheet {sheet} | dòng {row} | lần {lan}{warn} | {bugs[i].get('Steps', '').replace(chr(10), ' ')}")
    out += ["", "wontdo (không chạy, Status → wontdo):"] + [f"- {i}: {fixes[i].get('Root cause', '')}" for i in wontdo]
    out += ["", "Fix không nhắc tới (giữ nguyên, báo PM):"] + [f"- {i} ({bugs[i].get('Status')})" for i in untouched]
    if stray:
        out += ["", "Dòng fix không có trong bug batch (báo PM): " + ", ".join(stray)]
    updates = {i: "fixed" for i in fixed if bugs[i].get("Status") != "verified"}
    updates.update({i: "wontdo" for i in wontdo})
    for s in sets or []:
        i, _, st = s.partition("=")
        if st not in STATUSES or i not in bugs:
            return [f"--set {s}: cần <Testcase_ID có trong {answers}>=<{'|'.join(sorted(STATUSES))}>"], 2
        updates[i] = st
    if sets:                                      # --set dùng sau khi chạy: không đổi lại fixed/wontdo
        updates = {i: v for i, v in updates.items() if any(s.startswith(i + "=") for s in sets)}
    changed = {i: v for i, v in updates.items() if bugs[i].get("Status") != v}
    if apply and changed:
        bug_path.write_text(set_status(bug_text, changed), encoding="utf-8")
    out += ["", f"RETEST: {len(fixed)} chạy lại · {len(wontdo)} wontdo · {len(untouched)} ngoài fix — Status "
                + (f"đã ghi {len(changed)} dòng" if apply else f"{len(changed)} dòng cần đổi, thêm --apply")]
    return out, 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fix")
    ap.add_argument("--root", default=".")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--set", action="append", dest="sets")
    a = ap.parse_args(argv)
    fix = Path(a.fix) if a.fix.endswith(".md") else Path(a.root) / ".howl/dev/fixes" / f"{a.fix}.md"
    if not fix.is_file():
        print(f"không thấy fix batch {fix}", file=sys.stderr)
        return 1
    lines, code = prep(fix, a.root, a.sets, a.apply)
    print("\n".join(lines), file=sys.stdout if code == 0 else sys.stderr)
    return code


def self_check():
    root = Path(tempfile.mkdtemp(prefix="retest_prep-"))
    ck = sample_checklist(root / "ABC_Checklist_XemDS.xlsx", ("A", "B", "C", "D"))
    wb = openpyxl.load_workbook(ck)
    wb["Xem DS"]["J12"], wb["Xem DS"]["J13"] = "Fail", "Fail"
    wb["Xem DS"]["K13"] = "Fail"
    wb.save(ck)
    (root / ".howl/tester/batches").mkdir(parents=True)
    (root / ".howl/dev/fixes").mkdir(parents=True)
    bug = root / ".howl/tester/batches/bug-01.md"
    bug.write_text(f"---\nbatch: bug-01\nchecklist: {ck}\n---\n\n| Testcase_ID | Severity | Title | Steps | Status |\n|---|---|---|---|---|\n"
                   "| XDS-1 | major | a \\| b | 1. x<br>2. y | open |\n| XDS-2 | block | c | 1. z | reopened |\n"
                   "| XDS-3 | minor | d | 1. w | open |\n| XDS-4 | minor | e | 1. v | open |\n", encoding="utf-8")
    (root / ".howl/dev/fixes/fix-01.md").write_text(
        "---\nanswers: bug-01\n---\n| Testcase_ID | Root cause | Fix (files) | Regression unit test | Status |\n|---|---|---|---|---|\n"
        "| XDS-1 | r | a | t | fixed |\n| XDS-2 | r | a | t | fixed |\n| XDS-3 | đúng SRS | - | - | wontdo |\n| XDS-9 | r | a | t | fixed |\n",
        encoding="utf-8")
    lines, code = prep(root / ".howl/dev/fixes/fix-01.md", root)
    text = "\n".join(lines)
    assert code == 0 and "- XDS-1 | sheet Xem DS | dòng 12 | lần 2 |" in text and "- XDS-2 | sheet Xem DS | dòng 13 | lần 3 |" in text, text
    assert "- XDS-3: đúng SRS" in text and "- XDS-4 (open)" in text and "XDS-9" in text and "3 dòng cần đổi" in text, text
    assert "fixed" not in bug.read_text(encoding="utf-8")                         # không --apply: không ghi
    assert main(["fix-01", "--root", str(root), "--apply"]) == 0
    t = bug.read_text(encoding="utf-8")
    assert "| XDS-1 | major | a \\| b | 1. x<br>2. y | fixed |" in t and "| XDS-2 | block | c | 1. z | fixed |" in t and "| XDS-3 | minor | d | 1. w | wontdo |" in t, t
    assert main(["fix-01", "--root", str(root), "--apply", "--set", "XDS-1=verified", "--set", "XDS-2=reopened"]) == 0
    t = bug.read_text(encoding="utf-8")
    assert "a \\| b | 1. x<br>2. y | verified |" in t and "| 1. z | reopened |" in t and "| 1. v | open |" in t, t
    assert main(["fix-01", "--root", str(root), "--set", "XDS-7=verified"]) == 2
    assert main(["fix-02", "--root", str(root)]) == 1
    shutil.rmtree(root)
    print("SELF-CHECK OK: retest_prep (danh sách chạy lại + lần kế tiếp, wontdo, ngoài fix, ghi Status giữ dòng)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--self-check"]:
        self_check()
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
