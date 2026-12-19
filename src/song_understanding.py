from __future__ import annotations

"""Local model-based song-versus-speech screening using LAION CLAP.

This is a zero-shot audio/text similarity model, not a calibrated music-quality
certifier. It runs locally; no hosted inference endpoint or paid API is used.
A positive result means only "song-like candidate" and never replaces listening.
"""

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

MODEL_ID = "laion/larger_clap_music_and_speech"
SAMPLE_RATE = 48_000
SEGMENT_SECONDS = 8
MAX_SEGMENTS = 6

CANDIDATE_LABELS = {
    "full_sung_song": (
        "A complete cheerful children's nursery rhyme song with clearly "
        "melodically sung lead vocals and prominent bright instrumental "
        "accompaniment, a catchy tune and a steady musical beat."
    ),
    "spoken_lyrics": (
        "A person speaking or reading written lyrics aloud in a spoken voice "
        "without singing a melody."
    ),
    "spoken_voiceover_music": (
        "A spoken narration or voice-over talking over background music, "
        "rather than a singer performing a song."
    ),
    "instrumental_only": (
        "An instrumental music track with no singing or speaking voice."
    ),
    "unaccompanied_singing": (
        "A person singing a melody with no audible instrumental backing."
    ),
}


class SongUnderstandingUnavailable(RuntimeError):
    """Raised when the optional local CLAP model or FFmpeg is unavailable."""


def decode_audio_segments(path: Path) -> list[np.ndarray]:
    """Decode audio to 48 kHz mono float PCM and split into short model inputs."""
    if not shutil.which("ffmpeg"):
        raise SongUnderstandingUnavailable(
            "FFmpeg is required by the local song-understanding evaluator."
        )
    result = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(path), "-vn",
            "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1",
        ],
        check=True, capture_output=True,
    )
    audio = np.frombuffer(result.stdout, dtype="<f4")
    if audio.size < SAMPLE_RATE * 3:
        raise ValueError("Audio must contain at least 3 seconds.")
    width = SAMPLE_RATE * SEGMENT_SECONDS
    if len(audio) <= width:
        return [audio.astype(np.float32, copy=False)]
    starts = list(range(0, max(1, len(audio) - width + 1), width))
    last = len(audio) - width
    if starts[-1] != last:
        starts.append(last)
    if len(starts) > MAX_SEGMENTS:
        indices = np.linspace(0, len(starts) - 1, MAX_SEGMENTS).round().astype(int)
        starts = [starts[i] for i in indices]
    return [audio[start:start + width].astype(np.float32, copy=False) for start in starts]


def summarize_segment_scores(segment_results: list[dict]) -> dict:
    """Aggregate CLAP softmax scores and classify only relative evidence."""
    if not segment_results:
        raise ValueError("No segment scores were supplied.")
    keys = tuple(CANDIDATE_LABELS)
    averages = {
        key: float(np.mean([row.get(key, 0.0) for row in segment_results]))
        for key in keys
    }
    ranked = sorted(averages.items(), key=lambda item: item[1], reverse=True)
    winner, winning_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0.0
    margin = winning_score - second_score
    # CLAP scores are relative similarities normalized by the pipeline, not
    # calibrated probabilities. The margin is a conservative screening rule
    # that must be validated against real examples before being tuned.
    passed = winner == "full_sung_song" and margin >= 0.05
    if passed:
        classification = "likely_full_song_candidate"
    elif winner in {"spoken_lyrics", "spoken_voiceover_music"}:
        classification = "likely_speech_or_voiceover"
    elif winner == "instrumental_only":
        classification = "likely_instrumental_without_vocals"
    else:
        classification = "ambiguous_or_not_proven_song"
    return {
        "model": MODEL_ID,
        "classification": classification,
        "passed": passed,
        "winning_label": winner,
        "winning_score": round(winning_score, 4),
        "runner_up_score": round(second_score, 4),
        "margin": round(margin, 4),
        "average_scores": {k: round(v, 4) for k, v in averages.items()},
        "segments_analyzed": len(segment_results),
        "score_interpretation": (
            "Relative zero-shot audio/text similarity scores, not calibrated "
            "probabilities or proof of human-sounding singing."
        ),
        "human_listening_required": True,
    }


def classify_song_vs_speech(path: Path, classifier=None) -> dict:
    """Use the local LAION CLAP model to compare song, speech and instrumental prompts.

    Pass a compatible classifier callable in tests. In normal use the model is
    loaded lazily on CPU from Hugging Face; no API key or hosted endpoint is used.
    """
    if classifier is None:
        try:
            from transformers import pipeline
        except ImportError as exc:
            raise SongUnderstandingUnavailable(
                "Install requirements-song-understanding.txt to enable the "
                "local CLAP song-versus-speech model."
            ) from exc
        try:
            classifier = pipeline(
                "zero-shot-audio-classification",
                model=MODEL_ID,
                device=-1,
            )
        except Exception as exc:
            raise SongUnderstandingUnavailable(
                f"Could not load local CLAP model {MODEL_ID}: {exc}"
            ) from exc

    labels = list(CANDIDATE_LABELS.values())
    key_by_label = {value: key for key, value in CANDIDATE_LABELS.items()}
    segment_results = []
    for segment in decode_audio_segments(path):
        try:
            raw = classifier(
                {"raw": segment, "sampling_rate": SAMPLE_RATE},
                candidate_labels=labels,
            )
        except Exception as exc:
            raise SongUnderstandingUnavailable(
                f"CLAP classification failed: {exc}"
            ) from exc
        row = {key: 0.0 for key in CANDIDATE_LABELS}
        for item in raw:
            key = key_by_label.get(item.get("label"))
            if key:
                row[key] = float(item.get("score", 0.0))
        segment_results.append(row)
    result = summarize_segment_scores(segment_results)
    result["segments"] = segment_results
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Classify a WAV/MP3 as song-like or speech-like.")
    parser.add_argument("audio", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    report = classify_song_vs_speech(args.audio)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(payload, encoding="utf-8")
    print(payload)
