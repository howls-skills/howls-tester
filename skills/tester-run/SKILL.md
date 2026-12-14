---
name: tester-run
description: 'Tester role: runs blackbox web/API tests from an .xlsx checklist, writes Pass/Fail/N/A per case, gathers bug batches and runs `retest <fix-NN>`. Triggers: "chạy test", "test checklist", "test API", "retest". Not for: writing cases (tester-testcase).'
argument-hint: run <file.xlsx> [<sheet>] | retest <fix-NN>
---

# Run tests from a checklist / test case

`<SKILL_DIR>` = the folder holding this SKILL.md; `references/`, `scripts/` are relative to it. Needs the skill **howls-lib** installed next to it (`<SKILL_DIR>/../howls-lib/scripts/`, shared modules; scripts stop with exit 2 when it is missing). `<LIB>` below = `<SKILL_DIR>/../howls-lib/scripts`.

Project override: if `.claude/skills/tester-run-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

Execute each case of the checklist/test case file on the running application (web/API), compare with the **SRS (the standard)** + BA decisions, and write the result into the file right after each case. Blackbox (`references/conventions.md`): never guess the cause of a bug; record only actions, expected, actual, evidence. In a `pm-orchestrate` run: test only features the PM marked `ready`; one checklist file per pane, never a shared file.

## 1. Prepare

1. `python "<LIB>/tester_config.py" check` (add `--need web|api` for this run). Exit 1 → ask the user once for every listed item, write `.howls-tester.json`, re-run. Schema and shared rules: `references/conventions.md`.
2. Identify the checklist file, the sheet, the matching SRS (+ API spec), the site menu (web); ask for anything missing. Read the SRS section of the screen and the BA decisions in the file's `Note` sheet (`python "<SKILL_DIR>/../tester-testcase/scripts/ghi_note.py" --doc <file.xlsx>`).
3. **Match the checklist against the SRS before running**: cases the SRS does not describe → look them up in Note (§ 3); still uncovered → ask the user in one batch before testing.
4. Web: open the browser with the driver chosen per `references/conventions.md` § 3 (Orca by default, Playwright only when the brief or config names it, a failing driver is never swapped); log in per § 3 **Login** (OTP / 2FA / captcha → the user logs in by hand). A second environment / viewport column → set it per § 3a before running those columns. API: the token comes only from `api.token_env` (§ 4).
5. Evidence folder: `<testlog_dir>/<business-group>/Screenshots/<Tên menu trên site hoặc nhóm API>/`.

## 2. Run each case

- Sheet order. Testcase_ID: `python "<LIB>/testcase_id.py" <file.xlsx> "<sheet>" [từ khóa | dòng]`; check the row is the case under test.
- Expected comes from the **SRS/BA**, not current behaviour; a mismatch is a bug.
- Web: act with the chosen driver (§ 3). API: `api.tool` or `curl` per § 4; compare status, headers, body; **never print or store** tokens / passwords. DB check: `SELECT` per `db.query_hint`; no DB info → ask, or leave empty with note "Chưa kiểm tra DB". Test data: `references/conventions.md` **Test data**.
- Fail → evidence with skill **`tester-evidence`** (file name = Testcase_ID).

## 3. Case in the checklist but not in the SRS — NEVER mark N/A on your own

1. Look in the `Note` sheet (whole sheet, images too, read only). Flow found → run it, citing "theo sheet Note" in a Fail/N/A note.
2. Nothing, vague, or contradicts the SRS → ask the user (under `pm-orchestrate`: the PM, who forwards to BA): sheet + Testcase_ID + case name, screen/control, SRS section checked, behaviour seen. Leave the result empty until answered; N/A only when the **user confirms** it does not apply.
3. Write question + answer into Note: `python "<SKILL_DIR>/../tester-testcase/scripts/ghi_note.py" qa.json` (table and `qa.json`: `tester-testcase` `references/note-qa.md`; "Case liên quan" = the Testcase_ID). Next runs find it and never re-ask.

## 4. Write the result — right after each case

```
python "<SKILL_DIR>/scripts/ghi_ket_qua.py" <file.xlsx> "<sheet>" <Testcase_ID> --lan N --ket-qua Pass|Fail|N/A \
  [--ghi-chu …] [--ten-loi …] [--mo-ta …] [--buoc …] [--muc-do …] [--moi-truong K]
```
Never batch until the end of the sheet. The script finds columns by header, edits the XML (images kept), backs up `.bak`, fills Người test (config `tester`) / Ngày test (today), and rejects a note on Pass, Fail / N/A without `--ghi-chu`, bug columns on non-Fail (exit 2). Exit 1 = file open in Excel or case / column not found: fix and re-run.
- `--lan`: 1 on the first run, the next free "Lần" on retest (`retest_prep.py` prints it). `--moi-truong 2` = the second environment group.
- Fail: `--ghi-chu` = short actual vs expected (SRS) + evidence file name; `--ten-loi`, `--mo-ta` (`Lỗi: <thực tế> — Mong đợi (SRS): <đúng>`), `--buoc` (numbered; API: method, URL, body, status); `--muc-do` only when sure. Not sure it is a bug → note starts with `Cần xác nhận:`.
- N/A: `--ghi-chu` = the reason the user confirmed.

## 5. Gather the bug batch

After a feature / sheet (or when the PM asks): `python "<SKILL_DIR>/scripts/gom_bug.py" <file.xlsx> [--slug <feature>] [--source jira:<KEY>]` prints the next `.howl/tester/batches/bug-NN.md` (one row per Fail case not yet in a batch of this checklist; `Cần xác nhận:` cases left out and listed). Review it: cells shown `?` (severity, steps, expected, evidence) need your judgement — severity per `references/conventions.md` § 5 — then re-run with `--apply` and fix the `?` cells in the file. Report the `Cần xác nhận` IDs to the PM (→ BA). Tell the PM the batch path + count per severity; never send it straight to the dev.

## 6. `retest <fix-NN>`

1. `python "<SKILL_DIR>/scripts/retest_prep.py" fix-NN --apply`: reads `.howl/dev/fixes/fix-NN.md` and the bug batch it answers, sets Status `fixed` / `wontdo`, prints the cases to re-run (sheet, row, next "Lần", steps), `wontdo` rows with the reason (not retested), rows the fix does not list (stay `open`: tell the PM) and fix rows missing from the batch (tell the PM).
2. Re-run exactly those cases with the batch steps; write each result with `ghi_ket_qua.py --lan <next>` (§ 4). Level `carefully`: also re-run the High cases of the same H1 group.
3. Right after each case: `retest_prep.py fix-NN --apply --set <ID>=verified` (Pass) or `=reopened` (still Fail: new evidence with the next letter suffix, Actual = the new result).
4. New bugs found during retest → a new batch (§ 5), never inserted into the old one.

## 7. Report after the run

Totals Pass / Fail / N/A / not run (waiting for answers, § 3); open business questions and Q&A written to Note; the bug batch (path, `block` / `major` / `minor`), for retest `verified` / `reopened` / `wontdo` / still `open`; test data left in the application. Suggest skill **`tester-report`** (`--batches` for the acceptance verdict).
