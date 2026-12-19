import unittest
from core import report

FOUR = b'10:00:00 Login Failed A 192.0.2.3\n' * 4


class Rules(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual(len(report(FOUR+b'10:05:00 Login Failed B 192.0.2.3')['alerts']), 1)
        self.assertFalse(report(FOUR+b'10:05:01 Login Failed B 192.0.2.3')['alerts'])

    def test_mixed_ips(self):
        self.assertFalse(report(FOUR+b'10:00:50 Login Failed A 192.0.2.4')['alerts'])

    def test_out_of_order_and_dedup(self):
        r = report(b'10:00:30 Login Success A 192.0.2.3\n'+FOUR*2)
        self.assertEqual(len(r['alerts']), 2)
        self.assertEqual(r['alerts'][1]['line'], 1)

    def test_unrelated_success(self):
        self.assertEqual(len(report(FOUR*2+b'10:01:00 Login Success C 192.0.2.3')['alerts']), 1)

