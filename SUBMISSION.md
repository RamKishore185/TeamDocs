# Ajaia LLC — TeamDocs submission

Candidate: Satharla Prudhvi

## Review links — complete before submitting

- Google Drive folder: PENDING — upload the final materials and share with reviewers.
- Live product URL: PENDING — deploy and verify using DEPLOYMENT.md.
- Walkthrough video: PENDING — record and add the actual URL to VIDEO_LINK.txt and the assignment form.

## Included files

- `backend/` — FastAPI source code; authentication, permissions, storage, document and sharing routes.
- `frontend/` — browser UI, CSS, separate JavaScript modules.
- `README.md` — local setup, credentials and review steps.
- `ARCHITECTURE.md` — data model, API and tradeoffs.
- `AI_WORKFLOW.md` — accurate initial AI workflow note with candidate review fields to complete.
- `DEPLOYMENT.md`, `render.yaml`, `Dockerfile` — hosting configuration and instructions.
- `TEST_REPORT.md`, `tests/` — five passing API integration tests and optional UI smoke test; limits documented.
- `requirements.txt`, `requirements-dev.txt`, `.env.example`, `.gitignore`, `.dockerignore` — environment and configuration.
- `sample-notes.txt` — sample import file.
- `WALKTHROUGH_SCRIPT.md`, `VIDEO_LINK.txt` — recording outline and pending link placeholder.
- `data/.gitkeep` — runtime database directory (database itself generated on startup).

## Credentials

All use `TeamDocs123!`: `alice@example.com`, `bob@example.com`, `carol@example.com`. Alice can create a document and grant Bob editor and Carol viewer access. These are intentionally public demo accounts.

## Implementation status

Implemented: create, rename, edit, explicit save, reopen, HTML formatting, file import, role-based sharing, revoke, owner-only deletion, local persistence, validation and stale-write protection. Five SQLite-backed API tests passed. Browser UI verification, PostgreSQL deployment and video recording are pending; do not represent them as completed. No screenshots were captured because the browser was blocked.

With another 2–4 hours: verify deployment and UX, improve editor reliability and draft recovery, strengthen conflict handling, add operational safeguards. Simultaneous real-time editing is intentionally not implemented.

## Final checklist

- [ ] Run dependency installation and API tests locally.
- [ ] Complete manual browser checklist and record actual results in TEST_REPORT.md.
- [ ] Deploy using persistent PostgreSQL storage and verify the reviewer URL.
- [ ] Review the source and complete the personal AI workflow note truthfully.
- [ ] Record a 3–5 minute walkthrough; replace pending video link.
- [ ] Update live URL and Google Drive folder URL above.
- [ ] Upload final source and documentation to Drive, confirm link permissions and submit both required form fields.
