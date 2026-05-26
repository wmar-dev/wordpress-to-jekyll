# wordpress-to-jekyll

Convert WordPress XML exports (WXR format) to Jekyll Markdown posts with maximum fidelity.

## Install

Requires Python ≥ 3.14.

**From the git repository:**

```bash
git clone https://github.com/wmar-dev/wordpress-to-jekyll.git
cd wordpress-to-jekyll
uv pip install -e .
# or
pip install -e .
```

**Run without installing (uvx):**

```bash
uvx --from git+https://github.com/wmar-dev/wordpress-to-jekyll.git wordpress-to-jekyll convert export.xml --output .
```

## Usage

```bash
wordpress-to-jekyll convert export.xml --output _posts/
```

### Include drafts and pages

```bash
wordpress-to-jekyll convert export.xml --output . --drafts --include-pages
```

### Machine-readable output (for pipelines)

```bash
wordpress-to-jekyll convert export.xml --output _posts/ --format json
echo "exit: $?"
```

### Multiple input files

```bash
wordpress-to-jekyll convert part1.xml part2.xml --output _posts/
```

## Flags

| Flag              | Default  | Description                                             |
|-------------------|----------|---------------------------------------------------------|
| `--output`, `-o`  | required | Directory to write Jekyll post files into               |
| `--drafts`        | off      | Include draft and private posts (written to `_drafts/`) |
| `--include-pages` | off      | Include WordPress pages (written to `pages/`)           |
| `--no-manifest`   | off      | Suppress `asset-manifest.json` generation               |
| `--format`        | `text`   | Output format: `text` or `json`                         |
| `--overwrite`     | off      | Overwrite existing output files                         |

## Output files

| File                          | Description                                    |
|-------------------------------|------------------------------------------------|
| `_posts/YYYY-MM-DD-slug.md`   | One per published post                         |
| `_drafts/YYYY-MM-DD-slug.md`  | Draft posts (with `--drafts`)                  |
| `pages/slug.md`               | WordPress pages (with `--include-pages`)       |
| `conversion-report.json`      | Structured log of all conversion warnings      |
| `asset-manifest.json`         | All media URLs found in posts                  |

## Exit codes

| Code | Meaning                                              |
|------|------------------------------------------------------|
| `0`  | All posts converted without warnings                 |
| `1`  | One or more posts had conversion warnings            |
| `2`  | Fatal error (unreadable input, bad XML, etc.)        |

## Development

```bash
uv sync
uv run pytest
uv run ruff check .
uv run mypy .
```
