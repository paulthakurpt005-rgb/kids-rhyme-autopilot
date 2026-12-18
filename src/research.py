from __future__ import annotations

import json
import math
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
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
NURSERY_TERMS = (
    "nursery", "rhyme", "rhymes", "kids song", "kids songs", "children song",
    "children's song", "preschool", "balgeet", "बालगीत", "बच्चों के गाने",
    "बच्चों का गाना", "लोरी", "poem for kids", "cartoon song",
)
MIN_DURATION_SECONDS = 20
MAX_DURATION_SECONDS = 600
GOOGLE_TRENDS_RSS = "https://trends.google.com/trending/rss?geo={region}"
GOOGLE_NEWS_RSS = "https://news.google.com/rss/search?q={query}&hl={language}&gl={region}&ceid={region}:{lang}"
NEWS_QUERIES = (
    ("nursery rhymes kids songs", "en-IN"),
    ("kids animation YouTube channels nursery songs", "en-IN"),
    ("हिंदी बालगीत बच्चों के गाने", "hi-IN"),
)
REDDIT_RSS = "https://www.reddit.com/search.rss?q={query}&sort=new&t=month"
REDDIT_QUERIES = (
    "nursery rhymes kids songs",
    "preschool music kids videos",
)
BING_NEWS_RSS = "https://www.bing.com/news/search?q={query}&format=rss"
BLUESKY_SEARCH = "https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts?q={query}&limit=20&sort=latest"
BLUESKY_QUERIES = ("nursery rhymes kids songs", "Hindi balgeet")
BING_WEB_RSS = "https://www.bing.com/search?q={query}&format=rss"
INDEXED_PLATFORM_QUERIES = (
    "site:youtube.com/@ nursery rhymes kids songs",
    "site:tiktok.com nursery rhymes kids songs",
    "site:instagram.com/reel kids songs nursery rhymes",
)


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
        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)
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


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].split(":")[-1]


def _child_text(element, wanted: str) -> str:
    for child in element.iter():
        if _local_name(child.tag) == wanted and child.text:
            return child.text.strip()
    return ""


def _fetch_google_trends(region: str = "IN", opener=None) -> dict:
    """Read Google's public country Trending Now RSS; no key, cookies or billing."""
    opener = opener or urllib.request.urlopen
    url = GOOGLE_TRENDS_RSS.format(region=re.sub(r"[^A-Z]", "", region.upper())[:2] or "IN")
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "KidsRhymeTrendResearch/1.0 (+https://github.com/)"},
    )
    with opener(request, timeout=8) as response:
        payload = response.read()
    root = ET.fromstring(payload)
    entries = []
    for item in root.iter():
        if _local_name(item.tag) != "item":
            continue
        title = _child_text(item, "title")
        if not title:
            continue
        traffic = _child_text(item, "approx_traffic")
        published = _child_text(item, "pubDate")
        related = []
        for child in item.iter():
            name = _local_name(child.tag)
            if name in {"news_item_title", "query"} and child.text:
                related.append(child.text.strip())
        text_blob = " ".join([title] + related)
        matched_terms = [term for term in NURSERY_TERMS if term.casefold() in text_blob.casefold()]
        entries.append({
            "title": title,
            "approx_traffic": traffic,
            "published_at": published,
            "related_headlines": related[:5],
            "nursery_relevant": bool(matched_terms),
            "matched_terms": matched_terms,
            "themes": _classify(text_blob),
        })
    relevant = [item for item in entries if item["nursery_relevant"]]
    return {
        "status": "ok",
        "region": region.upper(),
        "feed_url": url,
        "items_found": len(entries),
        "relevant_items": len(relevant),
        "items": entries[:20],
        "relevant_items_detail": relevant[:10],
    }



def _fetch_google_news(region: str = "IN", opener=None) -> dict:
    """Fetch niche-specific Google News RSS context; not YouTube performance data."""
    opener = opener or urllib.request.urlopen
    entries, errors = [], []
    for search_term, language in NEWS_QUERIES:
        lang = language.split("-")[0]
        url = GOOGLE_NEWS_RSS.format(
            query=urllib.parse.quote(search_term), language=language, lang=lang,
            region=re.sub(r"[^A-Z]", "", region.upper())[:2] or "IN"
        )
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "KidsRhymeTrendResearch/1.0 (+https://github.com/)"}
            )
            with opener(request, timeout=8) as response:
                root = ET.fromstring(response.read())
            for item in root.iter():
                if _local_name(item.tag) != "item":
                    continue
                title = _child_text(item, "title")
                if not title:
                    continue
                matched = [term for term in NURSERY_TERMS if term.casefold() in title.casefold()]
                if not matched:
                    continue
                link = _child_text(item, "link")
                entries.append({
                    "title": title, "source": _child_text(item, "source"),
                    "published_at": _child_text(item, "pubDate"), "url": link,
                    "query": search_term, "language": lang, "matched_terms": matched,
                    "themes": _classify(title),
                    "evidence_type": "news_coverage_not_video_performance",
                })
        except Exception as exc:
            errors.append(f"{search_term}: {type(exc).__name__}: {exc}")
    unique = {item["url"] or item["title"]: item for item in entries}
    items = list(unique.values())
    return {"status": "ok" if items or not errors else "unavailable",
            "queries": [q for q, _ in NEWS_QUERIES], "items_found": len(items),
            "items": items[:20], "errors": errors}



def _fetch_social_and_news_context(region: str = "IN", opener=None) -> dict:
    """Collect public Reddit discussion and Bing News context, never private platform data."""
    opener = opener or urllib.request.urlopen
    results = {"reddit_public_discussions": [], "bing_news": []}
    errors = []
    feeds = []
    for query in REDDIT_QUERIES:
        feeds.append(("reddit_public_discussions", query, REDDIT_RSS.format(query=urllib.parse.quote(query))))
    for query, _language in NEWS_QUERIES:
        feeds.append(("bing_news", query, BING_NEWS_RSS.format(query=urllib.parse.quote(query))))
    for bucket, query, url in feeds:
        try:
            request = urllib.request.Request(url, headers={
                "User-Agent": "KidsRhymeTrendResearch/1.0 (public RSS research)"
            })
            with opener(request, timeout=8) as response:
                root = ET.fromstring(response.read())
            for item in root.iter():
                if _local_name(item.tag) != "item":
                    continue
                title = _child_text(item, "title")
                link = _child_text(item, "link")
                if not title:
                    continue
                results[bucket].append({
                    "title": title[:300], "url": link, "published_at": _child_text(item, "pubDate"),
                    "query": query, "source": _child_text(item, "source") or bucket,
                    "themes": _classify(title), "evidence_type":
                    "public_social_discussion_not_video_metrics" if bucket.startswith("reddit")
                    else "news_coverage_not_video_metrics",
                })
        except Exception as exc:
            errors.append(f"{bucket} [{query}]: {type(exc).__name__}: {exc}")
    indexed_pages = []
    for query in INDEXED_PLATFORM_QUERIES:
        try:
            url = BING_WEB_RSS.format(query=urllib.parse.quote(query))
            request = urllib.request.Request(url, headers={"User-Agent": "KidsRhymeTrendResearch/1.0"})
            with opener(request, timeout=8) as response:
                root = ET.fromstring(response.read())
            for item in root.iter():
                if _local_name(item.tag) != "item":
                    continue
                title = _child_text(item, "title")
                link = _child_text(item, "link")
                if title and link:
                    indexed_pages.append({
                        "title": title[:300], "url": link,
                        "description": _child_text(item, "description")[:500],
                        "query": query, "themes": _classify(title + " " + _child_text(item, "description")),
                        "evidence_type": "search_index_discovery_not_platform_analytics",
                    })
        except Exception as exc:
            errors.append(f"indexed platform search [{query}]: {type(exc).__name__}: {exc}")
    indexed_pages = list({item["url"]: item for item in indexed_pages}.values())[:30]
    bluesky_posts = []
    for query in BLUESKY_QUERIES:
        try:
            url = BLUESKY_SEARCH.format(query=urllib.parse.quote(query))
            request = urllib.request.Request(url, headers={"User-Agent": "KidsRhymeTrendResearch/1.0"})
            with opener(request, timeout=12) as response:
                payload = json.loads(response.read().decode("utf-8"))
            for post in payload.get("posts", []):
                record = post.get("record", {})
                author = post.get("author", {})
                text_body = record.get("text", "")
                if not text_body:
                    continue
                bluesky_posts.append({
                    "text": text_body[:500], "uri": post.get("uri", ""),
                    "author": author.get("displayName") or author.get("handle", ""),
                    "published_at": record.get("createdAt", ""),
                    "likes": int(post.get("likeCount", 0) or 0),
                    "reposts": int(post.get("repostCount", 0) or 0),
                    "replies": int(post.get("replyCount", 0) or 0),
                    "query": query, "themes": _classify(text_body),
                    "evidence_type": "public_social_post_engagement_not_video_views",
                })
        except Exception as exc:
            errors.append(f"bluesky [{query}]: {type(exc).__name__}: {exc}")
    bluesky_unique = {item["uri"] or item["text"]: item for item in bluesky_posts}
    bluesky_posts = list(bluesky_unique.values())[:40]
    for bucket in results:
        unique = {item["url"] or item["title"]: item for item in results[bucket]}
        results[bucket] = list(unique.values())[:30]
    return {
        "reddit_public_discussions": results["reddit_public_discussions"],
        "bing_news": results["bing_news"],
        "bluesky_public_posts": bluesky_posts,
        "indexed_public_pages": indexed_pages,
        "source_coverage": {
            "reddit_public_discussions": {"status": "ok" if results["reddit_public_discussions"] else "unavailable",
                                          "items": len(results["reddit_public_discussions"]),
                                          "evidence_type": "public discussion, not audience analytics"},
            "bing_news": {"status": "ok" if results["bing_news"] else "unavailable",
                          "items": len(results["bing_news"]), "evidence_type": "news context, not video metrics"},
            "bluesky_public_search": {"status": "ok" if bluesky_posts else "unavailable",
                                      "items": len(bluesky_posts),
                                      "evidence_type": "public post engagement, not YouTube video views"},
            "indexed_platform_pages": {"status": "ok" if indexed_pages else "unavailable",
                                       "items": len(indexed_pages),
                                       "evidence_type": "search-index discovery, not platform analytics"},
        },
        "errors": errors,
    }


def _collect_videos(query: str, lookback_days: int, now: datetime, extractor=None) -> list[dict]:
    """Search public YouTube results via yt-dlp; metadata only, no downloads."""
    if extractor is None:
        import yt_dlp
        extractor = yt_dlp.YoutubeDL({
            "quiet": True, "no_warnings": True, "skip_download": True,
            "ignoreerrors": True, "socket_timeout": 15, "retries": 1,
            "extractor_retries": 1,
        })

    queries = list(SEARCH_QUERIES)
    if query and query.casefold() not in {q.casefold() for q, _ in queries}:
        queries.append((query, "en"))

    found: dict[str, dict] = {}
    errors = []
    for search_term, language in queries:
        try:
            result = extractor.extract_info(f"ytsearch15:{search_term}", download=False)
        except Exception as exc:
            errors.append(f"{search_term}: {type(exc).__name__}: {exc}")
            lowered = str(exc).casefold()
            if any(token in lowered for token in (
                "not a bot", "confirm you're not", "sign in to confirm",
                "http error 429", "too many requests", "captcha", "bot check",
            )):
                errors.append("YouTube circuit breaker: stopped remaining searches after anti-bot/rate-limit response.")
                break
            continue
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
            if not upload_date:
                continue
            age_days = _published_age_days(upload_date, now)
            if not math.isfinite(age_days) or age_days > lookback_days + 1:
                continue
            views = int(item.get("view_count") or 0)
            title = item.get("title") or ""
            description = item.get("description") or ""
            video = {
                "video_id": video_id, "search_language": language,
                "format": "short" if duration <= 60 else "long",
                "title": title, "channel": item.get("channel") or item.get("uploader") or "",
                "published_at": upload_date, "duration_seconds": duration,
                "views": views, "likes": int(item.get("like_count") or 0),
                "comments": int(item.get("comment_count") or 0),
                "age_days": round(age_days, 2),
                "themes": _classify(title + " " + description[:1200]),
            }
            video["views_per_day"] = round(views / age_days, 1)
            video["engagement_rate"] = round((video["likes"] + video["comments"]) / max(1, views), 4)
            video["trend_score"] = round(_trend_score(video), 4)
            found[video_id] = video
    videos = sorted(found.values(), key=lambda item: item["trend_score"], reverse=True)
    return videos, errors


def research_trends(
    api_key: str | None = None,
    region: str = "IN",
    query: str = "",
    lookback_days: int = 7,
    state: dict | None = None,
    *,
    yt_client=None,
    trends_fetcher=None,
    news_fetcher=None,
    social_fetcher=None,
    now: datetime | None = None,
) -> dict:
    """Combine YouTube video evidence with Google's public trends RSS context."""
    now = now or datetime.now(timezone.utc)
    state = state if state is not None else {}
    youtube_error = None
    try:
        videos, youtube_errors = _collect_videos(query, lookback_days, now, extractor=yt_client)
        if youtube_errors:
            youtube_error = " | ".join(youtube_errors[:5])
    except Exception as exc:
        videos = []
        youtube_error = f"{type(exc).__name__}: {exc}"

    google_error = None
    try:
        google_trends = (trends_fetcher or _fetch_google_trends)(region)
    except Exception as exc:
        google_trends = {
            "status": "unavailable", "region": region, "items_found": 0,
            "relevant_items": 0, "items": [], "relevant_items_detail": [],
        }
        google_error = f"{type(exc).__name__}: {exc}"
    google_news = (news_fetcher or _fetch_google_news)(region)
    news_errors = google_news.get("errors", [])
    social_context = (social_fetcher or _fetch_social_and_news_context)(region)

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

    channel_buckets: dict[str, list[dict]] = {}
    format_buckets: dict[str, list[dict]] = {"short": [], "long": []}
    for video in videos:
        channel_buckets.setdefault(video.get("channel") or "Unknown channel", []).append(video)
        format_buckets[video["format"]].append(video)
    top_channels = []
    for channel, items in channel_buckets.items():
        top_channels.append({
            "channel": channel, "videos_found": len(items),
            "total_views": sum(item["views"] for item in items),
            "average_views_per_day": round(sum(item["views_per_day"] for item in items) / len(items), 1),
            "average_engagement_rate": round(sum(item["engagement_rate"] for item in items) / len(items), 4),
            "themes": sorted({theme for item in items for theme in item["themes"]}),
        })
    top_channels.sort(key=lambda item: (item["average_views_per_day"], item["videos_found"]), reverse=True)
    format_stats = {
        name: {
            "videos": len(items),
            "average_views_per_day": round(sum(item["views_per_day"] for item in items) / len(items), 1) if items else 0.0,
            "average_engagement_rate": round(sum(item["engagement_rate"] for item in items) / len(items), 4) if items else 0.0,
        } for name, items in format_buckets.items()
    }

    performance = state.get("theme_performance", {})
    proven = {key: float(value.get("average_views", 0)) for key, value in performance.items()
              if key in KEYWORDS and int(value.get("videos", 0)) > 0}
    cursor = int(state.get("theme_cursor", 0))
    trend_themes = [key for key, value in theme_stats.items() if value["videos"]]
    news_theme_counts = {key: 0 for key in KEYWORDS}
    for item in google_news.get("items", []):
        for item_theme in item.get("themes", []):
            news_theme_counts[item_theme] += 1
    news_themes = [key for key, count in news_theme_counts.items() if count]
    social_theme_counts = {key: 0 for key in KEYWORDS}
    for item in social_context.get("reddit_public_discussions", []) + social_context.get("bluesky_public_posts", []):
        for item_theme in item.get("themes", []):
            social_theme_counts[item_theme] += 1
    social_themes = [key for key, count in social_theme_counts.items() if count]
    if videos and trend_themes:
        theme = max(trend_themes, key=lambda key: (
            theme_stats[key]["trend_score"], theme_stats[key]["views_per_day"],
            theme_stats[key]["videos"], proven.get(key, 0)))
        source = "youtube-public-search"
        confidence = "medium" if len(videos) >= 10 else "low"
        theme_basis = "recent YouTube video metadata with views and upload dates"
    elif social_themes:
        theme = max(social_themes, key=lambda key: social_theme_counts[key])
        source = "public-social-context"
        confidence = "low"
        theme_basis = "public social posts/discussions only; engagement signals are not children's video views"
    elif news_themes:
        theme = max(news_themes, key=lambda key: news_theme_counts[key])
        source = "google-news-niche-context"
        confidence = "low"
        theme_basis = "recent niche-related news coverage only; not YouTube view velocity"
    else:
        theme = list(KEYWORDS)[cursor % len(KEYWORDS)]
        source = "google-trends-rss-context" if google_trends.get("status") == "ok" else "fallback-rotation"
        confidence = "none"
        theme_basis = "rotation only; no nursery-rhyme video trend evidence"
    state["theme_cursor"] = cursor + 1

    google_relevant = google_trends.get("relevant_items_detail", [])
    report_errors = [item for item in (youtube_error, google_error) if item] + news_errors + social_context.get("errors", [])
    return {
        "theme": theme, "theme_basis": theme_basis, "source": source,
        "confidence": confidence, "region": region, "lookback_days": lookback_days,
        "queries": [term for term, _ in SEARCH_QUERIES] +
                   ([query] if query and query.casefold() not in {q.casefold() for q, _ in SEARCH_QUERIES} else []),
        "source_coverage": {
            "youtube_public_search": {"status": "ok" if videos else "blocked_or_no_results", "videos": len(videos), "error": youtube_error},
            "google_trends_rss": {"status": google_trends.get("status"), "items": google_trends.get("items_found", 0),
                                  "nursery_relevant_items": len(google_relevant), "error": google_error},
            "google_news_niche_rss": {"status": google_news.get("status"), "items": google_news.get("items_found", 0),
                                      "evidence_type": "news coverage, not video performance"},
            **social_context.get("source_coverage", {}),
            "instagram_public_search": {"status": "not_available_without_platform_access", "evidence_type": "not collected"},
            "tiktok_public_search": {"status": "not_available_without_platform_access", "evidence_type": "not collected"},
        },
        "google_news_niche_context": google_news.get("items", [])[:20],
        "public_social_discussions": social_context.get("reddit_public_discussions", []),
        "bluesky_public_posts": social_context.get("bluesky_public_posts", []),
        "indexed_platform_pages": social_context.get("indexed_public_pages", []),
        "bing_news_context": social_context.get("bing_news", []),
        "news_theme_counts": news_theme_counts,
        "social_theme_counts": social_theme_counts,
        "videos_analyzed": len(videos), "theme_stats": theme_stats,
        "format_stats": format_stats, "top_channels": top_channels[:10],
        "google_trends_context": google_trends.get("items", [])[:20],
        "nursery_relevant_search_trends": google_relevant,
        "top_videos": [
            {key: video[key] for key in (
                "video_id", "title", "channel", "search_language", "format",
                "published_at", "duration_seconds", "views", "likes", "comments",
                "views_per_day", "engagement_rate", "trend_score", "themes")}
            for video in videos[:15]
        ],
        "research_errors": report_errors,
    }
