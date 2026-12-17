from __future__ import annotations
import math, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PALETTES = {"animals":("#9be7ff","#fff1a8"),"space":("#17245c","#8067b8"),"weather":("#a9e6ff","#fff2b8"),"numbers":("#ffd0e1","#c9f3d0"),"vehicles":("#b8e5ff","#ffe1a8"),"nature":("#b7edc2","#fff0a8")}

def font(size: int, bold=False):
    candidates = ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_art(theme: str, title: str, style: str, out: Path, width: int, height: int):
    c1,c2 = PALETTES.get(theme, ("#a9e6ff","#fff1a8"))
    im=Image.new("RGB",(width,height),c1); d=ImageDraw.Draw(im)
    # soft horizontal sky bands and sun/moon
    for y in range(height):
        if y > height*.62:
            d.line((0,y,width,y), fill="#8bd68c")
    d.ellipse((width*.78,-height*.12,width*1.02,height*.22),fill="#ffe36e")
    for x,y,r in [(width*.12,height*.15,28),(width*.34,height*.22,20),(width*.65,height*.12,24)]:
        d.ellipse((x-r,y-r,x+r,y+r),fill="#ffffff")
    colors=["#ff6b6b","#ffd93d","#6bcB77","#4d96ff"]
    # Friendly original mascot: rounded body, eyes, smile; varied geometric props.
    for i,x in enumerate([.22,.42,.62,.80]):
        cx=int(width*x); cy=int(height*(.57 + .035*(i%2))); r=int(height*.105)
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=colors[i],outline="#ffffff",width=max(2,width//300))
        eye=max(3,r//10)
        d.ellipse((cx-r*.38-eye,cy-r*.22-eye,cx-r*.38+eye,cy-r*.22+eye),fill="#243047")
        d.ellipse((cx+r*.28-eye,cy-r*.22-eye,cx+r*.28+eye,cy-r*.22+eye),fill="#243047")
        d.arc((cx-r*.38,cy-r*.02,cx+r*.38,cy+r*.55),0,180,fill="#243047",width=max(3,r//12))
    # Theme-specific decorative shapes
    if theme in ("space", "weather"):
        for x,y in [(0.12,.4),(.9,.36),(.72,.48)]:
            cx,cy=int(width*x),int(height*y)
            d.ellipse((cx-8,cy-8,cx+8,cy+8),fill="#fff")
    title_font=font(int(height*.065),True)
    # use centered multiline title
    wrapped="\n".join(textwrap.wrap(title,width=24))
    box=d.multiline_textbbox((0,0),wrapped,font=title_font,align="center",spacing=8)
    tw=box[2]-box[0]; th=box[3]-box[1]
    d.rounded_rectangle((width*.08,height*.055,width*.92,height*.055+th+36),radius=28,fill="#ffffff",outline="#ffffff",width=3)
    d.multiline_text(((width-tw)/2,height*.055+16),wrapped,font=title_font,fill="#243047",align="center",spacing=8)
    d.text((width*.04,height*.91),"Sing • Smile • Learn",font=font(int(height*.026),True),fill="#183b35")
    im.save(out)

def write_srt(lines: list[str], seconds: int, path: Path):
    # readable, evenly paced lyric cards
    duration=max(2,seconds//max(1,len(lines)))
    def stamp(s):
        h=s//3600; m=(s%3600)//60; sec=s%60
        return f"{h:02}:{m:02}:{sec:02},000"
    chunks=[]
    for i,line in enumerate(lines):
        start=i*duration; end=min(seconds,(i+1)*duration)
        if start>=seconds: break
        chunks += [str(i+1),f"{stamp(start)} --> {stamp(end)}",line," "]
    path.write_text("\n".join(chunks),encoding="utf-8")

def render_video(art: Path, audio: Path, lines: list[str], out: Path, seconds: int, width: int, height: int, fps: int):
    srt=out.with_suffix(".srt"); write_srt(lines,seconds,srt)
    vf=(f"scale={width}:{height},zoompan=z='min(zoom+0.00025,1.04)':d={seconds*fps}:s={width}x{height}:fps={fps},"
        f"subtitles={srt.as_posix()}:force_style='FontName=Noto Sans Devanagari,FontSize=32,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=3,Outline=2,Shadow=0,Alignment=2,MarginV=45'")
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(art),"-i",str(audio),"-vf",vf,"-t",str(seconds),"-r",str(fps),"-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-shortest",str(out)]
    subprocess.run(cmd,check=True)

def make_thumbnail(art: Path, out: Path, width=1280,height=720):
    im=Image.open(art).convert("RGB").resize((width,height)); im.save(out,quality=92)
