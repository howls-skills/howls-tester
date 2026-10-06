# howls-tester

Plugin Claude Code gồm **4 skill kiểm thử phần mềm** cho tester, dùng chung được cho nhiều dự án với ứng dụng **web và/hoặc API**, mọi ngôn ngữ / tech stack: viết checklist / test case Excel từ SRS hoặc đặc tả API, chạy test (web bằng Playwright, API bằng HTTP), lưu bằng chứng lỗi (ảnh khoanh đỏ, request + response), sinh báo cáo kết quả kiểm thử. Mọi thứ riêng của từng dự án (tên dự án, loại ứng dụng, stack, tiền tố file, tester, URL web, base URL API, cách truy vấn DB) nằm trong file `.howls-tester.json` ở thư mục làm việc. Đầu ra (checklist, bằng chứng lỗi, báo cáo) mặc định ghi vào `.howl/tester/` (đổi bằng khoá `testlog_dir`).

## Skill

| Skill | Gọi khi nói | Việc |
|---|---|---|
| `srs-checklist` | "viết checklist", "viết test case", "viết checklist API", "tạo checklist từ SRS", "bổ sung checklist cho màn hình …" | Đọc SRS / đặc tả API (OpenAPI, Postman), viết checklist hoặc test case `.xlsx` theo template cố định, lần lượt từng control (web) hoặc từng endpoint (API), bộ case chuẩn + thư viện `TEST_common`, case kiểm tra DB; ghi câu hỏi – trả lời phân tích tài liệu vào sheet Note. |
| `run-checklist` | "chạy test", "test checklist", "chạy test case", "test màn hình …", "test API" | Chạy từng case: web bằng Playwright, API bằng HTTP (`curl` hoặc công cụ dự án dùng), điền Pass/Fail/N/A + ghi chú + thông tin lỗi vào file; case SRS không mô tả thì tra Note rồi hỏi, không tự đánh N/A. |
| `bug-screenshot` | "chụp ảnh lỗi", "chụp bug", "khoanh đỏ lỗi", "lưu bằng chứng lỗi API" | Web: ảnh lỗi có khung đỏ + ghi chú đỏ; API: file request + response (che thông tin xác thực). Đặt tên theo Testcase_ID, lưu vào `Screenshots/<Tên menu hoặc nhóm API>/`. |
| `test-report` | "tạo báo cáo test", "test report", "báo cáo kết quả kiểm thử", "tổng hợp kết quả test" | Sinh báo cáo Markdown từ checklist đã chạy: thống kê theo sheet và độ ưu tiên, bảng lỗi kèm bằng chứng (ảnh / request + response), case cần xác nhận, case chưa test. |

Luồng thường dùng: `srs-checklist` → `run-checklist` (gọi `bug-screenshot` khi có case Fail) → `test-report`. Cột "Mã bug" trong checklist do tester tự điền tay sau khi log bug ở hệ thống quản lý lỗi của dự án.

## Cài đặt

```bash
claude plugin marketplace add https://scm.howlpendragon.io.vn/howls-skills/howls-skills.git
claude plugin install howls-tester@howls-skills
```

Yêu cầu:

- Python 3 có `openpyxl` (mọi script xlsx) và `Pillow` (chỉ `annotate_image.py`), VD conda base: `conda install openpyxl pillow` hoặc `pip install openpyxl pillow`. Lệnh `python` trong SKILL.md phải trỏ tới Python này.
- Test web: Playwright MCP (`mcp__playwright__*`) cho `run-checklist` và `bug-screenshot`.
- Test API: `curl` (hoặc công cụ dự án khai báo ở `api.tool`); token đặt trong biến môi trường, config chỉ ghi tên biến.
- Đọc SRS PDF: `pdftotext` (poppler) hoặc tool Read của Claude.

## Cấu hình dự án

Tạo `.howls-tester.json` ở thư mục làm việc của dự án (hoặc để skill hỏi và tự tạo ở lần đầu):

```json
{
  "project": "Hệ thống Quản lý ABC",
  "file_prefix": "ABC_Testlog_",
  "tester": "Nguyễn Văn A",
  "app_types": ["web", "api"],
  "stack": "Ngôn ngữ / framework / DB của dự án",
  "site_url": "https://demo.example.com",
  "api": { "base_url": "https://api.example.com/v1", "auth": "Bearer token", "token_env": "ABC_API_TOKEN", "spec": "docs/openapi.yaml" }
}
```

Đủ các khoá và ý nghĩa: [`shared/conventions.md`](shared/conventions.md).

## Cấu trúc

```
.claude-plugin/plugin.json   version nguồn
skills/<skill>/SKILL.md      4 skill (+ references/, scripts/, assets/)
shared/conventions.md        schema .howls-tester.json, quy tắc sửa xlsx, mở trình duyệt, gọi API
shared/testcase_id.py        tính Testcase_ID theo công thức cột A
tests/smoke_test.py          chạy thật các script trên file mẫu
```

## Kiểm thử

```bash
python tests/smoke_test.py   # Python 3 có openpyxl + Pillow (VD conda base)
```
