---
name: tester-report
description: Vai Tester — sinh báo cáo kết quả kiểm thử (file Markdown) từ file checklist/test case .xlsx đã chạy và các batch bug, kèm kết luận nghiệm thu — tổng hợp Pass/Fail/Untested/N/A theo sheet và theo độ ưu tiên, % đã test, % pass, bảng lỗi kèm link bằng chứng theo Testcase_ID (ảnh lỗi web, request + response API), case cần xác nhận, case chưa test, số câu hỏi – trả lời trong sheet Note, trạng thái bug theo batch (open / verified / reopened) và kết luận Đạt / Không đạt cho Gate 2. Dùng khi người dùng hoặc PM nói "tạo báo cáo test", "test report", "báo cáo kết quả kiểm thử", "tổng hợp kết quả test", "nghiệm thu", hoặc vừa chạy xong checklist (tester-run). Không dùng cho review code hay lint/test unit (dev-review), báo cáo tiến độ run (pm-orchestrate), release notes (devops-release).
---

# Báo cáo kết quả kiểm thử

`<SKILL_DIR>` = thư mục chứa SKILL.md này; `references/`, `scripts/`, `assets/` tính từ đó. Skill tự đủ, không cần thư mục plugin.

Override dự án: có `.claude/skills/tester-report-x-*/SKILL.md` thì đọc trước, luật trong đó thắng file này (quy tắc đặt tên: xem pm-evolve (howls-pm) references/constitution.md).

Đầu vào: file checklist / test case `.xlsx` đã được điền kết quả (skill `tester-run`) và thư mục bằng chứng lỗi (skill `tester-evidence`: ảnh cho web, `.txt`/`.json` request + response cho API). Dùng cho cả checklist web lẫn API. Đầu ra: một file `.md`. Script **chỉ đọc** file xlsx, không sửa.

Cấu hình dự án (`project`, `testlog_dir`, `tester`, `report_name`) đọc từ `.howls-tester.json` ở thư mục làm việc. Schema: `references/conventions.md` mục 1.

## 1. Chuẩn bị

1. Xác định file checklist / test case cần báo cáo (thường `<testlog_dir>/<Nhóm nghiệp vụ>/<file_prefix>Checklist_<TenChucNang>.xlsx`). Không rõ thì hỏi người dùng.
2. Thư mục bằng chứng: mặc định tìm đệ quy trong `<thư mục chứa checklist>/Screenshots/` (đúng cấu trúc `Screenshots/<Tên menu>/` của `tester-evidence`). Để chỗ khác thì truyền `--screenshots`.
3. File đang mở trong Excel vẫn đọc được, nhưng kết quả chưa lưu sẽ không có trong báo cáo → nhắc người dùng lưu file trước.

## 2. Chạy

```
python "<SKILL_DIR>/scripts/build_report.py" <checklist.xlsx> [--screenshots <thư mục bằng chứng>] [--out <report.md>] [--config .howls-tester.json]
```

- Tên mặc định: `report_name` của config (mặc định `Report_{feature}_{date}.md`, `{feature}` = TenChucNang lấy từ tên file sau `Checklist_` / `TestCase_`, `{date}` = yyyymmdd), đặt cạnh file checklist. **Không ghi đè**: đã có file thì thêm `_v2`, `_v3`…
- Script tìm cột theo **tiêu đề** (Testcase_ID, Tên Test case, Độ ưu tiên, Mức độ nghiêm trọng lỗi, các cột "Lần 1/2/3", Ghi chú, Tên lỗi, Mô tả lỗi, Các bước thực hiện, Người test, Ngày test), không theo vị trí.
- Testcase_ID tính lại theo công thức cột A (`scripts/testcase_id.py`); kết quả tính lại từ các cột "Lần 1/2/3" như công thức cột Q: mỗi môi trường lấy lần test cuối, ưu tiên Fail > N/A > Untested > Pass; không có lần nào → "Chưa test".

## 3. Nội dung báo cáo

1. Thông tin chung: dự án, chức năng (tên các sheet), file, tester, ngày test, ngày lập báo cáo.
2. Bảng theo sheet: Pass / Fail / Untested / N/A / Chưa test / Tổng, % đã test = (Pass + Fail + N/A) / Tổng, % pass = Pass / (Pass + Fail + N/A); dòng Tổng.
3. Bảng theo độ ưu tiên High / Medium / Low.
4. Danh sách lỗi (case Fail): **STT | Testcase_ID | Tên lỗi | Mô tả lỗi | Các bước thực hiện | Mức độ | Bằng chứng**. Tên lỗi trống → lấy tên case; Mô tả trống → lấy Ghi chú. Bằng chứng = mọi file tên `<ID>` hoặc `<ID>a/b/c…` (png, jpg, mp4, txt, json…), link tương đối từ file báo cáo; không có file nào → **THIẾU BẰNG CHỨNG**.
5. Cần xác nhận: case Fail có Ghi chú bắt đầu bằng `Cần xác nhận`, tách khỏi danh sách lỗi.
6. Case chưa test (trống hoặc Untested).
7. Số câu hỏi – trả lời phân tích tài liệu trong sheet Note.

## 3b. Trạng thái bug và kết luận nghiệm thu (thêm tay sau khi script chạy)

Script không đọc batch bug; sau khi sinh báo cáo, đọc mọi `.howl/tester/batches/bug-*.md` của các file checklist trong báo cáo (`checklist:` ở frontmatter) và thêm cuối báo cáo:

1. Bảng **Batch | block | major | minor | open | fixed | verified | reopened | wontdo**, một dòng mỗi batch + dòng Tổng.
2. Bug chưa `verified` và không `wontdo` (Testcase_ID, severity, status, Evidence path, Source). Đọc cột theo tên; batch cũ thiếu cột Source thì coi `-`. Bug `wontdo` liệt kê riêng kèm lý do (cột Root cause của batch fix), không tính vào kết luận.
3. **Kết luận nghiệm thu** (bằng chứng cho Gate 2 của `pm-orchestrate`; user quyết định cuối cùng):
   - `Đạt`: không còn bug `block` chưa `verified`, không còn case High chưa test;
   - `Đạt có điều kiện`: như trên nhưng còn bug `major` / `minor` chưa `verified` — liệt kê để user chấp nhận hay cho sửa tiếp;
   - `Không đạt`: còn bug `block` chưa `verified`, hoặc còn case High chưa test.

## 4. Sau khi chạy

- `Read` lại file báo cáo, kiểm tra số liệu khớp với những gì vừa test.
- Báo người dùng (hoặc PM): đường dẫn file, tổng số case, số lỗi, số lỗi **thiếu bằng chứng** (gợi ý bổ sung bằng `tester-evidence`), số case chưa test, kết luận nghiệm thu.
- Cột **Mã bug** trong checklist không được skill nào điền: người dùng tự điền tay sau khi log bug ở hệ thống quản lý lỗi của dự án.
