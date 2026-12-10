# 3–5 minute walkthrough outline

Record the working local or deployed app, preferably after deployment verification. Explain what you actually tested and reviewed. Do not claim that live deployment or the browser tests passed until you have verified them.

**0:00–0:30 — Product goal**
Introduce TeamDocs as a lightweight collaborative document workspace. Explain that the scope is document creation, basic formatting, file import and explicit sharing rather than reproducing all of Google Docs.

**0:30–1:40 — Main flow**
Sign in as Alice, create a document, rename it, type a heading, format text, add a bullet list, save it and reopen it. Import `sample-notes.txt` as a new editable document. Explain supported extensions and file limits.

**1:40–2:40 — Sharing and persistence**
Grant Bob Editor access and Carol Viewer access. Sign in as Bob, show Shared with me, change and save the document. Sign in as Carol and show the read-only view. Return to Alice and show the updated document. Explain that permissions are checked server-side.

**2:40–3:30 — Architecture and tests**
Show the separate backend/frontend folders and the relational tables. Explain same-origin API, SQLite locally, PostgreSQL deployment option, sanitized HTML and revision conflict checks. Show the actual test output from your own run.

**3:30–4:15 — Tradeoffs and AI usage**
Discuss why you did not build real-time co-editing or complex import. Explain how ChatGPT accelerated scaffolding and tests, and the specific parts you personally reviewed, changed or verified. Mention remaining limitations accurately.

**4:15–4:30 — Submission**
Show the README and live URL if verified. End with the next improvements: editor library, draft recovery, and deployment/UX hardening.

After recording, upload to Loom, YouTube or Drive with reviewer-accessible permissions. Add the actual link to `VIDEO_LINK.txt` and the assignment's video field.
