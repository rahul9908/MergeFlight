import json
import re
import tempfile
import threading
import unittest
from urllib.request import Request,build_opener
from urllib.error import HTTPError
from hosted import HostedHandler,HostedServer,Sessions,SESSION_NAME
from engine.github import NoRedirect


class GatewayTests(unittest.TestCase):
    def test_auth_cookie_csrf_and_tenant_boundary(self):
        with tempfile.TemporaryDirectory() as root, HostedServer(('127.0.0.1',0),HostedHandler) as server:
            server.origin='https://mergeflight.invalid'
            server.sessions=Sessions({'1':'worker-one','2':'worker-two'},root)
            a,_=server.sessions.create('1','ghu_mock_a',3600)
            b,_=server.sessions.create('2','ghu_mock_b',3600)
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            url='http://127.0.0.1:'+str(server.server_port)
            opener=build_opener(NoRedirect())
            def request(path,session='',token='',data=None):
                headers={'Host':'mergeflight.invalid','Origin':server.origin,'Content-Type':'application/json','X-Studio':token}
                if session:headers['Cookie']=SESSION_NAME+'='+session
                return opener.open(Request(url+path,headers=headers,data=data),timeout=5)
            try:
                with self.assertRaises(HTTPError) as redirect:
                    request('/')
                self.assertEqual(redirect.exception.code,303)
                with request('/',a) as response:
                    csrf_a=re.search('name="studio" content="([^"]+)"',response.read().decode())[1]
                with request('/',b) as response:
                    csrf_b=re.search('name="studio" content="([^"]+)"',response.read().decode())[1]
                self.assertNotEqual(csrf_a,csrf_b)
                with self.assertRaises(HTTPError) as denied:
                    request('/api/state',b,csrf_a,b'{}')
                self.assertEqual(denied.exception.code,403)
                a_desk=server.sessions.get(a)
                a_desk.store.insert({'id':'private-review','at':'2026-01-01T00:00:00Z',
                     'meta':{'title':'Private','repo':'tenant-a/repo','number':1,'head':'a'*40},
                     'options':{'profile':'inventory'},'checks':[]})
                with request('/api/state',b,csrf_b,b'{}') as response:
                    self.assertEqual(json.load(response)['history'],[])
                with self.assertRaises(HTTPError) as denied:
                    request('/api/run',b,csrf_b,b'{"id":"private-review"}')
                self.assertEqual(denied.exception.code,404)
                with request('/api/logout',b,csrf_b,b'{}') as response:
                    self.assertIn('Max-Age=0',response.headers['Set-Cookie'])
                with self.assertRaises(HTTPError) as denied:
                    request('/api/state',b,csrf_b,b'{}')
                self.assertEqual(denied.exception.code,401)
            finally:
                server.shutdown()
                thread.join(3)
