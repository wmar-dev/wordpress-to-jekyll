# Research: WordPress XML to Jekyll CLI Converter

**Branch**: `001-wordpress-xml-to-jekyll` | **Date**: 2026-05-25

---

## Decision 1: XML Parsing

**Decision**: `lxml` (third-party, C extension)

**Rationale**: `lxml` is the de-facto standard for high-performance XML parsing in Python.
It is significantly faster than stdlib `ElementTree` on large exports, provides full
XPath support for cleanly extracting namespaced WXR elements (`wp:`, `content:`, `dc:`),
and handles malformed XML more gracefully. Approved as a de-facto standard library.
Iterative parsing via `lxml.etree.iterparse` keeps memory usage O(1) per post.

**Alternatives considered**:

- `xml.etree.ElementTree` (stdlib): Adequate but slower, weaker XPath, and namespace
  handling is more verbose. Rejected in favour of `lxml` now that external deps are approved.
- `BeautifulSoup`: Designed for HTML, not XML; overkill for well-formed WXR. Rejected.

---

## Decision 2: HTML-to-Markdown Conversion

**Decision**: `markdownify` (third-party, ~500 LOC, no transitive compiled deps)

**Rationale**: Writing a robust HTML→Markdown converter from scratch against `html.parser`
would require handling dozens of edge cases (nested lists, tables, inline code, blockquotes,
links with titles, images, etc.). `markdownify` is the de-facto standard library for this
task, is pure Python, actively maintained, and handles all common WordPress HTML constructs.
Unconvertible elements (shortcodes, iframes, embeds) can be detected by checking whether
the output still contains raw HTML tags, triggering a warning.

**Alternatives considered**:

- Hand-rolled `html.parser` converter: Would take significant effort to reach parity and
  would become a maintenance burden. Rejected.
- `html2text`: Older, less actively maintained, produces inferior output for complex HTML.

---

## Decision 3: YAML Front Matter Serialization

**Decision**: `PyYAML` (third-party, de-facto standard)

**Rationale**: Jekyll front matter requires valid YAML. `PyYAML` is the canonical Python
YAML library, handles all required types (strings, lists, dates), and produces output
compatible with Jekyll's Ruby YAML parser. Manual serialization is fragile for values
containing colons, quotes, or Unicode.

**Alternatives considered**:

- Manual string serialization: Brittle for edge-case values (titles with colons,
  special characters, multi-line excerpts). Rejected.
- `ruamel.yaml`: More correct YAML 1.2, but heavier dependency. Overkill for front matter.

---

## Decision 4: CLI Interface

**Decision**: `argparse` (Python stdlib)

**Rationale**: The CLI has a simple, flat command structure (`convert` subcommand + flags).
`argparse` handles this without any external dependency. Automatic `--help` generation and
type coercion are built in.

**Alternatives considered**:

- `click` / `typer`: Better ergonomics for complex CLIs, but unnecessary for this scope's
  simple flat command structure. Rejected as overkill, not due to dependency constraints.

---

## Decision 5: Performance Strategy

**Decision**: `lxml.etree.iterparse` streaming + per-post processing; no async or multiprocessing for v1.

**Rationale**: WordPress XML exports are sequential; each `<item>` is a self-contained
post. `iterparse` streams the file without loading it entirely into memory, keeping peak
memory usage proportional to a single post rather than the whole export. On a 500-post
export (~50MB), this completes in well under 60 seconds. Multiprocessing adds complexity
with no demonstrated need.

**Alternatives considered**:

- `multiprocessing.Pool` for parallel post conversion: Would complicate error aggregation
  and idempotency guarantees. Deferred to a future optimization if benchmarks show need.
- Full DOM load (`lxml.etree.parse`): Simple but loads entire file into memory. Acceptable
  for small exports, but `iterparse` is strictly better for large ones.

---

## Decision 6: Slug Collision Handling

**Decision**: Append `-2`, `-3`, etc. to duplicate `YYYY-MM-DD-slug` names within a run.

**Rationale**: WordPress can have posts with the same slug on the same date (e.g., after
import/export cycles). Appending a numeric suffix is the simplest deterministic resolution
that preserves idempotency.

---

## Decision 7: Encoding

**Decision**: Pass `recover=True` to `lxml.etree.XMLParser`; log a warning for any
recovered errors.

**Rationale**: `lxml`'s recovery mode handles common XML encoding issues and malformed
markup gracefully rather than crashing, while still surfacing problems as conversion
warnings per Principle III.
