import json
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch

from server import Handler, ThreadingHTTPServer
from storage import history
from watch import Watch


class Routes(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.shutdown)
        self.host = '%s:%d' % self.server.server_address

    def request(self, path, body=None, **headers):
        conn = HTTPConnection(*self.server.server_address, timeout=5)
        try:
            options = {'Origin': 'http://' + self.host, 'Content-Type': 'application/octet-stream'}
            conn.request('GET' if body is None else 'POST', path, body, options | headers)
            r = conn.getresponse()
            return r.status, r.read()
        finally:
            conn.close()

    def test_reject_untrusted_requests(self):
        self.assertEqual(self.request('/import', b'x', Origin='https://example.org')[0], 403)
        self.assertEqual(self.request('/', Host='example.org')[0], 403)
        self.assertEqual(self.request('/../server.py')[0], 404)
        self.assertEqual(self.request('/import', bytes([255]))[0], 422)
        self.assertEqual(self.request('/import', b'')[0], 413)

    def test_sample_routes(self):
        for route in ('/', '/ui.js', '/ui.css', '/login', '/practice', '/linux', '/windows', '/incident'):
            self.assertEqual(self.request(route)[0], 200)
        self.assertEqual(self.request('/live/')[0], 404)

    def test_live_and_save(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'test.txt'
            p.write_bytes(b'11:00:00 Login Failed demo ::1')
            self.server.watch = Watch(p)
            case = json.loads(self.request('/live/')[1])
            self.assertEqual(case['failed'], 1)
            self.assertTrue(json.loads(self.request('/live/'+case['digest'])[1])['unchanged'])
            with patch('server.history', side_effect=lambda *a, **k: history(*a, path=p.with_suffix('.db'), **k)):
                self.assertEqual(self.request('/save', json.dumps(case))[0], 200)
                self.assertEqual(json.loads(self.request('/case/1')[1]), case)
                self.assertEqual(len(json.loads(self.request('/history')[1])), 1)

