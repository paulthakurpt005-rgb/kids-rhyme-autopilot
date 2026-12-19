from __future__ import annotations

"""ACE-Step 1.5 audio adapter.

The adapter talks only to a self-hosted ACE-Step REST API. A configured API is
not automatically production-approved: every generated track still passes
song-vs-speech screening and human review.
"""
import os
import shutil
import subprocess
from pathlib import Path

from .acestep_client import AceStepError, generate_song


class AudioBackendUnavailable(RuntimeError):
    """Raised when no self-hosted full-song backend is configured."""


def audio_backend_configured() -> bool:
    return bool(os.getenv("ACESTEP_API_URL", "").strip())


def make_audio(text: str, out: Path, voice: str, seconds: int,
               music_volume: float = .12, *, prompt: str = "",
               language: str = "en") -> None:
    if not audio_backend_configured():
        raise AudioBackendUnavailable(
            "ACE-Step backend is not configured. Start a self-hosted ACE-Step "
            "1.5 API server and set ACESTEP_API_URL. The free browser website "
            "is not an unattended API and must not be automated."
        )
    if not shutil.which("ffmpeg"):
        raise AudioBackendUnavailable("FFmpeg is required to convert ACE-Step MP3 output to pipeline WAV.")
    prompt = prompt or (
        "Original cheerful preschool nursery rhyme, catchy simple melody, "
        "natural clearly sung lead vocals, bright major key, prominent "
        "ukulele, glockenspiel, marimba, hand claps, warm bass and light drums. "
        "Full balanced children's music arrangement; no spoken narration."
    )
    mp3_path = generate_song(
        lyrics=text, prompt=prompt, language=language, duration=seconds,
        output=out,
    )
    converted = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp3_path),
         "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", str(out)],
        check=False, capture_output=True, text=True, timeout=180,
    )
    if converted.returncode != 0 or not out.exists() or out.stat().st_size < 1024:
        raise AudioBackendUnavailable(
            "ACE-Step generated audio but WAV conversion failed: " + converted.stderr[-3000:]
        )
    try:
        mp3_path.unlink()
    except OSError:
        pass
