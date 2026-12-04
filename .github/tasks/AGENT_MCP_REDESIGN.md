# ResuAI → narzędzie dla agenta (MCP)

Projekt przebudowy uzgodniony w rundzie grillowania. Zastępuje: bezpośrednie wywołania LLM z kluczem API, jeden płaski `resume_pl.json`, brak historii aplikacji.

## 1. Cel

Agent (Claude Code / Cursor / Vibe — cokolwiek, co mówi po MCP) generuje CV pod konkretną ofertę. ResuAI dostarcza dane, scala je z danymi osobowymi i renderuje PDF. Agent nie ma dostępu do danych osobowych, edukacji, certyfikatów, nazw firm ani okresów zatrudnienia. Każda aplikacja zostaje zapisana w formie niezmiennej, żeby po miesiącach odtworzyć, co poszło do danego pracodawcy.

## 2. Decyzje

| # | Decyzja | Uzasadnienie |
|---|---|---|
| A1 | ResuAI jest **serwerem MCP**. Myślenie robi agent. | Jedyny wariant, w którym granicę prywatności da się egzekwować kodem, a nie promptem. Usuwa `ai_handler.py`, `ai_config.json` i 4 endpointy `/generate_*`. |
| A2 | Dwa magazyny: `resuai.db` (kwalifikacje) i `personal.db` (człowiek). MCP **nigdy nie otwiera** `personal.db`. | Gwarancja strukturalna: nie istnieje kod, który mógłby te dane przeczytać. Redakcja pól w locie (jeden plik + filtr) zawodzi przy pierwszym nowym polu. |
| A3 | Dane prywatne poza repo, w dwóch wolumenach Dockera: `resuai-qualifications` (`resuai.db`, `pdf/`) i `resuai-personal` (`personal.db`, `uploads/`). Repo = kod + `fixtures/`. | `data/` + `.gitignore` pada przy `git add -f` i przy klonowaniu na drugą maszynę. |
| A4 | SQLite + tabela zdarzeń `cv_events` (append-only) obok zwykłych tabel. | Rebuild = przeliczenie projekcji, ~100 linii, jeden proces. Mikroserwisy przy jednym użytkowniku to 3× powierzchnia za zero korzyści. |
| A5 | Kwalifikacje to **atomy** z ID (`qualification_id`). Agent wybiera i przeformułowuje; walidator odrzuca nieznane ID. | Brak halucynacji jest sprawdzany, nie deklarowany. Bullet w CV wskazuje fakt — na rozmowę odpowiadasz „to q_042". |
| A6 | Jeden kanoniczny store po polsku; język CV to parametr generacji. Agent wykrywa język ogłoszenia. | Koniec ręcznej synchronizacji `resume_pl.json` / `resume_en.json`. |
| A7 | Dwa tytuły: `title_official` (niezmienny, z umowy) i `title_presented` (per aplikacja, proponuje agent). | Ryzyko prawne nie leży w drugim tytule, tylko w braku śladu pierwszego. |
| A8 | Serwer nadaje UUID-y, scala z danymi osobowymi, renderuje PDF. Agent dostaje `application_id` + URL podglądu. | Agent nie może rozjechać ID-ków ani zobaczyć PDF-a z danymi kontaktowymi. |
| A9 | Agent kontroluje: selekcję faktów, kolejność w roli, wybór i kolejność projektów, grupowanie umiejętności, tytuł prezentowany. **Nie** pisze akapitu podsumowania. | Kolejność bulletów to 80% wrażenia „pod tę ofertę" bez tworzenia nowej treści. Podsumowanie to największa powierzchnia halucynacji — v2. |
| A10 | Brak tłumaczeń pól ludzkich = twardy błąd z listą braków. Zero fallbacku na polski w CV angielskim. | Mixed-language CV wygląda jak błąd i takim jest. |
| A11 | Tłumaczenia atomów cache'owane per `(qualification_id, language_code)`. | Dwie aplikacje EN nie mogą mieć dwóch różnych wersji tego samego faktu. |
| A12 | Wycinamy plumbing AI, **zostawiamy treść promptów** jako `load_writing_guidelines`. | Reguły stylu bulletów to jedyna wartościowa część starego AI-layeru. |
| A13 | Rekord aplikacji: URL oferty + `saved_at` + język + `posting_summary` (2–4 zdania od agenta). | Oferty nie wygasają, ale bywają edytowane. Streszczenie ratuje odtwarzalność bez kopiowania treści. |
| A14 | Jeden profil. Agent sam wybiera adekwatne fakty. `profile_id` w kluczach od początku, nieużywane. | Wiele profili = podwajanie pracy przy utrzymaniu; tagi robią selekcję. |
| A15 | Transport: MCP po **stdio**. HTTP tylko dla człowieka na `127.0.0.1`, losowy port + token w URL. | Jednoosobowe narzędzie lokalne; brak logowania jest tu zaletą. |
| A16 | Całość w Dockerze: jeden obraz, dwa wejścia (`app.py`, `mcp_server.py`), wolumeny zamiast katalogów na hoście. | Granicę prywatności trzyma brak wolumenu `resuai-personal` w kontenerze MCP — to warstwa silniejsza niż deny-reguła w agencie. |
| A17 | Konsola to **SPA w SolidJS + TypeScript** (Vite, Tailwind, vanilla-extract), budowana w etapie `node` obrazu i serwowana przez `app.py` po JSON API. Podgląd CV i PDF mają jedno źródło: Playwright drukuje trasę SPA `/cv/{id}` po znaczniku `data-cv-ready`. | Zmiana decyzji z tej rundy, która zakładała waniliowy HTML + JS. Framework daje typy na granicy z JSON API i jeden system tokenów wspólny dla konsoli i dokumentu CV. Bez wspólnych tokenów podgląd i PDF rozjeżdżają się przy pierwszej zmianie stylu. Standardy: `docs/standards/frontend/`. |

## 3. Granica prywatności

Agent **widzi**: fakty doświadczenia (`q_id`, treść), tytuł oficjalny (read-only), umiejętności, projekty, tagi, wytyczne stylu, URL i język oferty.

Agent **nie widzi nigdy**: imienia i nazwiska, kontaktu, zdjęcia, edukacji, certyfikatów, nazw firm, okresów zatrudnienia, lokalizacji, `personal.db`.

Egzekwowanie w trzech warstwach:

1. **Brak kodu** — `mcp_server.py` nie importuje niczego z warstwy personalnej; `personal.db` nie jest w tym samym module co narzędzia MCP.
2. **Brak wolumenu** — dane osobowe leżą w wolumenie `resuai-personal`, którego kontener MCP nie ma zamontowanego; repo i host nie zawierają `personal.db`.
3. **Test kontraktu** — test asertujący, że żadne narzędzie MCP nie zwraca kluczy z listy zakazanej i że połączenie z `personal.db` nie jest otwierane w procesie MCP.

## 4. Model danych

`/data/resuai.db` (wolumen `resuai-qualifications`) — czytane przez MCP:

```sql
roles          (role_id PK, title_official, seniority_hint, sort_order, created_at)
qualifications (qualification_id PK, role_id FK, text_pl, tags, level, created_at)
q_translations (qualification_id, language_code, text, PRIMARY KEY(qualification_id, language_code))
skills         (skill_id PK, name, category_default, tags)
projects       (project_id PK, title, text_pl, technologies, tags)
p_translations (project_id, language_code, text, PRIMARY KEY(project_id, language_code))
postings       (posting_id PK, url, saved_at, language_code, posting_summary)
applications   (application_id PK, posting_id FK, language_code, created_at, current_version_id FK)
cv_versions    (cv_version_id PK, application_id FK, revision, cv_draft_json, merged_cv_json, pdf_path, created_at)
cv_events      (event_id PK, aggregate_id, type, body_json, created_at)
```

`/personal/personal.db` (wolumen `resuai-personal`) — nigdy nie czytane przez MCP:

```sql
profile         (name, profile_picture_path)
contact_items   (id, type, label, value, link)
education       (id, university, degree, location, date, description_pl, description_en)
certifications  (id, name_pl, name_en, issuer, cert_id, date)
role_private    (role_id PK, company, period_start, period_end, location)
```

`role_id` jest jedynym kluczem łączącym obie bazy. To jest cały interfejs między światem agenta i światem człowieka.

## 5. Kontrakt MCP

Sześć narzędzi. Nic więcej.

### `get_qualifications()`

```json
{
  "roles": [{"role_id":"r_01","title_official":"Backend Developer","facts":[{"q_id":"q_042","text":"Wdrożył CI/CD skracając deploy z 5 do 30 minut","tags":["devops","ci"],"level":3}]}],
  "skills": [{"s_id":"s_003","name":"Python","tags":["backend"]}],
  "projects": [{"p_id":"p_002","title":"System rozliczeń","text":"...","technologies":["Python","Postgres"],"tags":["backend"]}]
}
```

Bez firmy, bez dat, bez edukacji, bez certyfikatów.

### `get_writing_guidelines(language)`

Treść przeniesiona z `static/prompts/*_{pl,en}.txt` do `core/writing_guidelines/{pl,en}.md`. Reguły stylu: czasy, długość bulletu, zakaz liczb bez pokrycia w faktach.

### `save_application(payload)`

```json
{
  "posting_url": "https://justjoin.it/...",
  "language": "en",
  "job_summary": "Szukają backendowca do płatności; Python, Postgres, Kubernetes, wymagane 4 lata.",
  "experience": [{"role_id":"r_01","title_presented":"Senior Backend Engineer","q_ids":["q_042","q_017"]}],
  "skills": [{"category":"Backend","s_ids":["s_003","s_011"]}],
  "projects": ["p_002","p_007"]
}
```

Walidator odrzuca całość, jeśli:

- `q_ids` / `s_ids` / `p_ids` / `role_id` zawierają nieznane ID,
- `title_presented` jest tytułem regulowanym (doradca podatkowy, adwokat, radca prawny, biegły rewident, architekt, lekarz, pielęgniarka, farmaceuta — lista w `core/validate.py`),
- `title_presented` deklaruje szczebel wyższy niż maksymalny `level` użytych faktów (Kierownik przy samych faktach wykonawczych = odrzucone),
- `language` spoza `pl|en`,
- puste `experience`, lub rola bez faktów.

Sukces:

```json
{
  "application_id": "0193f2c1-...",
  "cv_version_id": "0193f2c2-...",
  "preview_url": "http://127.0.0.1:57321/cv/0193f2c1-...?t=...",
  "pdf_path": "/home/user/.local/share/resuai/pdf/2025-03-14-acme.pdf",
  "warnings": ["title_presented różni się od title_official"]
}
```

Brak tłumaczeń pól ludzkich → błąd, nie warning:

```json
{"status":"error","code":"missing_translation",
 "missing":["education[0].description_en","certifications[1].name_en"]}
```

### `list_applications(company?)`

`[{application_id, company, title_presented, saved_at, language, pdf_path, posting_url}]`. Filtrowanie po firmie robi serwer — agent nazwy firmy nie zna, ale ty tak.

### `get_application(application_id)`

Snapshot `cv.json` + `resolved_json` + link do PDF + `diff` względem obecnego store'u: `{"removed_facts":[...], "changed_facts":[{"q_id":"q_017","then":"...","now":"..."}]}`. Diff odpowiada na „co ja im właściwie powiedziałem".

### `render_application(application_id)`

Ponowny render po uzupełnieniu danych osobowych lub po nowej rewizji. Tworzy `cv_versions.revision + 1`; stara wersja zostaje.

## 6. Przepływ

```
1. Agent dostaje od ciebie URL oferty (sam ją otwiera przeglądarką — ResuAI nie pobiera)
2. get_writing_guidelines(lang) + get_qualifications()
3. Agent wybiera fakty, układa kolejność, proponuje title_presented
4. save_application(...)  → serwer waliduje
5. Serwer: joins role_id z personal.db, dokleja firmę/daty/edukację/certyfikaty/kontakt
6. Serwer: renderuje HTML (document.css) → PDF (Playwright) → zapisuje cv_versions + cv_events
7. Zwraca application_id + preview_url + ścieżkę PDF
8. Ty: 127.0.0.1/applications → lista, podgląd, diff, PDF
```

Kolejność doświadczeń w CV narzuca serwer (sortowanie po dacie z `role_private`), nie agent — agent nie widzi dat.

## 7. Co umiera

Usunąć: `static/python/ai_handler.py`, `static/scripts/ai_config.json.example`, endpointy `/generate_title`, `/generate_bullets`, `/generate_skills`, `/generate_project_description`, `/save_cover_letter`, `/load_cover_letter`, `static/scripts/cover_letter_*.json`, `templates/api_guide_*.html`, `static/docs/API_KEY_INSTRUCTIONS.md`, `static/scripts/resume_pl.json`, `resume_en.json`, `resume.json`, `resume.md`.

Przenieść, nie usunąć: `static/prompts/bullet_points_{pl,en}.txt`, `skills_{pl,en}.txt`, `job_title_{pl,en}.txt` → `core/writing_guidelines/{pl,en}.md`.

Zostaje: `app.py` (JSON API konsoli, serwowanie builda SPA, `/export_pdf`), Playwright (już tylko do PDF, nie do pobierania ofert). `templates/index.html` i `static/script*/` znikają wraz z przejściem na SPA (A17); `static/style/document.css` jest źródłem wyglądu dokumentu CV do czasu przeniesienia tokenów do `frontend/src/styles/`.

## 8. Struktura docelowa

```
app.py                 # HTTP: personal editor, preview, applications
mcp_server.py          # stdio MCP, 6 narzędzi
core/db.py             # połączenia: resuai.db vs personal.db (rozdzielone moduły)
core/merge.py          # role_id join → resolved CV
core/render.py         # HTML → PDF
core/validate.py       # walidator payloadu + lista tytułów regulowanych
core/guidelines.py     # get_writing_guidelines
core/ids.py            # UUIDv7
fixtures/bruce_wayne/  # dane demo, nie produkcyjne
tests/test_privacy.py  # zakazane klucze, brak połączenia z personal.db w MCP
tests/test_validate.py # odrzucenia, golden path save_application
```

## 9. Migracja i fixtures

Profil startuje pusty. Bruce Wayne → `fixtures/bruce_wayne/{resuai,personal}.json` + `seed.py`. Twoje prawdziwe dane uzupełniasz sam w UI — brak skryptu migracyjnego.

## 10. Kolejność implementacji

| Etap | Zakres | Czas |
|---|---|---|
| 1 | `$RESUAI_HOME`, dwie bazy, schemat, `core/ids.py`, fixtures + seed | 3–4 h |
| 2 | `mcp_server.py` + walidator + `get_writing_guidelines` | 1 dzień |
| 3 | `core/merge.py` + `core/render.py`, PDF przez Playwright na istniejącym CSS | 1 dzień |
| 4 | Redukcja `app.py`: edytor personal, lista aplikacji, diff, usunięcie AI-layeru | 1 dzień |
| 5 | Testy: golden path (oferta → save → odczyt → render rewizji) + test prywatności | 2–3 h |

Razem ~3 dni. Uzupełnienie własnych faktów: 1–2 h po stronie użytkownika.

## 11. Kryteria akceptacji

1. Agent z zewnątrz (bez klucza API w repo) generuje kompletne CV dla wklejonego URL-a.
2. Odpowiedź każdego narzędzia MCP nie zawiera pól z listy zakazanej (test).
3. `personal.db` nie jest otwierane w procesie MCP (test).
4. `get_application(uuid)` po miesiącu zwraca dokładnie to CV, które poszło, plus PDF.
5. Payload z wymyślonym `q_id` jest odrzucany, nie „naprawiany".
6. CV angielskie bez angielskiej edukacji kończy się błędem z listą braków.

## 12. Świadomie odrzucone

- Mikroserwisy i ortodoksyjny event sourcing — nadmiar dla jednego użytkownika.
- Akapit podsumowania pisany przez agenta — v2, wymaga łańcucha `q_id` dla nowej treści.
- Pobieranie oferty przez serwer — agent ma przeglądarkę.
- Wiele profili / tożsamości — tagi wystarczają.
- Szyfrowanie bazy hasłem — plik lokalny, brak zagrożenia, o które warto walczyć.
- Fallback językowy w CV — lepiej głośny błąd niż ciche mieszane CV.
