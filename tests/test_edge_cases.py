from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from wordpress_to_jekyll.converter import convert_post
from wordpress_to_jekyll.models import PostStatus, resolve_filename
from wordpress_to_jekyll.parser import parse_wxr


def _wrap_item(item_xml: str) -> str:
    return f"""\
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
  xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:wp="http://wordpress.org/export/1.2/">
  <channel>
{item_xml}
  </channel>
</rss>
"""


def _post_item(
    title: str = "Test Post",
    slug: str = "test-post",
    date_gmt: str = "2017-01-01 00:00:00",
    status: str = "publish",
    content: str = "<p>Hello</p>",
) -> str:
    return f"""\
    <item>
      <title>{title}</title>
      <link>https://example.com/</link>
      <pubDate>Sun, 01 Jan 2017 00:00:00 +0000</pubDate>
      <dc:creator>author</dc:creator>
      <content:encoded><![CDATA[{content}]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
      <wp:post_date_gmt>{date_gmt}</wp:post_date_gmt>
      <wp:post_name>{slug}</wp:post_name>
      <wp:status>{status}</wp:status>
      <wp:post_type>post</wp:post_type>
    </item>"""


def test_slug_collision(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    xml = _wrap_item(
        _post_item(title="My Post", slug="my-post", date_gmt="2017-01-01 00:00:00")
        + "\n"
        + _post_item(
            title="My Post Again", slug="my-post", date_gmt="2017-01-01 00:00:00"
        )
    )
    xml_path = make_xml_file(xml)
    posts = [p for p, _ in parse_wxr(xml_path)]
    assert len(posts) == 2

    seen: set[str] = set()
    f1 = resolve_filename(posts[0], seen)
    f2 = resolve_filename(posts[1], seen)

    assert f1 == "2017-01-01-my-post.md"
    assert f2 == "2017-01-01-my-post-2.md"


def test_empty_slug(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    xml = _wrap_item(
        _post_item(title="Hello World Post", slug="", date_gmt="2017-06-01 00:00:00")
    )
    xml_path = make_xml_file(xml)
    post, _ = next(iter(parse_wxr(xml_path)))
    seen: set[str] = set()
    filename = resolve_filename(post, seen)
    assert filename != ""
    assert not filename.startswith("-")
    assert filename.endswith(".md")


def test_shortcode_warning(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    xml = _wrap_item(
        _post_item(content='<p>Look at this gallery</p>\n[gallery ids="1,2"]')
    )
    xml_path = make_xml_file(xml)
    post, _ = next(iter(parse_wxr(xml_path)))
    jekyll_post = convert_post(post, tmp_path)
    shortcode_warnings = [
        w for w in jekyll_post.warnings if w.issue_type == "shortcode"
    ]
    assert len(shortcode_warnings) >= 1
    assert any("gallery" in w.snippet for w in shortcode_warnings)


def test_residual_html_warning(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    # HTML entity-encoded angle brackets decode to literal <tag> in the body,
    # which the residual_html regex then catches.
    xml = _wrap_item(
        _post_item(content="<p>Run: &lt;disk# from diskutil&gt;</p>")
    )
    xml_path = make_xml_file(xml)
    post, _ = next(iter(parse_wxr(xml_path)))
    jekyll_post = convert_post(post, tmp_path)
    residual_warnings = [
        w for w in jekyll_post.warnings if w.issue_type == "residual_html"
    ]
    assert len(residual_warnings) >= 1


def test_private_as_draft(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    xml = _wrap_item(_post_item(status="private"))
    xml_path = make_xml_file(xml)
    post, _ = next(iter(parse_wxr(xml_path)))
    assert post.status == PostStatus.PRIVATE
    jekyll_post = convert_post(post, tmp_path)
    assert jekyll_post.output_dir.name == "_drafts"
