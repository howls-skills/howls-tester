"""Tìm howls-lib và thêm thư mục scripts/ của nó vào sys.path — `import _howls_lib` trước khi import module lib.

Bản chép từ shared/_howls_lib.py của repo howls-tester (sửa ở nguồn rồi `python tests/smoke_test.py --sync`).
Thứ tự: biến HOWLS_LIB (gốc howls-lib hoặc thư mục scripts/ của nó) → <thư mục skills chứa skill này>/howls-lib/scripts
(realpath, theo symlink) → ~/.agents/skills/howls-lib/scripts → ~/.claude/skills/howls-lib/scripts. Không thấy → exit 2.
"""
import os
import sys
from pathlib import Path


def lib_dir():
    env = os.environ.get("HOWLS_LIB")
    if env:
        for c in (Path(env) / "scripts", Path(env)):
            if (c / "xlsx_xml.py").is_file():
                return c
        sys.stderr.write(f"HOWLS_LIB={env} không chứa scripts của howls-lib (cần xlsx_xml.py).\n")
        sys.exit(2)
    skills = Path(os.path.realpath(__file__)).parent.parent.parent
    home = Path.home()
    for c in (skills / "howls-lib/scripts", home / ".agents/skills/howls-lib/scripts", home / ".claude/skills/howls-lib/scripts"):
        if c.is_dir():
            return c
    sys.stderr.write("Không tìm thấy howls-lib: cài skill howls-lib cạnh các skill howls (~/.agents/skills/howls-lib) "
                     "hoặc đặt biến HOWLS_LIB trỏ tới nó.\n")
    sys.exit(2)


LIB = lib_dir()
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))
