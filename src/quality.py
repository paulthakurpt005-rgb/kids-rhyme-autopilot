from __future__ import annotations
import json, subprocess
from pathlib import Path

def validate_video(path: Path, expected_seconds: int) -> dict:
    if not path.exists() or path.stat().st_size < 20_000:
        raise RuntimeError(f"Rendered video missing or suspiciously small: {path}")
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","json",str(path)],check=True,capture_output=True,text=True)
    data=json.loads(probe.stdout).get("format",{})
    duration=float(data.get("duration",0))
    if duration < expected_seconds*.90 or duration > expected_seconds*1.10:
        raise RuntimeError(f"Video duration check failed: got {duration:.1f}s, expected about {expected_seconds}s")
    return {"size_bytes":int(data.get("size",path.stat().st_size)),"duration_seconds":round(duration,2)}
