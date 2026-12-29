import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("check_public_paths", Path(__file__).resolve().parents[1] / "check_public_paths.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

PATTERNS = ["README.md", "Indicators/**", "Include/AZ-INVEST/SDK/RSI.mqh", "Include/IncOnRingBuffer/*"]


class PublicPaths(unittest.TestCase):
    def reasons(self, files):
        return dict(m.findings(files, PATTERNS))

    def test_listed_files_pass(self):
        self.assertEqual(self.reasons(["README.md", "Indicators/MedianRenko/RSI.mq5", "Include/AZ-INVEST/SDK/RSI.mqh", "Include/IncOnRingBuffer/a.mqh"]), {})

    def test_an_unlisted_header_fails(self):
        self.assertIn("Include/AZ-INVEST/SDK/NewsMonitor2.mqh", self.reasons(["Include/AZ-INVEST/SDK/NewsMonitor2.mqh"]))

    def test_a_private_name_fails_even_under_an_allowed_folder(self):
        self.assertIn("Indicators/MedianRenko/Locks.mqh", self.reasons(["Indicators/MedianRenko/Locks.mqh"]))

    def test_binaries_fail(self):
        self.assertIn("Indicators/MedianRenko/RSI.ex5", self.reasons(["Indicators/MedianRenko/RSI.ex5"]))

    def test_a_double_star_pattern_does_not_match_a_sibling_folder_prefix(self):
        self.assertIn("Indicators2/x.mq5", self.reasons(["Indicators2/x.mq5"]))

    def test_this_repository_passes_its_own_allowlist(self):
        self.assertEqual(m.findings(m.tracked_files(), m.read_patterns()), [])


if __name__ == "__main__":
    unittest.main()
