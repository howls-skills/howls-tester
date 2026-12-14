# howls-tester shared conventions

Every skill in the plugin (`tester-testcase`, `tester-run`, `tester-evidence`, `tester-report`) follows the conventions below. This is the only copy: the other skills link `<SKILL_DIR>/../tester-run/references/conventions.md`.

The tester works **blackbox**: sources are the SRS, the API spec, the BA design (table / column names) and the running application; never read or edit source code.

**Test data.** Never change or delete application data without the user's permission. Data the tester creates starts with the prefix `TESTCLAUDE` and is cleaned up after the run; report anything that could not be deleted.

Scripts are run with `python` (Python 3 with openpyxl, Pillow optional); when no `python` command exists use `python3`. Shared modules (`testcase_id.py`, `xlsx_xml.py`, `batch_table.py`, `tester_config.py`) live in the skill **howls-lib**, installed next to the howls skills (`<SKILL_DIR>/../howls-lib/scripts/`); scripts also find it through `HOWLS_LIB`, `~/.agents/skills/howls-lib`, `~/.claude/skills/howls-lib`, and stop with exit 2 when it is missing.

## 1. Project config `.howls-tester.json`

Placed in the project's **working directory** = the project root: the git top level (`git rev-parse --show-toplevel`) when the agent was started in a sub-folder such as `<root>/.howl` (a tester pane), otherwise the folder the agent has open. Every relative path below is relative to that root. One file per project, so the same skills serve many projects.

| Key | Required | Meaning | Used by |
|---|---|---|---|
| `project` | yes | Project name, written to the overview sheet and the report header | tester-testcase, tester-report |
| `file_prefix` | yes | Prefix of checklist / test case file names. File: `<file_prefix>Checklist_<TenChucNang>.xlsx` or `<file_prefix>TestCase_<TenChucNang>.xlsx` | tester-testcase |
| `testlog_dir` | no | Root folder for checklists, bug evidence, reports, `/` separators. **Default `.howl/tester`** (relative to the working directory, next to howls-team's `.howl/pm`, `.howl/ba`, `.howl/dev`); set it only to put things elsewhere. Split inside by `<business-group>/` | all skills |
| `tester` | yes | Tester name: creator, reviewer, tester column | tester-testcase, tester-run, tester-report |
| `app_types` | yes | Application types to test: `["web"]`, `["api"]` or `["web", "api"]` | all skills |
| `level` | no | Default test level when writing test cases: `happy` (fast-path: success flows + UI check + DB check), `normal` (standard case set), `carefully` (adds TEST_common + often-forgotten groups). Default `happy` by risk under `pm-orchestrate` (leave unset to keep risk-based selection) and `normal` standalone; when set it overrides Gate 1; defined in `tester-testcase` | tester-testcase, tester-run |
| `db` | no | `{ "type": "...", "query_hint": "..." }`: DB type and how to query it to check data (e.g. a client command, a preconfigured connection name). **Never** a password | tester-testcase, tester-run |
| `api` | for API tests | `{ "base_url": "...", "auth": "...", "token_env": "...", "spec": "...", "tool": "..." }`: base URL; how authentication works (e.g. `Bearer token`, `API key header X-Api-Key`); **name of the environment variable** holding the token (never the token); API spec file (OpenAPI / Postman collection); the project's API tool (e.g. `newman`, `httpie`), empty → `curl` | tester-testcase, tester-run, tester-evidence |
| `site_url` | for web tests | URL of the web application under test. Absent → `envs.test.url` from `.howl/config.yaml` when present | tester-run, tester-evidence |
| `browser` | no | Browser driver for web tests: `orca` (default) or `playwright`. Order: the PM brief's `Browser:` line, then this key, then `orca`; Playwright is used only when one of the first two names it. The chosen driver is unreachable or fails (Orca: `orca status --json` → `.result.runtime.reachable` is not `true`; CLI: `orca` on PATH, else `/Applications/Orca.app/Contents/Resources/bin/orca`) → never switch driver yourself: under a brief `STATUS: BLOCKED — browser <driver>: <error>`; standalone, ask the user once and write this key | tester-run, tester-evidence |
| `auth_state` | no | Playwright only, optional: storage-state file to save the web login as well (the persistent project profile already keeps it) (e.g. `.auth/state.json`); add it to `.gitignore` | tester-run |
| `tmp_dir` | no | Temp-file folder (JS scripts run through `browser_run_code_unsafe`…), default `.playwright-mcp/tmp` | tester-run, tester-evidence |
| `report_name` | no | Report name pattern, default `Report_{feature}_{date}.html` (`{feature}` = TenChucNang, `{date}` = yyyymmdd) | tester-report |

Example (illustrative values, replace with the project's):

```json
{
  "project": "Hệ thống Quản lý ABC",
  "file_prefix": "ABC_Testlog_",
  "tester": "Nguyễn Văn A",
  "app_types": ["web", "api"],
  "level": "normal",
  "db": { "type": "PostgreSQL", "query_hint": "psql -h localhost -U readonly abc" },
  "api": {
    "base_url": "https://api.example.com/v1",
    "auth": "Bearer token trong header Authorization",
    "token_env": "ABC_API_TOKEN",
    "spec": "docs/openapi.yaml",
    "tool": ""
  },
  "site_url": "https://demo.example.com",
  "browser": "orca",
  "auth_state": ".auth/state.json",
  "tmp_dir": ".playwright-mcp/tmp",
  "report_name": "Report_{feature}_{date}.html"
}
```

**How skills use this file:**
1. At the start run `python "<SKILL_DIR>/../howls-lib/scripts/tester_config.py" check [--need web|api]` (finds the file in the working directory or the git top level, fills defaults, checks required keys and that the `api.token_env` variable is set without printing it; `show` / `get <key>` print the effective config). Exit 0 = complete.
2. Exit 1 → it lists every missing item: ask the user **once** for all of them, then write (or extend) the file. Do not ask again later.
3. Never write passwords or tokens into this file. The API token is read from the environment variable named in `api.token_env`; never print it, never write it into evidence or reports.
4. Ask only for keys relevant to the project's `app_types` (an API-only project is not asked for `site_url`, `browser`, `auth_state`).

## 2. Editing .xlsx files without losing images

Checklist / test case files often contain images (the "Giao diện" sheet, images in the Note sheet). openpyxl **drops images** when it saves.

- File with images (or unsure) → **do not save it with openpyxl**. Write through the scripts that edit the sheet XML inside the .xlsx package (howls-lib `xlsx_xml.py`): results with `tester-run` `scripts/ghi_ket_qua.py`, the Note table with `tester-testcase` `scripts/ghi_note.py`; otherwise only read. They back up `<file>.bak` and stop when the file is open in Excel (lock file `~$<name>.xlsx`): ask the user to close it.
- A file just generated by `build_checklist.py` (no images yet) may be written with openpyxl.
- Column A (Testcase_ID) and Q (current result) are formulas and script-generated files have no cached values → never read the cell; look the ID up with `python "<SKILL_DIR>/../howls-lib/scripts/testcase_id.py" <file.xlsx> "<Tên sheet>" ["từ khóa tên case" | số dòng]`, which prints `dòng <n>  <Testcase_ID>  <Tên test case>` (no filter = every case of the sheet). Check it is the row of the case under test before using the ID.
- Find columns by **header text** in the header row; never assume column positions.
- Column **Mã Bug** is never filled by a skill: the user fills it by hand after logging the bug in the project's bug tracker.

## 3. Browser (web tests only)

Pick the driver per § 1 `browser`. Every driver: one tab / browser per tester, never touch other tabs, the user's own browser session or another tester's.

**Login (both drivers).** Open `site_url`. Already logged in by the profile (not redirected to a login page) → skip login. Redirected to a login page → **log in automatically** with the test account in `.howl/tester/.env`:

```dotenv
HOWL_LOGIN_USER=<tài khoản test>
HOWL_LOGIN_PASSWORD=<mật khẩu>
```

- File or key missing → ask the user **once** (remind them: a test account, never a real one), write `.howl/tester/.env` with mode `0600` (`chmod 600`), add the line `.howl/tester/.env` to the project's `.gitignore` if absent. Later runs read the file and never ask again.
- Present → find the user / password fields and the login button from a snapshot, fill, submit, then check the page left the login screen.
- **Stop, do not retry** when: still on the login page, wrong user / password, account locked, or OTP / 2FA / captcha / SSO / passkey needs an outside action. Ask the user to **log in by hand** in the open browser window (Orca: that visible tab; the login then persists in the profile) and continue only after they confirm. Wrong password → ask whether to update `.env`.
- Never print the password to the screen, checklist, report, bug batch or evidence; never take a screenshot while a form holds the password.

### 3a. Orca (default; works from any agent CLI through the shell)

CLI: `orca` on PATH, else `/Applications/Orca.app/Contents/Resources/bin/orca`. Add `--json` to read results.

1. **Profile.** `orca tab profile list --json` → `.result.profiles[]` (`id`, `label`, `scope`). The `default` profile is imported from the machine's real Chrome → **never test in it**. Use the project profile `howl-<project>`; absent → create it once: `orca tab profile create --label howl-<project> --scope isolated --json`.
2. **Open.** `orca tab create --url <site_url> --profile <id> --json` → keep `result.browserPageId`; pass `--page <browserPageId>` on every later command. One tab per tester.
3. **Viewport** (instead of maximizing the window): `orca viewport --page <id> --width 1440 --height 900 --json`. Responsive / device cases: `orca viewport … --mobile` or `orca set device --page <id> --name "<device>"`. Every page load resets it → set it again after `goto`.
4. **Act.** `orca snapshot --page <id> --interactive` gives element refs `@eN`; then `orca click|fill|select|check|hover|upload --page <id> --element @eN [--value …|--files …]`, `orca type --input …`, `orca keypress --key …`. Refs die on navigation (error `browser_stale_ref`) → snapshot again. Wait with `orca wait --page <id> --text|--selector|--url|--load`. Page text: plain `orca snapshot --page <id>` or `orca exec --page <id> --command "read"`. JS dialogs: `orca dialog accept|dismiss`.
5. **Screenshot.** `orca screenshot --page <id>` (viewport) and `orca full-screenshot --page <id>` save a PNG and print its path; in Orca's desktop browser the image is in CSS pixels.

### 3b. Playwright MCP (only when the brief or the config names it, § 1)

Tests run on a **persistent per-project Chrome profile** (never the machine's real profile): the wrapper gives profile `~/.howl/playwright-profiles/<project>`; profile held by another session → `<project>-2`, `-3`…; profiles are never deleted, so the login survives between runs.

Where the server comes from: Claude — the project `.mcp.json` written by `pm-init` (howls-pm); codex and agy — user scope, registered by `install.sh --playwright` of the marketplace repo with the wrapper `~/.howl/bin/playwright-mcp.sh`. Parallel testers pin a profile with the environment variable `HOWL_PW_PROFILE`. No Playwright server in the session → tell the user which of those to run; do not test.

0. Playwright MCP must run through the wrapper (`.howl/bin/playwright-mcp.sh` of the project, or `~/.howl/bin/playwright-mcp.sh`), e.g. the project `.mcp.json`:
   ```json
   {"mcpServers":{"playwright":{"command":"bash","args":[".howl/bin/playwright-mcp.sh"]}}}
   ```
   No wrapper, the MCP points `--user-data-dir` at the machine's real profile, or unclear → tell the user to run `pm-init` (or `install.sh --playwright`); do not test.
1. Open the browser, then **maximize the window** through CDP with `browser_run_code_unsafe`:
   ```js
   async (page) => {
     const s = await page.context().newCDPSession(page);
     const { windowId } = await s.send('Browser.getWindowForTarget');
     await s.send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'maximized' } });
   }
   ```
2. Go to `site_url` and log in per **Login** above (fields found with `browser_snapshot`).
3. `auth_state` set (optional; the persistent profile already keeps the login): after logging in, save it with `page.context().storageState({ path: '<auth_state>' })` for reuse in the run.
4. `browser_file_upload` only accepts files inside the working directory; for files outside it use `setInputFiles` in `browser_run_code_unsafe`.
5. Temp files with sensitive data (the test account password) go in `tmp_dir` and are **deleted right after the run**; never put the working directory (cwd) inside the temp folder, or the delete is blocked.

## 4. Calling APIs (API tests)

1. URL = `api.base_url` + endpoint path. Build the auth header per `api.auth`, value from the environment variable `api.token_env` (e.g. `-H "Authorization: Bearer $ABC_API_TOKEN"`); variable missing → ask the user to `export` it, never ask for the token value.
2. Tool: `api.tool` when the project chose one; otherwise `curl` (`curl -sS -i -X <METHOD> <URL> -H ... --data-binary @body.json`) or `python` `urllib.request`.
3. Never print a command with the token substituted; when saving a request as evidence, replace the auth header / cookie / API key with `***`.
4. Endpoints that change data (POST/PUT/PATCH/DELETE) on a shared environment: run only with the user's permission; test data per **Test data** above.

## 5. Bug batch (`.howl/tester/batches/bug-NN.md`)

Owner of the format: `pm-orchestrate` `references/handoff.md` (howls-pm); this is the block the tester fills. Always under `.howl/tester/batches/`, whatever `testlog_dir` is. `tester-run` writes it; `tester-report` reads it.

```markdown
---
batch: bug-NN
created: yyyy-mm-dd
checklist: <đường dẫn file .xlsx>
---

# Bug batch bug-NN — <feature slug>

| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status | Source |
|---|---|---|---|---|---|---|---|---|
| XDS-12 | major | <tên lỗi> | 1. …<br>2. … | <theo SRS §…> | <thực tế> | <đường dẫn ảnh / .txt> | open | - |
```

- Severity: `block` (feature unusable or data wrong) · `major` (works with a wrong result or a workaround) · `minor` (cosmetic, wording).
  Tester mapping: data leak or privilege bypass → `block`; wrong business rule, validation, message or state → `major`; UI or a Low-priority case → `minor`.
- Status (only the tester writes it): `open`; on `retest`, `fixed` / `wontdo` copied from the fix batch `.howl/dev/fixes/fix-NN.md` (dev writes, tester reads), then `verified` / `reopened` per retested case.
- Source: `jira:<KEY>` when the bug comes from a Jira ticket given by the user or the brief, otherwise `-`.
- Multi-line cells use `<br>`; never write tokens or passwords.
