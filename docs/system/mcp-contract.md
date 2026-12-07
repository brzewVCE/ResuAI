# Kontrakt MCP i HTTP

> **Dla kogo:** każdy, kto zmienia `mcp_server.py`, `app.py` albo payload narzędzi
> **Wersja:** 1.0

Ten dokument mówi, jakie narzędzia istnieją, jaki JSON wchodzi i wychodzi oraz jaki kształt ma błąd. Moduły i przepływ są w [architektura.md](architektura.md). Nazwy podlegają [../standards/coding/naming.md](../standards/coding/naming.md).

Transport MCP to stdio. W wersji dockerowej agent uruchamia `docker run -i --rm --network none -v resuai-qualifications:/data -e RESUAI_QUALIFICATION_HOME=/data -e RESUAI_HOST_PORT=57321 resuai python mcp_server.py` — szczegóły w [docker.md](docker.md), gotowy wpis w `.mcp.json`.

`tools/list` musi zwracać siedem narzędzi z tego dokumentu. Narzędzie, które istnieje w `tool_by_name_dict`, a nie ma dekoratora `@mcp_server.tool`, jest dla agenta nieistniejące — pilnuje tego `tests/test_mcp_tools.py`.

## Zasady ogólne

- Nazwy narzędzi: `czasownik_kontekst_wysoki` z taksonomii w `naming.md`. `load` czyta bazę, `find` może zwrócić pusto, `create` tworzy nowy rekord.
- JSON w `snake_case`, klucze po angielsku, wartości w języku treści.
- Identyfikatory to UUID v7 nadawane przez serwer. Agent nigdy nie wymyśla ID.
- Daty w ISO 8601 w UTC (`2025-03-14T09:12:00Z`). Data bez strefy jest błędem.
- Zakazane klucze w odpowiedziach: `data`, `result`, `item`, `value`, `info`, `payload`, `meta`.
- Kwoty i progi: jedna nazwa, jedna wartość, zdefiniowana raz w `core/validate.py`.

## Błąd narzędzia

Każde narzędzie zwraca `status: "ok"` albo `status: "error"`. Błąd nie rzuca wyjątku przez stdio — wraca jako dane, żeby agent mógł go naprawić.

```json
{
  "status": "error",
  "code": "invalid_payload",
  "message": "Brak wymaganego pola draftu albo zły typ.",
  "errors": "experience[0].company_name"
}
```

| Kod | Kiedy | `errors` |
|---|---|---|
| `invalid_payload` | brak wymaganego pola draftu albo zły typ | ścieżka pola |
| `invalid_language` | język spoza `pl` / `en` | wartość |
| `empty_experience` | brak ról albo rola bez punktów | pusta ścieżka |
| `limit_exceeded` | przekroczony próg z tabeli limitów | nazwa progu ze ścieżką |
| `regulated_title` | `title_presented` to tytuł zastrzeżony ustawowo | nazwa tytułu |
| `missing_translation` | CV w języku, w którym brakuje tłumaczenia pola z `personal.db` | lista ścieżek pól |
| `missing_guidelines` | tekst wytycznych jest pusty | `text` |
| `missing_qualification_note` | notatka kwalifikacyjna jest pusta | `note` |
| `missing_role_catalog` | katalog ról jest pusty — agent nie ma do czego dopisać punktów | `role` |
| `application_not_found` | brak aplikacji o tym ID | ID |
| `render_failed` | Playwright nie wygenerował PDF-a | komunikat |

`message` po polsku, jedno zdanie. `errors` to jeden string z listą, nie tablica obiektów.

## Limity

```text
max_role_count            = 6
max_bullet_per_role       = 6
min_bullet_per_role       = 2
max_project_count         = 3
max_skill_category_count  = 5
max_skill_per_category    = 12
```

Walidacja sprawdza limity przed scalaniem z `personal.db`, więc odrzucenie jest tanie. Jedna wartość progu obowiązuje w walidatorze i w wytycznych stylu — nie ma drugiej kopii.

## `load_qualification_note()`

Wejście: brak. Wyjście: `{"status":"ok","note":"..."}` — tekst z tabeli `qualification_note` w `resuai.db`, wpisywany w konsoli jako jedno pole.

To jedyne źródło treści CV: użytkownik pisze własnymi słowami, co robił, gdzie i z jakim efektem. Pusty tekst kończy się błędem `missing_qualification_note`. Agent nie dostaje imienia, kontaktu, edukacji, certyfikatów ani zdjęcia — te dokłada konsola przy kompozycji.

## `load_writing_guidelines(language)`

Wejście: `language` (`pl` | `en`). Wyjście: `{"status":"ok","language":"pl","guidelines":"...","guidelines_hash":"..."}` — tekst z tabeli `writing_guidelines` w `resuai.db`, wpisywany w konsoli jako jedno pole.

Jeden tekst dla obu języków: język CV wynika z draftu, nie z wytycznych. Pusty tekst kończy się błędem `missing_guidelines`; `guidelines_hash` trafia do `cv_versions` przy każdej rewizji, więc rekord wie, według jakich reguł powstał.

## `load_role_catalog()`

Wejście: brak. Wyjście: `{"status":"ok","role_list":[{"role_id","company_name","period_start","period_end","description_text"}]}`, najnowsza rola pierwsza.

Katalog ról to struktura doświadczenia użytkownika, wpisywana w konsoli. Agent dostaje firmy, okresy i opis roli — z opisu pisze punkty i tytuł prezentowany pod konkretną ofertę. Pusty katalog kończy się błędem `missing_role_catalog`: bez ról nie ma do czego dopisać treści.

## `create_application(cv_draft)`

```json
{
  "posting_url": "https://justjoin.it/offers/...",
  "language": "en",
  "posting_summary": "Backend do płatności: Python, Postgres, Kubernetes, 4 lata doświadczenia.",
  "experience": [
    {
      "role_id": "0193f2d1-...",
      "title_presented": "Senior Backend Engineer",
      "bullet_list": ["Cut deployment time from 45 to 6 minutes with a CI/CD pipeline", "Rewrote billing asynchronously, cutting response time from 900 to 180 ms"]
    }
  ],
  "skill_category_list": [{"category_name": "Backend", "skill_list": ["Python", "PostgreSQL"]}],
  "project_list": [{"title": "Billing system", "text": "Billing service handling 30 000 transactions a day.", "technologies": ["Python"]}]
}
```

Agent pisze treść w języku z `language`. `role_id` wskazuje wpis z `load_role_catalog()`: firma i okres pochodzą z katalogu użytkownika, nie z draftu, więc agent ich nie wymyśla ani nie gubi. Każda rola katalogu musi wystąpić dokładnie raz — brak wpisu to `invalid_payload` ze ścieżką `experience.role_id_list`, nieznany `role_id` to `invalid_payload` ze ścieżką `experience[i].role_id`. Kolejność narzuca serwer: sortowanie po `period_start` malejąco, po odczytaniu firmy i okresu z katalogu. Serwer zapisuje firmę i okres w draftcie, więc późniejsza zmiana katalogu nie przepisuje historii.

Walidator odrzuca całość, jeśli którykolwiek warunek z tabeli błędów zachodzi. Nie „naprawia” draftu.

Sukces:

```json
{
  "status": "ok",
  "application_id": "0193f2d0-...",
  "cv_version_id": "0193f2d1-...",
  "revision": 1,
  "preview_url": "http://127.0.0.1:57321/cv/0193f2d0-...?t=..."
}
```

**Bez `pdf_path`.** PDF powstaje z kompozycji, a kompozycja wymaga `personal.db`, którego proces MCP nie ma zamontowanego. Render robi konsola: `POST /api/pdf/{application_id}` zapisuje plik w `/data/pdf/` i dopiero wtedy `pdf_path` pojawia się w `find_application_list` i `load_application`.

## `create_cv_revision(application_id)`

Ponowny render istniejącej aplikacji po uzupełnieniu danych osobowych albo po poprawkach. Wejście: `application_id`. Wyjście: `application_id`, `cv_version_id`, `revision` o jeden wyższy, `preview_url`. Poprzednia rewizja zostaje nietknięta; PDF dla nowej rewizji robi konsola tym samym `POST /api/pdf/{application_id}`.

## `find_application_list()`

Wyjście: `{"status":"ok","application_list":[{ "application_id", "company_name", "title_presented", "saved_at", "language_code", "revision", "pdf_path", "posting_url" }]}`. Firma i tytuł pochodzą z draftu agenta, więc to narzędzie nie dotyka `personal.db`.

Firma i tytuł pochodzą z draftu agenta, więc lista nie wymaga `personal.db`.

## `load_application(application_id)`

Wyjście: `cv_draft` w kształcie wejścia `create_application`, `language_code`, `revision`, `guidelines_hash`, `pdf_path`. **Bez `merged_cv`** — kompozycja zawiera dane osobowe, więc powstaje wyłącznie w konsoli.

`guidelines_hash` mówi, według których reguł stylu powstała rewizja; po zmianie notatek w konsoli odróżnisz stare CV od nowych.

## HTTP konsoli

Nasłuch wyłącznie `127.0.0.1`, port hosta z `RESUAI_HOST_PORT` (domyślnie `57321`). Brak logowania; token w URL-u podglądu, generowany przy starcie procesu.

Konsola to SPA, więc backend dzieli się na dwie role: trasy SPA zwracają `index.html`, a `/api/*` zwraca JSON. Każda ścieżka spoza `/api/` i spoza plików statycznych jest trasą SPA.

| Metoda | Ścieżka | Znaczenie |
|---|---|---|
| GET | `/api/health` | liveness, zero I/O |
| GET | `/`, `/applications`, `/cv/{application_id}` | `index.html` SPA; trasy klienta |
| GET | `/api/cv-token` | token podglądu dla bieżącej sesji konsoli |
| GET | `/api/personal` | profil osobowy: imię, kontakt, edukacja, certyfikaty, ścieżka zdjęcia |
| POST | `/api/personal/save` | zapis danych osobowych, walidacja pól i par językowych |
| GET | `/api/role` | katalog ról: firma, okres, opis roli |
| POST | `/api/role/save` | zapis całego katalogu ról; puste pole → 400 |
| GET | `/api/note` | notatka kwalifikacyjna: tekst i znacznik zmiany |
| POST | `/api/note/save` | zapis notatki, pusty tekst → 400 |
| GET | `/api/guidelines` | tekst wytycznych stylu |
| POST | `/api/guidelines/save` | zapis wytycznych, pusty tekst → 400 |
| GET | `/api/cv/{application_id}?t=` | kompozycja dla dokumentu CV, wymaga tokenu |
| GET | `/api/cv-preview?t=` | kompozycja podglądu: profil osobowy i atrapa treści agenta |
| GET | `/api/application` | lista aplikacji z firmą i tytułem z draftu |
| GET | `/api/photo?t=` | zdjęcie profilowe, wymaga tokenu |
| POST | `/api/photo/upload` | zdjęcie profilowe, `png`/`jpg`/`webp` |
| POST | `/api/pdf/{application_id}` | render i pobranie PDF |
| POST | `/api/pdf-preview` | render i pobranie PDF z podglądu |

`/cv/{application_id}?t=` jest trasą SPA, nie renderem serwerowym: Playwright otwiera ją w kontenerze i drukuje PDF po znaczniku `data-cv-ready`. Szczegóły w [architektura.md](architektura.md).

SPA nie wymaga tokenu w adresie: bierze go z `?t=`, gdy link pochodzi od agenta, a gdy adres go nie ma — z `GET /api/cv-token`. Samo `/cv/{application_id}` w przeglądarce użytkownika pokazuje to samo CV.

`/cv/preview` to podgląd bez aplikacji: dane osobowe z `personal.db` plus lorem ipsum w polach, które pisze agent (`GET /api/cv-preview`, `POST /api/pdf-preview`). Powstaje z tego PDF `cv-preview.pdf` w wolumenie, ale żadna rewizja ani wiersz w `resuai.db` nie powstają — podgląd nie jest aplikacją.

Token podglądu jest jeden na instalację i leży w wolumenie kwalifikacji (`/data/preview_token`, prawa `0600`). Czytają go oba procesy: MCP wstawia go do `preview_url`, konsola sprawdza przy `GET /api/cv/...`. Dzięki temu agent dostaje działający adres, nie znając portu ani tokenu.

Błąd HTTP w kształcie RFC 7807, `Content-Type: application/problem+json`:

```json
{
  "type": "about:blank",
  "title": "Bad Request",
  "status": 400,
  "detail": "Validation Error",
  "errors": "contact_item_list: wymagany co najmniej jeden kontakt"
}
```

| Status | Kiedy | `errors` |
|---|---|---|
| 400 | zły kształt, brak wymaganego pola | komunikat domenowy |
| 404 | brak aplikacji albo zasobu | komunikat domenowy |
| 409 | konflikt, np. rewizja w toku | komunikat domenowy |
| 500 | nieoczekiwane | stałe zdanie `An unexpected server error has occurred` |

Tekst wyjątku zostaje w logu, nigdy w odpowiedzi. Kod HTTP wyłącznie w mapie typ wyjątku → status.

## Czego kontrakt nie robi

- Nie pobiera treści oferty. Agent ma przeglądarkę, dostajemy URL.
- Nie tłumaczy pól z `personal.db`. Brak tłumaczenia to błąd `missing_translation`.
- Nie zmienia tytułu oficjalnego ani kolejności ról.
- Nie usuwa aplikacji. Rekord jest niezmienny; korekta to nowa rewizja.
