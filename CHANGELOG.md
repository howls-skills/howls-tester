# Changelog

Format theo [Keep a Changelog](https://keepachangelog.com), version theo [Semantic Versioning](https://semver.org).

## [4.0.0] - 2026-10-14

### Changed

- Test web không còn chạy profile trống `--isolated`: Playwright MCP phải chạy qua wrapper `.howl/bin/playwright-mcp.sh` do `pm-init` (howls-pm) cài, mỗi dự án một profile Chrome bền `~/.howl/playwright-profiles/<project>` (bận → `<project>-2`, `-3`…; không xoá). Phiên đăng nhập giữ giữa các lần chạy: đã đăng nhập sẵn thì bỏ qua bước đăng nhập. Thiếu wrapper hoặc MCP trỏ profile thật → báo chạy `pm-init`, không test. `auth_state` thành tuỳ chọn.
- Batch fix: Status ∈ `fixed` | `wontdo` (dev đánh không phải bug / không sửa). `retest` bỏ qua dòng `wontdo` và đặt Status bug `wontdo`; `tester-report` thêm cột `wontdo`, liệt kê riêng, không tính vào kết luận nghiệm thu.

## [3.1.1] - 2026-10-12

### Changed

- README: thêm hướng dẫn cài bằng `npx skills` cho claude, codex, agy (project và global, kèm cấu hình agy global).

## [3.1.0] - 2026-10-12

### Changed

- Mỗi skill tự đủ, không phụ thuộc `${CLAUDE_PLUGIN_ROOT}`: cài lẻ vào `~/.agents/skills` (symlink sang `~/.claude/skills`) hay nạp bằng agy đều chạy. `conventions.md`, `testcase_id.py` (và `ghi_note.py` cho tester-run) được chép vào `references/` / `scripts/` của từng skill; SKILL.md gọi `<SKILL_DIR>/scripts/...`.

## [3.0.0] - 2026-10-07

### Changed

- Test web mặc định chạy trên **profile trống**: Playwright MCP phải chạy với `--isolated` (mỗi lần test một profile riêng, không đụng trình duyệt / phiên đang dùng hay tester khác); thiếu cờ thì không chạy trên profile thật (`shared/conventions.md` mục 3).
- Tester **tự đăng nhập** bằng tài khoản test trong `.howl/tester/.env` (`HOWL_LOGIN_USER`, `HOWL_LOGIN_PASSWORD`): lần đầu hỏi người dùng rồi ghi file (quyền `0600`, thêm vào `.gitignore`). Đăng nhập lỗi, tài khoản bị khoá, OTP / 2FA / captcha → dừng, không thử lại, người dùng tự đăng nhập tay.
- Batch bug thêm cột cuối `Source` (`-` hoặc `jira:<KEY>` khi case / bug đến từ ticket Jira); batch cũ thiếu cột coi như `-`. `tester-run` ghi cột này, `tester-report` đọc theo tên cột.

## [2.0.0] - 2026-10-07

### Changed

- Đổi tên skill theo vai (`<vai>-<chức năng>`), thư mục skill và đường dẫn `${CLAUDE_PLUGIN_ROOT}/skills/...` đổi theo:

  | Cũ | Mới |
  |---|---|
  | `srs-checklist` | `tester-testcase` |
  | `run-checklist` | `tester-run` |
  | `bug-screenshot` | `tester-evidence` |
  | `test-report` | `tester-report` |

- Tester làm blackbox: bỏ đọc source code; tên bảng / cột cho case kiểm tra DB lấy từ design BA (`.howl/ba/design/<slug>.md`), thiếu thì ghi vào "Cần hỏi BA" (thay "Cần hỏi dev"); bỏ danh sách "Sai lệch code – SRS".
- `tester-testcase`: nhận SRS gốc hoặc SRS của BA `.howl/ba/srs/<slug>.md`; thêm mức test `--level happy|normal|carefully` (mặc định `normal`, trước đây luôn viết đủ như `carefully`).
- `tester-run`: ghi kết quả vào file ngay sau từng case; gom case Fail thành batch bug `.howl/tester/batches/bug-NN.md` (`Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status`) gửi PM.
- `tester-evidence`: đường dẫn bằng chứng ghi vào cột Evidence path của batch bug.
- `tester-report`: thêm trạng thái bug theo batch và kết luận nghiệm thu (Đạt / Đạt có điều kiện / Không đạt).
- Mỗi skill đọc trước override dự án `.claude/skills/<skill>-x-*/SKILL.md` nếu có; luật trong override thắng.

### Added

- `tester-testcase audit <SRS> <file.xlsx>`: báo dòng SRS (acceptance, chuyển trạng thái, role × thao tác, quy tắc trường, thông báo, endpoint) chưa có case, mức block / should / nit (thay `ba-test-cases audit` của howls-ba).
- `tester-run retest <fix-NN>`: đọc batch fix `.howl/dev/fixes/fix-NN.md`, chạy lại đúng các case, đánh `verified` / `reopened` trong batch bug.
- Khoá `level` trong `.howls-tester.json`; mục 5 "Batch bug" trong `shared/conventions.md`.

### Removed

- Khoá `source_dir` và `stack` trong `.howls-tester.json` (chỉ dùng để đọc code).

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
