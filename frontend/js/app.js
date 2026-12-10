import {api} from './api.js';
import {$, busy, toast} from './dom.js';
import {Dashboard} from './dashboard.js';
import {Editor} from './editor.js';
import {Sharing} from './sharing.js';
const editor = new Editor(); const sharing = new Sharing(editor);
let navigating = false;
const dashboard = new Dashboard(async id => {
  if (navigating) return; navigating = true;
  try { await editor.open(id); showEditor(); } catch(err) { toast(err.message); } finally { navigating = false; }
});
function showEditor() { $('dashboard').hidden=true; $('editor-screen').hidden=false; $('breadcrumb').textContent='Workspace / Editor'; }
async function showDashboard(filter='all') {
  if (!editor.canLeave() || navigating) return;
  navigating=true;
  try { await dashboard.refresh(filter); editor.close(); $('editor-screen').hidden=true; $('dashboard').hidden=false; $('breadcrumb').textContent='Workspace / Documents'; }
  catch(err){ toast(err.message); } finally { navigating=false; }
}
function showLogin() { editor.close(); dashboard.docs=[]; $('workspace').hidden=true; $('login-screen').hidden=false; $('password').value=''; }
async function signedIn(user) {
  $('account-name').textContent=user.name; $('account-email').textContent=user.email; $('avatar').textContent=user.name[0];
  $('search').value=''; await dashboard.refresh('all'); $('editor-screen').hidden=true; $('dashboard').hidden=false; $('breadcrumb').textContent='Workspace / Documents'; $('login-screen').hidden=true; $('workspace').hidden=false;
}
$('login-form').addEventListener('submit',async event => {
  event.preventDefault(); const button=event.submitter || $('login-form').querySelector('button');
  if(button.disabled)return; button.disabled=true; $('login-error').textContent='';
  try { const user=await api('/auth/login',{method:'POST',body:{email:$('email').value,password:$('password').value}}); await signedIn(user); }
  catch(err){ $('login-error').textContent=err.message; } finally { button.disabled=false; }
});
document.querySelectorAll('[data-demo]').forEach(button => button.addEventListener('click', () => {$('email').value=button.dataset.demo; $('password').value='TeamDocs123!'; $('login-error').textContent='';}));
$('logout').addEventListener('click', () => { if(navigating || !editor.canLeave())return; busy($('logout'),async () => {await api('/auth/logout',{method:'POST'}); showLogin();}); });
$('brand-home').addEventListener('click',event => {event.preventDefault(); showDashboard('all');});
document.querySelectorAll('.nav').forEach(button => button.addEventListener('click',() => showDashboard(button.dataset.filter)));
$('back').addEventListener('click',() => showDashboard(dashboard.filter));
$('new-button').addEventListener('click',() => busy($('new-button'),async () => {
  if(navigating)return; navigating=true;
  try {editor.load(await api('/documents',{method:'POST',body:{title:'Untitled document'}})); showEditor(); $('doc-title').focus(); $('doc-title').select();} finally {navigating=false;}
}));
$('import-button').addEventListener('click',() => $('file-input').click());
$('file-input').addEventListener('change',async () => {
  const file=$('file-input').files[0]; $('file-input').value=''; if(!file || navigating)return;
  await busy($('import-button'),async () => {
    if(!/\.(txt|md)$/i.test(file.name))throw new Error('Only .txt and .md files are supported.');
    if(file.size>256*1024)throw new Error('File must be 256 KB or smaller.');
    navigating=true; try {const body=new FormData();body.append('file',file);editor.load(await api('/documents/import',{method:'POST',body}));showEditor();toast('File imported into a new document.');}finally{navigating=false;}
  });
});
$('save-button').addEventListener('click',()=>editor.save().catch(err=>toast(err.message)));
$('share-button').addEventListener('click',()=>busy($('share-button'),()=>sharing.open()));
$('delete-button').addEventListener('click',()=>{
  if(editor.saving || !editor.doc || !window.confirm(`Permanently delete “${editor.doc.title}”? This also removes shared access.`))return;
  busy($('delete-button'),async()=>{await api('/documents/'+editor.doc.id,{method:'DELETE'});editor.close();await showDashboard();toast('Document deleted.');});
});
try { await signedIn(await api('/auth/me')); } catch(err) { showLogin(); if(err.status!==401)toast(err.message); }
