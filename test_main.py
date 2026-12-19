import unittest
from main import SAMPLE, analyze


class LoginTests(unittest.TestCase):
    def test_sample(self):
        with SAMPLE.open(encoding="utf-8") as stream:
            self.assertEqual(analyze(stream), (1, {"192.168.1.50": 3}, 0))

    def test_blank(self):
        self.assertEqual(analyze(["", "  "]), (0, {}, 0))

    def test_skip_invalid(self):
        rows = ["bad", "24:01:01 Login Failed A 192.0.2.1",
                "10:20:30 Login Failed B 999.0.2.1",
                "10:20:30 Login Other B 192.0.2.1",
                "10:20:30 Login Success B 192.0.2.1"]
        self.assertEqual(analyze(rows), (1, {}, 4))

    def test_separate_sources(self):
        rows = ["09:01:00 Login Failed A 2001:db8::1",
                "09:02:00 Login Failed B 192.0.2.7",
                "09:03:00 Login Failed C 2001:0db8::1",
                "09:04:00 Login Success C 192.0.2.7"]
        self.assertEqual(analyze(rows), (1, {"2001:db8::1": 2, "192.0.2.7": 1}, 0))

