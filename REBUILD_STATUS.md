# Rebuild status — 3D-only quality gate

## Safety state
- This branch is a rebuild workspace; do not merge it into main until tests pass.
- Scheduled production is paused in this branch.
- Publishing is hard-disabled in this branch's workflow.
- Existing main branch has not been modified.

## Confirmed defects in the previous pipeline
- The Blender script rendered one PNG, not an animated sequence.
- The video renderer used a still image with zoom/pan.
- The audio generator synthesized spoken text with eSpeak, not sung vocals.
- Creative generation used fixed lyric templates and a six-theme rotation.
- The previous quality check only checked file size and duration.

## New fail-closed rule
A candidate is rejected unless its declared visual mode is exactly `3d-animated`, and it has valid audio/video streams, expected dimensions, matching audio/video duration, and at least 10 fps. The existing still-image renderer therefore cannot pass this gate.

## Remaining work before any publishing
1. Implement actual animated 3D character scenes and render sequences (not stills).
2. Replace spoken eSpeak output with a viable zero-recurring-cost singing approach, or explicitly accept a non-singing format.
3. Build meaningful creative originality and child-safety checks.
4. Add automated motion/audio/visual inspection and tests.
5. Run bilingual long/Short preview tests and manually inspect quality.
6. Keep public publishing disabled until the owner approves the results.


## Animation implementation in progress
- Blender now builds a 3D stage with four mascot characters, faces, ears, waving arms, body bounce/sway keyframes, and moving floating objects.
- Blender renders a real MP4 animation; FFmpeg then adds the soundtrack and timed lyrics.
- The pipeline has no 2D fallback.
- A smoke-test mode renders one 12-second English Short. GitHub Actions is configured to run this test on rebuild-branch commits, with uploads hard-disabled.
- The frame-motion gate samples the finished video and rejects insufficient frame changes.
- The smoke test has not yet been confirmed successful; inspect its Actions result before expanding to all four daily outputs.


## Nursery-rhyme trend research implemented
- Replaced title-keyword counting with focused YouTube discovery searches for English nursery rhymes, preschool songs, and Hindi balgeet.
- Fetches public video statistics and duration for search results; filters candidate lengths and ranks videos using views per day with a modest likes/comments engagement signal.
- Aggregates the evidence into the six supported themes and selects a theme from the strongest observed trend signal.
- Writes analyzed video metadata and theme aggregates to `output/trend_report.json`.
- Uses the optional `YOUTUBE_API_KEY` GitHub Actions secret. Without it, or if the API fails, it clearly reports fallback rotation rather than claiming live research.
- Added offline unit tests using a fake YouTube API client. The workflow runs unit tests before the render preview.
- Live trend research has not yet been verified against a real API key in Actions. The API key must be added as a repository secret for real searches.
