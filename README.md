# TeamDocs

A focused collaborative document workspace built for the Ajaia LLC full stack assignment. Create, edit, save, import, and share rich-text documents without a separate frontend build or external authentication service.

## 1. Local setup (Windows)

Requirements: Python 3.12 or 3.13, a modern Chromium browser (Chrome or Edge), internet access for the first dependency installation, and an optional code editor such as VS Code. No Node.js is required.

Extract the ZIP and open a terminal inside the `TeamDocs` folder (the folder containing `requirements.txt`). In **Command Prompt**:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open **http://127.0.0.1:8000**. The application creates its database and seeds three accounts on startup. The API reference is at http://127.0.0.1:8000/docs. Stop the server with Ctrl+C.

On macOS/Linux, replace the activation command with `source .venv/bin/activate`. PowerShell users can run `.\.venv\Scripts\python.exe` instead of activating the environment, if execution policy blocks scripts.

## 2. Demo credentials

All accounts use password `TeamDocs123!`.

| Account | Email | Suggested use |
| --- | --- | --- |
| Alice Morgan | alice@example.com | Create and own a document |
| Bob Patel | bob@example.com | Shared editor |
| Carol Chen | carol@example.com | Shared viewer |

Roles are assigned per document, not globally. Demo buttons fill the credentials. These are public demonstration accounts; never store confidential content in a public demo.

## 3. Review the main flow

1. Sign in as Alice. Select **New document** and enter a title.
2. Type text in the paper area. Select text to apply bold, italic or underline; use H1/H2, bullets and numbered lists. Click **Save changes** (or Ctrl/Cmd+S). Save is explicit, not automatic.
3. Return to the dashboard, reopen the document and refresh the page to verify saved content. A refresh returns to the dashboard, where the saved document can be reopened.
4. Use **Import file** and select `sample-notes.txt`. A separate editable document is created. Only UTF-8 `.txt` and `.md` files up to 256 KB are supported; Markdown is imported as literal text, not rendered Markdown. DOCX/PDF are not supported.
5. Open the original document and click **Share**. Grant `bob@example.com` Editor access and `carol@example.com` Viewer access.
6. Sign out, sign in as Bob and open **Shared with me**. Edit the title/content and save. Bob cannot share or delete the document.
7. Sign out, sign in as Carol. Open the same shared document and verify it is read-only.
8. Return as Alice, open Share, remove Bob, then verify Bob no longer sees the document. Only Alice can delete it (with confirmation).

For concurrent edits, open the same document in two browser profiles, save in one and attempt to save from the older copy. The server returns a conflict rather than overwriting the newer version. Copy your unsaved content before leaving/reopening.

## 4. Project structure

```text
TeamDocs/
├── backend/
│   ├── main.py              # Application entry point, routes, security headers
│   ├── config.py            # Runtime settings and seeded users
│   ├── db.py                # Database adapter and table initialization
│   ├── security.py          # Password hashes and cookie sessions
│   ├── schemas.py           # Request validation
│   ├── content.py           # Rich-text sanitization and file import
│   ├── auth_routes.py       # Login, logout, current user
│   ├── documents.py         # Document queries and permission checks
│   └── document_routes.py   # CRUD, upload, sharing endpoints
├── frontend/
│   ├── index.html           # UI structure
│   ├── css/styles.css       # Responsive layout and visual design
│   └── js/
│       ├── app.js           # Screen navigation and app initialization
│       ├── api.js           # Shared HTTP client
│       ├── dom.js           # DOM and feedback helpers
│       ├── dashboard.js     # Owned/shared lists and search
│       ├── editor.js        # Formatting, save, dirty-state handling
│       └── sharing.js       # Grant/list/revoke UI
├── tests/                   # API integration tests and optional browser smoke test
├── data/                    # Local database (generated at runtime)
├── requirements.txt
├── requirements-dev.txt
├── render.yaml              # Optional hosting blueprint
├── Dockerfile               # Portable deployment option
├── sample-notes.txt         # Example import
├── ARCHITECTURE.md
├── AI_WORKFLOW.md
├── DEPLOYMENT.md
├── TEST_REPORT.md
├── WALKTHROUGH_SCRIPT.md
├── VIDEO_LINK.txt
└── SUBMISSION.md
```

## 5. Automated tests

From the project root, with the virtual environment active:

```bat
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

The tests use a fresh temporary SQLite database, not the real demo database. They cover document creation/rename/reopen and formatting, role enforcement and revocation, import limits and invalid files, HTML sanitization, stale revision protection, authentication, and cross-origin writes. The optional Chromium test is described in `TEST_REPORT.md`.

## 6. Persistence and deployment

By default, `data/teamdocs.sqlite3` stores users, sessions, documents and sharing. Refreshing/restarting the local application does not erase it. To reset local demo state, stop the server and delete that file (this deletes all local documents).

Use PostgreSQL for a host whose filesystem is ephemeral. Set `DATABASE_URL` to a PostgreSQL connection URI and `SECURE_COOKIE=true` on an HTTPS host. The schema is created on startup. See **DEPLOYMENT.md** for the proposed Render + hosted PostgreSQL path and Docker alternative. Do not commit database credentials or use SQLite on an ephemeral host for a durable demo.

A live deployment and walkthrough recording are not included in this ZIP; the candidate must complete and verify both before submitting. The optional PostgreSQL adapter has not been integration-tested here. See `TEST_REPORT.md` for actual verification and `SUBMISSION.md` for pending items.

## 7. Scope choices

The editor uses the browser's built-in contenteditable/formatting commands. These commands are deprecated but practical for a small Chromium-focused prototype; a maintained editor library is the next step. No simultaneous cursor/presence, offline editing, comments, full version history, file previews, DOCX/PDF conversion, registration or email invitations. Sharing requires a seeded account. Public demo credentials and lack of rate limiting make this a prototype, not a production service. See `ARCHITECTURE.md` for more detail.
