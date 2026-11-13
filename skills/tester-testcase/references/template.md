# Fixed Excel template (must not change)

Every checklist / test case file uses **exactly one template**: the same sheets, columns, formulas and formatting. The template is embedded in `scripts/build_checklist.py` (variable `TEMPLATE_B64`), so generated files always match the original template. Changing the template means changing both the script and this file; the two must always match.

- **Sheets, in order:** Tổng quan · Báo cáo kiểm thử · the function sheets · Note · Giao diện.
- **Function sheet, rows 1–7 (header):**
  - Info: `C2` Tên chức năng, `F2` Mã viết tắt, `C3` Người tạo, `C4` Ngày tạo, `C5` Người kiểm tra, `C6` Ngày kiểm tra, `C7 =K7` Tổng số case.
  - Statistics table: `H2:J2` = High / Medium / Low; `G3:G7` = Pass / Fail / Untested / N/A / Tổng.
    - `H3 =COUNTIFS($I$12:$I$N,$H$2,$Q$12:$Q$N,$G3)`; likewise for columns I, J and rows 4, 6.
    - `H5 =H7-H3-H4-H6`
    - `H7 =COUNTIFS(F12:FN, "<>" & "",I12:IN,H2)`
    - `K3 =SUM(H3:J3)` … `K7 =SUM(K3:K6)`; `L3 =K3/C7` … `L7 =SUM(L3:L6)`
  - Summary table: `U2` TỔNG HỢP THÔNG TIN TESTCASE; `V4 =COUNTIF(I10:IN,V3)` (likewise W4, X4).
- **Rows 9–10 (column headers):** A Testcase_ID · B Tên Test case · C Tiền điều kiện · D Các bước thực hiện · E Test Data · F Kết quả mong đợi · G Phụ thuộc Testcase_ID · H Mức độ nghiêm trọng lỗi · I Độ ưu tiên · J–L Chrome (Lần 1/2/3) · M–O <Môi trường kiểm thử> (Lần 1/2/3) · P <IE8> · Q Kết quả hiện tại · R Mã Bug · S Người test · T Ngày test · U Ghi chú · V Tên lỗi · W Mô tả lỗi · X Các bước thực hiện (of the bug).
- **Row 11:** `B11` "Tiền điều kiện:", content in `C11`.
- **From row 12 (each row):**
  - `A =IF(Fr="","",($F$2&"-"&ROW()-11-COUNTBLANK($F$12:Fr)))`: a TC ID is generated only when column F has content.
  - `Q` = the "Kết quả hiện tại" formula: takes the last test run in J–L and M–O, priority Fail > N/A > Untested > Pass.
  - Dropdown `J:O` with Pass / Fail / Untested / N/A; dropdown `I` with High / Medium / Low.
  - Column F "Kết quả mong đợi" of a case row has **no fill colour** (the template's sample row is yellow, the script removes it).
- **Báo cáo kiểm thử:** one row per sheet (from row 14): `C ='<sheet>'!C2`, `D:G ='<sheet>'!K3:K6`, `H =SUM(D:G)`. `L14:N17` are totals per High / Medium / Low, row 29 is the grand total, `E32` is % tested, `E33` is % passed. `H6`, `H7` = tester.
- **Tổng quan:** project info (`D6` project, `F6`/`F7` tester, `D9` SRS, `F9` date), document history (`B14 =F9`), linked sheet list, Severity / Priority table.
- **Note:** the tester's free-form notes and the `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI` table, 8 columns A–H (`note-qa.md`), written by `ghi_note.py`.
- `N` = 718 (one shared range for every formula).
