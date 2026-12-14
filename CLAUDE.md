# howls-tester

Standalone Claude Code plugin (4 Tester-role skills in `skills/`; shared Python modules in the separate skill **howls-lib**); the `howls-skills` marketplace lives in its own repo: https://github.com/howls-skills/howls-skills-marketplace.git.

## Version source

- `.claude-plugin/plugin.json` → `version`.
- After a release: sync the `version` of the `howls-tester` entry in `.claude-plugin/marketplace.json` of the marketplace repo.

## Version bump + changelog rules (mandatory)

- Every commit that changes content ⇒ the same commit bumps the version and adds a `CHANGELOG.md` entry. No bump when only `CLAUDE.md` or `.gitignore` changes.
- Semver: patch = fix, docs, refactor with no behaviour change; minor = new skill/reference/flag/feature, backward-compatible behaviour change; major = changing a JSON schema (spec, `qa.json`, `.howls-tester.json`), a config name, a skill name, a CLI flag, default behaviour, or the Excel template.
- Several changes in one commit ⇒ take the highest level, bump once.
- Changelog entry: `## [x.y.z] - YYYY-MM-DD` (today, ISO), groups `### Added / Changed / Fixed / Removed`, each line says what changed for the user.
- Before committing: run `conda run -n base python tests/smoke_test.py` (Python 3 with openpyxl + Pillow; `HOWLS_LIB=<howls-lib repo>` when it is not a sibling of this repo).
- After committing: `git tag v<version>`.
- Commit messages follow Conventional Commits, in Vietnamese.

## Conventions

- SKILL.md, references and CLAUDE.md in English; deliverable content (checklist headers, sheet names, note templates, report text) and script messages stay Vietnamese with full diacritics; README + CHANGELOG follow DOC_LANG (Vietnamese).
- Do not put project names, URLs, personal names or machine paths in skills: everything project-specific lives in the user's `.howls-tester.json` (schema: `skills/tester-run/references/conventions.md`).
- Skills depend on **howls-lib** (installed next to them): `testcase_id.py`, `xlsx_xml.py`, `batch_table.py`, `tester_config.py` live there; SKILL.md calls `<SKILL_DIR>/../howls-lib/scripts/...` for its CLIs, and scripts `import _howls_lib` (finder: `HOWLS_LIB` → sibling `howls-lib` → `~/.agents/skills` → `~/.claude/skills`). The finder's source is `shared/_howls_lib.py`, copied into skills whose scripts import the lib: edit it, then `python tests/smoke_test.py --sync`.
- One copy of shared rules: `skills/tester-run/references/conventions.md`; the other skills link `<SKILL_DIR>/../tester-run/references/conventions.md`. `ghi_note.py` exists only in tester-testcase; tester-run calls it at `<SKILL_DIR>/../tester-testcase/scripts/ghi_note.py`.
- New scripts: stdlib (+ openpyxl for xlsx), `--self-check` on a temp fixture, exit 0/1/2, a summary last line; listed in `SELF_CHECK` of `tests/smoke_test.py`.
- Skill name `tester-<function>` = folder name; each skill has one line loading the project override `.claude/skills/<skill>-x-*` (naming rules: `pm-evolve` of howls-pm, `references/constitution.md`). Renaming a skill folder ⇒ update `tests/smoke_test.py`.
- The tester works blackbox: never reads / edits source code, writes no unit tests, never edits the SRS. The bug batch format in `conventions.md` § 5 must match `references/handoff.md` of `pm-orchestrate` (howls-pm).

## Where to change what

| To add / change | File |
|---|---|
| Process, SRS analysis, test level, sheet split, layout, self-check, report | `skills/tester-testcase/SKILL.md`, matching section |
| Writing rules, building the xlsx, audit, standard case sets, question table | `skills/tester-testcase/references/` `writing-rules.md`, `build-xlsx.md`, `audit.md`, `bo-case-chuan.md`, `note-qa.md` |
| Shared sample cases (new `TEST_common.xlsx`) | overwrite `skills/tester-testcase/assets/TEST_common.xlsx`, update `references/test-common.md` |
| Excel template (columns, formulas, formatting) | `scripts/build_checklist.py` (`TEMPLATE_B64`, formulas) + `references/template.md`, kept in step |
| Note sheet Q&A table | `references/note-qa.md` + `scripts/ghi_note.py` (`COLS`, `TITLE`), kept in step |
| Project config, xlsx rules, test data, bug batch block, browser | `skills/tester-run/references/conventions.md` (the only copy) |
| Testcase_ID / checklist reading, XML xlsx edits, batch tables, config check | howls-lib `scripts/` (`testcase_id.py`, `xlsx_xml.py`, `batch_table.py`, `tester_config.py`) — other repo |
| Writing results, bug batch, retest, report verdict, API evidence | `tester-run/scripts/` `ghi_ket_qua.py`, `gom_bug.py`, `retest_prep.py`; `tester-report/scripts/build_report.py`; `tester-evidence/scripts/api_evidence.py` |
