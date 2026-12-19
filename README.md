# Kids Rhyme Autopilot — rebuild workspace

**Start here:** [SETUP_CHECKLIST.md](SETUP_CHECKLIST.md) explains the one-time owner action and the remaining blockers.

This branch is a development workspace, **not a finished or production-ready children's video system**. It currently supports creative briefs, public trend research, tests and setup preflight reporting. The old eSpeak/tone audio path has been retired. No render is allowed until an approved full-song engine is integrated. The current Blender scene is still a primitive procedural prototype and is not approved for publishing.

## Safety and cost rules
- Public publishing is disabled in both config and workflow. Production approval is false.
- The workflow is manual research-and-tests only; it is not scheduled.
- No paid API, subscription, trial, credit card, Google Cloud billing or payment details are required or requested.
- Do not merge this branch into `main` or enable publishing until the quality gates are genuinely passed.

## What currently works
- English and Hindi creative briefs with story concepts, character rotation, story beats and editing/music directions.
- Public trend research through available public feeds. YouTube anti-bot blocks, social feed outages and search-index results are reported honestly; they are not converted into fake view metrics.
- Unit tests for creative rotation, research parsing, configuration and audio checks.
- A machine-readable preflight report from `python -m src.preflight`.
- A signal-based song screen and an optional local LAION CLAP model that compares full sung-song descriptions against speech, voice-over and instrumental-only descriptions.

## What is not ready
1. **Music:** no full-song engine has been integrated into the production pipeline. Install the optional local model judge with `pip install -r requirements-song-understanding.txt` only when a computer is available; it evaluates audio but does not generate it. Its CLAP scores are relative and need calibration on real nursery-rhyme samples.
2. **3D animation:** the existing Blender renderer uses simple procedural mascots and repeated movement. It needs real rigged characters, facial acting, props, varied story scenes and lyric-synced movement.
3. **Quality approval:** the automated checks cannot establish natural-sounding singing, catchiness, child appeal, child safety or strong storytelling. Complete human review remains required.
4. **Analytics and channel operations:** live YouTube Analytics is not verified. Do not configure upload credentials or enable uploads at this stage.

## Workflows
- `.github/workflows/daily.yml`: runs tests, a setup preflight and research only. The report artifact contains `trend_report.json` and `preflight.json`.
- `.github/workflows/audio-singing-test.yml`: runs audio safety/song quality tests only. It does not generate a weak demo track or publish anything.

## Useful local commands
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.preflight --json output/preflight.json
python -m src.main --research-only
```

The optional model-based audio judge requires its separate file:
```bash
pip install -r requirements-song-understanding.txt
python -m src.song_understanding path/to/test.mp3 --json output/song-understanding.json
```

A passing preflight or test suite is not a production approval. Read [REBUILD_STATUS.md](REBUILD_STATUS.md) for the verified state and [SETUP_CHECKLIST.md](SETUP_CHECKLIST.md) for the next owner action.
