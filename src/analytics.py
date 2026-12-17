from __future__ import annotations
from datetime import date, timedelta
from .youtube import youtube_client
from .research import KEYWORDS

def collect_analytics():
    yt=youtube_client()
    end=date.today()-timedelta(days=1); start=end-timedelta(days=6)
    from googleapiclient.discovery import build
    creds=yt._http.credentials
    analytics=build("youtubeAnalytics","v2",credentials=creds,cache_discovery=False)
    result=analytics.reports().query(ids="channel==MINE",startDate=start.isoformat(),endDate=end.isoformat(),
             metrics="views,likes,averageViewDuration,subscribersGained",dimensions="video",sort="-views",maxResults=50).execute()
    rows=result.get("rows",[])
    ids=[r[0] for r in rows if r and r[0]]
    titles={}
    for i in range(0,len(ids),50):
        data=yt.videos().list(part="snippet",id=",".join(ids[i:i+50]),maxResults=50).execute()
        for item in data.get("items",[]): titles[item["id"]]=item["snippet"].get("title","")
    perf={k:{"views":0,"videos":0,"average_views":0} for k in KEYWORDS}
    for row in rows:
        vid=str(row[0]); title=titles.get(vid," ").lower(); views=int(row[1] or 0)
        theme=next((k for k,words in KEYWORDS.items() if any(w.lower() in title for w in words)),None)
        if theme:
            perf[theme]["views"]+=views; perf[theme]["videos"]+=1
    for v in perf.values():
        if v["videos"]: v["average_views"]=round(v["views"]/v["videos"],1)
    return {"startDate":start.isoformat(),"endDate":end.isoformat(),"rows":rows,"video_titles":titles,"theme_performance":perf}
