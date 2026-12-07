"""Zgodność Playwrighta z obrazem bazowym: pip i przeglądarki muszą być z jednej wersji.

`pip install playwright` bierze najnowszy klient, a przeglądarki siedzą w obrazie bazowym
w wersji z jego tagu. Rozjazd kończy się `Executable doesn't exist` dopiero przy renderze PDF.
"""

import re
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pytest

DOCKERFILE_PATH = Path(__file__).parent.parent / "Dockerfile"
BASE_IMAGE_PATTERN = re.compile(r"mcr\.microsoft\.com/playwright/python:v(\d+\.\d+\.\d+)-noble")


def _installed_playwright_version() -> str:
    try:
        return version("playwright")
    except PackageNotFoundError:
        pytest.skip("Playwright jest tylko w obrazie, nie w gołym venv")


def test_playwright_package_matches_the_base_image():
    base_image_match = BASE_IMAGE_PATTERN.search(DOCKERFILE_PATH.read_text(encoding="utf-8"))
    assert base_image_match is not None

    assert _installed_playwright_version() == base_image_match.group(1)
