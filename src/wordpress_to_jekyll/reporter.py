from __future__ import annotations

import json
from pathlib import Path

from wordpress_to_jekyll.models import AssetReference, ConversionRun


def _run_to_dict(run: ConversionRun) -> dict[str, object]:
    return {
        "input_files": run.input_files,
        "output_dir": run.output_dir,
        "total_found": run.total_found,
        "converted": run.converted,
        "skipped": run.skipped,
        "warned": run.warned,
        "exit_code": run.exit_code,
        "warnings": [
            {
                "post_slug": w.post_slug,
                "post_title": w.post_title,
                "issue_type": w.issue_type,
                "detail": w.detail,
                "snippet": w.snippet,
            }
            for w in run.warnings
        ],
    }


def write_report(run: ConversionRun, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "conversion-report.json"
    data = _run_to_dict(run)
    report_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def write_manifest(assets: list[AssetReference], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = output_dir / "asset-manifest.json"
    data = {
        "total_assets": len(assets),
        "assets": [
            {
                "url": a.url,
                "asset_type": a.asset_type,
                "post_slug": a.post_slug,
            }
            for a in assets
        ],
    }
    manifest_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def format_run_json(run: ConversionRun) -> str:
    return json.dumps(_run_to_dict(run), indent=2, ensure_ascii=False)
