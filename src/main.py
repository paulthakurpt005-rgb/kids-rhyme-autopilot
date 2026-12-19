from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
import yaml
from .research import research_trends
from .creative import make_song
from .audio import make_audio, audio_backend_configured
from .song_understanding import classify_song_vs_speech
from .visuals import render_video
from .youtube import upload_video
from .quality import validate_video
from .song_quality import assess_song_audio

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
    ap.add_argument("--smoke-test",action="store_true",help="Render a technical diagnostic only; never upload")
    ap.add_argument("--research-only",action="store_true",help="Run trend discovery and write a report without rendering or uploading")
    ap.add_argument("--require-live-research",action="store_true",help="Fail if public YouTube search returned no usable live results")
    args=ap.parse_args()
    cfg=yaml.safe_load((ROOT/"config.yaml").read_text(encoding="utf-8"))["project"]
    outroot=ROOT/cfg.get("output_dir","output"); outroot.mkdir(exist_ok=True)
    state_path=ROOT/"state/state.json"; state=load_state(state_path)
    trends=research_trends(None,cfg.get("region","IN"),cfg.get("trend_query","nursery rhymes"),int(cfg.get("trend_lookback_days",7)),state)
    theme=args.force_theme or trends["theme"]
    if args.research_only:
        report_path = outroot / "trend_report.json"
        report_path.write_text(json.dumps(trends, ensure_ascii=False, indent=2), encoding="utf-8")
        print(
            f"RESEARCH COMPLETE: source={trends['source']}; "
            f"videos={trends['videos_analyzed']}; theme={theme}; "
            f"channels={len(trends.get('top_channels', []))}"
        )
        for error in trends.get("research_errors", []):
            print(f"RESEARCH SOURCE WARNING: {error}")
        youtube_live = trends.get("source_coverage", {}).get("youtube_public_search", {}).get("videos", 0) > 0
        niche_rss_live = trends.get("source_coverage", {}).get("google_trends_rss", {}).get("nursery_relevant_items", 0) > 0
        niche_news_live = trends.get("source_coverage", {}).get("google_news_niche_rss", {}).get("items", 0) > 0
        public_social_live = (
            trends.get("source_coverage", {}).get("reddit_public_discussions", {}).get("items", 0) > 0
            or trends.get("source_coverage", {}).get("bluesky_public_search", {}).get("items", 0) > 0
        )
        if args.require_live_research and not (youtube_live or niche_rss_live or niche_news_live or public_social_live):
            print("RESEARCH FAILED: no live nursery-rhyme-specific evidence was found. Generic Google trends and rotating themes do not count.")
            return 2
        return 0
    if cfg.get("require_sung_vocals", True) and not audio_backend_configured():
        raise RuntimeError(
            "RENDER BLOCKED: no self-hosted ACE-Step API is configured. Set ACESTEP_API_URL "
            "to a running local ACE-Step 1.5 API server. The browser website is not "
            "an unattended API. Research and setup checks can run, but rendering must "
            "not create another placeholder video or spoken-audio track."
        )
    style="3d"
    style_used="3d-animated"
    if not shutil.which("blender"):
        raise RuntimeError("Blender is required. 2D fallback is disabled; no video will be produced.")
    print(f"Selected theme={theme}; research={trends['source']}; visual style=3d-animated")
    total=0
    # Environment variables alone must never enable uploads.
    publish = (
        os.getenv("ENABLE_PUBLISH", "false").lower() == "true"
        and not args.smoke_test
        and not args.dry_run
        and os.getenv("FORCE_DRY_RUN", "false").lower() != "true"
        and bool(cfg.get("publish_enabled", False))
        and bool(cfg.get("production_approved", False))
    )
    if publish and not os.getenv("YOUTUBE_REFRESH_TOKEN"):
        raise RuntimeError("Publishing requested but YouTube OAuth secrets are missing. Disable ENABLE_PUBLISH.")
    history = state.setdefault("creative_history", [])
    for lang in (["en"] if args.smoke_test else cfg.get("languages",["en","hi"])):
        for fmt in (["short"] if args.smoke_test else cfg.get("formats",["long","short"])):
            creative_seed = datetime.now(timezone.utc).date().isoformat() + "|" + lang + "|" + fmt + "|" + str(len(history)) + "|" + theme
            song = make_song(theme, lang, creative_seed, history, fmt=fmt, trend_report=trends)
            seconds=12 if args.smoke_test else int(cfg["long_duration_seconds"] if fmt=="long" else cfg["short_duration_seconds"])
            width,height=(int(cfg["width"]),int(cfg["height"])) if fmt=="long" else (720,1280)
            fps=int(cfg.get("fps",12))
            name=f"{datetime.now(timezone.utc).strftime('%Y%m%d')}_{lang}_{fmt}_{theme}_{song['signature'][:8]}"
            folder=outroot/name; folder.mkdir(parents=True,exist_ok=True)
            audio=folder/"audio.wav"
            voice=cfg.get("voice_en","en-us") if lang=="en" else cfg.get("voice_hi","hi")
            text=song["lyrics"]
            # Repeat the original refrain for the longer episode; short gets one compact pass.
            if fmt=="long": text=(text+"\n"+"\n".join(song["chorus"]))*3
            make_audio(text,audio,voice,seconds,float(cfg.get("music_volume",.12)),\n                       prompt=song["editing_direction"]["music_direction"],language=lang)
            vocal_stem=folder/"vocal.wav"
            instrumental_stem=folder/"instrumental.wav"
            model_report=classify_song_vs_speech(audio)
            (folder/"song_understanding.json").write_text(
                json.dumps(model_report,ensure_ascii=False,indent=2),encoding="utf-8"
            )
            song_check=assess_song_audio(
                audio,
                vocal_path=vocal_stem if vocal_stem.exists() else None,
                instrumental_path=instrumental_stem if instrumental_stem.exists() else None,
                model_understanding=model_report,
                human_listening_approved=bool(cfg.get("song_audio_human_approved",False)),
            )
            (folder/"song_quality.json").write_text(
                json.dumps(song_check,ensure_ascii=False,indent=2),encoding="utf-8"
            )
            if not song_check["production_approved"]:
                raise RuntimeError(
                    "SONG QUALITY REJECTED: this audio has not proven itself to be a publishable song. "
                    f"Classification={song_check['classification']}; failed={song_check['failed_checks']}. "
                    "Separate vocal/instrumental stems and human listening approval are required."
                )
            scene_video=folder/"scene.mp4"
            script=ROOT/"src/blender_scene.py"
            blender_run = subprocess.run(
                ["blender","-b","--python",str(script),"--",str(scene_video),theme,song["title"],
                 str(width),str(height),str(fps),str(seconds)],
                check=False,timeout=3300,capture_output=True,text=True
            )
            if blender_run.returncode != 0:
                raise RuntimeError(
                    "Blender 3D render failed.\\nSTDOUT:\\n" + blender_run.stdout[-12000:] +
                    "\\nSTDERR:\\n" + blender_run.stderr[-12000:]
                )
            # Blender's FFmpeg animation output may append the rendered frame range
            # (for example scene0001-0144.mp4) instead of using the requested basename.
            # Normalize the single generated scene file to the stable scene.mp4 path.
            if not scene_video.exists():
                candidates = sorted(folder.glob("scene*.mp4"))
                if len(candidates) == 1:
                    candidates[0].replace(scene_video)
            if not scene_video.exists() or scene_video.stat().st_size < 50000:
                raise RuntimeError(
                    "Blender exited but expected MP4 is missing or too small: " + str(scene_video) +
                    ". Files in output folder: " + str([p.name for p in folder.iterdir()])
                )
            thumb=folder/"thumbnail.jpg"
            subprocess.run(
                ["ffmpeg","-y","-hide_banner","-loglevel","error","-ss",str(min(2.0,seconds/4)),
                 "-i",str(scene_video),"-frames:v","1","-vf",f"scale={width}:{height}",str(thumb)],
                check=True,capture_output=True,text=True
            )
            video=folder/"video.mp4"
            render_video(scene_video,audio,song["lines"]+song["chorus"],video,seconds,width,height,fps)
            quality=validate_video(video,seconds,visual_style=style_used,expected_width=width,expected_height=height)
            metadata={"title":f"{song['title']} | Kids Nursery Rhyme | {lang.upper()}","description":song["description"]+"\n\nGenerated song candidate: audio and technical checks completed; visual, child-safety and final human review are still required before any public release.\n#nurseryrhymes #kidssongs #preschool",
                       "production_status":"candidate-requires-full-human-review","audio_type":"full-song-model-output","creative_quality":"not_assessed",
                       "theme":theme,"language":lang,"format":fmt,"visual_style":style_used,"duration_seconds":seconds,"quality_check":quality,
                       "creative_concept":song["concept"],"creative_signature":song["signature"],
                       "characters":song["characters"],"story_beats":song["story_beats"],
                       "editing_direction":song["editing_direction"],
                       "trend_source":trends["source"],"trend_sources":trends.get("source_coverage",{}),
                       "video":str(video.relative_to(ROOT)),"thumbnail":str(thumb.relative_to(ROOT))}
            (folder/"metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
            history.append({"signature":song["signature"],"concept":song["concept"],
                            "characters":song["characters"],"theme":theme,"language":lang,
                            "format":fmt,"created_at":datetime.now(timezone.utc).isoformat()})
            state["creative_history"] = history[-120:]
            total+=1; print(f"CREATED {video} ({seconds}s) concept={song['concept']}")
            if publish:
                privacy=cfg.get("privacy_status","private")
                video_id=upload_video(video,thumb,metadata["title"],metadata["description"],cfg.get("category_id","10"),lang,bool(cfg.get("made_for_kids",True)),privacy)
                state.setdefault("published",[]).append({"video_id":video_id,"title":metadata["title"],"created_at":datetime.now(timezone.utc).isoformat()})
                print(f"UPLOADED https://www.youtube.com/watch?v={video_id}")
    if cfg.get("analytics_enabled", False):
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
