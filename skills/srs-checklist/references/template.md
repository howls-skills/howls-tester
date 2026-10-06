# Template Excel cố định (không được thay đổi)

Mọi file checklist / test case đều dùng **đúng một template**: cùng các sheet, các cột, công thức và định dạng. Template được nhúng trong `scripts/build_checklist.py` (biến `TEMPLATE_B64`), nên file sinh ra luôn giống template gốc. Sửa template thì sửa cả script và file này, hai chỗ phải luôn khớp nhau.

- **Các sheet theo thứ tự:** Tổng quan · Báo cáo kiểm thử · các sheet chức năng · Note · Giao diện.
- **Sheet chức năng, dòng 1–7 (phần đầu):**
  - Thông tin: `C2` Tên chức năng, `F2` Mã viết tắt, `C3` Người tạo, `C4` Ngày tạo, `C5` Người kiểm tra, `C6` Ngày kiểm tra, `C7 =K7` Tổng số case.
  - Bảng thống kê: `H2:J2` = High / Medium / Low; `G3:G7` = Pass / Fail / Untested / N/A / Tổng.
    - `H3 =COUNTIFS($I$12:$I$N,$H$2,$Q$12:$Q$N,$G3)`; tương tự cho cột I, J và các dòng 4, 6.
    - `H5 =H7-H3-H4-H6`
    - `H7 =COUNTIFS(F12:FN, "<>" & "",I12:IN,H2)`
    - `K3 =SUM(H3:J3)` … `K7 =SUM(K3:K6)`; `L3 =K3/C7` … `L7 =SUM(L3:L6)`
  - Bảng tổng hợp: `U2` TỔNG HỢP THÔNG TIN TESTCASE; `V4 =COUNTIF(I10:IN,V3)` (tương tự W4, X4).
- **Dòng 9–10 (tiêu đề cột):** A Testcase_ID · B Tên Test case · C Tiền điều kiện · D Các bước thực hiện · E Test Data · F Kết quả mong đợi · G Phụ thuộc Testcase_ID · H Mức độ nghiêm trọng lỗi · I Độ ưu tiên · J–L Chrome (Lần 1/2/3) · M–O <Môi trường kiểm thử> (Lần 1/2/3) · P <IE8> · Q Kết quả hiện tại · R Mã Bug · S Người test · T Ngày test · U Ghi chú · V Tên lỗi · W Mô tả lỗi · X Các bước thực hiện (của bug).
- **Dòng 11:** `B11` "Tiền điều kiện:", nội dung ở `C11`.
- **Từ dòng 12 (mỗi dòng):**
  - `A =IF(Fr="","",($F$2&"-"&ROW()-11-COUNTBLANK($F$12:Fr)))`: mã TC chỉ sinh khi cột F có nội dung.
  - `Q` = công thức "Kết quả hiện tại": lấy kết quả của lần test cuối ở J–L và M–O, ưu tiên Fail > N/A > Untested > Pass.
  - Dropdown `J:O` gồm Pass / Fail / Untested / N/A; dropdown `I` gồm High / Medium / Low.
  - Cột F "Kết quả mong đợi" của dòng case **không tô màu nền** (dòng mẫu của template có nền vàng, script bỏ đi).
- **Báo cáo kiểm thử:** mỗi sheet một dòng (từ dòng 14): `C ='<sheet>'!C2`, `D:G ='<sheet>'!K3:K6`, `H =SUM(D:G)`. `L14:N17` là tổng theo High / Medium / Low, dòng 29 là tổng số, `E32` là % đã kiểm thử, `E33` là % kiểm thử thành công. `H6`, `H7` = tester.
- **Tổng quan:** thông tin dự án (`D6` dự án, `F6`/`F7` tester, `D9` SRS, `F9` ngày), lịch sử tài liệu (`B14 =F9`), danh sách sheet có link, bảng Severity / Priority.
- **Note:** ghi chú tự do của tester và bảng `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI` 8 cột A–H (SKILL.md mục 1b), do `ghi_note.py` ghi.
- `N` = 718 (một vùng thống nhất cho mọi công thức).
