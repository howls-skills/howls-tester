---
name: tester-testcase
description: 'Write blackbox checklist/test case .xlsx from SRS/API spec (happy/normal/carefully) and audit coverage.'
disable-model-invocation: true
argument-hint: write <SRS> [--level happy|normal|carefully] | audit <SRS> <file.xlsx>
---

# Write a checklist / test case from the SRS

`<SKILL_DIR>` = the folder holding this SKILL.md; `references/`, `scripts/`, `assets/` are relative to it. Shared conventions: `<SKILL_DIR>/../tester-run/references/conventions.md` (below: `conventions.md`); `ghi_note.py` and Testcase_ID lookup need the skill **howls-lib** next to it.

Project override: if `.claude/skills/tester-testcase-x-*/SKILL.md` exists, read it first; its rules win over this file (naming rules: pm-evolve (howls-pm) references/constitution.md).

**Blackbox** (`conventions.md`): sources are the original SRS or the BA's `.howl/ba/srs/<slug>.html` (or a legacy `.md` of an older run; including its inline `## Technical notes & Test seams` for M/CRUD features), the API spec, BA decisions in the Note sheet, and for DB-check table / column names the Data model of `.howl/ba/design/<slug>.html` (or legacy `.md`) when present. Missing information → ask (through the PM when `pm-orchestrate` runs: SRS gaps → BA), never guess.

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

- The user says "checklist" → checklist; "test case" → test case; unclear → ask. Turning an existing checklist into a test case: keep every case, only fill column D (and C, E). Step-writing rules: `references/writing-rules.md`.

Goal: from the SRS, produce `<testlog_dir>/<business-group>/` + the file name of § 0 (`Checklist_` or `TestCase_`), exactly the way a tester writes it by hand (layout, wording, standard case sets, priorities), but **complete per the SRS, without duplicates, with verifiable expected results**.

Project config (`project`, `file_prefix`, `testlog_dir`, `tester`, `app_types`, and when present `level`, `db`, `api.spec`) is read from `.howls-tester.json` in the working folder; missing → ask once, then write the file. Schema: `conventions.md` § 1.

Load reference files **progressively by test level** (never preload unused libraries):
- **`happy` (fast-path)**: load **only** `references/build-xlsx.md` (skip `references/bo-case-chuan.md`, `references/test-common.md`, and `references/writing-rules.md` unless editing existing cases). Write directly from SRS `## Acceptance`, `## Interfaces` (screens / endpoints) and DB table names: 1 `Check giao diện` per screen + 1 valid-data success case per control/action/endpoint/allowed status transition + 1 DB check per write operation + 1 main end-to-end flow per process.
- **`normal`**: load `references/bo-case-chuan.md` and `references/writing-rules.md`.
- **`carefully`**: load `references/bo-case-chuan.md`, `references/writing-rules.md` and `references/test-common.md`.

## 0b. Test level (`--level`, default `happy` by risk under `pm-orchestrate` · `normal` standalone · `.howls-tester.json` `level` overrides when set)

| Level | Cases written |
|---|---|
| `happy` | Fast-path (above): 1 `Check giao diện` per screen; 1 valid-data success case per control / action / endpoint and per allowed status transition; 1 DB check on write success; 1 main flow per process. Skip `bo-case-chuan.md` and `test-common.md`. |
| `normal` | `happy` + every standard set §1–§17, §19 per control type in `references/bo-case-chuan.md` (validation, boundaries, verbatim SRS error messages, forbidden Status × Action cells, SRS permissions, DB on failure / Cancel); 1 flow per process branch. |
| `carefully` | `normal` + `references/test-common.md` + often-forgotten group §18 (boundary data, history, cross-screen impact). |

- § numbers are sections of `references/bo-case-chuan.md`. The level changes neither template, wording nor priority; only the number of cases.
- § 3 "write only what the screen has" applies at every level; cases added at a higher level go into their H1 group (`references/writing-rules.md`).

## 1. Read the SRS (and the API spec)

1. PDF: a path with Vietnamese diacritics breaks `pdftotext` → copy to the scratchpad under an ASCII name, then run
   `pdftotext -layout -enc UTF-8 srs.pdf srs.txt`. If tables lose their columns, read the PDF directly with the Read tool (by page).
2. DOCX: unzip `word/document.xml` (zipfile) and take the text; or read the PDF version if there is one.
2b. API spec (`api.spec`: OpenAPI .yaml/.json, Postman collection): read directly; for each endpoint note method, path, path/query parameters, body schema (fields, types, required, length, enum), response codes and error bodies, authentication / permission requirements. SRS and spec disagree → the SRS wins, put the mismatch in "Câu hỏi cho BA".
3. For **each screen** (codes like `XXX.01`, `XXX.02`…) note:
   precondition, user role, access menu; the field table (name, control type, length, default value, required, constraints); every message / toast / popup (copied **verbatim**); the status flow (Nháp → Chờ duyệt → …) and actions allowed in each status; impact on other screens / functions, processing history, permissions.
4. List the SRS points that are **ambiguous or contradictory** (e.g. a rule exists but the button is not shown) → "Câu hỏi cho BA" list, **never guess**. If a BA decision exists (in the Note sheet of the checklist, or the user says so), apply it.
   Format: the 5-column question table of `references/note-qa.md` (load it). Answered questions go to the Note sheet (§ 1b).
5. Priority: **BA decision (Note) > SRS > BA design**. DB tables / columns and endpoints the SRS does not give come from the BA design (`.howl/ba/design/<slug>.html`, Data model / API contract), noted as source "theo design"; not in the design either → write `<bảng>.<cột>` and add it to the "Cần hỏi BA" list. Expected results always follow the SRS, never the running system.

## 1b. Record questions – answers in the Note sheet (mandatory)

Whenever the user answers a document-analysis question, load `references/note-qa.md` (which questions, Note table columns, `qa.json`, `ghi_note.py`) and follow it. Project / module-specific BA decisions go there, never into the skill.

## 2. Split into sheets

- One sheet per **function / screen**: short name (e.g. `Xem DS`, `Thêm ĐX`, `Sửa ĐX`, `Xem ĐX`), with a 3–4 capital-letter code (e.g. `XDS`, `TDX`, `SDX`, `XDX`) → TC IDs `XDS-1`, `XDS-2`…
- Add and edit screens sharing one form → 2 separate sheets: **Thêm** first, **Sửa** copied from Thêm then adjusted (key field Disabled, saved data shown, add "Validate Dữ liệu").
- View screen → its own sheet: "Validate Dữ liệu" + the read-only cases. Popups (data picker, confirmation, return…) are an H1 group in the sheet of the screen that opens them.

## 3. Layout of a sheet: write control by control, following the SRS

The layout is **not fixed**. It follows the **screen description table in the SRS** (columns STT / Tên trường / Kiểu điều khiển):

1. List **every control** of the screen in the SRS STT order (textbox, combobox, date, file, table, each button, each action icon, pagination, popup…). Skip none, including secondary buttons (Thêm mới, Quay lại, Lịch sử xử lý…).
2. For **each control**, create a group `[H1] <Tên control theo SRS>` and write **all** its cases before moving to the next control:
   - the standard set for the control type (`references/bo-case-chuan.md`), e.g. a textbox gets default/placeholder, maxlength, special characters, HTML, whitespace, digits, plus that field's own search/validation;
   - extra cases from `references/test-common.md` for the control type (its "How to use" rules apply);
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

Re-check each screen against: § 0 (columns per document type), § 0b (level), § 3 (one H1 per SRS control in STT order, write only what the screen has), § 3b (Status × Action cells, one flow per process branch), § 3c (API), `references/writing-rules.md` (expected results from the SRS, DB checks, priority, duplicates, spelling), § 1b (every answered question in Note, carried into a `_v<n+1>` file).

## 7. Report back to the user

Reply briefly in Vietnamese:
- Document type (checklist / test case), file path, number of sheets, cases per sheet (High/Medium/Low).
- **Câu hỏi cho BA**: ambiguous / contradictory SRS points, as the question table (§ 1, step 4), naming affected cases in Mô tả thắc mắc.
- **Đã ghi vào sheet Note**: number of questions – answers written / updated, in which file (§ 1b).
- **Cần hỏi BA**: DB tables / columns still `<bảng>.<cột>` (not in the design), with related cases.
- Test level used (`happy` / `normal` / `carefully`) and assumptions made (if any).

## 7b. `audit`: coverage check (does not edit the file)

On `audit <SRS> <file.xlsx>`, load `references/audit.md` (coverage rules, levels, findings format).
