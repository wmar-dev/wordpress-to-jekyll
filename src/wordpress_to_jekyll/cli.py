from __future__ import annotations

import argparse
import sys
from pathlib import Path

from wordpress_to_jekyll import __version__
from wordpress_to_jekyll.converter import convert_post
from wordpress_to_jekyll.models import (
    AssetReference,
    ConversionRun,
    PostStatus,
    resolve_filename,
)
from wordpress_to_jekyll.parser import parse_wxr
from wordpress_to_jekyll.reporter import format_run_json, write_manifest, write_report
from wordpress_to_jekyll.writer import write_post


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="wordpress-to-jekyll",
        description="Convert WordPress XML exports to Jekyll Markdown posts.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    convert = sub.add_parser("convert", help="Convert a WordPress XML export.")
    convert.add_argument(
        "input",
        nargs="+",
        type=Path,
        help="WordPress XML export file(s).",
    )
    convert.add_argument(
        "--output", "-o",
        type=Path,
        required=True,
        help="Directory to write Jekyll posts into.",
    )
    convert.add_argument(
        "--drafts",
        action="store_true",
        help="Include draft posts (written to <output>/_drafts/).",
    )
    convert.add_argument(
        "--include-pages",
        action="store_true",
        help="Include WordPress pages (written to <output>/pages/).",
    )
    convert.add_argument(
        "--no-manifest",
        action="store_true",
        help="Suppress asset-manifest.json generation.",
    )
    convert.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text).",
    )
    convert.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing output files (default: skip).",
    )
    return p


def _should_include(
    post_type: str, status: PostStatus, args: argparse.Namespace
) -> bool:
    if status == PostStatus.TRASH:
        return False
    if post_type == "page":
        return bool(args.include_pages)
    if status in (PostStatus.DRAFT, PostStatus.PRIVATE):
        return bool(args.drafts)
    if status == PostStatus.PUBLISH:
        return True
    return False


def _cmd_convert(args: argparse.Namespace) -> int:
    output_base: Path = args.output.resolve()
    json_mode: bool = args.format == "json"
    run = ConversionRun(
        input_files=[str(p) for p in args.input],
        output_dir=str(output_base),
    )
    seen_filenames: set[str] = set()
    all_assets: list[AssetReference] = []

    for input_path in args.input:
        if not input_path.exists():
            msg = f"Input file not found: {input_path}"
            if json_mode:
                pass
            else:
                print(f"[ERROR] {msg}", file=sys.stderr)
            run.exit_code = 2
            return run.exit_code

        try:
            for post, parse_warnings in parse_wxr(input_path):
                run.total_found += 1

                if not _should_include(post.post_type, post.status, args):
                    run.skipped += 1
                    continue

                jekyll = convert_post(post, output_base)
                jekyll.filename = resolve_filename(post, seen_filenames)
                jekyll.warnings.extend(parse_warnings)

                try:
                    write_post(jekyll, output_base, overwrite=args.overwrite)
                except Exception as exc:
                    run.exit_code = 2
                    if not json_mode:
                        print(
                            f"[ERROR] Failed to write {jekyll.filename}: {exc}",
                            file=sys.stderr,
                        )
                    return run.exit_code

                all_assets.extend(jekyll.assets)

                if jekyll.warnings:
                    run.warned += 1
                    run.warnings.extend(jekyll.warnings)
                    if not json_mode:
                        for w in jekyll.warnings:
                            print(
                                f"[WARN] post {w.post_slug!r}: {w.detail}",
                                file=sys.stderr,
                            )
                else:
                    run.converted += 1

        except Exception as exc:
            run.exit_code = 2
            if not json_mode:
                print(f"[ERROR] Failed to parse {input_path}: {exc}", file=sys.stderr)
            return run.exit_code

    if run.warned > 0 and run.exit_code == 0:
        run.exit_code = 1

    write_report(run, output_base)

    if not args.no_manifest:
        seen_urls: set[str] = set()
        unique_assets = []
        for a in all_assets:
            if a.url not in seen_urls:
                seen_urls.add(a.url)
                unique_assets.append(a)
        write_manifest(unique_assets, output_base)

    if json_mode:
        print(format_run_json(run))
    else:
        print(f"Converted:  {run.converted} posts")
        print(f"Skipped:    {run.skipped}")
        print(f"Warnings:   {run.warned} posts had conversion warnings")
        print(f"Output:     {output_base}")
        print(f"Report:     {output_base / 'conversion-report.json'}")

    return run.exit_code


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "convert":
        sys.exit(_cmd_convert(args))
    else:
        parser.print_help()
        sys.exit(0)
