"""Schemat dokłada kolumny do istniejącej bazy — bez kasowania danych użytkownika."""

import sqlite3

from core.db import init_schema, personal_home


def test_existing_education_gets_degree_columns_and_backfill(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "q"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "p"))
    personal_home().mkdir(parents=True, exist_ok=True)

    old_connection = sqlite3.connect(personal_home() / "personal.db")
    old_connection.executescript(
        """
        CREATE TABLE education (
            education_id TEXT PRIMARY KEY,
            university TEXT NOT NULL,
            degree TEXT NOT NULL,
            location TEXT,
            date TEXT NOT NULL,
            description_pl TEXT,
            description_en TEXT
        );
        INSERT INTO education (education_id, university, degree, date)
        VALUES ('e_001', 'Gotham University', 'Magister informatyki', '2014-06');
        """
    )
    old_connection.commit()
    old_connection.close()

    init_schema()

    connection = sqlite3.connect(personal_home() / "personal.db")
    column_name_set = {row[1] for row in connection.execute("PRAGMA table_info(education)")}
    degree_pl = connection.execute(
        "SELECT degree_pl FROM education WHERE education_id = 'e_001'"
    ).fetchone()[0]
    connection.close()

    assert {"degree_pl", "degree_en"} <= column_name_set
    assert degree_pl == "Magister informatyki"


def test_existing_education_gets_university_language_columns_and_backfill(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "q"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "p"))
    personal_home().mkdir(parents=True, exist_ok=True)

    old_connection = sqlite3.connect(personal_home() / "personal.db")
    old_connection.executescript(
        """
        CREATE TABLE education (
            education_id TEXT PRIMARY KEY,
            university TEXT NOT NULL,
            degree TEXT NOT NULL,
            location TEXT,
            date TEXT NOT NULL,
            description_pl TEXT,
            description_en TEXT
        );
        INSERT INTO education (education_id, university, degree, date)
        VALUES ('e_001', 'Gotham University', 'Magister informatyki', '2014-06');
        """
    )
    old_connection.commit()
    old_connection.close()

    init_schema()

    connection = sqlite3.connect(personal_home() / "personal.db")
    column_name_set = {row[1] for row in connection.execute("PRAGMA table_info(education)")}
    university_pl, university_en = connection.execute(
        "SELECT university_pl, university_en FROM education WHERE education_id = 'e_001'"
    ).fetchone()
    connection.close()

    assert {"university_pl", "university_en"} <= column_name_set
    assert "university" not in column_name_set
    assert university_pl == "Gotham University"
    assert university_en is None


def test_qualification_schema_does_not_create_personal_database(tmp_path, monkeypatch):
    from core.db import init_qualification_schema

    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "q"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "p"))

    init_qualification_schema()

    assert (tmp_path / "q" / "resuai.db").is_file()
    assert not (tmp_path / "p").exists()
