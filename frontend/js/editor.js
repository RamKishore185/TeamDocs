import {api} from './api.js';
import {$, toast} from './dom.js';
export class Editor {
  constructor() {
    this.doc = null; this.dirty = false; this.saving = false;
    $('editor').addEventListener('input', () => this.changed());
    $('doc-title').addEventListener('input', () => this.changed());
    $('editor').addEventListener('paste', event => {
      if (!this.canEdit()) return;
      event.preventDefault(); document.execCommand('insertText', false, event.clipboardData.getData('text/plain')); this.changed();
    });
    $('editor').addEventListener('drop', event => event.preventDefault());
    $('toolbar').addEventListener('mousedown', event => { if (event.target.closest('button')) event.preventDefault(); });
    $('toolbar').addEventListener('click', event => {
      const button = event.target.closest('[data-command]'); if (!button || !this.canEdit() || this.saving) return;
      $('editor').focus(); document.execCommand('styleWithCSS', false, false);
      document.execCommand(button.dataset.command, false, button.dataset.value || null); this.changed(); this.updateToolbar();
    });
    document.addEventListener('selectionchange', () => this.updateToolbar());
    document.addEventListener('keydown', event => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 's' && this.doc) { event.preventDefault(); this.save().catch(err => toast(err.message)); }
    });
    window.addEventListener('beforeunload', event => { if (this.dirty || this.saving) { event.preventDefault(); event.returnValue = ''; } });
  }
  canEdit() { return this.doc && this.doc.access !== 'viewer'; }
  async open(id) { this.load(await api('/documents/' + id)); }
  load(doc) {
    this.doc = doc; this.dirty = false;
    $('doc-title').value = doc.title;
    // HTML is generated/sanitized on the server; no user-supplied attributes survive.
    $('editor').innerHTML = doc.content;
    $('access-label').textContent = doc.access === 'owner' ? 'Owned by you' : `Shared by ${doc.owner_name} · ${doc.access}`;
    $('save-status').textContent = 'All changes saved';
    $('doc-title').readOnly = !this.canEdit(); $('editor').contentEditable = String(!!this.canEdit());
    $('toolbar').hidden = !this.canEdit(); $('viewer-banner').hidden = this.canEdit();
    $('save-button').hidden = !this.canEdit(); $('share-button').hidden = doc.access !== 'owner'; $('delete-button').hidden = doc.access !== 'owner';
    this.countWords();
  }
  updateToolbar() {
    if (!this.canEdit()) return;
    for (const button of $('toolbar').querySelectorAll('[data-command="bold"],[data-command="italic"],[data-command="underline"]')) {
      button.setAttribute('aria-pressed',String(document.queryCommandState(button.dataset.command)));
    }
  }
  countWords() { const text = $('editor').innerText.trim(); const count = text ? text.split(/\s+/).length : 0; $('word-count').textContent = `${count} ${count === 1 ? 'word' : 'words'}`; }
  changed() { if (!this.canEdit()) return; this.dirty = true; $('save-status').textContent = 'Unsaved changes'; this.countWords(); }
  canLeave() { return !this.saving && (!this.dirty || window.confirm('You have unsaved changes. Leave without saving?')); }
  close() { this.doc = null; this.dirty = false; $('editor').replaceChildren(); }
  async save() {
    if (!this.canEdit() || this.saving) return;
    const title = $('doc-title').value.trim(); if (!title) throw new Error('Document title cannot be blank.');
    this.saving = true; $('save-button').disabled = true; $('save-status').textContent = 'Saving…';
    // Freeze inputs while saving so the response cannot overwrite newer local edits.
    $('doc-title').readOnly = true; $('editor').contentEditable = 'false';
    try {
      const saved = await api('/documents/' + this.doc.id, {method:'PUT',body:{title,content:$('editor').innerHTML,revision:this.doc.revision}});
      this.load(saved); toast('Document saved.');
    } catch (error) { $('save-status').textContent = 'Save failed · changes kept'; throw error; }
    finally { this.saving = false; $('save-button').disabled = false; $('doc-title').readOnly = !this.canEdit(); $('editor').contentEditable = String(!!this.canEdit()); }
  }
}
