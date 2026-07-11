import os
import tempfile
import json
from datetime import datetime, timedelta, timezone
import unittest
from pathlib import Path
from unittest.mock import patch

from windows_cleanup.executor import (
    apply_plan,
    purge_transaction,
    restore_transaction,
)
from windows_cleanup.models import Finding
from windows_cleanup.planner import build_plan
from windows_cleanup.safety import purge_token


class ExecutorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name).resolve()
        self.cache = self.home / "AppData/Local/pip/Cache"
        self.cache.mkdir(parents=True)
        (self.cache / "blob").write_bytes(b"x" * 1000)
        os.environ["WINDOWS_CLEANUP_TEST_PLATFORM"] = "Windows"
        os.environ["WINDOWS_CLEANUP_ALLOW_ADMIN_TEST"] = "1"

    def tearDown(self):
        os.environ.pop("WINDOWS_CLEANUP_TEST_PLATFORM", None)
        os.environ.pop("WINDOWS_CLEANUP_ALLOW_ADMIN_TEST", None)
        self.temp.cleanup()

    def make_plan(self):
        finding = Finding(
            category="pip-cache",
            title="pip cache",
            tier="safe",
            kind="path",
            target=str(self.cache),
            estimated_bytes=1000,
            consequence="redownload",
            reversible=True,
            report_only=False,
            exists=True,
        )
        return build_plan([finding], "quick", home=self.home)

    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_apply_quarantines_and_recreates_directory(self, _matches):
        plan = self.make_plan()
        transaction = apply_plan(plan, plan.confirmation_token, home=self.home)
        self.assertEqual(transaction.status, "completed")
        self.assertTrue(self.cache.exists())
        self.assertEqual(list(self.cache.iterdir()), [])
        quarantine = Path(transaction.results[0].quarantine_path)
        self.assertTrue((quarantine / "blob").exists())

    @patch("windows_cleanup.executor.find_matches")
    def test_active_process_skips_category(self, matches):
        matches.return_value = [type("M", (), {"pid": 22, "keyword": "pip"})()]
        plan = self.make_plan()
        transaction = apply_plan(plan, plan.confirmation_token, home=self.home)
        self.assertEqual(transaction.results[0].status, "skipped-active-process")
        self.assertTrue((self.cache / "blob").exists())

    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_restore_returns_quarantined_directory(self, _matches):
        plan = self.make_plan()
        transaction = apply_plan(plan, plan.confirmation_token, home=self.home)
        results = restore_transaction(transaction.transaction_id, home=self.home)
        self.assertEqual(results[0].status, "restored")
        self.assertTrue((self.cache / "blob").exists())

    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_restore_refuses_to_overwrite_new_cache_data(self, _matches):
        plan = self.make_plan()
        transaction = apply_plan(plan, plan.confirmation_token, home=self.home)
        (self.cache / "new-data").write_text("new")
        results = restore_transaction(transaction.transaction_id, home=self.home)
        self.assertEqual(results[0].status, "restore-failed")
        self.assertTrue((self.cache / "new-data").exists())

    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_purge_requires_exact_token(self, _matches):
        plan = self.make_plan()
        transaction = apply_plan(plan, plan.confirmation_token, home=self.home)
        with self.assertRaisesRegex(RuntimeError, "Invalid purge token"):
            purge_transaction(transaction.transaction_id, "PURGE-WRONG", home=self.home)
        removed = purge_transaction(
            transaction.transaction_id,
            purge_token(transaction.transaction_id),
            home=self.home,
        )
        self.assertGreaterEqual(removed, 1000)


    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_permanent_mode_deletes_without_quarantine(self, _matches):
        plan = self.make_plan()
        transaction = apply_plan(
            plan, plan.confirmation_token, permanent=True, home=self.home
        )
        self.assertEqual(transaction.status, "completed")
        self.assertEqual(transaction.results[0].status, "deleted")
        self.assertIsNone(transaction.results[0].quarantine_path)
        self.assertTrue(self.cache.exists())
        self.assertEqual(list(self.cache.iterdir()), [])


    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_stale_plan_is_rejected(self, _matches):
        plan = self.make_plan()
        plan.created_at = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
        unsigned = plan.to_dict()
        unsigned["digest"] = ""
        unsigned["confirmation_token"] = ""
        from windows_cleanup.safety import confirmation_token, sha256_json
        plan.digest = sha256_json(unsigned)
        plan.confirmation_token = confirmation_token(plan.plan_id, plan.digest)
        with self.assertRaisesRegex(RuntimeError, "stale"):
            apply_plan(plan, plan.confirmation_token, home=self.home)

    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_restore_rejects_manifest_quarantine_escape(self, _matches):
        plan = self.make_plan()
        transaction = apply_plan(plan, plan.confirmation_token, home=self.home)
        manifest = self.home / ".windows-cleanup/transactions" / f"{transaction.transaction_id}.json"
        data = json.loads(manifest.read_text())
        data["results"][0]["quarantine_path"] = str(self.home / "Documents/escape")
        manifest.write_text(json.dumps(data))
        results = restore_transaction(transaction.transaction_id, home=self.home)
        self.assertEqual(results[0].status, "restore-failed")
        self.assertIn("escapes", results[0].message)

    @patch("windows_cleanup.executor.find_matches", return_value=[])
    def test_wrong_plan_confirmation_is_rejected(self, _matches):
        plan = self.make_plan()
        with self.assertRaisesRegex(RuntimeError, "Confirmation token"):
            apply_plan(plan, "CLEAN-WRONG", home=self.home)
