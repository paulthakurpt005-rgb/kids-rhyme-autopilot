import unittest
from datetime import datetime, timezone

from src.research import (
    _classify, _duration_seconds, _published_age_days,
    research_trends, _fetch_google_trends,
)


class FakeExtractor:
    def __init__(self):
        self.queries = []

    def extract_info(self, url, download=False):
        self.queries.append(url)
        return {"entries": [{
            "id": "vid123", "title": "Five Little Ducks Nursery Rhyme",
            "channel": "Example Kids", "upload_date": "20261217",
            "duration": 130, "view_count": 12000, "like_count": 240,
            "comment_count": 20, "description": "A preschool counting song with cute ducks.",
        }]}


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return self.payload


def _empty_news(region):
    return {"status": "unavailable", "items_found": 0, "items": [], "errors": []}


def _empty_social(region):
    return {"reddit_public_discussions": [], "bing_news": [],
            "source_coverage": {"reddit_public_discussions": {"status": "unavailable", "items": 0},
                                "bing_news": {"status": "unavailable", "items": 0},
                                "bluesky_public_search": {"status": "unavailable", "items": 0}},
            "bluesky_public_posts": [], "errors": []}


class TrendResearchTests(unittest.TestCase):
    def test_duration_and_date_parsers(self):
        self.assertEqual(_duration_seconds("PT1H2M3S"), 3723)
        self.assertEqual(_duration_seconds("PT2M10S"), 130)
        self.assertEqual(_duration_seconds(130), 130)
        self.assertEqual(_duration_seconds("PT0S"), 0)
        self.assertEqual(_published_age_days("not-a-date", datetime(2026, 12, 19, tzinfo=timezone.utc)), float("inf"))

    def test_theme_classifier(self):
        self.assertIn("animals", _classify("Five little ducks at the farm"))
        self.assertIn("numbers", _classify("counting five little ducks"))

    def test_youtube_metadata_drives_theme_selection(self):
        now = datetime(2026, 12, 19, tzinfo=timezone.utc)
        extractor = FakeExtractor()
        report = research_trends(
            None, "IN", "nursery rhymes kids songs", 7, {},
            yt_client=extractor, news_fetcher=_empty_news, social_fetcher=_empty_social, trends_fetcher=lambda region: {"status": "ok", "items_found": 0,
            "relevant_items": 0, "items": [], "relevant_items_detail": []}, now=now
        )
        self.assertEqual(report["source"], "youtube-public-search")
        self.assertEqual(report["videos_analyzed"], 1)
        self.assertEqual(report["top_videos"][0]["views"], 12000)
        self.assertEqual(report["top_channels"][0]["channel"], "Example Kids")
        self.assertEqual(report["format_stats"]["long"]["videos"], 1)
        self.assertIn("animals", report["top_videos"][0]["themes"])
        self.assertIn(report["theme"], ("animals", "numbers"))
        self.assertEqual(len(extractor.queries), 5)

    def test_google_rss_parses_context_without_claiming_niche_trend(self):
        payload = b"""<?xml version="1.0"?><rss><channel><item>
        <title>Popular cricket match</title><pubDate>Fri, 19 Dec 2026 00:00:00 GMT</pubDate>
        <ht:approx_traffic xmlns:ht="https://trends.google.com/trending/rss">200K+</ht:approx_traffic>
        </item><item><title>Nursery rhymes for kids</title></item></channel></rss>"""
        feed = _fetch_google_trends("IN", opener=lambda request, timeout: FakeResponse(payload))
        self.assertEqual(feed["items_found"], 2)
        self.assertEqual(feed["relevant_items"], 1)
        self.assertEqual(feed["items"][0]["approx_traffic"], "200K+")
        self.assertTrue(feed["relevant_items_detail"][0]["nursery_relevant"])

    def test_google_context_alone_does_not_select_fake_theme_trend(self):
        trends = {"status": "ok", "items_found": 3, "relevant_items": 0,
                  "items": [{"title": "Cricket"}], "relevant_items_detail": []}
        report = research_trends(None, "IN", "", 7, {}, yt_client=type("Blocked", (), {
            "extract_info": lambda *a, **k: (_ for _ in ()).throw(RuntimeError("bot check"))
        })(), news_fetcher=_empty_news, social_fetcher=_empty_social, trends_fetcher=lambda region: trends)
        self.assertEqual(report["source"], "google-trends-rss-context")
        self.assertEqual(report["confidence"], "none")
        self.assertIn("rotation only", report["theme_basis"])
        self.assertEqual(report["videos_analyzed"], 0)
        self.assertIn("bot check", report["source_coverage"]["youtube_public_search"]["error"])

    def test_missing_upload_date_is_not_misclassified_as_fresh(self):
        class MissingDateExtractor:
            def extract_info(self, url, download=False):
                return {"entries": [{"id": "unknown-date", "title": "Trending Nursery Rhyme",
                                     "duration": 90, "view_count": 999999, "upload_date": None}]}
        report = research_trends(None, "IN", "", 7, {},
            yt_client=MissingDateExtractor(), news_fetcher=_empty_news, social_fetcher=_empty_social,
            trends_fetcher=lambda region: {"status": "unavailable", "items_found": 0, "items": [], "relevant_items_detail": []},
            now=datetime(2026, 12, 19, tzinfo=timezone.utc))
        self.assertEqual(report["videos_analyzed"], 0)
        self.assertEqual(report["source"], "fallback-rotation")

    def test_all_sources_unavailable_is_explicit(self):
        report = research_trends(None, "IN", "", 7, {},
            yt_client=type("Broken", (), {"extract_info": lambda *a, **k: (_ for _ in ()).throw(RuntimeError("blocked"))})(), news_fetcher=_empty_news, social_fetcher=_empty_social,
            trends_fetcher=lambda region: (_ for _ in ()).throw(RuntimeError("RSS offline")))
        self.assertEqual(report["source"], "fallback-rotation")
        self.assertGreaterEqual(len(report["research_errors"]), 2)
        self.assertTrue(any("RSS offline" in error for error in report["research_errors"]))


    def test_youtube_bot_challenge_stops_remaining_queries(self):
        class Challenged:
            def __init__(self): self.calls = 0
            def extract_info(self, url, download=False):
                self.calls += 1
                raise RuntimeError("Sign in to confirm you're not a bot")
        client = Challenged()
        report = research_trends(
            None, "IN", "", 7, {}, yt_client=client,
            trends_fetcher=lambda region: {"status": "unavailable", "items_found": 0,
                "items": [], "relevant_items_detail": []},
            news_fetcher=lambda region: {"status": "unavailable", "items_found": 0,
                "items": [], "errors": []}, social_fetcher=_empty_social)
        self.assertEqual(client.calls, 1)
        self.assertTrue(any("circuit breaker" in e for e in report["research_errors"]))

    def test_public_social_context_can_inform_low_confidence_theme(self):
        social = {
            "reddit_public_discussions": [],
            "bluesky_public_posts": [{"text": "Cute animal nursery songs", "themes": ["animals"]}],
            "source_coverage": {"reddit_public_discussions": {"status": "unavailable", "items": 0},
                                "bing_news": {"status": "unavailable", "items": 0},
                                "bluesky_public_search": {"status": "ok", "items": 1}},
            "errors": [],
        }
        report = research_trends(
            None, "IN", "", 7, {},
            yt_client=type("Blocked", (), {"extract_info": lambda *a, **k: (_ for _ in ()).throw(RuntimeError("blocked"))})(),
            trends_fetcher=lambda region: {"status": "unavailable", "items_found": 0, "items": [], "relevant_items_detail": []},
            news_fetcher=_empty_news, social_fetcher=lambda region: social)
        self.assertEqual(report["source"], "public-social-context")
        self.assertEqual(report["theme"], "animals")
        self.assertEqual(report["confidence"], "low")
        self.assertIn("not children's video views", report["theme_basis"])

    def test_google_news_context_is_not_reported_as_youtube_performance(self):
        news = {"status": "ok", "items_found": 1, "errors": [], "items": [{
            "title": "New nursery rhymes for kids released",
            "themes": ["animals"], "evidence_type": "news_coverage_not_video_performance"}]}
        report = research_trends(
            None, "IN", "", 7, {},
            yt_client=type("Blocked", (), {"extract_info": lambda *a, **k: (_ for _ in ()).throw(RuntimeError("blocked"))})(),
            trends_fetcher=lambda region: {"status": "unavailable", "items_found": 0,
                "items": [], "relevant_items_detail": []},
            news_fetcher=lambda region: news, social_fetcher=_empty_social)
        self.assertEqual(report["source"], "google-news-niche-context")
        self.assertEqual(report["confidence"], "low")
        self.assertIn("not YouTube view velocity", report["theme_basis"])
        self.assertEqual(report["source_coverage"]["google_news_niche_rss"]["evidence_type"],
                         "news coverage, not video performance")


if __name__ == "__main__":
    unittest.main()
