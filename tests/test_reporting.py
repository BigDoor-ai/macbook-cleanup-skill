import unittest
from pathlib import Path

from macbook_cleanup.models import Finding
from macbook_cleanup.reporting import deduplicated_bytes, findings_markdown, findings_to_json


class ReportingTests(unittest.TestCase):
    def finding(self):
        return Finding(
            category="npm-cache",
            title="npm cache",
            tier="safe",
            kind="path",
            target="/Users/test/.npm/_cacache",
            estimated_bytes=1024,
            consequence="redownload",
            reversible=True,
            report_only=False,
        )

    def test_json_summary(self):
        report = findings_to_json([self.finding()], {"disk": {"free": 1}})
        self.assertEqual(report["summary"]["estimated_bytes"], 1024)
        self.assertEqual(report["summary"]["eligible_bytes"], 1024)


    def test_nested_findings_are_not_double_counted(self):
        parent = self.finding()
        parent.target = "/Users/test/.npm"
        parent.estimated_bytes = 5000
        child = self.finding()
        child.target = "/Users/test/.npm/_cacache"
        child.estimated_bytes = 4000
        self.assertEqual(deduplicated_bytes([parent, child]), 5000)

    def test_markdown_contains_no_change_statement(self):
        markdown = findings_markdown([self.finding()], {"disk": {"free": 1}})
        self.assertIn("No files were changed", markdown)
        self.assertIn("npm cache", markdown)
