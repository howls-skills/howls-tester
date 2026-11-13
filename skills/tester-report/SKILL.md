---
name: tester-report
description: Tester role — builds the test result report (Markdown file) from a run checklist/test case .xlsx and the bug batches, with the acceptance verdict — Pass/Fail/Untested/N/A per sheet and per priority, % tested, % pass, bug table with evidence links by Testcase_ID (web screenshots, API request + response), cases needing confirmation, untested cases, number of questions – answers in the Note sheet, bug status per batch (open / verified / reopened) and the verdict Đạt / Không đạt for Gate 2. Use when the user or PM says "tạo báo cáo test", "test report", "báo cáo kết quả kiểm thử", "tổng hợp kết quả test", "nghiệm thu", or a checklist run (tester-run) just finished. Not for: code review or lint/unit tests (dev-review), run progress reports (pm-orchestrate), release notes (devops-release).
---

# Test result report

`<SKILL_DIR>` = the folder holding this SKILL.md; `references/`, `scripts/`, `assets/` are relative to it. The skill is self-contained and needs no plugin folder.

Project override: if `.claude/skills/tester-report-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

Input: a checklist / test case `.xlsx` with results filled in (skill `tester-run`) and the bug evidence folder (skill `tester-evidence`: images for web, `.txt`/`.json` request + response for API). Works for web and API checklists alike. Output: one `.md` file. The script **only reads** the xlsx, never edits it.

Project config (`project`, `testlog_dir`, `tester`, `report_name`) comes from `.howls-tester.json` in the working directory. Schema: `references/conventions.md` § 1.

## 1. Prepare

1. Identify the checklist / test case file to report on (usually `<testlog_dir>/<business-group>/<file_prefix>Checklist_<TenChucNang>.xlsx`). Unclear → ask the user.
2. Evidence folder: by default searched recursively in `<checklist folder>/Screenshots/` (the `Screenshots/<Tên menu>/` layout of `tester-evidence`). Elsewhere → pass `--screenshots`.
3. A file open in Excel is still readable, but unsaved results will not be in the report → remind the user to save first.

## 2. Run

```
python "<SKILL_DIR>/scripts/build_report.py" <checklist.xlsx> [--screenshots <thư mục bằng chứng>] [--out <report.md>] [--config .howls-tester.json]
```

- Default name: the config's `report_name` (default `Report_{feature}_{date}.md`, `{feature}` = TenChucNang taken from the file name after `Checklist_` / `TestCase_`, `{date}` = yyyymmdd), placed next to the checklist. **Never overwrites**: an existing file gets `_v2`, `_v3`…
- The script finds columns by **header text** (Testcase_ID, Tên Test case, Độ ưu tiên, Mức độ nghiêm trọng lỗi, the "Lần 1/2/3" columns, Ghi chú, Tên lỗi, Mô tả lỗi, Các bước thực hiện, Người test, Ngày test), not by position.
- Testcase_ID is recomputed from the column A formula (`scripts/testcase_id.py`); the result is recomputed from the "Lần 1/2/3" columns like the column Q formula: per environment take the last run, priority Fail > N/A > Untested > Pass; no run at all → "Chưa test".

## 3. Report content

1. General info: project, function (sheet names), file, tester, test date, report date.
2. Per-sheet table: Pass / Fail / Untested / N/A / Chưa test / Tổng, % tested = (Pass + Fail + N/A) / Tổng, % pass = Pass / (Pass + Fail + N/A); a Tổng row.
3. Per-priority table High / Medium / Low.
4. Bug list (Fail cases): **STT | Testcase_ID | Tên lỗi | Mô tả lỗi | Các bước thực hiện | Mức độ | Bằng chứng**. Empty Tên lỗi → the case name; empty Mô tả → the Ghi chú. Bằng chứng = every file named `<ID>` or `<ID>a/b/c…` (png, jpg, mp4, txt, json…), linked relative to the report; no file → **THIẾU BẰNG CHỨNG**.
5. Cần xác nhận: Fail cases whose Ghi chú starts with `Cần xác nhận`, separate from the bug list.
6. Untested cases (empty or Untested).
7. Number of document-analysis questions – answers in the Note sheet.

## 3b. Bug status and acceptance verdict (added by hand after the script)

The script does not read bug batches; after building the report, read every `.howl/tester/batches/bug-*.md` of the checklists in the report (`checklist:` in the frontmatter) and append:

1. Table **Batch | block | major | minor | open | fixed | verified | reopened | wontdo**, one row per batch + a Tổng row.
2. Bugs not `verified` and not `wontdo` (Testcase_ID, severity, status, Evidence path, Source). Read columns by name; old batches without the Source column count as `-`. `wontdo` bugs are listed separately with the reason (the Root cause column of the fix batch) and do not count toward the verdict.
3. **Kết luận nghiệm thu** (evidence for Gate 2 of `pm-orchestrate`; the user decides):
   - `Đạt`: no `block` bug left un-`verified`, no High case left untested;
   - `Đạt có điều kiện`: as above but `major` / `minor` bugs remain un-`verified` — list them for the user to accept or send back for fixing;
   - `Không đạt`: a `block` bug remains un-`verified`, or a High case remains untested.

## 4. After running

- `Read` the report back and check the numbers match what was just tested.
- Tell the user (or PM): file path, total cases, bug count, bugs **missing evidence** (suggest adding them with `tester-evidence`), untested cases, acceptance verdict.
- The **Mã bug** column in the checklist is filled by no skill: the user fills it by hand after logging the bug in the project's bug tracker.
