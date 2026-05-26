from __future__ import annotations

from pathlib import Path

from wordpress_to_jekyll.models import JekyllPost
from wordpress_to_jekyll.writer import write_post


def _make_post(tmp_path: Path) -> JekyllPost:
    return JekyllPost(
        front_matter={"title": "Test", "layout": "post"},
        body="---\ntitle: Test\n---\n\nBody text.",
        filename="2018-01-01-test.md",
        output_dir=tmp_path / "_posts",
    )


def test_write_post_creates_file(tmp_path: Path) -> None:
    post = _make_post(tmp_path)
    result = write_post(post, tmp_path)
    assert result is True
    dest = post.output_dir / post.filename
    assert dest.exists()
    assert dest.read_text(encoding="utf-8") == post.body


def test_write_post_no_overwrite_returns_false(tmp_path: Path) -> None:
    post = _make_post(tmp_path)
    write_post(post, tmp_path)
    dest = post.output_dir / post.filename
    original_content = dest.read_text(encoding="utf-8")

    post2 = JekyllPost(
        front_matter=post.front_matter,
        body="different content",
        filename=post.filename,
        output_dir=post.output_dir,
    )
    result = write_post(post2, tmp_path)
    assert result is False
    assert dest.read_text(encoding="utf-8") == original_content


def test_write_post_overwrite_returns_true(tmp_path: Path) -> None:
    post = _make_post(tmp_path)
    write_post(post, tmp_path)
    dest = post.output_dir / post.filename

    post2 = JekyllPost(
        front_matter=post.front_matter,
        body="updated content",
        filename=post.filename,
        output_dir=post.output_dir,
    )
    result = write_post(post2, tmp_path, overwrite=True)
    assert result is True
    assert dest.read_text(encoding="utf-8") == "updated content"
