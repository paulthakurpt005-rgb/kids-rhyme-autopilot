# Kids Rhyme Autopilot — runnable zero-cost starter pipeline

This project now contains an executable **best-effort** production pipeline: official YouTube trend lookup (optional API key), original template-based English/Hindi preschool lyrics, local synthesized speech (`espeak-ng`), procedurally composed background music, 2D illustrated video rendering, an optional Blender-rendered 3D still scene, thumbnails, metadata, and optional YouTube uploads using the owner's OAuth credentials.

It is not a commercial animation studio. Speech is synthesized narration, not professional singing. Lyrics are template-generated and need quality review. The 3D mode creates a rendered 3D scene image used in the video; it is not full 3D character animation. GitHub Actions is scheduled execution, not a continuously running 24/7 server. Free services can change limits, delay schedules, or fail. No virality, daily uptime, monetization, or earnings are guaranteed.

## What one run creates
- English long-form episode and English Short
- Hindi long-form episode and Hindi Short
- MP4 files, thumbnail JPGs, JSON metadata, and a trend report in `output/`
- Publishing is OFF by default. A manual dry run renders files only.

## Android setup: upload project
1. Extract this ZIP. Upload the **contents** of this folder to the root of a public GitHub repository named `kids-rhyme-autopilot`.
2. Ensure `.github/workflows/daily.yml` is at exactly that path in the repository root.
3. In GitHub, open **Settings → Actions → General → Workflow permissions** and allow read/write permissions (needed only to save the small theme rotation state). Or remove the state-commit workflow step and keep read-only permissions.
4. Open **Actions → Kids Rhyme Autopilot → Run workflow**. Keep `dry_run=true` for the first run.
5. Download the workflow artifact and inspect all four outputs before enabling publishing.

## Google / YouTube setup (only when ready)
1. In Google Cloud Console create a project. Enable **YouTube Data API v3** and **YouTube Analytics API**. Do not enable billing or add a payment method.
2. Create an API key for trend search; store it as GitHub Actions secret `YOUTUBE_API_KEY`. Restrict the key to YouTube Data API v3 where possible.
3. Configure Google Auth Platform for the owner account. Use a suitable personal-use OAuth configuration; add the owner's Google account as a test user if required by Google's current consent flow. Create an OAuth **Desktop app** client and download its JSON.
4. On Android Termux, install Python and dependencies (`pkg install python clang libffi openssl -y`, then `pip install -r requirements.txt`). Run `python tools/authorize_youtube.py /path/to/client_secret.json`. Follow the browser login and local redirect. If localhost redirect fails on Android, complete authorization on a trusted computer instead.
5. Add the printed values as GitHub Actions secrets: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`. Never paste them into chat or commit them.
6. Keep repository variable `ENABLE_PUBLISH` set to `false` until test videos and OAuth are verified.
7. First set `privacy_status: private` in `config.yaml`. Only after reviewing uploads, change to `public` and set repository variable `ENABLE_PUBLISH=true` to permit scheduled uploads. This will upload four videos per daily run. Manual runs with `dry_run=true` remain non-publishing.

## Workflow
- Scheduled daily at 07:00 India time (GitHub may delay scheduled starts).
- Uses a small set of safe themes and official YouTube search results when an API key is available. Trend lookup is a heuristic, not a complete trend-ranking model.
- Theme and visual style rotate between runs. State is stored in `state/state.json` and committed by the workflow.
- The generated English/Hindi lines are original template-based text, not copied from searched videos.
- The YouTube upload is private by default. No upload occurs unless `ENABLE_PUBLISH=true`, OAuth secrets exist, and the run is not a dry run.

## Configuration
Edit `config.yaml` to change languages, formats, durations, dimensions, theme query, region, and default privacy. `made_for_kids: true` is a channel/content declaration; confirm it is appropriate for every upload. You are responsible for legal compliance, child-directed content settings, and reviewing all generated content.

## Local requirements
Python 3.11+, FFmpeg with libass subtitles, `espeak-ng`, Noto/DejaVu fonts; Blender is optional and used for a 3D still-scene illustration. Run:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests
python -m src.main --dry-run --force-theme animals
```

## Privacy and safety
- Public repository source is visible. Store credentials only in GitHub Actions Secrets.
- Do not commit OAuth client JSON, API keys, refresh tokens, or passwords.
- Review outputs before public publishing. Avoid using copyrighted characters, lyrics, recordings, or imitating a specific artist/channel.
- GitHub-hosted runner availability, free quotas, YouTube API quota, and third-party voice behavior are outside this project's control.
