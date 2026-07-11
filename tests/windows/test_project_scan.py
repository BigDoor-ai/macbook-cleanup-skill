import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from windows_cleanup.project_scan import scan_project_artifacts


class ProjectScanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name).resolve()
        self.projects = self.home / "Projects"
        self.projects.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    @patch("windows_cleanup.project_scan.resolved_home")
    def test_old_node_modules_is_plan_eligible(self, mock_home):
        mock_home.return_value = self.home
        candidate = self.projects / "app/node_modules"
        candidate.mkdir(parents=True)
        (candidate / "package.bin").write_bytes(b"x" * 100)
        old = time.time() - 100 * 86400
        os.utime(candidate, (old, old))
        findings = scan_project_artifacts([self.projects], min_size_bytes=1, inactive_days=30)
        self.assertEqual(len(findings), 1)
        self.assertFalse(findings[0].report_only)

    @patch("windows_cleanup.project_scan.resolved_home")
    def test_recent_node_modules_is_review_only(self, mock_home):
        mock_home.return_value = self.home
        candidate = self.projects / "app/node_modules"
        candidate.mkdir(parents=True)
        (candidate / "package.bin").write_bytes(b"x" * 100)
        findings = scan_project_artifacts([self.projects], min_size_bytes=1, inactive_days=30)
        self.assertTrue(findings[0].report_only)

    @patch("windows_cleanup.project_scan.resolved_home")
    def test_build_folder_is_always_review_only(self, mock_home):
        mock_home.return_value = self.home
        candidate = self.projects / "app/build"
        candidate.mkdir(parents=True)
        (candidate / "output.bin").write_bytes(b"x" * 100)
        old = time.time() - 100 * 86400
        os.utime(candidate, (old, old))
        findings = scan_project_artifacts([self.projects], min_size_bytes=1, inactive_days=30)
        self.assertTrue(findings[0].report_only)

    @patch("windows_cleanup.project_scan.resolved_home")
    def test_repo_root_is_never_returned(self, mock_home):
        mock_home.return_value = self.home
        (self.projects / "app/.git").mkdir(parents=True)
        findings = scan_project_artifacts([self.projects], min_size_bytes=0)
        self.assertFalse(any(item.target == str(self.projects / "app") for item in findings))
