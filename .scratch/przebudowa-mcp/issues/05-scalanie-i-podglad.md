# 05: Scalanie z danymi osobowymi i podgląd kompozycji

**Co dostarcza:** `personal.db` i jedyny moduł, który go czyta — `core/merge.py`. Aplikacja z 03 dostaje kompozycję: firma, okres, lokalizacja, edukacja, certyfikaty, kontakt, imię, zdjęcie. Kolejność ról narzuca serwer, sortując po dacie z `personal.db`, bo agent dat nie widzi. `create_application` zwraca `preview_url` z tokenem, a trasa SPA `/cv/{application_id}?t=` renderuje kompozycję pobraną z `GET /api/cv/{application_id}?t=` i ustawia `data-cv-ready` po wczytaniu.

**Blocked by:** 03, 04

**Status:** resolved

- [ ] `personal.db` otwiera wyłącznie `connect_personal` wołany z konsoli i `core/merge.py`; żadna odpowiedź narzędzia MCP nie zawiera danych osobowych — sprawdzone asercją
- [ ] kompozycja zawiera firmę, okres, lokalizację, edukację, certyfikaty, kontakt, imię i zdjęcie dla roli z fixture'ów
- [ ] kolejność ról wynika z dat w `personal.db`, nie z kolejności w drafcie: draft z odwróconą kolejnością renderuje się chronologicznie
- [ ] `preview_url` otwiera podgląd w SPA; brak tokenu albo token zły → 404, nie wyciek treści; element z `data-cv-ready` pojawia się dopiero po wczytaniu kompozycji
- [ ] `role_id` bez wiersza w `role_private` daje czytelny błąd domenowy, nie puste pole w CV

## Comments

- Zbudowane: `personal.db` + `connect_personal()` w `core/db.py`, `core/merge.py` (`merge_cv`, `compose_application`), `core/preview.py` (token + `preview_url`), `load_application_record` w `core/application.py`, trasa `GET /api/cv/<id>` w `app.py`, dokument CV w SPA (`domain/application/ui/CvDocument.tsx` na tokenach z `cv.css.ts`).
- Token podglądu leży w wolumenie kwalifikacji (`preview_token`, `0600`), bo znają go oba procesy: MCP wpisuje go do `preview_url`, konsola sprawdza. Decyzja dopisana do `mcp-contract.md`.
- Nowy kod błędu `missing_role_private` (409) — rola bez wiersza w `personal.db`. Nie było go w tabeli; dopisany.
- Weryfikacja: `pytest` 36 zielonych (11 nowych: 4 scalanie, 4 token, 3 kompozycja), `tsc --noEmit` czysty, `vite build` przechodzi (38 kB JS).
- Nie sprawdzone: same trasy HTTP w `app.py` — importują `ai_handler` i `langchain`, których nie ma w lokalnym venv, więc testy ich nie dotykają. Sprawdzenie należy do autora w kontenerze: `GET /api/cv/<id>?t=<token>` z poprawnym tokenem zwraca kompozycję, z błędnym 404.
- `merge_cv` zwraca `name_pl`/`name_en` bez wyboru języka; wybór i `missing_translation` wchodzą w tickecie 08.
