"""Połączenia i transakcje. Ścieżki danych pochodzą wyłącznie ze środowiska."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path

DEFAULT_QUALIFICATION_HOME = "~/.local/share/resuai/qualifications"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS roles (
    role_id TEXT PRIMARY KEY,
    title_official TEXT NOT NULL,
    seniority_level INTEGER NOT NULL,
    sort_order INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS qualifications (
    qualification_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL REFERENCES roles(role_id),
    text_pl TEXT NOT NULL,
    tag_list_json TEXT NOT NULL,
    level INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS skills (
    skill_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    tag_list_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS projects (
    project_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    text_pl TEXT NOT NULL,
    technologies_json TEXT NOT NULL,
    tag_list_json TEXT NOT NULL
);
"""


def qualification_home() -> Path:
    """Katalog bazy kwalifikacyjnej. Czytany przy każdym wywołaniu, nie przy imporcie."""
    return Path(os.environ.get("RESUAI_QUALIFICATION_HOME", DEFAULT_QUALIFICATION_HOME)).expanduser()


def connect_qualification() -> sqlite3.Connection:
    """Jedyny sposób otwarcia resuai.db — bazy, którą widzi agent."""
    home = qualification_home()
    home.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(home / "resuai.db")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_schema() -> None:
    """Tworzy schemat w obu bazach. Bez migracji: nowe tabele przy pierwszym użyciu."""
    with closing(connect_qualification()) as connection, connection:
        connection.executescript(SCHEMA_SQL)
