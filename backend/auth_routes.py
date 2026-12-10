"""Demo authentication endpoints."""
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from . import config
from .db import connection
from .schemas import Login
from .security import check_password, current_user, start_session, token_hash

router = APIRouter(prefix='/api/auth', tags=['Authentication'])


@router.post('/login')
def login(payload: Login, response: Response):
    with connection() as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (payload.email.strip().lower(),)).fetchone()
    if not user or not check_password(payload.password, user['password_hash']):
        raise HTTPException(401, 'Invalid email or password.')
    token = start_session(user['id'])
    response.set_cookie('teamdocs_session', token, max_age=config.SESSION_SECONDS, httponly=True,
                        secure=config.SECURE_COOKIE, samesite='strict', path='/')
    return {key: user[key] for key in ('id', 'email', 'name')}


@router.get('/me')
def me(user=Depends(current_user)):
    return user


@router.post('/logout')
def logout(response: Response, session: str | None = Cookie(default=None, alias='teamdocs_session')):
    if session:
        with connection() as db:
            db.execute('DELETE FROM sessions WHERE token_hash=?', (token_hash(session),))
    response.delete_cookie('teamdocs_session', path='/')
    return {'ok': True}
