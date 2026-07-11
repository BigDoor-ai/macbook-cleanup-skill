import os
import tempfile
import unittest
from pathlib import Path

from windows_cleanup.safety import (
    assert_no_symlink_ancestors,
    assert_path_allowed,
    confirmation_token,
    expand_target,
    purge_token,
    sha256_json,
)


class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name).resolve()

    def tearDown(self):
        self.temp.cleanup()

    def test_expand_target_uses_supplied_home(self):
        self.assertEqual(expand_target("~/AppData/Local/pip/Cache", self.home), self.home / "AppData/Local/pip/Cache")

    def test_home_itself_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "user profile directory itself"):
            assert_path_allowed(self.home, self.home)

    def test_outside_home_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "outside"):
            assert_path_allowed(Path("/tmp/outside-cleanup-target"), self.home)

    def test_personal_paths_are_rejected(self):
        for name in ("Documents", "Desktop", "Downloads", "AppData/Roaming/Microsoft/Credentials", ".ssh"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(RuntimeError, "protected"):
                    assert_path_allowed(self.home / name, self.home)

    def test_known_cache_path_is_allowed(self):
        assert_path_allowed(self.home / "AppData/Local/pip/Cache", self.home)

    def test_symlink_target_is_rejected(self):
        real = self.home / "real"
        real.mkdir()
        link = self.home / "link"
        link.symlink_to(real, target_is_directory=True)
        with self.assertRaises(RuntimeError):
            assert_no_symlink_ancestors(link, self.home)

    def test_digest_is_order_stable(self):
        self.assertEqual(sha256_json({"a": 1, "b": 2}), sha256_json({"b": 2, "a": 1}))

    def test_tokens_have_distinct_prefixes(self):
        self.assertTrue(confirmation_token("p", "d").startswith("CLEAN-"))
        self.assertTrue(purge_token("t").startswith("PURGE-"))

class ProjectArtifactSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name).resolve()

    def tearDown(self):
        self.temp.cleanup()

    def test_verified_project_artifact_under_documents_is_allowed(self):
        project = self.home / "Documents/app"
        artifact = project / "node_modules"
        artifact.mkdir(parents=True)
        (project / "package.json").write_text("{}")
        assert_path_allowed(artifact, self.home)

    def test_unverified_project_like_folder_under_documents_is_rejected(self):
        artifact = self.home / "Documents/random/node_modules"
        artifact.mkdir(parents=True)
        with self.assertRaisesRegex(RuntimeError, "protected"):
            assert_path_allowed(artifact, self.home)
