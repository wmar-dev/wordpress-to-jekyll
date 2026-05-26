from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import yaml
from markdownify import markdownify

from wordpress_to_jekyll.models import (
    AssetReference,
    ConversionWarning,
    JekyllPost,
    PostStatus,
    WpPost,
)

_SHORTCODE_RE = re.compile(r"\[([a-zA-Z][^\]]*)\]")
_RESIDUAL_HTML_RE = re.compile(r"<[a-zA-Z][^>]*>")

_DOC_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".ppt", ".pptx", ".zip", ".tar", ".gz",
}
_VIDEO_EXTENSIONS = {".mp4", ".webm", ".ogg", ".mov", ".avi"}
_AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".flac", ".aac"}


class _AssetExtractor(HTMLParser):
    def __init__(self, post_slug: str) -> None:
        super().__init__()
        self.post_slug = post_slug
        self.assets: list[AssetReference] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_dict = dict(attrs)
        url: str | None = None
        asset_type = "other"

        if tag == "img":
            url = attr_dict.get("src")
            asset_type = "image"
        elif tag == "a":
            url = attr_dict.get("href")
            if url:
                ext = Path(urlparse(url).path).suffix.lower()
                if ext in _DOC_EXTENSIONS:
                    asset_type = "document"
                else:
                    return
        elif tag == "video":
            url = attr_dict.get("src")
            asset_type = "video"
        elif tag == "audio":
            url = attr_dict.get("src")
            asset_type = "audio"
        elif tag == "source":
            url = attr_dict.get("src")
            if url:
                ext = Path(urlparse(url).path).suffix.lower()
                asset_type = "video" if ext in _VIDEO_EXTENSIONS else "audio"

        if url and url.startswith("http"):
            self.assets.append(
                AssetReference(url=url, asset_type=asset_type, post_slug=self.post_slug)
            )


def _extract_assets(content_raw: str, post_slug: str) -> list[AssetReference]:
    extractor = _AssetExtractor(post_slug)
    extractor.feed(content_raw)
    return extractor.assets


def _build_front_matter(post: WpPost, output_subdir: str) -> dict[str, object]:
    fm: dict[str, object] = {
        "layout": "page" if post.post_type == "page" else "post",
        "title": post.title,
        "date": post.date.strftime("%Y-%m-%d %H:%M:%S +0000"),
        "author": post.author,
    }
    if post.categories:
        fm["categories"] = post.categories
    if post.tags:
        fm["tags"] = post.tags
    if post.permalink:
        fm["permalink"] = post.permalink
    if post.excerpt:
        fm["excerpt"] = post.excerpt
    return fm


def convert_post(post: WpPost, output_base: Path) -> JekyllPost:
    warnings: list[ConversionWarning] = []

    if post.post_type == "page":
        output_subdir = "pages"
    elif post.status in (PostStatus.DRAFT, PostStatus.PRIVATE):
        output_subdir = "_drafts"
    else:
        output_subdir = "_posts"

    output_dir = output_base / output_subdir

    body = markdownify(post.content_raw, heading_style="ATX", strip=["script", "style"])

    shortcodes = _SHORTCODE_RE.findall(post.content_raw)
    for sc in shortcodes:
        warnings.append(ConversionWarning(
            post_slug=post.slug,
            post_title=post.title,
            issue_type="shortcode",
            detail=f"Shortcode [{sc}] has no Markdown equivalent; preserved as-is",
            snippet=f"[{sc}]"[:200],
        ))

    residual = _RESIDUAL_HTML_RE.findall(body)
    for tag in residual:
        warnings.append(ConversionWarning(
            post_slug=post.slug,
            post_title=post.title,
            issue_type="residual_html",
            detail=f"HTML tag {tag!r} could not be converted to Markdown",
            snippet=tag[:200],
        ))

    fm = _build_front_matter(post, output_subdir)
    fm_yaml = "---\n" + yaml.dump(fm, allow_unicode=True, default_flow_style=False) + "---\n"  # noqa: E501

    assets = _extract_assets(post.content_raw, post.slug)

    return JekyllPost(
        front_matter=fm,
        body=fm_yaml + "\n" + body,
        filename="",
        output_dir=output_dir,
        warnings=warnings,
        assets=assets,
    )
