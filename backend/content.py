"""Keep rich text safe and turn uploaded text files into editable HTML."""
import html
import re
from pathlib import Path
import bleach
from fastapi import HTTPException
from .config import MAX_CONTENT

ALLOWED_TAGS = ['p', 'br', 'div', 'strong', 'b', 'em', 'i', 'u', 'h1', 'h2', 'h3', 'ul', 'ol', 'li', 'blockquote', 'pre', 'code']


def clean_html(value):
    # Strip all attributes, including event handlers, styles and external URLs.
    result = bleach.clean(value, tags=ALLOWED_TAGS, attributes={}, strip=True, strip_comments=True)
    if len(result) > MAX_CONTENT:
        raise HTTPException(413, 'Document is too large.')
    return result


def import_text(filename, data):
    name = Path(filename.replace('\\', '/')).name
    extension = Path(name).suffix.lower()
    if extension not in ('.txt', '.md'):
        raise HTTPException(415, 'Only .txt and .md files are supported.')
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise HTTPException(400, 'Please upload a UTF-8 text file.')
    if '\x00' in text:
        raise HTTPException(400, 'Binary files are not supported.')
    # Markdown is imported as literal editable text, not rendered HTML.
    lines = text.splitlines()
    body = ''.join(f'<p>{html.escape(line) or "<br>"}</p>' for line in lines) or '<p><br></p>'
    return Path(name).stem.strip()[:120] or 'Imported document', clean_html(body)
