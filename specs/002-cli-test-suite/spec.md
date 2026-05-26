# Feature Specification: CLI Converter Test Suite

**Feature Branch**: `002-cli-test-suite`

**Created**: 2026-05-25

**Status**: Draft

**Input**: User description: "add a test suite for the cli converter"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Verify Core Conversion Behaviour (Priority: P1)

A developer working on the converter wants to run an automated test suite to confirm that the parser, converter, writer, and reporter each behave correctly in isolation, so regressions are caught immediately when code changes.

**Why this priority**: Core correctness of the conversion pipeline must be verified before anything else; without this, no other test story adds value.

**Independent Test**: Run `pytest tests/` and verify at least one test exists for each of: parsing a WXR fixture, converting a post to Markdown, writing a post to disk, and generating a conversion report. All tests pass.

**Acceptance Scenarios**:

1. **Given** a valid WXR XML fixture file, **When** the parser processes it, **Then** it yields the correct number of `WpPost` objects with accurate title, slug, date, status, categories, tags, author, and content fields.

2. **Given** a `WpPost` with known HTML content, **When** the converter processes it, **Then** the resulting Jekyll post has valid YAML front matter and a non-empty Markdown body that faithfully represents the original content.

3. **Given** a converted `JekyllPost`, **When** the writer saves it to a temporary output directory, **Then** a correctly named `YYYY-MM-DD-slug.md` file exists at the expected path with the expected content.

4. **Given** a completed `ConversionRun` with warnings, **When** the reporter writes the report, **Then** `conversion-report.json` is present, valid JSON, and contains the expected warning records matching the schema.

---

### User Story 2 - Verify CLI End-to-End Behaviour (Priority: P2)

A developer wants end-to-end tests that invoke the CLI as a subprocess against the existing WXR fixture, verifying that flags, exit codes, stdout/stderr output, and output files all behave as specified.

**Why this priority**: Integration tests catch wiring bugs that unit tests miss; the CLI is the primary user-facing surface.

**Independent Test**: Run `pytest tests/test_cli.py` and verify that end-to-end scenarios (published posts only, with `--drafts`, `--format json`, `--no-manifest`) all pass, producing the correct files and exit codes.

**Acceptance Scenarios**:

1. **Given** the sample WXR fixture, **When** the CLI runs with `--output <tmpdir>`, **Then** the correct number of `.md` files appear in `_posts/`, `conversion-report.json` is written, `asset-manifest.json` is written, and the exit code is 0 or 1 depending on whether warnings exist.

2. **Given** the sample fixture containing draft/private posts, **When** the CLI runs with `--drafts`, **Then** those posts appear in `_drafts/` and the converted count in stdout increases accordingly.

3. **Given** the sample fixture, **When** the CLI runs with `--format json`, **Then** stdout is valid JSON matching the expected schema, and no human-readable text is written to stdout.

4. **Given** the sample fixture, **When** the CLI runs with `--no-manifest`, **Then** `asset-manifest.json` is absent from the output directory.

5. **Given** a non-existent input file path, **When** the CLI runs, **Then** the exit code is 2 and an error message is present.

---

### User Story 3 - Verify Edge Case Handling (Priority: P3)

A developer wants tests for known edge cases — slug collisions, empty slugs, shortcode detection, residual HTML warnings — to confirm they are handled safely and reported correctly.

**Why this priority**: Edge cases are the most likely source of silent failures in a migration tool; verifying them gives confidence in fidelity guarantees.

**Independent Test**: Run `pytest tests/test_edge_cases.py` and verify all edge case scenarios pass.

**Acceptance Scenarios**:

1. **Given** two posts with the same date and slug, **When** both are converted, **Then** the second post's filename is suffixed with `-2` and both files are written without overwriting each other.

2. **Given** a post with an empty `wp:post_name` field, **When** the converter processes it, **Then** a slug is derived from the post title and the output filename is non-empty and valid.

3. **Given** a post whose HTML content contains a WordPress shortcode, **When** the converter processes it, **Then** a `ConversionWarning` with `issue_type: shortcode` is produced and the shortcode text is preserved in the output body.

4. **Given** a post whose HTML content contains angle-bracket constructs that are not real HTML tags (e.g. `<disk# from diskutil>`), **When** the converter processes it, **Then** a `ConversionWarning` with `issue_type: residual_html` is produced.

---

### Edge Cases

- What happens if the WXR fixture file is empty or malformed XML?
- What if a post's date field is missing or unparseable?
- What if the output directory is not writable?
- What if two posts produce the same filename after slug derivation?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The test suite MUST cover the parser module: parsing a valid WXR file yields the expected `WpPost` objects with all fields correctly populated.
- **FR-002**: The test suite MUST cover the converter module: converting a `WpPost` with known content produces a `JekyllPost` with valid front matter and correct Markdown body.
- **FR-003**: The test suite MUST cover the writer module: writing a `JekyllPost` to disk produces the correctly named file at the expected path.
- **FR-004**: The test suite MUST cover the reporter module: `write_report` produces a valid `conversion-report.json` and `write_manifest` produces a valid `asset-manifest.json`.
- **FR-005**: The test suite MUST include end-to-end CLI tests that invoke the converter against the existing WXR fixture and verify output files, stdout content, and exit codes.
- **FR-006**: End-to-end tests MUST cover: default run, `--drafts` flag, `--format json` flag, `--no-manifest` flag, and missing input file (exit code 2).
- **FR-007**: The test suite MUST cover slug collision resolution: two posts with the same date and slug produce distinct filenames.
- **FR-008**: The test suite MUST cover empty-slug handling: a post with no `wp:post_name` receives a derived slug from its title.
- **FR-009**: The test suite MUST cover shortcode detection: a post containing `[shortcode]` syntax produces a `ConversionWarning` with `issue_type: shortcode`.
- **FR-010**: All tests MUST be runnable with a single command from the repository root with no additional setup beyond installing the project dependencies.
- **FR-011**: The test suite MUST NOT require network access or external services.
- **FR-012**: Tests MUST use the existing `tests/fixtures/sample-export.xml` fixture where appropriate; new targeted fixtures may be added for specific edge cases.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `pytest` exits with code 0 with no tests skipped.
- **SC-002**: Every module in the converter package (`parser`, `converter`, `writer`, `reporter`, `cli`) has at least one passing test covering its primary happy path.
- **SC-003**: Every functional requirement (FR-001 through FR-009) has at least one corresponding passing test.
- **SC-004**: End-to-end CLI tests complete in under 10 seconds total on standard developer hardware.
- **SC-005**: No test produces side effects outside of temporary directories (no files left in the repo after a test run).

## Assumptions

- The existing `tests/fixtures/sample-export.xml` fixture is sufficient for most happy-path and end-to-end tests; small inline XML strings or additional fixture files may be added for targeted edge cases.
- Tests use temporary directories (cleaned up after each test) for all file output.
- The test runner is `pytest`; no custom test runner or CI configuration is required for this feature.
- Coverage reporting is not required for this feature (a separate concern).
- The converter source code is not modified as part of this feature — only `tests/` files are added.
