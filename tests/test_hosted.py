import tempfile
import unittest
from hosted import Sessions,validate_workers,cookie
from engine.discovery import recommend
from engine.execution import audit_current
from datetime import datetime,timezone,timedelta


class HostedTests(unittest.TestCase):
    def test_worker_requires_distinct_ssh_hosts(self):
        valid={'123':'worker-a','456':'worker-b'}
        self.assertEqual(validate_workers(valid,lambda c:'ssh://runner@'+c+'.example'),valid)
        for address in ('unix:///var/run/docker.sock','tcp://remote:2375','ssh://localhost','ssh://user:pass@server'):
            with self.assertRaises(ValueError):
                validate_workers({'123':'worker'},lambda c:address)
        with self.assertRaises(ValueError):
            validate_workers(valid,lambda c:'ssh://runner@same.example')

    def test_pkce_state_is_one_time_and_cookie_bound(self):
        with tempfile.TemporaryDirectory() as directory:
            sessions=Sessions({'123':'worker-a'},directory)
            state,challenge=sessions.begin()
            self.assertTrue(challenge)
            with self.assertRaises(ValueError):sessions.consume(state,'wrong')
            self.assertTrue(sessions.consume(state,state))
            with self.assertRaises(ValueError):sessions.consume(state,state)
            self.assertIn('Secure',cookie('__Host-session','value',600))
            self.assertIn('HttpOnly',cookie('__Host-session','value',600))

    def test_per_user_history_isolated_and_unassigned_user_denied(self):
        with tempfile.TemporaryDirectory() as directory:
            sessions=Sessions({'123':'worker-a','456':'worker-b'},directory)
            aa,_=sessions.create('123','ghu_test_token_a',3600)
            bb,_=sessions.create('456','ghu_test_token_b',3600)
            a,b=sessions.get(aa),sessions.get(bb)
            self.assertNotEqual(a.token,b.token)
            self.assertNotEqual(a.store.db,b.store.db)
            self.assertNotEqual(a.worker_context,b.worker_context)
            record={'id':'a-review','at':'2026-01-01T00:00:00Z','meta':{'title':'Private review','repo':'a/repo','number':1,'head':'b'*40},
                    'options':{'profile':'inventory'},'checks':[]}
            a.store.insert(record)
            self.assertEqual(b.store.history(),[])
            with self.assertRaises(KeyError):b.store.get('a-review')
            with self.assertRaises(ValueError):sessions.create('789','ghu_test_token_c',3600)
            with self.assertRaises(ValueError):sessions.create('123','gho_wrong_token',3600)
            sessions.remove(aa)
            self.assertIsNone(sessions.get(aa))

    def test_discovery(self):
        self.assertEqual(recommend('Python',{'pyproject.toml'})['profile'],'pytest')
        self.assertEqual(recommend('JavaScript',{'package.json'},{'scripts':{'test':'node --test'}})['profile'],'node')
        value=recommend('Go',{'go.mod'})
        self.assertEqual(value['profile'],'custom')
        self.assertEqual(value['args'],['go','test','./...'])

    def test_audit_freshness(self):
        current={'critical':0,'high':0,'at':datetime.now(timezone.utc).isoformat()}
        self.assertTrue(audit_current(current))
        self.assertFalse(audit_current({**current,'high':1}))
        self.assertFalse(audit_current({**current,'at':(datetime.now(timezone.utc)-timedelta(days=8)).isoformat()}))
