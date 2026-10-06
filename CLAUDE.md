# howls-tester

Plugin Claude Code độc lập (4 skill kiểm thử trong `skills/`, script dùng chung trong `shared/`); marketplace `howls-skills` ở repo riêng: https://scm.howlpendragon.io.vn/howls-skills/howls-skills.git.

## Nguồn version

- `.claude-plugin/plugin.json` → `version`.
- Sau khi release: sync `version` của entry `howls-tester` trong `.claude-plugin/marketplace.json` của repo marketplace.

## Quy tắc bump version + changelog (bắt buộc)

- Mọi commit sửa nội dung ⇒ cùng commit đó nâng version + thêm mục `CHANGELOG.md`. Không bump khi chỉ sửa `CLAUDE.md`, `.gitignore`.
- Semver: patch = fix, docs, refactor không đổi hành vi; minor = thêm skill/reference/flag/tính năng, đổi hành vi tương thích ngược; major = đổi schema JSON (spec, `qa.json`, `.howls-tester.json`), tên config, tên skill, flag CLI, hành vi mặc định, template Excel.
- Nhiều thay đổi một commit ⇒ lấy mức cao nhất, bump một lần.
- Mục changelog: `## [x.y.z] - YYYY-MM-DD` (ngày hôm nay, ISO), nhóm `### Added / Changed / Fixed / Removed`, mỗi dòng nói việc gì thay đổi cho người dùng.
- Trước khi commit: chạy `python tests/smoke_test.py` (Python 3 có openpyxl + Pillow, VD conda base).
- Sau khi commit: `git tag v<version>`.
- Commit message theo Conventional Commits, tiếng Việt.

## Quy ước

- Nội dung SKILL.md, reference, thông báo script: tiếng Việt có dấu đầy đủ.
- Không ghi tên dự án, URL, tên người, đường dẫn máy cụ thể vào skill: mọi thứ riêng của dự án nằm trong `.howls-tester.json` của người dùng (schema: `shared/conventions.md`).
- SKILL.md gọi script qua `${CLAUDE_PLUGIN_ROOT}/...`; script tìm `shared/` theo vị trí file của chính nó (`Path(__file__).resolve().parents[3] / "shared"`).
