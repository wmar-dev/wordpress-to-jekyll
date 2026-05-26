from __future__ import annotations

from collections.abc import Generator
from datetime import datetime
from pathlib import Path

from lxml import etree

from wordpress_to_jekyll.models import (
    ConversionWarning,
    PostStatus,
    WpPost,
)

NS = {
    "wp": "http://wordpress.org/export/1.2/",
    "content": "http://purl.org/rss/1.0/modules/content/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "excerpt": "http://wordpress.org/export/1.2/excerpt/",
}

_DATE_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%a, %d %b %Y %H:%M:%S %z",
)

_SENTINEL_DATE = datetime(1970, 1, 1)


def _text(el: etree._Element | None) -> str:
    if el is None:
        return ""
    return (el.text or "").strip()


def _parse_date(
    raw: str, slug: str, title: str, warnings: list[ConversionWarning]
) -> datetime:
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw.strip(), fmt).replace(tzinfo=None)
        except ValueError:
            continue
    warnings.append(ConversionWarning(
        post_slug=slug,
        post_title=title,
        issue_type="date_parse_error",
        detail=f"Could not parse date: {raw!r}",
        snippet=raw[:200],
    ))
    return _SENTINEL_DATE


def _categories(item: etree._Element, domain: str) -> list[str]:
    return [
        (el.text or "").strip()
        for el in item.findall("category")
        if el.get("domain") == domain and el.text
    ]


def parse_wxr(
    path: Path,
) -> Generator[tuple[WpPost, list[ConversionWarning]]]:
    context = etree.iterparse(
        str(path),
        events=("end",),
        tag="item",
        recover=True,
    )

    for _, item in context:
        slug = _text(item.find(f"{{{NS['wp']}}}post_name"))
        title_el = item.find("title")
        title = _text(title_el)
        post_type = _text(item.find(f"{{{NS['wp']}}}post_type"))
        status_raw = _text(item.find(f"{{{NS['wp']}}}status"))
        status = PostStatus.from_str(status_raw)

        date_raw = _text(item.find(f"{{{NS['wp']}}}post_date_gmt"))
        if not date_raw or date_raw == "0000-00-00 00:00:00":
            date_raw = _text(item.find("pubDate"))

        item_warnings: list[ConversionWarning] = []
        date = _parse_date(date_raw, slug, title, item_warnings)

        content_el = item.find(f"{{{NS['content']}}}encoded")
        content_raw = (content_el.text or "") if content_el is not None else ""

        excerpt_el = item.find(f"{{{NS['excerpt']}}}encoded")
        excerpt_raw = (
            (excerpt_el.text or "").strip() if excerpt_el is not None else None
        )
        excerpt = excerpt_raw if excerpt_raw else None

        author = _text(item.find(f"{{{NS['dc']}}}creator"))
        permalink_el = item.find("link")
        permalink = _text(permalink_el) or None

        categories = _categories(item, "category")
        tags = _categories(item, "post_tag")

        post = WpPost(
            title=title,
            slug=slug,
            date=date,
            status=status,
            post_type=post_type,
            content_raw=content_raw,
            excerpt=excerpt,
            author=author,
            categories=categories,
            tags=tags,
            permalink=permalink,
        )

        item.clear()
        yield post, item_warnings
