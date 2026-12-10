"""Document storage and centralized permission checks."""
import uuid
from fastapi import HTTPException
from .db import now

BASE_SELECT = '''SELECT d.*, u.name AS owner_name, u.email AS owner_email,
    CASE WHEN d.owner_id = ? THEN 'owner' ELSE s.role END AS access
    FROM documents d JOIN users u ON u.id = d.owner_id
    LEFT JOIN shares s ON s.document_id = d.id AND s.user_id = ?'''


def get_document(db, doc_id, user_id, roles=None):
    doc = db.execute(BASE_SELECT + ' WHERE d.id=? AND (d.owner_id=? OR s.user_id=?)',
                     (user_id, user_id, doc_id, user_id, user_id)).fetchone()
    if not doc:
        raise HTTPException(404, 'Document not found or access has not been granted.')
    result = dict(doc)
    if roles and result['access'] not in roles:
        raise HTTPException(403, 'You do not have permission for this action.')
    return result


def list_documents(db, user_id):
    rows = db.execute(BASE_SELECT + ' WHERE d.owner_id=? OR s.user_id=? ORDER BY d.updated_at DESC, d.id',
                      (user_id, user_id, user_id, user_id)).fetchall()
    return [{k: row[k] for k in row.keys() if k != 'content'} for row in rows]


def create_document(db, owner_id, title, content='<p><br></p>'):
    doc_id = str(uuid.uuid4())
    timestamp = now()
    db.execute('INSERT INTO documents (id,owner_id,title,content,revision,created_at,updated_at) VALUES (?,?,?,?,1,?,?)',
               (doc_id, owner_id, title, content, timestamp, timestamp))
    return get_document(db, doc_id, owner_id)
