# AI workflow note — draft for candidate review

This note describes the AI-assisted build actually performed in this conversation. Before submission, the candidate should add their own decisions, tests and changes; do not claim checks that have not been performed.

## AI tool used

ChatGPT was used to turn the assignment into a scoped product, generate modular source files and documentation, design test cases, and run automated integration checks in its execution environment.

## Where AI materially accelerated the work

- Translating the ambiguous product prompt into a create/edit/import/share workflow with explicit access roles.
- Scaffolding the API, relational schema, editor UI and database-backed authorization logic.
- Generating tests for persistence, denied access, revocation, invalid uploads and stale writes.
- Producing setup, architecture, deployment and reviewer documentation.

## Changed or rejected approaches

The initial Django/React plan was changed after the execution environment could not download those dependencies. FastAPI and native browser JavaScript were chosen instead, enabling actual local API testing and eliminating a separate frontend build. Real-time collaboration was deliberately excluded in favor of persisted sharing and revision-based conflict detection. Raw rich HTML was not accepted without sanitization; uploaded Markdown is imported as text rather than rendered unsafely. The final project adds viewer/editor distinctions rather than a single undifferentiated access flag.

## Verification and remaining work

Five API integration tests ran successfully against a temporary SQLite database. The optional Chromium test could not navigate to the local application because of the execution environment's browser policy. PostgreSQL, a public deployment, and the final UX walkthrough have not been verified. See `TEST_REPORT.md` for the exact status.

## Candidate's review (complete before submission)

- Decisions I independently reviewed or changed: [complete after reading the code]
- Browser and UX checks I personally performed: [complete with actual outcomes]
- Deployment and sharing checks I personally performed: [complete with actual outcomes]
- Problems I found and how I addressed them: [complete with actual details]

AI was a development accelerator, not evidence that an implementation is correct. The candidate should be prepared to explain the authorization rules, data model, tradeoffs and test results independently.
