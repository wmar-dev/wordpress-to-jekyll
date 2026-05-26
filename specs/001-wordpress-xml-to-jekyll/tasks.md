---
description: "Task list for WordPress XML to Jekyll CLI Converter"
---

# Tasks: WordPress XML to Jekyll CLI Converter

**Input**: Design documents from `specs/001-wordpress-xml-to-jekyll/`

**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/cli-contract.md ✅

**Tests**: Not requested — test tasks omitted.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup

**Purpose**: Project initialization and package structure

- [x] T001 Initialize `src/wordpress_to_jekyll/` package: create `src/wordpress_to_jekyll/__init__.py` with version string
- [x] T002 [P] Create `src/wordpress_to_jekyll/__main__.py` as entry point that calls `cli.main()`
- [x] T003 [P] Create `src/wordpress_to_jekyll/models.py` with dataclasses: `WpPost`, `PostStatus`, `JekyllPost`, `ConversionWarning`, `AssetReference`, `ConversionRun` per data-model.md
- [x] T004 Update `pyproject.toml`: add `markdownify`, `lxml`, `PyYAML` as dependencies; add `[project.scripts]` entry `wordpress-to-jekyll = "wordpress_to_jekyll.cli:main"`; add `ruff`, `mypy`, `pytest` as dev dependencies
- [x] T005 [P] Create `tests/` directory with `tests/__init__.py` and `tests/fixtures/` directory
- [x] T006 [P] Create minimal WXR fixture `tests/fixtures/sample-export.xml` with 3 published posts, 1 draft, 1 private, 1 page, varied content (HTML, shortcodes, images)

**Checkpoint**: Package installs with `pip install -e .`; `wordpress-to-jekyll --help` runs without error.

---

## Phase 2: Foundational

**Purpose**: Core infrastructure that all user stories depend on

⚠️ **CRITICAL**: No user story work can begin until this phase is complete.

- [x] T007 Implement `src/wordpress_to_jekyll/parser.py`: `iterparse`-based WXR streaming parser using `lxml`; yields `WpPost` instances; handles `wp:`, `content:`, `dc:` namespaces; uses `recover=True` XMLParser; emits `ConversionWarning` for date parse failures and encoding issues
- [x] T008 [P] Implement slug-collision resolver in `src/wordpress_to_jekyll/models.py`: `resolve_filename(post, seen)` appends `-2`, `-3` to duplicate `YYYY-MM-DD-slug` names; deterministic and idempotent
- [x] T009 [P] Implement `src/wordpress_to_jekyll/converter.py`: `convert_post(post) -> JekyllPost`; uses `markdownify` for HTML→Markdown body; uses `PyYAML` to serialize front matter dict; detects residual HTML tags post-conversion and emits `ConversionWarning` per occurrence
- [x] T010 Implement `src/wordpress_to_jekyll/writer.py`: `write_post(jekyll_post, output_dir)` writes `.md` file to `_posts/` or `_drafts/` under `output_dir`; MUST NOT write outside `output_dir`; respects `--overwrite` flag (skip existing files by default)
- [x] T011 [P] Implement `src/wordpress_to_jekyll/reporter.py`: `write_report(run, output_dir)` writes `conversion-report.json`; `write_manifest(assets, output_dir)` writes `asset-manifest.json` with `generated_at` timestamp suppressed for idempotency (use input file mtime or omit)

**Checkpoint**: Each module importable; `parser.py` can stream `sample-export.xml` and yield `WpPost` objects; `converter.py` converts a `WpPost` to `JekyllPost` with valid front matter.

---

## Phase 3: User Story 1 — Convert WordPress Export to Jekyll Posts (Priority: P1) 🎯 MVP

**Goal**: Full end-to-end conversion of published posts to `YYYY-MM-DD-slug.md` files with valid Jekyll front matter and Markdown body.

**Independent Test**: `wordpress-to-jekyll convert tests/fixtures/sample-export.xml --output /tmp/test-out/` produces one `.md` per published post, correctly named, with valid YAML front matter and non-empty Markdown body. Zero files written for draft/private posts.

### Implementation for User Story 1

- [x] T012 [US1] Implement `src/wordpress_to_jekyll/cli.py`: `argparse` setup with `convert` subcommand; wire `--output` (required), `--drafts`, `--include-pages`, `--include-private`, `--no-manifest`, `--format` (choices: `text`/`json`), `--overwrite` flags per cli-contract.md; implement `main()` entry point
- [x] T013 [US1] Wire the conversion pipeline in `cli.py` `convert` handler: stream posts via `parser.py` → filter by `PostStatus` and flags → `converter.py` → resolve filename collision → `writer.py`; accumulate `ConversionRun` totals
- [x] T014 [US1] Implement asset extraction in `converter.py`: scan `content_raw` HTML for `<img>`, `<a>`, `<video>`, `<audio>` tags; classify by `asset_type` per data-model.md; attach `AssetReference` list to `JekyllPost`
- [x] T015 [US1] Implement stdout summary (text format) in `cli.py`: print converted/skipped/warned counts and output path on success per cli-contract.md; print `[WARN]` lines to stderr for each `ConversionWarning`
- [x] T016 [US1] Implement exit code logic in `cli.py`: exit 0 if no warnings, exit 1 if any warnings, exit 2 on fatal error (XML parse failure, unreadable input, output dir not writable)

**Checkpoint**: User Story 1 fully functional. `wordpress-to-jekyll convert sample-export.xml --output _posts/` converts all published posts, skips drafts/private, writes `conversion-report.json`, exits 0 on clean run.

---

## Phase 4: User Story 2 — Inspect Conversion Results and Warnings (Priority: P2)

**Goal**: Structured summary output + `conversion-report.json` for every run; `--format json` emits everything to stdout as a single JSON object.

**Independent Test**: Run converter against fixture with a shortcode in one post; verify `conversion-report.json` lists that post with `issue_type: shortcode`; verify `--format json` emits valid JSON to stdout with the same warnings and exits with code 1.

### Implementation for User Story 2

- [x] T017 [US2] Implement `--format json` output mode in `cli.py`: serialize `ConversionRun` to JSON and write to stdout; suppress all other stdout/stderr output in JSON mode; exit code logic unchanged
- [x] T018 [US2] Ensure `reporter.py` `write_report()` always writes `conversion-report.json` even on clean runs (empty `warnings` array); validate JSON schema matches cli-contract.md definition
- [x] T019 [US2] Add shortcode detection to `converter.py`: regex scan for `[shortcode ...]` patterns in `content_raw` after HTML→Markdown conversion; emit `ConversionWarning` with `issue_type: shortcode` and snippet

**Checkpoint**: User Stories 1 and 2 both independently functional. `--format json` output is valid JSON. `conversion-report.json` always present after a run.

---

## Phase 5: User Story 3 — Asset Manifest Generation (Priority: P3)

**Goal**: `asset-manifest.json` written to `--output` listing all unique media URLs grouped by type; suppressible with `--no-manifest`.

**Independent Test**: Run converter against fixture containing posts with `<img>` tags; verify `asset-manifest.json` lists each unique URL once, with correct `asset_type` and `post_slug`; verify `--no-manifest` skips the file entirely.

### Implementation for User Story 3

- [x] T020 [US3] Wire asset manifest generation in `cli.py` `convert` handler: collect all `AssetReference` objects from converted posts; deduplicate by URL; pass to `reporter.py` `write_manifest()` unless `--no-manifest` flag is set
- [x] T021 [US3] Validate `asset-manifest.json` output in `reporter.py`: ensure `total_assets` count matches deduplicated list length; omit `generated_at` field (or set to fixed value) to preserve idempotency; validate schema matches cli-contract.md

**Checkpoint**: All three user stories independently functional. `asset-manifest.json` produced on standard run; absent when `--no-manifest` passed.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Hardening, edge cases, and documentation

- [x] T022 [P] Handle `--drafts` flag end-to-end: ensure draft posts are written to `<output>/_drafts/YYYY-MM-DD-slug.md` and counted separately in summary and report
- [x] T023 [P] Handle `--include-pages` flag: filter `wp:post_type == page` items in `parser.py`; write to `<output>/pages/slug.md` with `layout: page` front matter
- [x] T024 [P] Handle slug-empty edge case in `parser.py`: if `wp:post_name` is empty, derive slug from `title` by lowercasing, stripping non-alphanumeric, replacing spaces with `-`
- [x] T025 [P] Handle multiple input files: loop over all positional `input` args in `cli.py`; accumulate into single `ConversionRun`; deduplicate asset manifest across files
- [x] T026 Write `README.md` with install instructions, basic usage examples, flag reference, and description of output files
- [x] T027 [P] Run `ruff check .` and `mypy .` against the full codebase; fix all reported issues
- [x] T028 Run `quickstart.md` validation: install the package, run against `sample-export.xml`, verify output matches expected structure

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion — **blocks all user stories**
- **User Story 1 (Phase 3)**: Depends on Phase 2 — no dependency on US2 or US3
- **User Story 2 (Phase 4)**: Depends on Phase 2 — builds on US1 CLI infrastructure (T012–T016 must be complete)
- **User Story 3 (Phase 5)**: Depends on Phase 2 — builds on US1 asset extraction (T014 must be complete)
- **Polish (Phase 6)**: Depends on all user story phases complete

### User Story Dependencies

- **US1 (P1)**: Can start immediately after Phase 2
- **US2 (P2)**: Requires US1 CLI wiring (T012, T013) to be complete before T017
- **US3 (P3)**: Requires US1 asset extraction (T014) to be complete before T020

### Within Each Phase

- Models before services (T003 before T007–T009)
- Parser before converter before writer (T007 → T009 → T010)
- CLI wiring (T012) before pipeline wiring (T013)

### Parallel Opportunities

- T002, T003, T005, T006 can all run in parallel after T001
- T008, T009, T011 can run in parallel after T007
- T022, T023, T024, T025, T027 can all run in parallel in Phase 6

---

## Parallel Example: Phase 2

```bash
# After T007 (parser) is complete, launch in parallel:
Task: "Implement slug-collision resolver in src/wordpress_to_jekyll/models.py" (T008)
Task: "Implement converter.py" (T009)
Task: "Implement reporter.py" (T011)
# Then sequentially:
Task: "Implement writer.py" (T010) — after T009
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: `wordpress-to-jekyll convert sample-export.xml --output /tmp/out/` — inspect output
5. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → core pipeline ready
2. User Story 1 → published posts convert cleanly (MVP)
3. User Story 2 → structured reporting + JSON mode
4. User Story 3 → asset manifest
5. Polish → edge cases, docs, lint/type checks

---

## Notes

- `[P]` tasks = different files, no dependencies on incomplete tasks
- `[Story]` label maps each task to its user story for traceability
- Each user story is independently completable and testable after Phase 2
- Idempotency is a hard requirement: same input must always produce byte-identical output
- The `asset-manifest.json` `generated_at` field MUST be omitted or derived from input (not wall clock) to preserve idempotency
