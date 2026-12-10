"""Document, import, and sharing API endpoints."""
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from .config import MAX_UPLOAD
from .content import clean_html, import_text
from .db import connection, now
from .documents import create_document, get_document, list_documents
from .schemas import GrantAccess, NewDocument, UpdateDocument
from .security import current_user

router = APIRouter(prefix='/api/documents', tags=['Documents'])


@router.get('')
def index(user=Depends(current_user)):
    with connection() as db:
        return list_documents(db, user['id'])


@router.post('', status_code=201)
def create(payload: NewDocument, user=Depends(current_user)):
    with connection() as db:
        return create_document(db, user['id'], payload.title)


@router.post('/import', status_code=201)
def import_file(file: UploadFile = File(...), user=Depends(current_user)):
    try:
        data = file.file.read(MAX_UPLOAD + 1)
        if len(data) > MAX_UPLOAD:
            raise HTTPException(413, 'File must be 256 KB or smaller.')
        title, content = import_text(file.filename or '', data)
        with connection() as db:
            return create_document(db, user['id'], title, content)
    finally:
        file.file.close()


@router.get('/{doc_id}')
def detail(doc_id: str, user=Depends(current_user)):
    with connection() as db:
        return get_document(db, doc_id, user['id'])


@router.put('/{doc_id}')
def update(doc_id: str, payload: UpdateDocument, user=Depends(current_user)):
    content = clean_html(payload.content)
    with connection() as db:
        get_document(db, doc_id, user['id'], ('owner', 'editor'))
        cursor = db.execute('''UPDATE documents SET title=?,content=?,revision=revision+1,updated_at=?
            WHERE id=? AND revision=? AND (owner_id=? OR EXISTS
            (SELECT 1 FROM shares WHERE document_id=? AND user_id=? AND role='editor'))''',
            (payload.title, content, now(), doc_id, payload.revision, user['id'], doc_id, user['id']))
        if cursor.rowcount != 1:
            get_document(db, doc_id, user['id'], ('owner', 'editor'))
            raise HTTPException(409, 'A newer version exists. Copy your changes before reloading the document.')
        return get_document(db, doc_id, user['id'])


@router.delete('/{doc_id}')
def delete(doc_id: str, user=Depends(current_user)):
    with connection() as db:
        get_document(db, doc_id, user['id'], ('owner',))
        db.execute('DELETE FROM documents WHERE id=? AND owner_id=?', (doc_id, user['id']))
    return {'ok': True}


@router.get('/{doc_id}/shares')
def shares(doc_id: str, user=Depends(current_user)):
    with connection() as db:
        get_document(db, doc_id, user['id'], ('owner',))
        return [dict(row) for row in db.execute('''SELECT u.id,u.name,u.email,s.role FROM shares s
            JOIN users u ON u.id=s.user_id WHERE s.document_id=? ORDER BY u.name''', (doc_id,)).fetchall()]


@router.post('/{doc_id}/shares')
def grant(doc_id: str, payload: GrantAccess, user=Depends(current_user)):
    with connection() as db:
        get_document(db, doc_id, user['id'], ('owner',))
        target = db.execute('SELECT id,name,email FROM users WHERE email=?', (payload.email.strip().lower(),)).fetchone()
        if not target:
            raise HTTPException(404, 'No account with that email. Use one of the demo accounts.')
        if target['id'] == user['id']:
            raise HTTPException(400, 'The owner already has full access.')
        db.execute('''INSERT INTO shares (document_id,user_id,role) VALUES (?,?,?)
            ON CONFLICT(document_id,user_id) DO UPDATE SET role=excluded.role''', (doc_id, target['id'], payload.role))
        return {**dict(target), 'role': payload.role}


@router.delete('/{doc_id}/shares/{user_id}')
def revoke(doc_id: str, user_id: str, user=Depends(current_user)):
    with connection() as db:
        get_document(db, doc_id, user['id'], ('owner',))
        db.execute('DELETE FROM shares WHERE document_id=? AND user_id=?', (doc_id, user_id))
    return {'ok': True}
