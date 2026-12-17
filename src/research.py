from __future__ import annotations
from datetime import datetime, timedelta, timezone

KEYWORDS = {
    "animals": ["animal", "farm", "zoo", "elephant", "lion", "monkey", "बंदर", "हाथी", "जानवर"],
    "space": ["space", "rocket", "planet", "moon", "star", "चाँद", "तारा", "रॉकेट"],
    "weather": ["rain", "rainbow", "sun", "cloud", "weather", "बारिश", "इंद्रधनुष", "सूरज"],
    "numbers": ["number", "count", "one two", "counting", "गिनती", "नंबर"],
    "vehicles": ["car", "train", "bus", "truck", "vehicle", "गाड़ी", "रेल"],
    "nature": ["garden", "flower", "tree", "butterfly", "nature", "फूल", "तितली", "पेड़"],
}

def research_trends(api_key: str | None, region: str, query: str, lookback_days: int, state: dict) -> dict:
    """Use the official YouTube Data API. If no key/API is available, choose a safe rotating theme."""
    videos = []
    if api_key:
        try:
            from googleapiclient.discovery import build
            yt = build("youtube", "v3", developerKey=api_key, cache_discovery=False)
            published = (datetime.now(timezone.utc) - timedelta(days=lookback_days)).isoformat().replace("+00:00", "Z")
            res = yt.search().list(part="snippet", q=query, type="video", videoCategoryId="10",
                                   regionCode=region, relevanceLanguage="en", order="viewCount",
                                   publishedAfter=published, maxResults=20, safeSearch="strict").execute()
            for item in res.get("items", []):
                videos.append({"title": item["snippet"].get("title", ""), "channel": item["snippet"].get("channelTitle", "")})
        except Exception as exc:
            print(f"Trend API unavailable; using local theme rotation: {exc}")
    counts = {k: 0 for k in KEYWORDS}
    for video in videos:
        title = video["title"].lower()
        for theme, words in KEYWORDS.items():
            if any(w.lower() in title for w in words): counts[theme] += 1
    performance=state.get("theme_performance", {})
    proven={k:float(v.get("average_views",0)) for k,v in performance.items() if k in KEYWORDS and int(v.get("videos",0))>0}
    # Alternate exploration (fresh trend search) with exploitation (best average views from this channel).
    cursor=int(state.get("theme_cursor",0))
    if proven and cursor % 2 == 1:
        theme=max(proven,key=proven.get)
        source="channel-analytics-feedback"
    elif videos and max(counts.values()) > 0:
        theme = max(counts, key=counts.get)
        source = "youtube-data-api"
    else:
        themes = list(KEYWORDS)
        theme = themes[cursor % len(themes)]
        source = "fallback-rotation"
    state["theme_cursor"] = int(state.get("theme_cursor", 0)) + 1
    return {"theme": theme, "source": source, "trend_titles": videos[:10], "theme_counts": counts}
