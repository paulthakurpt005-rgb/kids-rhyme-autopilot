# Kids Rhyme Autopilot — rebuild workspace

This is a development workspace, **not a finished or production-ready children's video system**. The current renderer uses primitive procedural mascots and limited repeated motion; audio is eSpeak spoken narration over a basic synthesized tone pattern. It does not yet produce a proper sung nursery-rhyme performance. Do not publish its output.

## Cost and privacy constraints
- No paid APIs, subscriptions, trials, credit card, or cloud billing are part of the design.
- Trend research combines optional public YouTube metadata search with Google's public Trending Now RSS feed for the configured country. Neither requires a Google Cloud project, YouTube Data API key, cookies, or payment details.
- Niche discovery also queries Google's public News RSS in English and Hindi. This is editorial/news coverage context only; it is never treated as YouTube views, viral-video velocity, or proof of audience demand.
- YouTube's anti-bot challenge may block automated public search. A circuit breaker now stops the remaining keyword requests as soon as a bot challenge or rate limit is detected, instead of repeatedly probing from the same runner IP. We do not bypass it with login cookies, proxy rotation, or account credentials.
- Google Trends RSS reports general Google Search trends, not YouTube view counts. Generic topics are context only; they are never presented as nursery-rhyme trends unless their titles/headlines explicitly match children's-content terms.
- Production and public uploads remain disabled. `production_approved` is false and `publish_enabled` is false.

## Trend research report
The report includes per-source status, errors, number of YouTube videos analyzed, Google Trends context, nursery-rhyme-relevant RSS items, channel/format summaries, and confidence. If no relevant evidence exists, the theme is labelled as rotation-only with no trend confidence. A fallback is never represented as a trend.

## Production readiness gates
A technically valid MP4 is not necessarily a good children's song. A production candidate must pass independent gates:
1. **Song/audio:** genuinely sung, intelligible English/Hindi vocals; original catchy melody; clear beat; child-friendly arrangement; no metallic spoken TTS masquerading as singing.
2. **3D visuals:** expressive licensed characters, varied story-driven scenes, interaction, facial expressions, lip-sync and purposeful movement.
3. **Creative quality:** original age-appropriate lyrics and story, memorable refrain and natural language.
4. **Technical quality:** correct dimensions, frame rate, audio/video sync, no black/frozen frames, clipping, missing audio or corrupted output.
5. **Child safety:** age-appropriate themes and actions, Made for Kids declaration where applicable, and human review before first public release.
6. **Channel packaging:** accurate titles/descriptions, original thumbnails, language-specific metadata and coherent playlists.

The current technical gate does not establish musical, artistic, child-safety, or audience-retention quality. Analytics code can parse YouTube Analytics reports, but live collection requires valid channel OAuth and has not been verified.

## Current workflow
GitHub Actions is manual research-and-tests-only. It does not render a video or upload to YouTube. Publishing is disabled in both configuration and workflow. Do not re-enable daily automation until the music, animation, creative, analytics, and safety gates are implemented and validated.

## Local tests
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```
Trend tests use fake providers and do not require credentials. Passing unit tests do not prove that live external feeds will always be available.

## Zero-cost constraints
Open-source software removes licence fees, not compute requirements. High-quality singing synthesis and detailed 3D animation may exceed free GitHub-hosted runner limits. Do not silently add a paid API, trial, billing account, or lower-quality fallback.
