# Verification report

## Executed in the build environment

Command: `python -m unittest discover -s tests -v`

Result: **5 passed, 0 failed**. Python 3.13.5; installed FastAPI 0.128.2, Pydantic 2.13.5, HTTPX 0.28.1, Bleach 4.1.0, python-multipart 0.0.29. The ZIP requirements request a more recent Bleach 6.x release; the exact dependency installation and rerun on the candidate's computer remain necessary because package downloads were unavailable here.

| Test | Result |
| --- | --- |
| Creation, rename, formatting, persisted reopen after app lifespan restart | Pass |
| Owner/editor/viewer permissions, sharing and revocation | Pass |
| File import, invalid extension, invalid encoding and maximum size | Pass |
| Validation, HTML sanitization, stale revision, authentication | Pass |
| Cross-origin write protection | Pass |

## Not yet verified

- Chromium UI smoke test: attempted, but local navigation returned `ERR_BLOCKED_BY_ADMINISTRATOR` due to the environment's browser policy. No successful browser run or actual UI screenshots are claimed.
- Hosted PostgreSQL adapter and live deployment: not tested; no database credentials or hosting account provided.
- Docker build: not executed.
- Mobile layout: responsive CSS is implemented, but not visually tested.

## Optional local browser test

Use a separate fresh database so the smoke test's document counts are predictable. Start the server in one terminal:

Windows Command Prompt:

```bat
set DB_PATH=data\browser-test.sqlite3
python -m uvicorn backend.main:app --port 8765
```

Linux/macOS:

```bash
DB_PATH=data/browser-test.sqlite3 python -m uvicorn backend.main:app --port 8765
```

In another terminal, activate your environment and run:

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tests/browser_smoke.py
```

The test checks sign-in, formatting through the toolbar, save, file import, refresh, sharing, edit and view-only roles. It expects a fresh database. Delete the test database after stopping the server to repeat. To save screenshots, create a `screenshots` directory and set `CAPTURE_SCREENSHOTS=1` in the test terminal. If it fails, inspect the error and reproduce the flow manually rather than reporting it as passed.

## Manual reviewer checklist

- [ ] Alice signs in and creates a document.
- [ ] Bold, italic, underline, H1/H2, bullet and numbered lists persist after save/reopen.
- [ ] Rename, search, refresh and explicit save work.
- [ ] Text import creates a separate document; unsupported files fail clearly.
- [ ] Bob receives edit access and changes persist for Alice.
- [ ] Carol receives view-only access and cannot edit/share/delete.
- [ ] Revoked access removes Bob's document from the shared list.
- [ ] Stale revision produces a clear conflict without discarding local content.
- [ ] Desktop and narrow mobile layouts are usable.
- [ ] Live URL works with HTTPS and persistent PostgreSQL storage after redeployment.
