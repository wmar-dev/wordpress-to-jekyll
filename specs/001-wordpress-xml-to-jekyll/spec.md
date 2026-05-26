# Feature Specification: WordPress XML to Jekyll CLI Converter

**Feature Branch**: `001-wordpress-xml-to-jekyll`

**Created**: 2026-05-25

**Status**: Draft

**Input**: User description: "Build a CLI that can help me convert my xml exports from wordpress into jekyll posts with as much fidelity as possible, also make it fast."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Convert WordPress Export to Jekyll Posts (Priority: P1)

A blogger who has exported their WordPress site as an XML file wants to convert all their posts into Jekyll-compatible Markdown files, preserving all content, metadata, and structure so they can immediately run their new Jekyll site.

**Why this priority**: Core value proposition — without this, nothing else matters.

**Independent Test**: Run the CLI against a WordPress XML export and verify that every post appears as a correctly named `.md` file under the output directory with valid Jekyll front matter and the original post body content intact.

**Acceptance Scenarios**:

1. **Given** a valid WordPress XML export file, **When** the user runs `wordpress-to-jekyll convert export.xml --output _posts/`, **Then** one `.md` file is created per published post, named `YYYY-MM-DD-slug.md`, with valid YAML front matter containing title, date, categories, tags, and author, and the post body converted from HTML to Markdown.

2. **Given** a WordPress export containing draft posts, **When** the user runs the converter, **Then** draft posts are either excluded by default or placed in a `_drafts/` directory (controlled by a `--drafts` flag), and the user is informed of the count.

3. **Given** a WordPress export with pages (not just posts), **When** the user runs the converter with `--include-pages`, **Then** pages are also converted and placed in a configurable output directory separate from posts.

4. **Given** content that cannot be fully converted (e.g., shortcodes, embedded widgets), **When** the converter encounters it, **Then** it flags the issue in a structured warning log and preserves the original HTML verbatim in the output rather than dropping it silently.

---

### User Story 2 - Inspect Conversion Results and Warnings (Priority: P2)

After running the conversion, the user wants a clear summary of what succeeded, what was skipped, and what could not be fully converted, so they can manually fix any gaps before publishing.

**Why this priority**: Fidelity without visibility is incomplete — users need to know what needs manual review.

**Independent Test**: Run the CLI and verify that a summary is printed to stdout listing total posts converted, skipped, and warned, plus a machine-readable report file is generated.

**Acceptance Scenarios**:

1. **Given** a completed conversion run, **When** the CLI exits, **Then** a summary is printed to stdout: total posts found, converted, skipped (drafts/private), and warned (partial conversion).

2. **Given** items that could not be fully converted, **When** the CLI exits, **Then** a `conversion-report.json` file is written to the output directory listing each warning with the post title, slug, and a description of the issue.

3. **Given** the user passes `--format json` to the CLI, **Then** all output (summary + warnings) is written to stdout as JSON, with a non-zero exit code if any warnings exist, enabling pipeline integration.

---

### User Story 3 - Asset Manifest Generation (Priority: P3)

The user wants to know which images and file attachments were referenced in their WordPress posts so they can download or migrate them separately to their Jekyll site.

**Why this priority**: Assets cannot be embedded in the XML export; a manifest lets users handle them without missing anything.

**Independent Test**: Run the CLI and verify that `asset-manifest.json` is written listing all unique media URLs found in the export.

**Acceptance Scenarios**:

1. **Given** a WordPress export containing posts with images or file attachments, **When** the converter runs, **Then** an `asset-manifest.json` is written to the output directory listing every unique media URL found across all posts, grouped by type (image, document, video).

2. **Given** the user passes `--no-manifest`, **When** the converter runs, **Then** no manifest file is created and the run completes without error.

---

### Edge Cases

- What happens when the XML file is malformed or truncated?
- How does the system handle posts with identical slugs (slug collisions)?
- How does the system handle non-UTF-8 or mixed-encoding XML files?
- What happens when the output directory already contains files from a previous run (overwrite vs. skip)?
- How are WordPress-specific shortcodes handled when no equivalent exists in Markdown?
- What happens with extremely large exports (thousands of posts)?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The CLI MUST accept one or more WordPress XML export file paths as input (positional args or `--input`).
- **FR-002**: The CLI MUST accept an `--output` flag specifying the target directory for converted files.
- **FR-003**: The converter MUST produce one `.md` file per published post, named `YYYY-MM-DD-slug.md`.
- **FR-004**: Each output file MUST contain valid Jekyll YAML front matter with at minimum: `title`, `date`, `categories`, `tags`, `author`, `layout`, and `permalink`.
- **FR-005**: Post body content MUST be converted from HTML to Markdown with maximum fidelity; unconvertible constructs MUST be preserved as raw HTML with a warning.
- **FR-006**: The CLI MUST exit with a non-zero code if any post could not be fully converted.
- **FR-007**: The CLI MUST produce a `conversion-report.json` in the output directory listing all warnings.
- **FR-008**: The CLI MUST produce an `asset-manifest.json` listing all referenced media URLs (suppressible with `--no-manifest`).
- **FR-009**: The CLI MUST support a `--drafts` flag to include draft posts in a `_drafts/` subdirectory.
- **FR-010**: The CLI MUST support a `--format json` flag to emit all output as structured JSON to stdout.
- **FR-011**: Running the converter twice on the same input MUST produce identical output files (idempotent).
- **FR-012**: The CLI MUST NOT write any files outside the `--output` directory.
- **FR-013**: Conversion of large exports MUST complete within a time acceptable for batch processing — processing MUST not block indefinitely on a single malformed post.

### Key Entities

- **WordPress Post**: A single content item from the XML export with title, date, slug, content (HTML), categories, tags, author, and status (published/draft/private).
- **Jekyll Post File**: A Markdown file with YAML front matter, named `YYYY-MM-DD-slug.md`, placed in `_posts/` or `_drafts/`.
- **Conversion Warning**: A record of a post or content fragment that could not be fully converted, including post slug, issue type, and original content snippet.
- **Asset Manifest Entry**: A record of a referenced media URL with its type, source post slug, and URL.
- **Conversion Report**: A structured JSON document summarising all warnings produced during a run.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of published posts in the export appear as output files — zero silent data loss.
- **SC-002**: A real-world export of 500 posts completes in under 60 seconds on standard developer hardware.
- **SC-003**: All output `.md` files pass Jekyll's front matter parser without errors.
- **SC-004**: Every unconvertible content element is accounted for in `conversion-report.json` — zero silent failures.
- **SC-005**: Running the converter twice on the same input produces byte-identical output files.
- **SC-006**: The CLI can be integrated into a shell pipeline via `--format json` with predictable exit codes.

## Assumptions

- WordPress XML exports are in the standard WXR (WordPress eXtended RSS) format produced by WordPress's built-in exporter.
- The user's Jekyll site uses Jekyll ≥ 4.0 front matter conventions.
- The user will handle downloading of media assets separately; the tool only generates a manifest.
- Private posts are excluded from conversion by default (same as drafts unless `--drafts` is passed).
- HTML-to-Markdown conversion uses a best-effort approach; complex embedded HTML (e.g., tables, iframes) is preserved as raw HTML in the output.
- Third-party libraries may be used freely where they provide clear value.
- The tool runs on the developer's local machine, not as a hosted service — no authentication or rate limiting is required.
- Slug collisions (two posts with the same date and slug) are resolved by appending a numeric suffix (e.g., `-2`).
