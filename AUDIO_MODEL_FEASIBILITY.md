# Audio engine feasibility — current decision

Last reviewed: 2026-12-19

## Candidate: ACE-Step 1.5

Official resources:
- Project: https://github.com/ACE-Music/ACE-Step-1.5
- Install guide: https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/INSTALL.md
- API guide: https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/API.md
- Model family: https://huggingface.co/ACE-Step

ACE-Step 1.5 is the strongest candidate found for full-song generation: it accepts lyrics plus a style description and creates complete music audio. The official project supports multiple languages and documents CPU inference, but warns CPU performance is significantly slower. It needs roughly 10 GB of disk for core models; a GPU is recommended. The local API is a self-hosted process, not a hosted free inference endpoint.

**Decision:** do not enable it in the production pipeline until a manual local CPU benchmark confirms installability, memory, runtime, quality and licensing for the exact model revision.

## Free one-time sample route

The official ACE Music web interface currently offers ACE-Step v1.5 XL generation without base generation credits and free MP3 downloads. It states commercial use is permitted for that specific model on Free and paid plans. Sign-in and manual model selection are required. The user must choose **ACE-Step v1.5 XL**, not ACE Music v1 or v1.1 Preview.

This hosted page is useful to validate English and Hindi sound quality once. It is not a documented unattended API. The separately offered ACE Music API is a paid-balance service, so it is excluded. Website automation, endpoint scraping and attempts to evade service limits are also excluded.

## Song-versus-speech judge

The repo includes two complementary checks:
1. A lightweight signal screen measures melodic pitch movement, voiced content, note transitions, beat periodicity, clipping and audio levels.
2. The optional local LAION `larger_clap_music_and_speech` zero-shot audio/text model compares descriptions for a sung song with backing, spoken lyrics, voice-over over music, instrumental-only audio and unaccompanied singing.

The CLAP model uses local CPU inference; no hosted inference API is configured. Its scores are relative similarities, not calibrated probabilities. The current margin is a heuristic and needs real nursery-rhyme examples. It cannot certify human-sounding vocals, natural pronunciation, catchy melody, child appeal or lyric suitability. Complete-track human listening is mandatory.

To install the optional evaluator dependencies on a computer:
```bash
pip install -r requirements-song-understanding.txt
python -m src.song_understanding path/to/test.mp3 --json output/song-understanding.json
```

## Rejected / not production-approved candidates

| Candidate | Reason |
|---|---|
| Scylla's Band v4 | English-only prototype sounded like reading lyrics rather than natural singing; user rejected it. |
| SoulX-Singer | Singing synthesis/conversion candidate; Hindi support and complete backing arrangement not verified. |
| VocalRender | Checkpoint language, GPU needs and non-commercial model licence make it unsuitable for this channel. |
| DiffSinger / OpenUtau | Framework is not a ready-to-use, bilingual, commercial voicebank; voicebank licensing and language coverage vary. |

## Production gate

No engine is approved until all are true:
- English and Hindi produce clearly sung, natural vocals with intelligible words.
- A full, bright children's-music arrangement is clearly audible.
- The exact model, weights, dependencies and output rights are documented.
- No paid API, credit balance, trial, subscription, card or cloud billing is required.
- Local inference fits the zero-cost compute environment with predictable time/memory use.
- CLAP and signal checks classify the result as a song candidate.
- Human listening approves the whole track.

The current `src/audio.py` therefore keeps `APPROVED_SONG_ENGINE = False`. This is deliberate; config alone cannot turn it on.
