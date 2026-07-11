import tempfile
import unittest
from pathlib import Path

from windows_cleanup.validate import parse_frontmatter, validate_skill


class ValidateTests(unittest.TestCase):
    def test_parse_frontmatter(self):
        values = parse_frontmatter("---\nname: example-skill\ndescription: Example\n---\nBody\n")
        self.assertEqual(values["name"], "example-skill")

    def test_repository_skill_validates(self):
        root = Path(__file__).resolve().parents[2]
        self.assertEqual(validate_skill(root), [])

    def test_mismatched_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "wrong-name"
            root.mkdir()
            (root / "SKILL.md").write_text("---\nname: correct-name\ndescription: Example\n---\n")
            errors = validate_skill(root)
            self.assertTrue(any("must match" in error for error in errors))
