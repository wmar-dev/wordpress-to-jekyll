from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from wordpress_to_jekyll.converter import convert_post
from wordpress_to_jekyll.parser import parse_wxr

_CONTENT = (
    "<p>Hello <strong>world</strong></p>"
    '<img src="https://example.com/img.jpg" />'
)

_SINGLE_POST_XML = f"""\
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
  xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:wp="http://wordpress.org/export/1.2/">
  <channel>
    <item>
      <title>Test Post</title>
      <link>https://example.com/test-post/</link>
      <pubDate>Mon, 01 Jan 2018 12:00:00 +0000</pubDate>
      <dc:creator>author1</dc:creator>
      <content:encoded><![CDATA[{_CONTENT}]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
      <wp:post_date_gmt>2018-01-01 12:00:00</wp:post_date_gmt>
      <wp:post_name>test-post</wp:post_name>
      <wp:status>publish</wp:status>
      <wp:post_type>post</wp:post_type>
    </item>
  </channel>
</rss>
"""


def test_convert_post_body_contains_markdown(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    xml_path = make_xml_file(_SINGLE_POST_XML)
    post, _ = next(iter(parse_wxr(xml_path)))
    jekyll_post = convert_post(post, tmp_path)
    assert "**world**" in jekyll_post.body


def test_convert_post_front_matter_keys(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    xml_path = make_xml_file(_SINGLE_POST_XML)
    post, _ = next(iter(parse_wxr(xml_path)))
    jekyll_post = convert_post(post, tmp_path)
    for key in ("title", "date", "author", "layout"):
        assert key in jekyll_post.front_matter


def test_convert_post_assets_contains_image(
    make_xml_file: Callable[[str], Path], tmp_path: Path
) -> None:
    xml_path = make_xml_file(_SINGLE_POST_XML)
    post, _ = next(iter(parse_wxr(xml_path)))
    jekyll_post = convert_post(post, tmp_path)
    assert len(jekyll_post.assets) >= 1
    image_assets = [a for a in jekyll_post.assets if a.asset_type == "image"]
    assert len(image_assets) == 1
    assert image_assets[0].url == "https://example.com/img.jpg"
