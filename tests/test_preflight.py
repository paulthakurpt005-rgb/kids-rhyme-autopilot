import unittest
from pathlib import Path

from src.preflight import build_preflight


class PreflightTests(unittest.TestCase):
    def test_preflight_reports_research_but_not_production_ready(self):
        report = build_preflight(Path(__file__).resolve().parents[1])
        self.assertTrue(report["research_ready"])
        self.assertFalse(report["production_ready"])
        self.assertFalse(report["production_approved"])
        self.assertTrue(report["publishing_disabled"])
        self.assertFalse(report["scheduled_automation_enabled"])
        self.assertFalse(report["audio_engine_ready"])


if __name__ == "__main__":
    unittest.main()
