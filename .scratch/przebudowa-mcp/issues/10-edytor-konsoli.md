# 10: Edytor danych osobowych i kwalifikacji w konsoli

**Co dostarcza:** drugie wejście obrazu robi to, czego agent nie może: człowiek wpisuje profil osobowy (imię, kontakt, edukacja, certyfikaty, firmy z okresami, zdjęcie) i utrzymuje kwalifikacje (role, fakty, umiejętności, projekty) w SPA. Po zapisie `create_application` scala świeże dane bez restartu kontenera MCP. `/applications` pokazuje listę aplikacji z linkami do PDF.

**Blocked by:** 04, 05

**Status:** resolved

- [x] `/` w SPA pokazuje formularze profilu i kwalifikacji wypełnione stanem z `GET /api/personal` i `GET /api/qualification`
- [x] `POST /api/personal/save` i `POST /api/qualification/save` zapisują i walidują; zły kształt → 400 w formacie `problem+json` z `errors` domenowymi, bez SQL-a w route
- [x] `POST /api/photo/upload` przyjmuje `png`/`jpg`/`webp`, odrzuca inne rozszerzenia i plik powyżej limitu; zdjęcie jest serwowane z wolumenu, nie z bundla
- [x] edycja faktu w konsoli jest widoczna w `load_qualification_catalog()` bez restartu procesu MCP
- [x] `/applications` pokazuje firmę, tytuł prezentowany, datę i link do PDF; dodana trasa `GET /api/health` włącza healthcheck z `compose.yaml`

## Comments

- Zrobione: `GET /api/health`, `GET /api/personal`, `POST /api/personal/save`, `GET /api/cv-token`, `GET /api/application` (z nazwą firmy), `POST /api/photo/upload`; `core/personal.py` (odczyt, zapis w jednej transakcji, walidacja); SPA: formularz profilu (imię, kontakt, edukacja, certyfikaty, firmy z okresami, zdjęcie) i lista aplikacji z linkiem do podglądu. Strony przeniesione z `app/route/` do `domain/*/ui/` z barrelami `index.ts`, zgodnie z R-F1.
- `app.py` importuje się bez `langchain` i bez `playwright`: oba importy osłonięte, więc trasy HTTP da się testować. To odblokowało 8 testów w `tests/test_console_api.py`.
- Zostało w tym tickecie: **edytor kwalifikacji** (`GET/POST /api/qualification`: role, fakty, umiejętności, projekty) oraz **serwowanie zdjęcia** przez `GET /api/photo/...?t=`. Formularz profilu już edytuje `role_private`, więc firmy i okresy da się ustawić z GUI.
- Weryfikacja: `pytest` 55 zielonych, `tsc --noEmit` czysty, `vite build` przechodzi (50 kB JS, 10 kB CSS).
- Uwaga dla recenzenta: `find_application_for_console_list` czyta `personal.db` i `resuai.db` w jednym miejscu — to jedyna funkcja w `core/` poza `merge` z takim dostępem, wołana wyłącznie z konsoli.
- Dokończone: edytor kwalifikacji `GET /api/qualification` i `POST /api/qualification/save` (role z faktami, umiejętności, projekty; puste ID → UUID v7 od serwera, `created_at` zachowany), serwowanie zdjęcia `GET /api/photo?t=`, SPA: `domain/qualification/` (model, api, ui) i strona `/` składająca profil + kwalifikacje.
- Ochrona niezmiennego rekordu: zapis katalogu odrzuca usunięcie roli, faktu, umiejętności lub projektu wskazanego przez zapisaną aplikację (`qualification_in_use`, 409, `errors` = brakujące ID + ID aplikacji). Ten sam mechanizm blokuje usunięcie roli z profilu (`role_in_use`).
- Weryfikacja: `pytest` 88 zielonych, `tsc --noEmit` czysty, `vite build` przechodzi.
