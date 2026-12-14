# Changelog

Format theo [Keep a Changelog](https://keepachangelog.com), version theo [Semantic Versioning](https://semver.org).

## [Unreleased]

## [7.0.0] - 2026-12-15

### Changed

- **BREAKING:** `tester-report` xuất báo cáo HTML thay cho Markdown, tên mặc định `Report_{feature}_{date}.html` (`report_name` trong `.howls-tester.json` vẫn đổi được). Báo cáo dùng khung HTML chung của howls-lib (sáng / tối, mục lục tự sinh), mở đầu bằng đoạn tóm tắt dễ hiểu và nhãn kết luận nghiệm thu (Đạt / Đạt có điều kiện / Không đạt) ngay đầu trang.
- Báo cáo có biểu đồ tròn Mermaid cho Pass / Fail / N/A / chưa test; ảnh bằng chứng (png, jpg, gif, webp) hiện thẳng trong báo cáo kèm chú thích Testcase_ID và tên lỗi, file bằng chứng khác (mp4, .txt, .json…) vẫn là link; kết luận nghiệm thu ghi thêm vào `<meta name="howl:verdict">` để PM đọc bằng máy.
- `tester-testcase` đọc SRS / design của BA ở `.howl/ba/srs/<slug>.html`, `.howl/ba/design/<slug>.html`; file `.md` của run cũ vẫn đọc được.
- Cần howls-lib bản có `assets/doc-shell.html`; thiếu thì `build_report.py` dừng với mã thoát 2.

## [6.1.0] - 2026-12-14

### Added

- `tester-run`: `scripts/ghi_ket_qua.py` ghi Pass/Fail/N/A + ghi chú / cột lỗi theo tiêu đề cột, sửa XML giữ ảnh, `.bak`, chặn file đang mở, cưỡng chế luật (Pass không ghi chú, Fail/N/A phải có ghi chú); `scripts/gom_bug.py` in bug batch kế tiếp từ case Fail chưa vào batch (bỏ `Cần xác nhận:`, `--apply` mới ghi); `scripts/retest_prep.py fix-NN` in danh sách retest + cột Lần kế tiếp, ghi Status `fixed` / `wontdo` / `verified` / `reopened`.
- `tester-report`: `build_report.py --batches .howl/tester/batches` thêm mục trạng thái bug theo batch và **Kết luận nghiệm thu** (Đạt / Đạt có điều kiện / Không đạt) tự động.
- `tester-evidence`: `scripts/api_evidence.py` ghi file bằng chứng API từ đầu ra `curl -i`, tự che Authorization / Cookie / khoá / token / JWT, bỏ Set-Cookie, rút gọn body > 200 dòng.
- Mọi script mới có `--self-check`; `tests/smoke_test.py` chạy chúng và luồng ghi kết quả → gom bug → retest → báo cáo trên template thật (kiểm giữ ảnh).

### Changed

- **Phụ thuộc skill `howls-lib`** (cài cạnh các skill hoặc biến `HOWLS_LIB`): `testcase_id.py` (4 bản trùng), phần sửa XML của `ghi_note.py` (`xlsx_xml.py`), đọc bảng batch (`batch_table.py`), kiểm `.howls-tester.json` (`tester_config.py check`) chuyển sang đó. Lệnh tra ID: `<SKILL_DIR>/../howls-lib/scripts/testcase_id.py`.
- `conventions.md` còn một bản ở `tester-run/references/` (bỏ `shared/conventions.md` và 3 bản chép); `ghi_note.py` còn một bản ở `tester-testcase` (tester-run gọi sang).
- `tester-run` SKILL.md 85 → 60 dòng, `tester-evidence` 103 → 89 dòng: bước tất định thay bằng lệnh gọi script.

## [6.0.0] - 2026-12-04

### Added

- `tester-testcase`: nhánh nhanh (fast-path) cho `--level happy` — đọc thẳng mục `## Acceptance`, `## Interfaces`, bảng dữ liệu (kể cả `## Technical notes & Test seams` nhúng trong SRS) và `references/build-xlsx.md`, **không nạp** `bo-case-chuan.md` (17 KB) hay `test-common.md` (15 KB), giảm ~8K token mỗi lượt viết checklist mức `happy`.

### Changed

- **BREAKING:** đặt `disable-model-invocation: true` (+ `agents/openai.yaml`) cho `tester-testcase`, `tester-evidence` và `tester-report` để giảm always-loaded context load; rút gọn `description` của `tester-run` ≤ 240 ký tự.
- Đồng bộ mô tả mặc định của `level` giữa `tester-testcase` và `shared/conventions.md` (`happy` theo rủi ro trong `pm-orchestrate`, `normal` khi chạy độc lập).

## [5.0.1] - 2026-11-24

### Changed

- README: account agy gọi bằng `howl agy` thay cho `hag`.

## [5.0.0] - 2026-11-19

### Changed

- **BREAKING:** trình duyệt test web không còn tự chuyển sang Playwright khi Orca không chạy. Thứ tự chọn: dòng `Browser:` trong brief của PM, rồi khoá `browser` trong `.howls-tester.json`, rồi `orca`. Playwright chỉ dùng khi brief hoặc khoá đó ghi rõ. Driver đã chọn lỗi thì tester không tự đổi: chạy theo brief thì báo `STATUS: BLOCKED`, chạy độc lập thì hỏi người dùng một lần rồi ghi khoá `browser`.
- Khoá `level` trong `.howls-tester.json`: ghi rõ rằng khi có giá trị thì nó thắng mức `pm-orchestrate` đề xuất theo rủi ro ở Gate 1; muốn dùng mức theo rủi ro thì để trống.

## [4.2.0] - 2026-11-18

Cô đọng: mỗi luật một chủ. Không đổi script, tên cột, tên sheet hay lời case.

### Changed

- `conventions.md` là chủ của: không điền cột Mã Bug, lệnh tra `Testcase_ID`, không lưu ảnh bằng openpyxl, tiền tố dữ liệu test `TESTCLAUDE`. Định nghĩa mức độ lỗi chép nguyên văn từ `pm-orchestrate` `handoff.md`, kèm một dòng ánh xạ riêng của tester.
- `tester-testcase`: `SKILL.md` 199 → 147 dòng; bảng hỏi đáp 5 cột chuyển về `note-qa.md`; phần "sửa ở đâu" chuyển sang `CLAUDE.md` của repo.
- `bo-case-chuan.md`, `test-common.md`: câu chỉ dẫn chuyển sang tiếng Anh, lời case tiếng Việt giữ nguyên từng byte.
- Audit độ phủ chỉ còn hai mức `block | nit`; dòng SRS thiếu case là `block`.
- Mô tả của 4 skill rút từ ~790–940 xuống ≤ 450 ký tự.

### Fixed

- `writing-rules.md` hết mâu thuẫn về "Hiển thị đúng dữ liệu": cụm này chỉ dùng ở các dòng hiển thị dữ liệu mà bộ case chuẩn §12 / §17 định nghĩa; các case khác nêu dữ liệu cụ thể trên màn hình, không nêu bảng / cột (trừ case kiểm CSDL).
- `tester-run retest`: dòng bug mà fix batch không liệt kê thì giữ `open` (trước đây nhắc tới mục "Not fixed" không có trong định dạng batch); `tester-report` ghi rõ `fixed` là chưa retest xong.
- `tester-testcase`: nêu đủ cả hai tên file `Checklist_` và `TestCase_`.

## [4.1.0] - 2026-11-13

### Added

- Test web bằng trình duyệt **Orca** (ưu tiên, chạy được từ mọi agent CLI qua shell): mỗi dự án một profile `howl-<project>` scope `isolated` (không bao giờ test trên profile `default` nhập từ Chrome thật), một tab mỗi tester, đặt viewport thay cho bước maximize, OTP / 2FA / captcha / SSO / passkey thì người dùng đăng nhập tay trên tab Orca và phiên giữ trong profile. Playwright MCP thành phương án dự phòng (Claude: `.mcp.json` do `pm-init` ghi; codex và agy: `install.sh --playwright` của repo marketplace, wrapper `~/.howl/bin/playwright-mcp.sh`; tester song song ghim profile bằng `HOWL_PW_PROFILE`).
- Khoá `browser` (`orca` | `playwright`) trong `.howls-tester.json`; không khai báo thì dùng `orca` khi `orca status --json` báo runtime sẵn sàng, ngược lại `playwright`; dòng `Browser:` trong brief của PM thắng. Thiếu `site_url` thì lấy `envs.test.url` trong `.howl/config.yaml`.
- `tester-evidence`: nhánh Orca — đo khung phần tử lỗi bằng `orca eval`, chụp `orca screenshot`, vẽ khung đỏ + ghi chú đỏ bằng `annotate_image.py` (ảnh tính theo CSS pixel nên toạ độ khớp).
- `tester-run`: `argument-hint`; checklist có môi trường / viewport thứ hai thì đặt viewport (hoặc thiết bị) trước khi chạy các cột đó.

### Changed

- Link cài đặt và link repo trỏ về GitHub (`github.com/howls-skills`, nguồn chuẩn); scm là bản dự phòng.
- Hướng dẫn trong SKILL.md, reference và `CLAUDE.md` chuyển sang tiếng Anh; nội dung sản phẩm (tiêu đề cột, tên sheet, mẫu ghi chú, bảng Note, batch bug) và thông báo script giữ tiếng Việt.
- `tester-testcase`: hướng dẫn bằng tiếng Anh, tách thành `references/note-qa.md`, `writing-rules.md`, `build-xlsx.md`, `audit.md` (SKILL.md ≤ 200 dòng).
- `tester-run retest`: trước khi chạy, đặt Status `fixed` trong batch bug cho mọi dòng batch fix trả lời `fixed`, rồi mới đánh `verified` / `reopened` theo từng case.
- Thống nhất placeholder thư mục `<business-group>` (trước đây lẫn `<Phân hệ>` và `<Nhóm nghiệp vụ>`).
- Script chạy bằng `python` (Python 3 có openpyxl, Pillow tuỳ chọn); máy không có lệnh `python` thì dùng `python3`.

### Fixed

- "Thư mục làm việc" của Tester là gốc dự án (git top level) kể cả khi pane tester được mở ở `<root>/.howl`; trước đây đường dẫn tương đối có thể rơi vào `.howl/.howl/`.
- Tiêu đề batch bug là `# Bug batch bug-NN — <feature slug>`, khớp `handoff.md` của pm-orchestrate; trước đây thiếu slug nên `pm-bug-sync export <slug>` không lọc được batch của tester.
- `build_checklist.py` không còn ghi đè file đã có và tự tạo thư mục cha.
- `ghi_note.py` phát hiện file khoá Excel `~$…xlsx` (file đang mở) và không còn lỗi khi gặp câu hỏi lặp lại.
- `build_report.py` không còn tính giá trị kết quả lạ là Pass.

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
