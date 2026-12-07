"""Wspólne dane testowe: katalog ról i draft w kontrakcie „rola + punkty"."""

ROLE_ID_LIST = (
    "01a24000-0000-7000-8000-000000000001",
    "01a24000-0000-7000-8000-000000000002",
)


def valid_role_catalog() -> list[dict]:
    """Dwie role, żeby dało się sprawdzić kolejność narzucaną przez serwer."""
    return [
        {
            "role_id": ROLE_ID_LIST[0],
            "company_name": "Wayne Enterprises",
            "period_start": "2019-03",
            "period_end": None,
            "description_text": "Backend do płatności i wewnętrzne API.",
        },
        {
            "role_id": ROLE_ID_LIST[1],
            "company_name": "Gotham Labs",
            "period_start": "2016-01",
            "period_end": "2019-02",
            "description_text": "Serwisy raportowe i migracje danych.",
        },
    ]


def valid_draft(language: str = "pl") -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": language,
        "posting_summary": "Backend do płatności: Python, PostgreSQL, Docker.",
        "experience": [
            {
                "role_id": ROLE_ID_LIST[0],
                "title_presented": "Backend Developer",
                "bullet_list": [
                    "Wdrożyłem potok CI/CD skracając czas wdrożenia z 45 do 6 minut",
                    "Przepisałem moduł rozliczeń na asynchroniczny, redukując czas odpowiedzi z 900 do 180 ms",
                ],
            },
            {
                "role_id": ROLE_ID_LIST[1],
                "title_presented": "Backend Developer",
                "bullet_list": [
                    "Przeniosłem raporty do magazynu kolumnowego skracając ich czas z 40 do 3 sekund",
                    "Zautomatyzowałem migracje danych, co usunęło ręczne okienka serwisowe",
                ],
            },
        ],
        "skill_category_list": [{"category_name": "Backend", "skill_list": ["Python", "PostgreSQL"]}],
        "project_list": [
            {
                "title": "System rozliczeń",
                "text": "Serwis obsługujący 30 000 transakcji dziennie.",
                "technologies": ["Python", "PostgreSQL"],
            }
        ],
    }


def seed_role_catalog() -> None:
    """Katalog ról w bieżącym środowisku testu — wołane po ustawieniu ścieżek baz."""
    from core.db import init_qualification_schema
    from core.role import save_role_catalog

    init_qualification_schema()
    save_role_catalog(valid_role_catalog())
