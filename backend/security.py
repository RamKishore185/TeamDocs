"""Password hashing, opaque cookie sessions, and request authentication."""
import hashlib
import hmac
import secrets
import time
from fastapi import Cookie, HTTPException
from . import config
from .db import connection


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 240_000).hex()
    return f'{salt}:{digest}'


def check_password(password, stored):
    salt, digest = stored.split(':')
    actual = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 240_000).hex()
    return hmac.compare_digest(actual, digest)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def start_session(user_id):
    token = secrets.token_urlsafe(32)
    with connection() as db:
        db.execute('DELETE FROM sessions WHERE expires_at <= ?', (int(time.time()),))
        db.execute('INSERT INTO sessions VALUES (?,?,?)', (token_hash(token), user_id, int(time.time()) + config.SESSION_SECONDS))
    return token


def current_user(session: str | None = Cookie(default=None, alias='teamdocs_session')):
    if session:
        with connection() as db:
            user = db.execute('SELECT u.id,u.email,u.name FROM users u JOIN sessions s ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>?', (token_hash(session), int(time.time()))).fetchone()
            if user:
                return dict(user)
    raise HTTPException(401, 'Please sign in to continue.')
