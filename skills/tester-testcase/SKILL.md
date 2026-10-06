---
name: tester-testcase
description: Vai Tester — viết checklist HOẶC test case kiểm thử blackbox (file Excel .xlsx) cho ứng dụng web và/hoặc API từ SRS (SRS gốc hoặc `.howl/ba/srs/<slug>.md` của BA) và/hoặc đặc tả API (OpenAPI, Postman), theo template cố định, theo mức test `happy` / `normal` / `carefully` (mặc định `level` trong .howls-tester.json, không có thì `normal`), không đọc source code; `audit` báo các dòng SRS chưa có case. Dùng khi người dùng hoặc PM yêu cầu "viết checklist", "viết test case", "tạo checklist từ SRS", "viết checklist API", "bổ sung checklist cho màn hình …", "kiểm tra độ phủ test case", hoặc đưa file SRS (.pdf/.docx/.md) / đặc tả API; cũng dùng khi người dùng trả lời câu hỏi phân tích tài liệu đã đặt ra — ghi câu hỏi + câu trả lời vào sheet Note. Lệnh `write <SRS> [--level happy|normal|carefully]` · `audit <SRS> <file.xlsx>`. Không dùng cho unit test (dev-implement), viết / sửa SRS hay thiết kế (ba-srs, ba-design), chạy test (tester-run).
---

# Viết checklist / test case từ SRS

Override dự án: có `.claude/skills/tester-testcase-x-*/SKILL.md` thì đọc trước, luật trong đó thắng file này (quy tắc đặt tên: xem pm-evolve (howls-pm) references/constitution.md).

**Blackbox**: nguồn duy nhất là tài liệu — SRS gốc hoặc SRS của BA `.howl/ba/srs/<slug>.md`, đặc tả API, quyết định BA trong sheet Note; tên bảng / cột cho case kiểm tra DB lấy từ mục Data model của design BA `.howl/ba/design/<slug>.md`. **Không đọc source code.** Thiếu thông tin thì hỏi (qua PM khi có `pm-orchestrate`: lỗ hổng SRS → BA), không tự đoán.

**Loại ứng dụng** theo `app_types` trong config: `web` → viết theo màn hình / control (mục 1–3b, như bên dưới); `api` → viết theo endpoint (mục 3c); dự án có cả hai → sheet web và sheet API trong cùng file hoặc file riêng, hỏi người dùng nếu chưa rõ. Các quy tắc chung (Note, quy tắc viết, kiểm tra DB, độ ưu tiên, sinh file) áp dụng cho cả hai.

## 0. Chọn loại tài liệu

Phân tích SRS, chia sheet, bố cục theo control, logic nghiệp vụ, bộ case, kiểm tra DB: **giống nhau** cho cả hai loại. Chỉ khác cách ghi mỗi case:

| | Checklist | Test case |
|---|---|---|
| Cột D "Các bước thực hiện" | **Để trống**, không mô tả các bước | **Bắt buộc** với mọi case: các bước đánh số dẫn đến kết quả |
| Cột C | Dữ liệu test / điều kiện con (VD chuỗi ký tự đặc biệt, "Đã chọn khu dân cư") | Tiền điều kiện riêng của case (VD "Tồn tại hồ sơ trạng thái Nháp") |
| Cột E "Test Data" | Để trống | Dữ liệu cụ thể dùng trong các bước |
| Tên file | `<file_prefix>Checklist_<TenChucNang>.xlsx` | `<file_prefix>TestCase_<TenChucNang>.xlsx` |
| `mode` trong spec JSON | `"checklist"` | `"testcase"` |

- Người dùng nói "checklist" thì làm checklist, nói "test case" thì làm test case. Không rõ thì hỏi.
- Chuyển một checklist có sẵn thành test case: giữ nguyên các case, chỉ bổ sung cột D (và C, E).

**Cách viết các bước (chỉ ở chế độ test case):**
- Đánh số `1.`, `2.`, `3.`…; mỗi bước **một thao tác**; bắt đầu bằng động từ: Truy cập, Chọn, Nhập, Nhấn, Tích chọn, Tải lên, Kiểm tra.
- (Web) Bước 1 luôn là cách **đi tới màn hình / trạng thái cần test** (VD `1. Truy cập menu Văn hóa - Xã hội › Khu dân cư văn hóa › Đề xuất khu dân cư văn hóa`). Case tiếp theo trong cùng nhóm có cùng điểm bắt đầu vẫn ghi lại đầy đủ, không viết "như case trên".
- Gọi tên control đúng như SRS, đặt trong ngoặc vuông: `Nhấn nút [Gửi duyệt]`, `Nhập [Tên đợt đề xuất]`, `Chọn [Trạng thái] = Nháp`.
- Dữ liệu cụ thể ghi ngay trong bước hoặc ở cột E: `2. Nhập [Từ khóa] = "dot"`.
- Bước cuối là thao tác gây ra kết quả (Nhấn Lưu / Tìm kiếm / Xác nhận), hoặc bước kiểm tra (`Kiểm tra danh sách`, `Truy vấn bảng <bảng> theo <mã>`).
- Case có vai trò khác nhau thì ghi vai trò ở đầu bước: `1. CV: …`, `4. TP: …`.
- Kết quả mong đợi (F) là kết quả **sau bước cuối**. Nếu cần kiểm tra ở bước giữa thì ghi `Bước 2: …` trong F.

- (API) Các bước ghi: method + URL (`{base_url}/orders/{id}`), header (`Authorization: Bearer <token>`, không ghi giá trị token thật), body; bước cuối là `Gửi request`, rồi `Kiểm tra response` / `Truy vấn bảng <bảng> theo <khoá>`. VD `1. Gửi POST {base_url}/orders, header Authorization: Bearer <token>, body ở cột E`, `2. Kiểm tra response`.

Ví dụ, cùng một case:
- Checklist: B `Kiểm tra gửi duyệt khi hồ sơ chưa có khu dân cư` · F `- Hiển thị thông báo “Hồ sơ phải có ít nhất một khu dân cư trước khi gửi duyệt.”`
- Test case: C `Tồn tại hồ sơ trạng thái Nháp chưa có khu dân cư` · D `1. Truy cập menu … › Đề xuất khu dân cư văn hóa`, `2. Tìm hồ sơ ở tiền điều kiện`, `3. Nhấn icon [Gửi duyệt] trên dòng hồ sơ` · F như trên.

Mục tiêu: từ SRS, sinh file `<testlog_dir>/<Phân hệ>/<file_prefix>Checklist_<TenChucNang>.xlsx` giống hệt cách tester tự viết (bố cục, câu chữ, bộ case chuẩn, độ ưu tiên), nhưng **đầy đủ theo SRS, không trùng lặp, kết quả mong đợi kiểm chứng được**.

Cấu hình dự án (`project`, `file_prefix`, `testlog_dir`, `tester`, `app_types`, và nếu có `level`, `db`, `api.spec`) đọc từ `.howls-tester.json` ở thư mục làm việc; thiếu thì hỏi một lần rồi ghi file. Schema: `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` mục 1.

Tài nguyên trong skill:
- `references/bo-case-chuan.md` — **các bộ case chuẩn** phải dùng. Đọc file này trước khi viết.
- `references/test-common.md` — **thư viện case dùng chung** (tóm tắt từ `assets/TEST_common.xlsx` của người dùng): case bổ sung theo kiểu control (form, ngày, số, email, dropdown, checkbox, textarea, lưới, upload/import, tìm kiếm, nút Thêm/Sửa/Xem/Xoá/Làm mới, phân quyền, mật khẩu). Đọc để bổ sung sau khi đã lấy bộ case chuẩn.
- `scripts/build_checklist.py` — sinh file xlsx từ JSON spec. **Template cố định của tester đã nhúng sẵn trong script** (mô tả ở `references/template.md`), không cần file template ngoài.
- `scripts/ghi_note.py` — ghi **câu hỏi phân tích tài liệu + câu trả lời của người dùng** vào sheet Note của file checklist / test case (xem mục 1b). Sửa trực tiếp XML nên không mất ảnh, không mất ghi chú cũ.

---

## 0b. Mức test (`--level`, mặc định `level` trong `.howls-tester.json`, không có thì `normal`)

| Mức | Bộ case viết |
|---|---|
| `happy` | §1 "Check giao diện"; mỗi control / nút / endpoint chỉ case **thành công với dữ liệu hợp lệ** (§2 "Nhập đầy đủ hợp lệ", xác nhận thành công ở §14–§16, §19 "dữ liệu hợp lệ"); mỗi chuyển trạng thái được phép 1 case; case kiểm tra DB khi thành công; màn thuộc quy trình: 1 luồng chính (tầng 3). |
| `normal` | `happy` + toàn bộ bộ case chuẩn §1–§17, §19 theo kiểu control (validate, biên, thông báo lỗi nguyên văn SRS, ô không được phép của ma trận Trạng thái × Thao tác, phân quyền SRS có, DB khi thất bại / Hủy); mỗi nhánh quy trình 1 luồng. |
| `carefully` | `normal` + thư viện `references/test-common.md` + nhóm hay bị quên §18 (dữ liệu biên, lịch sử, ảnh hưởng liên màn hình). |

- Số § là mục của `references/bo-case-chuan.md`. Mức không đổi template, cách viết hay độ ưu tiên; chỉ đổi số case.
- Mọi quy tắc "màn hình có gì mới viết cái đó" (mục 3) vẫn áp dụng ở mọi mức.
- Bổ sung case cho file đã có theo mức cao hơn: chèn vào đúng nhóm H1 (mục 4), không tạo phần riêng.

## 1. Đọc SRS (và đặc tả API)

1. PDF: đường dẫn có dấu tiếng Việt làm `pdftotext` lỗi → copy sang scratchpad với tên không dấu rồi chạy
   `pdftotext -layout -enc UTF-8 srs.pdf srs.txt`. Nếu bảng bị vỡ cột, đọc trực tiếp PDF bằng tool Read (theo trang).
2. DOCX: giải nén `word/document.xml` (zipfile) và lấy text; hoặc đọc bản PDF nếu có.
2b. Đặc tả API (`api.spec`: OpenAPI .yaml/.json, Postman collection): đọc trực tiếp; với mỗi endpoint ghi method, path, tham số path/query, body schema (trường, kiểu, bắt buộc, độ dài, enum), các mã response và body lỗi, yêu cầu xác thực / quyền. SRS và đặc tả khác nhau → SRS là chuẩn, đưa chỗ lệch vào "Câu hỏi cho BA".
3. Với **mỗi màn hình** (mã dạng `XXX.01`, `XXX.02`…) ghi lại:
   - Tiền điều kiện, vai trò người dùng, menu truy cập.
   - Bảng mô tả trường: tên, kiểu điều khiển, độ dài, giá trị mặc định, bắt buộc, ràng buộc.
   - Mọi câu thông báo / toast / popup (chép **nguyên văn**).
   - Luồng trạng thái (Nháp → Chờ duyệt → …), thao tác được phép ở từng trạng thái.
   - Phạm vi ảnh hưởng sang màn hình / chức năng khác, lịch sử xử lý, phân quyền.
4. Liệt kê các chỗ SRS **mơ hồ hoặc mâu thuẫn** (VD: có quy tắc nhưng nút không hiển thị) → ghi vào danh sách "Câu hỏi cho BA", **không tự đoán**. Nếu đã có quyết định của BA (trong sheet Note của file checklist, hoặc người dùng cho biết), áp dụng quyết định đó.
   **Mẫu đặt câu hỏi (bắt buộc):** trình bày câu hỏi thành **bảng** gồm 5 cột:

   | STT | Chức năng | Mô tả thắc mắc | Hệ thống hiện tại | Đề xuất |
   |---|---|---|---|---|
   | 1 | Khu dân cư văn hóa > Phê duyệt khu dân cư văn hóa > Xem danh sách (SRS KDCVH.04, tr. 12) | Danh sách sắp xếp theo tiêu chí nào? SRS không ghi. | Đang xếp theo Tên A→Z | Mới nhất lên đầu (theo Ngày gửi giảm dần) |

   - **STT**: đánh số liên tục để người dùng trả lời theo số.
   - **Chức năng**: đường dẫn `Menu cha > Menu chức năng > Màn hình / chức năng con`, thêm control nếu cần (VD `… > Thêm mới > trường Mã đăng ký`). **Bắt buộc ghi kèm mục và số trang SRS** của chỗ đang hỏi, đặt trong ngoặc ở cuối (VD `(SRS II.2.5.1.6, tr. 150–153)`), để người đọc mở đúng trang. SRS dạng .docx: lấy số trang thật (Word COM trên Windows: `Paragraph.Range.Information(3)` trên các dòng tiêu đề; hoặc xuất PDF bằng `soffice --headless --convert-to pdf` rồi tra trang), không ước lượng.
   - **Mô tả thắc mắc**: hỏi cụ thể điều chưa rõ / mâu thuẫn trong SRS; trích hoặc nhắc lại câu SRS đang hỏi (dòng nào của bảng mô tả trường, ý nào) để người đọc biết nó nằm ở phần nào.
   - **Hệ thống hiện tại**: hành vi đang thấy trên ứng dụng đang chạy (nếu đã xem); không có thì **để trống**.
   - **Đề xuất**: điều mình mong muốn hoặc cách hiểu cần BA xác nhận.
   Câu chưa có đáp án thì giữ lại trong bảng "Câu hỏi đang chờ" khi nhắc lại, không đổi STT.
   Câu nào người dùng **đã trả lời** thì ghi cả câu hỏi và câu trả lời vào **sheet Note** của file (mục 1b).
5. **Không đọc code, SRS là chuẩn.** Thứ tự ưu tiên: **quyết định BA (Note) > SRS > design BA**. Tên bảng / cột DB, endpoint mà SRS không ghi lấy từ design BA (`.howl/ba/design/<slug>.md`, mục Data model / API contract), ghi nguồn "theo design"; design cũng không có → ghi `<bảng>.<cột>` và đưa vào danh sách "Cần hỏi BA". Kết quả mong đợi luôn theo SRS, không theo hành vi hệ thống đang chạy.

## 1b. Ghi câu hỏi – câu trả lời vào sheet Note (bắt buộc)

Mỗi khi Claude **đặt câu hỏi về phân tích tài liệu** và người dùng **trả lời**, phải ghi cả câu hỏi lẫn câu trả lời vào **sheet `Note`** của file checklist / test case. Sheet Note là nơi lưu chính thức các quyết định nghiệp vụ của file đó (skill `tester-run` đọc lại sheet này khi chạy test).

**Áp dụng cho** mọi câu hỏi phân tích tài liệu đã có câu trả lời:
- câu hỏi cho BA / người dùng về điểm SRS mơ hồ, mâu thuẫn, SRS không nói tới (bảng ở mục 1.4);
- câu hỏi "Cần hỏi BA" (tên bảng / cột DB…) đã có đáp án;
- câu hỏi luồng nghiệp vụ của case mà SRS không mô tả, hỏi trong lúc chạy test (skill `tester-run` mục 3);
- câu trả lời đến ở **phiên làm việc sau** (câu hỏi đang chờ từ trước) cũng ghi như vậy.

Câu **chưa được trả lời thì không ghi** vào Note, vẫn nằm trong bảng "Câu hỏi đang chờ".

**Bảng trong sheet Note** (tiêu đề `CÂU HỎI PHÂN TÍCH TÀI LIỆU – TRẢ LỜI`, đặt bên dưới các ghi chú tester đã viết):

| STT | Chức năng | Câu hỏi | Hệ thống hiện tại | Đề xuất | Trả lời | Ngày trả lời | Case liên quan |
|---|---|---|---|---|---|---|---|

- **Chức năng, Câu hỏi, Hệ thống hiện tại, Đề xuất**: chép đúng nội dung đã hỏi người dùng (4 cột của bảng ở mục 1.4). STT do script tự đánh nối tiếp trong file.
- **Trả lời**: ghi **đúng ý người dùng trả lời**, không diễn giải thêm, không tự bổ sung quy tắc. Người dùng nêu nguồn (BA, dev…) thì ghi kèm, VD `BA xác nhận: …`. Người dùng trả lời "theo đề xuất" thì ghi `Theo đề xuất: <nội dung đề xuất>`.
- **Ngày trả lời**: ngày người dùng trả lời (dd/mm/yyyy).
- **Case liên quan**: Testcase_ID của các case được thêm / sửa theo câu trả lời (VD `XDS-25, TDX-3`); chưa có thì để trống.

**Ghi vào file nào:**
- File checklist / test case chứa màn hình mà câu hỏi nhắc tới (theo cột Chức năng). Một câu liên quan nhiều file thì ghi vào **từng file**.
- File **chưa được tạo** (hỏi trước khi viết): giữ lại các câu đã trả lời, đưa vào khoá `"qa"` của spec khi sinh file (mục 5), script tự ghi vào Note.
- Sinh lại file / tạo bản `_v<n+1>`: phải **mang toàn bộ câu hỏi – trả lời của bản cũ sang** (đọc bằng `--doc`, đưa vào `"qa"` của spec). Ghi chú tự do của tester trong Note bản cũ thì nhắc người dùng chép sang.

**Cách ghi:**
1. Áp dụng câu trả lời vào case trước (thêm / sửa đúng nhóm H1 của control, mục 4), lấy Testcase_ID cho cột "Case liên quan".
2. Viết `qa.json` (UTF-8) vào scratchpad:

```json
[
  {
    "file": "<testlog_dir>/<Phân hệ>/<file_prefix>Checklist_<TenChucNang>.xlsx",
    "qa": [
      {"chuc_nang": "Khu dân cư văn hóa > Phê duyệt khu dân cư văn hóa > Xem danh sách",
       "cau_hoi": "Danh sách sắp xếp theo tiêu chí nào? SRS không ghi.",
       "he_thong": "Đang xếp theo Tên A→Z",
       "de_xuat": "Mới nhất lên đầu (theo Ngày gửi giảm dần)",
       "tra_loi": "Sắp xếp theo Ngày gửi giảm dần",
       "ngay": "02/10/2026",
       "case": "XDS-25"}
    ]
  }
]
```

3. Chạy: `python "${CLAUDE_PLUGIN_ROOT}/skills/tester-testcase/scripts/ghi_note.py" qa.json`. Đọc lại các câu đã ghi: `python "${CLAUDE_PLUGIN_ROOT}/skills/tester-testcase/scripts/ghi_note.py" --doc <file.xlsx>`.
4. Script sửa trực tiếp XML của sheet Note: **giữ nguyên ảnh, công thức, ghi chú cũ**, sao lưu `.bak` trước khi ghi (quy tắc xlsx: `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` mục 2). Nhắc người dùng **đóng file trong Excel** trước khi ghi; script báo lỗi nếu file đang mở.
5. Người dùng **đổi câu trả lời** của câu đã ghi: chạy lại với đúng `chuc_nang` + `cau_hoi` cũ và `tra_loi` mới. Script cập nhật đúng dòng đó, không thêm dòng trùng. Nhớ sửa lại các case liên quan.
6. Báo lại người dùng: đã ghi bao nhiêu câu vào Note của file nào.

Sheet Note là nơi lưu chính thức quyết định BA của file đó, các phiên làm việc sau đọc lại từ đây.

## 2. Chia sheet

- Mỗi **chức năng/màn hình** một sheet: tên ngắn (VD `Xem DS`, `Thêm ĐX`, `Sửa ĐX`, `Xem ĐX`), kèm mã viết tắt 3–4 chữ in hoa (VD `XDS`, `TDX`, `SDX`, `XDX`) → mã TC sẽ là `XDS-1`, `XDS-2`…
- Màn thêm và sửa dùng chung một form → 2 sheet riêng: **Thêm** trước, **Sửa** chép từ Thêm rồi chỉnh (trường khóa Disabled, hiển thị dữ liệu đã lưu, thêm "Validate Dữ liệu").
- Màn xem → sheet riêng: "Validate Dữ liệu" + các case chế độ chỉ xem.
- Popup (chọn dữ liệu, xác nhận, trả lại…) đặt thành nhóm H1 trong sheet của màn gọi nó.

## 3. Bố cục trong một sheet: viết lần lượt theo từng control của SRS

Bố cục **không cố định**. Nó đi theo **bảng mô tả màn hình trong SRS** (cột STT / Tên trường / Kiểu điều khiển):

1. Lập danh sách **tất cả control** của màn hình theo đúng thứ tự STT trong SRS (textbox, combobox, date, file, bảng, từng nút, từng icon thao tác, phân trang, popup…). Không bỏ sót control nào, kể cả nút phụ (Thêm mới, Quay lại, Lịch sử xử lý…).
2. Với **mỗi control**, tạo một nhóm `[H1] <Tên control theo SRS>` và viết **hết** các case của control đó rồi mới sang control tiếp theo:
   - bộ case chuẩn theo kiểu control (xem `references/bo-case-chuan.md`), ví dụ textbox thì có mặc định/placeholder, maxlength, ký tự đặc biệt, HTML, khoảng trắng, chữ số, và tìm kiếm/validate riêng của trường đó;
   - các case bổ sung trong `references/test-common.md` ở mục ứng với kiểu control (VD trường số, email, dropdown lấy từ danh mục, file đổi đuôi, tìm kiếm bằng Enter / ký tự `%`). Chỉ lấy case phù hợp với ràng buộc SRS của control, viết lại theo phong cách checklist, không trùng với bộ chuẩn;
   - mọi ràng buộc, thông báo và điều kiện hiển thị mà SRS ghi ở dòng của control đó;
   - thành công/thất bại, popup xác nhận (Xác nhận/Đóng) của chính control đó.
   Dùng `[H2]` khi cần chia nhỏ trong một control (VD: nhóm "Kiểm tra hiển thị dữ liệu" trong Bảng danh sách, nhóm popup trong nút Gửi duyệt).
3. **Không gom chung nhiều control** vào một nhóm kiểu "Các trường text: A, B, C" hay "Validate chung". Mỗi control tự đủ case của nó.

Khung một sheet:

```
Tiền điều kiện                 (dòng 11, nội dung ở cột C)
Check giao diện                (case đầu tiên, Medium)
[H1] <Control STT 1>           → toàn bộ case của control 1
[H1] <Control STT 2>           → toàn bộ case của control 2
...                            (đúng thứ tự STT trong SRS)
[H1] <Control STT n>
[H1] Kết quả mong đợi chung của màn hình   (các ý ở mục "Kết quả mong đợi" của SRS chưa thuộc control nào, VD tìm kiếm kết hợp nhiều bộ lọc, thao tác theo trạng thái)
[H1] Phân quyền / Lịch sử xử lý / Ảnh hưởng liên màn hình   (nếu SRS có)
```

Ví dụ màn danh sách có SRS: 1 Từ khóa, 2 Năm, 3 Tháng, 4 Trạng thái, 5 Tìm kiếm, 6 Thêm mới, 7 Bảng, 8 Sửa, 9 Gửi duyệt, 10 Xóa, 11 Phân trang. Khi đó sheet có 11 nhóm H1 theo đúng thứ tự này. Case "tìm kiếm kết hợp nhiều bộ lọc" nằm trong nhóm của nút **Tìm kiếm** (control 5).

H1 = tiêu đề nhóm (nền xanh), H2 = nhóm con (nền cam). Dòng tiêu đề **không** có kết quả mong đợi nên không được đánh mã.

**Nguyên tắc chung: màn hình có gì mới viết cái đó.** Mọi bộ case chuẩn, nhóm và tầng nghiệp vụ bên dưới chỉ áp dụng khi màn hình đó **thực sự có** control hoặc chức năng tương ứng trong SRS. Không thêm nhóm hay case cho chức năng mà màn hình không có (VD màn không có trạng thái thì không viết thao tác theo trạng thái; màn không có lịch sử xử lý thì không có nhóm Lịch sử; màn không có file đính kèm thì không có bộ file).

## 3b. Logic nghiệp vụ: xác định màn hình có gì rồi mới viết

Trước khi viết, đọc mục "Quy trình nghiệp vụ" (các bước B0x, tác nhân) và phần mô tả của màn hình. Xác định màn hình **tham gia** vào những bước nào, có những quy tắc nghiệp vụ nào. Sau đó chỉ viết các tầng áp dụng:

| Tầng | Chỉ viết khi màn hình có | Viết ở đâu |
|---|---|---|
| 1. Quy tắc gắn với một control (VD gửi duyệt cần ≥ 1 khu dân cư; popup chỉ hiện khu chưa nằm trong đợt khác; không xoá hồ sơ đã phê duyệt) | Control đó có ràng buộc nghiệp vụ trong SRS | Trong nhóm H1 của chính control đó |
| 2. Quy tắc của cả màn hình (thao tác thay đổi theo trạng thái, dữ liệu theo vai trò, sắp xếp mặc định) | Màn hình có trạng thái / nhiều vai trò / quy tắc chung | Nhóm "Kết quả mong đợi chung của màn hình" |
| 3. Luồng xuyên màn hình, xuyên vai trò (VD tạo → gửi duyệt → trả lại → gửi lại → phê duyệt → thu hồi) | Màn hình là một bước trong quy trình nghiệp vụ **và** hành động trên màn hình làm thay đổi dữ liệu ở màn khác | Nhóm "Ảnh hưởng liên màn hình" của màn gây ra hành động. Chỉ tách sheet "Luồng nghiệp vụ" khi được yêu cầu viết checklist cho **cả quy trình** gồm nhiều màn |

Hướng dẫn cho từng tầng (khi áp dụng):
- **Tầng 2, màn có trạng thái:** lập ma trận *Trạng thái × Thao tác* từ SRS, chỉ gồm các trạng thái và thao tác **có trên màn này**. Mỗi ô được phép có 1 case thành công (trạng thái chuyển đúng). Mỗi ô không được phép có 1 case "không hiển thị / bị chặn". Ma trận chỉ dùng để soát độ phủ, không chép vào file. Case vẫn đặt ở nhóm của control thao tác.
- **Tầng 3:** mỗi case là một đường đi. Test case: cột D ghi các bước kèm vai trò (VD "1. CV: … 2. TP: …"). Checklist: tên case nêu rõ đường đi (VD "Luồng tạo → gửi duyệt → trả lại → gửi lại → phê duyệt"). Kết quả mong đợi kiểm tra dữ liệu ở **mọi màn bị ảnh hưởng** (trạng thái, danh hiệu, lịch sử, số liệu thống kê). Mỗi nhánh rẽ của quy trình mà màn này tham gia (duyệt / trả lại / thu hồi…) có ít nhất 1 luồng.
- Quy tắc nghiệp vụ SRS chưa nói rõ (VD khu đã thu hồi có được đề xuất lại không) → đưa vào "Câu hỏi cho BA", không tự viết kết quả.

## 3c. Ứng dụng API: viết theo từng endpoint

- Mỗi **nhóm tài nguyên** (resource / tag trong OpenAPI / folder trong Postman) một sheet, tên ngắn + mã viết tắt như mục 2 (VD sheet `API Đơn hàng`, mã `ADH`).
- Trong sheet, mỗi **endpoint** một nhóm `[H1] <METHOD> <path>` (VD `[H1] POST /orders`), theo thứ tự trong đặc tả / SRS; viết hết case của endpoint rồi mới sang endpoint sau. Có thể dùng `[H2]` chia nhỏ (VD "Validate body", "Xác thực – phân quyền").
- Case lấy từ bộ chuẩn **mục 19 của `references/bo-case-chuan.md`**, chỉ lấy case endpoint thực sự có; cộng thêm mọi ràng buộc của từng trường trong SRS / đặc tả.
- Kết quả mong đợi ghi rõ **mã HTTP** + nội dung body (trường, giá trị, câu thông báo nguyên văn SRS); không viết chung chung "trả về thành công".
- Endpoint làm thay đổi dữ liệu → có case kiểm tra DB (mục 4), như control web.
- Tiền điều kiện (dòng 11): base URL, cách lấy token, vai trò tài khoản dùng để gọi.

## 4. Quy tắc viết (bắt buộc)

**Tên case (cột B)**
- Dạng: `Kiểm tra <đối tượng> khi <điều kiện>`, `Nhập <dữ liệu> vào <trường>`, `<Hành động> thành công khi …` / `<Hành động> thất bại khi …`.
- Mỗi case chỉ kiểm tra **một** hành vi. Không gộp "Lưu nháp + Gửi duyệt" trong một dòng.
- Không có dòng nối tiếp thiếu tên case: mỗi dòng có cột F thì phải có cột B.

**Cột C, D, E**: theo bảng ở mục 0. Checklist để trống cột D (kể cả case DB và case luồng nghiệp vụ, khi đó thông tin cần thiết đưa vào tên case và kết quả mong đợi). Test case ghi đủ các bước cho **mọi** case.

**Kết quả mong đợi (cột F)**
- Viết thành dòng gạch đầu dòng `- `, mỗi ý một dòng.
- Thông báo / toast / tiêu đề popup chép **nguyên văn SRS**, đặt trong `“ ”`; dùng placeholder `<mã>`, `<Tên trường>`, `<n>` giống SRS.
- Nguồn của kết quả mong đợi là **SRS** (và quyết định BA), không phải hành vi thực tế trên hệ thống. Hệ thống khác SRS thì vẫn viết theo SRS (xem mục 1.5).
- Phải **kiểm chứng được**: không viết chung chung "Hiển thị đúng dữ liệu", "Hoạt động bình thường". Ghi rõ nguồn (bảng/cột trong DB), định dạng, cách tính.
- Tìm kiếm theo từ khóa trong SRS là "tìm theo mã hoặc tên" → hiểu là **chứa** (không viết "từ trái qua phải", không tách "tương đối / chính xác" nếu SRS không phân biệt).
- Case maxlength không ghi số ký tự của trường (tester tra SRS khi test).
- **Case bổ sung / chỉnh sửa (theo quyết định BA, SRS cập nhật, hay phát hiện thiếu) không được tách thành phần riêng** (không có nhóm kiểu "BỔ SUNG THEO SRS", "Theo BA"). Phân tích case đó thuộc control nào thì:
  - case mới → chèn vào **đúng nhóm H1 của control đó**, đúng vị trí logic trong nhóm;
  - case đã có nhưng sai/thiếu → **sửa trực tiếp** dòng đó, không thêm dòng mới trùng nội dung;
  - case thuộc nhiều control → đặt ở control gây ra hành vi (VD tìm kiếm kết hợp → nút Tìm kiếm);
  - ý của SRS không thuộc control nào → nhóm "Kết quả mong đợi chung của màn hình".

**Kiểm tra DB (bắt buộc cho mọi thao tác làm thay đổi dữ liệu)**
- Control nào làm thay đổi dữ liệu thì trong nhóm H1 của control đó có case kiểm tra DB. Ví dụ: nút Lưu / Lưu nháp / Gửi duyệt / Phê duyệt / Trả lại / Thu hồi, icon Xoá, Import, Upload file, popup xác nhận.
- Tên case: `Kiểm tra dữ liệu lưu trong DB khi <hành động> thành công` (và `… khi <hành động> thất bại / Hủy`).
- Test case: cột D ghi bước thao tác rồi bước truy vấn, VD `… 4. Nhấn [Lưu nháp]  5. Truy vấn bảng <bảng> theo <mã/khoá>`. Checklist: không ghi bước, tên bảng đưa vào kết quả mong đợi.
- Cột F: liệt kê cụ thể những gì phải đúng:
  - bản ghi mới / bản ghi được cập nhật tồn tại, **giá trị từng cột khớp dữ liệu đã nhập** (đã trim, đúng định dạng ngày/số, lưu HTML dạng text không thực thi);
  - các cột hệ thống: trạng thái, người tạo/sửa, ngày tạo/sửa, người/ngày duyệt… theo SRS;
  - **bảng liên quan**: bảng con (VD danh sách khu dân cư của đợt), bảng file đính kèm, bảng lịch sử xử lý, bảng lịch sử trạng thái / danh hiệu;
  - Xoá: xoá cứng hay xoá mềm (cờ xoá) theo SRS, dữ liệu ở bảng liên quan được xử lý đúng;
  - Thất bại / Hủy / Đóng popup: **DB không thay đổi**, không sinh bản ghi rác.
- **Case hiển thị dữ liệu** (màn danh sách, màn xem, "Validate Dữ liệu", dữ liệu trong lưới / popup / lịch sử): kết quả mong đợi ghi đúng câu `- Hiển thị đúng dữ liệu (DB bổ sung sau khi test)`. **Không** ghi tên bảng / cột (VD không viết `Hiển thị đúng CA_ACTIVITY.PURPOSE (giữ xuống dòng)`). Nếu SRS có quy tắc hiển thị riêng (định dạng dd/mm/yyyy, cách tính, không có giá trị thì hiển thị gì) thì thêm một dòng `- ` nêu quy tắc đó, không kèm tên cột.
- Tên bảng / cột chỉ dùng trong case **Kiểm tra dữ liệu lưu trong DB** (thao tác thay đổi dữ liệu). Chưa biết tên bảng / cột thì ghi `<bảng>.<cột>` và đưa vào danh sách "Cần hỏi BA". Không bỏ case.
- Độ ưu tiên: High.

**Độ ưu tiên (cột I)** — mọi case đều phải có:
- `High`: nghiệp vụ, luồng chính, validate trường, trạng thái, phân quyền, thông báo lỗi.
- `Medium`: Check giao diện, bộ case text chung, giao diện popup, lịch sử xử lý phụ.
- `Low`: đóng form, phân trang, chuyển trang.

**Không trùng lặp**: trước khi thêm case, kiểm tra trong cùng sheet đã có case cùng kết quả mong đợi chưa. Nhiều case có cùng một kết quả (VD 4 case đều ra "Mã Disabled") → gộp thành 1.

**Chính tả**: "sắp xếp", "đầy đủ", "Trạng thái", "bổ sung".

## 5. Sinh file Excel

Template cố định (sheet, cột, công thức, định dạng): xem `references/template.md`. Không thay đổi template.

1. Viết spec JSON (UTF-8) vào scratchpad:

```json
{
  "mode": "checklist",
  "output": "<testlog_dir>/<Phân hệ>/<file_prefix>Checklist_<TenChucNang>.xlsx",
  "project": "<project trong .howls-tester.json>",
  "version": "Ver 1",
  "srs": "<tên file SRS>",
  "author": "<tester trong .howls-tester.json>",
  "date": "dd/mm/yyyy",
  "sheets": [
    {
      "name": "Xem DS",
      "title": "Xem danh sách đề xuất",
      "code": "XDS",
      "precondition": "Người dùng đăng nhập ... với vai trò ..., chọn menu ...",
      "rows": [
        {"case": "Check giao diện", "expected": "- Giao diện sắp xếp cân đối, đầy đủ thành phần giống thiết kế.", "priority": "Medium"},
        {"h1": "Từ khóa"},
        {"case": "Kiểm tra giá trị mặc định", "expected": "- Mặc định trống, placeholder “Mã hoặc tên đợt đề xuất”", "priority": "High"},
        {"case": "Nhập ký tự đặc biệt vào trường Từ khóa", "data": "<> ,“ ,* ,%, () ,& ,+ \\\\ „\\, or, xor, and, =, .-", "expected": "- Nhập thành công\n- Hiện các kết quả đúng với từ khóa đã nhập nếu tồn tại.", "priority": "Medium"}
      ]
    }
  ]
}
```

   Chế độ test case: `"mode": "testcase"`, mỗi case thêm `"pre"` (cột C, tiền điều kiện riêng), `"steps"` (cột D, bắt buộc), `"testdata"` (cột E); không dùng `"data"`.

   Câu hỏi phân tích tài liệu đã được trả lời: thêm khoá `"qa"` cùng cấp với `"sheets"`, là danh sách object như trong `qa.json` ở mục 1b (`chuc_nang`, `cau_hoi`, `he_thong`, `de_xuat`, `tra_loi`, `ngay`, `case`). Script ghi các câu này vào sheet Note ngay khi sinh file.

2. Chạy: `python "${CLAUDE_PLUGIN_ROOT}/skills/tester-testcase/scripts/build_checklist.py" spec.json`
3. Script tự làm: mã TC cột A, công thức "Kết quả hiện tại" cột Q, bảng thống kê Pass/Fail/Untested/N/A theo High/Medium/Low (cùng một vùng `12:718`), dropdown kết quả/ưu tiên, bảng "Báo cáo kiểm thử", danh sách sheet có link ở "Tổng quan".
4. **Không ghi đè** file checklist đã có. Nếu file đích tồn tại → đặt tên `_v<n+1>` hoặc hỏi người dùng.
5. Sửa **checklist có sẵn** (có thể chứa ảnh): theo quy tắc xlsx ở `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` mục 2.

## 6. Tự kiểm tra trước khi giao

Đối chiếu từng màn hình trong SRS:
- [ ] Số nhóm H1 control bằng số dòng STT trong bảng mô tả màn hình, và cùng thứ tự.
- [ ] Mỗi control đã có đủ bộ case chuẩn theo kiểu điều khiển, và mọi ràng buộc ghi ở dòng của nó.
- [ ] Mỗi nút / icon thao tác có nhóm H1 riêng; mỗi popup có case hiện popup + xác nhận + hủy.
- [ ] Mỗi câu thông báo trong SRS xuất hiện nguyên văn ở ít nhất 1 case.
- [ ] Mỗi chuyển trạng thái và mỗi quy tắc "chỉ hiển thị với trạng thái …" có case.
- [ ] Các nhóm Phân quyền, Ảnh hưởng liên màn hình, Lịch sử xử lý **chỉ có khi màn hình có** chức năng đó; không có nhóm/case nào cho chức năng màn hình không có.
- [ ] (Màn có trạng thái) mọi ô của ma trận Trạng thái × Thao tác đều có case; (màn thuộc quy trình) mỗi nhánh quy trình màn tham gia có ít nhất 1 luồng.
- [ ] Mọi control làm thay đổi dữ liệu đều có case kiểm tra DB (cả khi thành công lẫn khi thất bại / Hủy).
- [ ] Không có kết quả mong đợi nào lấy theo hành vi hệ thống thay cho SRS; không có case nào dựa vào đọc code.
- [ ] Bộ case đúng mức test đã chọn (mục 0b): `happy` không lẫn case validate, `carefully` có đủ phần bổ sung.
- [ ] Không có case thiếu ưu tiên, thiếu tên, trùng kết quả.
- [ ] Checklist: cột D trống ở mọi case. Test case: mọi case có các bước đánh số; web: bước 1 là đường đi tới màn hình; API: có method, URL, header, body.
- [ ] (API) Mỗi endpoint trong đặc tả / SRS có nhóm H1 riêng, đủ case xác thực, phân quyền, validate, not found và kiểm tra DB khi làm thay đổi dữ liệu.
- [ ] Mọi câu hỏi phân tích tài liệu đã được người dùng trả lời đều có trong sheet Note (câu hỏi + câu trả lời + case liên quan); bản sinh lại / `_v<n+1>` không làm mất các câu của bản cũ.

## 7. Báo cáo lại cho người dùng

Trả lời ngắn gọn bằng tiếng Việt:
- Loại tài liệu (checklist / test case), đường dẫn file, số sheet, số case theo từng sheet (High/Medium/Low).
- **Câu hỏi cho BA**: các điểm SRS mơ hồ/mâu thuẫn, trình bày theo **bảng 5 cột** ở mục 1.4 (STT | Chức năng | Mô tả thắc mắc | Hệ thống hiện tại | Đề xuất), nêu case bị ảnh hưởng trong cột Mô tả thắc mắc.
- **Đã ghi vào sheet Note**: số câu hỏi – trả lời đã ghi / cập nhật, ở file nào (mục 1b).
- **Cần hỏi BA**: các bảng / cột DB còn để `<bảng>.<cột>` (design chưa có), kèm case liên quan.
- Mức test đã dùng (`happy` / `normal` / `carefully`).
- Các giả định đã dùng (nếu có).

## 7b. `audit`: kiểm tra độ phủ (không sửa file)

1. Đầu vào: SRS (gốc hoặc `.howl/ba/srs/<slug>.md`) + file checklist / test case. Liệt kê case từng sheet bằng `python "${CLAUDE_PLUGIN_ROOT}/shared/testcase_id.py" <file.xlsx> "<Tên sheet>"`; đọc cột "Kết quả mong đợi" bằng openpyxl `read_only` (tìm cột theo tiêu đề).
2. Độ phủ = mỗi dòng của SRS sau có ≥ 1 case, theo mức test của file: acceptance, chuyển trạng thái, ô role × thao tác (✓ và — có ý nghĩa), quy tắc trường (bắt buộc, độ dài, duy nhất), câu thông báo nguyên văn, endpoint + mã lỗi.
3. Báo thêm: case không còn nguồn trong SRS (SRS đã đổi), kết quả mong đợi chung chung không kiểm chứng được.
4. Mức: `block` = acceptance chưa có case · `should` = chuyển trạng thái / role × thao tác / quy tắc trường / thông báo / endpoint chưa có case · `nit` = case mất nguồn, mong đợi chung chung.

```md
### Findings — <file.xlsx> theo <SRS>

#### block

- <SRS §… dòng …>
  - problem: chưa có case.
  - fix: thêm case "<tên case>" vào nhóm [H1] <control>.

#### should

- …

#### nit

- …

block N · should N · nit N
```

Sửa độ phủ: chạy lại phần viết (mục 1–6) để chèn case vào đúng nhóm H1, không tạo nhóm "bổ sung".

## 8. Cần thêm / sửa gì thì sửa ở đâu

| Cần thêm / sửa | File (trong plugin) |
|---|---|
| Quy trình, phân tích SRS, mức test, chia sheet, bố cục, quy tắc viết, tự kiểm tra, báo cáo, audit | `skills/tester-testcase/SKILL.md` đúng mục |
| Bộ case chuẩn cho một kiểu control | `skills/tester-testcase/references/bo-case-chuan.md` |
| Case mẫu dùng chung (khi `TEST_common.xlsx` có bản mới) | chép đè `skills/tester-testcase/assets/TEST_common.xlsx`, cập nhật `references/test-common.md` |
| Template Excel (cột, công thức, định dạng) | `scripts/build_checklist.py` (`TEMPLATE_B64` và công thức) + `references/template.md`, hai chỗ phải khớp |
| Bảng câu hỏi – trả lời trong sheet Note | SKILL.md mục 1b + `scripts/ghi_note.py` (`COLS`, `TITLE`), hai chỗ phải khớp |
| Cấu hình dự án, quy tắc xlsx, mở trình duyệt | `shared/conventions.md` |

Quyết định BA riêng của từng dự án / module (không phải quy tắc chung) thì **không** đưa vào skill: ghi vào sheet Note của checklist đó (mục 1b).
