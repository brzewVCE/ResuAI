"""Serwowanie SPA: trasy klienta wpadają na index.html, brakujący asset daje 404."""

from pathlib import Path

from spa import find_spa_dir, spa_file_path


def _make_spa(spa_dir: Path) -> Path:
    (spa_dir / "assets").mkdir(parents=True)
    (spa_dir / "index.html").write_text("<div id=\"root\"></div>", encoding="utf-8")
    (spa_dir / "assets" / "index-abc.js").write_text("console.log(1)", encoding="utf-8")
    return spa_dir


def test_client_routes_fall_back_to_index(tmp_path):
    spa_dir = _make_spa(tmp_path / "dist")

    for client_route in ("", "applications", "cv/0193f2d0-0000", "cv/preview"):
        assert spa_file_path(client_route, spa_dir) == spa_dir.resolve() / "index.html"


def test_existing_asset_is_served_as_is(tmp_path):
    spa_dir = _make_spa(tmp_path / "dist")

    assert spa_file_path("assets/index-abc.js", spa_dir) == spa_dir.resolve() / "assets" / "index-abc.js"


def test_missing_asset_is_not_replaced_by_index(tmp_path):
    spa_dir = _make_spa(tmp_path / "dist")

    assert spa_file_path("assets/missing.js", spa_dir) is None


def test_nothing_escapes_the_spa_directory(tmp_path):
    spa_dir = _make_spa(tmp_path / "dist")
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")

    assert spa_file_path("../secret.txt", spa_dir) is None


def test_find_spa_dir_returns_none_without_build(tmp_path, monkeypatch):
    import spa

    monkeypatch.setattr(spa, "SPA_DIR_CANDIDATE_LIST", (tmp_path / "empty",))

    assert find_spa_dir() is None


def test_index_html_is_never_cached(tmp_path, monkeypatch):
    import app as console_module
    import spa as spa_console

    spa_dir = _make_spa(tmp_path / "dist")
    monkeypatch.setattr(spa_console, "find_spa_dir", lambda: spa_dir)

    response = console_module.app.test_client().get("/")

    assert response.status_code == 200
    assert "no-store" in response.headers["Cache-Control"]


def test_hashed_asset_is_cached_forever(tmp_path, monkeypatch):
    import app as console_module
    import spa as spa_console

    spa_dir = _make_spa(tmp_path / "dist")
    monkeypatch.setattr(spa_console, "find_spa_dir", lambda: spa_dir)

    response = console_module.app.test_client().get("/assets/index-abc.js")

    assert response.status_code == 200
    assert "immutable" in response.headers["Cache-Control"]
