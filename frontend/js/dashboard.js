import {api} from './api.js';
import {$, element} from './dom.js';
export class Dashboard {
  constructor(openDocument) {
    this.openDocument = openDocument; this.filter = 'all'; this.docs = [];
    $('search').addEventListener('input', () => this.render());
  }
  async refresh(filter = this.filter) {
    this.filter = filter; this.docs = await api('/documents'); this.render();
  }
  render() {
    const labels = {all:'All documents', owned:'My documents', shared:'Shared with me'};
    $('dashboard-title').textContent = labels[this.filter];
    $('section-title').textContent = this.filter === 'all' ? 'Recent documents' : labels[this.filter];
    document.querySelectorAll('.nav').forEach(btn => btn.classList.toggle('active', btn.dataset.filter === this.filter));
    $('total-count').textContent = this.docs.length;
    $('owned-count').textContent = this.docs.filter(d => d.access === 'owner').length;
    $('shared-count').textContent = this.docs.filter(d => d.access !== 'owner').length;
    const query = $('search').value.trim().toLowerCase();
    const docs = this.docs.filter(d => (this.filter === 'all' || (this.filter === 'owned' ? d.access === 'owner' : d.access !== 'owner')) && d.title.toLowerCase().includes(query));
    const list = $('document-list'); list.replaceChildren();
    if (!docs.length) {
      const empty = element('div','empty'); empty.append(element('span','doc-icon','▤'),element('h3','',query ? 'No matching documents' : 'No documents here yet'),element('p','',query ? 'Try a different search.' : 'Create or import a document, or ask a teammate to share one.')); list.append(empty); return;
    }
    for (const doc of docs) {
      const card = element('button','doc-card'); card.type='button';
      const bottom = element('div','doc-bottom'); bottom.append(element('span','role-pill',doc.access === 'owner' ? 'Owned' : `Shared · ${doc.access}`),element('small','',new Date(doc.updated_at).toLocaleDateString()));
      card.append(element('span','doc-icon','▤'),element('strong','',doc.title),element('small','',doc.access === 'owner' ? 'You own this document' : `From ${doc.owner_name}`),bottom);
      card.addEventListener('click', () => this.openDocument(doc.id)); list.append(card);
    }
  }
}
