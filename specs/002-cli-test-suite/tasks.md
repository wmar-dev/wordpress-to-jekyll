---
description: "Task list for CLI Converter Test Suite"
---

# Tasks: CLI Converter Test Suite

**Input**: Design documents from `specs/002-cli-test-suite/`

**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅

**Organization**: Tasks are grouped by user story. All tasks add files under `tests/` only — no source code is modified.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

---

## Phase 1: Setup

**Purpose**: Shared test infrastructure used by all user stories

- [x] T001 Create `tests/conftest.py` with shared fixtures: `sample_xml_path` (returns `Path` to `tests/fixtures/sample-export.xml`), `output_dir` (alias for `tmp_path`), and `make_xml_file` (helper that writes an inline XML string to a temp file and returns its `Path`)

**Checkpoint**: `pytest --collect-only` finds test files without errors.

---

## Phase 2: Foundational

**Purpose**: No foundational blocking tasks — all user story test files are independent.

*(No tasks — proceed directly to user story phases.)*

---

## Phase 3: User Story 1 — Unit Tests for Parser, Converter, Writer, Reporter (Priority: P1) 🎯 MVP

**Goal**: Each converter module has passing unit tests for its primary happy path and failure path.

**Independent Test**: `pytest tests/test_parser.py tests/test_converter.py tests/test_writer.py tests/test_reporter.py` — all pass.

### Implementation for User Story 1

- [x] T002 [P] [US1] Create `tests/test_parser.py`: test `parse_wxr` against `sample-export.xml` — assert 6 items yielded; assert first published post has correct `title`, `slug`, `date`, `status=PostStatus.PUBLISH`, `author`, `categories`, `tags`, `content_raw` non-empty; assert draft post has `status=PostStatus.DRAFT`; assert page has `post_type="page"`
- [x] T003 [P] [US1] Create `tests/test_converter.py`: use `make_xml_file` with a single published post containing known HTML (`<p>Hello <strong>world</strong></p><img src="https://example.com/img.jpg" />`); assert `convert_post` returns `JekyllPost` with `body` containing `**world**`; assert `front_matter` has keys `title`, `date`, `author`, `layout`; assert `assets` contains one entry with `asset_type="image"` and correct URL
- [x] T004 [P] [US1] Create `tests/test_writer.py`: build a minimal `JekyllPost` with known `filename`, `output_dir` pointing inside `tmp_path`, and `body` content; call `write_post`; assert file exists at `output_dir/filename`; assert file content matches `body`; assert calling `write_post` again without `overwrite=True` returns `False` and does not modify the file; assert calling with `overwrite=True` returns `True`
- [x] T005 [P] [US1] Create `tests/test_reporter.py`: build a `ConversionRun` with 2 converted, 1 warned, one `ConversionWarning`; call `write_report(run, tmp_path)`; assert `conversion-report.json` exists; load JSON and assert `converted==2`, `warned==1`, `warnings` list has one entry with correct `post_slug` and `issue_type`; separately test `write_manifest` with two `AssetReference` objects and assert `asset-manifest.json` has `total_assets==2` and correct entries

**Checkpoint**: All four test files pass with `pytest tests/test_parser.py tests/test_converter.py tests/test_writer.py tests/test_reporter.py`.

---

## Phase 4: User Story 2 — End-to-End CLI Tests (Priority: P2)

**Goal**: Subprocess-based CLI tests verify flags, exit codes, stdout/stderr, and output files.

**Independent Test**: `pytest tests/test_cli.py` — all pass in under 10 seconds.

### Implementation for User Story 2

- [x] T006 [US2] Create `tests/test_cli.py` with a `run_cli` helper that calls `subprocess.run(["wordpress-to-jekyll", "convert", ...], capture_output=True, text=True)` and returns the `CompletedProcess`; write these test functions:
  - `test_default_run`: runs against `sample-export.xml` with `--output tmp_path`; asserts 3 `.md` files in `_posts/`; asserts `conversion-report.json` exists; asserts `asset-manifest.json` exists; asserts exit code is 0 or 1
  - `test_drafts_flag`: runs with `--drafts`; asserts `_drafts/` directory contains at least 2 files (draft + private posts); asserts `_posts/` still contains published posts
  - `test_format_json`: runs with `--format json`; asserts stdout is valid JSON; asserts JSON has keys `converted`, `skipped`, `warned`, `warnings`; asserts stderr is empty
  - `test_no_manifest`: runs with `--no-manifest`; asserts `asset-manifest.json` does NOT exist in output dir
  - `test_missing_input`: runs with a non-existent file path; asserts exit code is 2

**Checkpoint**: `pytest tests/test_cli.py` passes with all 5 test functions green.

---

## Phase 5: User Story 3 — Edge Case Tests (Priority: P3)

**Goal**: Targeted tests for slug collision, empty slug, shortcode detection, and residual HTML warnings.

**Independent Test**: `pytest tests/test_edge_cases.py` — all pass.

### Implementation for User Story 3

- [x] T007 [US3] Create `tests/test_edge_cases.py` with these test functions (each uses `make_xml_file` with inline XML):
  - `test_slug_collision`: XML with two posts sharing the same date (`2017-01-01`) and slug (`my-post`); pass both through `parse_wxr` → `convert_post` → `resolve_filename` with a shared `seen` set; assert the two filenames are `2017-01-01-my-post.md` and `2017-01-01-my-post-2.md`
  - `test_empty_slug`: XML with one post where `<wp:post_name>` is empty; parse and convert; assert the output `filename` from `resolve_filename` is non-empty and does not start with `-`
  - `test_shortcode_warning`: XML with one post whose `content:encoded` contains `[gallery ids="1,2"]`; convert; assert `jekyll_post.warnings` contains at least one `ConversionWarning` with `issue_type="shortcode"` and snippet containing `gallery`
  - `test_residual_html_warning`: XML with one post whose `content:encoded` contains `<disk# from diskutil>`; convert; assert `jekyll_post.warnings` contains at least one `ConversionWarning` with `issue_type="residual_html"`
  - `test_private_as_draft`: XML with one post with `<wp:status>private</wp:status>`; parse; assert `status == PostStatus.PRIVATE`; convert with `output_base=tmp_path`; assert `jekyll_post.output_dir` ends with `_drafts`

**Checkpoint**: `pytest tests/test_edge_cases.py` passes with all 5 test functions green.

---

## Phase 6: Polish

**Purpose**: Full suite run and verification

- [x] T008 Run `pytest -v` from repository root and confirm all tests pass with exit code 0
- [x] T009 [P] Run `uv run ruff check tests/` and fix any style issues in test files
- [x] T010 [P] Run `uv run mypy tests/` and fix any type errors in test files

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately; T001 must complete before any test file can use shared fixtures
- **US1 (Phase 3)**: T002–T005 all depend on T001; they can run in parallel with each other
- **US2 (Phase 4)**: T006 depends on T001; independent of US1 test files
- **US3 (Phase 5)**: T007 depends on T001; independent of US1 and US2 test files
- **Polish (Phase 6)**: T008–T010 depend on all prior phases

### Parallel Opportunities

- T002, T003, T004, T005 can all be written in parallel after T001
- T006 and T007 can be written in parallel with each other and with T002–T005
- T009 and T010 can run in parallel after T008

---

## Parallel Example: Phase 3

```bash
# After T001, launch all US1 test files simultaneously:
Task: "Create tests/test_parser.py"    (T002)
Task: "Create tests/test_converter.py" (T003)
Task: "Create tests/test_writer.py"    (T004)
Task: "Create tests/test_reporter.py"  (T005)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 3: US1 unit tests (T002–T005)
3. **STOP and VALIDATE**: `pytest tests/test_parser.py tests/test_converter.py tests/test_writer.py tests/test_reporter.py` — all green

### Incremental Delivery

1. T001 → conftest.py ready
2. T002–T005 in parallel → unit tests for all 4 modules
3. T006 → end-to-end CLI tests
4. T007 → edge case tests
5. T008–T010 → full suite pass + lint/type check

---

## Notes

- `[P]` tasks = different files, no dependencies on incomplete tasks
- All test output goes to `tmp_path` — no files left in repo after test run
- The `make_xml_file` fixture in `conftest.py` is the key enabler for edge-case tests; it must be correct before T007
- No source code is modified in this feature — only `tests/` files are added
