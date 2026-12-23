import tempfile
import unittest
from engine.store import RunStore
from studio import validate


class StoreTests(unittest.TestCase):
    def test_empty_and_durable(self):
        with tempfile.TemporaryDirectory() as directory:
            store=RunStore(directory)
            self.assertEqual(store.history(), [])
            record={'id':'test-id','at':'2026-01-01T00:00:00Z',
                    'meta':{'title':'Review','repo':'owner/repo','number':1,'head':'b'*40},
                    'options':{'profile':'inventory'},'checks':[]}
            store.insert(record)
            reopened=RunStore(directory)
            self.assertEqual(reopened.get('test-id'),record)
            self.assertEqual(reopened.history()[0]['id'],'test-id')
            reopened.clear()
            self.assertEqual(store.history(),[])

    def test_custom_requires_valid_image_and_list(self):
        self.assertEqual(validate('custom',{'image':'local-toolchain:1','command':'["python","-V"]'},{}),
                         {'profile':'custom','image':'local-toolchain:1','args':['python','-V']})
        for data in ({'image':'--privileged','command':'["test"]'},
                     {'image':'local-toolchain:1','command':'test'},
                     {'image':'local-toolchain:1','command':'[]'}):
            with self.assertRaises(ValueError):
                validate('custom',data,{})

    def test_unknown_profile_and_external_browser_path(self):
        with self.assertRaises(ValueError):
            validate('missing',{}, {})
        with self.assertRaises(ValueError):
            validate('browser',{'path':'//example.com','text':'some text'}, {})
