#!/usr/bin/env python3
"""Run on the owner's Android Termux device or computer; never share printed tokens."""
import argparse
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly", "https://www.googleapis.com/auth/yt-analytics.readonly"]

def main():
    p=argparse.ArgumentParser(); p.add_argument("client_json",help="Path to downloaded OAuth Desktop client JSON"); args=p.parse_args()
    flow=InstalledAppFlow.from_client_secrets_file(args.client_json,SCOPES)
    creds=flow.run_local_server(host="127.0.0.1",port=8080,open_browser=False,access_type="offline",prompt="consent")
    print("\nCopy these values DIRECTLY into GitHub Actions Secrets. Do not send them to anyone.\n")
    print("YOUTUBE_CLIENT_ID="+creds.client_id)
    print("YOUTUBE_CLIENT_SECRET="+creds.client_secret)
    print("YOUTUBE_REFRESH_TOKEN="+creds.refresh_token)
    print("\nKeep the downloaded OAuth JSON and these tokens private; delete local copies after securely storing them.")
if __name__=="__main__": main()
