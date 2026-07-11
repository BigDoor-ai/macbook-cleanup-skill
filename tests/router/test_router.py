import os
import unittest
from unittest.mock import patch

from workstation_cleanup.router import route


class RouterTests(unittest.TestCase):
    def test_unsupported_platform_stops(self):
        env = {
            "WORKSTATION_CLEANUP_TEST_PLATFORM": "Linux",
            "WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE": "1",
        }
        with patch.dict(os.environ, env, clear=True):
            self.assertEqual(route(["doctor"]), 2)

    def test_darwin_loads_only_macos_adapter(self):
        env = {
            "WORKSTATION_CLEANUP_TEST_PLATFORM": "Darwin",
            "WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE": "1",
            "MACBOOK_CLEANUP_TEST_PLATFORM": "Darwin",
        }
        with patch.dict(os.environ, env, clear=True), patch("macbook_cleanup.cli.main", return_value=0) as mac:
            self.assertEqual(route(["doctor"]), 0)
            mac.assert_called_once()

    def test_windows_loads_only_windows_adapter(self):
        env = {
            "WORKSTATION_CLEANUP_TEST_PLATFORM": "Windows",
            "WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE": "1",
            "WINDOWS_CLEANUP_TEST_PLATFORM": "Windows",
        }
        with patch.dict(os.environ, env, clear=True), patch("windows_cleanup.cli.main", return_value=0) as win:
            self.assertEqual(route(["doctor"]), 0)
            win.assert_called_once()


if __name__ == "__main__":
    unittest.main()
