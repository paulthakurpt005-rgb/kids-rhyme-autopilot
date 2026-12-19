from __future__ import annotations

"""Read-only setup report for the nursery-rhyme automation project."""

import argparse
import importlib.util
import json
import shutil
from pathlib import Path

import yaml
from .audio import audio_backend_configured


ROOT = Path(__file__).resolve().parents[1]


def _module_available(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def build_preflight(root: Path = ROOT) -> dict:
    config_path = root / "config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))["project"]
    blender = bool(shutil.which("blender"))
    ffmpeg = bool(shutil.which("ffmpeg"))
    base_modules = {
        "yaml": _module_available("yaml"),
        "PIL": _module_available("PIL"),
        "numpy": _module_available("numpy"),
    }
    clap_modules = {
        "torch": _module_available("torch"),
        "transformers": _module_available("transformers"),
    }
    publishing_disabled = not bool(config.get("publish_enabled", False))
    production_approved = bool(config.get("production_approved", False))
    vocals_required = bool(config.get("require_sung_vocals", True))
    research_ready = all(base_modules.values())
    song_judge_ready = all(clap_modules.values())
    ace_api_configured = audio_backend_configured()
    # The client code is integrated, but no cloud runtime has yet been
    # provisioned or benchmarked. An environment URL alone is not proof
    # that the model server is healthy or that the selected model fits.
    model_server_benchmarked = False
    render_prerequisites = {
        "self_hosted_acestep_api_configured": ace_api_configured,
        "ace_step_api_client_integrated": True,
        "model_server_benchmarked": model_server_benchmarked,
        "approved_full_song_engine_integrated": False,
        "audio_engine_ready": False,
        "blender_installed": blender,
        "ffmpeg_installed": ffmpeg,
        "local_clap_dependencies_installed": song_judge_ready,
        "sung_vocals_required": vocals_required,
    }
    render_ready = all(
        render_prerequisites[key]
        for key in (
            "self_hosted_acestep_api_configured",
            "model_server_benchmarked",
            "blender_installed",
            "ffmpeg_installed",
            "local_clap_dependencies_installed",
        )
    )
    production_ready = render_ready and production_approved
    return {
        "project": config.get("name", "kids-rhyme-autopilot"),
        "branch_policy": "work on rebuild branch; do not merge to main before review",
        "research_ready": research_ready,
        "research_dependencies": base_modules,
        "trend_research_sources_may_be_unavailable": True,
        "creative_briefs_available": True,
        "visual_mode": config.get("visual_style"),
        "visual_renderer": "procedural prototype only; not approved for production",
        "blender_available": blender,
        "ffmpeg_available": ffmpeg,
        "audio_engine_config": config.get("audio_engine"),
        "approved_full_song_engine_integrated": False,
        "self_hosted_acestep_api_configured": ace_api_configured,
        "audio_engine_ready": False,
        "local_song_understanding_dependencies": clap_modules,
        "song_judge_ready": song_judge_ready,
        "render_prerequisites": render_prerequisites,
        "render_ready": render_ready,
        "production_approved": production_approved,
        "production_ready": production_ready,
        "publishing_enabled": not publishing_disabled,
        "publishing_disabled": publishing_disabled,
        "scheduled_automation_enabled": False,
        "owner_actions": [
            "Provision a free Kaggle Notebook GPU runtime (phone verification is required for GPU access; no payment card is documented as required).",
            "Run the ACE-Step 1.5 XL/Turbo benchmark in Kaggle; verify actual GPU, VRAM, model load, API health, and English/Hindi outputs before connecting the runtime.",
            "Kaggle sessions are temporary and quota-limited; do not treat a notebook as a permanent API server. Keep any Kaggle token or YouTube OAuth secret out of Git.",
            "Do not add billing, payment cards, paid API keys, hosted API tokens, or enable public publishing.",
        ],
        "note": (
            "A successful preflight is a setup report only. It does not prove that "
            "a good song or production-quality 3D animation can be generated."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Show project setup readiness.")
    parser.add_argument("--json", type=Path, help="Optional path for JSON report.")
    args = parser.parse_args()
    report = build_preflight()
    output = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(output, encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
