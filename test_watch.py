import tempfile
import unittest
from pathlib import Path
from watch import Watch


class Live(unittest.TestCase):
    def test_append_and_rotation(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'live.log'
            p.write_bytes(b'11:00:00 Login Failed u ::1\n')
            watch = Watch(p)
            first = watch.read()
            self.assertEqual(watch.read(first['digest']), {'unchanged': True})
            with p.open('ab') as stream:
                stream.write(b'11:01:00 Login Failed u ::1\n'*4)
            self.assertEqual(len(watch.read()['alerts']), 1)
            p.rename(p.with_suffix('.old'))
            p.write_bytes(b'11:02:00 Login Success u ::1\n')
            self.assertEqual(watch.read()['failed'], 0)

