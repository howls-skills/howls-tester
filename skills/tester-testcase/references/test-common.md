# Shared case library (from TEST_common.xlsx)

Source: `assets/TEST_common.xlsx` (the tester's original; when a new version arrives, overwrite it there and update this file).
TEST_common is only a **sample case file**: use it to see how to test, then rewrite for the actual control and SRS, never copy it as is. This file summarises the cases that **add to** `bo-case-chuan.md`, ordered by **control type / function**. For the full detailed steps, open the source sheet named in each section.

## How to use

1. Write control by control per the SRS. For each control, take the **standard set** (`bo-case-chuan.md`) first, then check the matching section here to **add the missing cases**.
2. **Only when the screen has that control / function**, and only cases that fit the control's SRS constraints. E.g. a combobox with a fixed list does not take the "dữ liệu lấy từ danh mục" case; a screen without a select-all checkbox drops that case.
3. **Do not copy** TEST_common's test-case wording verbatim. Rewrite in checklist style:
   - B: short case name;
   - C: sample data (the examples in parentheses in the tables below);
   - D: per SKILL § 0 (checklist leaves D empty, test case fills D for every case);
   - F: expected result.
4. Where TEST_common says **"thông báo hợp lý"**, use the **verbatim SRS message**. If the SRS has no message, write "Hiển thị thông báo lỗi, không lưu" and add it to "Câu hỏi cho BA".
5. Replace placeholders: `[T]` is the field name, `[N]` the number of decimal digits, `<Tên form>`, `<Tên lưới>` the names from the SRS.
6. **Keep the DB-check cases** (important). Every data-changing action must have a DB-check case, written per "DB check" in `writing-rules.md`.
7. Consecutive checks of **the same behaviour** merge into 1 case, with several bullet points in the expected result.
8. Do not add cases already in `bo-case-chuan.md`.
9. Priority per `writing-rules.md` (TEST_common mostly leaves it empty).

---

## 1. Input form (Thêm / Sửa screens), sheet `VAL_FORM`
Put each case in the group of the related control. Whole-form cases go right after "Check giao diện".

| Case | Kết quả mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra vị trí con trỏ mặc định khi mở form | Focus vào control nhập liệu đầu tiên | Low |
| Kiểm tra ký hiệu trường bắt buộc | Các trường bắt buộc có dấu * màu đỏ | Medium |
| Kiểm tra thứ tự Tab / Shift+Tab | Focus lần lượt trái → phải, trên → dưới (Shift+Tab ngược lại) | Low |
| (từng trường bắt buộc) Nhập toàn khoảng trắng rồi Lưu | Báo lỗi như bỏ trống, không lưu | High |
| (từng trường bắt buộc) Bỏ trống rồi Lưu | Báo lỗi; con trỏ focus vào trường lỗi đầu tiên | High |
| (từng textbox) Nhập đúng bằng maxlength rồi Lưu | Lưu thành công, hiển thị đủ ký tự đã nhập | Medium |
| (từng trường text) Nhập tiếng Việt có dấu rồi Lưu | Lưu và hiển thị đúng, không lỗi font | Medium |
| (trường read-only) Nhập dữ liệu | Không cho nhập | High |

## 2. Date field, sheet `VAL_DATE`
Pick exactly **one format** per the SRS.

| Định dạng | Case không hợp lệ (dữ liệu cột C) |
|---|---|
| dd/mm/yyyy | Sai định dạng: `dd-mm-yyyy, d/m/yy, dd/mm, mm/yyyy, yyyy, text, số, ký tự đặc biệt`<br>Ngày không tồn tại: `29/02/2013, 30/02/2012, 31/11/2013, 32/10/2013, 00/00/0000, -1/-3/-011` |
| mm/yyyy | Sai định dạng: `dd/mm/yyyy, dd-mm-yyyy, dd, mm, m/yy, yyyy, text…`<br>Tháng không hợp lệ: `13/2013, 00/0000, -1/-111` |
| yyyy | Sai định dạng: `dd/mm/yyyy, mm/yyyy, text…`<br>Năm không hợp lệ: `0000, -109` |
| dd/mm | Sai định dạng: `dd/mm/yyyy, mm/yyyy, yyyy…`<br>Không hợp lệ: `30/02, 11/13, -1/-3, 00/00` |

Expected result — invalid: không cho nhập, hoặc báo lỗi theo SRS và focus vào trường lỗi. Valid: gõ tay và chọn calendar đều lưu, hiển thị đúng.

**Từ ngày – Đến ngày pair** (sheet `COMMON_FUNCT`), in the group of the "Đến ngày" field:

| Case | Kết quả mong đợi |
|---|---|
| Từ ngày < Đến ngày | Lưu / tìm thành công |
| Từ ngày = Đến ngày | Lưu / tìm thành công |
| Từ ngày > Đến ngày | Báo lỗi theo SRS (VD “Từ ngày không được lớn hơn Đến ngày”), không lưu |

## 3. Number field, sheet `VAL_NUMBER`

**Positive integer:**

| Case (dữ liệu) | Kết quả mong đợi |
|---|---|
| Nhập số nguyên dương | Cho nhập |
| Nhập số âm (`-9999`) | Không cho nhập |
| Nhập số thập phân (`12.3; 13,4`) | Không cho nhập |
| Nhập chữ / ký tự đặc biệt (`@ # $ \ *`) / khoảng trắng | Không cho nhập |

**Decimal with at most [N] digits after the separator:**

| Case (dữ liệu) | Kết quả mong đợi |
|---|---|
| Nhập ≤ [N] chữ số thập phân | Lưu, hiển thị đúng |
| Nhập > [N] chữ số thập phân | Không cho nhập hoặc báo lỗi theo SRS |
| Nhập số có 0 thừa (`00.12, 12.00, 012.0`) | Lưu và hiển thị đã bỏ 0 thừa (`0.12, 12, 12`) |
| Nhập số âm / chữ / ký tự đặc biệt / toàn khoảng trắng | Không cho nhập hoặc báo lỗi |

## 4. Email field, sheet `VAL_NUMBER` (EMAIL section)

- **Valid (saves):** `email@domain.com`, `firstname.lastname@domain.com`, `email@subdomain.domain.com`, `firstname+lastname@domain.com`, `email@123.123.123.123`, `1234567890@domain.com`, `email@domain-one.com`, `_______@domain.com`, `firstname-lastname@domain.com`
- **Invalid (format error, not saved):** `plainaddress`, `@domain.com`, `email.domain.com`, `email@domain@domain.com`, `.email@domain.com`, `email.@domain.com`, `email..email@domain.com`, `あいうえお@domain.com`, `email@domain.com (Joe Smith)`, `email@domain`, `email@-domain.com`, `email@111.222.333.44444`, `email@domain..com`

Write 2 cases: "Nhập email hợp lệ" and "Nhập email sai định dạng". The data list goes in column C; do not make one case per sample.

## 5. Dropdown / combobox, sheets `COMMON_FUNCT`, `VAL_control khác`

| Case | Khi nào lấy | Kết quả mong đợi |
|---|---|---|
| Kiểm tra dữ liệu (danh sách cố định) | SRS liệt kê giá trị | Gồm đúng các giá trị trong SRS |
| Kiểm tra dữ liệu (lấy từ danh mục) | SRS nói lấy từ danh mục / chức năng khác | Lấy từ <danh mục> với điều kiện <…> (VD chỉ bản ghi đang hoạt động) |
| Kiểm tra thứ tự giá trị | Luôn | Theo SRS; SRS không nói thì theo alphabet (hỏi BA) |
| Tìm kiếm trong dropdown | Có ô tìm kiếm | Lọc giá trị chứa từ khoá, không phân biệt hoa thường, có trim, tìm được tiếng Việt có dấu và ký tự đặc biệt |
| Chọn bằng phím mũi tên lên/xuống | Low | Giá trị thay đổi tương ứng |

## 6. Checkbox, textarea, sheet `VAL_control khác`

| Case | Kết quả mong đợi | Ưu tiên |
|---|---|---|
| Chọn / bỏ chọn checkbox (chuột và phím Space) | Chọn / bỏ chọn tương ứng | Medium |
| Checkbox "chọn tất cả" ở đầu lưới | Chọn / bỏ chọn toàn bộ bản ghi **của trang đang hiển thị** | High |
| Textarea: nhập nội dung có xuống dòng rồi Lưu | Lưu và hiển thị đúng như khi nhập (giữ xuống dòng) | Medium |

## 7. List grid and pagination, sheet `VAL_control khác`

| Case | Kết quả mong đợi | Ưu tiên |
|---|---|---|
| Nút Trang đầu / Trang cuối | Hiển thị đúng trang đầu / cuối | Low |
| Tổng số trang | Bằng số trang thực tế (tính từ tổng bản ghi / số dòng) | Low |
| Trang hiện tại | Chỉ số trang hiển thị khớp trang đang xem | Low |
| Phân trang sau khi Thêm | Hiển thị trang chứa bản ghi mới, tổng số cập nhật | Medium |
| Phân trang sau khi Xem / Sửa (đang ở trang N > 1) | Quay lại vẫn ở trang N (hoặc theo SRS) | Medium |
| Phân trang sau khi Xoá (đang ở trang N > 1) | Vẫn ở trang N, tổng số giảm; xoá bản ghi cuối của trang cuối thì lùi về trang trước | Medium |

## 8. Attachments and import, sheet `UPLOAD`

**Additions to the standard file set:**

| Case | Kết quả mong đợi | Ưu tiên |
|---|---|---|
| Upload file có dung lượng **đúng bằng** mức tối đa | Tải lên thành công | High |
| Upload file đúng định dạng nhưng đuôi viết hoa (`.PDF, .Xlsx`) | Tải lên thành công | Medium |
| Đổi đuôi file không hợp lệ thành hợp lệ (VD `.exe` → `.pdf`) | Chặn, báo sai định dạng | High |
| Đổi đuôi file hợp lệ thành không hợp lệ | Chặn, báo sai định dạng | Medium |
| Upload file đang mở ở chương trình khác | Tải lên thành công, không lỗi | Low |
| Mở hộp chọn file rồi không chọn file | Không tải lên, không lỗi | Low |
| Chọn lại file khác (trường chỉ nhận 1 file) | Hiển thị file mới, file cũ bị thay thế | Medium |

**Excel data import** (only when the screen has an import function):

| Case | Kết quả mong đợi |
|---|---|
| File hợp lệ, đủ tất cả các cột | Dữ liệu hiển thị đúng và đủ trên lưới |
| File chỉ có dữ liệu ở cột bắt buộc | Import thành công |
| File trống nội dung | Báo lỗi theo SRS |
| Dữ liệu đã tồn tại trong hệ thống | Báo lỗi / đánh dấu dòng trùng theo SRS |
| Thiếu dữ liệu cột bắt buộc | Báo lỗi đúng dòng / cột |
| Dữ liệu trùng nhau ngay trong file | Báo lỗi đúng dòng |
| Dữ liệu sai kiểu (chữ vào cột số, số âm, ký tự đặc biệt) | Báo lỗi đúng dòng / cột |
| File sai mẫu (thiếu hoặc đổi thứ tự cột) | Báo lỗi theo SRS |

## 9. Search, sheets `TIMKIEM`, `BAOMAT`

**Additions to the standard search set:**

| Case (dữ liệu) | Kết quả mong đợi | Ưu tiên |
|---|---|---|
| Nhập từ khoá rồi nhấn Enter | Tìm như khi bấm nút Tìm kiếm (hoặc không tìm, theo SRS) | Medium |
| Nhập toàn khoảng trắng | Coi như bỏ trống, không lọc theo từ khoá | Medium |
| Nhập ký tự đại diện SQL (`%`, `_` trước/sau từ khoá) | Tìm đúng chuỗi đã nhập, không trả về toàn bộ | Medium |
| Nhập chuỗi SQL injection (`' OR 1=1`, `" OR 1=1`, `''='`) | Không trả dữ liệu bất thường, không lộ lỗi hệ thống | High |
| Nhập `<script>alert("XSS")</script>` (Reflected XSS) | Không bật alert, hiển thị đúng dạng text | High |
| Đang ở trang N > 1 rồi tìm kiếm | Kết quả đúng, quay về trang 1 | Medium |

## 10. Function buttons, sheet `COMMON_FUNCT`

**Thêm mới / Lưu:**

| Case | Kết quả mong đợi | Ưu tiên |
|---|---|---|
| Lưu khi chỉ nhập các trường bắt buộc | Lưu thành công; trường không nhập hiển thị trống | High |
| Mở lại bản ghi vừa lưu | Dữ liệu hiển thị đúng như đã nhập | High |
| Nhấn F5 sau khi lưu | Không tạo thêm bản ghi trùng, danh sách không đổi | Medium |
| Nhập giá trị trùng (trường không cho trùng) khác hoa thường | Theo SRS: chặn hoặc cho phép (hỏi BA nếu SRS không nói) | High |
| Lưu dữ liệu có thẻ HTML / script (Stored XSS: `"><script>alert("XSS")</script>`) | Lưu đúng dạng text; không bật alert ở **mọi màn hiển thị** dữ liệu đó (danh sách, chi tiết, báo cáo) | High |
| Nhập `'` hoặc `"` rồi Lưu | Lưu bình thường, không lộ lỗi hệ thống | Medium |

**Sửa:**

| Case | Kết quả mong đợi | Ưu tiên |
|---|---|---|
| Lưu khi không thay đổi dữ liệu | Lưu thành công, dữ liệu không đổi | Medium |
| Xoá dữ liệu các trường không bắt buộc rồi Lưu | Lưu thành công, các trường đó hiển thị trống | Medium |
| Đổi nhóm / đối tượng cha (VD chuyển sang đơn vị khác) | Bản ghi hiển thị đúng ở nhóm mới | Medium |

**Xem chi tiết:**

| Case | Kết quả mong đợi |
|---|---|
| Xem bản ghi có dữ liệu ở tất cả các trường | Hiển thị đúng mọi trường |
| Xem bản ghi chỉ có dữ liệu ở trường bắt buộc | Trường không có dữ liệu hiển thị trống (không hiện null/undefined) |

**Xoá** (additions to the standard popup set):

| Case | Khi nào lấy | Kết quả mong đợi |
|---|---|---|
| Xoá nhiều bản ghi liên tiếp / cách nhau / tất cả | Có xoá nhiều | Xoá đúng các bản ghi đã chọn |
| Bấm Xoá khi chưa chọn bản ghi | Có xoá nhiều | Thông báo yêu cầu chọn ít nhất 1 bản ghi |
| Xoá bản ghi đang được sử dụng (có ràng buộc) | Dữ liệu được tham chiếu nơi khác | Chặn, báo lỗi, dữ liệu không đổi |
| Xoá nhiều bản ghi, trong đó có 1 bản ghi bị ràng buộc | Có xoá nhiều | Không xoá bản ghi nào (hoặc theo SRS) |

**Làm mới / Hủy:**

| Case | Kết quả mong đợi |
|---|---|
| Làm mới khi chưa thay đổi | Các trường giữ giá trị mặc định |
| Làm mới sau khi nhập hoặc chọn bản ghi | Mọi trường về giá trị mặc định theo SRS |
| Hủy khi chưa nhập / đã nhập | Đóng form, không lưu, danh sách không đổi |

## 11. Permissions, login session, sheets `BAOMAT_QD854`, `COMMON_FUNCT`
Only when the SRS describes permissions for the screen, or the user asks for security testing.

| Case | Kết quả mong đợi |
|---|---|
| Đăng nhập lần lượt các vai trò | Chỉ thấy menu, nút, dữ liệu đúng quyền |
| Truy cập URL màn hình bằng tài khoản không có quyền | Bị chặn / chuyển trang báo không có quyền |
| Bị gỡ quyền trong khi đang đăng nhập, rồi thao tác | Báo lỗi hợp lệ, không thực hiện được |
| Hết thời gian timeout rồi thao tác / F5 | Chuyển về trang đăng nhập |
| Đăng xuất ở 1 tab rồi thao tác ở tab khác | Chuyển về trang đăng nhập |

## 12. Login / account / password screens, sheets `MATKHAU`, `BAOMAT_QD854`
**Only for login, account creation, change or forgotten password screens.** Then open the source sheet and take every group:
- Tên đăng nhập: chỉ chữ, số, gạch dưới; có dấu cách, unicode, ký tự đặc biệt, hoặc đã tồn tại thì báo lỗi.
- Mật khẩu:
  - Hiển thị dạng `*`, icon con mắt, không cho copy ra ngoài.
  - Độ dài tối thiểu và tối đa theo SRS.
  - Phải có chữ hoa, chữ thường, số và ký tự đặc biệt; không chứa chuỗi liền kề trong từ điển.
  - Có khoảng trắng hoặc unicode thì báo lỗi; mật khẩu và xác nhận mật khẩu phải khớp nhau.
- Mật khẩu mới không trùng mật khẩu cũ. Link quên mật khẩu chỉ dùng 1 lần, hết hạn sau 24h, và chỉ link mới nhất còn hiệu lực.
- Đăng nhập sai không tiết lộ là sai tên hay sai mật khẩu. Sai quá 5 lần thì bật Captcha. Mỗi lần đăng nhập tạo session mới.
