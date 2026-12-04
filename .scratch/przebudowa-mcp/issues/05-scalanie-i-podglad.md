# 05: Scalanie z danymi osobowymi i podgląd kompozycji

**Co dostarcza:** `personal.db` i jedyny moduł, który go czyta — `core/merge.py`. Aplikacja z 03 dostaje kompozycję: firma, okres, lokalizacja, edukacja, certyfikaty, kontakt, imię, zdjęcie. Kolejność ról narzuca serwer, sortując po dacie z `personal.db`, bo agent dat nie widzi. `create_application` zwraca `preview_url` z tokenem, a trasa SPA `/cv/{application_id}?t=` renderuje kompozycję pobraną z `GET /api/cv/{application_id}?t=` i ustawia `data-cv-ready` po wczytaniu.

**Blocked by:** 03, 04

**Status:** ready-for-agent

- [ ] `personal.db` otwiera wyłącznie `connect_personal` wołany z konsoli i `core/merge.py`; żadna odpowiedź narzędzia MCP nie zawiera danych osobowych — sprawdzone asercją
- [ ] kompozycja zawiera firmę, okres, lokalizację, edukację, certyfikaty, kontakt, imię i zdjęcie dla roli z fixture'ów
- [ ] kolejność ról wynika z dat w `personal.db`, nie z kolejności w drafcie: draft z odwróconą kolejnością renderuje się chronologicznie
- [ ] `preview_url` otwiera podgląd w SPA; brak tokenu albo token zły → 404, nie wyciek treści; element z `data-cv-ready` pojawia się dopiero po wczytaniu kompozycji
- [ ] `role_id` bez wiersza w `role_private` daje czytelny błąd domenowy, nie puste pole w CV
