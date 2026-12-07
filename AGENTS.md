# ResuAI — instrukcje dla agenta

Narzędzie lokalne: agent generuje CV pod ofertę, ResuAI trzyma kwalifikacje, scala z danymi osobowymi i zapisuje niezmienny rekord aplikacji. Ustalenia są w `docs/` — ten plik jest tylko mapą.

## Co czytać przed zmianą kodu

| Temat | Dokument |
|---|---|
| pojęcia: fakt, rola, tytuł oficjalny i prezentowany, oferta, aplikacja, rewizja | [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| moduły, kto pisze do której bazy, przepływ do PDF, granica prywatności | [docs/system/architektura.md](docs/system/architektura.md) |
| narzędzia MCP, payload, kody błędów, lokalne ścieżki HTTP | [docs/system/mcp-contract.md](docs/system/mcp-contract.md) |
| obraz, dwa wejścia, wolumeny, compose, podłączenie agenta | [docs/system/docker.md](docs/system/docker.md) |
| nazwy identyfikatorów, także w TypeScripcie | [docs/standards/coding/naming.md](docs/standards/coding/naming.md) |
| domeny, warstwy i style konsoli SPA (SolidJS + TS) | [docs/standards/frontend/frontend-architecture.md](docs/standards/frontend/frontend-architecture.md) |
| granice modułów, walidacja, UUID v7, UTC, logowanie, `RESUAI_QUALIFICATION_HOME` / `RESUAI_PERSONAL_HOME` | [docs/standards/backend/python-conventions.md](docs/standards/backend/python-conventions.md) |
| branch, commit, PR, merge | [docs/process/praca-z-git.md](docs/process/praca-z-git.md) |
| decyzje przebudowy na MCP i ich uzasadnienia | [.github/tasks/AGENT_MCP_REDESIGN.md](.github/tasks/AGENT_MCP_REDESIGN.md) |
| gdzie żyją tickety, etykiety triage, jak czytać glossary i ADR-y | [docs/agents/](docs/agents/domain.md) |

Czytaj potrzebną sekcję, nie całość. W odpowiedzi podaj dokument i sekcję, których użyłeś. Jeśli dokument i ten plik się różnią, wygrywa dokument.

## Twarde ograniczenia

- `RESUAI_PERSONAL_HOME` / wolumen `resuai-personal` i `personal.db` to dane osobowe użytkownika. Nie czytaj ich, nie wypisuj w logach, nie wklejaj do testów ani do fixtures.
- Kontener MCP dostaje wyłącznie wolumen `resuai-qualifications`, i proces MCP nie może otwierać `personal.db`. To jest cała granica prywatności — naruszona raz, przestaje istnieć.
- Zero kluczy API i zero klientów LLM. Myślenie robi agent wywołujący narzędzia.
- Nie dodawaj zależności, dopóki nie da się tego zrobić w standardowej bibliotece albo w tym, co już jest w `requirements.txt`.
- Wszystko działa w Dockerze. Host nie potrzebuje Pythona ani Playwrighta; nie dodawaj kroków instalacji na hoście.

## Uruchomienie

```bash
docker compose build
docker compose up -d console      # konsola na http://127.0.0.1:${RESUAI_HOST_PORT:-57321}
docker compose logs -f console
docker compose run --rm console python -m pytest
```

Agent uruchamia MCP jako `docker run -i --rm --network none -v resuai-qualifications:/data -e RESUAI_QUALIFICATION_HOME=/data -e RESUAI_HOST_PORT=57321 resuai python mcp_server.py`. Obie zmienne są obowiązkowe: bez pierwszej proces czyta `~/.local/share/resuai/qualifications` w kontenerze zamiast wolumenu, bez drugiej `preview_url` nie trafia w port konsoli. Gotowy wpis leży w `.mcp.json`, opis w `docs/system/docker.md`.

Zmianę uznaje się za sprawdzoną tylko wtedy, gdy uruchomiono testy dotyczące ścieżki, której dotyczy: `docker compose run --rm console python -m pytest tests/ -q`. Brak testu na daną ścieżkę to luka do domknięcia, nie zgoda na „sprawdziłem ręcznie”.

## Styl pracy

- Zmiana zachowania = zmiana dokumentu w tym samym commicie, jeśli ustalenie się zmienia.
- Nowy plik dokumentacji dopisz do tabeli w `docs/README.md`.
- Commit i PR według `docs/process/praca-z-git.md`.

## Agent skills

### Issue tracker

Tickety i specy to pliki markdown w `.scratch/<feature>/` w tym repo. Zobacz `docs/agents/issue-tracker.md`.

### Triage labels

Domyślne pięć ról: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. Zobacz `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `docs/GLOSSARY.md` plus `docs/adr/` (powstaje leniwie). Zobacz `docs/agents/domain.md`.

