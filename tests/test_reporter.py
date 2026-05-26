from __future__ import annotations

import json
from pathlib import Path

from wordpress_to_jekyll.models import AssetReference, ConversionRun, ConversionWarning
from wordpress_to_jekyll.reporter import write_manifest, write_report


def _make_run() -> ConversionRun:
    return ConversionRun(
        input_files=["export.xml"],
        output_dir="/tmp/out",
        total_found=3,
        converted=2,
        skipped=0,
        warned=1,
        warnings=[
            ConversionWarning(
                post_slug="my-post",
                post_title="My Post",
                issue_type="shortcode",
                detail="Shortcode not converted",
                snippet="[gallery]",
            )
        ],
        exit_code=1,
    )


def _make_assets() -> list[AssetReference]:
    return [
        AssetReference(
            url="https://example.com/a.jpg", asset_type="image", post_slug="p1"
        ),
        AssetReference(
            url="https://example.com/b.pdf", asset_type="document", post_slug="p2"
        ),
    ]


def test_write_report_creates_file(tmp_path: Path) -> None:
    run = _make_run()
    write_report(run, tmp_path)
    assert (tmp_path / "conversion-report.json").exists()


def test_write_report_content(tmp_path: Path) -> None:
    run = _make_run()
    write_report(run, tmp_path)
    data = json.loads(
        (tmp_path / "conversion-report.json").read_text(encoding="utf-8")
    )
    assert data["converted"] == 2
    assert data["warned"] == 1
    assert len(data["warnings"]) == 1
    assert data["warnings"][0]["post_slug"] == "my-post"
    assert data["warnings"][0]["issue_type"] == "shortcode"


def test_write_manifest_creates_file(tmp_path: Path) -> None:
    write_manifest(_make_assets(), tmp_path)
    assert (tmp_path / "asset-manifest.json").exists()


def test_write_manifest_content(tmp_path: Path) -> None:
    write_manifest(_make_assets(), tmp_path)
    data = json.loads(
        (tmp_path / "asset-manifest.json").read_text(encoding="utf-8")
    )
    assert data["total_assets"] == 2
    urls = [e["url"] for e in data["assets"]]
    assert "https://example.com/a.jpg" in urls
    assert "https://example.com/b.pdf" in urls
