# Docker

> **Dla kogo:** każdy, kto uruchamia albo pakuje ResuAI
> **Wersja:** 1.0

Całość działa w Dockerze: host nie potrzebuje Pythona ani przeglądarki Playwright. Jeden obraz, dwa wejścia — konsola (`app.py`) i serwer MCP (`mcp_server.py`). Granicę prywatności trzymają **wolumeny**, nie kod.

## Dwa wejścia, jeden obraz

| Wejście | Komenda | Sieć | Wolumeny |
|---|---|---|---|
| konsola | `python app.py` | `-p 127.0.0.1:${RESUAI_HOST_PORT:-57321}:5000` | `resuai-qualifications:/data`, `resuai-personal:/personal` |
| MCP | `python mcp_server.py` | `--network none` | tylko `resuai-qualifications:/data` |

Dwa obrazy kupiłyby nic: kod jest ten sam, a granica prywatności jest na poziomie zamontowanych danych. Kontener MCP nie ma zamontowanego `resuai-personal`, więc nie może odczytać `personal.db` nawet gdyby kod próbował.

## Zmienne środowiskowe

| Zmienna | Domyślnie | Znaczenie |
|---|---|---|
| `RESUAI_QUALIFICATION_HOME` | `~/.local/share/resuai/qualifications` | `resuai.db` i `pdf/` |
| `RESUAI_PERSONAL_HOME` | `~/.local/share/resuai/personal` | `personal.db` i `uploads/` |
| `RESUAI_PORT` | `5000` | port nasłuchu konsoli w kontenerze; z niego korzysta renderer PDF, bo Playwright łączy się z loopbackiem kontenera, nie hosta |
| `RESUAI_HOST_PORT` | `57321` | port konsoli na hoście; czytany przez compose, nie przez aplikację |

Dwa katalogi zamiast jednego wspólnego, bo tylko jeden z nich wolno montować procesowi MCP. Proces MCP nie dostaje `RESUAI_PERSONAL_HOME`.

`RESUAI_HOST_PORT` ustawia się w `.env` obok `compose.yaml` (`RESUAI_HOST_PORT=8080`) albo w środowisku wywołania. Aplikacja dowiaduje się o porcie tylko przez binding w compose — `RESUAI_PORT` zostaje wewnątrz kontenera i nie zależy od portu na hoście.

## `compose.yaml`

```yaml
services:
  console:
    build: .
    image: resuai
    command: ["python", "app.py"]
    ports:
      - "127.0.0.1:${RESUAI_HOST_PORT:-57321}:5000"
    environment:
      RESUAI_QUALIFICATION_HOME: /data
      RESUAI_PERSONAL_HOME: /personal
      RESUAI_PORT: "5000"
      RESUAI_HOST_PORT: ${RESUAI_HOST_PORT:-57321}
    volumes:
      - resuai-qualifications:/data
      - resuai-personal:/personal

volumes:
  resuai-qualifications:
    name: resuai-qualifications
  resuai-personal:
    name: resuai-personal
```

Port hostowy czytany jest tylko z `RESUAI_HOST_PORT`; brak zmiennej znaczy `57321`. Wartość wchodzi do `preview_url` zwracanego przez `create_application`, więc agent dostaje poprawny adres bez konfiguracji po swojej stronie.

Nazwy wolumenów są przypięte przez `name:`, bo agent montuje wolumen poza compose: `docker run -v resuai-qualifications:/data`. Bez przypięcia compose prefiksuje nazwę nazwą projektu (`resuai_resuai-qualifications`), a `docker run` z literałem z tej dokumentacji tworzy **nowy, pusty** wolumen — agent widzi zero notatek i zero aplikacji, bez żadnego błędu. Instalacja założona przed przypięciem nazw ma dane w wolumenach z prefiksem; przenosi je raz:

```bash
for VOLUME in qualifications personal; do
  docker volume create "resuai-$VOLUME" >/dev/null
  docker run --rm -v "resuai_resuai-$VOLUME":/from -v "resuai-$VOLUME":/to alpine sh -c 'cp -a /from/. /to/'
done
```

Stare wolumeny zostają nietknięte, więc nic nie ginie — nowe są kopią. `compose.yaml` nie ma `healthcheck`: trasa `GET /api/health` istnieje, ale nic jej nie woła, więc healthcheck nie miałby odbiorcy.

MCP nie jest usługą compose — agent uruchamia go jako proces jednorazowy, bo stdio wymaga, żeby kontener żył dokładnie tyle, co sesja agenta.

## Podłączenie do agenta

W repo leży gotowy [`.mcp.json`](../../.mcp.json): Claude Code i klienci czytający ten plik biorą serwer bez żadnej konfiguracji. Reszta agentów dostaje ten sam wpis ręcznie:

```json
{
  "mcpServers": {
    "resuai": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm", "--network", "none",
        "-v", "resuai-qualifications:/data",
        "-e", "RESUAI_QUALIFICATION_HOME=/data",
        "-e", "RESUAI_HOST_PORT=57321",
        "resuai", "python", "mcp_server.py"
      ]
    }
  }
}
```

`RESUAI_HOST_PORT` jest potrzebny, bo `preview_url` zwracany przez `create_application` składa się z portu hosta i tokenu z wolumenu; bez tej zmiennej MCP wpisałby domyślne `57321` i adres mógłby nie trafiać w działającą konsolę.

`-i` jest obowiązkowe — bez niego stdio nie działa. `-t` jest zabronione, bo psuje strumień. `--network none` jest bezpieczne, bo render PDF nie potrzebuje sieci.

## Dockerfile

Obraz jest dwuetapowy: etap `node` buduje SPA, etap docelowy bierze tylko gotowe pliki.

1. **Etap `node`** — `node:22-alpine`, `npm ci`, `npm run build` w `frontend/`. Wynik `frontend/dist/` idzie do etapu docelowego jako `static/app/`.
2. **Etap docelowy** — baza `mcr.microsoft.com/playwright/python`, przeglądarka i zależności systemowe już w niej, a render PDF to jedyne miejsce, gdzie Playwright jest potrzebny.
   Wersja pakietu `playwright` w `requirements.txt` jest przypięta do tagu tej bazy: obraz ma przeglądarki jednej wersji, a `pip` bez przypięcia wciąga najnowszego klienta i render pada z `Executable doesn't exist`. Podnoszenie wersji to jedna zmiana na dwóch plikach; pilnuje tego `tests/test_render_runtime.py`.

Build SPA nie trafia do runtime'u: w obrazie końcowym nie ma katalogu `node_modules` ani `node`.

Wymagania budowy:

1. Obraz działa jako użytkownik nie-root o UID przekazanym w `--build-arg UID` (domyślnie 1000), żeby pliki w wolumenach nie były rootowe na hoście.
2. `PLAYWRIGHT_BROWSERS_PATH` ustawiony na katalog w obrazie, nie w wolumenie.
3. `.dockerignore` wycina `.git`, `static/uploads`, `*.pdf`, `.env`, `node_modules` i lokalne katalogi danych. `fixtures/` **zostaje** w obrazie, bo seed uruchamiany jest jako `docker compose run --rm console python fixtures/seed.py` — wycięcie katalogu rozbroiłoby ten krok.
4. Zero sekretów w obrazie: nie ma kluczy API, nie ma `personal.db`.
5. `HEALTHCHECK` w obrazie nie jest potrzebny — liveness jest w `compose.yaml`.

## Kolejność uruchomienia

```bash
docker compose build
docker compose up -d console
```

Schemat powstaje sam: konsola woła `init_schema()` przy starcie, proces MCP woła wyłącznie `init_qualification_schema()` — dlatego kontener MCP nigdy nie utworzy `personal.db`, nawet pustego.

Pierwsze uruchomienie bez wolumenów tworzy puste bazy. Dane startowe z `fixtures/` wgrywa się świadomie:

```bash
docker compose run --rm console python fixtures/seed.py bruce_wayne
```

Seed kasuje profil osobowy, więc odmawia pracy, gdy w bazach jest już notatka albo imię: wypisuje powód i kończy się kodem 1. Na instalacji z prawdziwymi danymi nie nadpisze niczego przez przypadek — najpierw usuń dane świadomie.
Wolumeny **nie** są w repo i nie mogą być commitowane. Kopia zapasowa danych osobowych:

```bash
docker run --rm -v resuai-personal:/personal -v "$PWD":/backup alpine tar czf /backup/personal.tgz -C / personal
```

## Czego Docker nie zmienia

- Nie zastępuje testu `tests/test_privacy.py`. Brak zamontowanego wolumenu to warstwa druga; warstwa pierwsza to brak kodu, który by tę bazę otwierał.
- Nie zwalnia z walidacji na granicy. Kontener nie jest granicą zaufania, tylko granicą danych.
- Nie dodaje uwierzytelniania. Konsola nasłuchuje wyłącznie na `127.0.0.1`.
