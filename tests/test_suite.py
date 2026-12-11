import tempfile
import unittest
from pathlib import Path

from pro_suite.scanner import scan_directory
from pro_suite.integrity import create_baseline, verify_baseline


class SuiteTests(unittest.TestCase):
    def test_scan_counts_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "hello.txt").write_text("hello", encoding="utf-8")
            result = scan_directory(root)
            self.assertEqual(result["summary"]["files_scanned"], 1)

    def test_baseline_detects_modification_and_addition(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "target"
            root.mkdir()
            (root / "a.txt").write_text("first", encoding="utf-8")
            baseline = Path(temp) / "baseline.json"
            create_baseline(root, baseline)
            (root / "a.txt").write_text("changed", encoding="utf-8")
            (root / "b.txt").write_text("new", encoding="utf-8")
            result = verify_baseline(root, baseline)
            self.assertEqual(result["modified"], ["a.txt"])
            self.assertEqual(result["added"], ["b.txt"])


if __name__ == "__main__":
    unittest.main()
