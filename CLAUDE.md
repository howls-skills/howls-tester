# howls-tester

Plugin Claude Code độc lập (4 skill vai Tester trong `skills/`, script dùng chung trong `shared/`); marketplace `howls-skills` ở repo riêng: https://scm.howlpendragon.io.vn/howls-skills/howls-skills.git.

## Nguồn version

- `.claude-plugin/plugin.json` → `version`.
- Sau khi release: sync `version` của entry `howls-tester` trong `.claude-plugin/marketplace.json` của repo marketplace.

## Quy tắc bump version + changelog (bắt buộc)

- Mọi commit sửa nội dung ⇒ cùng commit đó nâng version + thêm mục `CHANGELOG.md`. Không bump khi chỉ sửa `CLAUDE.md`, `.gitignore`.
- Semver: patch = fix, docs, refactor không đổi hành vi; minor = thêm skill/reference/flag/tính năng, đổi hành vi tương thích ngược; major = đổi schema JSON (spec, `qa.json`, `.howls-tester.json`), tên config, tên skill, flag CLI, hành vi mặc định, template Excel.
- Nhiều thay đổi một commit ⇒ lấy mức cao nhất, bump một lần.
- Mục changelog: `## [x.y.z] - YYYY-MM-DD` (ngày hôm nay, ISO), nhóm `### Added / Changed / Fixed / Removed`, mỗi dòng nói việc gì thay đổi cho người dùng.
- Trước khi commit: chạy `conda run -n base python tests/smoke_test.py` (Python 3 có openpyxl + Pillow).
- Sau khi commit: `git tag v<version>`.
- Commit message theo Conventional Commits, tiếng Việt.

## Quy ước

- Nội dung SKILL.md, reference, thông báo script: tiếng Việt có dấu đầy đủ.
- Không ghi tên dự án, URL, tên người, đường dẫn máy cụ thể vào skill: mọi thứ riêng của dự án nằm trong `.howls-tester.json` của người dùng (schema: `shared/conventions.md`).
- Skill tự đủ, không dùng `${CLAUDE_PLUGIN_ROOT}`: SKILL.md gọi `<SKILL_DIR>/scripts/...`, đọc `references/conventions.md`. Nguồn dùng chung ở `shared/` (và `ghi_note.py` của tester-testcase) được chép vào từng skill: sửa nguồn rồi `python tests/smoke_test.py --sync`.
- Tên skill `tester-<chức năng>` = tên thư mục; mỗi skill có 1 dòng nạp override dự án `.claude/skills/<skill>-x-*` (quy tắc đặt tên: `pm-evolve` của howls-pm, `references/constitution.md`). Đổi tên thư mục skill ⇒ sửa mọi `${CLAUDE_PLUGIN_ROOT}/skills/<skill>/...` và `tests/smoke_test.py`.
- Tester làm blackbox: không đọc / sửa source code, không viết unit test, không sửa SRS. Định dạng batch bug ở `shared/conventions.md` mục 5 phải khớp `references/handoff.md` của `pm-orchestrate` (howls-pm).
