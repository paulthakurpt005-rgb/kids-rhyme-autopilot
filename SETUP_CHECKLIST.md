# Owner setup checklist — Kids Rhyme Autopilot

Last verified: 2026-12-20 (Kaggle free-compute route researched)

## Current state
- Owner has approved the generated English and Hindi ACE-Step v1.5 XL sample tracks for sound/creative quality.
- A self-hosted ACE-Step 1.5 REST API client is integrated (`src/acestep_client.py`), wired into `src/audio.py` and `src/main.py`.
- A pinned Kaggle GPU notebook is now in `kaggle/ace_step_setup.ipynb`. It installs the official model, starts the local API, and tests one English and one Hindi song.
- A manual GitHub Actions workflow can submit the notebook to a private Kaggle kernel and collect its MP3 outputs. It requires the user's Kaggle API credentials as GitHub repository secrets.
- Bilingual creative briefs, story beats, character rotation and public trend research are implemented.
- Research-only GitHub Actions include unit tests and a machine-readable preflight report.
- The eSpeak/tone fallback is retired, so spoken narration cannot silently become a "nursery rhyme".
- A signal-based audio screen and local LAION CLAP judge exist, but the evaluator has not been benchmarked/calibrated on approved nursery-rhyme tracks.
- Publishing and production approval remain disabled; no daily schedule is enabled.

## Remaining build work
1. Open the prepared notebook using the one-click Kaggle import link in kaggle/README.md. Turn on Internet and select a free GPU only.
2. Run all notebook cells. It checks the assigned GPU and disk, installs the pinned official ACE-Step source, starts the local REST API, and generates one English plus one Hindi sample.
3. Listen to both MP3s and review singing, vocal naturalness, accompaniment level and Hindi pronunciation. A successful API call is not approval.
4. For a later manual GitHub Actions run, add KAGGLE_USERNAME and KAGGLE_KEY as repository Actions secrets and run the manual Kaggle music benchmark workflow. It collects the MP3s as an artifact. No daily schedule is enabled.
5. Do not use separately billed APIs, payment details, trials or cloud billing.
4. Replace the procedural Blender mascots with properly licensed rigged characters, expressive animation, scene changes and lyric-synced acting.
5. Test the full English/Hindi long/short pipeline. Keep rejected outputs private.
6. Add controlled quality review and analytics. Only consider scheduled jobs after repeated good samples and verified free compute.

## Owner actions completed
- Opened the rebuild branch and setup checklist.
- Added the Kaggle import notebook, setup instructions, and a manual Actions workflow for future Kaggle runs.
- Generated and submitted two English sample tracks; owner said both were good.
- Generated and submitted two Hindi sample tracks; owner said the generations were good.

The user-approved English and Hindi hosted-site samples remain approved as creative references. The self-hosted Kaggle model is not yet tested; the next action is to run the new Kaggle notebook once and listen to its outputs. The 3D animation pipeline still needs a separate quality rebuild.

## Do not do these things
- Do not enable `publish_enabled` or `production_approved`.
- Do not add a payment card, paid API, credit balance, trial or cloud billing.
- Do not paste a token or secret into chat or commit it to GitHub.
- Do not merge this branch into `main`.
- Do not accept spoken voice-over, weak backing music, primitive placeholder animation or a technically valid MP4 as a finished video.

## What a green setup report means
The preflight report only checks configuration and available software. It does not approve audio, visuals, child suitability, audience appeal or publishing. A green research workflow means research and tests ran; it does not mean videos are being produced.
