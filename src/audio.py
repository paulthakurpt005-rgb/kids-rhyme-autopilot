from __future__ import annotations

"""Fail-closed audio entry point.

The former implementation used eSpeak narration and a basic tone pattern.
That is not a nursery-rhyme song and must never be treated as production audio.
Keep this guard until a full-song singing engine is integrated and approved.
"""

from pathlib import Path

# This flag is deliberately code-controlled, not a config switch. It can only
# become True when a real full-song backend replaces this stub and is tested.
APPROVED_SONG_ENGINE = False


class AudioBackendUnavailable(RuntimeError):
    """Raised when no approved sung-song backend is configured."""


def make_audio(text: str, out: Path, voice: str, seconds: int,
               music_volume: float = .12) -> None:
    raise AudioBackendUnavailable(
        "AUDIO BLOCKED: the legacy eSpeak/tone generator has been retired. "
        "No approved engine currently produces natural sung vocals plus a "
        "complete children's-music arrangement. Do not render or publish "
        "spoken narration as a nursery-rhyme song."
    )
