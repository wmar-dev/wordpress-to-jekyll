# Implementation Plan: CLI Converter Test Suite

**Branch**: `002-cli-test-suite` | **Date**: 2026-05-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-cli-test-suite/spec.md`

## Summary

Add a `pytest` test suite covering all four converter modules (parser, converter, writer,
reporter) with unit tests, end-to-end CLI integration tests, and targeted edge-case tests.
Source code is not modified — only `tests/` files are added.

## Technical Context

**Language/Version**: Python 3.14

**Primary Dependencies**:

- `pytest` — test runner (already installed as dev dependency)
- `subprocess` — CLI end-to-end invocation (stdlib)
- `tmp_path` — pytest built-in fixture for temporary output directories

**Storage**: Temporary directories only (pytest `tmp_path`); no persistent side effects.

**Testing**: `pytest` from repository root.

**Target Platform**: Local developer machine.

**Project Type**: Test suite (internal; no external interfaces).

**Performance Goals**: Full suite completes in under 10 seconds (SC-004).

**Constraints**: No network access; no files left outside `tmp_path` after test run.

**Scale/Scope**: ~25–35 test functions across 6 test files.

## Constitution Check

*GATE: Must pass before implementation.*

| Principle                      | Status  | Notes                                                              |
|--------------------------------|---------|--------------------------------------------------------------------|
| I. Fidelity-First              | ✅ PASS | Tests verify zero silent data loss in the converter                |
| II. Idempotent & Reproducible  | ✅ PASS | Tests verify same-input → same-output behaviour                    |
| III. Fail Loudly               | ✅ PASS | Tests verify non-zero exit codes and warning records               |
| IV. Single-Responsibility CLI  | ✅ PASS | End-to-end tests verify each flag does exactly one thing           |
| V. Simplicity Over Abstraction | ✅ PASS | Only stdlib + pytest; no test framework abstractions               |

## Project Structure

### Documentation (this feature)

```text
specs/002-cli-test-suite/
├── plan.md       # This file
├── research.md   # Phase 0 output
└── tasks.md      # Phase 2 output (/speckit-tasks command)
```

### Source Code (repository root)

```text
tests/
├── conftest.py              # Shared fixtures (sample_xml_path, write_xml_fixture)
├── test_parser.py           # Parser unit tests (US1)
├── test_converter.py        # Converter unit tests (US1)
├── test_writer.py           # Writer unit tests (US1)
├── test_reporter.py         # Reporter unit tests (US1)
├── test_cli.py              # End-to-end CLI tests (US2)
└── test_edge_cases.py       # Edge case tests (US3)
```

**Structure Decision**: One test file per source module + one for CLI + one for edge cases.
Existing `tests/fixtures/sample-export.xml` reused; small inline XML added in `conftest.py`
for targeted edge-case scenarios.

## Complexity Tracking

> No constitution violations — this section is intentionally empty.
