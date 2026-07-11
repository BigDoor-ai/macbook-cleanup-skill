import os
import unittest
from unittest.mock import patch

from workstation_cleanup.detection import detected_system, platform_info


class DetectionTests(unittest.TestCase):
    def test_real_platform_has_result(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertTrue(detected_system())

    def test_override_requires_explicit_test_gate(self):
        with patch.dict(os.environ, {"WORKSTATION_CLEANUP_TEST_PLATFORM": "Darwin"}, clear=True):
            with self.assertRaises(RuntimeError):
                detected_system()

    def test_darwin_routes_to_macos(self):
        env = {
            "WORKSTATION_CLEANUP_TEST_PLATFORM": "Darwin",
            "WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE": "1",
        }
        with patch.dict(os.environ, env, clear=True):
            info = platform_info()
        self.assertTrue(info.supported)
        self.assertEqual(info.adapter, "macos")

    def test_windows_routes_to_windows(self):
        env = {
            "WORKSTATION_CLEANUP_TEST_PLATFORM": "Windows",
            "WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE": "1",
        }
        with patch.dict(os.environ, env, clear=True):
            info = platform_info()
        self.assertTrue(info.supported)
        self.assertEqual(info.adapter, "windows")

    def test_linux_is_unsupported(self):
        env = {
            "WORKSTATION_CLEANUP_TEST_PLATFORM": "Linux",
            "WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE": "1",
        }
        with patch.dict(os.environ, env, clear=True):
            info = platform_info()
        self.assertFalse(info.supported)
        self.assertIsNone(info.adapter)


if __name__ == "__main__":
    unittest.main()
