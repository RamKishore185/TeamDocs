# Deployment guide

## Recommended path: one web service + PostgreSQL

The repository includes `render.yaml` and a Dockerfile. This is a suggested deployment path, not an already-deployed application. Confirm current hosting plan limits and availability in your provider dashboard; no paid service is intended or required by the code. A public URL cannot be created from this environment.

### 1. Push the source code to GitHub

Create a new empty GitHub repository named `TeamDocs` (do not initialize it with a README). In a terminal inside the extracted project:

```bash
git init
git add .
git commit -m "Build TeamDocs collaborative document workspace"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/TeamDocs.git
git push -u origin main
```

Replace `YOUR_USERNAME`. Never commit credentials, SQLite demo databases, or your virtual environment.

### 2. Create a hosted PostgreSQL database

Use a hosted PostgreSQL service with a suitable no-cost tier if available (for example, Neon). Create a new database specifically for this demo. Copy its PostgreSQL connection URI from the provider dashboard. Keep it secret; set it only in the hosting environment. Use the provider's recommended SSL settings (usually `sslmode=require`).

### 3. Deploy the web service

In Render, create a web service connected to the GitHub repository. Use these settings (or import the included Blueprint):

| Setting | Value |
| --- | --- |
| Runtime | Python |
| Root directory | Repository root |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn backend.main:app --host 0.0.0.0 --port $PORT` |
| Python version | 3.12.11 (or supported 3.12 release) |
| Health check | `/api/health` |
| `DATABASE_URL` | Private PostgreSQL URI |
| `SECURE_COOKIE` | `true` |

Choose a no-cost web service if the provider offers one. Wait for the host's deployment to finish, then use the HTTPS URL assigned by the host. If the instance sleeps, the first request may take longer. Keep only one app instance for this demonstration.

### 4. Validate before submitting

Open the live HTTPS URL in an incognito browser. Sign in, create and save a document, share it with Bob, sign in as Bob and edit, then log in as Alice to verify changes. Restart/redeploy the web service and verify data remains in PostgreSQL. Verify that a viewer cannot edit or delete. Check `/api/health` returns `{"status":"ok"}`. If any step fails, inspect hosting logs and document the actual outcome; do not mark it complete until verified.

Update `SUBMISSION.md` with the live URL. Record the walkthrough and paste the public/unlisted URL in `VIDEO_LINK.txt`. Share the final Google Drive folder with reviewer-accessible permissions.

## Alternative: Docker on a host with persistent storage

```bash
docker build -t teamdocs .
docker volume create teamdocs-data
docker run --rm -p 8000:8000 -v teamdocs-data:/app/data teamdocs
```

For public hosting, configure HTTPS, `SECURE_COOKIE=true`, persistent writable storage or a PostgreSQL `DATABASE_URL`. The Docker image runs as a non-root user; make sure a bind-mounted directory is writable by that user. The Docker build itself was not executed here. Without durable storage, SQLite data may disappear during redeployment. Do not use that configuration for the reviewer demo.
