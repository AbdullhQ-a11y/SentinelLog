import unittest
from core import report
from server import ROOT


class AlertTests(unittest.TestCase):
    def test_severity(self):
        r = report((ROOT / 'samples/incident.txt').read_bytes())
        self.assertEqual([a['severity'] for a in r['alerts']], ['Medium', 'High'])

    def test_mapping(self):
        r = report((ROOT / 'samples/incident.txt').read_bytes())
        self.assertEqual(r['alerts'][0]['technique'], 'T1110')
        self.assertEqual(report(b'04:00:00 Login Success u ::1')['alerts'][0]['technique'], 'Unmapped')

    def test_hours(self):
        case = report(b'05:59:59 Login Success u ::1\n06:00:00 Login Success u ::1')
        self.assertEqual([a['severity'] for a in case['alerts']], ['Low'])

