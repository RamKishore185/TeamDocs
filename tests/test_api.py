"""Integration tests exercise real API endpoints with an isolated SQLite database."""
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend import config
from backend.main import app


class TeamDocsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_path, self.old_url, self.old_secure, self.old_password = config.DB_PATH, config.DATABASE_URL, config.SECURE_COOKIE, config.DEMO_PASSWORD
        config.DB_PATH = Path(self.temp.name) / 'test.db'
        config.DATABASE_URL = ''
        config.SECURE_COOKIE = False
        config.DEMO_PASSWORD = 'TeamDocs123!'
        self.client = TestClient(app)
        self.client.__enter__()
        self.addCleanup(self.cleanup)

    def cleanup(self):
        self.client.__exit__(None, None, None)
        config.DB_PATH, config.DATABASE_URL, config.SECURE_COOKIE, config.DEMO_PASSWORD = self.old_path, self.old_url, self.old_secure, self.old_password
        self.temp.cleanup()

    def login(self, name, client=None):
        client = client or self.client
        response = client.post('/api/auth/login', json={'email':f'{name}@example.com','password':'TeamDocs123!'})
        self.assertEqual(response.status_code, 200, response.text)
        return response

    def create(self):
        result = self.client.post('/api/documents', json={'title':'Team plan'})
        self.assertEqual(result.status_code, 201, result.text)
        return result.json()

    def test_create_rename_format_and_reopen(self):
        self.login('alice')
        doc = self.create()
        path = '/api/documents/' + doc['id']
        content = '<h1>Project</h1><p><b>Bold</b> <i>Italic</i> <u>Underline</u></p><ul><li>Task</li></ul><ol><li>Step</li></ol>'
        result = self.client.put(path, json={'title':'Renamed plan','content':content,'revision':1})
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()['revision'], 2)
        with TestClient(app) as restarted:
            self.login('alice', restarted)
            saved = restarted.get(path).json()
            self.assertEqual(saved['title'], 'Renamed plan')
            self.assertEqual(saved['content'], content)
            self.assertEqual(saved['access'], 'owner')

    def test_sharing_permissions_and_revocation(self):
        self.login('alice')
        doc = self.create()
        path = '/api/documents/' + doc['id']
        bob = TestClient(app)
        carol = TestClient(app)
        self.login('bob', bob)
        self.login('carol', carol)
        self.assertEqual(bob.get(path).status_code, 404)
        self.assertEqual(self.client.post(path+'/shares',json={'email':'bob@example.com','role':'editor'}).status_code,200)
        self.assertEqual(self.client.post(path+'/shares',json={'email':'carol@example.com','role':'viewer'}).status_code,200)
        self.assertEqual(bob.get('/api/documents').json()[0]['access'],'editor')
        self.assertEqual(carol.get(path).json()['access'],'viewer')
        payload = {'title':'Edited by Bob','content':'<p>Hello</p>','revision':1}
        self.assertEqual(carol.put(path,json=payload).status_code,403)
        self.assertEqual(bob.put(path,json=payload).status_code,200)
        self.assertEqual(self.client.get(path).json()['title'],'Edited by Bob')
        self.assertEqual(bob.post(path+'/shares',json={'email':'carol@example.com','role':'editor'}).status_code,403)
        self.assertEqual(bob.delete(path).status_code,403)
        self.assertEqual(self.client.delete(path+'/shares/demo-2').status_code,200)
        self.assertEqual(bob.get(path).status_code,404)
        self.assertEqual(bob.get('/api/documents').json(),[])
        self.assertEqual(self.client.delete(path).status_code,200)
        self.assertEqual(carol.get(path).status_code,404)
        bob.close(); carol.close()

    def test_file_import_and_limits(self):
        self.login('alice')
        url='/api/documents/import'
        result=self.client.post(url,files={'file':('notes.txt',b'Hello <script>\nSecond line','text/plain')})
        self.assertEqual(result.status_code,201,result.text)
        self.assertEqual(result.json()['title'],'notes')
        self.assertEqual(result.json()['content'],'<p>Hello &lt;script&gt;</p><p>Second line</p>')
        self.assertEqual(self.client.post(url,files={'file':('x.md',b'# Heading','text/plain')}).status_code,201)
        self.assertEqual(self.client.post(url,files={'file':('x.pdf',b'pdf','application/pdf')}).status_code,415)
        self.assertEqual(self.client.post(url,files={'file':('x.txt',b'\xff','text/plain')}).status_code,400)
        self.assertEqual(self.client.post(url,files={'file':('x.txt',b'a'*(config.MAX_UPLOAD+1),'text/plain')}).status_code,413)

    def test_validation_sanitizing_and_stale_revision(self):
        self.assertEqual(self.client.get('/api/documents').status_code,401)
        self.login('alice')
        self.assertEqual(self.client.post('/api/documents',json={'title':'   '}).status_code,422)
        doc=self.create(); path='/api/documents/'+doc['id']
        payload={'title':'Safe','content':'<p onclick="evil()">Hello<img src=x onerror=evil()><b>OK</b></p>','revision':1}
        result=self.client.put(path,json=payload)
        self.assertEqual(result.status_code,200,result.text)
        self.assertEqual(result.json()['content'],'<p>Hello<b>OK</b></p>')
        self.assertEqual(self.client.put(path,json=payload).status_code,409)
        self.assertEqual(self.client.post(path+'/shares',json={'email':'unknown@example.com','role':'editor'}).status_code,404)
        self.assertEqual(self.client.post(path+'/shares',json={'email':'alice@example.com','role':'editor'}).status_code,400)
        self.assertEqual(self.client.post('/api/auth/logout').status_code,200)
        self.assertEqual(self.client.get(path).status_code,401)

    def test_cross_origin_write_blocked(self):
        self.login('alice')
        response=self.client.post('/api/documents',json={'title':'Cross-site'},headers={'Origin':'https://untrusted.example'})
        self.assertEqual(response.status_code,403)


if __name__=='__main__':
    unittest.main()
