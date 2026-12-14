---
name: tester-evidence
description: 'Save red-boxed web bug screenshots or redacted API request/response evidence named by Testcase_ID.'
disable-model-invocation: true
---

# Bug evidence: red-boxed screenshot (web) / request + response (API)

`<SKILL_DIR>` = the folder holding this SKILL.md; `scripts/` is relative to it. Shared conventions: `<SKILL_DIR>/../tester-run/references/conventions.md` (below: `conventions.md`); Testcase_ID lookup needs the skill **howls-lib** next to it.

Project override: if `.claude/skills/tester-evidence-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

Every bug found while testing must have evidence. Web: an image with a **red box** around the failing information + a **red text note** describing the bug, right next to the box. API: a request + response file (§ 3b).

Root folder `testlog_dir` and the browser driver `browser` come from `.howls-tester.json` in the working directory (schema: `conventions.md` § 1; driver: § 3).

## 1. Location and file name

- Folder: `<testlog_dir>/<business-group>/Screenshots/<Tên menu trên site hoặc nhóm API>/` — web: folder name equals the **menu name** shown on the site; API: the resource group name (sheet name). Create the folder at the start of the test session.
- File name (image or API evidence) = **Testcase_ID** (column A) of the failing case in the sheet under test, **never** BUG-01, BUG-02… E.g. testing sheet "Xem DS", case `XDS-12` fails → `XDS-12.png`.
- One bug needs several images → add a letter suffix in step order: `XDS-12a.png`, `XDS-12b.png`, `XDS-12c.png` (then no unsuffixed `XDS-12.png`).
- Keep the ID exactly as shown in the checklist (prefix in cell F2 of the sheet + `-` + number); never turn `-` into `_`.
- Look the ID up with `python "<SKILL_DIR>/../howls-lib/scripts/testcase_id.py" <file.xlsx> "<sheet>" [từ khóa]` (`conventions.md` § 2), never from the cell.
- Several cases with the same root cause → each Fail case still gets its own image under its own ID.
- Always absolute paths, `/` separators.

## 2. Capture (preferred)

Reproduce the bug on the page and keep the failing state (toasts/messages vanish fast → capture right after the action). Then follow the branch of the driver in use.

### Orca

1. Get the box of the failing element in CSS pixels:
   ```
   orca eval --page <id> --expression "JSON.stringify((r=>({x:r.x,y:r.y,w:r.width,h:r.height}))(document.querySelector('<css>').getBoundingClientRect()))" --json
   ```
   A block element (`<p>`, `<div>`) is as wide as its container: to box only its text, measure a Range instead — `(()=>{const g=document.createRange();g.selectNodeContents(document.querySelector('<css>'));const r=g.getBoundingClientRect();return JSON.stringify({x:r.x,y:r.y,w:r.width,h:r.height})})()`.
   Element outside the viewport → `orca scrollintoview --page <id> --element @eN` first, then measure. No usable CSS selector → `orca screenshot --page <id> --annotate` labels the refs on the image to help estimate the box.
2. `orca screenshot --page <id>` → copy the printed file to `<folder>/<Testcase_ID>.png` (§ 1).
3. Draw the red box + red note:
   ```
   python "<SKILL_DIR>/scripts/annotate_image.py" <Testcase_ID>.png <Testcase_ID>.png --mark "x,y,w,h|<ghi chú>" [--mark ...]
   ```
   Coordinates match because Orca's image is in CSS pixels. With `orca full-screenshot` add `window.scrollX` / `window.scrollY` to `x` / `y`.
4. `Read` the image to verify: box on the failing area, note readable, bug content not hidden. Wrong → adjust the box and redo (overwrite).

### Playwright (overlay in the browser)

1. Toasts that vanish fast → combine action + capture in one `browser_run_code_unsafe` call.
2. Find the area to box with `browser_snapshot` → pick a Playwright selector (`text=...`, `role=button[name="Lưu"]`, css, `xpath=...`).
3. Read `<SKILL_DIR>/scripts/annotate_overlay.js`, copy the function into the `code` parameter of `mcp__playwright__browser_run_code_unsafe`, edit only the **CẤU HÌNH** block:
   - `OUT`: image path, file name = Testcase_ID (§ 1).
   - `MARKS`: one element per failing area `{ selector, note }`, or `{ box: {x,y,width,height}, note }` when no selector works.
   - `FULL_PAGE: true` when the bug is outside the viewport (e.g. a long grid).
   The script scrolls to the area, draws the red box + red note (several areas are numbered (1), (2)…), captures, then **removes the overlay** so later test actions are unaffected.
4. `Read` the image to verify: box on the failing area, note readable, bug content not hidden. Wrong → adjust selector/`box` and capture again (overwrite).

## 3. Existing screenshot (no red box yet)

```
python "<SKILL_DIR>/scripts/annotate_image.py" <ảnh gốc> <ảnh ra> --mark "x,y,rộng,cao|Ghi chú lỗi" [--mark ...]
```
Coordinates are image pixels (view the image with `Read` to estimate). Output equal to input overwrites it. Needs Pillow.

## 3b. API bug evidence (request + response)

API case Fail → save the response with `curl -sS -i … > <tmp>/resp.txt` (token from `api.token_env`, never echoed), then:

```
python "<SKILL_DIR>/scripts/api_evidence.py" "<folder>/<Testcase_ID>.txt" --ten "<Tên case>" \
  --loi "<thực tế>" --mong-doi "<kết quả đúng theo SRS>" --request "<METHOD> <URL đầy đủ>" \
  [-H "<Header: giá trị>" ...] [--body-file body.json] --response <tmp>/resp.txt
```
- Same naming / `a/b/c` suffix rules as images (a bug needing 2 requests: `ADH-3a.txt`, `ADH-3b.txt`); an existing file is never overwritten without `--ghi-de` (exit 1).
- The script writes the § 3b layout (title, `Lỗi: … — Mong đợi (SRS): …`, time, request, last response block), masks with `***` the `Authorization` / `Cookie` / API-key headers, secret query params / JSON or form fields, Bearer / Basic values and JWTs, drops `Set-Cookie`, pretty-prints JSON and cuts bodies over 200 lines (`--max-dong`).
- `Read` the file back: the lines proving the bug must still be there (cut body → keep the proving part by hand, mark `… (rút gọn)`); no secret left. Delete `<tmp>/resp.txt`.

## 4. Boxing and note rules

- Box **exactly the failing information** (input field, message/toast, grid cell, button, data column) — never the whole page or form.
- Bug spans several places (e.g. entered in a form, wrong in the grid) → box each place, one note each.
- Short Vietnamese note in the template `Lỗi: <thực tế> — Mong đợi (SRS): <kết quả đúng>`. The expected part follows the SRS/BA (the SRS is the standard, not system behaviour).
- Not sure it is a bug (needs BA confirmation) → the note starts with `Cần xác nhận:` instead of `Lỗi:`.
- Never expose passwords/tokens on the image; if present, box around them and cover them with an empty `box` before sending.

## 5. After capturing

- Write the evidence file name (= Testcase_ID) into the note of the Fail case (never the Mã Bug column: `conventions.md` § 2).
- The evidence path (several files separated by `, `) goes into the **Evidence path** column of the bug row in batch `.howl/tester/batches/bug-NN.md` (`conventions.md` § 5). Skill `tester-report` attaches images / evidence files by Testcase_ID when it builds the report.
