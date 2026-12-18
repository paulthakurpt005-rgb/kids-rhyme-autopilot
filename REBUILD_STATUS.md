# Rebuild status — quality-first 3D nursery-rhyme system

## Safety state
- Work remains on `rebuild/3d-only-quality-gates`; do not merge to main yet.
- Scheduled production is paused; workflow is manual preview-only.
- Public publishing is disabled in the workflow and config.
- `production_approved: false`; `publish_enabled: false`.
- No Google Cloud project, API key, billing, payment details, or paid service is required or requested.

## Verified capability vs prototype
- Blender creates a real animated MP4, but current characters are primitive procedural mascots with simple repeated bounce/wave motion.
- Audio currently uses eSpeak spoken narration and a basic synthesized tone pattern. It is not a sung nursery-rhyme performance.
- Lyrics are template-based and are not yet strong original song-writing.
- Current technical quality checks inspect streams, duration, dimensions, frame rate and frame changes. They do not assess musicality, vocal quality, storytelling, child appeal, child safety, or retention.
- The yt-dlp trend search groups sampled results by theme, competitor channel and short/long format. It has offline fake-extractor tests. Live YouTube extraction has not yet been confirmed and may be rate-limited or blocked.
- Channel analytics parsing now includes watch time, average view duration/percentage, likes, comments, shares and subscriber changes; live collection still requires valid YouTube channel OAuth and has not been verified.
- A prior 12-second smoke render proved only that Blender/FFmpeg can produce an animated MP4; it was not a quality approval. Further renderer previews are paused until the animation system is replaced.

## Immediate guardrails
- 3D-only is enforced in config; no 2D fallback is allowed.
- The manual Actions workflow now runs unit tests and trend research only; it deliberately does not render another low-quality placeholder video.
- Do not run four-output production or public uploads until proper sung vocals, music arrangement, expressive animation and content-quality gates exist.
- No daily schedule until resource usage and output quality have been validated.

## Required build sequence
1. **Trend intelligence:** reliable multi-query public discovery; competitor/channel grouping; topic velocity; outlier-resistant scoring; format/language segmentation; thumbnail/title pattern notes; transparent source coverage and failure reporting.
2. **Creative director:** original briefs, hooks, sing-along structure, age-appropriate lyrics, melody/rhythm plans, scene-by-scene action plans, variation and originality checks.
3. **Music and vocals:** evaluate genuinely open-source local singing synthesis and accompaniment tools; support English and Hindi only if each language is actually supported. Benchmark memory, runtime, voice quality and licensing before adoption. No spoken TTS fallback.
4. **3D animation:** replace primitive-only mascots with licensed rigged characters/creatures; add facial controls, mouth shapes, blinking, body acting, locomotion, dances, props, sets, camera coverage and scene changes. Synchronize acting to song sections and lyric timing.
5. **Quality assurance:** separate technical, audio, visual, creative, safety and metadata gates. Fail closed on any missing required check.
6. **Channel operations:** generate title/description/tags/thumbnail/playlist metadata; keep English and Hindi organized; add safe review queue and private-only previews.
7. **Learning loop:** analyze channel-level and video-level Studio metrics, normalize for age and format, compare experiments, and update future creative briefs. Do not claim retention data if unavailable.
8. **Scale test:** measure full render time, memory, storage, GitHub Actions quota and four-output feasibility before considering daily automation.

## Channel growth practices
- Establish consistent original character/brand identity and distinct language playlists.
- Test hooks, song structures, themes, duration, thumbnail composition and title phrasing in controlled batches.
- Evaluate impressions, click-through rate, average view duration, retention, returning viewers and subscribers gained when available.
- Never copy competitor expression; use public metadata only for research.
- Prioritize quality over the four-video daily target. A rejected candidate is better than a weak upload.

## Cost reality
Open-source tools may have zero licence cost, but model inference and 3D rendering still consume compute. Free GitHub Actions runners may not be sufficient for high-quality singing models or complex 3D rendering. Do not add paid services, billing, trials or card requirements. Report infeasibility honestly rather than silently downgrading quality.
