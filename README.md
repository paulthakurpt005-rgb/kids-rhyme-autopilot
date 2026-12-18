# Kids Rhyme Autopilot — rebuild workspace

This is a development workspace, **not a finished or production-ready children's video system**. The current renderer is a technical prototype: primitive procedural characters, limited repeated motion, template lyrics, and eSpeak spoken narration over a basic synthesized tone pattern. It does not yet produce a proper nursery-rhyme song with sung vocals and a professional musical arrangement. Do not publish its output.

## Cost and privacy constraints
- No paid APIs, subscriptions, trials, credit card, or cloud billing are part of the design.
- Trend discovery uses the open-source `yt-dlp` package to query public YouTube search results. No Google Cloud project or YouTube Data API key is required.
- Public search extraction can be blocked, rate-limited, or return incomplete metadata. The report must show an error/fallback rather than inventing trend evidence.
- Trend research reads metadata only; it must not download or reuse other channels' videos, music, lyrics, thumbnails, or characters.
- Production and public uploads remain disabled. `production_approved` is false and `publish_enabled` is false.

## Trend research: current scope
`src/research.py` searches English nursery-rhyme, preschool-song, and Hindi balgeet queries with yt-dlp. It collects whatever public metadata YouTube exposes (title, channel, upload date, duration, views, likes and comments), estimates views/day and engagement, classifies broad themes, and writes `output/trend_report.json`.

This is a **discovery prototype**. It now groups sampled results by channel and by short/long format, but it does not yet inspect thumbnail imagery, measure competitors' audience retention, discover a channel's full catalogue, identify recommendation traffic, or predict virality. Search results are not a representative sample of all YouTube. Missing metadata must be treated as missing, not zero-quality evidence.

## Production readiness gates
A technically valid MP4 is not necessarily a good children's song. A production candidate must eventually pass all of these independent gates:
1. **Song/audio:** genuinely sung, intelligible English/Hindi vocals; original catchy melody; clear beat; child-friendly arrangement with multiple musical parts; no metallic spoken TTS masquerading as singing; balanced loudness and clean mix.
2. **3D visuals:** original or properly licensed expressive characters; varied story-driven scenes; character interaction; facial expressions and mouth shapes synchronized to vocals; purposeful movement matching lyrics; no primitive-shape-only or repetitive-bounce output.
3. **Creative quality:** original age-appropriate lyrics and story; memorable refrain; natural language; no copied lyrics, melodies, characters, or visual identity.
4. **Technical quality:** correct aspect ratio, resolution, frame rate, audio/video sync, no black/frozen frames, clipping, missing audio, or corrupted output.
5. **Child safety and policy:** age-appropriate themes, safe actions, no frightening or manipulative material, correct Made for Kids declaration where applicable, and human review before any first public release.
6. **Channel packaging:** accurate searchable title/description, strong original thumbnail, language-specific metadata, coherent playlists, and no misleading claims or keyword stuffing.

The current technical gate does **not** establish musical, artistic, child-safety, or audience-retention quality. Channel analytics code now parses YouTube Analytics reports by returned column headers and includes watch time, average view duration/percentage, likes, comments, shares and subscriber changes. Collection is independently controlled by `analytics_enabled` (off by default) and requires valid channel OAuth secrets; it does not require a public upload.

## Channel growth system to build
- Separate English and Hindi content identities/playlists, with consistent naming and metadata.
- Maintain a content experiment ledger: concept, hook, song structure, duration, thumbnail treatment, language, and measured result.
- Compare like with like; use views together with impressions, click-through rate, average view duration, retention curves, returning viewers, and subscribers gained where YouTube Studio exposes them.
- Avoid declaring a trend from one viral outlier. Compare multiple channels/videos, upload age, format, language, and repeated topic signals.
- Generate original ideas from patterns and audience needs, never imitate a competitor's protected expression.
- Use a small number of repeatable original characters and recognizable visual branding, while varying scenes and stories.
- Build a review queue and reject weak candidates; do not automatically publish merely to meet a daily quota.

## Singing-model feasibility
See [AUDIO_MODEL_FEASIBILITY.md](AUDIO_MODEL_FEASIBILITY.md) for the candidates reviewed and why none has yet been approved for both English and Hindi commercial use on the available free compute.

## Current workflow
GitHub Actions is manual research-and-test-only. It runs unit tests and public trend discovery, then uploads the trend report. It does not render a video or upload to YouTube. This avoids producing another poor-quality placeholder video. Publishing is disabled in both configuration and workflow. Daily automation must not be re-enabled until the music, animation, creative, analytics, and safety gates are implemented and validated.

## Local tests
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```
Trend tests use a fake extractor and do not require credentials. A passing unit test does not prove that live YouTube search works; that needs a separate controlled Actions run.

## Zero-cost constraints and honest limitations
Open-source software can remove licence fees, but it does not remove compute requirements. High-quality singing synthesis and detailed 3D animation may exceed the CPU/RAM/time limits of free GitHub-hosted runners. Do not solve this by silently adding a paid API, trial, billing account, or lower-quality fallback. If a free model cannot run within available resources, stop and report the constraint.
