from __future__ import annotations

import math
import re
from datetime import datetime, timezone

KEYWORDS = {
    "animals": ["animal", "farm", "zoo", "elephant", "lion", "monkey", "bunny", "puppy", "duck", "ducks", "baby shark", "बंदर", "हाथी", "जानवर", "पशु"],
    "space": ["space", "rocket", "planet", "moon", "star", "astronaut", "चाँद", "तारा", "रॉकेट", "अंतरिक्ष"],
    "weather": ["rain", "rainbow", "sun", "cloud", "weather", "rainy", "बारिश", "इंद्रधनुष", "सूरज", "बादल"],
    "numbers": ["number", "count", "counting", "one two", "123", "गिनती", "नंबर", "एक दो तीन"],
    "vehicles": ["car", "train", "bus", "truck", "vehicle", "tractor", "गाड़ी", "रेल", "बस", "ट्रक"],
    "nature": ["garden", "flower", "tree", "butterfly", "nature", "bee", "फूल", "तितली", "पेड़", "बगीचा"],
}

SEARCH_QUERIES = (
    ("nursery rhymes kids songs", "en"),
    ("preschool songs nursery rhymes", "en"),
    ("3D animated nursery rhymes kids songs", "en"),
    ("nursery rhyme shorts kids songs", "en"),
    ("Hindi nursery rhymes balgeet बच्चों के गाने", "hi"),
)
MIN_DURATION_SECONDS = 20
MAX_DURATION_SECONDS = 600


def _duration_seconds(value) -> int:
    """Accept seconds or an ISO-8601 duration."""
    if isinstance(value, (int, float)):
        return int(value)
    match = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", value or "")
    if not match:
        return 0
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def _published_age_days(value, now: datetime) -> float:
    try:
        if isinstance(value, str) and re.fullmatch(r"\d{8}", value):
            published = datetime.strptime(value, "%Y%m%d").replace(tzinfo=timezone.utc)
        elif isinstance(value, (int, float)):
            published = datetime.fromtimestamp(value, tz=timezone.utc)
        else:
            published = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return max(1.0, (now - published).total_seconds() / 86400)
    except (AttributeError, TypeError, ValueError, OverflowError):
        return float("inf")


def _classify(text: str) -> list[str]:
    lowered = text.casefold()
    return [theme for theme, words in KEYWORDS.items()
            if any(word.casefold() in lowered for word in words)]


def _trend_score(video: dict) -> float:
    views_per_day = video["views"] / max(1.0, video["age_days"])
    return math.log1p(views_per_day)


def _collect_videos(query: str, lookback_days: int, now: datetime, extractor=None) -> list[dict]:
    """Search public YouTube results via yt-dlp; no Google API key or billing."""
    if extractor is None:
        import yt_dlp
        extractor = yt_dlp.YoutubeDL({
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "ignoreerrors": True,
            "socket_timeout": 15,
            "retries": 1,
            "extractor_retries": 1,
        })

    queries = list(SEARCH_QUERIES)
    if query and query.casefold() not in {q.casefold() for q, _ in queries}:
        queries.append((query, "en"))

    found: dict[str, dict] = {}
    for search_term, language in queries:
        result = extractor.extract_info(f"ytsearch15:{search_term}", download=False)
        for item in (result or {}).get("entries", []) or []:
            if not item:
                continue
            video_id = item.get("id")
            if not video_id or video_id in found:
                continue
            duration = _duration_seconds(item.get("duration"))
            if not MIN_DURATION_SECONDS <= duration <= MAX_DURATION_SECONDS:
                continue
            upload_date = item.get("upload_date")
            # Missing dates are unknown, not fresh. Exclude them from velocity ranking.
            if not upload_date:
                continue
            age_days = _published_age_days(upload_date, now)
            if not math.isfinite(age_days) or age_days > lookback_days + 1:
                continue
            views = int(item.get("view_count") or 0)
            title = item.get("title") or ""
            description = item.get("description") or ""
            video = {
                "video_id": video_id,
                "search_language": language,
                "format": "short" if duration <= 60 else "long",
                "title": title,
                "channel": item.get("channel") or item.get("uploader") or "",
                "published_at": upload_date or "",
                "duration_seconds": duration,
                "views": views,
                "likes": int(item.get("like_count") or 0),
                "comments": int(item.get("comment_count") or 0),
                "age_days": round(age_days, 2),
                "themes": _classify(title + " " + description[:1200]),
            }
            video["views_per_day"] = round(views / age_days, 1)
            video["engagement_rate"] = round(
                (video["likes"] + video["comments"]) / max(1, views), 4
            )
            video["trend_score"] = round(_trend_score(video), 4)
            found[video_id] = video

    return sorted(found.values(), key=lambda item: item["trend_score"], reverse=True)


def research_trends(
    api_key: str | None = None,
    region: str = "IN",
    query: str = "",
    lookback_days: int = 7,
    state: dict | None = None,
    *,
    yt_client=None,
    now: datetime | None = None,
) -> dict:
    """Rank public nursery-rhyme search metadata; no API key, billing, or downloads."""
    now = now or datetime.now(timezone.utc)
    state = state if state is not None else {}
    error = None
    try:
        videos = _collect_videos(query, lookback_days, now, extractor=yt_client)
    except Exception as exc:
        videos = []
        error = f"{type(exc).__name__}: {exc}"
        print(f"Public YouTube trend search unavailable; using safe theme fallback: {error}")

    theme_stats = {
        theme: {"videos": 0, "views": 0, "views_per_day": 0.0,
                "average_engagement_rate": 0.0, "trend_score": 0.0}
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

    # Aggregate channel-level and format-level evidence so one viral outlier
    # does not masquerade as broad competitor momentum.
    channel_buckets: dict[str, list[dict]] = {}
    format_buckets: dict[str, list[dict]] = {"short": [], "long": []}
    for video in videos:
        channel = video.get("channel") or "Unknown channel"
        channel_buckets.setdefault(channel, []).append(video)
        format_buckets[video["format"]].append(video)

    top_channels = []
    for channel, items in channel_buckets.items():
        top_channels.append({
            "channel": channel,
            "videos_found": len(items),
            "total_views": sum(item["views"] for item in items),
            "average_views_per_day": round(
                sum(item["views_per_day"] for item in items) / len(items), 1
            ),
            "average_engagement_rate": round(
                sum(item["engagement_rate"] for item in items) / len(items), 4
            ),
            "themes": sorted({
                theme for item in items for theme in item["themes"]
            }),
        })
    top_channels.sort(
        key=lambda item: (item["average_views_per_day"], item["videos_found"]),
        reverse=True,
    )

    format_stats = {
        name: {
            "videos": len(items),
            "average_views_per_day": round(
                sum(item["views_per_day"] for item in items) / len(items), 1
            ) if items else 0.0,
            "average_engagement_rate": round(
                sum(item["engagement_rate"] for item in items) / len(items), 4
            ) if items else 0.0,
        }
        for name, items in format_buckets.items()
    }

    performance = state.get("theme_performance", {})
    proven = {key: float(value.get("average_views", 0))
              for key, value in performance.items()
              if key in KEYWORDS and int(value.get("videos", 0)) > 0}
    cursor = int(state.get("theme_cursor", 0))
    trend_themes = [key for key, value in theme_stats.items() if value["videos"]]
    if videos and trend_themes:
        theme = max(trend_themes, key=lambda key: (
            theme_stats[key]["trend_score"], theme_stats[key]["views_per_day"],
            theme_stats[key]["videos"], proven.get(key, 0)))
        source = "youtube-public-search"
        confidence = "medium" if len(videos) >= 10 else "low"
    else:
        theme = list(KEYWORDS)[cursor % len(KEYWORDS)]
        source = "fallback-rotation"
        confidence = "none"

    state["theme_cursor"] = cursor + 1
    return {
        "theme": theme,
        "source": source,
        "confidence": confidence,
        "region": region,
        "lookback_days": lookback_days,
        "queries": [term for term, _ in SEARCH_QUERIES] +
                   ([query] if query and query.casefold() not in {q.casefold() for q, _ in SEARCH_QUERIES} else []),
        "videos_analyzed": len(videos),
        "theme_stats": theme_stats,
        "format_stats": format_stats,
        "top_channels": top_channels[:10],
        "top_videos": [
            {key: video[key] for key in (
                "video_id", "title", "channel", "search_language", "format",
                "published_at", "duration_seconds", "views", "likes", "comments",
                "views_per_day", "engagement_rate",
                "trend_score", "themes")}
            for video in videos[:15]
        ],
        "research_error": error,
    }
