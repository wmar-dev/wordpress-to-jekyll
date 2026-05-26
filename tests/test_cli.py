from __future__ import annotations

import json
import subprocess
from pathlib import Path


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["wordpress-to-jekyll", "convert", *args],
        capture_output=True,
        text=True,
    )


def test_default_run(sample_xml_path: Path, tmp_path: Path) -> None:
    result = run_cli(str(sample_xml_path), "--output", str(tmp_path))
    assert result.returncode in (0, 1)
    md_files = list((tmp_path / "_posts").glob("*.md"))
    assert len(md_files) == 3
    assert (tmp_path / "conversion-report.json").exists()
    assert (tmp_path / "asset-manifest.json").exists()


def test_drafts_flag(sample_xml_path: Path, tmp_path: Path) -> None:
    result = run_cli(str(sample_xml_path), "--output", str(tmp_path), "--drafts")
    assert result.returncode in (0, 1)
    drafts = list((tmp_path / "_drafts").glob("*.md"))
    assert len(drafts) >= 2
    posts = list((tmp_path / "_posts").glob("*.md"))
    assert len(posts) >= 1


def test_format_json(sample_xml_path: Path, tmp_path: Path) -> None:
    result = run_cli(
        str(sample_xml_path), "--output", str(tmp_path), "--format", "json"
    )
    assert result.returncode in (0, 1)
    data = json.loads(result.stdout)
    for key in ("converted", "skipped", "warned", "warnings"):
        assert key in data
    assert result.stderr == ""


def test_no_manifest(sample_xml_path: Path, tmp_path: Path) -> None:
    result = run_cli(str(sample_xml_path), "--output", str(tmp_path), "--no-manifest")
    assert result.returncode in (0, 1)
    assert not (tmp_path / "asset-manifest.json").exists()


def test_missing_input(tmp_path: Path) -> None:
    result = run_cli("/nonexistent/path/export.xml", "--output", str(tmp_path))
    assert result.returncode == 2
