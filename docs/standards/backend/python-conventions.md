# Standardy kodu — Python

ResuAI to lokalne narzędzie jednego użytkownika, uruchamiane w Dockerze: `app.py` (Flask, tylko edycja danych osobowych, podgląd i eksport PDF), `mcp_server.py` (MCP po stdio), `core/*` i dwie bazy SQLite. Każda reguła jest sprawdzalna w review przez `grep`, odczyt sygnatury albo test.

## 1. Granice modułów

| Moduł | Odpowiada za | Nie zawiera |
|---|---|---|
| `app.py` | parsowanie żądania, JSON API dla konsoli, serwowanie builda SPA, `send_file`, wołanie `core/*` | SQL, walidacji, scalania, renderu, budowy ścieżek, wyglądu UI |
| `mcp_server.py` | deklaracja 6 narzędzi MCP, wołanie `core/*` | SQL, walidacji, renderu, dostępu do `personal.db` |
| `core/db.py` | połączenia i transakcje, `qualification_home()`, `personal_home()` | reguł domenowych, renderu |
| `core/catalog.py` | odczyt `resuai.db` do katalogu dla agenta: role, fakty, umiejętności, projekty | renderu, SQL-a poza `core/db.py`, pól osobowych |
| `core/application.py` | zapis oferty, aplikacji, rewizji i zdarzenia w jednej transakcji, `EVENT_TYPE_LIST` | walidacji, renderu, decyzji domenowych |
| `core/preview.py` | token podglądu w wolumenie kwalifikacji, budowa `preview_url` z `RESUAI_HOST_PORT` | renderu, SQL-a |
| `core/render.py` | PDF przez Playwright: otwiera trasę podglądu, czeka na `data-cv-ready`, zapisuje plik i ścieżkę w rewizji | zapisów draftu, walidacji |
| `core/personal.py` | odczyt i zapis profilu osobowego z konsoli, walidacja pól | renderu, SQL-a poza `core/db.py` |
| `spa.py` | katalog builda SPA, fallback tras klienta na `index.html`, blokada wyjścia poza katalog | renderu, SQL-a, wiedzy o domenie |
| `core/merge.py` | jedyny moduł, który scala `role_id` z `personal.db` | renderu, HTTP |
| `core/render.py` | HTML → PDF (Playwright) | zapisów do bazy |
| `core/validate.py` | walidacja draftu, kody błędów | SQL, renderu |
| `core/qualification.py` | `load_qualification_note`, `save_qualification_note`, tabela `qualification_note` | SQL w tym module |
| `core/guidelines.py` | `load_writing_guidelines`, `save_writing_guidelines`, tabela `writing_guidelines` | SQL w tym module |
| `core/ids.py` | UUID v7 | inne |

- R1.1 — `core/*` nie importuje `flask` ani `mcp`: `grep -rn "flask\|mcp" core/` zwraca pusto.
- R1.2 — `mcp_server.py` nie importuje `connect_personal`. Pilnuje tego `tests/test_privacy.py`, nie konwencja.
- R1.3 — `personal.db` otwiera wyłącznie `core/db.py:connect_personal`, wołane tylko z `app.py` i `core/merge.py`.
- R1.4 — funkcja widoku w `app.py` nie zawiera SQL, wywołań Playwright ani obliczeń na danych — deleguje do `core/*`.
- R1.5 — narzędzie MCP przyjmuje wejście, woła `core/*` i zwraca wynik. Walidacja i render w jednym narzędziu są błędem.
- R1.6 — kontener MCP nie ma zamontowanego wolumenu `resuai-personal`. Kod nie może zakładać, że `personal.db` jest w zasięgu procesu MCP — bo w kontenerze nie jest.

## 2. Walidacja na granicy systemu

- R2.1 — draft `create_application` przechodzi przez `core/validate.py` przed pierwszym zapisem; odrzucenie nie zostawia śladu w bazie.
- R2.2 — nieznane `qualification_id` / `skill_id` / `project_id` / `role_id` odrzucają całość. „Naprawianie” przez pominięcie nieznanego ID jest błędem.
- R2.3 — kolejność: kształt (typy, brakujące pola, `language_code` poza `pl|en`) → reguły domenowe (tytuł regulowany, szczebel). Dwie osobne funkcje, nie jeden `if`.
- R2.4 — walidacja dzieje się raz, na wejściu; dane z bazy są zaufane wewnątrz przepływu.
- R2.5 — walidacja formularza Flask siedzi w `core/validate.py`, route tylko przekazuje `request.form`.

## 3. Wyjątki domenowe i centralna obsługa

```python
class ResuaiError(Exception):
    code = "internal"
    status = 500

class UnknownQualificationError(ResuaiError):
    code, status = "unknown_qualification_id", 400
    def __init__(self, qualification_id_list: list[str]) -> None:
        super().__init__(f"unknown ids: {qualification_id_list}")
        self.qualification_id_list = qualification_id_list
```

- R3.1 — wyjątek konkretny dziedziczy po `ResuaiError` za pośrednictwem jednej z rodzin: `ValidationError`, `NotFoundError`, `ConflictError`, `RenderError`. Dziedziczenie po `Exception` jest błędem.
- R3.2 — wyjątek niesie `code` (maszynowy, `snake_case`), tekst po angielsku i pola ze szczegółami. Komunikat nie zawiera ścieżek plików.
- R3.3 — mapowanie typ → status HTTP jest w jednym `@app.errorhandler(ResuaiError)`, a typ → `{status, code}` w jednym miejscu `mcp_server.py`. Kody muszą być te same co w `docs/system/mcp-contract.md`.
- R3.4 — route i narzędzie MCP nie łapią wyjątku domenowego. Wyjątek leci do punktu z R3.3.
- R3.5 — `except Exception` jest dozwolony tylko po to, by wycofać transakcję i rzucić dalej (`raise`). Połykanie bez `raise` — zakaz.

## 4. Identyfikatory, daty, nazwy

- R4.1 — klucze `application_id`, `cv_version_id`, `event_id` powstają wyłącznie w `core/ids.py:new_id()` (UUID v7). `uuid4`, licznik i ID z draftu agenta są błędem.
- R4.2 — czas: `datetime.now(UTC)`; do SQLite trafia ISO-8601 z offsetem. Naiwny `datetime` nie opuszcza funkcji.
- R4.3 — porównania i sortowanie czasów tylko na wartościach świadomych strefy. `datetime.utcnow()` jest błędem.

Nazewnictwo identyfikatorów i modułów opisuje osobny dokument: [../coding/naming.md](../coding/naming.md).

## 5. Logowanie strukturalne

```python
logger = logging.getLogger(__name__)
logger.info("event=application.save.start application_id=%s", application_id)
logger.error("event=render.fail error=%s", exc.code, exc_info=exc)
```

- R5.1 — komunikat ma postać `event=<kontekst>.<akcja>` plus pary `klucz=wartość`.
- R5.2 — wartości przekazywane argumentami (`%s`). Konkatenacja `+` i f-string w komunikacie logu są błędem.
- R5.3 — wyjątek zawsze przez `exc_info=`, żeby zachować stack trace.
- R5.4 — log nie zawiera danych osobowych (imię, kontakt, firma, okresy zatrudnienia), ścieżek `RESUAI_QUALIFICATION_HOME` / `RESUAI_PERSONAL_HOME` ani klucza API.

## 6. Konfiguracja przez zmienne środowiskowe

- R6.1 — lokalizacje danych pochodzą wyłącznie z dwóch zmiennych czytanych w jednej funkcji `core/db.py`:
  - `qualification_home()` z `RESUAI_QUALIFICATION_HOME` (domyślnie `~/.local/share/resuai/qualifications`) — `resuai.db`, `pdf/`,
  - `personal_home()` z `RESUAI_PERSONAL_HOME` (domyślnie `~/.local/share/resuai/personal`) — `personal.db`, `uploads/`.
- R6.2 — obie funkcje czytają `os.environ` w momencie wywołania, nie przy imporcie modułu. Odczyt na poziomie modułu jest błędem, bo test nie podmieni katalogu.
- R6.3 — w kodzie nie ma ścieżek względnych do repo, `os.getcwd()`, `Path(__file__).parent / "data"` ani nazwy katalogu domowego.
- R6.4 — stała w kodzie jest dozwolona tylko jako identyfikator techniczny, stały między uruchomieniami: nazwa tabeli, kod błędu, lista języków `pl|en`, nazwa pliku CSS, progi z `docs/system/mcp-contract.md`.
- R6.5 — `.gitignore` nie jest mechanizmem ochrony danych; kod nie może zakładać, że plik z danymi nie trafi do repo.
- R6.6 — w kontenerze zmienne wskazują punkty montowania (`/data`, `/personal`). Wartość domyślna nie może być ścieżką do obrazu ani do `/app`.

## 7. Audytowalność — `cv_events`

- R7.1 — każda zmiana aplikacji (`application_id`) dopisuje wiersz do `cv_events` w tej samej transakcji co zmiana.
- R7.2 — `cv_events` jest append-only: w kodzie nie ma `UPDATE cv_events` ani `DELETE FROM cv_events`. Poprawka to nowe zdarzenie.
- R7.3 — `type` pochodzi z zamkniętej listy stałych w jednym miejscu. Literał `type` rozsiany po modułach jest błędem.
- R7.4 — `body_json` trzyma identyfikatory i wskaźniki zmian, nie kopię danych osobowych.
- R7.5 — `cv_versions` nie jest nadpisywane: nowy render to `revision + 1` i nowy wiersz. `UPDATE cv_versions SET cv_draft_json` jest błędem.

## 8. Niezmienność obiektów

Modeli DTO nie ma i nie będzie: `dict` plus jawna walidacja w `core/validate.py` i `core/catalog.py` wystarcza. Biblioteka modeli nie jest zależnością projektu — dodanie jej wymaga decyzji w `.github/tasks/AGENT_MCP_REDESIGN.md`, nie wpisu w `requirements.txt`.

| Sytuacja | Wymaganie |
|---|---|
| `cv_versions.cv_draft_json` po zapisie | niezmienny; zmiana tylko nową rewizją |
| wejście funkcji `core/*` | brak mutacji w miejscu (`sort`, `pop`, dopisywanie do argumentu) |
| struktura wewnętrzna `core/*` | `dict` albo `dataclass`, bez modelu |
| kształt draftu MCP | `core/validate.py` |

- R8.1 — funkcja `core/*` nie modyfikuje przekazanego argumentu; zwraca nowy obiekt.
- R8.2 — `cv_draft_json` jest zapisywany raz i odczytywany bez modyfikacji; `load_application` po miesiącach zwraca dokładnie to, co poszło.

## 9. Antywzorce

| Antywzorzec | Zamiast tego |
|---|---|
| logika biznesowa w route Flask lub w narzędziu MCP | `core/*`; route i narzędzie tylko wołają |
| ogólny `except` bez `raise` | wyjątek domenowy z `code` (R3) |
| wyciek szczegółów infrastruktury do odpowiedzi (`sqlite3.OperationalError`, ścieżka pliku, stack trace) | `ResuaiError.code` w odpowiedzi, szczegóły w logu (R5.3, R3.2) |
| twarde kodowanie konfiguracji (ścieżka, port, katalog PDF) | `RESUAI_QUALIFICATION_HOME` / `RESUAI_PERSONAL_HOME` (R6) |
| SQL w `app.py` albo `mcp_server.py` | `core/db.py` |
| MCP sięgające po `personal.db` lub po pola z listy zakazanej | wyłącznie `connect_qualification` (R1.2, R1.6) |
| pomijanie nieznanego `qualification_id` w drafcie | odrzucenie całości (R2.2) |
| nadpisanie `cv_versions` nową treścią | nowa rewizja (R7.5) |
| ID nadane po stronie agenta | `core/ids.py:new_id()` (R4.1) |
| `print` w kodzie produkcyjnym | `logger` wg R5.1 |

## 10. Zakres dokumentu

Zakres: Flask, MCP po stdio, SQLite, Playwright, Docker. Frontend ma własne standardy: [../frontend/frontend-architecture.md](../frontend/frontend-architecture.md), [../frontend/frontend-style.md](../frontend/frontend-style.md), [../frontend/frontend-assets.md](../frontend/frontend-assets.md). Poza zakresem są architektura warstwowa z portami, kontener DI, migracje schematu, klienci HTTP i ORM — tych elementów w projekcie nie ma.
