#!/usr/bin/env python3
"""Lưu bằng chứng lỗi API (request + response) theo mẫu tester-evidence § 3b, tự che thông tin nhạy cảm.

  api_evidence.py <Screenshots/<nhóm API>/<Testcase_ID>.txt> --ten "Tên case" --loi "<thực tế>" --mong-doi "<đúng theo SRS>"
        --request "METHOD URL" [-H "Header: giá trị" ...] [--body-file F | --body "…"] --response <file đầu ra curl -sS -i>
        [--max-dong 200] [--ghi-de]
  api_evidence.py --self-check

Che bằng ***: header Authorization / Cookie / khoá API / token / mật khẩu (request), bỏ hẳn Set-Cookie (response);
tham số query, trường JSON, form có tên chứa password / passwd / pwd / secret / token / api key / auth / cookie / session /
signature / credential; chuỗi "Bearer|Basic …" và JWT ở mọi chỗ. Body JSON in đẹp; body > --max-dong dòng → giữ phần
đầu + "… (rút gọn)". Che riêng ở đây (không dùng mask-secrets.sh của howls-lib) vì cần che theo tên header / khoá JSON
và giữ nguyên email, dữ liệu test thường là bằng chứng của lỗi.
Mã thoát: 0 đã ghi · 1 file đã có (thêm --ghi-de) / không đọc được response · 2 sai tham số.
"""
import argparse
import datetime
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

KEY = re.compile(r"pass(word|wd)?|pwd|secret|token|api[-_]?key|auth|cookie|session|signature|credential", re.I)
INLINE = [(re.compile(r"\b(Bearer|Basic|Token)\s+[A-Za-z0-9._~+/=-]{8,}", re.I), r"\1 ***"),
          (re.compile(r"\beyJ[\w-]{5,}\.[\w-]{5,}\.[\w-]*"), "***")]
MASK = "***"


def scrub(text):
    for pat, rep in INLINE:
        text = pat.sub(rep, text)
    return text


def mask_json(v):
    if isinstance(v, dict):
        # khoá nhạy cảm ⇒ che cả giá trị, kể cả object/list lồng bên dưới
        return {k: (MASK if KEY.search(str(k)) else mask_json(val)) for k, val in v.items()}
    if isinstance(v, list):
        return [mask_json(x) for x in v]
    return v


def mask_query(q):
    return urlencode([(k, MASK if KEY.search(k) else v) for k, v in parse_qsl(q, keep_blank_values=True)], safe="*/:@")


def mask_url(url):
    p = urlsplit(url)
    netloc = re.sub(r"^[^@/]*@", "***@", p.netloc)               # user:pass@host
    frag = mask_query(p.fragment) if "=" in p.fragment else p.fragment  # vd #access_token=… của OAuth implicit
    return urlunsplit((p.scheme, netloc, p.path, mask_query(p.query) if p.query else "", frag))


def mask_headers(lines, drop_set_cookie=False):
    out = []
    for h in lines:
        name, sep, _ = h.partition(":")
        if drop_set_cookie and name.strip().lower() == "set-cookie":
            continue
        out.append(f"{name.strip()}: {MASK}" if sep and KEY.search(name) else h)
    return out


def body_text(raw, max_lines, content_type=""):
    raw = raw.strip()
    if not raw:
        return ""
    try:
        body = json.dumps(mask_json(json.loads(raw)), ensure_ascii=False, indent=2)
    except ValueError:
        body = mask_query(raw) if "x-www-form-urlencoded" in content_type.lower() or re.fullmatch(r"[^\s=&]+=[^\s&]*(&[^\s=&]+=[^\s&]*)*", raw) else raw
    lines = scrub(body).splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"… (rút gọn, tổng {len(lines)} dòng)"]
    return "\n".join(lines)


def split_response(text):
    """Đầu ra `curl -i`: lấy khối header cuối cùng (bỏ 100 Continue / chuyển hướng) + body."""
    text = text.replace("\r\n", "\n")
    head, body = "", text
    while body.startswith("HTTP/"):
        head, _, body = body.partition("\n\n")
    if not head:
        raise ValueError("không thấy dòng trạng thái HTTP/… — cần đầu ra của curl -sS -i")
    return head.split("\n"), body


def render(a, response_text, now=None):
    method, _, url = a.request.strip().partition(" ")
    req_headers = mask_headers(a.header or [])
    ctype = next((h.partition(":")[2] for h in a.header or [] if h.lower().startswith("content-type")), "")
    req_body = a.body if a.body is not None else (Path(a.body_file).read_text(encoding="utf-8") if a.body_file else "")
    head, body = split_response(response_text)
    rtype = next((h.partition(":")[2] for h in head[1:] if h.lower().startswith("content-type")), "")
    parts = [f"# {a.out.stem} — {a.ten}",
             f"Lỗi: {a.loi} — Mong đợi (SRS): {a.mong_doi}",
             f"Thời điểm: {now or datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "",
             "## Request", f"{method.upper()} {mask_url(url.strip())}", *req_headers, "", body_text(req_body, a.max_dong, ctype), "",
             "## Response", head[0], *mask_headers(head[1:], drop_set_cookie=True), "", body_text(body, a.max_dong, rtype), ""]
    return scrub("\n".join(parts))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--ten", required=True)
    ap.add_argument("--loi", required=True)
    ap.add_argument("--mong-doi", required=True)
    ap.add_argument("--request", required=True, help='"METHOD URL"')
    ap.add_argument("-H", "--header", action="append")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--body-file")
    g.add_argument("--body")
    ap.add_argument("--response", required=True)
    ap.add_argument("--max-dong", type=int, default=200)
    ap.add_argument("--ghi-de", action="store_true")
    a = ap.parse_args(argv)
    if " " not in a.request.strip():
        print('--request cần "METHOD URL"', file=sys.stderr)
        return 2
    if a.out.exists() and not a.ghi_de:
        print(f"{a.out} đã có (bằng chứng thứ hai của cùng case: hậu tố a/b/c; ghi đè: --ghi-de)", file=sys.stderr)
        return 1
    try:
        text = render(a, Path(a.response).read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError) as e:
        print(f"không đọc được response: {e}", file=sys.stderr)
        return 1
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(text, encoding="utf-8")
    print(f"Đã ghi {a.out} ({len(text.splitlines())} dòng, đã che thông tin xác thực)")
    return 0


def self_check():
    d = Path(tempfile.mkdtemp(prefix="api_evidence-"))
    big = json.dumps({"items": [{"id": i, "email": f"u{i}@x.vn"} for i in range(80)], "access_token": "abc.def",
                      "user": {"password": "p@ss", "name": "TESTCLAUDE"}})
    (d / "resp.txt").write_text("HTTP/1.1 100 Continue\r\n\r\nHTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
                                "Set-Cookie: sid=SECRET1\r\nX-Request-Id: r1\r\n\r\n" + big, encoding="utf-8")
    jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2lnbmF0dXJl"
    out = d / "API" / "ADH-3.txt"
    args = [str(out), "--ten", "Tạo hồ sơ", "--loi", "200", "--mong-doi", "400", "--request",
            "POST https://u:pw@api.x/v1/ho-so?keyword=abc&access_token=T0K3N", "-H", f"Authorization: Bearer {jwt}",
            "-H", "Cookie: sid=SECRET2", "-H", "X-Api-Key: K3Y", "-H", "Content-Type: application/json",
            "--body", json.dumps({"ten": "TESTCLAUDE", "password": "p2", "note": f"token {jwt}"}),
            "--response", str(d / "resp.txt"), "--max-dong", "50"]
    assert main(args) == 0
    t = out.read_text(encoding="utf-8")
    for secret in ("SECRET1", "SECRET2", "K3Y", "T0K3N", "p@ss", '"p2"', jwt, "abc.def", "u:pw"):
        assert secret not in t, (secret, t)
    assert "keyword=abc" in t and "access_token=***" in t and "Authorization: ***" in t and "Set-Cookie" not in t, t
    assert "HTTP/1.1 200 OK" in t and "100 Continue" not in t and "X-Request-Id: r1" in t and "u0@x.vn" in t, t
    assert "… (rút gọn, tổng" in t and t.startswith("# ADH-3 — Tạo hồ sơ\nLỗi: 200 — Mong đợi (SRS): 400"), t
    assert main(args) == 1 and main(args + ["--ghi-de"]) == 0
    (d / "bad.txt").write_text("không phải http", encoding="utf-8")
    assert main([str(d / "x.txt"), "--ten", "a", "--loi", "b", "--mong-doi", "c", "--request", "GET /", "--response", str(d / "bad.txt")]) == 1
    assert main([str(d / "y.txt"), "--ten", "a", "--loi", "b", "--mong-doi", "c", "--request", "GET", "--response", str(d / "resp.txt")]) == 2
    shutil.rmtree(d)
    print("SELF-CHECK OK: api_evidence (che header / query / JSON / JWT, bỏ Set-Cookie, khối header cuối, rút gọn body)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--self-check"]:
        self_check()
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
