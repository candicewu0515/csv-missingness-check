import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

APP = Path(__file__).with_name("csv_audit.py")


class AuditTests(unittest.TestCase):
    def run_audit(self, data, *args):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            path.write_bytes(data)
            result = subprocess.run([sys.executable, str(APP), str(path), *args],
                                    capture_output=True, text=True)
            self.assertEqual(path.read_bytes(), data)
            return result

    def test_demo(self):
        r = self.run_audit(APP.with_name("sample.csv").read_bytes(), "--missing", "NA")
        self.assertEqual(r.returncode, 0, r.stderr)
        for expected in ("Data rows: 4", "items: 1 (25.0%)", "note: 2 (50.0%)",
                         "data row 3: expected 3 fields, got 2"):
            self.assertIn(expected, r.stdout)

    def test_plain_blanks_only_by_default(self):
        r = self.run_audit(b"number,label\n0,NA\n ,null\n")
        self.assertIn("number: 1 (50.0%)", r.stdout)
        self.assertIn("label: 0 (0.0%)", r.stdout)

    def test_quotes_newlines_bom_and_alternate_delimiter(self):
        r = self.run_audit(b'\xef\xbb\xbfid;note\r\nA;"line 1\nline 2"\r\nB;\r\n',
                           "--delimiter", ";")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Data rows: 2", r.stdout)
        self.assertIn("note: 1 (50.0%)", r.stdout)

    def test_header_only(self):
        r = self.run_audit(b"a,b\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Data rows: 0", r.stdout)
        self.assertIn("b: 0 (0.0%)", r.stdout)

    def test_invalid_input(self):
        for data in (b"", b"a, a\n", b"a,\n", b'a,b\n1,"unclosed', b"a\n\xff"):
            with self.subTest(data=data):
                r = self.run_audit(data)
                self.assertEqual(r.returncode, 2)
                self.assertIn("error:", r.stderr)


if __name__ == "__main__":
    unittest.main()
