from __future__ import annotations

from pathlib import Path

from wordpress_to_jekyll.models import PostStatus
from wordpress_to_jekyll.parser import parse_wxr


def test_parse_wxr_yields_correct_count(sample_xml_path: Path) -> None:
    items = list(parse_wxr(sample_xml_path))
    assert len(items) == 6


def test_first_published_post_fields(sample_xml_path: Path) -> None:
    items = list(parse_wxr(sample_xml_path))
    post, warnings = items[0]
    assert post.title == "Hello World"
    assert post.slug == "hello-world"
    assert post.date.year == 2017
    assert post.date.month == 1
    assert post.date.day == 15
    assert post.status == PostStatus.PUBLISH
    assert post.author == "testauthor"
    assert "General" in post.categories
    assert "intro" in post.tags
    assert post.content_raw != ""


def test_draft_post_status(sample_xml_path: Path) -> None:
    items = list(parse_wxr(sample_xml_path))
    draft_post, _ = next(
        (p, w) for p, w in items if p.slug == "unpublished-draft"
    )
    assert draft_post.status == PostStatus.DRAFT


def test_page_post_type(sample_xml_path: Path) -> None:
    items = list(parse_wxr(sample_xml_path))
    page, _ = next((p, w) for p, w in items if p.slug == "about")
    assert page.post_type == "page"
