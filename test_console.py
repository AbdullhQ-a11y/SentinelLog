import unittest
from core import report
from server import ROOT


class Console(unittest.TestCase):
    def test_original_and_practice(self):
        for filename, count in [('login', 3), ('practice', 2)]:
            r = report((ROOT / 'samples' / (filename + '.log')).read_bytes())
            self.assertEqual((len(r['events']), r['failed']), (4, count))

