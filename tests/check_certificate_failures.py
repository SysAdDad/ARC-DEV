"""Certificate failures preserve existing resources and report actionable recovery."""
import os, sys, unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.update(DEMO='0', EDITOR_PASSWORD='fixture-admin', LIVE_WRITE='1')
import app
class Tests(unittest.TestCase):
    def test_permissions_and_validation_have_distinct_guidance(self):
        for code, expected in [(403, 'Certificates permissions'), (500, 'DNS-challenge')]:
            with self.subTest(code=code), patch.object(app, 'request', side_effect=HTTPError('https://npm.example', code, 'fixture', {}, None)) as call:
                with self.assertRaisesRegex(ValueError, expected):
                    app.issue_npm_certificate('https://npm.example/certificates', {}, ['test.example.com'])
                self.assertEqual(call.call_count, 1)
                self.assertEqual(call.call_args.kwargs['method'], 'POST')
    def test_timeout_does_not_retry_issuance(self):
        with patch.object(app, 'request', side_effect=TimeoutError()) as call:
            with self.assertRaisesRegex(ValueError, 'not confirmed'):
                app.issue_npm_certificate('https://npm.example/certificates', {}, ['test.example.com'])
            self.assertEqual(call.call_count, 1)
if __name__ == '__main__': unittest.main()
