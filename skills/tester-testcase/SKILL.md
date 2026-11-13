---
name: tester-testcase
description: Tester role — writes a blackbox checklist OR test case workbook (.xlsx) for a web app and/or API from an SRS (the original or `.howl/ba/srs/<slug>.md` from the BA) and/or an API spec (OpenAPI, Postman), on a fixed template, at test level `happy` / `normal` / `carefully` (default `level` in .howls-tester.json, else `normal`), never reading source code; `audit` lists SRS lines that have no case. Use when the user or PM asks "viết checklist", "viết test case", "tạo checklist từ SRS", "viết checklist API", "bổ sung checklist cho màn hình …", "kiểm tra độ phủ test case", or hands over an SRS (.pdf/.docx/.md) / API spec; also when the user answers document-analysis questions asked earlier — records question + answer in the Note sheet. Commands `write <SRS> [--level happy|normal|carefully]` · `audit <SRS> <file.xlsx>`. Not for unit tests (dev-implement), writing / editing the SRS or design (ba-srs, ba-design), running tests (tester-run).
argument-hint: write <SRS> [--level happy|normal|carefully] | audit <SRS> <file.xlsx>
---

# Write a checklist / test case from the SRS

`<SKILL_DIR>` = the folder holding this SKILL.md; `references/`, `scripts/`, `assets/` are relative to it. The skill is self-contained, no plugin folder needed.

Project override: if `.claude/skills/tester-testcase-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

**Blackbox**: the only sources are documents — the original SRS or the BA's SRS `.howl/ba/srs/<slug>.md`, the API spec, BA decisions in the Note sheet; table / column names for DB-check cases come from the Data model section of the BA design `.howl/ba/design/<slug>.md`. **Never read source code.** Missing information → ask (through the PM when `pm-orchestrate` runs: SRS gaps → BA), never guess.

**App type** per `app_types` in the config: `web` → write per screen / control (§ 1–3b); `api` → write per endpoint (§ 3c); a project with both → web sheets and API sheets in one file or separate files, ask the user if unclear. The common rules (Note, writing rules, DB checks, priority, building the file) apply to both.

## 0. Choose the document type

SRS analysis, sheet split, per-control layout, business logic, case sets, DB checks are **the same** for both types. Only the way each case is written differs:

| | Checklist | Test case |
|---|---|---|
| Column D "Các bước thực hiện" | **Empty**, no steps | **Mandatory** for every case: numbered steps leading to the result |
| Column C | Test data / sub-condition (e.g. a special-character string, "Đã chọn khu dân cư") | The case's own precondition (e.g. "Tồn tại hồ sơ trạng thái Nháp") |
| Column E "Test Data" | Empty | Concrete data used in the steps |
| File name | `<file_prefix>Checklist_<TenChucNang>.xlsx` | `<file_prefix>TestCase_<TenChucNang>.xlsx` |
| `mode` in the JSON spec | `"checklist"` | `"testcase"` |

- The user says "checklist" → checklist; "test case" → test case; unclear → ask. Turning an existing checklist into a test case: keep every case, only fill column D (and C, E).

**Writing steps (test case mode only):**
- Number `1.`, `2.`, `3.`…; **one action** per step; start with a verb: Truy cập, Chọn, Nhập, Nhấn, Tích chọn, Tải lên, Kiểm tra.
- (Web) Step 1 is always how to **reach the screen / state under test** (e.g. `1. Truy cập menu Văn hóa - Xã hội › Khu dân cư văn hóa › Đề xuất khu dân cư văn hóa`). The next case in the same group with the same starting point still writes it in full, never "như case trên".
- Name controls exactly as the SRS does, in square brackets: `Nhấn nút [Gửi duyệt]`, `Nhập [Tên đợt đề xuất]`, `Chọn [Trạng thái] = Nháp`. Concrete data goes in the step or in column E: `2. Nhập [Từ khóa] = "dot"`.
- The last step is the action that causes the result (Nhấn Lưu / Tìm kiếm / Xác nhận), or a check step (`Kiểm tra danh sách`, `Truy vấn bảng <bảng> theo <mã>`). Cases with different roles put the role at the start of the step: `1. CV: …`, `4. TP: …`.
- The expected result (F) is the result **after the last step**. A check at a middle step is written `Bước 2: …` in F.
- (API) Steps give method + URL (`{base_url}/orders/{id}`), headers (`Authorization: Bearer <token>`, never a real token), body; the last step is `Gửi request`, then `Kiểm tra response` / `Truy vấn bảng <bảng> theo <khoá>`. E.g. `1. Gửi POST {base_url}/orders, header Authorization: Bearer <token>, body ở cột E`, `2. Kiểm tra response`.

- Example (one case) — Checklist: B `Kiểm tra gửi duyệt khi hồ sơ chưa có khu dân cư` · F `- Hiển thị thông báo “Hồ sơ phải có ít nhất một khu dân cư trước khi gửi duyệt.”`
  Test case: C `Tồn tại hồ sơ trạng thái Nháp chưa có khu dân cư` · D `1. Truy cập menu … › Đề xuất khu dân cư văn hóa`, `2. Tìm hồ sơ ở tiền điều kiện`, `3. Nhấn icon [Gửi duyệt] trên dòng hồ sơ` · F as above.

Goal: from the SRS, produce `<testlog_dir>/<business-group>/<file_prefix>Checklist_<TenChucNang>.xlsx` exactly the way a tester writes it by hand (layout, wording, standard case sets, priorities), but **complete per the SRS, without duplicates, with verifiable expected results**.

Project config (`project`, `file_prefix`, `testlog_dir`, `tester`, `app_types`, and when present `level`, `db`, `api.spec`) is read from `.howls-tester.json` in the working folder; missing → ask once, then write the file. Schema: `references/conventions.md` § 1.

Resources in the skill:
- `references/bo-case-chuan.md` — the **standard case sets** that must be used. Read before writing.
- `references/test-common.md` — the **shared case library** (summary of the user's `assets/TEST_common.xlsx`): extra cases per control type (form, date, number, email, dropdown, checkbox, textarea, grid, upload/import, search, Thêm/Sửa/Xem/Xoá/Làm mới buttons, permissions, password). Read to add cases after taking the standard set.
- `scripts/build_checklist.py` — builds the xlsx from a JSON spec. **The tester's fixed template is embedded in the script** (described in `references/template.md`), no external template file.
- `scripts/ghi_note.py` — writes **document-analysis questions + the user's answers** into the Note sheet of the checklist / test case (§ 1b). Edits the XML directly, so no images or old notes are lost.

## 0b. Test level (`--level`, default `level` in `.howls-tester.json`, else `normal`)

| Level | Cases written |
|---|---|
| `happy` | §1 "Check giao diện"; each control / button / endpoint only the **success case with valid data** (§2 "Nhập đầy đủ hợp lệ", successful confirmation in §14–§16, §19 "dữ liệu hợp lệ"); 1 case per allowed status transition; DB check on success; screen in a process: 1 main flow (layer 3). |
| `normal` | `happy` + every standard set §1–§17, §19 per control type (validation, boundaries, verbatim SRS error messages, forbidden cells of the Status × Action matrix, permissions the SRS has, DB on failure / Cancel); 1 flow per process branch. |
| `carefully` | `normal` + the `references/test-common.md` library + the often-forgotten group §18 (boundary data, history, cross-screen impact). |

- § numbers are sections of `references/bo-case-chuan.md`. The level changes neither template, wording nor priority; only the number of cases.
- Every "write only what the screen has" rule (§ 3) applies at every level.
- Adding cases to an existing file at a higher level: insert into the right H1 group (`references/writing-rules.md`), never a separate section.

## 1. Read the SRS (and the API spec)

1. PDF: a path with Vietnamese diacritics breaks `pdftotext` → copy to the scratchpad under an ASCII name, then run
   `pdftotext -layout -enc UTF-8 srs.pdf srs.txt`. If tables lose their columns, read the PDF directly with the Read tool (by page).
2. DOCX: unzip `word/document.xml` (zipfile) and take the text; or read the PDF version if there is one.
2b. API spec (`api.spec`: OpenAPI .yaml/.json, Postman collection): read directly; for each endpoint note method, path, path/query parameters, body schema (fields, types, required, length, enum), response codes and error bodies, authentication / permission requirements. SRS and spec disagree → the SRS wins, put the mismatch in "Câu hỏi cho BA".
3. For **each screen** (codes like `XXX.01`, `XXX.02`…) note:
   precondition, user role, access menu; the field table (name, control type, length, default value, required, constraints); every message / toast / popup (copied **verbatim**); the status flow (Nháp → Chờ duyệt → …) and actions allowed in each status; impact on other screens / functions, processing history, permissions.
4. List the SRS points that are **ambiguous or contradictory** (e.g. a rule exists but the button is not shown) → "Câu hỏi cho BA" list, **never guess**. If a BA decision exists (in the Note sheet of the checklist, or the user says so), apply it.
   **Question format (mandatory):** a **table** with 5 columns:

   | STT | Chức năng | Mô tả thắc mắc | Hệ thống hiện tại | Đề xuất |
   |---|---|---|---|---|
   | 1 | Khu dân cư văn hóa > Phê duyệt khu dân cư văn hóa > Xem danh sách (SRS KDCVH.04, tr. 12) | Danh sách sắp xếp theo tiêu chí nào? SRS không ghi. | Đang xếp theo Tên A→Z | Mới nhất lên đầu (theo Ngày gửi giảm dần) |

   - **STT**: continuous numbering so the user can answer by number.
   - **Chức năng**: path `Menu cha > Menu chức năng > Màn hình / chức năng con`, plus the control if needed (e.g. `… > Thêm mới > trường Mã đăng ký`). **Always append the SRS section and page number** in parentheses at the end (e.g. `(SRS II.2.5.1.6, tr. 150–153)`) so the reader opens the right page. .docx SRS: take the real page number (Word COM on Windows: `Paragraph.Range.Information(3)` on heading lines; or export to PDF with `soffice --headless --convert-to pdf` and look the page up), never estimate.
   - **Mô tả thắc mắc**: ask precisely what is unclear / contradictory in the SRS; quote or restate the SRS sentence (which row of the field table, which point) so the reader knows where it is.
   - **Hệ thống hiện tại**: behaviour seen on the running app (if looked at); otherwise **leave empty**.
   - **Đề xuất**: what you want, or the reading the BA must confirm.
   Unanswered questions stay in the "Câu hỏi đang chờ" table when repeated, STT unchanged. Questions the user **has answered** are written, question and answer, into the **Note sheet** of the file (§ 1b).
5. **No code reading, the SRS is the reference.** Priority: **BA decision (Note) > SRS > BA design**. DB tables / columns and endpoints the SRS does not give come from the BA design (`.howl/ba/design/<slug>.md`, Data model / API contract), noted as source "theo design"; not in the design either → write `<bảng>.<cột>` and add it to the "Cần hỏi BA" list. Expected results always follow the SRS, never the running system.

## 1b. Record questions – answers in the Note sheet (mandatory)

Whenever the user answers a document-analysis question, load `references/note-qa.md` (which questions, Note table columns, `qa.json`, `ghi_note.py`) and follow it.

## 2. Split into sheets

- One sheet per **function / screen**: short name (e.g. `Xem DS`, `Thêm ĐX`, `Sửa ĐX`, `Xem ĐX`), with a 3–4 capital-letter code (e.g. `XDS`, `TDX`, `SDX`, `XDX`) → TC IDs `XDS-1`, `XDS-2`…
- Add and edit screens sharing one form → 2 separate sheets: **Thêm** first, **Sửa** copied from Thêm then adjusted (key field Disabled, saved data shown, add "Validate Dữ liệu").
- View screen → its own sheet: "Validate Dữ liệu" + the read-only cases. Popups (data picker, confirmation, return…) are an H1 group in the sheet of the screen that opens them.

## 3. Layout of a sheet: write control by control, following the SRS

The layout is **not fixed**. It follows the **screen description table in the SRS** (columns STT / Tên trường / Kiểu điều khiển):

1. List **every control** of the screen in the SRS STT order (textbox, combobox, date, file, table, each button, each action icon, pagination, popup…). Skip none, including secondary buttons (Thêm mới, Quay lại, Lịch sử xử lý…).
2. For **each control**, create a group `[H1] <Tên control theo SRS>` and write **all** its cases before moving to the next control:
   - the standard set for the control type (`references/bo-case-chuan.md`), e.g. a textbox gets default/placeholder, maxlength, special characters, HTML, whitespace, digits, plus that field's own search/validation;
   - extra cases from `references/test-common.md` in the section for the control type (e.g. number field, email, dropdown from a catalogue, renamed file extension, search with Enter / `%`). Take only cases that fit the control's SRS constraints, rewrite them in checklist style, no overlap with the standard set;
   - every constraint, message and display condition the SRS gives on that control's row;
   - success/failure and the confirmation popup (Xác nhận/Đóng) of that control.
   Use `[H2]` to split inside one control (e.g. a "Kiểm tra hiển thị dữ liệu" group in the list table, a popup group under the Gửi duyệt button).
3. **Never lump several controls** into one group like "Các trường text: A, B, C" or "Validate chung". Each control carries its own cases.

Sheet skeleton:

```
Tiền điều kiện                 (row 11, content in column C)
Check giao diện                (first case, Medium)
[H1] <Control STT 1>           → all cases of control 1
[H1] <Control STT 2>           → all cases of control 2
...                            (exact SRS STT order)
[H1] <Control STT n>
[H1] Kết quả mong đợi chung của màn hình   (points of the SRS "Kết quả mong đợi" section that belong to no control, e.g. combined filters, actions per status)
[H1] Phân quyền / Lịch sử xử lý / Ảnh hưởng liên màn hình   (if the SRS has them)
```

Example: a list screen whose SRS has 1 Từ khóa, 2 Năm, 3 Tháng, 4 Trạng thái, 5 Tìm kiếm, 6 Thêm mới, 7 Bảng, 8 Sửa, 9 Gửi duyệt, 10 Xóa, 11 Phân trang → the sheet has 11 H1 groups in this order. The "tìm kiếm kết hợp nhiều bộ lọc" case goes in the **Tìm kiếm** button group (control 5). H1 = group heading (blue fill), H2 = sub-group (orange fill). Heading rows have **no** expected result, so they get no ID.

**General principle: write only what the screen has.** Every standard set, group and business layer below applies only when the screen **really has** that control or function in the SRS. No group or case for a function the screen lacks (no status → no per-status actions; no processing history → no History group; no attachment → no file set).

## 3b. Business logic: find what the screen has, then write

Before writing, read the "Quy trình nghiệp vụ" section (steps B0x, actors) and the screen description. Work out which steps the screen **takes part in** and which business rules it has. Then write only the layers that apply:

| Layer | Only when the screen has | Where |
|---|---|---|
| 1. Rule tied to one control (e.g. submitting needs ≥ 1 residential area; the popup shows only areas not in another batch; an approved record cannot be deleted) | A business constraint on that control in the SRS | In that control's own H1 group |
| 2. Screen-wide rule (actions change with status, data per role, default sort) | Statuses / several roles / a common rule | Group "Kết quả mong đợi chung của màn hình" |
| 3. Cross-screen, cross-role flow (e.g. create → submit → return → resubmit → approve → revoke) | The screen is a step of a business process **and** its action changes data on another screen | Group "Ảnh hưởng liên màn hình" of the screen causing the action. A separate "Luồng nghiệp vụ" sheet only when asked to write a checklist for a **whole process** spanning several screens |

Per layer (when it applies):
- **Layer 2, screen with statuses:** build the *Status × Action* matrix from the SRS, only with statuses and actions **present on this screen**. Each allowed cell gets 1 success case (correct transition). Each forbidden cell gets 1 "not shown / blocked" case. The matrix is only a coverage check, never copied into the file. Cases still sit in the action control's group.
- **Layer 3:** each case is one path. Test case: column D gives steps with roles (e.g. "1. CV: … 2. TP: …"). Checklist: the case name states the path (e.g. "Luồng tạo → gửi duyệt → trả lại → gửi lại → phê duyệt"). The expected result checks data on **every affected screen** (status, title, history, statistics). Each process branch the screen takes part in (approve / return / revoke…) has at least 1 flow.
- A business rule the SRS leaves unclear (e.g. can a revoked area be proposed again) → "Câu hỏi cho BA", never write a result yourself.

## 3c. API apps: write endpoint by endpoint

- One sheet per **resource group** (resource / OpenAPI tag / Postman folder), short name + code as in § 2 (e.g. sheet `API Đơn hàng`, code `ADH`).
- In the sheet, one group `[H1] <METHOD> <path>` per **endpoint** (e.g. `[H1] POST /orders`), in spec / SRS order; finish an endpoint's cases before the next. `[H2]` may split (e.g. "Validate body", "Xác thực – phân quyền").
- Cases come from the standard set **§ 19 of `references/bo-case-chuan.md`**, only those the endpoint really has; plus every field constraint in the SRS / spec.
- The expected result states the **HTTP code** + body content (fields, values, verbatim SRS message); never a vague "trả về thành công".
- An endpoint that changes data → DB-check case (§ 4), like a web control.
- Precondition (row 11): base URL, how to get the token, the account role used for calls.

## 4. Writing rules (mandatory)

Before writing or editing cases, load `references/writing-rules.md`: case names, columns C/D/E, expected results, where added cases go, DB checks, data-display wording, priority, duplicates, spelling.

## 5. Build the Excel file

To produce or regenerate the xlsx, load `references/build-xlsx.md` (`spec.json`, test case keys, `"qa"`, running `build_checklist.py`, no overwrite). Template: `references/template.md`.

## 6. Self-check before delivery

Against each screen in the SRS:
- [ ] Number of control H1 groups = number of STT rows in the screen table, same order.
- [ ] Each control has the full standard set for its control type, and every constraint on its row.
- [ ] Each button / action icon has its own H1 group; each popup has show + confirm + cancel cases.
- [ ] Every SRS message appears verbatim in at least 1 case; every status transition and every "only shown in status …" rule has a case.
- [ ] Permission, cross-screen impact and processing-history groups **exist only when the screen has** that function; no group/case for a function the screen lacks.
- [ ] (Screen with statuses) every cell of the Status × Action matrix has a case; (screen in a process) each process branch it takes part in has at least 1 flow.
- [ ] Every data-changing control has DB-check cases (on success and on failure / Cancel).
- [ ] No expected result taken from system behaviour instead of the SRS; no case based on reading code.
- [ ] The case set matches the chosen level (§ 0b): `happy` has no validation cases, `carefully` has all the extras.
- [ ] No case missing priority or name, no duplicate results. Checklist: column D empty in every case. Test case: every case has numbered steps; web: step 1 is the path to the screen; API: method, URL, header, body present.
- [ ] (API) Each endpoint in the spec / SRS has its own H1 group with authentication, permission, validation, not-found cases and a DB check when it changes data.
- [ ] Every answered document-analysis question is in the Note sheet (question + answer + related cases); a regenerated / `_v<n+1>` file keeps all questions of the old version.

## 7. Report back to the user

Reply briefly in Vietnamese:
- Document type (checklist / test case), file path, number of sheets, cases per sheet (High/Medium/Low).
- **Câu hỏi cho BA**: ambiguous / contradictory SRS points, as the **5-column table** in § 1, step 4 (STT | Chức năng | Mô tả thắc mắc | Hệ thống hiện tại | Đề xuất), naming affected cases in Mô tả thắc mắc.
- **Đã ghi vào sheet Note**: number of questions – answers written / updated, in which file (§ 1b).
- **Cần hỏi BA**: DB tables / columns still `<bảng>.<cột>` (not in the design), with related cases.
- Test level used (`happy` / `normal` / `carefully`) and assumptions made (if any).

## 7b. `audit`: coverage check (does not edit the file)

On `audit <SRS> <file.xlsx>`, load `references/audit.md` (coverage rules, levels, findings format).

## 8. Where to change what

| To add / change | File (in the plugin) |
|---|---|
| Process, SRS analysis, test level, sheet split, layout, self-check, report | `skills/tester-testcase/SKILL.md`, matching section |
| Writing rules, building the xlsx, audit; standard case set per control type | `skills/tester-testcase/references/` `writing-rules.md`, `build-xlsx.md`, `audit.md`; `bo-case-chuan.md` |
| Shared sample cases (new `TEST_common.xlsx`) | overwrite `skills/tester-testcase/assets/TEST_common.xlsx`, update `references/test-common.md` |
| Excel template (columns, formulas, formatting) | `scripts/build_checklist.py` (`TEMPLATE_B64` and formulas) + `references/template.md`, both must match |
| Note sheet Q&A table | `references/note-qa.md` + `scripts/ghi_note.py` (`COLS`, `TITLE`), both must match; then `python tests/smoke_test.py --sync` (copies `ghi_note.py` into tester-run) |
| Project config, xlsx rules, opening the browser | edit `shared/conventions.md`, then `python tests/smoke_test.py --sync` copies it into each skill; never edit the copy `references/conventions.md` |

Project / module-specific BA decisions (not general rules) **never** go into the skill: write them in the Note sheet of that checklist (§ 1b).
