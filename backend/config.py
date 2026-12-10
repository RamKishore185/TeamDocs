"""Runtime configuration. No credentials are required for local demo use."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / 'frontend'
DB_PATH = Path(os.getenv('DB_PATH', str(ROOT / 'data' / 'teamdocs.sqlite3')))
DATABASE_URL = os.getenv('DATABASE_URL', '')
SECURE_COOKIE = os.getenv('SECURE_COOKIE', 'false').lower() == 'true'
SESSION_SECONDS = 60 * 60 * 24 * 7
MAX_UPLOAD = 256 * 1024
MAX_CONTENT = 500_000
DEMO_PASSWORD = 'TeamDocs123!'
DEMO_USERS = [('alice@example.com', 'Alice Morgan'), ('bob@example.com', 'Bob Patel'), ('carol@example.com', 'Carol Chen')]
