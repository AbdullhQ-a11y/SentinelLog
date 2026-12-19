import tempfile
import unittest
from pathlib import Path
from storage import history
from core import report


class Store(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'test.db'
            case = report(b'01:02:03 Login Failed tester ::1')
            case['name'] = "Test's log"
            history(case, path=path)
            self.assertEqual(history(path=path)[0][2:], ("Test's log", 1))
            self.assertEqual(history(number=1, path=path)['events'], case['events'])
            with self.assertRaises(ValueError):
                history(number=99, path=path)

