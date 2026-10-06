# Các bộ case chuẩn

Chép nguyên văn các bộ dưới đây vào checklist, **chỉ thay tên trường / câu thông báo theo SRS**.
Cột: `Tên case` → B, `Data` → C, `Mong đợi` → F, `Ưu tiên` → I.
Chỗ `<…>` là giá trị phải lấy từ SRS. **Chỉ dùng bộ / case nào màn hình thực sự có**, bỏ case không áp dụng.

**Cách dùng:** các bộ được chia theo **kiểu control**. Khi viết, đi lần lượt từng control theo thứ tự STT trong SRS. Mỗi control lấy bộ tương ứng với kiểu của nó, đặt dưới nhóm `[H1] <Tên control>`, rồi thêm các ràng buộc riêng của control đó. Viết xong control này mới sang control tiếp theo. Một textbox thường dùng bộ 3 (text) + bộ 4/5/10 tùy vai trò (mã, text thường, ô tìm kiếm).

---

## 1. Mở đầu mỗi sheet

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Check giao diện | - Giao diện sắp xếp cân đối, đầy đủ thành phần giống thiết kế. | Medium |

## 2. Nút Lưu / Gửi của form (màn Thêm / Sửa), đặt trong nhóm của nút đó

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Bỏ trống các trường bắt buộc | - Lưu thất bại, hiển thị error message “<Tên trường> không được để trống” màu đỏ dưới trường tương ứng (<liệt kê các trường bắt buộc>) | High |
| Nhập đầy đủ hợp lệ các trường thông tin | - Lưu thành công, <trạng thái sau khi lưu>, <điều hướng sau khi lưu> | High |
| Đóng form <thêm mới/sửa> | - Đóng form, quay lại màn <danh sách> | Low |

## 3. Textbox: bộ text áp dụng cho từng textbox (trong nhóm H1 của chính textbox đó)

| Tên case | Data (cột C) | Mong đợi | Ưu tiên |
|---|---|---|---|
| Nhập maxlength vào trường <Tên trường> | | - Không cho nhập quá maxlength, chỉ cho phép nhập đến giới hạn quy định của trường. | Medium |
| Nhập ký tự đặc biệt vào trường <Tên trường> | `<> ,“ ,* ,%, () ,& ,+ \\ „\, or, xor, and, =, .-` | - Nhập thành công ... (trường mã: không cho phép) | Medium |
| Nhập ký tự HTML vào trường <Tên trường> | `<SCRIPT>ALERT('ABC')</SCRIPT> <!-- <HR /> …` | - Lưu/tìm thành công, hiển thị đúng dạng text, không thực thi script | Medium |
| Nhập ký tự đường link vào trường <Tên trường> | | - Nhập thành công | Medium |
| Nhập ký tự khoảng trống đầu và cuối vào trường <Tên trường> | | - Nhập thành công, tự động trim khoảng trống đầu và cuối | Medium |
| Nhập ký tự chữ cái, số vào trường <Tên trường> | | - Nhập thành công | Medium |

> Case maxlength không ghi số ký tự của trường. Khi test mới tra giới hạn trong SRS.

## 4. Trường mã (nhóm H1 "Validate <Tên mã>")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra <Tên mã> khi mở form thêm mới | - <Trống / tự sinh theo SRS>, placeholder “<…>” | High |
| Kiểm tra nhập <Tên mã> hợp lệ | - Cho phép nhập <quy tắc ký tự>, lưu thành công | High |
| Kiểm tra nhập <Tên mã> trùng với mã đã tồn tại | - Hiển thị “<thông báo trùng>”, chặn lưu | High |
| Kiểm tra nhập <Tên mã> trùng với mã của bản ghi đã bị xóa | - <Cho phép / chặn theo SRS> | High |
| Nhập <Tên mã> có chữ có dấu, khoảng trắng giữa, ký tự đặc biệt | - Không cho phép, chỉ nhận <quy tắc> | High |
| (Màn Sửa) Kiểm tra <Tên mã> khi sửa | - Hiển thị mã đã lưu, <Disabled / cho sửa theo SRS> | High |
| (Màn Sửa) Lưu khi giữ nguyên <Tên mã> | - Lưu thành công, không báo trùng với chính bản ghi đang sửa | High |

## 5. Trường text thường (nhóm H1 "Validate <Tên trường>")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra giá trị mặc định | - Mặc định <trống/giá trị>, placeholder “<…>” | High |
| Kiểm tra chỉnh sửa hợp lệ | - Cho phép chỉnh sửa, chỉnh sửa hợp lệ cho phép lưu thành công | High |

## 6. Trường ngày (nhóm H1 "Validate <Tên trường ngày>")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra giá trị mặc định | - Mặc định <ngày hiện tại / trống> | High |
| Nhập <tên trường> không đúng định dạng ngày/tháng/năm: chữ cái, ký tự đặc biệt, không đủ ngày/tháng/năm | - Chỉ cho nhập đúng định dạng dd/mm/yyyy | High |
| Nhập <tên trường> từ bàn phím ngày không tồn tại (29/02/2013) | - Không cho phép nhập | High |
| Nhập <tên trường> hợp lệ từ bàn phím | - Cho phép nhập, lưu thành công | High |
| Chọn <tên trường> từ datepicker | - Cho phép chọn <quá khứ/hiện tại/tương lai theo SRS> | High |
| (nếu có cặp Từ ngày – Đến ngày) Nhập Từ ngày > Đến ngày | - <thông báo theo SRS> | High |

## 7. Trường chỉ đọc / tự động (người tạo, trạng thái, người duyệt…)

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra hiển thị mặc định | - <Giá trị theo SRS>, Read-only / Disabled, không cho xóa | High |

## 8. Combobox / droplist (nhóm H1 "Validate <Tên combobox>")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra hiển thị giá trị trong combobox | - Gồm các giá trị (<liệt kê theo SRS>) | High |
| Kiểm tra giá trị mặc định | - Mặc định <…> | High |
| Chọn 1 giá trị bất kỳ | - Chọn thành công | High |
| Tìm kiếm trong droplist (nếu có ô tìm) | - Lọc đúng theo từ khóa, không phân biệt hoa thường | Medium |

## 9. File đính kèm (nhóm H1 "Validate file đính kèm")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra định dạng file đính kèm | Chỉ cho phép tải các định dạng <…> | High |
| Kiểm tra không đúng định dạng file đính kèm | Hệ thống thông báo “<…>” | High |
| Kiểm tra upload dung lượng cho phép | Upload file > <n>MB hiển thị thông báo lỗi “<…>” | High |
| Kiểm tra upload file <= <n>MB | Cho phép tải lên, lưu thành công | High |
| Kiểm tra tải lên 1 lúc nhiều file (mỗi file không vượt quá <n>MB) | Cho upload và lưu thành công | High |
| Kiểm tra tải lên lần lượt nhiều file (mỗi file không vượt quá <n>MB) | Cho upload và lưu thành công | High |
| Kiểm tra xem file vừa tải | Hiển thị tên file và icon Xem; nhấn Xem cho phép xem file | High |
| Kiểm tra xóa file | - Cho phép xóa file do chính người dùng tải lên<br>- Hiển thị “<…>” | High |
| Kiểm tra tải lên file trùng với file đã đính kèm trong form | - Không cho tải lên<br>- Hiển thị “File <tên file> đã tồn tại.” | High |
| Kiểm tra tải lên lại file đã bị xóa khỏi form trước đó | - Cho phép tải lên, lưu thành công | High |

## 10. Tìm kiếm theo từ khóa (nhóm H1 "Tìm kiếm theo <Tên ô>")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Nhập chữ hoa thường | - Kết quả đúng, không phân biệt hoa thường<br>- Không có kết quả: hiển thị “<thông báo không có dữ liệu>” | High |
| Nhập chữ có dấu, không dấu | - Kết quả đúng, <phân biệt / không phân biệt> dấu (VD: nhập "dot" tìm được "đợt") | High |
| Nhập toàn bộ từ khóa | - Hiển thị bản ghi khớp | High |
| Nhập một phần từ khóa | - Hiển thị các bản ghi có <trường> **chứa** từ khóa | High |
| Tìm theo <trường 1> (VD: Mã) | - Hiển thị bản ghi có <trường 1> chứa từ khóa | High |
| Tìm theo <trường 2> (VD: Tên) | - Hiển thị bản ghi có <trường 2> chứa từ khóa | High |
| Bỏ trống | - Hiển thị toàn bộ danh sách theo các bộ lọc còn lại | High |
| Nhập khoảng trắng đầu cuối | - Tự động trim trước khi tìm, kết quả đúng | Medium |

## 11. Bộ lọc combobox (nhóm H1 "Tìm kiếm theo: <Tên bộ lọc>")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Chọn Tất cả | - Hiển thị tất cả bản ghi theo các điều kiện lọc khác<br>- Mặc định luôn là Tất cả | High |
| Chọn <giá trị 1> (mỗi giá trị 1 case) | - Chỉ hiển thị bản ghi có <trường> = <giá trị 1> | High |
| Chọn nhiều giá trị | - <Chỉ cho chọn 1 / cho chọn nhiều theo SRS> | High |
| Kiểm tra hiển thị giá trị trong combobox | - Gồm (<liệt kê theo SRS>) | High |
| (Bộ lọc năm) Kiểm tra danh sách năm khi sang năm mới | - Tự động bổ sung năm hiện tại | Medium |

Tìm kiếm kết hợp (đặt trong nhóm của **nút Tìm kiếm**):

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Bỏ trống tất cả | - Hiển thị toàn bộ danh sách theo bộ lọc mặc định | High |
| Nhập kết hợp 1 vài trường | - Hiển thị các bản ghi thỏa mãn đồng thời các điều kiện | High |
| Nhập kết hợp tất cả các trường | - Hiển thị các bản ghi thỏa mãn tất cả điều kiện | High |
| Nhấn Tìm kiếm khi không có dữ liệu | - Hiển thị “<thông báo không có dữ liệu>” | High |

## 12. Bảng danh sách (nhóm H1 'Danh sách "<Tên bảng>"')

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra hiển thị đầy đủ các cột | Gồm <liệt kê cột theo SRS> | High |
| Kiểm tra thứ tự sắp xếp | <Theo SRS, VD: Ngày đề xuất giảm dần, mới nhất lên đầu> | High |
| Kiểm tra điều hướng khi nhấn vào <cột link> | Mở màn hình <mã màn> ở chế độ <xem/sửa> | High |
| Kiểm tra số dòng mặc định trên trang | Mặc định <n> dòng/trang, hiển thị “<nhãn tổng số bản ghi>” | Low |
| Kiểm tra chọn số dòng trên trang (<các lựa chọn>) | Hiển thị đúng số dòng đã chọn, cập nhật tổng số và số trang | Low |
| Kiểm tra chuyển trang trước / sau / số trang | Chuyển đúng trang | Low |

Kiểm tra hiển thị dữ liệu (nhóm H2, **mỗi cột 1 case**):

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra hiển thị đúng <Tên cột> | - Hiển thị đúng dữ liệu (DB bổ sung sau khi test)<br>- <quy tắc hiển thị riêng theo SRS nếu có: định dạng dd/mm/yyyy, cách tính…> | High |

> Kết quả mong đợi của case hiển thị dữ liệu ghi đúng câu `- Hiển thị đúng dữ liệu (DB bổ sung sau khi test)`, **không ghi tên bảng / cột**. Chỉ thêm dòng quy tắc khi SRS có quy tắc hiển thị riêng (định dạng, cách tính, giá trị khi trống). Tên bảng / cột chỉ dùng trong case “Kiểm tra dữ liệu lưu trong DB”.

## 13. Thao tác trên dòng theo trạng thái

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra hiển thị thao tác với bản ghi trạng thái <A/B> | Hiển thị các thao tác <…> | High |
| Kiểm tra hiển thị thao tác với bản ghi trạng thái <C/D> | Chỉ hiển thị <…>; không hiển thị <…> | High |

## 14. Button có popup xác nhận (nhóm H1 'Button "<Tên nút>"')

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra nhấn <nút> khi <điều kiện chưa hợp lệ> | Hiển thị “<thông báo>”; không <thực hiện> | High |
| Kiểm tra nhấn <nút> khi hợp lệ | Hiển thị popup “<tiêu đề> — <nội dung>” gồm nút <…> / <…> | High |
| <Hành động> thành công khi nhấn <nút xác nhận> tại popup | - <Thay đổi dữ liệu / trạng thái><br>- Ghi lịch sử “<…>” (nếu có)<br>- Hiển thị toast “<…>” | High |
| <Hành động> thất bại khi nhấn <Đóng/Hủy> tại popup | Đóng popup, <dữ liệu/trạng thái> không thay đổi | High |

## 15. Button không có popup (Lưu nháp, Quay lại…)

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra <nút> khi chưa nhập hợp lệ các trường thông tin | Hiển thị error message dưới trường tương ứng; không lưu | High |
| Kiểm tra <nút> khi đã nhập hợp lệ | <Kết quả theo SRS> | High |
| (Quay lại/Đóng) Đóng khi đã nhập dữ liệu | Đóng form, không lưu thay đổi, quay về <màn> | High |
| (Quay lại/Đóng) Đóng khi chưa nhập dữ liệu | Đóng form, quay về <màn> | High |

## 16. Popup chọn dữ liệu (nhóm H1 "Popup <tên>")

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Kiểm tra giao diện popup | Tiêu đề “<…>”, ô tìm kiếm placeholder “<…>”, các cột <…>, các nút <…> | Medium |
| Tìm kiếm trong popup (hoa thường, một phần, trim) | Lọc đúng | High |
| Kiểm tra dữ liệu được phép hiển thị trong popup | Chỉ hiển thị <điều kiện theo SRS> | High |
| Kiểm tra chọn nhiều / tích – bỏ tích | <…> | High |
| Nhấn <nút thêm> khi chưa chọn | Hiển thị “<…>” | High |
| Nhấn <nút thêm> khi đã chọn | Thêm vào danh sách, đóng popup, toast “<…>” | High |
| Nhấn Hủy (đã chọn / chưa chọn) | Đóng popup, không thêm | High |

## 17. Màn Xem / Sửa: nhóm "Validate Dữ liệu"

Với **mỗi trường** trên form: `Kiểm tra hiển thị đúng <Tên trường>` → mong đợi `- Hiển thị đúng dữ liệu (DB bổ sung sau khi test)` (thêm dòng định dạng nếu SRS có quy tắc riêng, không ghi tên bảng / cột). Ưu tiên High.
Màn Xem thêm: toàn bộ trường Disabled, ẩn các nút lưu/sửa, chỉ còn nút Quay lại.

## 18. Nhóm hay bị quên: chỉ viết khi màn hình có chức năng tương ứng

Chỉ dùng dòng nào màn hình thực sự có (có phân quyền riêng, có lịch sử xử lý, có trạng thái, có tác động sang màn khác…). Không có thì bỏ qua.

| Nhóm | Case gợi ý |
|---|---|
| Phân quyền | Tài khoản không có vai trò <…> không thấy menu / không mở được URL trực tiếp; mỗi vai trò chỉ thấy thao tác của mình |
| Ảnh hưởng liên màn hình | Sau <hành động>, bản ghi xuất hiện / cập nhật ở <màn khác> với trạng thái <…> |
| Lịch sử xử lý | Hành động nào ghi lịch sử, hành động nào không (theo SRS) |
| Dữ liệu biên | Danh sách rỗng; tên rất dài (xuống dòng/tooltip); xóa bản ghi cuối cùng của trang cuối |
| Luồng trạng thái | Mỗi chuyển trạng thái trong SRS (A → B) có ít nhất 1 case; trạng thái không được phép thì không có thao tác |

## 19. Endpoint API (nhóm H1 `<METHOD> <path>`, VD `POST /api/v1/orders`)

Dùng khi test API. Mỗi endpoint một nhóm H1, viết hết case của endpoint rồi mới sang endpoint sau, theo thứ tự trong đặc tả (OpenAPI / Postman / mục API của SRS). Chỉ lấy case endpoint thực sự có (VD không có phân trang thì bỏ case phân trang). Mã HTTP và câu thông báo lỗi lấy **nguyên văn** từ SRS / đặc tả; không có thì đưa vào "Câu hỏi cho BA", không tự đoán.

| Tên case | Mong đợi | Ưu tiên |
|---|---|---|
| Gọi `<endpoint>` với dữ liệu hợp lệ | - HTTP `<200/201/204>`<br>- Body đúng schema (`<các trường bắt buộc, kiểu dữ liệu>`), giá trị khớp dữ liệu gửi | High |
| Thiếu trường bắt buộc `<tên trường>` (mỗi trường 1 case, hoặc gộp theo SRS) | - HTTP `<400/422>`<br>- Thông báo “<…>” chỉ đúng trường thiếu | High |
| Sai kiểu / định dạng `<tên trường>` (chuỗi vào số, ngày sai định dạng, email sai…) | - HTTP `<400/422>`, thông báo “<…>” | High |
| Vượt độ dài / giá trị biên `<tên trường>` (max, max+1, min, min−1, rỗng, 0, âm) | - Trong biên: thành công; ngoài biên: HTTP `<400/422>`, thông báo “<…>” | High |
| Ký tự đặc biệt / HTML / SQL injection trong trường chuỗi | - Lưu đúng dạng text hoặc bị từ chối theo SRS; không lộ lỗi hệ thống (stack trace, câu SQL) | Medium |
| Không gửi token / thông tin xác thực | - HTTP `401`, thông báo “<…>” | High |
| Token sai / hết hạn | - HTTP `401`, thông báo “<…>” | High |
| Tài khoản không có quyền `<vai trò>` | - HTTP `403`; không trả về / không thay đổi dữ liệu | High |
| Truy cập dữ liệu của đơn vị / người dùng khác (đổi id trên URL) | - HTTP `403/404` theo SRS; không lộ dữ liệu | High |
| `<id>` không tồn tại | - HTTP `404`, thông báo “<…>” | High |
| Trùng dữ liệu (mã / khoá đã tồn tại) | - HTTP `409` (hoặc theo SRS), thông báo “<…>”, không tạo bản ghi | High |
| Sai method (VD `GET` vào endpoint chỉ nhận `POST`) | - HTTP `405` | Low |
| Body không phải JSON hợp lệ / sai `Content-Type` | - HTTP `400/415`, không lộ lỗi hệ thống | Medium |
| (Danh sách) Phân trang `page`, `size` (mặc định, biên, giá trị âm) | - Đúng số bản ghi, tổng số; ngoài biên trả lỗi hoặc giá trị mặc định theo SRS | Medium |
| (Danh sách) Sắp xếp `sort` / lọc `<tham số>` | - Kết quả đúng thứ tự / điều kiện lọc; tham số không hợp lệ xử lý theo SRS | High |
| (PUT / DELETE) Gọi lại cùng request lần 2 (idempotency) | - PUT: kết quả như lần 1, không sinh bản ghi mới; DELETE: `404` hoặc `204` theo SRS | Medium |
| Kiểm tra dữ liệu lưu trong DB khi `<endpoint>` thành công (endpoint làm thay đổi dữ liệu) | - Bản ghi trong `<bảng>` có giá trị từng cột khớp request; cột hệ thống (người tạo, ngày tạo, trạng thái) đúng; bảng liên quan cập nhật đúng | High |
| Kiểm tra dữ liệu trong DB khi `<endpoint>` thất bại | - DB không thay đổi, không sinh bản ghi rác | High |
| Thời gian phản hồi (nếu SRS có yêu cầu) | - ≤ `<n>` ms | Medium |

> Test case API: cột D ghi các bước gồm method, URL, header (không ghi giá trị token, ghi `Authorization: Bearer <token>`), body; cột E ghi dữ liệu body cụ thể. Checklist: để trống cột D, dữ liệu mẫu ở cột C.
