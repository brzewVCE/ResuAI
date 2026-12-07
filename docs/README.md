# Dokumentacja ResuAI

Jedno źródło ustaleń: dokumenty. Reguła agenta (`docs/rules/project-context.mdc`) jest wyciągiem z nich, nie odwrotnie.

## Dokumenty

| Ścieżka | Co trzyma |
|---|---|
| `GLOSSARY.md` | wspólny język: fakt, rola, tytuł oficjalny i prezentowany, oferta, aplikacja, rewizja |

### system — co jest

| Ścieżka | Co trzyma |
|---|---|
| `system/architektura.md` | moduły, kto pisze do której bazy, przepływ od oferty do PDF-a, granica prywatności |
| `system/mcp-contract.md` | sześć narzędzi MCP, kształt payloadu, kody błędów, lokalne ścieżki HTTP |
| `system/docker.md` | obraz, dwa wejścia, wolumeny, `compose.yaml`, podłączenie agenta |

### standards — jak piszemy kod

| Ścieżka | Co trzyma |
|---|---|
| `standards/backend/python-conventions.md` | granice modułów, walidacja na granicy, UUID v7, UTC, logowanie, konfiguracja przez `RESUAI_QUALIFICATION_HOME` / `RESUAI_PERSONAL_HOME`, antywzorce |
| `standards/coding/naming.md` | nazwy identyfikatorów: wzorzec, czasowniki, sufiksy kolekcji, zakazane słowa |

### standards/frontend — jak piszemy konsolę

| Ścieżka | Co trzyma |
|---|---|
| `standards/frontend/frontend-architecture.md` | domeny, granice importów, warstwy `api`/`service`/`ui`, routing SPA, jedno źródło podglądu i PDF, typowanie, błędy |
| `standards/frontend/frontend-style.md` | podział Tailwind kontra vanilla-extract, tokeny i theme contract, zakazy kolorów inline |
| `standards/frontend/frontend-assets.md` | kategorie assetów, `src/assets` kontra `public`, SVG, formaty obrazów, budżety, zdjęcie profilowe |

### process — jak pracujemy

| Ścieżka | Co trzyma |
|---|---|
| `process/praca-z-git.md` | branch, commit, tytuł PR, opis PR, rebase, merge |

### decyzje

| Ścieżka | Co trzyma |
|---|---|
| `../.github/tasks/AGENT_MCP_REDESIGN.md` | uzgodniony projekt przebudowy: 15 decyzji z uzasadnieniami, plan implementacji, kryteria akceptacji |

### agents — jak pracują skille

| Ścieżka | Co trzyma |
|---|---|
| `agents/issue-tracker.md` | gdzie żyją tickety i specy: pliki markdown w `.scratch/`, konwencje, operacje wayfindera |
| `agents/triage-labels.md` | mapowanie pięciu ról triage na łańcuchy etykiet |
| `agents/domain.md` | jak czytać glossary i ADR-y, układ plików domenowych, zgłaszanie sprzeczności |

## Reguła agenta

Jedna reguła `docs/rules/project-context.mdc` (`alwaysApply: true`): mapa dokumentów i wskazanie, który czytać przy jakim pliku. Treść ustaleń zostaje w dokumentach — reguła niesie tylko mapę.

Cursor czyta reguły wyłącznie z `.cursor/rules` w otwartym katalogu. Kopia leży w `.cursor/rules/project-context.mdc`; przy zmianie reguły aktualizuj oba pliki. Harnessy czytające `AGENTS.md` (Vibe, Codex) dostają ten sam tekst przez `AGENTS.md` w roocie repo.

## Zasady

1. Ustalenia projektu są w dokumentach, nie w regułach.
2. Zmiana ustalenia: dokument → reguła → kopia w `.cursor/rules`.
3. Jeśli reguła i dokument się różnią, wygrywa dokument.
4. W odpowiedzi podaj dokument i sekcję, których użyłeś.
5. Nowy dokument dopisujemy do tabeli powyżej w tym samym commicie.

## Skąd te dokumenty

Struktura i większość reguł pochodzą z dokumentacji projektu Politrade, przycięte do skali ResuAI: jedno narzędzie lokalne w Dockerze, jeden użytkownik, brak mikroserwisów. System zgłoszeń jest, ale lokalny: pliki w `.scratch/`, bez GitHuba (`agents/issue-tracker.md`). Odrzucone części i powody są w historii commitów; nie przenosimy ich tutaj, żeby nie utrzymywać martwych reguł.
