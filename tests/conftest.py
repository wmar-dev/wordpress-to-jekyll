from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest


@pytest.fixture
def sample_xml_path() -> Path:
    return Path(__file__).parent / "fixtures" / "sample-export.xml"


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    return tmp_path


@pytest.fixture
def make_xml_file(tmp_path: Path) -> Callable[[str], Path]:
    def _make(xml_content: str) -> Path:
        p = tmp_path / "export.xml"
        p.write_text(xml_content, encoding="utf-8")
        return p

    return _make
