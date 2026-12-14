# howls-tester

Plugin Claude Code gồm **4 skill vai Tester (blackbox)**, dùng chung được cho nhiều dự án với ứng dụng **web và/hoặc API**, mọi ngôn ngữ / tech stack: viết checklist / test case Excel từ SRS hoặc đặc tả API theo mức test, chạy test trên ứng dụng đang chạy (web bằng trình duyệt Orca, hoặc Playwright khi brief / cấu hình ghi rõ; API bằng HTTP) và ghi kết quả ngay từng case, gom batch bug + retest theo batch fix của dev, lưu bằng chứng lỗi (ảnh khoanh đỏ, request + response), sinh báo cáo kết quả kiểm thử + kết luận nghiệm thu. Tester không đọc source code. Mọi thứ riêng của từng dự án (tên dự án, loại ứng dụng, mức test, tiền tố file, tester, URL web, base URL API, cách truy vấn DB) nằm trong file `.howls-tester.json` ở thư mục làm việc. Đầu ra (checklist, bằng chứng lỗi, báo cáo) mặc định ghi vào `.howl/tester/` (đổi bằng khoá `testlog_dir`); batch bug luôn ở `.howl/tester/batches/`.

## Skill

| Skill | Gọi khi nói | Việc |
|---|---|---|
| `tester-testcase` | "viết checklist", "viết test case", "viết checklist API", "tạo checklist từ SRS", "kiểm tra độ phủ test case" | Đọc SRS (gốc hoặc `.howl/ba/srs/<slug>.html`, bản `.md` của run cũ vẫn đọc được) / đặc tả API, viết checklist hoặc test case `.xlsx` theo template cố định và mức `happy` / `normal` / `carefully`, lần lượt từng control (web) hoặc từng endpoint (API); tên bảng / cột lấy từ design BA; ghi câu hỏi – trả lời vào sheet Note; `audit` báo dòng SRS chưa có case. |
| `tester-run` | "chạy test", "test checklist", "test màn hình …", "test API", "retest fix-NN" | Chạy từng case, ghi Pass/Fail/N/A ngay sau mỗi case; gom case Fail thành `.howl/tester/batches/bug-NN.md`; `retest <fix-NN>` chạy lại bug đã sửa theo `.howl/dev/fixes/fix-NN.md`, đánh `verified` / `reopened`, bỏ qua dòng `wontdo`. |
| `tester-evidence` | "chụp ảnh lỗi", "chụp bug", "khoanh đỏ lỗi", "lưu bằng chứng lỗi API" | Web: ảnh lỗi có khung đỏ + ghi chú đỏ; API: file request + response (che thông tin xác thực). Đặt tên theo Testcase_ID, lưu vào `Screenshots/<Tên menu hoặc nhóm API>/`, đường dẫn ghi vào batch bug. |
| `tester-report` | "tạo báo cáo test", "test report", "báo cáo kết quả kiểm thử", "nghiệm thu" | Sinh báo cáo HTML (`Report_{feature}_{date}.html`) từ checklist đã chạy: biểu đồ tròn Pass/Fail/N/A, thống kê theo sheet và độ ưu tiên, bảng lỗi kèm ảnh bằng chứng nhúng thẳng vào báo cáo, case cần xác nhận, case chưa test, trạng thái bug theo batch, kết luận nghiệm thu. |

Luồng: `tester-testcase` (từ SRS, sau Gate 1; mức `happy` chạy fast-path không nạp thư viện case nặng) → `tester-run` từng feature PM đánh dấu `ready` (gọi `tester-evidence` khi Fail) → batch bug → PM → dev (`dev-bugfix`) → batch fix → `tester-run retest fix-NN` → lặp tới hết bug `block` → `tester-report` (Gate 2). `tester-testcase`, `tester-evidence` và `tester-report` đặt `disable-model-invocation: true` để giảm tải context thường trực. Bàn giao luôn qua PM (`pm-orchestrate` của howls-pm); định dạng batch ở `skills/tester-run/references/conventions.md` mục 5 (cột `Source` = `jira:<KEY>` khi bug đến từ ticket Jira). Cột "Mã bug" trong checklist do tester tự điền tay sau khi log bug ở hệ thống quản lý lỗi của dự án.

Project override: có `.claude/skills/<skill>-x-*/SKILL.md` trong dự án thì skill đọc trước, luật trong đó thắng (quy tắc đặt tên: `pm-evolve` của howls-pm).

## Cài đặt

Cách khuyến nghị: script `install.sh` của repo marketplace [`github.com/howls-skills/howls-skills-marketplace`](https://github.com/howls-skills/howls-skills-marketplace) (thêm `--playwright` để đăng ký Playwright MCP cho codex và agy). Hoặc cài plugin trực tiếp cho Claude Code:

```bash
claude plugin marketplace add https://github.com/howls-skills/howls-skills-marketplace.git
claude plugin install howls-tester@howls-skills
```

Yêu cầu:

- Skill **howls-lib** cài cạnh các skill (`~/.agents/skills/howls-lib`, hoặc đặt biến `HOWLS_LIB`): chứa module dùng chung `testcase_id.py`, `xlsx_xml.py`, `batch_table.py`, `tester_config.py`; thiếu thì script dừng với mã 2.
- Python 3 có `openpyxl` (mọi script xlsx) và `Pillow` (chỉ `annotate_image.py`), VD conda base: `conda install openpyxl pillow` hoặc `pip install openpyxl pillow`. Lệnh `python` trong SKILL.md phải trỏ tới Python này; máy không có lệnh `python` thì skill dùng `python3`.
- Test web (`tester-run`, `tester-evidence`): chọn trình duyệt theo thứ tự dòng `Browser:` trong brief của PM, khoá `browser` trong `.howls-tester.json`, rồi Orca. Playwright chỉ dùng khi brief hoặc khoá đó ghi rõ; driver đã chọn lỗi thì tester dừng và báo, không tự đổi driver.
  - **Orca (mặc định)**: cần app Orca và CLI `orca` (trên PATH hoặc `/Applications/Orca.app/Contents/Resources/bin/orca`); chạy được từ mọi agent CLI (claude, codex, agy) qua shell. Mỗi dự án một profile `howl-<project>` scope `isolated`, tạo một lần; không bao giờ test trên profile `default` (nhập từ Chrome thật của máy). Mỗi tester một tab, không đụng tab khác.
  - **Playwright MCP (chỉ khi được ghi rõ)**: chạy qua wrapper, mỗi dự án một profile Chrome bền `~/.howl/playwright-profiles/<project>` (phiên khác đang giữ → `<project>-2`, `-3`…; không xoá). Ai đăng ký server: Claude — `.mcp.json` của dự án do `pm-init` (howls-pm) ghi; codex và agy — scope user, do `install.sh --playwright` của repo marketplace đăng ký với wrapper `~/.howl/bin/playwright-mcp.sh`. Tester chạy song song ghim profile bằng biến môi trường `HOWL_PW_PROFILE`. Phiên không có server Playwright → skill báo cần chạy lệnh nào, không test.

    ```json
    {"mcpServers":{"playwright":{"command":"bash","args":[".howl/bin/playwright-mcp.sh"]}}}
    ```

  Đã đăng nhập sẵn trong profile thì bỏ qua bước đăng nhập; chưa thì tester tự đăng nhập bằng tài khoản test trong `.howl/tester/.env` (`HOWL_LOGIN_USER`, `HOWL_LOGIN_PASSWORD`; lần đầu hỏi rồi ghi file, quyền `0600`, thêm vào `.gitignore`). Đăng nhập lỗi hoặc OTP / 2FA / captcha / SSO / passkey → dừng, người dùng tự đăng nhập tay (Orca: trên chính tab đang mở, phiên giữ trong profile).
- Test API: `curl` (hoặc công cụ dự án khai báo ở `api.tool`); token đặt trong biến môi trường, config chỉ ghi tên biến.
- Đọc SRS PDF: `pdftotext` (poppler) hoặc tool Read của Claude.

## Cài bằng npx skills (claude, codex, agy)

Cài vào dự án (bản gốc ở `.agents/skills/`: codex và agy đọc trực tiếp, claude qua symlink `.claude/skills/`):

```bash
npx skills add https://github.com/howls-skills/howls-tester.git -a claude-code -a codex -a antigravity-cli -y
```

Cài global (bản gốc `~/.agents/skills`, symlink sang `~/.claude/skills`, `~/.codex/skills`): thêm `-g`.

```bash
npx skills add https://github.com/howls-skills/howls-tester.git -a claude-code -a codex -a antigravity-cli -y -g
```

agy global: agy không đọc `~/.gemini/antigravity-cli/skills`; tạo một lần (thư mục config dùng chung cho mọi account `howl agy`):

```bash
printf '{"entries":[{"path":"%s/.agents/skills"}]}\n' "$HOME" > ~/.gemini/config/skills.json
```

## Cấu hình dự án

Tạo `.howls-tester.json` ở thư mục làm việc của dự án (hoặc để skill hỏi và tự tạo ở lần đầu):

```json
{
  "project": "Hệ thống Quản lý ABC",
  "file_prefix": "ABC_Testlog_",
  "tester": "Nguyễn Văn A",
  "app_types": ["web", "api"],
  "level": "normal",
  "site_url": "https://demo.example.com",
  "api": { "base_url": "https://api.example.com/v1", "auth": "Bearer token", "token_env": "ABC_API_TOKEN", "spec": "docs/openapi.yaml" }
}
```

Đủ các khoá và ý nghĩa: [`skills/tester-run/references/conventions.md`](skills/tester-run/references/conventions.md). Kiểm nhanh: `python ../howls-lib/scripts/tester_config.py check` (từ thư mục skill).

## Cấu trúc

```
.claude-plugin/plugin.json   version nguồn
skills/<skill>/SKILL.md      4 skill (+ references/, scripts/, assets/)
skills/tester-run/references/conventions.md  bản duy nhất: schema .howls-tester.json, quy tắc sửa xlsx, trình duyệt, gọi API, batch bug
shared/_howls_lib.py         nguồn bộ tìm howls-lib (chép vào skill bằng smoke_test.py --sync)
tests/smoke_test.py          chạy thật các script trên file mẫu
```

## Kiểm thử

```bash
python tests/smoke_test.py   # Python 3 có openpyxl + Pillow (VD conda base); HOWLS_LIB=<repo howls-lib> nếu không nằm cạnh repo này
```
