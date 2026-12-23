import unittest
from engine.safety import safe_output
from studio import validate


class SecurityTests(unittest.TestCase):
    def test_mask_known_secret_patterns_and_controls(self):
        marker='ghp_'+'a'*30
        result=safe_output('\x1b[31m'+marker+'\npassword=testing-only\u202e')
        self.assertNotIn(marker,result)
        self.assertNotIn('testing-only',result)
        self.assertNotIn('\x1b',result)
        self.assertNotIn('\u202e',result)
        self.assertIn('[REDACTED]',result)

    def test_custom_browser_needs_local_image_and_route(self):
        valid={'image':'local-image:1','command':'["python","-m","http.server","3000"]','path':'/','text':'Expected'}
        self.assertEqual(validate('custom-browser',valid,{})['path'],'/')
        for path in ('//outside.test','https://outside.test','/\\outside'):
            with self.assertRaises(ValueError):
                validate('custom-browser',{**valid,'path':path},{})
