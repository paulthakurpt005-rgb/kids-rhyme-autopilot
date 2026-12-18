from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
import yaml
from .research import research_trends
from .creative import make_song
from .audio import make_audio
from .visuals import make_art, render_video, make_thumbnail
from .youtube import upload_video
from .quality import validate_video

ROOT=Path(__file__).resolve().parents[1]

def load_state(path: Path):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        try: return json.loads(path.read_text(encoding='utf-8'))
        except Exception: pass
    return {"theme_cursor":0,"published":[]}

def main():
    ap=argparse.ArgumentParser(description="Kids Rhyme Autopilot production pipeline")
    ap.add_argument("--dry-run",action="store_true",help="Render previews but never upload")
    ap.add_argument("--force-theme",choices=["animals","space","weather","numbers","vehicles","nature"])
    args=ap.parse_args()
    cfg=yaml.safe_load((ROOT/"config.yaml").read_text(encoding="utf-8"))["project"]
    outroot=ROOT/cfg.get("output_dir","output"); outroot.mkdir(exist_ok=True)
    state_path=ROOT/"state/state.json"; state=load_state(state_path)
    trends=research_trends(os.getenv("YOUTUBE_API_KEY"),cfg.get("region","IN"),cfg.get("trend_query","nursery rhymes"),int(cfg.get("trend_lookback_days",7)),state)
    theme=args.force_theme or trends["theme"]
    style_cycle=cfg.get("style_rotation",["2d","3d"]); style=style_cycle[int(state.get("style_cursor",0))%len(style_cycle)]
    state["style_cursor"]=int(state.get("style_cursor",0))+1
    style_used=style
    print(f"Selected theme={theme}; research={trends['source']}; visual style={style}")
    if style=="3d" and not shutil.which("blender"):
        print("Blender not installed; falling back to 2D for this run."); style_used="2d-fallback"
    total=0; publish= os.getenv("ENABLE_PUBLISH","false").lower()=="true" and not args.dry_run and os.getenv("FORCE_DRY_RUN","false").lower()!="true"
    if publish and not os.getenv("YOUTUBE_REFRESH_TOKEN"):
        raise RuntimeError("Publishing requested but YouTube OAuth secrets are missing. Disable ENABLE_PUBLISH.")
    for lang in cfg.get("languages",["en","hi"]):
        song=make_song(theme,lang,datetime.now(timezone.utc).date().isoformat()+lang+str(state.get("theme_cursor",0)))
        for fmt in cfg.get("formats",["long","short"]):
            seconds=int(cfg["long_duration_seconds"] if fmt=="long" else cfg["short_duration_seconds"])
            width,height=(int(cfg["width"]),int(cfg["height"])) if fmt=="long" else (720,1280)
            fps=int(cfg.get("fps",12))
            name=f"{datetime.now(timezone.utc).strftime('%Y%m%d')}_{lang}_{fmt}_{theme}"
            folder=outroot/name; folder.mkdir(parents=True,exist_ok=True)
            art=folder/"art.png"
            if style=="3d" and shutil.which("blender"):
                script=ROOT/"src/blender_scene.py"
                try: subprocess.run(["blender","-b","-noaudio","--python",str(script),"--",str(art),theme,song["title"]],check=True,timeout=240,capture_output=True)
                except Exception as exc:
                    print(f"3D render failed, using 2D fallback: {exc}"); make_art(theme,song["title"],"2d",art,1280,720); style_used="2d-fallback"
            else: make_art(theme,song["title"],"2d",art,1280,720)
            # Shorts use a portrait crop from the generated artwork.
            thumb=folder/"thumbnail.jpg"
            make_thumbnail(art,thumb)  # keep a landscape thumbnail even for vertical Shorts
            if fmt=="short":
                from PIL import Image
                im=Image.open(art).convert("RGB"); w,h=im.size; crop=im.crop((w*.22,0,w*.78,h)).resize((720,1280)); crop.save(art)
            audio=folder/"audio.wav"
            voice=cfg.get("voice_en","en-us") if lang=="en" else cfg.get("voice_hi","hi")
            text=song["lyrics"]
            # Repeat the original refrain for the longer episode; short gets one compact pass.
            if fmt=="long": text=(text+"\n"+"\n".join(song["chorus"]))*3
            make_audio(text,audio,voice,seconds,float(cfg.get("music_volume",.12)))
            video=folder/"video.mp4"
            render_video(art,audio,song["lines"]+song["chorus"],video,seconds,width,height,fps)
            quality=validate_video(video,seconds,visual_style=style_used,expected_width=width,expected_height=height)
            metadata={"title":f"{song['title']} | Kids Nursery Rhyme | {lang.upper()}","description":song["description"]+"\n\nOriginal lyrics and original synthesized accompaniment. Created for preschool sing-along learning.\n#nurseryrhymes #kidssongs #preschool",
                       "theme":theme,"language":lang,"format":fmt,"visual_style":style_used,"duration_seconds":seconds,"quality_check":quality,
                       "video":str(video.relative_to(ROOT)),"thumbnail":str(thumb.relative_to(ROOT)),"trend_source":trends["source"]}
            (folder/"metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
            total+=1; print(f"CREATED {video} ({seconds}s)")
            if publish:
                privacy=cfg.get("privacy_status","private")
                video_id=upload_video(video,thumb,metadata["title"],metadata["description"],cfg.get("category_id","10"),lang,bool(cfg.get("made_for_kids",True)),privacy)
                state.setdefault("published",[]).append({"video_id":video_id,"title":metadata["title"],"created_at":datetime.now(timezone.utc).isoformat()})
                print(f"UPLOADED https://www.youtube.com/watch?v={video_id}")
    if publish:
        try:
            from .analytics import collect_analytics
            report=collect_analytics()
            (outroot/"analytics_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
            state["theme_performance"]=report.get("theme_performance",{})
            state["latest_analytics"]={"rows":len(report.get("rows",[])),"end_date":report.get("endDate")}
        except Exception as exc:
            print(f"Analytics collection failed (uploads are not affected): {exc}")
    state["last_run"]={"at":datetime.now(timezone.utc).isoformat(),"theme":theme,"style":style_used,"trend_source":trends["source"],"outputs":total}
    state_path.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
    (outroot/"trend_report.json").write_text(json.dumps(trends,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"PIPELINE COMPLETE: {total} video files. Publishing={'ON' if publish else 'OFF'}.")
    return 0
if __name__=="__main__": raise SystemExit(main())
