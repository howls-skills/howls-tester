# Note sheet: document-analysis questions and answers

Loaded from SKILL.md § 1b. Every time Claude **asks a document-analysis question** and the user **answers**, write both the question and the answer into the **`Note` sheet** of the checklist / test case file. The Note sheet is the official record of that file's business decisions (`tester-run` reads it back when running tests).

**Question table** (owner; used when asking, in SKILL § 1 step 4 and § 7, and by `tester-run`):

| STT | Chức năng | Mô tả thắc mắc | Hệ thống hiện tại | Đề xuất |
|---|---|---|---|---|
| 1 | Khu dân cư văn hóa > Phê duyệt khu dân cư văn hóa > Xem danh sách (SRS KDCVH.04, tr. 12) | Danh sách sắp xếp theo tiêu chí nào? SRS không ghi. | Đang xếp theo Tên A→Z | Mới nhất lên đầu (theo Ngày gửi giảm dần) |

- **STT**: continuous numbering so the user can answer by number.
- **Chức năng**: path `Menu cha > Menu chức năng > Màn hình / chức năng con`, plus the control if needed (e.g. `… > Thêm mới > trường Mã đăng ký`). **Always append the SRS section and page number** in parentheses (e.g. `(SRS II.2.5.1.6, tr. 150–153)`). .docx SRS: take the real page number (Word COM on Windows: `Paragraph.Range.Information(3)` on heading lines; or `soffice --headless --convert-to pdf` and look the page up), never estimate.
- **Mô tả thắc mắc**: what exactly is unclear / contradictory; quote or restate the SRS sentence (which field-table row, which point).
- **Hệ thống hiện tại**: behaviour seen on the running app (if looked at); otherwise **leave empty**.
- **Đề xuất**: what you want, or the reading the BA must confirm.
- Unanswered questions stay in the "Câu hỏi đang chờ" table when repeated, STT unchanged.

**Applies to** every document-analysis question that has an answer:
- questions to the BA / user about SRS points that are ambiguous, contradictory or missing (the question table above);
- "Cần hỏi BA" questions (DB table / column names…) that got an answer;
- business-flow questions about a case the SRS does not describe, asked while running tests (`tester-run` § 3);
- answers that arrive in a **later session** (questions pending from before) are recorded the same way.

**Unanswered questions are not written** to Note.

**Table in the Note sheet** (title `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI`, placed below the notes the tester already wrote):

| STT | Chức năng | Câu hỏi | Hệ thống hiện tại | Đề xuất | Trả lời | Ngày trả lời | Case liên quan |
|---|---|---|---|---|---|---|---|

- **Chức năng, Câu hỏi, Hệ thống hiện tại, Đề xuất**: copy exactly what was asked (the 4 columns of the question table; Mô tả thắc mắc → Câu hỏi). The script numbers STT on from the last one in the file.
- **Trả lời**: write **exactly what the user answered**, no paraphrase, no added rules. If the user names a source (BA, dev…) include it, e.g. `BA xác nhận: …`. If the user answers "as proposed", write `Theo đề xuất: <nội dung đề xuất>`.
- **Ngày trả lời**: the date the user answered (dd/mm/yyyy).
- **Case liên quan**: Testcase_IDs of the cases added / changed because of the answer (e.g. `XDS-25, TDX-3`); empty if none yet.

**Which file to write to:**
- The checklist / test case file that holds the screen the question is about (per the Chức năng column). A question touching several files is written to **each** file.
- File **not created yet** (asked before writing): keep the answered questions and put them in the spec's `"qa"` key when building the file (`build-xlsx.md`); the script writes them to Note.
- Regenerating a file / creating a `_v<n+1>` version: **carry over every question – answer of the old version** (read with `--doc`, put into the spec's `"qa"`). Remind the user to copy over the tester's free-form notes in the old Note sheet.

**How to write:**
1. Apply the answer to the cases first (add / edit in the right H1 group of the control, `writing-rules.md`), and take the Testcase_IDs for "Case liên quan".
2. Write `qa.json` (UTF-8) in the scratchpad:

```json
[
  {
    "file": "<testlog_dir>/<business-group>/<file_prefix>Checklist_<TenChucNang>.xlsx",
    "qa": [
      {"chuc_nang": "Khu dân cư văn hóa > Phê duyệt khu dân cư văn hóa > Xem danh sách",
       "cau_hoi": "Danh sách sắp xếp theo tiêu chí nào? SRS không ghi.",
       "he_thong": "Đang xếp theo Tên A→Z",
       "de_xuat": "Mới nhất lên đầu (theo Ngày gửi giảm dần)",
       "tra_loi": "Sắp xếp theo Ngày gửi giảm dần",
       "ngay": "02/10/2026",
       "case": "XDS-25"}
    ]
  }
]
```

3. Run `python "<SKILL_DIR>/scripts/ghi_note.py" qa.json`. Read back what is recorded: `python "<SKILL_DIR>/scripts/ghi_note.py" --doc <file.xlsx>`.
4. The script edits the Note sheet XML directly and saves a `.bak` (xlsx rules: `conventions.md` § 2); it stops if the file is open in Excel (lock file `~$<name>.xlsx`).
5. The user **changes an answer** already recorded: run again with the same `chuc_nang` + `cau_hoi` and the new `tra_loi`. The script updates that row, no duplicate row; the same `chuc_nang` + `cau_hoi` twice in one `qa.json` is written once (the last one wins). Remember to fix the related cases.
6. Tell the user how many questions were written to the Note sheet of which file.
