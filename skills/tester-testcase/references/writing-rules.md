# Writing rules (mandatory)

Loaded from SKILL.md § 4, before writing or editing any case.

## Case name (column B)

- Forms: `Kiểm tra <đối tượng> khi <điều kiện>`, `Nhập <dữ liệu> vào <trường>`, `<Hành động> thành công khi …` / `<Hành động> thất bại khi …`.
- Each case checks **one** behaviour. Do not combine "Lưu nháp + Gửi duyệt" in one row.
- No continuation rows without a case name: every row with column F must have column B.

## Columns C, D, E

Per the table in SKILL § 0. A checklist leaves column D empty (DB cases and business-flow cases too; put the needed information into the case name and the expected result). A test case writes full steps for **every** case.

## Expected result (column F)

- Write bullet lines `- `, one point per line.
- Messages / toasts / popup titles are copied **verbatim from the SRS** inside `“ ”`; use the SRS placeholders `<mã>`, `<Tên trường>`, `<n>`.
- The source of the expected result is the **SRS** (and BA decisions), not the actual system behaviour. If the system differs from the SRS, still write per the SRS (SKILL § 1, step 5).
- Must be **verifiable**: never write vague results like "Hiển thị đúng dữ liệu", "Hoạt động bình thường". State the source (DB table/column), format, calculation.
- Keyword search described in the SRS as "tìm theo mã hoặc tên" means **contains** (do not write "từ trái qua phải", do not split "tương đối / chính xác" unless the SRS distinguishes them).
- A maxlength case does not state the field's character count (the tester looks it up in the SRS while testing).
- **Added / edited cases (from a BA decision, an SRS update or a found gap) are never split into a separate section** (no group like "BỔ SUNG THEO SRS", "Theo BA"). Work out which control the case belongs to, then:
  - new case → insert into **that control's H1 group**, at the logical position within the group;
  - existing case that is wrong / incomplete → **edit that row directly**, do not add a duplicate row;
  - case spanning several controls → put it under the control that triggers the behaviour (e.g. combined search → the Tìm kiếm button);
  - SRS point that belongs to no control → the "Kết quả mong đợi chung của màn hình" group.

## DB check (mandatory for every action that changes data)

- Every control that changes data has a DB-check case in its own H1 group. Examples: Lưu / Lưu nháp / Gửi duyệt / Phê duyệt / Trả lại / Thu hồi buttons, the Xoá icon, Import, file Upload, confirmation popups.
- Case name: `Kiểm tra dữ liệu lưu trong DB khi <hành động> thành công` (and `… khi <hành động> thất bại / Hủy`).
- Test case: column D has the action steps then the query step, e.g. `… 4. Nhấn [Lưu nháp]  5. Truy vấn bảng <bảng> theo <mã/khoá>`. Checklist: no steps, the table name goes into the expected result.
- Column F lists exactly what must be true:
  - the new / updated record exists, **each column's value matches the entered data** (trimmed, correct date/number format, HTML stored as text, not executed);
  - system columns: status, created/updated by, created/updated date, approved by/date… per the SRS;
  - **related tables**: child tables (e.g. the list of residential areas of a batch), attachment table, processing-history table, status / title history tables;
  - delete: hard or soft delete (delete flag) per the SRS, related-table data handled correctly;
  - failure / Cancel / closing the popup: **DB unchanged**, no junk records.
- **Data-display cases** (list screens, view screens, "Validate Dữ liệu", data in grids / popups / history): the expected result is exactly `- Hiển thị đúng dữ liệu (DB bổ sung sau khi test)`. **Do not** name tables / columns (e.g. never `Hiển thị đúng CA_ACTIVITY.PURPOSE (giữ xuống dòng)`). If the SRS has its own display rule (dd/mm/yyyy format, a calculation, what to show when empty), add one `- ` line stating that rule, without a column name.
- Table / column names are used only in **Kiểm tra dữ liệu lưu trong DB** cases (data-changing actions). Unknown table / column → write `<bảng>.<cột>` and add it to the "Cần hỏi BA" list. Never drop the case.
- Priority: High.

## Priority (column I), mandatory for every case

- `High`: business logic, main flow, field validation, status, permissions, error messages.
- `Medium`: Check giao diện, the common text set, popup layout, secondary processing history.
- `Low`: closing a form, pagination, page navigation.

## No duplicates

Before adding a case, check the same sheet for a case with the same expected result. Several cases with one result (e.g. 4 cases all giving "Mã Disabled") → merge into 1.

## Spelling

"sắp xếp", "đầy đủ", "Trạng thái", "bổ sung".
