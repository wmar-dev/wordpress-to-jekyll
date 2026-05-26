# CLI Contract: wordpress-to-jekyll

**Branch**: `001-wordpress-xml-to-jekyll` | **Date**: 2026-05-25

---

## Invocation

```
wordpress-to-jekyll convert <input> [<input> ...] --output <dir> [OPTIONS]
```

Or via module:

```
python -m wordpress_to_jekyll convert <input> [<input> ...] --output <dir> [OPTIONS]
```

---

## Commands

### `convert` (default and only command)

Convert one or more WordPress XML export files to Jekyll Markdown posts.

#### Positional Arguments

| Argument  | Description                                      |
|-----------|--------------------------------------------------|
| `input`   | One or more paths to WordPress XML export files  |

#### Options

| Flag                | Type     | Default      | Description                                                    |
|---------------------|----------|--------------|----------------------------------------------------------------|
| `--output`, `-o`    | `Path`   | **required** | Directory to write Jekyll post files into                      |
| `--drafts`          | `bool`   | `False`      | Include draft posts; written to `<output>/_drafts/`            |
| `--include-pages`   | `bool`   | `False`      | Include WordPress pages; written to `<output>/pages/`          |
| `--include-private` | `bool`   | `False`      | Include private posts alongside published posts                |
| `--no-manifest`     | `bool`   | `False`      | Suppress generation of `asset-manifest.json`                   |
| `--format`          | `choice` | `text`       | Output format: `text` (human-readable) or `json` (machine)     |
| `--overwrite`       | `bool`   | `False`      | Overwrite existing output files; default is to skip            |
| `--version`         | —        | —            | Print version and exit                                         |
| `--help`, `-h`      | —        | —            | Print help and exit                                            |

---

## Output Files

All paths are relative to `--output`.

| File                    | When created          | Description                                    |
|-------------------------|-----------------------|------------------------------------------------|
| `_posts/YYYY-MM-DD-slug.md` | Always (published posts) | One per published post                   |
| `_drafts/YYYY-MM-DD-slug.md`| With `--drafts`  | One per draft post                             |
| `pages/slug.md`         | With `--include-pages`| One per WordPress page                         |
| `conversion-report.json`| Always                | Structured warning log (empty array if clean)  |
| `asset-manifest.json`   | Unless `--no-manifest`| All referenced media URLs                      |

---

## Exit Codes

| Code | Meaning                                                  |
|------|----------------------------------------------------------|
| `0`  | All posts converted without warnings                     |
| `1`  | One or more posts had conversion warnings                |
| `2`  | Fatal error (malformed XML, unreadable input file, etc.) |

---

## stdout / stderr Behaviour

### `--format text` (default)

**stdout** — human-readable summary:
```
Converted:  142 posts
Skipped:     12 (10 drafts, 2 private)
Warnings:     3 posts had unconvertible content
Output:      /path/to/_posts/
Report:      /path/to/conversion-report.json
```

**stderr** — real-time progress and errors:
```
[WARN] post "my-post-slug": shortcode [gallery] preserved as raw HTML
[ERROR] XML parse error at line 4521: mismatched tag
```

### `--format json`

**stdout** — single JSON object:
```json
{
  "converted": 142,
  "skipped": 12,
  "warned": 3,
  "output_dir": "/path/to/_posts/",
  "warnings": [
    {
      "post_slug": "my-post-slug",
      "post_title": "My Post Title",
      "issue_type": "shortcode",
      "detail": "Shortcode [gallery ids=1,2,3] has no Markdown equivalent",
      "snippet": "[gallery ids=\"1,2,3\"]"
    }
  ]
}
```

**stderr** — empty (all output goes to stdout as JSON).

---

## `conversion-report.json` Schema

```json
{
  "input_files": ["export.xml"],
  "output_dir": "_posts/",
  "total_found": 154,
  "converted": 142,
  "skipped": 12,
  "warned": 3,
  "exit_code": 1,
  "warnings": [
    {
      "post_slug": "string",
      "post_title": "string",
      "issue_type": "shortcode | iframe | encoding_error | date_parse_error | slug_collision | other",
      "detail": "string",
      "snippet": "string (max 200 chars)"
    }
  ]
}
```

---

## `asset-manifest.json` Schema

```json
{
  "generated_at": "2026-05-25T12:00:00Z",
  "total_assets": 47,
  "assets": [
    {
      "url": "https://example.wordpress.com/wp-content/uploads/2017/01/photo.jpg",
      "asset_type": "image | document | video | audio | other",
      "post_slug": "my-post-slug"
    }
  ]
}
```

---

## Jekyll Front Matter Schema

Every output `.md` file begins with a YAML front matter block:

```yaml
---
layout: post
title: "Post Title Here"
date: 2017-01-15 10:30:00 +0000
author: "username"
categories:
  - Category One
  - Category Two
tags:
  - tag-one
  - tag-two
permalink: /2017/01/post-title-here/
---
```

Optional fields written when present:

```yaml
excerpt: "Optional excerpt text..."
```
