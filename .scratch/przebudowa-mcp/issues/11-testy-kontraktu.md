# 11: Testy kontraktu — prywatność i odrzucenia

**Co dostarcza:** kryteria akceptacji 2, 3, 5 i 6 ze specu przestają być deklaracją, a stają się asercjami. Granica prywatności ma test, który padnie przy pierwszym wycieku pola; walidator ma test na każdy kod błędu z tabeli; golden path przechodzi całą drogę od katalogu do rewizji.

**Blocked by:** 08

**Status:** resolved

- [x] `tests/test_privacy.py`: żadne z sześciu narzędzi nie zwraca kluczy z listy zakazanej ani pól osobowych (imię, firma, okres, edukacja, certyfikat, kontakt, zdjęcie)
- [x] `tests/test_privacy.py`: w procesie MCP nie powstaje połączenie z `personal.db` — sprawdzone podstawionym `connect_personal`, które rzuca, jeśli zostanie wywołane
- [x] `tests/test_validate.py`: każdy kod z tabeli błędów ma test z `code` i `errors`, w tym wymyślony `q_id` i tytuł regulowany
- [x] golden path: katalog → draft → `create_application` → `load_application` → `create_cv_revision`, wszystko zielone
- [x] testy działają jednym poleceniem w kontenerze, na katalogach tymczasowych — nie dotykają prawdziwych wolumenów
- Zrobione: `tests/test_privacy.py` (zakazane klucze, brak wartości osobowych w odpowiedziach sześciu narzędzi, wybuchające `connect_personal` w `core.application`/`core.merge`/`core.personal`, brak `personal.db` po `init_qualification_schema`), `tests/test_validate.py` (każdy kod tabeli: `invalid_payload`, `invalid_language`, `unknown_qualification_id`, `regulated_title`, `seniority_mismatch`, `empty_experience`, `limit_exceeded`, `missing_translation`, `missing_role_private`, `role_in_use`, `qualification_in_use`, `application_not_found`), `tests/test_golden_path.py` (katalog → draft → `create_application` → `load_application` → `create_cv_revision` → kompozycja z profilem).
- `tests/conftest.py` ustawia oba katalogi danych na tymczasowe dla każdego testu, więc jedno `python -m pytest tests/ -q` nie dotyka prawdziwych wolumenów nawet w module, który zapomni o `monkeypatch`.
- Weryfikacja: `pytest` 113 zielonych w 13 s; PDF wymaga Playwright, więc render sprawdza się w kontenerze (`docker compose run --rm console python -m pytest tests/ -q`).
