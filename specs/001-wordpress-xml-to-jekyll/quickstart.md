# Quickstart: WordPress XML to Jekyll CLI Converter

**Branch**: `001-wordpress-xml-to-jekyll` | **Date**: 2026-05-25

---

## Prerequisites

- Python ≥ 3.14
- `uv` (recommended) or `pip`

## Installation

```bash
# With uv (recommended)
uv pip install -e .

# With pip
pip install -e .
```

## Basic Usage

```bash
# Convert a WordPress export to Jekyll posts
wordpress-to-jekyll convert export.xml --output _posts/

# Include draft posts
wordpress-to-jekyll convert export.xml --output . --drafts

# Include pages as well
wordpress-to-jekyll convert export.xml --output . --drafts --include-pages

# Machine-readable output for pipelines
wordpress-to-jekyll convert export.xml --output _posts/ --format json
```

## Validate Output

After conversion, check the summary printed to stdout and inspect:

```
_posts/                        # Published posts as YYYY-MM-DD-slug.md
_drafts/                       # Draft posts (if --drafts used)
conversion-report.json         # Warnings for any partial conversions
asset-manifest.json            # All media URLs found in posts
```

## Run Tests

```bash
pytest
```

## Linting & Type Checking

```bash
ruff check .
mypy .
```
