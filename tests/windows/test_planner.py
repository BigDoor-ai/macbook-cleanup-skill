import json
import tempfile
import unittest
from pathlib import Path

from windows_cleanup.models import Finding
from windows_cleanup.planner import build_plan, read_plan, validate_plan, write_plan


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name).resolve()
        self.cache = self.home / "AppData/Local/pip/Cache"
        self.cache.mkdir(parents=True)
        (self.cache / "blob").write_bytes(b"x" * 100)

    def tearDown(self):
        self.temp.cleanup()

    def finding(self, **overrides):
        values = dict(
            category="pip-cache",
            title="pip cache",
            tier="safe",
            kind="path",
            target=str(self.cache),
            estimated_bytes=100,
            consequence="redownload",
            reversible=True,
            report_only=False,
            exists=True,
        )
        values.update(overrides)
        return Finding(**values)

    def test_plan_has_digest_and_token(self):
        plan = build_plan([self.finding()], "quick", home=self.home)
        validate_plan(plan)
        self.assertEqual(plan.item_count, 1)
        self.assertTrue(plan.digest)
        self.assertTrue(plan.confirmation_token.startswith("CLEAN-"))


    def test_incomplete_scan_is_never_planned(self):
        plan = build_plan([self.finding(scan_complete=False)], "quick", home=self.home)
        self.assertEqual(plan.item_count, 0)

    def test_report_only_finding_is_never_planned(self):
        plan = build_plan([self.finding(report_only=True)], "audit", home=self.home)
        self.assertEqual(plan.item_count, 0)

    def test_expensive_category_requires_explicit_selection(self):
        finding = self.finding(category="playwright-browsers")
        plan = build_plan([finding], "web", explicitly_selected=set(), home=self.home)
        self.assertEqual(plan.item_count, 0)
        explicit = build_plan([finding], "web", explicitly_selected={"playwright-browsers"}, home=self.home)
        self.assertEqual(explicit.item_count, 1)

    def test_tampered_plan_is_rejected(self):
        plan = build_plan([self.finding()], "quick", home=self.home)
        path = self.home / "plan.json"
        write_plan(plan, path)
        data = json.loads(path.read_text())
        data["items"][0]["target"] = str(self.home / "Documents")
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(RuntimeError, "digest mismatch"):
            read_plan(path)

    def test_round_trip(self):
        plan = build_plan([self.finding()], "quick", home=self.home)
        path = self.home / "plan.json"
        write_plan(plan, path)
        loaded = read_plan(path)
        self.assertEqual(loaded.digest, plan.digest)
