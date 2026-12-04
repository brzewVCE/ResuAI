"""Izolacja danych: żaden test nie dotyka domyślnych ścieżek ani prawdziwych wolumenów."""

import pytest


@pytest.fixture(autouse=True)
def isolated_data_home(tmp_path_factory, monkeypatch):
    """Każdy test dostaje własne katalogi tymczasowe dla obu baz."""
    root = tmp_path_factory.mktemp("resuai-home")
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(root / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(root / "personal"))
    return root
