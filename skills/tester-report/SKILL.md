---
name: tester-report
description: 'Generate HTML test report and Gate 2 acceptance verdict from a run .xlsx checklist and bug batches.'
disable-model-invocation: true
---

# Test result report

`<SKILL_DIR>` = the folder holding this SKILL.md; `scripts/` is relative to it. Needs the skill **howls-lib** installed next to it (`<SKILL_DIR>/../howls-lib/scripts/`; the script stops with exit 2 when it is missing). Shared conventions: `<SKILL_DIR>/../tester-run/references/conventions.md` (below: `conventions.md`).

Project override: if `.claude/skills/tester-report-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

Input: a checklist / test case `.xlsx` with results filled in (skill `tester-run`) and the bug evidence folder (skill `tester-evidence`: images for web, `.txt`/`.json` request + response for API). Works for web and API checklists alike. Output: one `.html` file in the shared howls-lib shell (rule: `<SKILL_DIR>/../howls-lib/references/html-doc.md`). The script **only reads** the xlsx, never edits it.

Project config (`project`, `testlog_dir`, `tester`, `report_name`) comes from `.howls-tester.json` in the working directory. Schema: `conventions.md` § 1.

## 1. Prepare

1. Identify the checklist / test case file to report on (usually `<testlog_dir>/<business-group>/<file_prefix>Checklist_<TenChucNang>.xlsx`). Unclear → ask the user.
2. Evidence folder: by default searched recursively in `<checklist folder>/Screenshots/` (the `Screenshots/<Tên menu>/` layout of `tester-evidence`). Elsewhere → pass `--screenshots`.
3. A file open in Excel is still readable, but unsaved results will not be in the report → remind the user to save first.

## 2. Run

```
python "<SKILL_DIR>/scripts/build_report.py" <checklist.xlsx> [--batches .howl/tester/batches] [--screenshots <thư mục bằng chứng>] [--out <report.html>] [--config .howls-tester.json]
```

- Default name: the config's `report_name` (default `Report_{feature}_{date}.html`, `{feature}` = TenChucNang taken from the file name after `Checklist_` / `TestCase_`, `{date}` = yyyymmdd), placed next to the checklist. **Never overwrites**: an existing file gets `_v2`, `_v3`…
- The script finds columns by **header text** (Testcase_ID, Tên Test case, Độ ưu tiên, Mức độ nghiêm trọng lỗi, the "Lần 1/2/3" columns, Ghi chú, Tên lỗi, Mô tả lỗi, Các bước thực hiện, Người test, Ngày test), not by position.
- Testcase_ID is recomputed from the column A formula (howls-lib `testcase_id.py`); the result is recomputed from the "Lần 1/2/3" columns like the column Q formula: per environment take the last run, priority Fail > N/A > Untested > Pass; no run at all → "Chưa test".

## 3. Report content

1. Plain-language summary, the acceptance verdict badge (with `--batches`), general info: project, function (sheet names), file, tester, test date, report date.
2. Per-sheet table: Pass / Fail / Untested / N/A / Chưa test / Tổng, % tested = (Pass + Fail + N/A) / Tổng, % pass = Pass / (Pass + Fail + N/A); a Tổng row; a Mermaid pie of Pass / Fail / N/A / Chưa test.
3. Per-priority table High / Medium / Low.
4. Bug list (Fail cases): **STT | Testcase_ID | Tên lỗi | Mô tả lỗi | Các bước thực hiện | Mức độ | Bằng chứng**. Empty Tên lỗi → the case name; empty Mô tả → the Ghi chú. Bằng chứng = every file named `<ID>` or `<ID>a/b/c…` (png, jpg, mp4, txt, json…), linked relative to the report; images (png/jpg/gif/webp) are also embedded as figures captioned with Testcase_ID + bug name; no file → **THIẾU BẰNG CHỨNG**.
5. Cần xác nhận: Fail cases whose Ghi chú starts with `Cần xác nhận`, separate from the bug list.
6. Untested cases (empty or Untested).
7. Number of document-analysis questions – answers in the Note sheet.

## 3b. Bug status and acceptance verdict (`--batches`)

With `--batches` the script reads every `bug-*.md` whose `checklist:` names this file (+ the `fix-*.md` of the same number) and appends:

7. Table **Batch | block | major | minor | open | fixed | verified | reopened | wontdo** + Tổng; bugs not `verified` / `wontdo` (Testcase_ID, severity, status, evidence, Source); `wontdo` bugs with the reason (fix batch Root cause), not counted in the verdict.
8. **Kết luận nghiệm thu** (evidence for Gate 2 of `pm-orchestrate`; the user decides), also printed on the summary line and stored as `<meta name="howl:verdict">`:
   - `Đạt`: no `block` bug left un-`verified`, no High case left untested;
   - `Đạt có điều kiện`: as above but `major` / `minor` bugs remain un-`verified` — list them for the user to accept or send back for fixing;
   - `Không đạt`: a `block` bug remains un-`verified`, or a High case remains untested.
   A Fail case missing from every batch is flagged (run `gom_bug.py` of `tester-run`). Status values: `conventions.md` § 5.

## 4. After running

- `Read` the report back and check the numbers match what was just tested.
- Tell the user (or PM): file path, total cases, bug count, bugs **missing evidence** (suggest adding them with `tester-evidence`), untested cases, acceptance verdict.
