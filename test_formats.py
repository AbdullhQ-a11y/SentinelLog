import unittest
from core import report
from server import ROOT


class Formats(unittest.TestCase):
    def test_windows(self):
        r = report((ROOT / 'samples/windows.xml').read_bytes())
        self.assertEqual([e['result'] for e in r['events']], ['Failed', 'Success'])

    def test_linux(self):
        r = report((ROOT / 'samples/linux.txt').read_bytes())
        self.assertEqual((r['failed'], len(r['events'])), (2, 3))

    def test_utc(self):
        r = report(b'2026-01-02T03:00:00+03:00 host sshd[2]: Accepted password for u from ::1 port 22')
        self.assertEqual(r['alerts'][0]['severity'], 'Low')
        self.assertEqual(r['events'][0]['time'], '2026-01-02T00:00:00')

    def test_reject_xml_dtd(self):
        with self.assertRaises(ValueError):
            report(b'<!DOCTYPE Events><Events/>')

