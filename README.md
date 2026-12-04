# ResuAI

Serwer danych dla agenta, który pisze CV pod konkretną ofertę. ResuAI nie generuje treści: trzyma kwalifikacje, scala je z Twoimi danymi osobowymi i zapisuje niezmienny rekord każdej aplikacji.

Podział ról jest fizyczny, nie umowny:

- **Agent** dostaje przez MCP Twoją notatkę o doświadczeniu i reguły stylu. Buduje z nich treść CV. Nie widzi imienia, kontaktu, edukacji, certyfikatów ani zdjęcia — te dokłada konsola.
- **Ty** wpisujesz te dane w konsoli pod `http://127.0.0.1:8080/`. Konsola to SolidJS + TypeScript serwowany przez ten sam obraz.
- **Kompozycja** łączy jedno z drugim dopiero przy podglądzie i PDF-ie, w procesie konsoli, który jako jedyny ma wolumen profilu.

## Uruchomienie

```bash
docker compose build
docker compose up -d console
```

Konsola: `http://127.0.0.1:${RESUAI_HOST_PORT}/` (domyślnie port z `.env`, np. `8080`).

Dane startowe (opcjonalnie, nadpisuje zawartość wolumenów):

```bash
docker compose run --rm console python fixtures/seed.py
```

## Dwa wejścia jednego obrazu

| Wejście | Proces | Widzi |
|---|---|---|
| MCP po stdio | `docker run -i --rm --network none -v resuai-qualifications:/data resuai mcp` | `resuai.db`: role, fakty, umiejętności, projekty, aplikacje |
| Konsola HTTP | `docker compose up console` | oba wolumeny: `resuai.db` i `personal.db` |

Kontener MCP dostaje tylko wolumen kwalifikacji i nie ma sieci. Nie może nawet utworzyć `personal.db` — to jest granica prywatności wyrażona w konfiguracji, nie w dobrej woli modelu.

## Narzędzia agenta

`load_writing_guidelines`, `load_qualification_note`, `create_application`, `find_application_list`, `load_application`, `create_cv_revision`. Kontrakt i kody błędów: [docs/system/mcp-contract.md](docs/system/mcp-contract.md).

## Rozwój bez Dockera

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cd frontend && npm ci && npm run build && cd ..
RESUAI_QUALIFICATION_HOME=/tmp/resuai/q RESUAI_PERSONAL_HOME=/tmp/resuai/p python app.py
```

Testy: `python -m pytest tests/ -q` (bez przeglądarki; PDF wymaga Playwright, więc render sprawdzasz w kontenerze).

## Dokumentacja

- [docs/GLOSSARY.md](docs/GLOSSARY.md) — wspólny język: fakt, rola, aplikacja, rewizja, wpis dwujęzyczny
- [docs/system/architektura.md](docs/system/architektura.md) — moduły i przepływ
- [docs/system/docker.md](docs/system/docker.md) — obraz, wolumeny, porty
- [docs/standards/](docs/standards/) — konwencje backendu i frontendu
- [AGENTS.md](AGENTS.md) — zasady pracy w repo

## Czego tu nie ma

Klienta modelu, klucza API, promptów wysyłanych do dostawcy i generowania treści po stronie serwera. Myślenie należy do agenta; ResuAI tylko przechowuje i scala.
