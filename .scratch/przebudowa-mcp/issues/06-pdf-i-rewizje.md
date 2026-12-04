# 06: PDF i rewizje

**Co dostarcza:** kompozycja staje się plikiem. `core/render.py` otwiera w Playwright trasę `/cv/{application_id}?t=` na loopbacku kontenera, czeka na `data-cv-ready` i drukuje PDF do `/data/pdf/`; `create_application` zwraca `pdf_path`, `POST /api/pdf/{application_id}` daje plik do pobrania. `create_cv_revision(application_id)` tworzy rewizję o numer wyżej, po uzupełnieniu danych osobowych albo po poprawkach — stara rewizja zostaje nietknięta.

**Blocked by:** 05

**Status:** ready-for-agent

- [ ] `create_application` zwraca `pdf_path` wskazujący na istniejący plik; PDF otwiera się i ma wszystkie sekcje kompozycji
- [ ] `POST /api/pdf/{application_id}` zwraca plik do pobrania, a nie 500
- [ ] `create_cv_revision` podnosi `revision` o 1, stary wiersz `cv_versions` zostaje niezmieniony, nowe zdarzenie ląduje w `cv_events`
- [ ] `render_failed` wraca jako dane z kodem, nie jako stack trace przez stdio
- [ ] w odpowiedziach jest ścieżka w kontenerze (`/data/pdf/...`), nigdy ścieżka hosta
