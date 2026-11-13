---
name: tester-evidence
description: Tester role — saves bug evidence during blackbox testing. Web (Orca browser or Playwright) — a screenshot with a red box around the failing area + a red text note right on the image; API — request + response (HTTP status, headers with auth masked, body) saved to a .txt/.json file. Files are named after the failing case's Testcase_ID (e.g. XDS-12.png, XDS-12a/b/c.png, ADH-3.txt) and stored in the Screenshots folder of the site menu / API group; the path goes into the Evidence path column of the bug batch. Use while running a checklist/test case (tester-run) when a case fails or still fails on retest, when the user says "chụp ảnh lỗi", "chụp bug", "khoanh đỏ lỗi", "đánh dấu lỗi lên ảnh", "lưu bằng chứng lỗi API", "lưu response lỗi", or needs a red box / note added to an existing bug screenshot. Not for: root-cause diagnosis or server logs (dev-bugfix), post-deploy incidents (devops-monitor).
---

# Bug evidence: red-boxed screenshot (web) / request + response (API)

`<SKILL_DIR>` = the folder holding this SKILL.md; `references/`, `scripts/`, `assets/` are relative to it. The skill is self-contained and needs no plugin folder.

Project override: if `.claude/skills/tester-evidence-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

Every bug found while testing must have evidence. Web: an image with a **red box** around the failing information + a **red text note** describing the bug, right next to the box. API: a request + response file (§ 3b).

Root folder `testlog_dir` and the browser driver `browser` come from `.howls-tester.json` in the working directory (schema: `references/conventions.md` § 1; driver: § 3).

## 1. Location and file name

- Folder: `<testlog_dir>/<business-group>/Screenshots/<Tên menu trên site hoặc nhóm API>/` — web: folder name equals the **menu name** shown on the site; API: the resource group name (sheet name) (e.g. `<testlog_dir>/6. Văn hóa - xã hội/Screenshots/Duyệt khu dân cư văn hóa/`). Create the folder at the start of the test session.
- File name (image or API evidence) = **Testcase_ID** (column A) of the failing case in the sheet under test, **never** BUG-01, BUG-02… E.g. testing sheet "Xem DS", case `XDS-12` fails → `XDS-12.png`.
- One bug needs several images → add a letter suffix in step order: `XDS-12a.png`, `XDS-12b.png`, `XDS-12c.png` (then no unsuffixed `XDS-12.png`).
- Keep the ID exactly as shown in the checklist (prefix in cell F2 of the sheet + `-` + number); never turn `-` into `_`.
- Column A is a formula, so its value cannot be read directly → look up the ID with the script:
  ```
  python "<SKILL_DIR>/scripts/testcase_id.py" <checklist.xlsx> "<Tên sheet>" ["từ khóa tên case" | số dòng]
  ```
  Prints `dòng <n>  <Testcase_ID>  <Tên test case>`. Check it is the row of the case under test before naming.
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

API case Fail → save `<Testcase_ID>.txt` (or `.json`) in the same folder, same naming / `a/b/c` suffix rules as images (e.g. a bug needing 2 requests: `ADH-3a.txt`, `ADH-3b.txt`). Content:

```
# <Testcase_ID> — <Tên case>
Lỗi: <thực tế> — Mong đợi (SRS): <kết quả đúng>
Thời điểm: <yyyy-mm-dd hh:mm:ss>

## Request
<METHOD> <URL đầy đủ>
<header, trừ xác thực>
Authorization: ***

<body>

## Response
HTTP <mã> <mô tả>
<header (bỏ Set-Cookie)>

<body (JSON format đẹp nếu được)>
```

- Mask every sensitive value with `***`: headers `Authorization`, `Cookie`, `Set-Cookie`, API keys, passwords / tokens in the body or query.
- `curl -sS -i` gives the status line + headers + body of the response; write the file with the Write tool (never `echo` a token to the screen).
- Body too large (> ~200 lines): keep the part proving the bug, write `… (rút gọn)`.

## 4. Boxing and note rules

- Box **exactly the failing information** (input field, message/toast, grid cell, button, data column) — never the whole page or form.
- Bug spans several places (e.g. entered in a form, wrong in the grid) → box each place, one note each.
- Short Vietnamese note in the template `Lỗi: <thực tế> — Mong đợi (SRS): <kết quả đúng>`. The expected part follows the SRS/BA (the SRS is the standard, not system behaviour).
- Not sure it is a bug (needs BA confirmation) → the note starts with `Cần xác nhận:` instead of `Lỗi:`.
- Never expose passwords/tokens on the image; if present, box around them and cover them with an empty `box` before sending.

## 5. After capturing

- Write the evidence file name (= Testcase_ID) into the note of the Fail case. **Never fill the Mã bug column** — the user fills it by hand.
- The evidence path (several files separated by `, `) goes into the **Evidence path** column of the bug row in batch `.howl/tester/batches/bug-NN.md` (`references/conventions.md` § 5). Skill `tester-report` attaches images / evidence files by Testcase_ID when it builds the report.
