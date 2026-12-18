from __future__ import annotations
import json, subprocess
from pathlib import Path

def validate_video(path: Path, expected_seconds: int, *, visual_style: str,
                   expected_width: int, expected_height: int) -> dict:
    """Fail-closed technical gate. A still image with camera movement is not 3D character animation."""
    if visual_style != "3d-animated":
        raise RuntimeError(
            f"QUALITY REJECTED: visual mode is {visual_style!r}; only verified '3d-animated' output is publishable."
        )
    if not path.exists() or path.stat().st_size < 100_000:
        raise RuntimeError(f"QUALITY REJECTED: rendered video missing or suspiciously small: {path}")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True, capture_output=True, text=True
    )
    data = json.loads(probe.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video or not audio:
        raise RuntimeError("QUALITY REJECTED: both video and audio streams are required.")
    if int(video.get("width", 0)) != expected_width or int(video.get("height", 0)) != expected_height:
        raise RuntimeError(
            f"QUALITY REJECTED: wrong dimensions {video.get('width')}x{video.get('height')}; "
            f"expected {expected_width}x{expected_height}."
        )
    duration = float(data.get("format", {}).get("duration", 0))
    audio_duration = float(audio.get("duration") or duration)
    if duration < expected_seconds * .90 or duration > expected_seconds * 1.10:
        raise RuntimeError(f"QUALITY REJECTED: video duration {duration:.1f}s; expected about {expected_seconds}s.")
    if abs(audio_duration - duration) > max(1.0, duration * .03):
        raise RuntimeError("QUALITY REJECTED: audio and video durations do not match.")
    fps_text = video.get("avg_frame_rate", "0/1")
    try:
        n, d = fps_text.split("/")
        fps = float(n) / max(float(d), 1.0)
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    if fps < 10:
        raise RuntimeError(f"QUALITY REJECTED: frame rate too low ({fps_text}).")
    return {
        "passed": True,
        "visual_style": visual_style,
        "size_bytes": int(data.get("format", {}).get("size", path.stat().st_size)),
        "duration_seconds": round(duration, 2),
        "audio_duration_seconds": round(audio_duration, 2),
        "width": expected_width,
        "height": expected_height,
        "fps": round(fps, 2)
    }
