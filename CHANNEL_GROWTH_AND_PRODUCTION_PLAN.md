# Channel growth and production plan

The first priority is a repeatable, genuinely good nursery-rhyme format—not the four-video daily target.

## Content direction
- Build a recognizable original character world and consistent art direction.
- Keep English and Hindi versions as distinct, carefully localized songs; do not machine-translate lyrics word-for-word if the result is unnatural.
- Use public trend research to discover themes, song structures, audience discussions and packaging patterns. Treat indexed pages, news and social discussion as weak context, not as view counts or child retention evidence.
- Test hooks, chorus length, tempo, character combinations, scene changes and thumbnail composition in controlled batches.
- Keep concepts original. Do not copy competitor characters, lyrics, music, scenes or thumbnails.

## Production quality gates
1. Full song with natural sung vocals and prominent, balanced children's music.
2. Memorable original melody and easy-to-sing lyrics with clear English/Hindi pronunciation.
3. Expressive licensed 3D characters, facial acting, clear gestures, choreography, props and multiple story-driven environments.
4. Accurate lyric timing, audio/video synchronization and technical integrity.
5. Age-appropriate content, safe actions and human review.
6. Strong thumbnail, accurate title/description, language labels and organized playlists.
7. Analytics-based learning from impressions, click-through rate, average view duration, retention and subscriber conversion where Studio exposes the metrics.

A technical MP4 render does not pass the creative or safety gates automatically.

## Current operational state
- Research and tests run in GitHub Actions.
- Audio generation is blocked until a real full-song backend is validated.
- Existing Blender mascots are procedural primitives and are not approved for production.
- Song-vs-speech evaluation is present, including optional local CLAP. Its classifier scores still need calibration on genuine nursery-rhyme examples.
- Analytics has not been validated against live channel data.
- Public publishing and scheduled automation are disabled.

## Next owner action
Follow [SETUP_CHECKLIST.md](SETUP_CHECKLIST.md): make one English and one Hindi test song using ACE-Step 1.5 XL on the official hosted interface, then share both MP3 files for review. This is a one-off manual test, not the future automation engine.

## Engineering sequence
1. Validate the sample audio and rights.
2. Benchmark self-hosted ACE-Step CPU inference without using a hosted paid API.
3. Integrate the local full-song engine only if it is reliable and fits the zero-cost compute constraints.
4. Replace the basic mascots with high-quality rigged 3D assets and build a real scene/animation system.
5. Validate full English/Hindi Shorts and long videos, then measure render cost and GitHub Actions runtime.
6. Build the analytics feedback loop.
7. Only then consider scheduled private previews. Public releases stay off until explicit approval.

See [REBUILD_STATUS.md](REBUILD_STATUS.md) for verified implementation state and [AUDIO_MODEL_FEASIBILITY.md](AUDIO_MODEL_FEASIBILITY.md) for the model decision.
