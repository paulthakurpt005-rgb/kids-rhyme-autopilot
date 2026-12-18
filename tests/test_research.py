import unittest
from datetime import datetime, timezone

from src.research import _classify, _duration_seconds, research_trends


class FakeRequest:
    def __init__(self, value):
        self.value = value

    def execute(self):
        return self.value


class FakeSearch:
    def list(self, **kwargs):
        return FakeRequest({
            "items": [
                {"id": {"videoId": "vid123"}, "snippet": {
                    "title": "Five Little Ducks Nursery Rhyme",
                    "channelTitle": "Example Kids",
                    "publishedAt": "2026-12-17T00:00:00Z",
                    "description": "A preschool counting song with cute ducks."
                }}
            ]
        })


class FakeVideos:
    def list(self, **kwargs):
        return FakeRequest({
            "items": [{
                "id": "vid123",
                "snippet": {
                    "title": "Five Little Ducks Nursery Rhyme",
                    "channelTitle": "Example Kids",
                    "publishedAt": "2026-12-17T00:00:00Z",
                    "description": "A preschool counting song with cute ducks."
                },
                "statistics": {"viewCount": "12000", "likeCount": "240", "commentCount": "20"},
                "contentDetails": {"duration": "PT2M10S"}
            }]
        })


class FakeYouTube:
    def search(self):
        return FakeSearch()

    def videos(self):
        return FakeVideos()


class TrendResearchTests(unittest.TestCase):
    def test_duration_parser(self):
        self.assertEqual(_duration_seconds("PT1H2M3S"), 3723)
        self.assertEqual(_duration_seconds("PT2M10S"), 130)
        self.assertEqual(_duration_seconds("PT0S"), 0)

    def test_theme_classifier(self):
        self.assertIn("animals", _classify("Five little ducks at the farm"))
        self.assertIn("numbers", _classify("counting five little ducks"))

    def test_youtube_metrics_drive_trend_selection(self):
        now = datetime(2026, 12, 19, tzinfo=timezone.utc)
        report = research_trends(
            "test-key", "IN", "nursery rhymes kids songs", 7, {},
            yt_client=FakeYouTube(), now=now
        )
        self.assertEqual(report["source"], "youtube-trend-research")
        self.assertEqual(report["videos_analyzed"], 1)
        self.assertEqual(report["top_videos"][0]["views"], 12000)
        self.assertIn("animals", report["top_videos"][0]["themes"])
        self.assertIn(report["theme"], ("animals", "numbers"))

    def test_missing_api_key_uses_safe_fallback(self):
        state = {"theme_cursor": 0}
        report = research_trends(None, "IN", "nursery rhymes kids songs", 7, state)
        self.assertEqual(report["source"], "fallback-rotation")
        self.assertEqual(report["theme"], "animals")
        self.assertEqual(report["videos_analyzed"], 0)


if __name__ == "__main__":
    unittest.main()
