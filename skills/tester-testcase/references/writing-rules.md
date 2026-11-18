# Writing rules (mandatory)

Loaded from SKILL.md § 4, before writing or editing any case.

## Case name (column B)

- Forms: `Kiểm tra <đối tượng> khi <điều kiện>`, `Nhập <dữ liệu> vào <trường>`, `<Hành động> thành công khi …` / `<Hành động> thất bại khi …`.
- Each case checks **one** behaviour. Do not combine "Lưu nháp + Gửi duyệt" in one row.
- No continuation rows without a case name: every row with column F must have column B.

## Columns C, D, E

Per the table in SKILL § 0. A checklist leaves column D empty (DB cases and business-flow cases too; put the needed information into the case name and the expected result). A test case writes full steps for **every** case.

Steps (column D, test case mode):
- Number `1.`, `2.`, `3.`…; **one action** per step; start with a verb: Truy cập, Chọn, Nhập, Nhấn, Tích chọn, Tải lên, Kiểm tra.
- (Web) Step 1 is always how to **reach the screen / state under test** (e.g. `1. Truy cập menu Văn hóa - Xã hội › Khu dân cư văn hóa › Đề xuất khu dân cư văn hóa`). The next case in the same group with the same starting point still writes it in full, never "như case trên".
- Name controls exactly as the SRS does, in square brackets: `Nhấn nút [Gửi duyệt]`, `Nhập [Tên đợt đề xuất]`, `Chọn [Trạng thái] = Nháp`. Concrete data goes in the step or in column E: `2. Nhập [Từ khóa] = "dot"`.
- The last step is the action that causes the result (Nhấn Lưu / Tìm kiếm / Xác nhận), or a check step (`Kiểm tra danh sách`, `Truy vấn bảng <bảng> theo <mã>`). Cases with different roles put the role at the start of the step: `1. CV: …`, `4. TP: …`.
- The expected result (F) is the result **after the last step**. A check at a middle step is written `Bước 2: …` in F.
- (API) Steps give method + URL (`{base_url}/orders/{id}`), headers (`Authorization: Bearer <token>`, never a real token), body; the last step is `Gửi request`, then `Kiểm tra response` / `Truy vấn bảng <bảng> theo <khoá>`. E.g. `1. Gửi POST {base_url}/orders, header Authorization: Bearer <token>, body ở cột E`, `2. Kiểm tra response`.
- Example (one case) — Checklist: B `Kiểm tra gửi duyệt khi hồ sơ chưa có khu dân cư` · F `- Hiển thị thông báo “Hồ sơ phải có ít nhất một khu dân cư trước khi gửi duyệt.”`
  Test case: C `Tồn tại hồ sơ trạng thái Nháp chưa có khu dân cư` · D `1. Truy cập menu … › Đề xuất khu dân cư văn hóa`, `2. Tìm hồ sơ ở tiền điều kiện`, `3. Nhấn icon [Gửi duyệt] trên dòng hồ sơ` · F as above.

## Expected result (column F)

- Write bullet lines `- `, one point per line.
- Messages / toasts / popup titles are copied **verbatim from the SRS** inside `“ ”`; use the SRS placeholders `<mã>`, `<Tên trường>`, `<n>`.
- The source of the expected result is the **SRS** (and BA decisions), not the actual system behaviour. If the system differs from the SRS, still write per the SRS (SKILL § 1, step 5).
- Must be **verifiable**: name the concrete data visible on screen (which fields, which values), the format and the calculation; never "Hoạt động bình thường". Never a DB table or column, except in the DB-check cases below. The fixed phrase for data-display cases: "Data-display cases" below.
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
- **Data-display cases** (exactly the rows `bo-case-chuan.md` § 12 "Kiểm tra hiển thị dữ liệu" and § 17 "Validate Dữ liệu" define, applied to every data-display column / field of list tables, view / edit forms, popups and history; nowhere else): the expected result is exactly `- Hiển thị đúng dữ liệu (DB bổ sung sau khi test)`, never a table / column (e.g. never `Hiển thị đúng CA_ACTIVITY.PURPOSE`). If the SRS has its own display rule (dd/mm/yyyy format, a calculation, what to show when empty), add one `- ` line stating it, without a column name.
- Table / column names are used only in **Kiểm tra dữ liệu lưu trong DB** cases (data-changing actions). Unknown table / column → write `<bảng>.<cột>` and add it to the "Cần hỏi BA" list. Never drop the case.
- Priority: High.

## Priority (column I), mandatory for every case

- `High`: business logic, main flow, field validation, status, permissions, error messages.
- `Medium`: Check giao diện, the common text set, popup layout, secondary processing history.
- `Low`: closing a form, pagination, page navigation.

## No duplicates

Before adding a case, check the same sheet for a case with the same expected result. Several cases with one result (e.g. 4 cases all giving "Mã Disabled") → merge into 1.

## Spelling

Words mistyped in past deliverables: "sắp xếp", "đầy đủ", "Trạng thái", "bổ sung".
