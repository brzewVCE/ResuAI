"""Wspólne dane testowe: draft w nowym kontrakcie (wolny tekst od agenta)."""


def valid_draft(language: str = "pl") -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": language,
        "posting_summary": "Backend do płatności: Python, PostgreSQL, Docker.",
        "experience": [
            {
                "title_presented": "Backend Developer",
                "company_name": "Wayne Enterprises",
                "period_start": "2019-03",
                "period_end": None,
                "bullet_list": [
                    "Wdrożyłem potok CI/CD skracając czas wdrożenia z 45 do 6 minut",
                    "Przepisałem moduł rozliczeń na asynchroniczny, redukując czas odpowiedzi z 900 do 180 ms",
                ],
            }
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
