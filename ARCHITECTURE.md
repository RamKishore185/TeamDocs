# Architecture and product decisions

## Goal and scope

TeamDocs focuses on a single coherent journey: create a document, write and format it, save it, share it with a colleague and reopen it from either account. File import is another way to start a document. A lightweight login demonstrates ownership without spending the timebox on registration, email delivery or account recovery.

## System layout

```text
Browser: modular HTML + CSS + JavaScript
   | same-origin JSON / multipart HTTP + session cookie
FastAPI routes: auth, documents, sharing
   | validation / authorization / sanitization
Document service + database adapter
   | parameterized SQL
SQLite (local) OR PostgreSQL (hosted, optional)
```

The UI and API are served by one process. There is no separate frontend build, CORS configuration or external CDN dependency. Pydantic validates payloads, and the database layer uses parameterized queries. The SQLite implementation is the tested default. PostgreSQL support uses equivalent SQL and a small placeholder adapter; it still requires verification against a real PostgreSQL instance.

## Data model

- `users`: stable ID, unique email, name, salted PBKDF2 password hash.
- `documents`: UUID, owner FK, title, sanitized HTML content, revision number, UTC timestamps.
- `shares`: unique pair of document/user FKs, editor/viewer permission; cascades when a document is deleted.
- `sessions`: hash of a random opaque cookie token, user FK and expiration timestamp.

## Authorization model

| Action | Owner | Shared editor | Shared viewer | No access |
| --- | --- | --- | --- | --- |
| List/read | Yes | Yes | Yes | No |
| Rename/edit/save | Yes | Yes | No | No |
| Grant/revoke access | Yes | No | No | No |
| Delete | Yes | No | No | No |

Server-side checks are authoritative; hiding a button is only a UX aid. An unrelated account receives 404 for the document. Writes check both the role and revision; older edits receive 409. Sessions use HttpOnly, SameSite=Strict cookies and Secure cookies when configured for HTTPS. User-facing strings are assigned as text; rich HTML is sanitized using an allowlist, dropping attributes and unsupported tags. The editor pastes text only. Browser mutation requests with mismatched origins are blocked.

## Main endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/auth/login` | Create session |
| GET | `/api/auth/me` | Current account |
| POST | `/api/auth/logout` | Delete session |
| GET/POST | `/api/documents` | List/create documents |
| POST | `/api/documents/import` | Multipart text import |
| GET/PUT/DELETE | `/api/documents/{id}` | Read/update/delete |
| GET/POST | `/api/documents/{id}/shares` | List/grant access |
| DELETE | `/api/documents/{id}/shares/{user_id}` | Revoke access |
| GET | `/api/health` | Health check |

## Tradeoffs and next steps

- Explicit saving plus revision checking instead of WebSocket collaboration or a CRDT. This prevents silent lost updates but cannot merge concurrent changes. A user may need to manually copy edits before reopening.
- Store sanitized HTML rather than a custom editor JSON format. Basic formatting persists, but paste is plain text and browser commands have limited cross-browser consistency.
- Import text files only; no original attachment storage. Small file and document limits reduce complexity; the application checks file size after multipart parsing, so production would also limit incoming request bodies at the proxy.
- Demo accounts intentionally use known credentials. Real use needs account registration, rate limiting, stronger operational security, tenant boundaries, logging and backups. Do not treat this as production-ready.

With another 2–4 hours, prioritize Chromium and mobile usability testing, real PostgreSQL deployment verification, a maintained editor library, draft recovery or debounced autosave, and improved conflict handling. Real-time co-editing would require a larger design effort and is intentionally out of scope.
