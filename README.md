# Kids Rhyme Autopilot — rebuild workspace

This is a development workspace, **not a finished or production-ready children's video system**. The current renderer uses primitive procedural mascots and limited repeated motion. The legacy eSpeak narration plus tone-pattern audio has been retired and the audio entry point now fails closed. No video render (including smoke tests) is allowed until a full-song engine produces natural sung vocals and a complete, prominent children's-music arrangement. Do not publish prototype output.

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
1. **Song/audio:** genuinely sung, intelligible English/Hindi vocals; original catchy melody; clear beat; child-friendly arrangement; no metallic spoken TTS masquerading as singing. The previous eSpeak/tone backend is disabled. Scylla's Band remains an isolated experiment, not an approved production engine.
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
Open-source software removes licence fees, not compute requirements. Full-song models such as HeartMuLa can generate vocals and accompaniment together, but its documented automated API requires a paid plan; its free website credits are not a documented unattended API. Local inference is GPU-oriented and has not been proven on the available runner. Do not silently add a paid API, trial, billing account, or lower-quality fallback. The pipeline stays blocked until a genuinely zero-cost and technically viable singer is validated.


## Expanded trend intelligence and creative novelty (rebuild branch)
- Public trend discovery now checks YouTube public video metadata when accessible, Google Trends RSS, Google News RSS (English/Hindi), Bing News RSS, Reddit public-search RSS discussions, public Bluesky posts (including likes/reposts/replies where exposed), and Bing-indexed discovery of public YouTube channel pages plus indexed TikTok/Instagram pages where available.
- Reddit is a public social-discussion signal, not a representative sample of parents or children. News coverage is an editorial signal. Neither is mislabelled as video views, watch time, or proof that a format is viral.
- TikTok and Instagram are reported as unavailable unless a compliant public source or authorized integration is configured; this build does not scrape logged-in feeds or bypass platform restrictions.
- YouTube anti-bot/CAPTCHA/429 response triggers a circuit breaker. No cookies, proxy rotation, fake browser identities, or anti-bot evasion.
- Creative briefs now include a concept premise, three named characters, story beats, camera/editing direction, music direction, sound-design direction, and a novelty signature. A recent-character ledger rotates character selection within a run and wherever local state persists.
- A run cannot guarantee never-repeating characters across fresh stateless GitHub-hosted runners unless a small novelty history is retained between runs. Current publishing remains disabled.
- Important: creative briefs and editing specifications are not yet a professional rendered video. The current Blender renderer, spoken TTS audio, and template lyrics remain unapproved; the new brief does not falsely mark those systems as fixed.


## Song-vs-audio quality judge

A WAV file existing, containing a voice, or having some background sound does not
make it a song. The `src/song_quality.py` gate measures voiced content, melodic
pitch movement, sustained notes, beat periodicity, clipping and audio level. If
separate vocal and instrumental stems are supplied, it also checks accompaniment
prominence and vocal balance. It classifies tracks as rejected/not-proven,
song-candidate-needs-human-review, or approved-song.

This is an objective screening layer, not an AI listener. It cannot reliably judge
whether a synthetic singer sounds human, whether the melody is catchy, whether
pronunciation is natural, or whether lyrics are suitable for children. Therefore
an objective pass is never sufficient: complete-track human listening approval is
mandatory before production. Missing backing stems also prevents approval.
