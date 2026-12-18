from __future__ import annotations

from datetime import date, timedelta
from .youtube import youtube_client
from .research import KEYWORDS

ANALYTICS_METRICS = (
    "views",
    "estimatedMinutesWatched",
    "averageViewDuration",
    "averageViewPercentage",
    "likes",
    "comments",
    "shares",
    "subscribersGained",
    "subscribersLost",
)


def normalize_video_report(result: dict) -> dict:
    """Map API rows by their returned headers; never assume column positions."""
    headers = [item.get("name", "") for item in result.get("columnHeaders", [])]
    output = {}
    for row in result.get("rows", []) or []:
        values = dict(zip(headers, row))
        video_id = str(values.get("video") or "")
        if not video_id:
            continue
        output[video_id] = {
            metric: values.get(metric)
            for metric in ANALYTICS_METRICS
            if metric in values
        }
    return output


def collect_analytics():
    yt = youtube_client()
    end = date.today() - timedelta(days=2)
    start = end - timedelta(days=13)
    from googleapiclient.discovery import build

    creds = yt._http.credentials
    analytics = build(
        "youtubeAnalytics", "v2", credentials=creds, cache_discovery=False
    )
    result = analytics.reports().query(
        ids="channel==MINE",
        startDate=start.isoformat(),
        endDate=end.isoformat(),
        metrics=",".join(ANALYTICS_METRICS),
        dimensions="video",
        sort="-views",
        maxResults=100,
    ).execute()

    video_metrics = normalize_video_report(result)
    ids = list(video_metrics)
    titles = {}
    for offset in range(0, len(ids), 50):
        data = yt.videos().list(
            part="snippet", id=",".join(ids[offset:offset + 50]), maxResults=50
        ).execute()
        for item in data.get("items", []):
            titles[item["id"]] = item["snippet"].get("title", "")

    performance = {
        key: {
            "views": 0,
            "videos": 0,
            "average_views": 0.0,
            "estimated_minutes_watched": 0.0,
            "average_view_duration": 0.0,
            "average_view_percentage": 0.0,
            "subscribers_gained": 0,
        }
        for key in KEYWORDS
    }
    for video_id, metrics in video_metrics.items():
        title = titles.get(video_id, "").casefold()
        theme = next(
            (key for key, words in KEYWORDS.items()
             if any(word.casefold() in title for word in words)),
            None,
        )
        if not theme:
            continue
        item = performance[theme]
        item["views"] += int(metrics.get("views") or 0)
        item["videos"] += 1
        item["estimated_minutes_watched"] += float(
            metrics.get("estimatedMinutesWatched") or 0
        )
        item["average_view_duration"] += float(
            metrics.get("averageViewDuration") or 0
        )
        item["average_view_percentage"] += float(
            metrics.get("averageViewPercentage") or 0
        )
        item["subscribers_gained"] += int(metrics.get("subscribersGained") or 0)

    for item in performance.values():
        count = item["videos"]
        if count:
            item["average_views"] = round(item["views"] / count, 2)
            for metric in (
                "estimated_minutes_watched",
                "average_view_duration",
                "average_view_percentage",
            ):
                item[metric] = round(item[metric] / count, 2)

    return {
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "rows": result.get("rows", []),
        "video_metrics": video_metrics,
        "video_titles": titles,
        "theme_performance": performance,
        "metric_names": list(ANALYTICS_METRICS),
    }
