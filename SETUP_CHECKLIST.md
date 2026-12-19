# Owner setup checklist — Kids Rhyme Autopilot

Last verified: 2026-12-19

## Current state

The rebuild branch already has:
- bilingual creative briefs, story beats, character rotation and public trend research;
- research-only GitHub Actions with unit tests and a machine-readable preflight report;
- a retired eSpeak/tone fallback, so spoken narration cannot silently become a "nursery rhyme";
- a signal-based audio screen plus a local LAION CLAP model judge that compares full sung songs with speech, voice-over and instrumental-only audio;
- publishing disabled, production approval disabled, and no daily schedule.

It is **not** yet a working video-production system. The existing Blender scene is a procedural prototype with primitive mascots and repeated movement. The audio backend is deliberately unavailable until a full-song engine is integrated and validated. The CLAP evaluator has not yet been benchmarked on real nursery-rhyme tracks.

## What the owner should do now

Only one external check is needed at this stage: validate that the free ACE-Step 1.5 model can make an acceptable English and Hindi nursery-rhyme sample.

1. Open https://acemusic.ai/ace-step/ in your phone's browser and sign in to the free account. Do not enter payment details or start a subscription.
2. Complete the welcome flow, open **Create**, and use the model picker to select **ACE-Step v1.5 XL**. Verify the model name and displayed cost before generating. Do not choose ACE Music v1 or v1.1 Preview.
3. Choose **Custom** so you can enter your own lyrics and a music style. Start with a short test rather than a full 2.5-minute episode.
4. Generate the English sample below, listen to the complete result, and download the MP3. Then repeat with your own Hindi/Devanagari lyrics and download that MP3 too.
5. Attach both MP3 files directly in this conversation. Do not send login details, account cookies, passwords, API keys or tokens.

### English test lyrics

```text
[Verse 1]
Little bunny, tap your toes,
Wiggle ears and touch your nose.
Take one hop and turn around,
Make a happy dancing sound.

[Chorus]
Hop, hop, clap with me,
Spin around so happily.
Hop, hop, one, two, three,
Sing this little song with me.
```

### Music direction

```text
Original cheerful preschool nursery-rhyme song, around 112 BPM, bright major-key melody, natural clear lead vocals singing every lyric with lively melodic phrasing, catchy repetitive chorus, prominent playful ukulele, glockenspiel, marimba, hand claps, warm bass and light drums. Full, bright, balanced children's music mix; backing must be clearly audible, not buried under the singer. Friendly expressive performance, simple memorable melody. Sung vocals only: no spoken narration, no reading, no rap, no cinematic trailer sound.
```

For the Hindi test, use original Devanagari lyrics and request a Hindi sung lead vocal in the style field. Check that it actually sings the Hindi words clearly; do not count spoken Hindi as a pass.

## Why this website test is not the final automation

The ACE Music help page currently says ACE-Step v1.5 XL has free base generation, free MP3 downloads and commercial-use permission under its terms. The same instructions require an interactive sign-in and model selection. This is suitable for a one-time quality test, not for an unattended API workflow. Do not automate the website, scrape its endpoints or use its separately billed API.

The open-source ACE-Step project also provides a self-hosted API. Its CPU mode is documented, but performance, memory use and reliable song generation on the available GitHub runner have **not** been tested. The local engine is the candidate for unattended automation only after a manual CPU benchmark and output review. This Android phone cannot host the full local model and Blender pipeline.

## What happens after the sample review

The next build work is on the repository:
1. Benchmark a local ACE-Step CPU run with an exact pinned model and capture memory, runtime and audio output.
2. Integrate the local generator only if it runs within the zero-cost compute limits and passes both language tests. Keep the browser service out of the unattended pipeline.
3. Replace the procedural sphere-like Blender mascots with properly licensed rigged characters, expressive animation, scene changes and lyric-synced acting.
4. Test the full English/Hindi long/short pipeline and keep rejected outputs private.
5. Add a controlled review and analytics loop. Only after repeated good samples should scheduled jobs be considered.

## Do not do these things

- Do not enable `publish_enabled` or `production_approved`.
- Do not add a payment card, paid API, credit balance, trial or cloud billing.
- Do not paste a token or secret into chat or commit it to GitHub.
- Do not merge this branch into `main`.
- Do not accept a spoken voice-over, weak backing music, primitive placeholder animation or a technically valid MP4 as a finished video.

## What a green setup report means

The preflight report only checks configuration and available software. It does not approve audio, visuals, child suitability, audience appeal or publishing. A green research workflow means research and tests ran; it does not mean videos are being produced.
