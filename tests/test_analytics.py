import unittest
from src.analytics import ANALYTICS_METRICS, normalize_video_report


class AnalyticsTests(unittest.TestCase):
    def test_report_uses_headers_not_assumed_column_order(self):
        result = {
            "columnHeaders": [
                {"name": "averageViewDuration"},
                {"name": "video"},
                {"name": "views"},
                {"name": "averageViewPercentage"},
            ],
            "rows": [[42, "video-1", 900, 68.5]],
        }
        parsed = normalize_video_report(result)
        self.assertEqual(parsed["video-1"]["views"], 900)
        self.assertEqual(parsed["video-1"]["averageViewDuration"], 42)
        self.assertEqual(parsed["video-1"]["averageViewPercentage"], 68.5)

    def test_missing_report_rows_returns_empty_mapping(self):
        self.assertEqual(normalize_video_report({"columnHeaders": []}), {})

    def test_learning_metrics_include_retention_and_subscriber_signals(self):
        self.assertIn("averageViewPercentage", ANALYTICS_METRICS)
        self.assertIn("estimatedMinutesWatched", ANALYTICS_METRICS)
        self.assertIn("subscribersGained", ANALYTICS_METRICS)


if __name__ == "__main__":
    unittest.main()
