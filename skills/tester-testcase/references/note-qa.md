# Note sheet: document-analysis questions and answers

Loaded from SKILL.md § 1b. Every time Claude **asks a document-analysis question** and the user **answers**, write both the question and the answer into the **`Note` sheet** of the checklist / test case file. The Note sheet is the official record of that file's business decisions (`tester-run` reads it back when running tests).

**Applies to** every document-analysis question that has an answer:
- questions to the BA / user about SRS points that are ambiguous, contradictory or missing (the table in SKILL § 1, step 4);
- "Cần hỏi BA" questions (DB table / column names…) that got an answer;
- business-flow questions about a case the SRS does not describe, asked while running tests (`tester-run` § 3);
- answers that arrive in a **later session** (questions pending from before) are recorded the same way.

**Unanswered questions are not written** to Note; they stay in the "Câu hỏi đang chờ" table.

**Table in the Note sheet** (title `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI`, placed below the notes the tester already wrote):

| STT | Chức năng | Câu hỏi | Hệ thống hiện tại | Đề xuất | Trả lời | Ngày trả lời | Case liên quan |
|---|---|---|---|---|---|---|---|

- **Chức năng, Câu hỏi, Hệ thống hiện tại, Đề xuất**: copy exactly what was asked (the 4 columns of the table in SKILL § 1, step 4). The script numbers STT on from the last one in the file.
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
4. The script edits the Note sheet XML directly: **images, formulas and old notes stay untouched**, a `.bak` copy is saved before writing (xlsx rules: `conventions.md` § 2). Remind the user to **close the file in Excel** first; the script stops if the file is open (write error, or an Excel lock file `~$<name>.xlsx` next to it).
5. The user **changes an answer** already recorded: run again with the same `chuc_nang` + `cau_hoi` and the new `tra_loi`. The script updates that row, no duplicate row; the same `chuc_nang` + `cau_hoi` twice in one `qa.json` is written once (the last one wins). Remember to fix the related cases.
6. Tell the user how many questions were written to the Note sheet of which file.

The Note sheet is the official record of the BA decisions for that file; later sessions read them back from here.
