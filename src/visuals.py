from __future__ import annotations
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def font(size: int, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def write_srt(lines: list[str], seconds: int, path: Path):
    duration=max(2,seconds//max(1,len(lines)))
    def stamp(s):
        h=s//3600; m=(s%3600)//60; sec=s%60
        return f"{h:02}:{m:02}:{sec:02},000"
    chunks=[]
    for i,line in enumerate(lines):
        start=i*duration; end=min(seconds,(i+1)*duration)
        if start>=seconds: break
        chunks += [str(i+1),f"{stamp(start)} --> {stamp(end)}",line,""]
    path.write_text("\n".join(chunks),encoding="utf-8")

def render_video(scene_video: Path, audio: Path, lines: list[str], out: Path,
                 seconds: int, width: int, height: int, fps: int):
    """Combine a genuine Blender-rendered animation with the soundtrack and timed lyrics."""
    if not scene_video.exists() or scene_video.stat().st_size < 50_000:
        raise RuntimeError("3D animation render is missing or too small; refusing a still-image fallback.")
    srt=out.with_suffix(".srt")
    write_srt(lines,seconds,srt)
    vf=(f"subtitles={srt.as_posix()}:force_style='FontName=Noto Sans Devanagari,"
        "FontSize=32,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,"
        "BorderStyle=3,Outline=2,Shadow=0,Alignment=2,MarginV=45'")
    cmd=[
        "ffmpeg","-y","-hide_banner","-loglevel","error",
        "-i",str(scene_video),"-i",str(audio),
        "-map","0:v:0","-map","1:a:0","-vf",vf,
        "-t",str(seconds),"-r",str(fps),"-c:v","libx264","-preset","veryfast",
        "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest",str(out)
    ]
    subprocess.run(cmd,check=True,capture_output=True,text=True)

def make_thumbnail(video: Path, out: Path, width=1280,height=720, at_seconds=2):
    subprocess.run(
        ["ffmpeg","-y","-hide_banner","-loglevel","error","-ss",str(at_seconds),
         "-i",str(video),"-frames:v","1","-vf",f"scale={width}:{height}",str(out)],
        check=True,capture_output=True,text=True
    )
