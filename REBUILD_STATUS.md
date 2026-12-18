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
