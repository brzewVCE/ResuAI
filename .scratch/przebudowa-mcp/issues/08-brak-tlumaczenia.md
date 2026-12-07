# 08: Brak tłumaczenia to błąd, nie ostrzeżenie

**Co dostarcza:** CV angielskie, w którym którykolwiek pokazany element nie ma angielskiej wersji, kończy się twardym błędem `missing_translation` z listą braków — zamiast cichego mixed-language CV. Tłumaczenia faktów i projektów są cache'owane per `(id, language)`, więc dwie aplikacje EN nigdy nie mają dwóch różnych wersji tego samego faktu.

**Blocked by:** 05

**Status:** resolved

- [x] draft EN z faktem bez tłumaczenia → `status: error`, `code: missing_translation`, `errors` listuje konkretne pola
- [x] draft PL nie wymaga żadnych tłumaczeń i przechodzi
- [x] ten sam fakt użyty w dwóch aplikacjach EN renderuje identyczną treść — cache per `(qualification_id, language)`
- [x] przyjęty draft EN renderuje PDF w całości po angielsku; brak fallbacku na polski w którymkolwiek polu
- [x] uzupełnienie tłumaczenia w bazie + `create_cv_revision` daje CV bez braków, a poprzednia rewizja zostaje
- Zrobione: tabele `qualification_translations` i `project_translations` (klucz `(id, language)`, `ON DELETE CASCADE`), `text_en` na fakcie i `title_en`/`text_en` na projekcie w `load_qualification_catalog()`, zapis w `save_qualification_catalog()`, walidacja `_validate_translation` (tylko EN) i twardy błąd `missing_translation` z listą ścieżek pól. `merge_cv` bierze tekst z tłumaczenia dla EN i rzuca wyjątek, gdy go brak — brak fallbacku na polski.
- Edytor konsoli ma pola EN dla faktów i projektów, więc tłumaczenia wpisuje się bez grzebania w bazie.
- Weryfikacja: `pytest` 96 zielonych (8 nowych w `tests/test_missing_translation.py`), `tsc --noEmit` czysty, `vite build` przechodzi.
