# Rebuild status — quality-first 3D nursery-rhyme system

Last checked: 2026-12-19

## Safety and workflow state
- Work remains on `rebuild/3d-only-quality-gates`; do not merge to `main`.
- Public publishing: disabled.
- Production approval: disabled.
- Scheduled automation: disabled.
- GitHub Actions performs tests, setup preflight and research only.
- No paid service, trial, credit card, API balance or cloud billing is part of the setup.

## Verified as implemented
- English/Hindi creative briefs, original concept templates, story beats, editing/music directions and recent-character rotation.
- Public trend research using YouTube metadata where accessible, Google Trends RSS, Google News, Bing News, Reddit public RSS, Bluesky public posts and indexed public pages. The quality and availability of these sources varies; generic trends, indexed pages and news are not treated as nursery-rhyme view or watch-time metrics.
- Legacy eSpeak/tone generation has been retired; the audio entry point raises an explicit error rather than creating spoken narration and pretending it is a song.
- Signal-based song checks inspect pitch movement, voice presence, note transitions, pulse, clipping, levels and vocal/instrumental stems.
- A local LAION CLAP zero-shot audio judge compares song-like audio with speech, voice-over and instrumental-only candidates. It is optional, runs locally, and is not a calibrated or human-quality certifier.
- The main pipeline invokes the local model judge before attempting Blender rendering. Rendering is blocked unless the code contains an approved full-song backend.
- A preflight command reports missing runtime dependencies and production blockers. The workflow uploads the report with the trend report.
- Unit tests include song-vs-speech screening and the production safety gates.

## Not production-ready
- **Music generation:** no approved full-song backend is integrated. The Scylla's Band prototype was rejected and is not a production engine. ACE-Step 1.5 is the current candidate to validate; its free hosted UI is only for a one-time sample, not unattended automation. A local CPU deployment has not been benchmarked on the GitHub runner.
- **Song evaluation:** CLAP uses relative similarity scores. The margin threshold is a heuristic; it needs real examples and tuning. It cannot guarantee human-sounding vocals, good lyrics, catchy melodies, child appeal or correct pronunciation. Human listening remains mandatory.
- **3D animation:** current Blender output consists of primitive procedural mascots and repeated movement. It is a technical prototype, not the quality of animation required for children.
- **Trend signal quality:** public YouTube search can return anti-bot challenges; Reddit and Bluesky may be rate-limited. A successful workflow can still report limited or no niche evidence.
- **Analytics:** code exists for YouTube Analytics, but live credentials and actual metrics collection have not been validated.
- **Publishing:** uploader code exists, but OAuth has not been configured and publishing must remain off.

## Current owner action
Read [SETUP_CHECKLIST.md](SETUP_CHECKLIST.md). Use the official ACE-Step 1.5 XL browser interface to create one English and one Hindi test song, then attach both MP3s in this conversation for listening review. Select ACE-Step 1.5 XL specifically; no payment details or paid API are required. This confirms music quality only, not unattended automation.

## Next engineering sequence
1. Benchmark local ACE-Step CPU inference and its runtime/memory on a free runner; do not assume the browser website can be automated.
2. Integrate only if it works without paid APIs and produces acceptable English/Hindi songs.
3. Replace primitive Blender characters with properly licensed rigged models, expressive facial/body animation, varied scene choreography, props and lyric-synced acting.
4. Add visual, audio, creative, technical and child-safety review gates.
5. Validate repeated full-length and Short outputs, then test a private review workflow.
6. Only after quality and compute cost are proven should scheduling and channel analytics be considered.

A successful research workflow or passing unit test does not mean videos are being rendered, production-ready or uploaded.
