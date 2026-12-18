# Kids Rhyme Autopilot — 3D rebuild

This branch is a development rebuild. The current tested capability is a basic procedural 3D animation pipeline. It is **not yet a finished nursery-rhyme production system**: vocals are synthesized speech rather than singing, music is a simple synthesized accompaniment, lyrics use templates, and character animation/scenes are basic.

## Nursery-rhyme trend research

When the optional GitHub Actions secret `YOUTUBE_API_KEY` is configured, `src/research.py` searches public YouTube video metadata using three focused queries:
- Nursery rhymes and kids songs (English)
- Preschool songs and nursery rhymes (English)
- Hindi balgeet and children's songs (Hindi)

It searches recent uploads within `project.trend_lookback_days` (currently 7 days), with India as the default region. It then fetches public video statistics and duration, filters out very short and unusually long results, and ranks the remaining videos using views per day plus a modest engagement signal (likes and comments relative to views). Titles and descriptions are grouped into the six supported creative themes: animals, space, weather, numbers, vehicles and nature.

The chosen theme and a research report are saved to `output/trend_report.json`. The report includes analyzed video titles/channels, published dates, duration, views, likes, comments, views per day, engagement rate, trend score, and theme-level aggregates. This is a lightweight signal from YouTube search results, **not** a complete market-research or virality prediction system. It does not download, copy, or reuse competitors' videos, lyrics, audio, or thumbnails.

YouTube Data API search requests use quota. The three standard searches use approximately 300 quota units per production run, plus inexpensive video-detail lookups. If the API key is missing or the API request fails, the pipeline safely falls back to rotating themes; it does not pretend that live trend research occurred.

### Configure the trend search
1. Open the GitHub repository **Settings → Secrets and variables → Actions**.
2. Add a repository secret named `YOUTUBE_API_KEY` containing a YouTube Data API v3 key.
3. Restrict the key to YouTube Data API v3 where possible. Do not put the key in source code or chat.
4. Adjust `project.region`, `project.trend_query`, and `project.trend_lookback_days` in `config.yaml` if required.

## Current pipeline status

- Real Blender-generated 3D MP4 animation: basic characters, bouncing, waving and moving objects.
- English/Hindi lyric generation: fixed templates with limited variation.
- Audio: eSpeak-NG speech plus simple synthesized tones; not sung vocals.
- FFmpeg assembly: combines the animation, audio and subtitles.
- Technical quality gate: checks streams, duration, dimensions, frame rate and sampled frame changes.
- Trend research: implemented as described above; live results require the API secret.
- Daily production is paused. GitHub Actions is manual preview-only.
- YouTube publishing is hard-disabled in the workflow. No public uploads are enabled.

## Run tests locally

With Python 3.11 and project dependencies installed:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The trend-research tests use a fake YouTube client; they do not require an API key or consume quota.

## Safety and copyright

Use public metadata only for trend analysis. Do not copy other creators' lyrics, recordings, characters, thumbnails, or footage. Review all generated content before any future upload. Keep publishing disabled until the owner explicitly approves a later publishing setup. No virality, earnings, or uninterrupted free service is guaranteed.
