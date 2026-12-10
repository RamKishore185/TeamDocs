"""FastAPI entry point. The UI and API share one origin."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from .auth_routes import router as auth_router
from .document_routes import router as document_router
from .config import FRONTEND
from .db import initialize


@asynccontextmanager
async def lifespan(app):
    initialize()
    yield


app = FastAPI(title='TeamDocs API', version='1.0.0', lifespan=lifespan)
app.include_router(auth_router)
app.include_router(document_router)
app.mount('/assets', StaticFiles(directory=FRONTEND), name='assets')


@app.middleware('http')
async def security_headers(request: Request, call_next):
    # Reject cross-origin browser mutation requests; same-origin UI uses cookies.
    origin = request.headers.get('origin')
    if request.method not in ('GET', 'HEAD', 'OPTIONS') and (request.headers.get('sec-fetch-site') == 'cross-site' or (origin and origin.split('://', 1)[-1] != request.headers.get('host'))):
        return JSONResponse({'detail': 'Cross-origin request blocked.'}, status_code=403)
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'same-origin'
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    if request.url.path == '/':
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
    return response


@app.get('/', include_in_schema=False)
def home():
    return FileResponse(FRONTEND / 'index.html')


@app.get('/api/health')
def health():
    return {'status': 'ok'}
