from __future__ import annotations

from pathlib import Path

from wordpress_to_jekyll.models import JekyllPost


def write_post(post: JekyllPost, output_base: Path, overwrite: bool = False) -> bool:
    dest = post.output_dir / post.filename
    _assert_within_output(dest, output_base)

    if dest.exists() and not overwrite:
        return False

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(post.body, encoding="utf-8")
    return True


def _assert_within_output(dest: Path, output_base: Path) -> None:
    try:
        dest.resolve().relative_to(output_base.resolve())
    except ValueError:
        raise ValueError(f"Refusing to write outside output directory: {dest}")
