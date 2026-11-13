---
name: tester-run
description: Tester role — runs blackbox tests from a checklist / test case .xlsx against the running application (web via the Orca browser or Playwright, API via HTTP), writes Pass/Fail/N/A into the file right after each case, gathers Fail cases into the bug batch `.howl/tester/batches/bug-NN.md` for the PM, and `retest <fix-NN>` re-runs the bugs the dev fixed per the fix batch `.howl/dev/fixes/fix-NN.md`. Use when the user or PM says "chạy test", "test checklist", "chạy test case", "test màn hình …", "test API", "test feature đã ready", "retest fix-NN", "kiểm tra lại bug đã sửa", or hands over a checklist/test case file + SRS and wants results. Commands: `run <file.xlsx> [<sheet>]` · `retest <fix-NN>`. Not for: writing test cases (tester-testcase), unit tests or bug fixing (dev-implement, dev-bugfix), reading source code, deploying the test environment (devops-deploy).
argument-hint: run <file.xlsx> [<sheet>] | retest <fix-NN>
---

# Run tests from a checklist / test case

`<SKILL_DIR>` = the folder holding this SKILL.md; `references/`, `scripts/`, `assets/` are relative to it. The skill is self-contained and needs no plugin folder.

Project override: if `.claude/skills/tester-run-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

Execute each case of the checklist/test case file on the running application (web/API), compare with the **SRS (the standard)** + BA decisions, and write the result into the file right after each case. **Blackbox**: never read source code, never guess the cause of a bug; record only actions, expected, actual, evidence.

In a `pm-orchestrate` run: test only features the PM marked `ready` (deployed to the test environment); when several modules run in parallel, one checklist file per pane, never a shared file.

Project config (`app_types`, `testlog_dir`, `tester`, `tmp_dir`; web: `site_url`, `browser`, `auth_state`; API: `api`; DB checks: `db`) comes from `.howls-tester.json` in the working directory; missing → ask once, then write the file. Schema and shared rules: `references/conventions.md`.

## 1. Prepare

1. Identify: the checklist/test case file, the sheet to test, the matching SRS (and the API spec for API tests), the site menu (web). Ask the user for anything missing.
2. Read the SRS section of the screen under test (length limits, messages, business rules) and the BA decisions already in the file's `Note` sheet (or given by the user).
3. **Match the checklist against the SRS before running**: list checklist cases the SRS **does not describe**, then look them up in the `Note` sheet (§ 3). Cases Note does not cover either → ask the user in one batch before testing, not one by one during the run.
4. Web: open the browser with the driver chosen per `references/conventions.md` § 3 (Orca § 3a preferred, Playwright § 3b fallback): project profile, viewport / maximize, go to `site_url`; already logged in → skip, login page → log in automatically with `.howl/tester/.env` (missing → ask the user once, then write the file). Login error or OTP / 2FA / captcha → stop, let the user log in by hand, then continue.
   When the checklist has a second test environment / viewport (e.g. a mobile or device column), set it per § 3a (`orca viewport … --mobile`, `orca set device`) or Playwright's equivalent (`browser_resize`) before running those columns.
   API: check that `api.base_url` and the environment variable `api.token_env` exist (presence only, never print the value) per `references/conventions.md` § 4.
5. Create the evidence folder `<testlog_dir>/<business-group>/Screenshots/<Tên menu trên site hoặc nhóm API>/`.
6. Write to the xlsx per `references/conventions.md` § 2 (file with images → do not save with openpyxl, edit the XML, back up `.bak`, remind the user to close Excel).

## 2. Run each case

- Run in sheet order. Look up the Testcase_ID with `python "<SKILL_DIR>/scripts/testcase_id.py" <checklist.xlsx> "<Tên sheet>" ["từ khóa" | số dòng]`.
- The expected result comes from the **SRS/BA**, not from current system behaviour; a mismatch ⇒ the SRS wins (it is a bug).
- Web case: act in the browser with the driver chosen per `references/conventions.md` § 3.
- API case: call HTTP per `references/conventions.md` § 4 — `api.tool` when the project chose one, otherwise `curl` (or `python` `urllib.request`); compare HTTP status, headers and body with the expected result. The token comes from the environment variable `api.token_env`; **never print or store** tokens / passwords anywhere.
- DB check case: query per `db.query_hint` (`SELECT` only); no DB info → ask the user, or leave the result empty and note "Chưa kiểm tra DB".
- Never change/delete data in the application without the user's permission; self-created test data uses the prefix `TESTCLAUDExx` and is cleaned up afterwards (report anything that could not be deleted).
- Fail case → save evidence with skill **`tester-evidence`**: web, a screenshot with a red box + red note; API, request + response saved to a `.txt` / `.json` file; file name = Testcase_ID.

## 3. Case in the checklist but not in the SRS — NEVER mark N/A on your own

- If a checklist/test case case covers a function/rule the SRS **does not describe** → **never mark it N/A automatically**, and never infer a flow to mark Pass/Fail.
- **Step 1 — look in the `Note` sheet** of the same checklist/test case file (business notes, BA decisions…). Read the whole sheet, including images/notes if any (file with images → read only, never save with openpyxl). Flow found for the case → run it per Note, citing "theo sheet Note" in the note when the case is Fail/N/A.
- **Step 2 — Note has nothing (or the sheet is empty/missing, or Note is vague/contradicts the SRS)** → **ask the user for the business flow** of that case (in a `pm-orchestrate` run: ask the PM, who forwards to BA). Each question states: sheet + Testcase_ID + case name, screen/function/control, which SRS section/page was checked without finding it, the actual behaviour seen in the application (if already looked at).
- Leave these results empty until the user answers. After the answer: run the flow the user confirmed; mark N/A only when the **user confirms** the case does not apply.
- **Step 3 — write question + answer into the `Note` sheet**: every business / document-analysis question the user answered goes into the Note sheet of the file under test (table `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI`: STT | Chức năng | Câu hỏi | Hệ thống hiện tại | Đề xuất | Trả lời | Ngày trả lời | Case liên quan), with `python "<SKILL_DIR>/scripts/ghi_note.py" qa.json` (rules and the `qa.json` template: skill `tester-testcase`, `references/note-qa.md`). Column "Case liên quan" = the Testcase_ID asked about. The script edits the XML directly so images survive; remind the user to close the file in Excel. Next runs look it up in Step 1 and never re-ask a question already in Note.

## 4. Write results to the file — right after each case

Finish a case, write its result into the file, then move on (never batch until the end of the sheet), so an interrupted session or another pane sees the true progress. Files generated by `build_checklist.py` (no images yet) are written with openpyxl; files with images per `references/conventions.md` § 2.

| Column | Rule |
|---|---|
| Kết quả (Chrome "Lần 1", usually column J; retests go to "Lần 2", "Lần 3") | `Pass` / `Fail` / `N/A` (N/A only when the user confirmed — § 3) |
| Ghi chú | **Pass: leave empty, no note.** Fail: short actual vs expected (SRS) + evidence file name (Testcase_ID). Not sure it is a bug: start with `Cần xác nhận:`. N/A: the reason the user confirmed. |
| Tên lỗi / Mô tả lỗi / Các bước thực hiện (bug column group, after "Ghi chú") | Fail only: short bug name; actual vs expected (SRS); numbered steps to reproduce (API: method, URL, body, HTTP status received). Skill `tester-report` builds the bug table from these columns. |
| Mức độ nghiêm trọng lỗi | Fail: suggest a severity (e.g. Fatal / Medium / Cosmetic) if the user wants; unsure → leave empty. |
| **Mã bug** | **Never fill.** The user fills this column by hand (bug ID in the project's bug tracker). |
| Người test / Ngày test | `tester` from the config / run date (dd/mm/yyyy), or as the user provides. |

Find columns by **header text** in the header row; never assume positions.

## 5. Gather the bug batch

After a feature / sheet (or when the PM asks) → gather every Fail case not yet in a batch into **one** file `.howl/tester/batches/bug-NN.md` (`NN` = next number, 2 digits), format per `references/conventions.md` § 5. Initial Status `open`.

- One row per Fail case; several cases with the same root cause still get one row each (blackbox, never merge by guessed cause).
- Severity: `block` = main flow unusable, data lost / wrong, data leak or privilege bypass; `major` = wrong business rule, validation, message, state; `minor` = UI, spelling, Low cases.
- `Cần xác nhận:` cases do not go into the bug batch: they are SRS questions, report them to the PM (→ BA) with the Testcase_ID.
- Source column: case / bug from a Jira ticket given by the user or the brief → `jira:<KEY>`; otherwise `-`.
- Tell the PM the batch path + bug count per severity; never send it straight to the dev.

## 6. `retest <fix-NN>`

1. Read `.howl/dev/fixes/fix-NN.md` and the bug batch it answers (`answers:` in the frontmatter, usually `bug-NN.md` with the same number). Before running, set Status `fixed` in the bug batch for every row the fix batch answers as `fixed`.
   Rows with Status `wontdo` (dev marks not a bug / will not fix, reason in the Root cause column): do not retest, set the bug Status `wontdo`.
2. Re-run exactly those Testcase_IDs following the steps in the bug batch; write results into the next retest column ("Lần 2", "Lần 3"…) right after each case (§ 4). Level `carefully`: also re-run the High cases of the same H1 group.
3. Update Status in the bug batch right after each case: Pass → `verified`; still Fail → `reopened`, new evidence with the next letter suffix (`tester-evidence`), the Actual column holds the new result.
4. Bugs in the fix batch's "Not fixed" section: keep `open`, tell the PM.
5. New bugs found during retest → a new bug batch (§ 5), never inserted into the old one.

## 7. Report after the run

1. Totals: Pass / Fail / N/A / not run (waiting for the user's answer, § 3).
2. Business questions still open (if any); number of questions – answers written to the Note sheet (§ 3, Step 3).
3. The bug batch just written (path, `block` / `major` / `minor` counts); for `retest`: counts of `verified` / `reopened` / `wontdo` / still `open`.
4. Test data left in the application.
5. Suggest running skill **`tester-report`** to produce the test result report (.md) and the acceptance verdict.
