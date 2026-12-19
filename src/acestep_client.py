from __future__ import annotations

"""Client for a self-hosted ACE-Step 1.5 REST API.

No hosted provider, credentials, paid API or browser automation is used.
Set ACESTEP_API_URL to a locally controlled ACE-Step API server.
"""
import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen


class AceStepError(RuntimeError):
    pass


def _request(url: str, *, payload: dict | None = None, timeout: int = 60) -> dict:
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    api_key = os.getenv("ACESTEP_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise AceStepError(f"ACE-Step API request failed: {exc}") from exc
    if not isinstance(result, dict) or result.get("code", 200) != 200:
        raise AceStepError(f"ACE-Step API returned an error: {result}")
    return result


def generate_song(*, lyrics: str, prompt: str, language: str, duration: int,
                  output: Path, timeout_seconds: int = 2400) -> Path:
    base = os.getenv("ACESTEP_API_URL", "").strip().rstrip("/") + "/"
    if not base.startswith(("http://", "https://")):
        raise AceStepError("Set ACESTEP_API_URL to your self-hosted ACE-Step API URL.")
    if language not in ("en", "hi"):
        raise AceStepError(f"Unsupported song language: {language}")
    if not lyrics.strip() or not prompt.strip():
        raise AceStepError("Lyrics and music prompt must both be provided.")

    model = os.getenv("ACESTEP_MODEL", "acestep-v15-turbo")
    task = _request(urljoin(base, "release_task"), payload={
        "prompt": prompt,
        "lyrics": lyrics,
        "vocal_language": language,
        "audio_duration": max(10, min(600, int(duration))),
        "audio_format": "mp3",
        "task_type": "text2music",
        "thinking": True,
        "model": model,
        "inference_steps": 8,
        "batch_size": 1,
    })
    task_id = (task.get("data") or {}).get("task_id")
    if not task_id:
        raise AceStepError(f"ACE-Step did not return a task_id: {task}")

    deadline = time.monotonic() + timeout_seconds
    result_item = None
    while time.monotonic() < deadline:
        response = _request(urljoin(base, "query_result"), payload={"task_id_list": [task_id]})
        items = response.get("data") or []
        if items:
            result_item = items[0]
            status = int(result_item.get("status", 0))
            if status == 1:
                break
            if status == 2:
                raise AceStepError(f"ACE-Step generation failed: {result_item}")
        time.sleep(5)
    else:
        raise AceStepError(f"ACE-Step task {task_id} timed out after {timeout_seconds} seconds.")

    raw_result = result_item.get("result", "[]")
    try:
        files = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
    except json.JSONDecodeError as exc:
        raise AceStepError("ACE-Step returned an unreadable result payload.") from exc
    if not files or not isinstance(files, list) or not files[0].get("file"):
        raise AceStepError(f"ACE-Step completed without an audio file: {result_item}")
    audio_url = urljoin(base, files[0]["file"])
    audio_headers = {"Accept": "audio/*"}
    api_key = os.getenv("ACESTEP_API_KEY")
    if api_key:
        audio_headers["Authorization"] = f"Bearer {api_key}"
    try:
        with urlopen(Request(audio_url, headers=audio_headers), timeout=180) as response:
            content = response.read()
    except (HTTPError, URLError, TimeoutError) as exc:
        raise AceStepError(f"Could not download generated ACE-Step audio: {exc}") from exc
    if len(content) < 1024:
        raise AceStepError("ACE-Step returned an empty or suspiciously small audio file.")
    output.parent.mkdir(parents=True, exist_ok=True)
    mp3_path = output.with_suffix(".mp3")
    mp3_path.write_bytes(content)
    return mp3_path
