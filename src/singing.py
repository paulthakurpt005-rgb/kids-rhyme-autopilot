from __future__ import annotations

"""English-only singing prototype using Scylla's Band v4.

This is deliberately separate from the production pipeline until a real audio
artifact has been generated and listened to. Hindi must not be sent to this
model as singing: it has no verified Hindi singing support.
"""
import argparse
import json
import math
import re
import wave
from pathlib import Path

import numpy as np

MODEL_REVISION = "v4-20261106-apple"
RUNTIME_COMMIT = "0541ca64424cf8e30d6b539d440ef3675a262a28"
SAMPLE_RATE = 24000
BPM = 112
PITCHES = ("C4", "D4", "E4", "G4", "A4", "G4", "E4", "D4")


def _words(line: str) -> list[str]:
    return re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", line)


def build_score(lines: list[str], target_seconds: int, *, bpm: int = BPM) -> dict:
    """Turn original English lyric lines into a score with a singable pentatonic contour."""
    if target_seconds <= 0 or bpm < 70 or bpm > 150:
        raise ValueError("target_seconds must be positive and bpm must be between 70 and 150")
    clean_lines = [_words(line) for line in lines]
    clean_lines = [line for line in clean_lines if line]
    if not clean_lines:
        raise ValueError("No English lyric words were supplied")

    beat_seconds = 60.0 / bpm
    base = []
    for line_index, words in enumerate(clean_lines):
        for word_index, word in enumerate(words):
            # Slightly longer vowels for multisyllabic words; keep pitch movement stepwise.
            beats = 0.75 if len(word) <= 5 else 1.0
            pitch = PITCHES[(word_index + line_index * 2) % len(PITCHES)]
            base.append((word.lower(), pitch, beats))
        base.append(("-", "rest", 0.55))

    one_pass_seconds = sum(item[2] for item in base) * beat_seconds
    repeats = max(1, math.ceil(target_seconds / max(one_pass_seconds, 1.0)))
    notes = []
    for _ in range(repeats):
        notes.extend(base)
    score_text = " ".join(label for label, _, _ in notes if label != "-")
    return {"text": score_text, "bpm": bpm, "style": "pop",
            "notes": [[label, pitch, beats] for label, pitch, beats in notes]}


def _write_wav(path: Path, audio: np.ndarray, sample_rate: int = SAMPLE_RATE) -> None:
    audio = np.asarray(audio, dtype=np.float32).reshape(-1)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0.98:
        audio = audio * (0.98 / peak)
    pcm = (np.clip(audio, -0.999, 0.999) * 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(pcm.tobytes())


def _accompaniment(seconds: float, seed: int = 17) -> np.ndarray:
    """Create an original, simple preschool pop backing: chords, bass, kick, clap and shaker."""
    count = int(seconds * SAMPLE_RATE)
    t = np.arange(count, dtype=np.float32) / SAMPLE_RATE
    music = np.zeros(count, dtype=np.float32)
    beat = 60.0 / BPM
    bar = beat * 4
    chords = ((130.81, 164.81, 196.00), (98.00, 123.47, 146.83),
              (110.00, 130.81, 164.81), (87.31, 110.00, 130.81))
    for bar_index, start in enumerate(np.arange(0, seconds, bar)):
        end = min(seconds, start + bar)
        mask = (t >= start) & (t < end)
        local = t[mask] - start
        chord = chords[bar_index % len(chords)]
        pad = sum(np.sin(2 * np.pi * f * local) for f in chord) / 3
        pad += 0.25 * sum(np.sin(2 * np.pi * f * 2 * local) for f in chord) / 3
        envelope = np.minimum(local / 0.18, 1.0) * np.minimum((end - start - local) / 0.25, 1.0)
        music[mask] += 0.10 * pad * np.maximum(envelope, 0)

    # Warm bass notes on each beat, with a soft kick on beats 1 and 3.
    rng = np.random.default_rng(seed)
    for beat_index, start in enumerate(np.arange(0, seconds, beat)):
        end = min(seconds, start + beat)
        mask = (t >= start) & (t < end)
        local = t[mask] - start
        chord = chords[(beat_index // 4) % len(chords)]
        bass_freq = chord[0] / 2
        bass_env = np.exp(-local * 4.5)
        music[mask] += 0.20 * np.sin(2 * np.pi * bass_freq * local) * bass_env
        if beat_index % 4 in (0, 2):
            kick = np.sin(2 * np.pi * (85 - 35 * np.minimum(local / 0.12, 1)) * local)
            music[mask] += 0.16 * kick * np.exp(-local * 22)
        if beat_index % 4 in (1, 3):
            noise = rng.normal(0, 1, size=local.size).astype(np.float32)
            music[mask] += 0.045 * noise * np.exp(-local * 28)
    # Off-beat shaker creates a light, steady movement without masking the vocal.
    for start in np.arange(beat / 2, seconds, beat):
        left, right = int(start * SAMPLE_RATE), min(count, int((start + 0.045) * SAMPLE_RATE))
        if right > left:
            n = right - left
            music[left:right] += rng.normal(0, 0.018, n).astype(np.float32) * np.linspace(1, 0, n)
    fade = min(int(0.15 * SAMPLE_RATE), count // 2)
    if fade:
        music[:fade] *= np.linspace(0, 1, fade)
        music[-fade:] *= np.linspace(1, 0, fade)
    return music


def generate_sung_audio(lines: list[str], output: Path, *, target_seconds: int,
                        cache_dir: Path, voice: str = "gwen", seed: int = 17) -> dict:
    """Download the pinned LiteRT model if absent, sing English lyrics, and mix original backing."""
    if not lines:
        raise ValueError("At least one lyric line is required")
    from scyllasband import ScyllasBandRuntime
    from scyllasband.download import download_bundle

    models_dir = cache_dir / "models"
    bundle = models_dir / "litert"
    if not (bundle / "manifest.json").is_file():
        bundle = download_bundle(flavor="litert", models_dir=models_dir, revision=MODEL_REVISION)
    runtime = ScyllasBandRuntime.from_bundle(bundle, backend="litert", threads=4)
    if not runtime.supports_singing:
        raise RuntimeError("Downloaded Scylla's Band bundle does not expose singing support")
    if voice not in runtime.available_voices():
        raise RuntimeError(f"Requested voice {voice!r} is unavailable in the pinned bundle")
    score = build_score(lines, target_seconds)
    sung = runtime.sing(score, voice, language="en_us", seed=seed, register=True)
    vocal = np.asarray(sung.audio, dtype=np.float32).reshape(-1)
    sample_rate = int(sung.sample_rate)
    if sample_rate != SAMPLE_RATE:
        raise RuntimeError(f"Unexpected singing sample rate {sample_rate}; expected {SAMPLE_RATE}")
    expected = int(target_seconds * sample_rate)
    if vocal.size < expected:
        vocal = np.pad(vocal, (0, expected - vocal.size))
    else:
        vocal = vocal[:expected]
    backing = _accompaniment(target_seconds, seed)
    mixed = vocal * 0.88 + backing * 0.55
    # Gentle fade at the end prevents an abrupt cut in the final audio.
    fade = min(int(0.35 * sample_rate), mixed.size // 2)
    if fade:
        mixed[-fade:] *= np.linspace(1, 0, fade)
    output.parent.mkdir(parents=True, exist_ok=True)
    _write_wav(output, mixed, sample_rate)
    return {
        "engine": "Scylla's Band v4 LiteRT",
        "runtime_commit": RUNTIME_COMMIT,
        "model_revision": MODEL_REVISION,
        "voice": voice,
        "language": "en_us",
        "style": "pop",
        "sample_rate": sample_rate,
        "duration_seconds": round(mixed.size / sample_rate, 2),
        "score_words": len(score["text"].split()),
        "music": "original procedural chords, bass, kick, clap and shaker",
        "output": str(output),
        "production_approved": False,
        "note": "Prototype: listen for pronunciation, melody, lyric clarity and mix before any pipeline integration."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate an English sung nursery-song audio prototype")
    parser.add_argument("--output", type=Path, default=Path("output/audio-preview.wav"))
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/scyllasband"))
    parser.add_argument("--seconds", type=int, default=18)
    parser.add_argument("--voice", default="gwen")
    args = parser.parse_args()
    lines = [
        "Come along the day is bright",
        "Pip and friends are full of light",
        "Clap your hands and tap your toes",
        "Round and round the music goes",
        "Hey ho here we go",
        "Sing together nice and slow",
        "Hey ho shout hooray",
        "Friends make magic every day"
    ]
    report = generate_sung_audio(lines, args.output, target_seconds=args.seconds,
                                 cache_dir=args.cache_dir, voice=args.voice)
    report_path = args.output.with_suffix(".json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
