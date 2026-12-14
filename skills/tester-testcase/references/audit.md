# `audit`: coverage check (does not edit the file)

Loaded from SKILL.md § 7b.

1. Input: the SRS (original or `.howl/ba/srs/<slug>.html`, or a legacy `.md` of an older run) + the checklist / test case file. List the cases of each sheet with `python "<SKILL_DIR>/../howls-lib/scripts/testcase_id.py" <file.xlsx> "<sheet>"` (no filter; `conventions.md` § 2); read the "Kết quả mong đợi" column with openpyxl `read_only` (find the column by its header).
2. Coverage = each of these SRS lines has ≥ 1 case, at the file's test level: acceptance criteria, status transitions, role × action cells (✓ and — both count), field rules (required, length, unique), verbatim messages, endpoint + error code.
3. Also report: cases with no source left in the SRS (the SRS changed), vague expected results that cannot be verified.
4. Severity: `block` = an SRS line of step 2 with no case · `nit` = case with no source, vague expected result. Output:

```md
### Findings — <file.xlsx> theo <SRS>
- [block|nit] <SRS §… dòng …>
  - problem: chưa có case | case không còn nguồn | mong đợi mơ hồ
  - fix: thêm case "<tên case>" vào nhóm [H1] <control> | sửa / xoá case <Testcase_ID>
block N · nit N
```

Fixing coverage: run the writing part again (SKILL § 1–6) to insert cases into the right H1 group; never create an "added" group.
