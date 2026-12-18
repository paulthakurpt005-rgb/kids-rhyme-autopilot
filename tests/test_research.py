import unittest
from datetime import datetime, timezone

from src.research import _classify, _duration_seconds, _published_age_days, research_trends


class FakeExtractor:
    def __init__(self):
        self.queries = []

    def extract_info(self, url, download=False):
        self.queries.append(url)
        return {"entries": [{
            "id": "vid123",
            "title": "Five Little Ducks Nursery Rhyme",
            "channel": "Example Kids",
            "upload_date": "20261217",
            "duration": 130,
            "view_count": 12000,
            "like_count": 240,
            "comment_count": 20,
            "description": "A preschool counting song with cute ducks.",
        }]}


class TrendResearchTests(unittest.TestCase):
    def test_duration_parser(self):
        self.assertEqual(_duration_seconds("PT1H2M3S"), 3723)
        self.assertEqual(_duration_seconds("PT2M10S"), 130)
        self.assertEqual(_duration_seconds(130), 130)
        self.assertEqual(_duration_seconds("PT0S"), 0)
        self.assertEqual(_published_age_days("not-a-date", datetime(2026, 12, 19, tzinfo=timezone.utc)), float("inf"))

    def test_theme_classifier(self):
        self.assertIn("animals", _classify("Five little ducks at the farm"))
        self.assertIn("numbers", _classify("counting five little ducks"))

    def test_public_search_metadata_drives_trend_selection(self):
        now = datetime(2026, 12, 19, tzinfo=timezone.utc)
        extractor = FakeExtractor()
        report = research_trends(
            None, "IN", "nursery rhymes kids songs", 7, {},
            yt_client=extractor, now=now
        )
        self.assertEqual(report["source"], "youtube-public-search")
        self.assertEqual(report["videos_analyzed"], 1)
        self.assertEqual(report["top_videos"][0]["views"], 12000)
        self.assertEqual(report["top_channels"][0]["channel"], "Example Kids")
        self.assertEqual(report["format_stats"]["long"]["videos"], 1)
        self.assertIn("animals", report["top_videos"][0]["themes"])
        self.assertIn(report["theme"], ("animals", "numbers"))
        self.assertEqual(len(extractor.queries), 5)

    def test_missing_upload_date_is_not_misclassified_as_fresh(self):
        class MissingDateExtractor:
            def extract_info(self, url, download=False):
                return {"entries": [{
                    "id": "unknown-date",
                    "title": "Trending Nursery Rhyme",
                    "duration": 90,
                    "view_count": 999999,
                    "upload_date": None,
                }]}

        report = research_trends(
            None, "IN", "nursery rhymes kids songs", 7, {},
            yt_client=MissingDateExtractor(),
            now=datetime(2026, 12, 19, tzinfo=timezone.utc),
        )
        self.assertEqual(report["videos_analyzed"], 0)
        self.assertEqual(report["source"], "fallback-rotation")

    def test_search_failure_uses_safe_fallback(self):
        class BrokenExtractor:
            def extract_info(self, *args, **kwargs):
                raise RuntimeError("blocked")

        report = research_trends(None, "IN", "nursery rhymes kids songs", 7, {},
                                 yt_client=BrokenExtractor())
        self.assertEqual(report["source"], "fallback-rotation")
        self.assertEqual(report["theme"], "animals")
        self.assertEqual(report["videos_analyzed"], 0)
        self.assertIn("blocked", report["research_error"])


if __name__ == "__main__":
    unittest.main()
