import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from macbook_cleanup.scanner import directory_size, human_bytes, scan_categories


class ScannerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name).resolve()

    def tearDown(self):
        self.temp.cleanup()

    def test_human_bytes(self):
        self.assertEqual(human_bytes(0), "0.0 B")
        self.assertEqual(human_bytes(1024), "1.0 KB")
        self.assertEqual(human_bytes(1024**3), "1.0 GB")
        self.assertEqual(human_bytes(-1024), "-1.0 KB")

    def test_directory_size_does_not_follow_symlinked_directory(self):
        target = self.home / "target"
        target.mkdir()
        (target / "large.bin").write_bytes(b"x" * 1000)
        root = self.home / "root"
        root.mkdir()
        (root / "small.bin").write_bytes(b"x" * 10)
        (root / "linked").symlink_to(target, target_is_directory=True)
        size, errors, entries = directory_size(root)
        self.assertEqual(size, 10)
        self.assertEqual(errors, [])
        self.assertEqual(entries, 1)

    @patch("macbook_cleanup.scanner.find_matches", return_value=[])
    def test_scan_category_uses_fixture_home(self, _matches):
        cache = self.home / ".npm/_cacache"
        cache.mkdir(parents=True)
        (cache / "blob").write_bytes(b"a" * 1234)
        findings = scan_categories(category_names={"npm-cache"}, home=self.home)
        existing = [item for item in findings if item.exists and item.target.endswith("_cacache")]
        self.assertEqual(len(existing), 1)
        self.assertEqual(existing[0].estimated_bytes, 1234)

    @patch("macbook_cleanup.scanner.find_matches")
    def test_active_process_note_is_reported(self, matches):
        matches.return_value = [type("M", (), {"pid": 10, "keyword": "npm"})()]
        findings = scan_categories(category_names={"npm-cache"}, home=self.home)
        self.assertTrue(any("Potentially active" in note for note in findings[0].notes))
