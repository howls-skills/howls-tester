---
name: tester-run
description: Vai Tester — chạy test blackbox theo checklist / test case .xlsx trên ứng dụng đang chạy (web bằng Playwright, API bằng HTTP), ghi kết quả Pass/Fail/N/A vào file ngay sau từng case, gom case Fail thành batch bug `.howl/tester/batches/bug-NN.md` gửi PM, và `retest <fix-NN>` chạy lại các bug dev đã sửa theo batch fix `.howl/dev/fixes/fix-NN.md`. Dùng khi người dùng hoặc PM nói "chạy test", "test checklist", "chạy test case", "test màn hình …", "test API", "test feature đã ready", "retest fix-NN", "kiểm tra lại bug đã sửa", hoặc đưa file checklist/test case + SRS và muốn có kết quả test. Lệnh `run <file.xlsx> [<sheet>]` · `retest <fix-NN>`. Không dùng cho viết test case (tester-testcase), unit test hay sửa bug (dev-implement, dev-bugfix), đọc source code, deploy môi trường test (devops-deploy).
---

# Chạy test theo checklist / test case

`<SKILL_DIR>` = thư mục chứa SKILL.md này; `references/`, `scripts/`, `assets/` tính từ đó. Skill tự đủ, không cần thư mục plugin.

Override dự án: có `.claude/skills/tester-run-x-*/SKILL.md` thì đọc trước, luật trong đó thắng file này (quy tắc đặt tên: xem pm-evolve (howls-pm) references/constitution.md).

Thực thi từng case trong file checklist/test case trên ứng dụng đang chạy (web/API), đối chiếu với **SRS (chuẩn)** + quyết định BA, ghi kết quả vào file ngay sau từng case. **Blackbox**: không đọc source code, không đoán nguyên nhân lỗi; chỉ ghi thao tác, mong đợi, thực tế, bằng chứng.

Trong run của `pm-orchestrate`: chỉ test feature PM đã đánh dấu `ready` (đã deploy lên môi trường test); nhiều module chạy song song thì mỗi pane một file checklist, không ghi chung một file.

Cấu hình dự án (`app_types`, `testlog_dir`, `tester`, `tmp_dir`; web: `site_url`, `auth_state`; API: `api`; kiểm tra DB: `db`) đọc từ `.howls-tester.json` ở thư mục làm việc; thiếu thì hỏi một lần rồi ghi file. Schema và quy ước chung: `references/conventions.md`.

## 1. Chuẩn bị

1. Xác định: file checklist/test case, sheet cần test, file SRS tương ứng (và đặc tả API nếu test API), menu trên site (web). Thiếu thông tin nào thì hỏi người dùng.
2. Đọc SRS phần màn hình đang test (giới hạn ký tự, message, quy tắc nghiệp vụ) và các quyết định BA đã có trong sheet `Note` của file (hoặc người dùng cho biết).
3. **So khớp checklist với SRS trước khi chạy**: liệt kê các case trong checklist mà SRS **không mô tả**, tra tiếp ở sheet `Note` (xem mục 3). Case nào Note cũng không có thì hỏi người dùng gom một lần trước khi test, không để tới lúc chạy mới hỏi lẻ tẻ.
4. Web: theo `references/conventions.md` mục 3 — Playwright MCP chạy qua wrapper `.howl/bin/playwright-mcp.sh` (profile bền theo dự án; chưa có → báo chạy `pm-init`), maximize, vào `site_url`; đã đăng nhập sẵn thì bỏ qua, gặp trang đăng nhập thì tự đăng nhập bằng `.howl/tester/.env` (chưa có → hỏi người dùng một lần rồi ghi file). Đăng nhập lỗi hoặc OTP / 2FA / captcha → dừng, để người dùng tự đăng nhập tay rồi mới chạy tiếp.
   API: kiểm tra `api.base_url` và biến môi trường `api.token_env` đã có (chỉ kiểm tra có/không, không in giá trị) theo `references/conventions.md` mục 4.
5. Tạo folder bằng chứng lỗi `<testlog_dir>/<Nhóm nghiệp vụ>/Screenshots/<Tên menu trên site hoặc nhóm API>/`.
6. Ghi vào xlsx theo quy tắc ở `references/conventions.md` mục 2 (file có ảnh → không lưu bằng openpyxl, sửa XML, sao lưu `.bak`, nhắc đóng Excel).

## 2. Chạy từng case

- Chạy lần lượt theo thứ tự trong sheet. Tra Testcase_ID bằng `python "<SKILL_DIR>/scripts/testcase_id.py" <checklist.xlsx> "<Tên sheet>" ["từ khóa" | số dòng]`.
- Kết quả mong đợi lấy theo **SRS/BA**, không theo hành vi hệ thống đang có; lệch ⇒ theo SRS (là lỗi).
- Case web: thao tác trên trình duyệt bằng Playwright MCP.
- Case API: gọi HTTP theo `references/conventions.md` mục 4 — dùng `api.tool` nếu dự án đã chọn, không thì `curl` (hoặc `python` `urllib.request`); đối chiếu mã HTTP, header, body với kết quả mong đợi. Token đọc từ biến môi trường `api.token_env`; **không in, không lưu** token / mật khẩu ở bất cứ đâu.
- Case kiểm tra DB: truy vấn theo `db.query_hint` (chỉ câu `SELECT`); không có thông tin DB thì hỏi người dùng hoặc để trống kết quả và ghi chú "Chưa kiểm tra DB".
- Không sửa/xóa dữ liệu trên ứng dụng khi người dùng chưa cho phép; dữ liệu test tự tạo dùng tiền tố `TESTCLAUDExx` và dọn sau khi xong (báo lại cái nào không xóa được).
- Case Fail → lưu bằng chứng bằng skill **`tester-evidence`**: web chụp ảnh khung đỏ + ghi chú đỏ; API lưu request + response ra file `.txt` / `.json`; tên file = Testcase_ID.

## 3. Case có trong checklist nhưng SRS không có — KHÔNG tự đánh N/A

- Nếu một case trong checklist/test case mà SRS **không mô tả** chức năng/quy tắc đó → **không được tự động đánh N/A**, cũng không tự suy ra luồng để đánh Pass/Fail.
- **Bước 1 — tìm ở sheet `Note`** của chính file checklist/test case (sheet ghi chú nghiệp vụ, quyết định BA…). Đọc toàn bộ sheet, kể cả ảnh/ghi chú nếu có (file có ảnh → chỉ đọc, không lưu lại bằng openpyxl). Tìm thấy luồng cho case đó → chạy theo Note, ghi chú kết quả dẫn nguồn "theo sheet Note" khi case Fail/N/A.
- **Bước 2 — Note không có (hoặc sheet trống/không có sheet Note, hoặc Note mơ hồ/mâu thuẫn với SRS)** → **hỏi lại người dùng luồng nghiệp vụ** của case đó (trong run của `pm-orchestrate`: hỏi PM, PM chuyển BA). Mỗi câu hỏi ghi rõ: sheet + Testcase_ID + tên case, màn hình/chức năng/control, SRS đã kiểm tra ở mục/trang nào mà không thấy, hành vi thực tế đang thấy trên ứng dụng (nếu đã xem).
- Để trống kết quả các case này cho tới khi người dùng trả lời. Sau khi có câu trả lời: chạy theo luồng người dùng xác nhận; chỉ đánh N/A khi **người dùng xác nhận** case không áp dụng.
- **Bước 3 — ghi câu hỏi + câu trả lời vào sheet `Note`**: mỗi câu hỏi nghiệp vụ / phân tích tài liệu mà người dùng đã trả lời phải được ghi vào sheet Note của chính file đang test (bảng `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI`: STT | Chức năng | Câu hỏi | Hệ thống hiện tại | Đề xuất | Trả lời | Ngày trả lời | Case liên quan), bằng `python "<SKILL_DIR>/scripts/ghi_note.py" qa.json` (quy tắc và mẫu `qa.json`: skill `tester-testcase` mục 1b). Cột "Case liên quan" = Testcase_ID của case đã hỏi. Script sửa XML trực tiếp nên không mất ảnh; nhắc người dùng đóng file trong Excel. Lần chạy sau tra lại ở Bước 1, không hỏi lại câu đã có trong Note.

## 4. Ghi kết quả vào file — ngay sau từng case

Xong một case là ghi kết quả của case đó vào file rồi mới sang case sau (không dồn tới cuối sheet), để phiên bị ngắt hay pane khác đọc vẫn thấy đúng tiến độ. File sinh bằng `build_checklist.py` (chưa có ảnh) ghi bằng openpyxl; file có ảnh theo `references/conventions.md` mục 2.

| Cột | Quy tắc |
|---|---|
| Kết quả (Chrome "Lần 1", thường cột J; lần test lại ghi "Lần 2", "Lần 3") | `Pass` / `Fail` / `N/A` (N/A chỉ khi người dùng đã xác nhận — mục 3) |
| Ghi chú | **Case Pass: để trống, không điền ghi chú.** Case Fail: mô tả ngắn thực tế vs mong đợi (SRS) + tên file bằng chứng (Testcase_ID). Case chưa chắc là lỗi: bắt đầu bằng `Cần xác nhận:`. Case N/A: lý do người dùng xác nhận. |
| Tên lỗi / Mô tả lỗi / Các bước thực hiện (nhóm cột của bug, sau "Ghi chú") | Chỉ case Fail: tên lỗi ngắn; mô tả thực tế vs mong đợi (SRS); các bước đánh số để tái hiện (API: method, URL, body, mã HTTP nhận được). Skill `tester-report` lấy bảng lỗi từ các cột này. |
| Mức độ nghiêm trọng lỗi | Case Fail: đề xuất mức độ (VD Fatal / Medium / Cosmetic) nếu người dùng muốn; không chắc thì để trống. |
| **Mã bug** | **Không điền.** Cột này để người dùng tự điền tay (mã bug trên hệ thống quản lý lỗi của dự án). |
| Người test / Ngày test | `tester` trong config / ngày chạy (dd/mm/yyyy), hoặc theo người dùng cung cấp. |

Tìm cột theo **tiêu đề** ở dòng header, không giả định vị trí cột.

## 5. Gom batch bug

Chạy xong một feature / sheet (hoặc PM yêu cầu) → gom mọi case Fail chưa nằm trong batch nào thành **một** file `.howl/tester/batches/bug-NN.md` (`NN` = số kế tiếp, 2 chữ số), định dạng ở `references/conventions.md` mục 5. Status ban đầu `open`.

- Mỗi case Fail một dòng; nhiều case cùng một lỗi gốc vẫn mỗi case một dòng (blackbox, không gộp theo phỏng đoán nguyên nhân).
- Severity: `block` = luồng chính không dùng được, mất / sai dữ liệu, lộ dữ liệu hoặc vượt quyền; `major` = sai quy tắc nghiệp vụ, validate, thông báo, trạng thái; `minor` = giao diện, chính tả, case Low.
- Case `Cần xác nhận:` không vào batch bug: là câu hỏi SRS, báo PM (→ BA) kèm Testcase_ID.
- Cột Source: case / bug đến từ ticket Jira mà user hoặc brief đưa → `jira:<KEY>`; còn lại `-`.
- Báo PM đường dẫn batch + số bug theo severity; không gửi thẳng cho dev.

## 6. `retest <fix-NN>`

1. Đọc `.howl/dev/fixes/fix-NN.md` (dòng Status `fixed`) và batch bug nó trả lời (`answers:` trong frontmatter, thường `bug-NN.md` cùng số).
   Dòng Status `wontdo` (dev đánh không phải bug / không sửa, lý do ở cột Root cause): không retest, đặt Status bug `wontdo`.
2. Chạy lại đúng các Testcase_ID đó theo các bước ghi trong batch bug; ghi kết quả vào cột lần test kế tiếp ("Lần 2", "Lần 3"…) ngay sau từng case (mục 4). Mức `carefully`: chạy lại thêm các case High cùng nhóm H1.
3. Cập nhật Status trong batch bug ngay sau từng case: Pass → `verified`; vẫn Fail → `reopened`, bằng chứng mới hậu tố chữ kế tiếp (`tester-evidence`), cột Actual ghi kết quả mới.
4. Bug nằm ở mục "Not fixed" của batch fix: giữ `open`, báo PM.
5. Lỗi mới phát hiện khi retest → batch bug mới (mục 5), không chèn vào batch cũ.

## 7. Báo cáo sau khi chạy

1. Tổng hợp: số case Pass / Fail / N/A / chưa chạy (đang chờ người dùng trả lời mục 3).
2. Danh sách câu hỏi nghiệp vụ còn treo (nếu có); số câu hỏi – trả lời đã ghi vào sheet Note (mục 3, Bước 3).
3. Batch bug vừa ghi (đường dẫn, số bug `block` / `major` / `minor`); với `retest`: số `verified` / `reopened` / `wontdo` / còn `open`.
4. Dữ liệu test còn để lại trên ứng dụng.
5. Gợi ý chạy skill **`tester-report`** để sinh báo cáo kết quả kiểm thử (.md) và kết luận nghiệm thu.
