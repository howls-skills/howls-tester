# Building the Excel file (`spec.json`)

Loaded from SKILL.md § 5. The fixed template (sheets, columns, formulas, formatting) is described in `template.md`. Never change the template.

1. Write the JSON spec (UTF-8) in the scratchpad:

```json
{
  "mode": "checklist",
  "output": "<testlog_dir>/<business-group>/<file_prefix>Checklist_<TenChucNang>.xlsx",
  "project": "<project trong .howls-tester.json>",
  "version": "Ver 1",
  "srs": "<tên file SRS>",
  "author": "<tester trong .howls-tester.json>",
  "date": "dd/mm/yyyy",
  "sheets": [
    {
      "name": "Xem DS",
      "title": "Xem danh sách đề xuất",
      "code": "XDS",
      "precondition": "Người dùng đăng nhập ... với vai trò ..., chọn menu ...",
      "rows": [
        {"case": "Check giao diện", "expected": "- Giao diện sắp xếp cân đối, đầy đủ thành phần giống thiết kế.", "priority": "Medium"},
        {"h1": "Từ khóa"},
        {"case": "Kiểm tra giá trị mặc định", "expected": "- Mặc định trống, placeholder “Mã hoặc tên đợt đề xuất”", "priority": "High"},
        {"case": "Nhập ký tự đặc biệt vào trường Từ khóa", "data": "<> ,“ ,* ,%, () ,& ,+ \\\\ „\\, or, xor, and, =, .-", "expected": "- Nhập thành công\n- Hiện các kết quả đúng với từ khóa đã nhập nếu tồn tại.", "priority": "Medium"}
      ]
    }
  ]
}
```

   Test case mode: `"mode": "testcase"`, each case adds `"pre"` (column C, the case's own precondition), `"steps"` (column D, mandatory), `"testdata"` (column E); `"data"` is not used.

   Document-analysis questions already answered: add a `"qa"` key next to `"sheets"`, a list of objects as in `qa.json` (`note-qa.md`: `chuc_nang`, `cau_hoi`, `he_thong`, `de_xuat`, `tra_loi`, `ngay`, `case`). The script writes them to the Note sheet while building the file.

2. Run `python "<SKILL_DIR>/scripts/build_checklist.py" spec.json`.
3. The script does: TC IDs in column A, the "Kết quả hiện tại" formula in column Q, the Pass/Fail/Untested/N/A table per High/Medium/Low (one range `12:718`), result/priority dropdowns, the "Báo cáo kiểm thử" table, the linked sheet list in "Tổng quan". It creates the output folder when missing.
4. **Never overwrite** an existing checklist. The script stops when the output file exists → name it `_v<n+1>`, or ask the user; only after the user explicitly agrees to overwrite, add `"overwrite": true` to the spec.
5. Editing an **existing checklist** (may contain images): follow the xlsx rules in `conventions.md` § 2.
