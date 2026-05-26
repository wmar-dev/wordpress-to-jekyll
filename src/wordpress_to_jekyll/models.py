from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path


class PostStatus(Enum):
    PUBLISH = "publish"
    DRAFT = "draft"
    PRIVATE = "private"
    TRASH = "trash"
    UNKNOWN = "unknown"

    @classmethod
    def from_str(cls, value: str) -> PostStatus:
        try:
            return cls(value.lower())
        except ValueError:
            return cls.UNKNOWN


@dataclass
class WpPost:
    title: str
    slug: str
    date: datetime
    status: PostStatus
    post_type: str
    content_raw: str
    excerpt: str | None
    author: str
    categories: list[str]
    tags: list[str]
    permalink: str | None


@dataclass
class ConversionWarning:
    post_slug: str
    post_title: str
    issue_type: str
    detail: str
    snippet: str


@dataclass
class AssetReference:
    url: str
    asset_type: str
    post_slug: str


@dataclass
class JekyllPost:
    front_matter: dict[str, object]
    body: str
    filename: str
    output_dir: Path
    warnings: list[ConversionWarning] = field(default_factory=list)
    assets: list[AssetReference] = field(default_factory=list)


@dataclass
class ConversionRun:
    input_files: list[str] = field(default_factory=list)
    output_dir: str = ""
    total_found: int = 0
    converted: int = 0
    skipped: int = 0
    warned: int = 0
    warnings: list[ConversionWarning] = field(default_factory=list)
    exit_code: int = 0


_SLUG_STRIP = re.compile(r"[^a-z0-9]+")


def slugify(title: str) -> str:
    return _SLUG_STRIP.sub("-", title.lower()).strip("-")


def resolve_filename(post: WpPost, seen: set[str]) -> str:
    date_str = post.date.strftime("%Y-%m-%d")
    slug = post.slug if post.slug else slugify(post.title)
    base = f"{date_str}-{slug}"
    candidate = base
    counter = 2
    while candidate in seen:
        candidate = f"{base}-{counter}"
        counter += 1
    seen.add(candidate)
    return f"{candidate}.md"
