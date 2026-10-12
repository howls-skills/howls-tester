---
name: tester-evidence
description: Vai Tester — lưu bằng chứng lỗi khi chạy test blackbox — web (Playwright) chụp ảnh khoanh khung đỏ vào vùng lỗi + ghi chú chữ đỏ ngay trên ảnh; API lưu request + response (mã HTTP, header đã che thông tin xác thực, body) ra file .txt/.json. File đặt tên theo Testcase_ID của case lỗi (VD XDS-12.png, XDS-12a/b/c.png, ADH-3.txt), lưu vào đúng folder Screenshots theo menu / nhóm API; đường dẫn ghi vào cột Evidence path của batch bug. Dùng khi đang chạy checklist/test case (tester-run) gặp case Fail hoặc retest vẫn Fail, khi người dùng nói "chụp ảnh lỗi", "chụp bug", "khoanh đỏ lỗi", "đánh dấu lỗi lên ảnh", "lưu bằng chứng lỗi API", "lưu response lỗi", hoặc cần thêm khoanh đỏ/ghi chú vào ảnh bug đã chụp. Không dùng cho chẩn đoán nguyên nhân hay log server (dev-bugfix), sự cố sau deploy (devops-monitor).
---

# Bằng chứng lỗi: ảnh khoanh đỏ (web) / request + response (API)

`<SKILL_DIR>` = thư mục chứa SKILL.md này; `references/`, `scripts/`, `assets/` tính từ đó. Skill tự đủ, không cần thư mục plugin.

Override dự án: có `.claude/skills/tester-evidence-x-*/SKILL.md` thì đọc trước, luật trong đó thắng file này (quy tắc đặt tên: xem pm-evolve (howls-pm) references/constitution.md).

Mọi bug phát hiện khi test đều phải có bằng chứng. Web: ảnh có **khung đỏ** bao quanh vùng thông tin lỗi + **ghi chú chữ đỏ** mô tả lỗi, đặt ngay cạnh khung. API: file request + response (mục 3b).

Thư mục gốc `testlog_dir` đọc từ `.howls-tester.json` ở thư mục làm việc (schema: `references/conventions.md` mục 1).

## 1. Nơi lưu và tên file

- Folder: `<testlog_dir>/<Nhóm nghiệp vụ>/Screenshots/<Tên menu trên site hoặc nhóm API>/` — web: tên folder giống **tên menu** hiển thị trên site; API: tên nhóm tài nguyên (tên sheet) (VD `<testlog_dir>/6. Văn hóa - xã hội/Screenshots/Duyệt khu dân cư văn hóa/`). Tạo folder ngay đầu buổi test.
- Tên file (ảnh hoặc bằng chứng API) = **Testcase_ID** (cột A) của case bị lỗi trong sheet đang test, **không** đánh số BUG-01, BUG-02… VD đang test sheet "Xem DS", case `XDS-12` lỗi → `XDS-12.png`.
- Một lỗi cần nhiều ảnh → thêm hậu tố chữ theo thứ tự bước: `XDS-12a.png`, `XDS-12b.png`, `XDS-12c.png` (khi đó không dùng file `XDS-12.png` không hậu tố).
- Giữ nguyên ID đúng như hiển thị trong checklist (tiền tố ở ô F2 của sheet + `-` + số), không tự đổi `-` thành `_`.
- Cột A là công thức nên không đọc thẳng được giá trị → tra ID bằng script:
  ```
  python "<SKILL_DIR>/scripts/testcase_id.py" <checklist.xlsx> "<Tên sheet>" ["từ khóa tên case" | số dòng]
  ```
  In ra `dòng <n>  <Testcase_ID>  <Tên test case>`. Đối chiếu đúng dòng của case đang test trước khi đặt tên.
- Nhiều case cùng một lỗi gốc → mỗi case Fail vẫn có ảnh riêng theo ID của case đó.
- Luôn dùng đường dẫn tuyệt đối, dấu `/`.

## 2. Cách chụp (ưu tiên — overlay trên trình duyệt)

1. Tái hiện lỗi trên trang, giữ nguyên trạng thái lỗi (toast/thông báo biến mất nhanh → chụp ngay sau thao tác, có thể gộp thao tác + chụp trong cùng một lần `browser_run_code_unsafe`).
2. Xác định vùng cần khoanh bằng `browser_snapshot` → chọn selector Playwright (`text=...`, `role=button[name="Lưu"]`, css, `xpath=...`).
3. Đọc `<SKILL_DIR>/scripts/annotate_overlay.js`, copy hàm vào tham số `code` của `mcp__playwright__browser_run_code_unsafe`, chỉ sửa khối **CẤU HÌNH**:
   - `OUT`: đường dẫn ảnh, tên file = Testcase_ID (mục 1).
   - `MARKS`: mỗi vùng lỗi một phần tử `{ selector, note }`, hoặc `{ box: {x,y,width,height}, note }` nếu không bắt được selector.
   - `FULL_PAGE: true` khi lỗi nằm ngoài khung nhìn (VD lưới dài).
   Script tự cuộn tới vùng lỗi, vẽ khung đỏ + ghi chú đỏ (nhiều vùng thì tự đánh số (1), (2)…), chụp, rồi **gỡ overlay** khỏi trang để không ảnh hưởng thao tác test tiếp theo.
4. `Read` lại file ảnh để kiểm tra: khung đúng vùng lỗi, ghi chú đọc được, không che mất nội dung lỗi. Sai thì chỉnh selector/`box` và chụp lại (ghi đè).

## 3. Ảnh đã chụp sẵn (chưa có khoanh đỏ)

```
python "<SKILL_DIR>/scripts/annotate_image.py" <ảnh gốc> <ảnh ra> --mark "x,y,rộng,cao|Ghi chú lỗi" [--mark ...]
```
Toạ độ tính theo pixel trên ảnh (xem ảnh bằng `Read` để ước lượng). Ảnh ra trùng ảnh gốc để ghi đè. Cần Pillow.

## 3b. Bằng chứng lỗi API (request + response)

Case API Fail → lưu `<Testcase_ID>.txt` (hoặc `.json`) cùng folder, cùng quy tắc tên / hậu tố `a/b/c` như ảnh (VD lỗi cần 2 request: `ADH-3a.txt`, `ADH-3b.txt`). Nội dung:

```
# <Testcase_ID> — <Tên case>
Lỗi: <thực tế> — Mong đợi (SRS): <kết quả đúng>
Thời điểm: <yyyy-mm-dd hh:mm:ss>

## Request
<METHOD> <URL đầy đủ>
<header, trừ xác thực>
Authorization: ***

<body>

## Response
HTTP <mã> <mô tả>
<header (bỏ Set-Cookie)>

<body (JSON format đẹp nếu được)>
```

- Che mọi giá trị nhạy cảm bằng `***`: header `Authorization`, `Cookie`, `Set-Cookie`, API key, mật khẩu / token trong body hoặc query.
- `curl -sS -i` cho sẵn dòng trạng thái + header + body của response; ghi file bằng tool Write (không `echo` token ra màn hình).
- Body quá lớn (> ~200 dòng): giữ phần chứng minh lỗi, ghi `… (rút gọn)`.

## 4. Quy tắc khoanh và ghi chú

- Khoanh **đúng vùng thông tin lỗi** (ô nhập, thông báo/toast, ô trên lưới, nút, cột dữ liệu) — không khoanh cả trang hay cả form.
- Lỗi liên quan nhiều chỗ (VD nhập ở form, sai ở lưới) → khoanh từng chỗ, mỗi chỗ một ghi chú.
- Ghi chú ngắn gọn, tiếng Việt, theo mẫu: `Lỗi: <thực tế> — Mong đợi (SRS): <kết quả đúng>`. Mong đợi lấy theo SRS/BA (SRS là chuẩn, không theo hành vi hệ thống).
- Case chưa chắc là lỗi (cần BA xác nhận) → ghi chú bắt đầu bằng `Cần xác nhận:` thay vì `Lỗi:`.
- Không để lộ mật khẩu/token trên ảnh; nếu có, khoanh tránh và che bằng `box` trống trước khi gửi.

## 5. Sau khi chụp

- Ghi tên file bằng chứng (= Testcase_ID) vào ghi chú của case Fail. **Không điền cột Mã bug** — cột này để người dùng tự điền tay.
- Đường dẫn file bằng chứng (nhiều file cách nhau `, `) ghi vào cột **Evidence path** của dòng bug trong batch `.howl/tester/batches/bug-NN.md` (`references/conventions.md` mục 5). Skill `tester-report` tự gắn ảnh / file bằng chứng theo Testcase_ID khi sinh báo cáo.
