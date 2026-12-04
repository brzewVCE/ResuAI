# 06: PDF i rewizje

**Co dostarcza:** kompozycja staje się plikiem. `core/render.py` otwiera w Playwright trasę `/cv/{application_id}?t=` na loopbacku kontenera, czeka na `data-cv-ready` i drukuje PDF do `/data/pdf/`; `create_application` zwraca `pdf_path`, `POST /api/pdf/{application_id}` daje plik do pobrania. `create_cv_revision(application_id)` tworzy rewizję o numer wyżej, po uzupełnieniu danych osobowych albo po poprawkach — stara rewizja zostaje nietknięta.

**Blocked by:** 05

**Status:** resolved

- [ ] `create_application` zwraca `pdf_path` wskazujący na istniejący plik; PDF otwiera się i ma wszystkie sekcje kompozycji
- [ ] `POST /api/pdf/{application_id}` zwraca plik do pobrania, a nie 500
- [ ] `create_cv_revision` podnosi `revision` o 1, stary wiersz `cv_versions` zostaje niezmieniony, nowe zdarzenie ląduje w `cv_events`
- [ ] `render_failed` wraca jako dane z kodem, nie jako stack trace przez stdio
- [ ] w odpowiedziach jest ścieżka w kontenerze (`/data/pdf/...`), nigdy ścieżka hosta

## Comments

- Zbudowane: `core/render.py` (`pdf_file_name`, `render_pdf`), `create_cv_revision` i `save_render` w `core/application.py`, narzędzie `create_cv_revision`, trasa `POST /api/pdf/<id>`.
- **Zmiana kontraktu, którą trzeba zaakceptować:** `create_application` nie zwraca już `pdf_path`. PDF powstaje z kompozycji, a kompozycja wymaga `personal.db`, którego proces MCP nie ma. Render przeniesiony do konsoli; `pdf_path` pojawia się w `find_application_list`/`load_application` dopiero po `POST /api/pdf`. Zapisane w `mcp-contract.md`.
- Weryfikacja: `pytest` 47 zielonych (5 nowych: numeracja rewizji, nietknięty poprzedni wiersz, zdarzenie `revision_create`, brak aplikacji, nazwa pliku PDF).
- **PDF nie wygenerowany lokalnie.** Zdjęte: przeglądarka i `libatomic1` (decyzja autora: oddzielne środowisko). Do sprawdzenia w kontenerze: `curl -X POST http://127.0.0.1:<port>/api/pdf/<application_id>` zwraca PDF, a `data-cv-ready` czeka na dane.
