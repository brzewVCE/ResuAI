"""Połączenia i transakcje. Ścieżki danych pochodzą wyłącznie ze środowiska."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path

DEFAULT_QUALIFICATION_HOME = "~/.local/share/resuai/qualifications"
DEFAULT_PERSONAL_HOME = "~/.local/share/resuai/personal"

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

CREATE TABLE IF NOT EXISTS qualification_translations (
    qualification_id TEXT NOT NULL REFERENCES qualifications(qualification_id) ON DELETE CASCADE,
    language_code TEXT NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (qualification_id, language_code)
);

CREATE TABLE IF NOT EXISTS project_translations (
    project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    language_code TEXT NOT NULL,
    title TEXT NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (project_id, language_code)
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

CREATE TABLE IF NOT EXISTS postings (
    posting_id TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    saved_at TEXT NOT NULL,
    language_code TEXT NOT NULL,
    posting_summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS applications (
    application_id TEXT PRIMARY KEY,
    posting_id TEXT NOT NULL REFERENCES postings(posting_id),
    language_code TEXT NOT NULL,
    created_at TEXT NOT NULL,
    current_version_id TEXT
);

CREATE TABLE IF NOT EXISTS cv_versions (
    cv_version_id TEXT PRIMARY KEY,
    application_id TEXT NOT NULL REFERENCES applications(application_id),
    revision INTEGER NOT NULL,
    cv_draft_json TEXT NOT NULL,
    merged_cv_json TEXT,
    pdf_path TEXT,
    guidelines_hash TEXT,
    created_at TEXT NOT NULL,
    UNIQUE (application_id, revision)
);

CREATE TABLE IF NOT EXISTS writing_guidelines (
    guidelines_kind TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cv_events (
    event_id TEXT PRIMARY KEY,
    aggregate_id TEXT NOT NULL,
    type TEXT NOT NULL,
    body_json TEXT NOT NULL,
    created_at TEXT NOT NULL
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



PERSONAL_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS profile (
    full_name TEXT NOT NULL,
    profile_picture_path TEXT
);

CREATE TABLE IF NOT EXISTS contact_items (
    contact_item_id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    label TEXT NOT NULL,
    value TEXT NOT NULL,
    link TEXT
);

CREATE TABLE IF NOT EXISTS education (
    education_id TEXT PRIMARY KEY,
    university_pl TEXT NOT NULL,
    university_en TEXT,
    degree_pl TEXT NOT NULL,
    degree_en TEXT,
    location TEXT,
    date TEXT NOT NULL,
    description_pl TEXT,
    description_en TEXT
);

CREATE TABLE IF NOT EXISTS certifications (
    certification_id TEXT PRIMARY KEY,
    name_pl TEXT NOT NULL,
    name_en TEXT,
    issuer TEXT,
    cert_id TEXT,
    date TEXT
);

CREATE TABLE IF NOT EXISTS role_private (
    role_id TEXT PRIMARY KEY,
    company TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT,
    location TEXT
);
"""


def personal_home() -> Path:
    """Katalog profilu osobowego. Jego brak w kontenerze MCP jest granicą prywatności."""
    return Path(os.environ.get("RESUAI_PERSONAL_HOME", DEFAULT_PERSONAL_HOME)).expanduser()


def connect_personal() -> sqlite3.Connection:
    """Jedyny sposób otwarcia personal.db — wołany wyłącznie z app.py i core/merge.py."""
    home = personal_home()
    home.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(home / "personal.db")
    connection.row_factory = sqlite3.Row
    return connection


ADDITIVE_COLUMN_LIST = (
    ("education", "degree_pl", "TEXT"),
    ("education", "degree_en", "TEXT"),
    ("education", "description_pl", "TEXT"),
    ("education", "description_en", "TEXT"),
    ("education", "university_pl", "TEXT"),
    ("education", "university_en", "TEXT"),
    ("cv_versions", "guidelines_hash", "TEXT"),
)

EDUCATION_REBUILD_SQL = """
CREATE TABLE education_upgraded (
    education_id TEXT PRIMARY KEY,
    university_pl TEXT NOT NULL,
    university_en TEXT,
    degree_pl TEXT NOT NULL,
    degree_en TEXT,
    location TEXT,
    date TEXT NOT NULL,
    description_pl TEXT,
    description_en TEXT
);

INSERT INTO education_upgraded
    (education_id, university_pl, university_en, degree_pl, degree_en,
     location, date, description_pl, description_en)
SELECT education_id, university_pl, university_en, degree_pl, degree_en,
       location, date, description_pl, description_en
FROM education;

DROP TABLE education;
ALTER TABLE education_upgraded RENAME TO education;
"""


def _ensure_additive_column(connection: sqlite3.Connection) -> None:
    """Dokłada brakujące kolumny do istniejącej bazy — jedyne dozwolone rozszerzenie schematu."""
    column_name_dict: dict[str, set[str]] = {}
    for table_name in {table_name for table_name, _, _ in ADDITIVE_COLUMN_LIST}:
        column_name_dict[table_name] = {
            row[1] for row in connection.execute(f"PRAGMA table_info({table_name})")
        }

    for table_name, column_name, column_type in ADDITIVE_COLUMN_LIST:
        column_name_set = column_name_dict[table_name]
        if not column_name_set:
            continue
        if column_name not in column_name_set:
            connection.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")
            column_name_set.add(column_name)

    column_name_set = column_name_dict["education"]
    if "degree" in column_name_set:
        connection.execute("UPDATE education SET degree_pl = degree WHERE degree_pl IS NULL")

    if "university" in column_name_set:
        connection.execute("UPDATE education SET university_pl = university WHERE university_pl IS NULL")
        connection.executescript(EDUCATION_REBUILD_SQL)


def init_qualification_schema() -> None:
    """Schemat bazy kwalifikacyjnej. Proces MCP woła tylko to — nigdy nie dotyka personal.db."""
    with closing(connect_qualification()) as connection, connection:
        connection.executescript(SCHEMA_SQL)
        _ensure_additive_column(connection)

    from core.guidelines import seed_default_guidelines  # lokalnie: guidelines czyta tę bazę

    seed_default_guidelines()


def init_personal_schema() -> None:
    """Schemat profilu osobowego. Wołane wyłącznie z konsoli i seeda."""
    with closing(connect_personal()) as connection, connection:
        connection.executescript(PERSONAL_SCHEMA_SQL)
        _ensure_additive_column(connection)


def init_schema() -> None:
    """Oba schematy. Bez migracji: nowe tabele i kolumny przy pierwszym użyciu."""
    init_qualification_schema()
    init_personal_schema()

