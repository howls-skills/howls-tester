---
name: run-checklist
description: Chạy test (thực thi checklist/test case .xlsx) trên ứng dụng của dự án — web bằng Playwright, API bằng HTTP (curl hoặc công cụ dự án dùng) — và điền kết quả Pass/Fail/N/A vào file. Dùng khi người dùng nói "chạy test", "test checklist", "chạy test case", "test màn hình …", "test API", "chạy test API", "thực hiện test theo file …", hoặc đưa file checklist/test case + SRS và muốn có kết quả test.
---

# Chạy test theo checklist / test case

Thực thi từng case trong file checklist/test case trên ứng dụng (web/API), đối chiếu với **SRS (chuẩn)** + quyết định BA, ghi kết quả vào file.

Cấu hình dự án (`app_types`, `testlog_dir`, `tester`, `tmp_dir`; web: `site_url`, `auth_state`; API: `api`; kiểm tra DB: `db`) đọc từ `.howls-tester.json` ở thư mục làm việc; thiếu thì hỏi một lần rồi ghi file. Schema và quy ước chung: `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md`.

## 1. Chuẩn bị

1. Xác định: file checklist/test case, sheet cần test, file SRS tương ứng (và đặc tả API nếu test API), menu trên site (web). Thiếu thông tin nào thì hỏi người dùng.
2. Đọc SRS phần màn hình đang test (giới hạn ký tự, message, quy tắc nghiệp vụ) và các quyết định BA đã có trong sheet `Note` của file (hoặc người dùng cho biết).
3. **So khớp checklist với SRS trước khi chạy**: liệt kê các case trong checklist mà SRS **không mô tả**, tra tiếp ở sheet `Note` (xem mục 3). Case nào Note cũng không có thì hỏi người dùng gom một lần trước khi test, không để tới lúc chạy mới hỏi lẻ tẻ.
4. Web: mở trình duyệt, maximize, kiểm tra còn đăng nhập theo `shared/conventions.md` mục 3 (hết phiên thì để người dùng tự đăng nhập, không hỏi/lưu mật khẩu).
   API: kiểm tra `api.base_url` và biến môi trường `api.token_env` đã có (chỉ kiểm tra có/không, không in giá trị) theo `shared/conventions.md` mục 4.
5. Tạo folder bằng chứng lỗi `<testlog_dir>/<Nhóm nghiệp vụ>/Screenshots/<Tên menu trên site hoặc nhóm API>/`.
6. Ghi vào xlsx theo quy tắc ở `shared/conventions.md` mục 2 (file có ảnh → không lưu bằng openpyxl, sửa XML, sao lưu `.bak`, nhắc đóng Excel).

## 2. Chạy từng case

- Chạy lần lượt theo thứ tự trong sheet. Tra Testcase_ID bằng `python "${CLAUDE_PLUGIN_ROOT}/shared/testcase_id.py" <checklist.xlsx> "<Tên sheet>" ["từ khóa" | số dòng]`.
- Kết quả mong đợi lấy theo **SRS/BA**, không theo code; lệch code–SRS ⇒ theo SRS (là lỗi tiềm năng).
- Case web: thao tác trên trình duyệt bằng Playwright MCP.
- Case API: gọi HTTP theo `shared/conventions.md` mục 4 — dùng `api.tool` nếu dự án đã chọn, không thì `curl` (hoặc `python` `urllib.request`); đối chiếu mã HTTP, header, body với kết quả mong đợi. Token đọc từ biến môi trường `api.token_env`; **không in, không lưu** token / mật khẩu ở bất cứ đâu.
- Case kiểm tra DB: truy vấn theo `db.query_hint` (chỉ câu `SELECT`); không có thông tin DB thì hỏi người dùng hoặc để trống kết quả và ghi chú "Chưa kiểm tra DB".
- Không sửa/xóa dữ liệu trên ứng dụng khi người dùng chưa cho phép; dữ liệu test tự tạo dùng tiền tố `TESTCLAUDExx` và dọn sau khi xong (báo lại cái nào không xóa được).
- Case Fail → lưu bằng chứng bằng skill **`bug-screenshot`**: web chụp ảnh khung đỏ + ghi chú đỏ; API lưu request + response ra file `.txt` / `.json`; tên file = Testcase_ID.

## 3. Case có trong checklist nhưng SRS không có — KHÔNG tự đánh N/A

- Nếu một case trong checklist/test case mà SRS **không mô tả** chức năng/quy tắc đó → **không được tự động đánh N/A**, cũng không tự suy ra luồng để đánh Pass/Fail.
- **Bước 1 — tìm ở sheet `Note`** của chính file checklist/test case (sheet ghi chú nghiệp vụ, quyết định BA…). Đọc toàn bộ sheet, kể cả ảnh/ghi chú nếu có (file có ảnh → chỉ đọc, không lưu lại bằng openpyxl). Tìm thấy luồng cho case đó → chạy theo Note, ghi chú kết quả dẫn nguồn "theo sheet Note" khi case Fail/N/A.
- **Bước 2 — Note không có (hoặc sheet trống/không có sheet Note, hoặc Note mơ hồ/mâu thuẫn với SRS)** → **hỏi lại người dùng luồng nghiệp vụ** của case đó. Mỗi câu hỏi ghi rõ: sheet + Testcase_ID + tên case, màn hình/chức năng/control, SRS đã kiểm tra ở mục/trang nào mà không thấy, hành vi thực tế đang thấy trên ứng dụng (nếu đã xem).
- Để trống kết quả các case này cho tới khi người dùng trả lời. Sau khi có câu trả lời: chạy theo luồng người dùng xác nhận; chỉ đánh N/A khi **người dùng xác nhận** case không áp dụng.
- **Bước 3 — ghi câu hỏi + câu trả lời vào sheet `Note`**: mỗi câu hỏi nghiệp vụ / phân tích tài liệu mà người dùng đã trả lời phải được ghi vào sheet Note của chính file đang test (bảng `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI`: STT | Chức năng | Câu hỏi | Hệ thống hiện tại | Đề xuất | Trả lời | Ngày trả lời | Case liên quan), bằng `python "${CLAUDE_PLUGIN_ROOT}/skills/srs-checklist/scripts/ghi_note.py" qa.json` (quy tắc và mẫu `qa.json`: skill `srs-checklist` mục 1b). Cột "Case liên quan" = Testcase_ID của case đã hỏi. Script sửa XML trực tiếp nên không mất ảnh; nhắc người dùng đóng file trong Excel. Lần chạy sau tra lại ở Bước 1, không hỏi lại câu đã có trong Note.

## 4. Ghi kết quả vào file

| Cột | Quy tắc |
|---|---|
| Kết quả (Chrome "Lần 1", thường cột J; lần test lại ghi "Lần 2", "Lần 3") | `Pass` / `Fail` / `N/A` (N/A chỉ khi người dùng đã xác nhận — mục 3) |
| Ghi chú | **Case Pass: để trống, không điền ghi chú.** Case Fail: mô tả ngắn thực tế vs mong đợi (SRS) + tên file bằng chứng (Testcase_ID). Case chưa chắc là lỗi: bắt đầu bằng `Cần xác nhận:`. Case N/A: lý do người dùng xác nhận. |
| Tên lỗi / Mô tả lỗi / Các bước thực hiện (nhóm cột của bug, sau "Ghi chú") | Chỉ case Fail: tên lỗi ngắn; mô tả thực tế vs mong đợi (SRS); các bước đánh số để tái hiện (API: method, URL, body, mã HTTP nhận được). Skill `test-report` lấy bảng lỗi từ các cột này. |
| Mức độ nghiêm trọng lỗi | Case Fail: đề xuất mức độ (VD Fatal / Medium / Cosmetic) nếu người dùng muốn; không chắc thì để trống. |
| **Mã bug** | **Không điền.** Cột này để người dùng tự điền tay (mã bug trên hệ thống quản lý lỗi của dự án). |
| Người test / Ngày test | `tester` trong config / ngày chạy (dd/mm/yyyy), hoặc theo người dùng cung cấp. |

Tìm cột theo **tiêu đề** ở dòng header, không giả định vị trí cột.

## 5. Báo cáo sau khi chạy

1. Tổng hợp: số case Pass / Fail / N/A / chưa chạy (đang chờ người dùng trả lời mục 3).
2. Danh sách câu hỏi nghiệp vụ còn treo (nếu có); số câu hỏi – trả lời đã ghi vào sheet Note (mục 3, Bước 3).
3. Bảng lỗi 4 cột: **STT | Tên lỗi | Mô tả lỗi | Các bước thực hiện**, kèm Testcase_ID + tên file bằng chứng mỗi lỗi; case chưa chắc là lỗi ghi rõ "Cần xác nhận".
4. Dữ liệu test còn để lại trên ứng dụng.
5. Gợi ý người dùng chạy skill **`test-report`** để sinh file báo cáo kết quả kiểm thử (.md) từ file vừa chạy.
