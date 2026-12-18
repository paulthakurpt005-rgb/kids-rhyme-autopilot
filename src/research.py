from __future__ import annotations

import math
import re
from datetime import datetime, timedelta, timezone

# Keep these theme keys aligned with src/creative.py. Matching uses titles and
# descriptions only; it never copies lyrics, scripts, thumbnails, or footage.
KEYWORDS = {
    "animals": ["animal", "farm", "zoo", "elephant", "lion", "monkey", "bunny", "puppy", "baby shark", "बंदर", "हाथी", "जानवर", "पशु"],
    "space": ["space", "rocket", "planet", "moon", "star", "astronaut", "चाँद", "तारा", "रॉकेट", "अंतरिक्ष"],
    "weather": ["rain", "rainbow", "sun", "cloud", "weather", "rainy", "बारिश", "इंद्रधनुष", "सूरज", "बादल"],
    "numbers": ["number", "count", "counting", "one two", "123", "गिनती", "नंबर", "एक दो तीन"],
    "vehicles": ["car", "train", "bus", "truck", "vehicle", "tractor", "गाड़ी", "रेल", "बस", "ट्रक"],
    "nature": ["garden", "flower", "tree", "butterfly", "nature", "bee", "फूल", "तितली", "पेड़", "बगीचा"],
}

# Three narrow searches keep the research relevant to nursery-rhyme audiences
# in both languages. YouTube search.list costs 100 quota units per request.
SEARCH_QUERIES = (
    ("nursery rhymes kids songs", "en"),
    ("preschool songs nursery rhymes", "en"),
    ("Hindi balgeet बच्चों के गाने nursery rhymes", "hi"),
)
MIN_DURATION_SECONDS = 20
MAX_DURATION_SECONDS = 600


def _duration_seconds(value: str) -> int:
    """Parse YouTube ISO-8601 durations such as PT1M32S without extra deps."""
    match = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", value or "")
    if not match:
        return 0
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def _published_age_days(value: str, now: datetime) -> float:
    try:
        published = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return max(1.0, (now - published).total_seconds() / 86400)
    except (TypeError, ValueError):
        return 1.0


def _classify(text: str) -> list[str]:
    lowered = text.casefold()
    return [
        theme for theme, words in KEYWORDS.items()
        if any(word.casefold() in lowered for word in words)
    ]


def _trend_score(video: dict) -> float:
    # Normalize views by age, then use engagement as a modest quality signal.
    views_per_day = video["views"] / max(1.0, video["age_days"])
    engagement = (video["likes"] + video["comments"]) / max(1, video["views"])
    return math.log1p(views_per_day) * (1.0 + min(0.25, engagement * 5.0))


def _collect_videos(api_key: str, region: str, query: str, lookback_days: int, now: datetime, yt_client=None) -> list[dict]:
    if yt_client is None:
        from googleapiclient.discovery import build
        yt_client = build("youtube", "v3", developerKey=api_key, cache_discovery=False)

    published_after = (now - timedelta(days=lookback_days)).isoformat().replace("+00:00", "Z")
    found: dict[str, dict] = {}
    queries = list(SEARCH_QUERIES)
    # Honour the configured search phrase as an additional English discovery term
    # when it differs from the standard phrase.
    if query and query.casefold() not in {q.casefold() for q, _ in queries}:
        queries.append((query, "en"))

    for search_term, language in queries:
        response = yt_client.search().list(
            part="snippet",
            q=search_term,
            type="video",
            videoCategoryId="10",
            regionCode=region,
            relevanceLanguage=language,
            order="viewCount",
            publishedAfter=published_after,
            maxResults=15,
            safeSearch="strict",
        ).execute()
        for item in response.get("items", []):
            video_id = (item.get("id") or {}).get("videoId")
            if not video_id or video_id in found:
                continue
            snippet = item.get("snippet", {})
            found[video_id] = {
                "video_id": video_id,
                "title": snippet.get("title", ""),
                "channel": snippet.get("channelTitle", ""),
                "published_at": snippet.get("publishedAt", ""),
                "description": snippet.get("description", ""),
            }

    videos = []
    ids = list(found)
    # videos.list is inexpensive (1 quota unit per request) and provides real
    # public view/like/comment counts and duration for each discovered result.
    for start in range(0, len(ids), 50):
        response = yt_client.videos().list(
            part="snippet,statistics,contentDetails",
            id=",".join(ids[start:start + 50]),
            maxResults=50,
        ).execute()
        for item in response.get("items", []):
            video_id = item.get("id")
            base = found.get(video_id)
            if not base:
                continue
            snippet = item.get("snippet", {})
            stats = item.get("statistics", {})
            duration = _duration_seconds(item.get("contentDetails", {}).get("duration", ""))
            if not MIN_DURATION_SECONDS <= duration <= MAX_DURATION_SECONDS:
                continue
            title = snippet.get("title", base["title"])
            description = snippet.get("description", base["description"])
            age_days = _published_age_days(snippet.get("publishedAt", base["published_at"]), now)
            video = {
                "video_id": video_id,
                "title": title,
                "channel": snippet.get("channelTitle", base["channel"]),
                "published_at": snippet.get("publishedAt", base["published_at"]),
                "duration_seconds": duration,
                "views": int(stats.get("viewCount", 0)),
                "likes": int(stats.get("likeCount", 0)),
                "comments": int(stats.get("commentCount", 0)),
                "age_days": round(age_days, 2),
                "themes": _classify(title + " " + description[:1200]),
            }
            video["views_per_day"] = round(video["views"] / age_days, 1)
            video["engagement_rate"] = round((video["likes"] + video["comments"]) / max(1, video["views"]), 4)
            video["trend_score"] = round(_trend_score(video), 4)
            videos.append(video)

    return sorted(videos, key=lambda item: item["trend_score"], reverse=True)


def research_trends(
    api_key: str | None,
    region: str,
    query: str,
    lookback_days: int,
    state: dict,
    *,
    yt_client=None,
    now: datetime | None = None,
) -> dict:
    """Find recent nursery-rhyme trends using public YouTube metadata.

    It ranks recent videos by age-normalized views and engagement, groups their
    metadata into the six supported themes, and returns a compact research report.
    It does not download or reuse other creators' content.
    """
    now = now or datetime.now(timezone.utc)
    videos: list[dict] = []
    error = None
    if api_key or yt_client is not None:
        try:
            videos = _collect_videos(api_key or "injected-test-client", region, query, lookback_days, now, yt_client)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            print(f"YouTube trend research unavailable; using safe theme fallback: {error}")

    theme_stats = {
        theme: {"videos": 0, "views": 0, "views_per_day": 0.0, "average_engagement_rate": 0.0, "trend_score": 0.0}
        for theme in KEYWORDS
    }
    for video in videos:
        for theme in video["themes"]:
            stats = theme_stats[theme]
            stats["videos"] += 1
            stats["views"] += video["views"]
            stats["views_per_day"] += video["views_per_day"]
            stats["average_engagement_rate"] += video["engagement_rate"]
            stats["trend_score"] += video["trend_score"]
    for stats in theme_stats.values():
        count = stats["videos"]
        if count:
            for key in ("views_per_day", "average_engagement_rate", "trend_score"):
                stats[key] = round(stats[key] / count, 4)

    performance = state.get("theme_performance", {})
    proven = {
        key: float(value.get("average_views", 0))
        for key, value in performance.items()
        if key in KEYWORDS and int(value.get("videos", 0)) > 0
    }
    cursor = int(state.get("theme_cursor", 0))
    trend_themes = [key for key, value in theme_stats.items() if value["videos"]]
    if videos and trend_themes:
        # Trend data drives theme choice. Use the channel's own best theme only
        # as a tie-breaker, not as a replacement for market research.
        theme = max(trend_themes, key=lambda key: (
            theme_stats[key]["trend_score"],
            theme_stats[key]["views_per_day"],
            theme_stats[key]["videos"],
            proven.get(key, 0),
        ))
        source = "youtube-trend-research"
        confidence = "medium" if len(videos) >= 10 else "low"
    else:
        themes = list(KEYWORDS)
        theme = themes[cursor % len(themes)]
        source = "fallback-rotation"
        confidence = "none"

    state["theme_cursor"] = cursor + 1
    return {
        "theme": theme,
        "source": source,
        "confidence": confidence,
        "region": region,
        "lookback_days": lookback_days,
        "queries": [term for term, _ in SEARCH_QUERIES] + ([query] if query and query.casefold() not in {q.casefold() for q, _ in SEARCH_QUERIES} else []),
        "videos_analyzed": len(videos),
        "theme_stats": theme_stats,
        "top_videos": [
            {key: video[key] for key in (
                "video_id", "title", "channel", "published_at", "duration_seconds",
                "views", "likes", "comments", "views_per_day", "engagement_rate",
                "trend_score", "themes"
            )}
            for video in videos[:15]
        ],
        "research_error": error,
    }
