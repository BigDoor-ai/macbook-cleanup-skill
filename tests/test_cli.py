import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.cli = cls.root / "bin/macbook-cleanup"

    def run_cli(self, *args, env=None):
        merged = os.environ.copy()
        if env:
            merged.update(env)
        return subprocess.run(
            [str(self.cli), *args],
            cwd=self.root,
            env=merged,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def test_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("1.0.0", result.stdout)

    def test_categories(self):
        result = self.run_cli("categories")
        self.assertEqual(result.returncode, 0)
        self.assertIn("xcode-derived-data", result.stdout)
        self.assertIn("docker-data", result.stdout)

    def test_validate_skill(self):
        result = self.run_cli("validate-skill", ".")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_doctor_json(self):
        result = self.run_cli("doctor", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("disk", payload)
        self.assertIn("commands", payload)
