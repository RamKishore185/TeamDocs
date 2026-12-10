import {api} from './api.js';
import {$, busy, element, toast} from './dom.js';
export class Sharing {
  constructor(editor) {
    this.editor = editor;
    $('close-share').addEventListener('click', () => $('share-dialog').close());
    $('share-form').addEventListener('submit', event => {
      event.preventDefault(); busy(event.submitter || $('share-form').querySelector('button'), async () => {
        await api(this.path(),{method:'POST',body:{email:$('share-email').value,role:$('share-role').value}});
        $('share-email').value = ''; await this.render(); toast('Access granted.');
      });
    });
  }
  path() { return '/documents/' + this.editor.doc.id + '/shares'; }
  async open() { await this.render(); $('share-dialog').showModal(); }
  async render() {
    const shares = await api(this.path()); const list = $('share-list'); list.replaceChildren();
    const rowFor = (name,email,role) => {const row=element('div','share-row'); const person=element('div','share-person'); person.append(element('strong','',name),element('small','',email)); row.append(person,element('span','role-pill',role)); return row;};
    list.append(rowFor(this.editor.doc.owner_name,this.editor.doc.owner_email,'Owner'));
    for (const share of shares) {
      const row = rowFor(share.name,share.email,share.role); const remove = element('button','secondary danger','Remove');
      remove.addEventListener('click', () => busy(remove,async () => {await api(this.path() + '/' + share.id,{method:'DELETE'}); await this.render(); toast('Access removed.');})); row.append(remove); list.append(row);
    }
  }
}
