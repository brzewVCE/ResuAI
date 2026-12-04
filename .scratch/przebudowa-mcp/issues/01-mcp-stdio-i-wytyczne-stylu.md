# 01: MCP po stdio w Dockerze z wytycznymi stylu

**Co dostarcza:** agent (Claude Code, Cursor, Vibe) uruchamia kontener MCP po stdio i wywołuje pierwsze narzędzie: `load_writing_guidelines(pl|en)` zwraca reguły stylu przeniesione ze starych promptów. Każda odpowiedź ma kopertę `status: ok | error`; język spoza `pl|en` wraca jako `invalid_language`. Kontener nie ma sieci i nie ma zamontowanego wolumenu z danymi osobowymi, więc granica prywatności istnieje od pierwszego commita, a nie od etapu 4.

**Blocked by:** brak — można startować od razu

**Status:** resolved

- [ ] `docker compose build` i jedno polecenie uruchamia MCP po stdio; realny klient agenta widzi narzędzie i dostaje treść reguł
- [ ] treść PL i EN leży w `core/writing_guidelines/{pl,en}.md` jako kopia ze `static/prompts/*_{pl,en}.txt`, nie jako odwołanie do starych plików
- [ ] `language` spoza `pl|en` zwraca `status: error`, `code: invalid_language`, `errors` z wartością; brak wyjątku przez stdio
- [ ] kontener MCP działa z `--network none` i bez wolumenu `resuai-personal`; `-i` obecne, `-t` nieobecne
- [ ] `.dockerignore` wycina `.git`, wolumeny lokalne, `*.pdf`; w obrazie nie ma klucza API. Klient LLM znika razem z `langchain*` dopiero w tickecie 09, bo dziś wchodzi do obrazu przez stary `app.py` — ten punkt sprawdza się po 09

## Comments

- 2026-04-02: backend gotowy i zielony. `core/guidelines.py` czyta `core/writing_guidelines/{pl,en}.md`; `core/errors.py` niesie `ResuaiError` z `code` i `error_list()`; `mcp_server.py` ma `dispatch_tool_call` i rejestruje narzędzie w SDK `mcp` 2.3.0. Testy: `tests/test_guidelines.py` (3), `tests/test_mcp_tools.py` (2) — 5 zielonych.
- Round-trip po stdio sprawdzony realnym klientem MCP: narzędzie widoczne, `ok` z treścią EN, `invalid_language` z polskim komunikatem. To nie jest test w `tests/` — szew stdio nie był umówiony.
- `Dockerfile`, `compose.yaml`, `.dockerignore` **napisane, ale nie zbudowane**: w tej sesji nie ma Dockera. Punkt „`docker compose build` + realny klient” zostaje otwarty do sprawdzenia na twojej maszynie.
- Poprawki w dokumentach przy okazji: `docker.md` przestał twierdzić, że `.dockerignore` wycina `fixtures/` (seed by wtedy nie działał) i że healthcheck jest w compose (route `/api/health` powstaje dopiero w 09). `AGENTS.md`: zdanie o braku `tests/` zastąpione regułą uruchamiania testów.
- 2026-04-02: domknięte. Autor zbudował obraz (`docker compose build`, 266 s) i uruchomił testy w kontenerze: `5 passed`. Zdjęta blokada z 02.
- Pozostaje po stronie autora, poza kryteriami: podmiana tagu obrazu bazowego, jeśli `v1.49.0-noble` przestanie istnieć.
