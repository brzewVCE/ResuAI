# 07: Historia aplikacji — lista i odczyt z diffem

**Co dostarcza:** odpowiedź na pytanie „co ja im właściwie powiedziałem”. `find_application_list(company_name?)` zwraca aplikacje z firmą, tytułem prezentowanym, datą, językiem, ścieżką PDF i URL-em oferty; filtrowanie po firmie robi serwer, bo agent nazwy firmy nie zna. `load_application(id)` zwraca zapisany draft, kompozycję, numer rewizji, ścieżkę PDF oraz diff względem obecnego stanu bazy: co wypadło i co się zmieniło w treści faktu.

**Blocked by:** 05

**Status:** resolved

- [ ] lista zwraca komplet pól z kontraktu, datę w ISO 8601 UTC; filtr po nazwie firmy zawęża wynik po stronie serwera
- [ ] `load_application` zwraca draft identyczny z zapisanym w 03, kompozycję, `revision` i `pdf_path`
- [ ] zmiana treści faktu w `resuai.db` → `changed_fact_list` z `text_then` i `text_now`; fakt nieużyty już w drafcie→ pominięty, a fakt usunięty z bazy, choć użyty → `removed_fact_list`
- [ ] nieistniejące ID → `application_not_found` z ID w `errors`
- [ ] diff nie zawiera danych osobowych — tylko identyfikatory faktów i treści z bazy kwalifikacyjnej

## Comments

- Zbudowane: `find_application_list`, `load_application` (z diffem), `save_composition` w `core/application.py`, narzędzia MCP obu.
- **Druga zmiana kontraktu:** lista i odczyt nie zwracają nazwy firmy ani kompozycji — firma i kompozycja są w `personal.db`, którego MCP nie widzi. Parametr `company_name?` zniknął z `find_application_list`; lista z firmą będzie w konsoli (`GET /api/application`, ticket 10).
- Diff liczy się względem zapisanej kompozycji (`cv_versions.merged_cv_json`), nie względem draftu — draft trzyma tylko ID faktów. Dopóki kompozycja nie została zapisana (pierwszy render), diff jest pusty i to jest poprawne.
- Weryfikacja: `pytest` 47 zielonych (6 nowych: lista z kompletem pól i bez firmy, pusta baza, odczyt draftu z rewizją, brak aplikacji, zmiana treści faktu, fakt usunięty z bazy).
