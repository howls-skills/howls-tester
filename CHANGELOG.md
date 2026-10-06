# Changelog

Format theo [Keep a Changelog](https://keepachangelog.com), version theo [Semantic Versioning](https://semver.org).

## [1.1.0] - 2026-10-06

### Changed

- Đầu ra mặc định (checklist, bằng chứng lỗi, báo cáo) ghi vào `.howl/tester/` trong thư mục làm việc; `testlog_dir` thành khoá tuỳ chọn, chỉ cần khi muốn để chỗ khác (cấu hình cũ có `testlog_dir` vẫn chạy như trước).

## [1.0.0] - 2026-10-06

### Added

- Skill `srs-checklist`: viết checklist hoặc test case Excel cho ứng dụng web (theo từng control) và/hoặc API (theo từng endpoint, bộ case API chuẩn: happy path, validate, biên, xác thực, phân quyền, not found, trùng, phân trang, idempotency, kiểm tra DB) từ SRS và/hoặc đặc tả API (OpenAPI, Postman) theo template cố định (nhúng trong `build_checklist.py`), viết theo từng control của SRS với bộ case chuẩn + thư viện `TEST_common`, có case kiểm tra DB; ghi câu hỏi phân tích tài liệu + câu trả lời vào sheet Note bằng `ghi_note.py` (sửa XML, giữ ảnh, sao lưu `.bak`).
- Skill `run-checklist`: chạy checklist / test case — web bằng Playwright, API bằng HTTP (công cụ dự án dùng hoặc `curl`, token đọc từ biến môi trường, không in/lưu bí mật) — điền Pass/Fail/N/A, ghi chú và thông tin lỗi (Tên lỗi, Mô tả lỗi, Các bước) theo tiêu đề cột; case SRS không mô tả thì tra sheet Note rồi hỏi người dùng, không tự đánh N/A.
- Skill `bug-screenshot`: lưu bằng chứng lỗi theo Testcase_ID — web: ảnh có khung đỏ + ghi chú đỏ (overlay Playwright hoặc `annotate_image.py` cho ảnh có sẵn); API: file `.txt`/`.json` request + response, che thông tin xác thực.
- Skill `test-report`: sinh báo cáo kết quả kiểm thử Markdown từ checklist đã chạy (`build_report.py`): tổng hợp theo sheet và theo độ ưu tiên, % đã test, % pass, bảng lỗi kèm link bằng chứng (ảnh hoặc request + response, đánh dấu thiếu bằng chứng), case cần xác nhận, case chưa test, số câu hỏi – trả lời trong Note; không ghi đè báo cáo cũ (`_v2`, `_v3`…).
- Cấu hình từng dự án qua `.howls-tester.json` ở thư mục làm việc (`project`, `file_prefix`, `testlog_dir`, `tester`, `app_types`, `stack`, `source_dir`, `db`, `api`, `site_url`, `auth_state`, `tmp_dir`, `report_name`; không lưu mật khẩu / token); thiếu thì skill hỏi một lần rồi ghi file.
- `shared/conventions.md` (schema config, quy tắc sửa xlsx không mất ảnh, mở trình duyệt maximize + đăng nhập, gọi API an toàn) và `shared/testcase_id.py` (tính Testcase_ID theo công thức cột A) dùng chung cho các skill.
- `tests/smoke_test.py`: chạy thật các script trên file mẫu (sinh checklist / test case, ghi – đọc – cập nhật Note, Testcase_ID, báo cáo, khoanh ảnh).
