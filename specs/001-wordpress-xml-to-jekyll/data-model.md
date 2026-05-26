# Data Model: WordPress XML to Jekyll CLI Converter

**Branch**: `001-wordpress-xml-to-jekyll` | **Date**: 2026-05-25

---

## Entities

### WpPost

Represents a single item parsed from the WXR XML.

| Field         | Type            | Source (WXR XPath)                        | Notes                                  |
|---------------|-----------------|-------------------------------------------|----------------------------------------|
| `title`       | `str`           | `title`                                   | Raw text; strip CDATA wrapper          |
| `slug`        | `str`           | `wp:post_name`                            | URL slug; used in output filename      |
| `date`        | `datetime`      | `wp:post_date_gmt` or `pubDate`           | Parsed to `datetime`; UTC assumed      |
| `status`      | `PostStatus`    | `wp:status`                               | `publish`, `draft`, `private`, `trash` |
| `post_type`   | `str`           | `wp:post_type`                            | `post`, `page`, `attachment`, etc.     |
| `content_raw` | `str`           | `content:encoded`                         | Raw HTML body; may contain shortcodes  |
| `excerpt`     | `str \| None`   | `excerpt:encoded`                         | Optional HTML excerpt                  |
| `author`      | `str`           | `dc:creator`                              | Login name of the author               |
| `categories`  | `list[str]`     | `category[domain=category]`               | Category display names                 |
| `tags`        | `list[str]`     | `category[domain=post_tag]`               | Tag display names                      |
| `permalink`   | `str \| None`   | `link`                                    | Original WordPress permalink           |

**Validation rules**:
- `slug` MUST be non-empty; if empty, derive from `title` by slugifying.
- `date` MUST be parseable; if not, warn and use `1970-01-01` as sentinel.
- `status` values outside the known set are treated as `private`.

---

### PostStatus (enum)

```
PUBLISH  — included in _posts/ output by default
DRAFT    — included in _drafts/ only if --drafts flag is set
PRIVATE  — excluded unless --include-private flag is set
TRASH    — always excluded
```

---

### JekyllPost

The in-memory representation of a converted post, ready to be serialized.

| Field          | Type          | Derived from         | Notes                                       |
|----------------|---------------|----------------------|---------------------------------------------|
| `front_matter` | `dict`        | `WpPost` fields      | Serialized to YAML block at top of file     |
| `body`         | `str`         | `content_raw`        | HTML→Markdown converted body                |
| `filename`     | `str`         | `date` + `slug`      | `YYYY-MM-DD-slug.md`; collision-suffixed    |
| `output_dir`   | `Path`        | CLI `--output` flag  | `_posts/` or `_drafts/`                     |
| `warnings`     | `list[ConversionWarning]` | conversion step | Warnings for unconvertible fragments  |

**Front matter keys** (minimum required):
```yaml
layout:     post
title:      "..."
date:       YYYY-MM-DD HH:MM:SS +0000
author:     "..."
categories: [...]
tags:       [...]
permalink:  "..."
```

---

### ConversionWarning

A structured record of anything that could not be fully converted.

| Field        | Type  | Notes                                                              |
|--------------|-------|--------------------------------------------------------------------|
| `post_slug`  | `str` | Slug of the post containing the issue                              |
| `post_title` | `str` | Title for human readability                                        |
| `issue_type` | `str` | e.g., `shortcode`, `iframe`, `encoding_error`, `date_parse_error` |
| `detail`     | `str` | Description of the specific issue                                  |
| `snippet`    | `str` | First 200 chars of the problematic content                         |

---

### AssetReference

A media URL found within post content.

| Field       | Type  | Notes                                          |
|-------------|-------|------------------------------------------------|
| `url`       | `str` | Absolute URL of the asset                      |
| `asset_type`| `str` | `image`, `document`, `video`, `audio`, `other` |
| `post_slug` | `str` | Slug of the post referencing this asset        |

**Detection rules**:
- `<img src="...">` → `image`
- `<a href="...">` where href matches common doc extensions (`.pdf`, `.doc`, `.zip`) → `document`
- `<video src="...">` or `<source src="...">` → `video`
- `<audio src="...">` → `audio`
- All others → `other`

---

### ConversionRun

Aggregated result of a full conversion run (written to `conversion-report.json`).

| Field              | Type                    | Notes                              |
|--------------------|-------------------------|------------------------------------|
| `input_files`      | `list[str]`             | Input file paths                   |
| `output_dir`       | `str`                   | Resolved output directory          |
| `total_found`      | `int`                   | Total items in XML                 |
| `converted`        | `int`                   | Successfully converted posts       |
| `skipped`          | `int`                   | Excluded by status/flags           |
| `warned`           | `int`                   | Converted with warnings            |
| `warnings`         | `list[ConversionWarning]`| All warnings from the run         |
| `exit_code`        | `int`                   | 0 = clean, 1 = warnings present    |

---

## State Transitions

```
WXR item parsed
      │
      ▼
 PostStatus?
      │
  ┌───┴──────────┬──────────────┐
TRASH         PRIVATE/DRAFT   PUBLISH
  │         (w/o flag)    (or DRAFT w/ --drafts)
  ▼               │               │
skipped        skipped        convert
                               │
                    ┌──────────┴──────────┐
               clean output         output + warnings
                    │                     │
              JekyllPost            JekyllPost
              (no warnings)       + ConversionWarning(s)
```
