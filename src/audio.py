from __future__ import annotations
import math, subprocess, wave, shutil
from pathlib import Path
import numpy as np

def make_audio(text: str, out: Path, voice: str, seconds: int, music_volume: float = .12):
    out.parent.mkdir(parents=True, exist_ok=True)
    spoken = out.with_name(out.stem + "_voice.wav")
    engine = shutil.which("espeak-ng") or shutil.which("espeak")
    if not engine: raise RuntimeError("Install espeak-ng to synthesize the voice track.")
    cmd = [engine, "-v", voice, "-s", "145", "-a", "175", "-w", str(spoken), text]
    subprocess.run(cmd, check=True, capture_output=True)
    with wave.open(str(spoken), "rb") as wf:
        rate, channels, width = wf.getframerate(), wf.getnchannels(), wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    voice_data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if channels > 1: voice_data = voice_data.reshape(-1, channels).mean(axis=1)
    target = int(rate * seconds)
    if len(voice_data) > target: voice_data = voice_data[:target]
    else: voice_data = np.pad(voice_data, (0, target-len(voice_data)))
    t = np.arange(target, dtype=np.float32) / rate
    music = np.zeros(target, dtype=np.float32)
    # Original gentle pentatonic arpeggio; no third-party recording or melody.
    notes = [261.63, 293.66, 349.23, 392.00, 440.00, 392.00, 349.23, 293.66]
    beat = 0.5
    for i, start in enumerate(np.arange(0, seconds, beat)):
        mask = (t >= start) & (t < start + beat)
        local = t[mask] - start
        f = notes[i % len(notes)]
        env = np.minimum(local / .04, 1) * np.minimum((beat-local) / .08, 1)
        music[mask] += (np.sin(2*np.pi*f*local) * .45 + np.sin(2*np.pi*f*2*local)*.12) * env
    mixed = np.clip(voice_data + music * music_volume, -.98, .98)
    pcm = (mixed * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate); wf.writeframes(pcm.tobytes())
    spoken.unlink(missing_ok=True)
