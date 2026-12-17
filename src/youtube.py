from __future__ import annotations
import os
from pathlib import Path
SCOPES=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly", "https://www.googleapis.com/auth/yt-analytics.readonly"]

def youtube_client():
    refresh=os.getenv("YOUTUBE_REFRESH_TOKEN"); cid=os.getenv("YOUTUBE_CLIENT_ID"); secret=os.getenv("YOUTUBE_CLIENT_SECRET")
    if not all([refresh,cid,secret]): raise RuntimeError("Missing YouTube OAuth secrets. Keep publishing disabled until configured.")
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request
    creds=Credentials(None, refresh_token=refresh, token_uri="https://oauth2.googleapis.com/token", client_id=cid, client_secret=secret, scopes=SCOPES)
    creds.refresh(Request())
    return build("youtube","v3",credentials=creds,cache_discovery=False)

def upload_video(path: Path, thumbnail: Path, title: str, description: str, category: str, language: str, made_for_kids: bool, privacy: str, publish_at: str | None=None):
    yt=youtube_client()
    status={"privacyStatus":privacy,"selfDeclaredMadeForKids":bool(made_for_kids)}
    if publish_at and privacy=="private": status["publishAt"]=publish_at
    body={"snippet":{"title":title[:100],"description":description[:5000],"categoryId":str(category),"defaultLanguage":language,
                     "tags":["nursery rhymes","kids songs","preschool","children songs", "बालगीत"]},"status":status}
    from googleapiclient.http import MediaFileUpload
    media=MediaFileUpload(str(path),chunksize=8*1024*1024,resumable=True)
    req=yt.videos().insert(part="snippet,status",body=body,media_body=media)
    response=None
    while response is None:
        _,response=req.next_chunk()
    video_id=response.get("id")
    if video_id and thumbnail.exists():
        yt.thumbnails().set(videoId=video_id,media_body=MediaFileUpload(str(thumbnail))).execute()
    return video_id
