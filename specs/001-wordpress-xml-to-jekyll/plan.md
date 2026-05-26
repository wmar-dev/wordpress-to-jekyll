# Implementation Plan: WordPress XML to Jekyll CLI Converter

**Branch**: `001-wordpress-xml-to-jekyll` | **Date**: 2026-05-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-wordpress-xml-to-jekyll/spec.md`

## Summary

Convert WordPress WXR XML exports into Jekyll-compatible Markdown posts via a Python CLI.
The tool streams XML with `iterparse`, converts HTML bodies to Markdown via `markdownify`,
serializes YAML front matter via `PyYAML`, and emits structured JSON reports for pipeline
integration. Design priority: zero silent data loss, idempotent output, minimal dependencies.

## Technical Context

**Language/Version**: Python 3.14

**Primary Dependencies**:

- `markdownify` — HTML→Markdown conversion (pure Python, de-facto standard)
- `PyYAML` — YAML front matter serialization (de-facto standard)
- `lxml` — XML parsing (C extension, de-facto standard, faster XPath + iterparse)
- `argparse` — CLI (stdlib)
- `pytest` — testing (dev dependency)
- `ruff` — linting (dev dependency)
- `mypy` — type checking (dev dependency)

**Storage**: Filesystem only — reads input XML file(s), writes `.md` files + JSON reports.

**Testing**: `pytest` from repository root; tests in `tests/`

**Target Platform**: Local developer machine (macOS/Linux/Windows)

**Project Type**: CLI tool

**Performance Goals**: 500-post export completes in under 60 seconds on standard hardware.
Achieved via `iterparse` streaming (O(1) memory per post) and synchronous processing.

**Constraints**: Output MUST be byte-identical across runs (idempotency). Tool MUST NOT
write outside `--output`. Exit code MUST be non-zero on any warning.

**Scale/Scope**: Designed for single-user migration runs; no concurrency requirements.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle                      | Status  | Notes                                                              |
|--------------------------------|---------|--------------------------------------------------------------------|
| I. Fidelity-First              | ✅ PASS | All posts produced; unconvertible content preserved as raw HTML    |
| II. Idempotent & Reproducible  | ✅ PASS | Same input → byte-identical output by design                       |
| III. Fail Loudly               | ✅ PASS | Non-zero exit on warnings; `conversion-report.json` always written |
| IV. Single-Responsibility CLI  | ✅ PASS | One `convert` subcommand; each flag does one thing                 |
| V. Simplicity Over Abstraction | ✅ PASS | Flat module structure; abstractions justified by scope             |

**Post-design re-check**: All principles still hold after Phase 1 design. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-wordpress-xml-to-jekyll/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── cli-contract.md  # CLI interface contract
└── tasks.md             # Phase 2 output (/speckit-tasks command)
```

### Source Code (repository root)

```text
src/
└── wordpress_to_jekyll/
    ├── __init__.py
    ├── __main__.py          # Entry point: python -m wordpress_to_jekyll
    ├── cli.py               # argparse setup and subcommand dispatch
    ├── parser.py            # WXR XML streaming parser → WpPost
    ├── converter.py         # WpPost → JekyllPost (HTML→MD, front matter)
    ├── writer.py            # JekyllPost → filesystem (.md files)
    ├── reporter.py          # ConversionRun → conversion-report.json + asset-manifest.json
    └── models.py            # Dataclasses: WpPost, JekyllPost, ConversionWarning, etc.

tests/
├── fixtures/
│   ├── sample-export.xml    # Minimal valid WXR fixture
│   └── sample-export-large.xml  # Larger fixture for performance tests
├── test_parser.py
├── test_converter.py
├── test_writer.py
├── test_reporter.py
└── test_cli.py              # End-to-end CLI integration tests
```

**Structure Decision**: Single flat package under `src/wordpress_to_jekyll/`. One module
per responsibility (parser, converter, writer, reporter, CLI). No sub-packages needed at
this scope.

## Complexity Tracking

> No constitution violations — this section is intentionally empty.
