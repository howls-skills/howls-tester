"""Smoke test howls-tester: chạy các script thật trên file mẫu trong thư mục tạm.

    python tests/smoke_test.py            # HOWLS_LIB=<repo howls-lib> nếu howls-lib không nằm cạnh repo này

Cần openpyxl + howls-lib; Pillow tuỳ chọn (bỏ qua bước annotate_image / ảnh trong xlsx nếu thiếu).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "skills"
LIB = Path(os.environ.get("HOWLS_LIB") or ROOT.parent / "howls-lib")
LIB_SCRIPTS = LIB / "scripts" if (LIB / "scripts").is_dir() else LIB
if not (LIB_SCRIPTS / "testcase_id.py").is_file():
    sys.exit(f"Không thấy howls-lib ở {LIB}: đặt HOWLS_LIB=<repo howls-lib>.")
os.environ["HOWLS_LIB"] = str(LIB)
sys.path.insert(0, str(LIB_SCRIPTS))
from testcase_id import testcase_ids  # noqa: E402

# Module dùng chung nằm ở howls-lib; chỉ bộ tìm howls-lib chép vào từng skill có script import lib.
# Nguồn sửa ở shared/_howls_lib.py, rồi `python tests/smoke_test.py --sync`.
SYNC = {
    ROOT / "shared/_howls_lib.py": [S / f"{s}/scripts/_howls_lib.py" for s in ("tester-testcase", "tester-run", "tester-report")],
}
SELF_CHECK = [S / "tester-run/scripts/ghi_ket_qua.py", S / "tester-run/scripts/gom_bug.py", S / "tester-run/scripts/retest_prep.py",
              S / "tester-report/scripts/build_report.py", S / "tester-evidence/scripts/api_evidence.py",
              *(LIB_SCRIPTS / n for n in ("testcase_id.py", "xlsx_xml.py", "batch_table.py", "tester_config.py"))]


def check_sync(fix=False):
    for src, dsts in SYNC.items():
        for d in dsts:
            if fix:
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, d)
            assert d.read_bytes() == src.read_bytes(), f"{d.relative_to(ROOT)} lệch {src.relative_to(ROOT)}: chạy python tests/smoke_test.py --sync"
    print("ok  bản chép trong skill khớp nguồn")


def run(script, *args, ok=True, cwd=None):
    p = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8", cwd=cwd)
    if ok:
        assert p.returncode == 0, f"{script.name} lỗi:\n{p.stdout}\n{p.stderr}"
    return p


QA = {"chuc_nang": "Danh mục > Xem danh sách", "cau_hoi": "Sắp xếp theo tiêu chí nào?",
      "he_thong": "", "de_xuat": "Mới nhất lên đầu", "tra_loi": "Theo đề xuất", "ngay": "01/10/2026", "case": "XDS-1"}


def tr(*cells):
    return "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"


def spec(mode, out):
    case = lambda name, **kw: {"case": name, "expected": f"- {name} đúng", "priority": "High", **kw}  # noqa: E731
    steps = {"steps": "1. Truy cập menu\n2. Nhấn [Lưu]"} if mode == "testcase" else {}
    return {"mode": mode, "output": str(out), "project": "Dự án mẫu", "srs": "SRS.pdf",
            "author": "Tester Mẫu", "date": "06/10/2026", "qa": [QA],
            "sheets": [{"name": "Xem DS", "title": "Xem danh sách", "code": "XDS", "precondition": "Đăng nhập",
                        "rows": [case("Check giao diện", **steps), {"h1": "Từ khóa"},
                                 case("Nhập ký tự đặc biệt", **steps), case("Nhập khoảng trắng", **steps),
                                 case("Nhập HTML", **steps)]}]}


def main():
    check_sync()
    tmp = Path(tempfile.mkdtemp(prefix="howls-tester-"))
    build, note = S / "tester-testcase/scripts/build_checklist.py", S / "tester-testcase/scripts/ghi_note.py"

    # 1. checklist
    ck = tmp / "Nhom" / "ABC_Testlog_Checklist_XemDS.xlsx"
    (tmp / "spec.json").write_text(json.dumps(spec("checklist", ck), ensure_ascii=False), encoding="utf-8")
    run(build, tmp / "spec.json")                  # tự tạo thư mục cha
    assert "đã tồn tại" in run(build, tmp / "spec.json", ok=False).stderr   # không ghi đè
    wb = openpyxl.load_workbook(ck)
    assert wb.sheetnames == ["Tổng quan", "Báo cáo kiểm thử", "Xem DS", "Note", "Giao diện"], wb.sheetnames
    ws = wb["Xem DS"]
    assert ws["F2"].value == "XDS" and ws["D12"].value is None
    assert wb["Tổng quan"]["F6"].value == "Tester Mẫu" and wb["Báo cáo kiểm thử"]["H6"].value == "Tester Mẫu"
    print("ok  build checklist")

    # 2. test case: có bước; thiếu bước thì lỗi
    tc = tmp / "ABC_Testlog_TestCase_XemDS.xlsx"
    (tmp / "spec_tc.json").write_text(json.dumps(spec("testcase", tc), ensure_ascii=False), encoding="utf-8")
    run(build, tmp / "spec_tc.json")
    assert openpyxl.load_workbook(tc)["Xem DS"]["D12"].value.startswith("1. Truy cập")
    bad = spec("testcase", tmp / "bad.xlsx")
    del bad["sheets"][0]["rows"][0]["steps"]
    (tmp / "bad.json").write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
    assert run(build, tmp / "bad.json", ok=False).returncode != 0
    print("ok  build testcase")

    # 3. sheet Note: thêm, đọc lại, cập nhật
    doc = lambda: json.loads(run(note, "--doc", ck).stdout)  # noqa: E731
    assert len(doc()) == 1
    q2 = dict(QA, cau_hoi="Có cho phép xoá?", tra_loi="Không", case="XDS-2")
    (tmp / "qa.json").write_text(json.dumps({"file": str(ck), "qa": [q2]}, ensure_ascii=False), encoding="utf-8")
    run(note, tmp / "qa.json")
    assert len(doc()) == 2
    (tmp / "qa.json").write_text(json.dumps({"file": str(ck), "qa": [dict(q2, tra_loi="Có")]}, ensure_ascii=False), encoding="utf-8")
    run(note, tmp / "qa.json")
    d = doc()
    assert len(d) == 2 and d[1]["tra_loi"] == "Có", d
    q3 = dict(QA, cau_hoi="Có phân trang?", tra_loi="Có")
    (tmp / "qa.json").write_text(json.dumps({"file": str(ck), "qa": [q3, dict(q3, tra_loi="Không")]}, ensure_ascii=False), encoding="utf-8")
    run(note, tmp / "qa.json")                     # trùng trong một qa.json: ghi một lần, bản sau cùng
    d = doc()
    assert len(d) == 3 and d[2]["tra_loi"] == "Không", d
    lock = ck.parent / ("~$" + ck.name)            # file khoá Excel = đang mở
    lock.write_bytes(b"")
    assert "đang mở" in run(note, tmp / "qa.json", ok=False).stderr
    lock.unlink()
    print("ok  ghi_note")

    # 4. Testcase_ID (dòng H1 không có mã)
    ids = [(r, i) for r, i, _ in testcase_ids(ck, "Xem DS")]
    assert ids == [(12, "XDS-1"), (14, "XDS-2"), (15, "XDS-3"), (16, "XDS-4")], ids
    print("ok  testcase_id")

    # 5. điền kết quả mẫu (file chưa có ảnh nên ghi bằng openpyxl được) + ảnh giả → báo cáo
    wb = openpyxl.load_workbook(ck)
    ws = wb["Xem DS"]
    ws["J12"] = "Pass"
    ws["J14"], ws["K14"] = "Pass", "Fail"         # lần 2 Fail → Fail
    ws["V14"], ws["W14"], ws["X14"] = "Không chặn ký tự đặc biệt", "Lưu được <>", "1. Nhập <>\n2. Lưu"
    ws["H14"] = "Medium"
    ws["J15"], ws["U15"] = "Fail", "Cần xác nhận: SRS không nói"
    ws["M16"] = "N/A"
    ws["S12"] = "Tester Mẫu"
    wb.save(ck)
    shots = ck.parent / "Screenshots" / "Xem danh sách"
    shots.mkdir(parents=True)
    (shots / "XDS-2a.png").write_bytes(b"x")
    (shots / "XDS-2b.png").write_bytes(b"x")
    (shots / "XDS-20.png").write_bytes(b"x")       # không được khớp nhầm XDS-2
    api = ck.parent / "Screenshots" / "API Danh mục"
    api.mkdir()
    (api / "XDS-2.txt").write_text("## Request\nGET /items\nAuthorization: ***\n", encoding="utf-8")
    report = S / "tester-report/scripts/build_report.py"
    out = run(report, ck, "--config", tmp / "none.json").stdout
    md_files = sorted(ck.parent.glob("Report_XemDS_*.html"))
    assert len(md_files) == 1, (out, md_files)
    md = md_files[0].read_text(encoding="utf-8")
    assert md.startswith("<!doctype html>") and "{{" not in md and "<title>Báo cáo kết quả kiểm thử: XemDS</title>" in md, md
    assert '<meta name="howl:checklist" content="ABC_Testlog_Checklist_XemDS.xlsx">' in md and '<pre class="mermaid">' in md, md
    assert '"Pass" : 1' in md and '"Fail" : 2' in md and '"N/A" : 1' in md, md
    assert tr("Xem DS", "Xem danh sách", 1, 2, 0, 1, 0, 4, "100.0%", "25.0%") in md, md
    assert tr("High", 1, 2, 0, 1, 0, 4) in md, md
    assert "<h2>3. Danh sách lỗi (1)</h2>" in md and tr(1, "XDS-2", "Không chặn ký tự đặc biệt", "Lưu được &lt;&gt;",
                                                        "1. Nhập &lt;&gt;<br>2. Lưu", "Medium")[:-5] in md, md
    img = quote("Screenshots/Xem danh sách/XDS-2a.png")
    assert f'<img src="{img}"' in md and "<figcaption>XDS-2: Không chặn ký tự đặc biệt" in md, md
    assert "XDS-2b.png" in md and "XDS-20.png" not in md
    assert f'<a href="{quote("Screenshots/API Danh mục/XDS-2.txt")}">' in md and 'src="Screenshots/API' not in md
    assert "<h2>4. Cần xác nhận (1)</h2>" in md and tr(1, "XDS-3")[:-5] in md and "THIẾU BẰNG CHỨNG" in md
    assert "<h2>5. Case chưa test (0)</h2>" in md and "Sheet Note có 3 câu hỏi" in md and "Tester Mẫu" in md
    run(report, ck, "--config", tmp / "none.json")
    assert len(list(ck.parent.glob("Report_XemDS_*_v2.html"))) == 1   # không ghi đè
    wb = openpyxl.load_workbook(ck)
    wb["Xem DS"]["M12"] = "Blocked"                # giá trị lạ → Untested + cảnh báo
    wb.save(ck)
    p = run(report, ck, "--config", tmp / "none.json", "--out", tmp / "r2.html")
    md2 = (tmp / "r2.html").read_text(encoding="utf-8")
    assert tr("Xem DS", "Xem danh sách", 0, 2, 1, 1, 0, 4)[:-5] in md2 and "XDS-1 (Blocked)" in md2 and "XDS-1 (Blocked)" in p.stderr, md2
    if "-v" in sys.argv:
        print(md)
    print("ok  build_report")

    # 6. annotate_image (tuỳ chọn)
    try:
        from PIL import Image
    except ImportError:
        print("skip annotate_image (thiếu Pillow)")
    else:
        Image.new("RGB", (400, 200), "white").save(tmp / "in.png")
        run(S / "tester-evidence/scripts/annotate_image.py", tmp / "in.png", tmp / "out.png", "--mark", "10,10,100,30|Lỗi: thử")
        assert Image.open(tmp / "out.png").getpixel((10 - 6, 30)) != (255, 255, 255)
        print("ok  annotate_image")

    # 7. --self-check của mọi script mới (skill + howls-lib)
    for script in SELF_CHECK:
        assert "SELF-CHECK OK" in run(script, "--self-check").stdout, script
    print(f"ok  --self-check ({len(SELF_CHECK)} script)")

    # 8. luồng thật trên template: ghi kết quả (giữ ảnh) → gom bug → retest → báo cáo kết luận
    proj = tmp / "proj"
    ck2 = proj / "Nhom" / "ABC_Testlog_Checklist_XemDS.xlsx"
    (tmp / "spec2.json").write_text(json.dumps(spec("checklist", ck2), ensure_ascii=False), encoding="utf-8")
    run(build, tmp / "spec2.json")
    try:
        from PIL import Image
        from openpyxl.drawing.image import Image as XlImage
    except ImportError:
        has_img = False
    else:
        Image.new("RGB", (40, 20), "red").save(tmp / "ui.png")
        wb = openpyxl.load_workbook(ck2)
        wb["Giao diện"].add_image(XlImage(str(tmp / "ui.png")), "B2")
        wb.save(ck2)                                    # file vừa sinh, chưa có ảnh: openpyxl được phép lưu
        has_img = True
    gkq = S / "tester-run/scripts/ghi_ket_qua.py"
    run(gkq, ck2, "Xem DS", "XDS-1", "--lan", "1", "--ket-qua", "Pass", "--nguoi-test", "Tester Mẫu")
    run(gkq, ck2, "Xem DS", "XDS-2", "--lan", "1", "--ket-qua", "Fail", "--ghi-chu", "Lỗi: lưu được — Mong đợi (SRS): chặn. XDS-2.png",
        "--ten-loi", "Không chặn ký tự đặc biệt", "--mo-ta", "Lỗi: lưu được — Mong đợi (SRS): chặn", "--buoc", "1. Nhập <>\n2. Lưu",
        "--muc-do", "Medium", "--nguoi-test", "Tester Mẫu")
    import zipfile
    with zipfile.ZipFile(ck2) as z:
        assert not has_img or any(n.startswith("xl/media/") for n in z.namelist()), z.namelist()
    ws = openpyxl.load_workbook(ck2)["Xem DS"]
    assert (ws["J12"].value, ws["J14"].value, ws["V14"].value, ws["H14"].value) == ("Pass", "Fail", "Không chặn ký tự đặc biệt", "Medium")
    shots = ck2.parent / "Screenshots" / "Xem danh sách"
    shots.mkdir(parents=True)
    (shots / "XDS-2.png").write_bytes(b"x")
    rel = ck2.relative_to(proj)
    out = run(S / "tester-run/scripts/gom_bug.py", rel, "--apply", cwd=proj).stdout
    batch = (proj / ".howl/tester/batches/bug-01.md").read_text(encoding="utf-8")
    assert "| XDS-2 | major | Không chặn ký tự đặc biệt | 1. Nhập <><br>2. Lưu | chặn | lưu được |" in batch and "major 1" in out, batch
    (proj / ".howl/dev/fixes").mkdir(parents=True)
    (proj / ".howl/dev/fixes/fix-01.md").write_text("---\nanswers: bug-01\n---\n| Testcase_ID | Root cause | Fix (files) | "
                                                    "Regression unit test | Status |\n|---|---|---|---|---|\n| XDS-2 | r | a | t | fixed |\n", encoding="utf-8")
    rp = S / "tester-run/scripts/retest_prep.py"
    assert "- XDS-2 | sheet Xem DS | dòng 14 | lần 2 |" in run(rp, "fix-01", "--apply", cwd=proj).stdout
    run(gkq, ck2, "Xem DS", "XDS-2", "--lan", "2", "--ket-qua", "Pass", "--nguoi-test", "Tester Mẫu")
    run(rp, "fix-01", "--apply", "--set", "XDS-2=verified", cwd=proj)
    assert "| verified |" in (proj / ".howl/tester/batches/bug-01.md").read_text(encoding="utf-8")
    p = run(report, ck2, "--config", tmp / "none.json", "--out", tmp / "r3.html", "--batches", proj / ".howl/tester/batches")
    assert "KẾT LUẬN: Không đạt" in p.stdout, p.stdout       # còn case High chưa test
    assert '<span class="badge fail">Không đạt</span>' in (tmp / "r3.html").read_text(encoding="utf-8")
    print("ok  ghi_ket_qua → gom_bug → retest_prep → build_report --batches" + (" (giữ ảnh)" if has_img else ""))

    shutil.rmtree(tmp)
    print("SMOKE TEST PASS")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--sync" in sys.argv:
        check_sync(fix=True)
    else:
        main()
