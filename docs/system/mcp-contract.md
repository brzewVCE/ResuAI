# Kontrakt MCP i HTTP

> **Dla kogo:** każdy, kto zmienia `mcp_server.py`, `app.py` albo payload narzędzi
> **Wersja:** 1.0

Ten dokument mówi, jakie narzędzia istnieją, jaki JSON wchodzi i wychodzi oraz jaki kształt ma błąd. Moduły i przepływ są w [architektura.md](architektura.md). Nazwy podlegają [../standards/coding/naming.md](../standards/coding/naming.md).

Transport MCP to stdio. W wersji dockerowej agent uruchamia `docker run -i --rm -v resuai-qualifications:/data resuai mcp` — szczegóły w [docker.md](docker.md).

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
  "code": "unknown_qualification_id",
  "message": "Draft odwołuje się do faktów, których nie ma w bazie.",
  "errors": "q_999, q_1001",
  "field_list": ["experience[0].qualification_id_list"]
}
```

| Kod | Kiedy | `errors` |
|---|---|---|
| `unknown_qualification_id` | draft zawiera `q_id` / `s_id` / `p_id` / `role_id` spoza bazy | lista ID |
| `regulated_title` | `title_presented` to tytuł zastrzeżony ustawowo | nazwa tytułu |
| `seniority_mismatch` | tytuł deklaruje szczebel wyższy niż maksymalny `level` użytych faktów | wymagany i użyty poziom |
| `missing_translation` | CV w języku, w którym brakuje tłumaczenia pokazanego faktu, projektu albo pola z `personal.db` | lista ścieżek pól |
| `missing_guidelines` | styl wytycznych jest pusty, więc agent pisałby bez reguł | `style` |
| `invalid_payload` | brak wymaganego pola draftu albo zły typ | ścieżka pola |
| `role_in_use` | usunięcie roli wskazanej przez zapisaną aplikację | `role_id` + ID aplikacji |
| `qualification_in_use` | usunięcie faktu, umiejętności lub projektu wskazanego przez zapisaną aplikację | brakujące ID + ID aplikacji |
| `invalid_language` | język spoza `pl` / `en` | wartość |
| `empty_experience` | brak ról albo rola bez faktów | pusta ścieżka |
| `limit_exceeded` | przekroczony próg z tabeli limitów | nazwa progu |
| `application_not_found` | brak aplikacji o tym ID | ID |
| `missing_role_private` | rola jest w bazie kwalifikacji, ale nie ma wiersza w `personal.db` | `role_id` |
| `render_failed` | Playwright nie wygenerował PDF-a | komunikat |

`message` po polsku, jedno zdanie. `errors` to jeden string z listą, nie tablica obiektów.

## Limity

```text
max_role_count            = 6
max_bullet_per_role       = 6
min_bullet_per_role       = 2
max_project_count         = 3
max_skill_category_count  = 5
```

Walidacja sprawdza limity przed scalaniem z `personal.db`, więc odrzucenie jest tanie. Jedna wartość progu obowiązuje w walidatorze i w wytycznych stylu — nie ma drugiej kopii.

Szczebel deklarowany w `title_presented` czytamy ze słów kluczowych (`junior`, `senior`, `lead`, `kierownik`, `dyrektor` i pokrewne) — mapa `LEVEL_BY_TITLE_KEYWORD` w `core/validate.py`. Tytuł bez słowa szczebla nie deklaruje niczego i nie jest sprawdzany.

## `load_qualification_catalog()`

Wejście: brak. Wyjście: wszystko, co agent widzi.

```json
{
  "status": "ok",
  "role_list": [
    {
      "role_id": "0193f2c1-...",
      "title_official": "Backend Developer",
      "seniority_level": 2,
      "qualification_list": [
        {
          "qualification_id": "q_042",
          "text": "Wdrożył CI/CD skracając czas deployu z 5 do 30 minut",
          "tag_list": ["devops", "ci"],
          "level": 3
        }
      ]
    }
  ],
  "skill_list": [{"skill_id": "s_003", "name": "Python", "tag_list": ["backend"]}],
  "project_list": [{"project_id": "p_002", "title": "System rozliczeń", "text": "...", "technologies": ["Python", "Postgres"], "tag_list": ["backend"]}]
}
```

Nie ma: firmy, okresu, lokalizacji, edukacji, certyfikatów, kontaktu, zdjęcia, imienia.

## `load_writing_guidelines(language)`

Wejście: `language` (`pl` | `en`). Wyjście: `{"status":"ok","language":"pl","guidelines":"...","context":"...","guidelines_hash":"..."}` — teksty z tabeli `writing_guidelines` w `resuai.db`, wpisywane w konsoli.

Jeden tekst stylu dla obu języków: język CV wynika z draftu, nie z wytycznych. `context` to opcjonalne notatki użytkownika — kontekst doboru faktów, nie źródło treści. Pusty styl kończy się błędem `missing_guidelines`; `guidelines_hash` jest zapisywany przy każdej rewizji CV, więc rekord wie, według jakich reguł powstał.

## `create_application(cv_draft)`

```json
{
  "posting_url": "https://justjoin.it/offers/...",
  "language": "en",
  "posting_summary": "Backend do płatności: Python, Postgres, Kubernetes, 4 lata doświadczenia.",
  "experience": [
    {"role_id": "0193f2c1-...", "title_presented": "Senior Backend Engineer", "qualification_id_list": ["q_042", "q_017"]}
  ],
  "skill_category_list": [
    {"category_name": "Backend", "skill_id_list": ["s_003", "s_011"]}
  ],
  "project_id_list": ["p_002", "p_007"]
}
```

Walidator odrzuca całość, jeśli którykolwiek warunek z tabeli błędów zachodzi. Nie „naprawia" draftu.

Sukces:

```json
{
  "status": "ok",
  "application_id": "0193f2d0-...",
  "cv_version_id": "0193f2d1-...",
  "revision": 1,
  "preview_url": "http://127.0.0.1:57321/cv/0193f2d0-...?t=...",
  "warning_list": ["title_presented różni się od title_official"]
}
```

Ostrzeżenie nie blokuje zapisu i nie zmienia statusu na `error`.

**Bez `pdf_path`.** PDF powstaje z kompozycji, a kompozycja wymaga `personal.db`, którego proces MCP nie ma zamontowanego. Render robi konsola: `POST /api/pdf/{application_id}` zapisuje plik w `/data/pdf/` i dopiero wtedy `pdf_path` pojawia się w `find_application_list` i `load_application`.

## `create_cv_revision(application_id)`

Ponowny render istniejącej aplikacji po uzupełnieniu danych osobowych albo po poprawkach. Wejście: `application_id`. Wyjście: `application_id`, `cv_version_id`, `revision` o jeden wyższy, `preview_url`. Poprzednia rewizja zostaje nietknięta; PDF dla nowej rewizji robi konsola tym samym `POST /api/pdf/{application_id}`.

## `find_application_list()`

Wyjście: `{"status":"ok","application_list":[{ "application_id", "title_presented", "saved_at", "language_code", "revision", "pdf_path", "posting_url" }]}`.

**Bez nazwy firmy i bez filtrowania po firmie.** Firma leży w `personal.db`, którego proces MCP nie ma zamontowanego, więc nie może jej ani zwrócić, ani po niej filtrować. Lista z firmą i wyszukiwaniem jest w konsoli: `GET /api/application`.

## `load_application(application_id)`

Wyjście: `cv_draft` w kształcie wejścia `create_application`, `language_code`, `revision`, `pdf_path` oraz `diff` względem obecnego stanu bazy. **Bez `merged_cv`** — kompozycja zawiera dane osobowe, więc powstaje wyłącznie w konsoli. `diff`:

```json
{
  "status": "ok",
  "application_id": "0193f2d0-...",
  "removed_fact_list": [{"qualification_id": "q_017", "text": "..."}],
  "changed_fact_list": [{"qualification_id": "q_042", "text_then": "...", "text_now": "..."}]
}
```

`diff` odpowiada na pytanie „co ja im właściwie powiedziałem".

## HTTP konsoli

Nasłuch wyłącznie `127.0.0.1`, port hosta z `RESUAI_HOST_PORT` (domyślnie `57321`). Brak logowania; token w URL-u podglądu, generowany przy starcie procesu.

Konsola to SPA, więc backend dzieli się na dwie role: trasy SPA zwracają `index.html`, a `/api/*` zwraca JSON. Każda ścieżka spoza `/api/` i spoza plików statycznych jest trasą SPA.

| Metoda | Ścieżka | Znaczenie |
|---|---|---|
| GET | `/api/health` | liveness, zero I/O |
| GET | `/`, `/applications`, `/cv/{application_id}` | `index.html` SPA; trasy klienta |
| GET | `/api/cv-token` | token podglądu dla bieżącej sesji konsoli |
| GET | `/api/personal` | profil osobowy: kontakt, edukacja, certyfikaty, firmy, ścieżka zdjęcia |
| POST | `/api/personal/save` | zapis danych osobowych, walidacja pól |
| GET | `/api/qualification` | role, fakty, umiejętności, projekty, tłumaczenia |
| POST | `/api/qualification/save` | zapis kwalifikacji z konsoli |
| GET | `/api/cv/{application_id}?t=` | kompozycja dla dokumentu CV, wymaga tokenu |
| GET | `/api/application` | lista aplikacji dla konsoli |
| GET | `/api/application/{application_id}` | kompozycja, draft, rewizja, diff |
| GET | `/api/photo/{profile_picture_id}?t=` | zdjęcie profilowe, wymaga tokenu |
| POST | `/api/photo/upload` | zdjęcie profilowe, `png`/`jpg`/`webp` |
| POST | `/api/pdf/{application_id}` | ponowny render i pobranie PDF |

`/cv/{application_id}?t=` jest trasą SPA, nie renderem serwerowym: Playwright otwiera ją w kontenerze i drukuje PDF po znaczniku `data-cv-ready`. Szczegóły w [architektura.md](architektura.md).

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
