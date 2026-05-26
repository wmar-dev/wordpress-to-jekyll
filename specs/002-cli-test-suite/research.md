# Research: CLI Converter Test Suite

**Branch**: `002-cli-test-suite` | **Date**: 2026-05-25

---

## Decision 1: Test Framework

**Decision**: `pytest` (already a project dev dependency)

**Rationale**: `pytest` is already installed and configured in `pyproject.toml` with
`testpaths = ["tests"]`. No additional setup required. Fixtures, parametrize, and
`tmp_path` (built-in) handle all needs for this suite.

**Alternatives considered**:

- `unittest`: More verbose, no parametrize, no fixtures as function arguments. Rejected.

---

## Decision 2: CLI Invocation in End-to-End Tests

**Decision**: Use `subprocess.run` to invoke `wordpress-to-jekyll` as a child process,
capturing stdout/stderr and exit code.

**Rationale**: Tests the full installed entry point — argument parsing, exit codes,
stdout/stderr routing — exactly as a real user would invoke it. Avoids mocking `sys.argv`
or `sys.exit` which obscures real-world behaviour.

**Alternatives considered**:

- `click.testing.CliRunner` / direct function call with patched `sys.argv`: Skips the
  entry point and subprocess boundary. Rejected — we want full integration fidelity.
- `pytest-subprocess`: Adds a dependency for no gain. Rejected.

---

## Decision 3: Temporary Output Directories

**Decision**: Use pytest's built-in `tmp_path` fixture for all file output in tests.

**Rationale**: `tmp_path` provides a unique temporary directory per test, automatically
cleaned up after the test session. No manual cleanup code needed. Satisfies SC-005
(no side effects outside temp dirs).

---

## Decision 4: Test Fixtures — XML Data

**Decision**: Reuse `tests/fixtures/sample-export.xml` for happy-path and end-to-end
tests. Add small inline XML strings (as pytest fixtures returning `Path`) for targeted
edge-case tests (slug collision, empty slug, shortcode, residual HTML).

**Rationale**: The existing fixture already covers 3 published posts, 1 draft, 1 private,
1 page — sufficient for most scenarios. Inline fixtures keep edge-case tests self-contained
and fast, avoiding fixture file proliferation.

---

## Decision 5: Test File Organization

**Decision**: One test file per module, plus one for edge cases:

```
tests/
├── fixtures/
│   └── sample-export.xml    (existing)
├── conftest.py              (shared fixtures: sample_xml path, tmp output dir helpers)
├── test_parser.py           (US1 — parser unit tests)
├── test_converter.py        (US1 — converter unit tests)
├── test_writer.py           (US1 — writer unit tests)
├── test_reporter.py         (US1 — reporter unit tests)
├── test_cli.py              (US2 — end-to-end CLI tests)
└── test_edge_cases.py       (US3 — slug collision, empty slug, shortcodes, residual HTML)
```

**Rationale**: Mirrors the source module structure; each file can be run in isolation.
Matches the spec's user story breakdown exactly.
