#!/usr/bin/env python3
"""Gom case Fail chưa vào batch nào của checklist thành bug batch kế tiếp `.howl/tester/batches/bug-NN.md` (tester-run § 5).

Bỏ case có Ghi chú bắt đầu bằng "Cần xác nhận:" (câu hỏi SRS → báo PM, không vào batch). Định dạng batch:
tester-run references/conventions.md § 5. Mỗi case Fail một dòng (blackbox: không gộp theo nguyên nhân đoán).

  gom_bug.py <checklist.xlsx> [--sheet S ...] [--batches .howl/tester/batches] [--slug SLUG] [--source -] [--apply]
  gom_bug.py --self-check
Mặc định chỉ in nội dung batch (chưa ghi); --apply mới ghi file. Ô không suy được (Severity, Expected, Steps,
Evidence) để `?` và liệt kê ở cảnh báo — tester sửa trong file trước khi báo PM.
Mã thoát: 0 xong (kể cả không có lỗi mới) · 1 checklist không đọc được · 2 sai tham số.
"""
import argparse
import datetime
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

import _howls_lib  # noqa: F401  (thêm howls-lib vào sys.path)
import openpyxl
from batch_table import BUG_HEADERS, NUM, batch_checklists, parse_table
from testcase_id import index_media, media_for, norm, read_sheet, sample_checklist

SEVERITY = {"block": "block", "blocker": "block", "fatal": "block", "critical": "block", "nghiêm trọng": "block",
            "major": "major", "medium": "major", "high": "major", "trung bình": "major",
            "minor": "minor", "cosmetic": "minor", "low": "minor", "thấp": "minor"}
SPLIT = re.compile(r"^(?:lỗi:\s*)?(?P<actual>.*?)\s*[—–-]+\s*mong đợi(?:\s*\(srs\))?\s*:\s*(?P<expected>.*)$", re.S | re.I)


def md(v):
    return str(v or "").replace("|", "\\|").replace("\r", "").replace("\n", "<br>").strip() or "?"


def existing(batches, xlsx):
    """(Testcase_ID đã có trong batch của checklist này, số batch lớn nhất)."""
    ids, top = set(), 0
    for f in sorted(Path(batches).glob("bug-*.md")):
        top = max(top, int(NUM.search(f.name).group(1)))
        text = f.read_text(encoding="utf-8")
        if Path(xlsx).name in batch_checklists(text):
            ids |= {r.get("Testcase_ID", "") for r in parse_table(text, BUG_HEADERS)}
    return ids, top


def gather(xlsx, sheets=None, batches=".howl/tester/batches", slug=None, source="-", today=None):
    """(số batch, nội dung markdown | None, cảnh báo, ID cần xác nhận)."""
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    names = [n for n in wb.sheetnames if not sheets or n in sheets]
    data = [s for s in (read_sheet(xlsx, wb[n], n) for n in names) if s]
    wb.close()
    fails = [c for s in data for c in s["cases"] if c["result"] == "Fail"]
    confirm = [c["id"] for c in fails if norm(c["note"]).startswith("cần xác nhận")]
    have, top = existing(batches, xlsx)
    new = [c for c in fails if c["id"] not in have and c["id"] not in confirm]
    nn = top + 1
    if not new:
        return nn, None, [], confirm
    media = index_media(Path(xlsx).parent / "Screenshots")
    warn, lines = [], []
    for c in new:
        sev = SEVERITY.get(norm(c["severity"]), "?")
        m = SPLIT.match((c["desc"] or c["note"]).strip())
        actual, expected = (m.group("actual"), m.group("expected")) if m else (c["desc"] or c["note"], c["expected"])
        ev = ", ".join(os.path.relpath(p) if not os.path.relpath(p).startswith("..") else str(p) for p in media_for(media, c["id"]))
        row = [c["id"], sev, c["bug"] or c["name"], c["steps"], expected, actual, ev, "open", source]
        miss = [h for h, v in zip(["Severity", "Steps", "Expected", "Actual", "Evidence path"], [row[1]] + row[3:7]) if md(v) == "?"]
        if miss:
            warn.append(f"{c['id']}: thiếu {', '.join(miss)}")
        lines.append("| " + " | ".join(md(v) for v in row) + " |")
    slug = slug or re.sub(r"^.*?(Checklist|TestCase)_", "", Path(xlsx).stem, flags=re.I)
    text = "\n".join([
        "---", f"batch: bug-{nn:02d}", f"created: {today or datetime.date.today().isoformat()}", f"checklist: {xlsx}", "---", "",
        f"# Bug batch bug-{nn:02d} — {slug}", "",
        "| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status | Source |",
        "|---|---|---|---|---|---|---|---|---|", *lines, ""])
    return nn, text, warn, confirm


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx")
    ap.add_argument("--sheet", action="append")
    ap.add_argument("--batches", default=".howl/tester/batches")
    ap.add_argument("--slug")
    ap.add_argument("--source", default="-")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if not Path(a.xlsx).is_file():
        print(f"không thấy {a.xlsx}", file=sys.stderr)
        return 1
    nn, text, warn, confirm = gather(a.xlsx, a.sheet, a.batches, a.slug, a.source)
    if confirm:
        print(f"Cần xác nhận (báo PM → BA, không vào batch): {', '.join(confirm)}", file=sys.stderr)
    if text is None:
        print("BUG BATCH: không có case Fail mới (mọi case Fail đã nằm trong batch)")
        return 0
    for w in warn:
        print(f"Cảnh báo: {w}", file=sys.stderr)
    out = Path(a.batches) / f"bug-{nn:02d}.md"
    if a.apply:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    else:
        print(text)
    sev = [r["Severity"] for r in parse_table(text, BUG_HEADERS)]
    print(f"BUG BATCH: {out} — {len(sev)} lỗi (" + " · ".join(f"{s} {sev.count(s)}" for s in ("block", "major", "minor", "?") if s != "?" or "?" in sev)
          + f"){'' if a.apply else ' — chưa ghi, thêm --apply'}")
    return 0


def self_check():
    root = Path(tempfile.mkdtemp(prefix="gom_bug-"))
    ck = sample_checklist(root / "Nhom" / "ABC_Checklist_XemDS.xlsx", ("A", "B", "C", "D"))
    wb = openpyxl.load_workbook(ck)
    ws = wb["Xem DS"]
    ws["J12"], ws["U12"], ws["H12"], ws["V12"], ws["X12"] = "Fail", "Lỗi: lưu được — Mong đợi (SRS): chặn | lỗi", "Medium", "Không chặn", "1. Nhập\n2. Lưu"
    ws["J13"], ws["U13"] = "Fail", "Cần xác nhận: SRS không nói"
    ws["J14"], ws["U14"] = "Fail", "sai"
    ws["J15"] = "Pass"
    wb.save(ck)
    (ck.parent / "Screenshots/Menu").mkdir(parents=True)
    (ck.parent / "Screenshots/Menu/XDS-1a.png").write_bytes(b"x")
    batches = root / ".howl/tester/batches"
    nn, text, warn, confirm = gather(str(ck), batches=str(batches), today="2026-12-01")
    assert nn == 1 and confirm == ["XDS-2"], (nn, confirm)
    assert "| XDS-1 | major | Không chặn | 1. Nhập<br>2. Lưu | chặn \\| lỗi | lưu được |" in text and "XDS-1a.png | open | - |" in text, text
    assert "| XDS-3 | ? | C | ? | - C đúng | sai | ? | open | - |" in text and "XDS-2 |" not in text, text
    assert warn == ["XDS-3: thiếu Severity, Steps, Evidence path"], warn
    batches.mkdir(parents=True)
    (batches / "bug-01.md").write_text(text, encoding="utf-8")
    (batches / "bug-02.md").write_text("---\nchecklist: khac.xlsx\n---\n| Testcase_ID |\n|---|\n| XDS-4 |\n", encoding="utf-8")
    assert gather(str(ck), batches=str(batches))[:2] == (3, None)            # đã vào bug-01: không gom lại
    assert main([str(ck), "--batches", str(batches), "--apply"]) == 0 and not (batches / "bug-03.md").exists()
    ws["J15"] = "Fail"
    ws["U15"] = "Lỗi: x - Mong đợi: y"
    wb.save(ck)
    nn, text, _, _ = gather(str(ck), batches=str(batches))
    assert nn == 3 and "| XDS-4 | ? | D | ? | y | x |" in text and "XDS-1 |" not in text, text   # bug-02 là checklist khác
    assert main([str(ck), "--batches", str(batches), "--apply"]) == 0 and "XDS-4" in (batches / "bug-03.md").read_text(encoding="utf-8")
    shutil.rmtree(root)
    print("SELF-CHECK OK: gom_bug (Fail chưa vào batch, bỏ Cần xác nhận, số batch kế tiếp, tách Lỗi/Mong đợi)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--self-check"]:
        self_check()
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
