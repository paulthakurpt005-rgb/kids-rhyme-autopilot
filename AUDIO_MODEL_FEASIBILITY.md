# Singing model feasibility review

This review prevents us from choosing a model that sounds poor, cannot run on the free runner, lacks Hindi, or has a licence that blocks a monetized YouTube channel.

## Candidates investigated

| Candidate | What it can do | Main blocker for this channel |
|---|---|---|
| [SoulX-Singer GGUF](https://huggingface.co/audio-cpp/SoulX-Singer-GGUF) | Offline singing synthesis/conversion; Apache-2.0 GGUF distribution; English, Mandarin and Cantonese are listed | Hindi is not listed. Hardware/runtime and quality on a free CPU-only GitHub runner are not yet verified. |
| [VocalRender](https://github.com/pymaster17/VocalRender) | Score-conditioned singing from lyrics, pitch, note values and tempo | Published checkpoint is primarily Mandarin, requires a CUDA GPU and roughly 9.5 GB per checkpoint; the Hugging Face checkpoint is CC BY-NC-SA 4.0, unsuitable for a commercial/monetized channel without a separate licence. |
| [DiffSinger / OpenUtau](https://github.com/MoonInTheRiver/DiffSinger) | Open-source singing-synthesis framework; OpenUtau supports DiffSinger and CPU rendering | The framework is not a ready-made bilingual commercial voice. Voicebank language support and licence must be checked individually; training a new voicebank requires recordings, labelling and GPU training. |

## Decision

Do not integrate any candidate as the production singer yet. There is not enough evidence for one verified, zero-cost, commercially usable, good-quality model that supports both English and Hindi and fits the available GitHub Actions hardware.

A future model must pass all of these before adoption:
1. Licence permits commercial YouTube use and generated-output monetization.
2. Clear English and Hindi singing, with correct pronunciation and natural syllable timing.
3. No required paid API, subscription, trial, billing account or payment card.
4. Runtime, model size and memory fit the available runner and free Actions minutes.
5. Reproducible offline inference with pinned model revisions and checksums.
6. Original melody and accompaniment can be created and mixed legally.
7. Human listening review confirms that the result sounds like a children's song, not spoken TTS.

## Accompaniment

Singing synthesis alone is not a complete song. Production also needs a separate original arrangement: melody, chord progression, bass, drums/percussion, bright melodic instruments, fills, transitions, intro/outro and sound effects. The arrangement must be generated or composed, not copied from trending songs.

## Current restriction

The project config keeps `require_sung_vocals: true`, `production_approved: false` and `publish_enabled: false`. Normal production is blocked while the current audio engine is eSpeak spoken narration. The 12-second smoke test is only a renderer diagnostic and must never be published.
