# Rebuild status — quality-first 3D nursery-rhyme system

## Safety state
- Work remains on `rebuild/3d-only-quality-gates`; do not merge to main yet.
- Scheduled production is paused; workflow is manual research-and-tests-only.
- Public publishing is disabled in the workflow and config.
- `production_approved: false`; `publish_enabled: false`.
- No Google Cloud project, API key, billing, payment details, or paid service is required or requested.

## Trend research status
- YouTube public search is attempted, but GitHub-hosted runners can be blocked by YouTube's anti-bot challenge. It is treated as an optional source, never bypassed with account cookies or proxy rotation.
- The YouTube search collector now has a circuit breaker: on a bot challenge, CAPTCHA, or HTTP 429 it stops further keyword requests immediately. This reduces repeated requests from an already-blocked runner; it does not evade the block.
- Google News RSS now searches English and Hindi nursery-rhyme/preschool phrases. Matching stories are stored as low-confidence editorial context only, never as YouTube view counts or viral-performance evidence. A news-only theme choice is explicitly labelled as such.
- A second no-key source reads Google's public Trending Now RSS for India. This gives broad Google Search trends, not YouTube video statistics or nursery-rhyme-specific demand by default.
- RSS items are explicitly classified for nursery-rhyme relevance. General trending topics are context only and must not be used to claim that a nursery-rhyme theme is trending.
- If YouTube is blocked and Google RSS has no relevant children's-content terms, the chosen theme is labelled as rotation, confidence is none, and source coverage/errors are included in the report.
- The report never labels a fallback theme as a trend. Routine research diagnostics record source failures without treating an external outage as a unit-test/code failure; strict `--require-live-research` remains an opt-in gate only.

## Expanded trend and creative systems
- Research adapters now include YouTube public metadata (subject to bot blocking), Google Trends RSS, Google News RSS, Bing News RSS, Reddit public-search RSS, and public Bluesky post search with public engagement counts where exposed, and Bing-indexed discovery of public YouTube channel pages/TikTok/Instagram pages when indexed.
- Reddit is only a public discussion signal; Bing/Google News are editorial context. None is treated as YouTube performance or children's audience analytics.
- TikTok and Instagram remain explicitly unavailable without a compliant public data source or authorized access. No login scraping or anti-bot evasion is used.
- YouTube CAPTCHA/bot challenge/429 stops further YouTube search attempts in that run.
- Creative brief generation now provides a premise, unique signature, three character candidates, story beats, shot/editing direction, music and sound-design direction. Recent character choices are rotated using the existing state file.
- Cross-run no-repeat guarantees require retaining a small novelty history. Fresh stateless GitHub runners do not retain local state automatically.
 
## Verified capability vs prototype
- Blender creates a real animated MP4, but current characters are primitive procedural mascots with simple repeated bounce/wave motion.
- Audio currently uses eSpeak spoken narration and a basic synthesized tone pattern. It is not a sung nursery-rhyme performance.
- Lyrics are template-based and are not yet strong original song-writing.
- Current technical quality checks inspect streams, duration, dimensions, frame rate and frame changes. They do not assess musicality, vocal quality, storytelling, child appeal, child safety, or retention.
- Channel analytics parsing includes watch time, average view duration/percentage, likes, comments, shares and subscriber changes; live collection still requires valid channel OAuth and has not been verified.

## Immediate guardrails
- 3D-only is enforced in config; no 2D fallback is allowed.
- The manual Actions workflow runs unit tests and trend research only; it deliberately does not render another low-quality placeholder video.
- Do not run four-output production or public uploads until proper sung vocals, music arrangement, expressive animation and content-quality gates exist.
- No daily schedule until resource usage and output quality have been validated.

## Required build sequence
1. **Trend intelligence:** add verified, stable video discovery without bot-check bypass; track topic velocity, channel and format coverage, and source confidence.
2. **Creative director:** original briefs, hooks, sing-along structure, age-appropriate lyrics, melody/rhythm plans, scene-by-scene action plans, variation and originality checks.
3. **Music and vocals:** approve only genuinely open-source singing synthesis with commercial-use rights, clear English and Hindi, and runtime that fits free compute. No spoken TTS fallback.
4. **3D animation:** replace primitive-only mascots with licensed rigged characters/creatures; add facial controls, mouth shapes, blinking, body acting, locomotion, dances, props, sets, camera coverage and scene changes.
5. **Quality assurance:** separate technical, audio, visual, creative, safety and metadata gates. Fail closed on any missing required check.
6. **Channel operations:** generate title/description/tags/thumbnail/playlist metadata; keep English and Hindi organized; private-only previews until manual approval.
7. **Learning loop:** analyze Studio metrics where OAuth exposes them, normalize by video age and format, and update creative briefs.
8. **Scale test:** measure render time, memory, storage, GitHub Actions quota and four-output feasibility before considering daily automation.

## Cost reality
Open-source software may have zero licence cost, but model inference and 3D rendering still consume compute. Free GitHub Actions runners may not be sufficient for high-quality singing models or complex 3D animation. Do not solve this by adding paid services, billing, trials, cards, or quality-downgrading fallbacks.
