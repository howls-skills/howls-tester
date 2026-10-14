# Quy ước dùng chung của howls-tester

Mọi skill trong plugin (`tester-testcase`, `tester-run`, `tester-evidence`, `tester-report`) dùng chung các quy ước dưới đây. Skill chỉ link tới đây, không chép lại.

Tester làm **blackbox**: nguồn là SRS, đặc tả API, design BA (tên bảng / cột) và ứng dụng đang chạy; không đọc, không sửa source code.

## 1. File cấu hình dự án `.howls-tester.json`

Đặt ở **thư mục làm việc** của dự án (thư mục Claude Code đang mở). Mỗi dự án một file, nhờ vậy cùng một bộ skill dùng được cho nhiều dự án.

| Khoá | Bắt buộc | Ý nghĩa | Dùng ở |
|---|---|---|---|
| `project` | có | Tên dự án, ghi vào sheet Tổng quan và đầu báo cáo | tester-testcase, tester-report |
| `file_prefix` | có | Tiền tố tên file checklist / test case. File: `<file_prefix>Checklist_<TenChucNang>.xlsx` hoặc `<file_prefix>TestCase_<TenChucNang>.xlsx` | tester-testcase |
| `testlog_dir` | không | Thư mục gốc chứa checklist, ảnh lỗi, báo cáo, dấu `/`. **Mặc định `.howl/tester`** (tương đối với thư mục làm việc, cạnh `.howl/pm`, `.howl/ba`, `.howl/dev` của howls-team); chỉ khai báo khi muốn để chỗ khác. Bên trong chia theo `<Nhóm nghiệp vụ>/` | mọi skill |
| `tester` | có | Tên tester: Người tạo, Người kiểm tra, cột Người test | tester-testcase, tester-run, tester-report |
| `app_types` | có | Loại ứng dụng cần test: `["web"]`, `["api"]` hoặc `["web", "api"]` | mọi skill |
| `level` | không | Mức test mặc định khi viết test case: `happy` (chỉ luồng thành công), `normal` (bộ case chuẩn), `carefully` (thêm thư viện TEST_common + nhóm hay bị quên). Mặc định `normal`; định nghĩa ở `tester-testcase` mục 0b | tester-testcase, tester-run |
| `db` | không | `{ "type": "...", "query_hint": "..." }`: loại DB và cách truy vấn để kiểm tra dữ liệu (VD lệnh client, tên kết nối đã cấu hình sẵn). **Không** ghi mật khẩu | tester-testcase, tester-run |
| `api` | khi test API | `{ "base_url": "...", "auth": "...", "token_env": "...", "spec": "...", "tool": "..." }`: URL gốc; mô tả cách xác thực (VD `Bearer token`, `API key header X-Api-Key`); **tên biến môi trường** chứa token (không bao giờ ghi token); file đặc tả API (OpenAPI / Postman collection); công cụ gọi API dự án đang dùng (VD `newman`, `httpie`), bỏ trống thì dùng `curl` | tester-testcase, tester-run, tester-evidence |
| `site_url` | khi test web | URL ứng dụng web cần test | tester-run, tester-evidence |
| `auth_state` | không | Tuỳ chọn: file storage-state của Playwright để lưu thêm phiên đăng nhập web (profile bền của dự án đã giữ phiên) (VD `.auth/state.json`); thêm vào `.gitignore` | tester-run |
| `tmp_dir` | không | Thư mục file tạm (script JS chạy bằng `browser_run_code_unsafe`…), mặc định `.playwright-mcp/tmp` | tester-run, tester-evidence |
| `report_name` | không | Mẫu tên báo cáo, mặc định `Report_{feature}_{date}.md` (`{feature}` = TenChucNang, `{date}` = yyyymmdd) | tester-report |

Ví dụ (giá trị minh hoạ, thay bằng của dự án):

```json
{
  "project": "Hệ thống Quản lý ABC",
  "file_prefix": "ABC_Testlog_",
  "tester": "Nguyễn Văn A",
  "app_types": ["web", "api"],
  "level": "normal",
  "db": { "type": "PostgreSQL", "query_hint": "psql -h localhost -U readonly abc" },
  "api": {
    "base_url": "https://api.example.com/v1",
    "auth": "Bearer token trong header Authorization",
    "token_env": "ABC_API_TOKEN",
    "spec": "docs/openapi.yaml",
    "tool": ""
  },
  "site_url": "https://demo.example.com",
  "auth_state": ".auth/state.json",
  "tmp_dir": ".playwright-mcp/tmp",
  "report_name": "Report_{feature}_{date}.md"
}
```

**Cách skill dùng file này:**
1. Đầu việc, đọc `.howls-tester.json` ở thư mục làm việc.
2. Thiếu file, hoặc thiếu khoá cần cho bước đang làm → hỏi người dùng **một lần**, gom mọi khoá còn thiếu, rồi ghi (hoặc bổ sung) file. Không hỏi lại ở lần sau.
3. Không ghi mật khẩu, token vào file này. Token API đọc từ biến môi trường có tên ở `api.token_env`; không in token ra màn hình, không ghi vào file bằng chứng hay báo cáo.
4. Chỉ hỏi khoá liên quan tới `app_types` của dự án (dự án chỉ có API thì không hỏi `site_url`, `auth_state`).

## 2. Sửa file .xlsx: không làm mất ảnh

File checklist / test case thường có ảnh (sheet "Giao diện", ảnh trong sheet Note). openpyxl **làm mất ảnh** khi lưu lại.

- File có ảnh (hoặc không chắc) → **không lưu lại bằng openpyxl**. Sửa trực tiếp XML của sheet trong gói .xlsx (như `ghi_note.py`), hoặc chỉ đọc.
- Sao lưu `<file>.bak` trước khi sửa.
- Nhắc người dùng **đóng file trong Excel** trước khi ghi; file đang mở thì dừng, báo người dùng.
- File vừa sinh bằng `build_checklist.py` (chưa có ảnh) thì ghi bằng openpyxl được.
- Cột A (Testcase_ID) và Q (Kết quả hiện tại) là công thức, file sinh bằng script không có giá trị cache → tra Testcase_ID bằng `scripts/testcase_id.py` của skill đang dùng, không đọc thẳng ô.
- Tìm cột theo **tiêu đề** ở dòng header, không giả định vị trí cột.

## 3. Mở trình duyệt (Playwright MCP, chỉ khi test web)

Test web chạy trên **profile Chrome bền theo dự án** (không phải profile thật của máy): wrapper của dự án cấp profile `~/.howl/playwright-profiles/<project>`; profile đang bị phiên khác giữ → dùng `<project>-2`, `-3`…; profile không bao giờ bị xoá nên phiên đăng nhập còn giữ giữa các lần chạy. Không đụng trình duyệt / phiên đang mở hay tester khác.

0. Playwright MCP phải chạy qua wrapper `.howl/bin/playwright-mcp.sh` (do `pm-init` của howls-pm cài), VD `.mcp.json` của dự án:
   ```json
   {"mcpServers":{"playwright":{"command":"bash","args":[".howl/bin/playwright-mcp.sh"]}}}
   ```
   Chưa có wrapper, MCP trỏ `--user-data-dir` vào profile thật của máy, hoặc không rõ → báo người dùng chạy `pm-init`, không chạy test.
1. Mở trình duyệt rồi **maximize cửa sổ** qua CDP bằng `browser_run_code_unsafe`:
   ```js
   async (page) => {
     const s = await page.context().newCDPSession(page);
     const { windowId } = await s.send('Browser.getWindowForTarget');
     await s.send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'maximized' } });
   }
   ```
2. Vào `site_url`. Đã đăng nhập sẵn trong profile (không bị chuyển sang trang đăng nhập) → bỏ qua bước đăng nhập. Bị chuyển sang trang đăng nhập → **tự đăng nhập** bằng tài khoản test trong `.howl/tester/.env`:
   ```dotenv
   HOWL_LOGIN_USER=<tài khoản test>
   HOWL_LOGIN_PASSWORD=<mật khẩu>
   ```
   - Chưa có file hoặc thiếu khoá → hỏi người dùng **một lần** (nhắc: dùng tài khoản test, không dùng tài khoản thật), ghi `.howl/tester/.env` với quyền `0600` (`chmod 600`), thêm dòng `.howl/tester/.env` vào `.gitignore` của dự án nếu chưa có. Những lần sau đọc file, không hỏi lại.
   - Có → xác định ô tài khoản / mật khẩu / nút đăng nhập bằng `browser_snapshot`, điền, submit, rồi kiểm tra đã rời trang đăng nhập.
   - **Dừng, không thử lại** khi: vẫn ở trang đăng nhập, báo sai tài khoản / mật khẩu, tài khoản bị khoá, hoặc gặp OTP / xác thực 2 bước / captcha / SSO cần thao tác ngoài. Báo người dùng **tự đăng nhập tay** trên cửa sổ trình duyệt đang mở, người dùng báo xong mới chạy tiếp. Sai mật khẩu → hỏi người dùng có muốn cập nhật `.env` không.
   - Không in mật khẩu ra màn hình, checklist, báo cáo, batch bug hay bằng chứng; không chụp ảnh khi form đang chứa mật khẩu.
3. Có `auth_state` (tuỳ chọn, profile bền đã giữ phiên): đăng nhập xong lưu phiên bằng `page.context().storageState({ path: '<auth_state>' })` để dùng lại trong run.
4. `browser_file_upload` chỉ nhận file nằm trong thư mục làm việc; file ngoài thư mục đó thì dùng `setInputFiles` trong `browser_run_code_unsafe`.
5. File tạm có thông tin nhạy cảm (mật khẩu tài khoản test) đặt trong `tmp_dir`, **xoá ngay sau khi chạy xong**; không đặt thư mục làm việc (cwd) bên trong thư mục tạm, nếu không lệnh xoá sẽ bị chặn.

## 4. Gọi API (khi test API)

1. URL = `api.base_url` + path của endpoint. Header xác thực dựng theo `api.auth`, giá trị lấy từ biến môi trường `api.token_env` (VD `-H "Authorization: Bearer $ABC_API_TOKEN"`); biến chưa có → nhờ người dùng `export`, không hỏi giá trị token.
2. Công cụ: `api.tool` nếu dự án đã chọn; không có thì `curl` (`curl -sS -i -X <METHOD> <URL> -H ... --data-binary @body.json`) hoặc `python` `urllib.request`.
3. Không in lệnh đã thay giá trị token ra màn hình; khi lưu request làm bằng chứng, thay header xác thực / cookie / API key bằng `***`.
4. Endpoint làm thay đổi dữ liệu (POST/PUT/PATCH/DELETE) trên môi trường dùng chung: chỉ chạy khi người dùng cho phép, dữ liệu test dùng tiền tố `TESTCLAUDE` và dọn sau khi xong.

## 5. Batch bug (`.howl/tester/batches/bug-NN.md`)

Kênh bàn giao bug tester → PM → dev. Định dạng gốc ở pm-orchestrate (howls-pm) `references/handoff.md`; bảng dưới phải khớp đúng tên cột ở đó. Luôn ghi ở `.howl/tester/batches/` (không theo `testlog_dir`) để PM và dev tìm thấy. `tester-run` tạo và cập nhật; `tester-report` đọc.

```markdown
---
batch: bug-NN
created: yyyy-mm-dd
checklist: <đường dẫn file .xlsx>
---

# Bug batch bug-NN

| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status | Source |
|---|---|---|---|---|---|---|---|---|
| XDS-12 | major | <tên lỗi> | 1. …<br>2. … | <theo SRS §…> | <thực tế> | <đường dẫn ảnh / .txt> | open | - |
```

- Severity: `block` / `major` / `minor` (`tester-run` mục 5). Status: `open` → `fixed` (theo batch fix của dev) → `verified` / `reopened` (do tester ghi khi `retest`); hoặc `open` → `wontdo` (dev đánh không phải bug / không sửa, tester không retest).
- Batch fix trả lời nằm ở `.howl/dev/fixes/fix-NN.md` (dev ghi, tester chỉ đọc): `Testcase_ID | Root cause | Fix (files) | Regression unit test | Status`, Status ∈ `fixed` | `wontdo` (`wontdo`: cột Root cause ghi lý do). `retest` bỏ qua dòng `wontdo`.
- Source: `jira:<KEY>` khi case / bug đến từ ticket Jira mà user hoặc brief đưa, còn lại `-`. Batch cũ thiếu cột này coi như `-`.
- Ô nhiều dòng dùng `<br>`; không ghi token, mật khẩu.
