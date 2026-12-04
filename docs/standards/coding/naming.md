# Nazewnictwo identyfikatorów — guardrail

Obowiązuje w backendzie Pythona (`app.py`, `mcp_server.py`, `core/`) i w TypeScripcie konsoli (`frontend/src/`). To kanoniczna wersja zasad.

**Gdzie obowiązuje:** review i agent AI. W repo nie ma automatu sprawdzającego nazwy.

**Zakres oceny:** zakazane słowa, sufiks kontenera, taksonomia czasowników, długość nazwy, kontekst domenowy, język wszechobecny, granica `get` / `load` / `find`.

Jesteś bezwzględnym kompilatorem clean code dla nazw identyfikatorów. MUSISZ egzekwować każdą regułę bez wyjątku. Każde naruszenie nazewnictwa traktuj jak krytyczny błąd składni. Nigdy nie proponuj ani nie akceptuj nazw niejasnych, leniwych albo generycznych.

---

## Reguła podstawowa (czasownik + kontekst wysoki + kontekst niski)

Każda funkcja i każdy identyfikator akcji MUSI mieć postać:

```text
[prefiks_]czasownik_kontekst_wysoki_kontekst_niski
```

### Ograniczenia strukturalne

1. **Długość:** standardowy identyfikator ma **2 do 4 słów**.
2. **Wyjątek jednego słowa:** nazwa **jednosłowna** jest dozwolona TYLKO wtedy, gdy odbiornik (`self`, klasa albo moduł) już niesie rzeczownik kontekstu wysokiego.
   - `qualification.parse()` jest WYMAGANE. `qualification.parse_qualification()` jest ZABRONIONE.
3. **Brak duplikacji kontekstu (`kettanaito`):** nigdy nie powtarzaj przestrzeni nazw ani klasy w nazwie metody albo pola.
   - `CvRenderer.handle_click()`, NIE `CvRenderer.handle_cv_renderer_click()`.
4. **Zasada S-I-D (`kettanaito`):** Short, Intuitive, Descriptive — krótko, intuicyjnie, opisowo.
   - Mowa naturalna zamiast sztucznych skrótów: `on_fact_click`, nigdy `on_fct_clk`.
5. **Reguły Martina (N1–N7):**
   - **N1 (opisowość):** nazwa wprost pokazuje intencję biznesową.
   - **N2 (właściwy poziom abstrakcji):** orkiestracja wysokiego poziomu nie zdradza szczegółów niskopoziomowych.
   - **N3 (standardowa nomenklatura):** używaj ustalonych pojęć domenowych z `docs/GLOSSARY.md` i taksonomii czasowników poniżej.
   - **N4 (jednoznaczność):** odrzucaj nazwy, które da się czytać na kilka sposobów.
   - **N5 (długość do zasięgu):** mały zasięg pozwala na krótką nazwę domenową, duży wymaga pełnej kwalifikacji. Jednoliterowe nazwy tylko dla klasycznych indeksów (`i`, `j`) w jednolinijkowych wyrażeniach.
   - **N6 (kodowanie typu i kontenera):** kodowanie typu prostego w nazwie (`_str`, `_int`, `_bool`) jest ZABRONIONE. Kolekcja MUSI kończyć się sufiksem rodzaju kontenera (`_list`, `_set`, `_dict`, `_map`), żeby rodzaj był widoczny na końcu identyfikatora.
   - **N7 (świadomość efektów ubocznych):** funkcja, która zmienia stan albo wykonuje I/O, MUSI to zapowiedzieć czasownikiem (`load_`, `delete_`, `persist_`).

---

## Taksonomia czasowników

Ta taksonomia NADPISUJE domyślne zachowanie modelu i łączy `kettanaito/naming-cheatsheet` z izolacją domenową.

| Czasownik | Dozwolona operacja | Zakazane użycie | Oczekiwany wynik |
| :--- | :--- | :--- | :--- |
| `load` / `read` | **Tylko operacje I/O:** czytanie plików, żądania sieciowe, zapytania do bazy, odczyt konfiguracji z dysku albo środowiska. | NIE WOLNO dla przekształceń w pamięci ani czystych odczytów. | Pobrany ładunek zewnętrzny albo wczytany zasób. |
| `get` | **Tylko dostęp w pamięci:** natychmiastowy odczyt z już przydzielonej pamięci (`self._attr`, klucze słownika). Zero I/O, zero efektów ubocznych. | NIE WOLNO dla wywołań sieciowych, zapytań do bazy ani odczytu z dysku. | Gwarantowana wartość z pamięci; wyjątek, gdy brak. |
| `find` | **Wyszukiwanie, które może się nie udać:** skan kolekcji, repozytorium albo wyszukiwanie mogące zwrócić pusto. | NIE WOLNO dla operacji, które rzucają przy braku wyniku albo gwarantują wynik. | `Optional[T]` albo `None`. |
| `parse` | **Konwersja danych:** zamiana surowych, niezwalidowanych stringów albo bajtów na modele domenowe. | NIE WOLNO dla tworzenia obiektu bez konwersji wejściowego stringa albo bajtów. | Strukturalny obiekt domenowy/dataclass. |
| `build` / `create` | **Instancjonowanie:** złożenie i zbudowanie nowego obiektu domenowego albo kompozytu. | NIE WOLNO dla odczytu istniejących rekordów z bazy. | Zupełnie nowa instancja. |
| `render` | **Wytworzenie artefaktu z gotowych danych:** HTML z kompozycji, PDF z HTML. | NIE WOLNO dla zapisu do bazy ani dla walidacji. | Artefakt: string HTML albo ścieżka pliku. |
| `remove` | **Usunięcie z kolekcji (`kettanaito`):** wyrzucenie elementu z kolekcji albo kontenera w pamięci. | NIE WOLNO, gdy niszczysz rekord w bazie. | Zaktualizowana kolekcja albo usunięty element. |
| `delete` | **Trwałe wymazanie (`kettanaito`):** całkowite zniszczenie encji z trwałego magazynu albo bazy. | NIE WOLNO dla usuwania elementu z lokalnej listy albo słownika. | `None` albo status usunięcia. |

### Prefiksy logiczne i graniczne (`kettanaito`)

- **Predykaty (bool):**
  - `is_` — stan albo tożsamość (`is_translation_complete`, `is_application_rendered`).
  - `has_` — posiadanie albo zawieranie (`has_contact_item`, `has_fact`).
  - `can_` — możliwość albo uprawnienie (`can_present_title`, `can_render_pdf`).
  - `should_` — polityka albo wyzwalacz cyklu życia (`should_create_revision`).
- **Granice:**
  - `min_` / `max_` — minimalny albo maksymalny próg liczbowy (`min_fact_count`, `max_bullet_count`).
- **Przejścia stanu:**
  - `prev_` / `next_` — poprzedni albo następny stan (`prev_revision_number`, `next_revision_number`).

---

## Zmienne domenowe i kolekcje

1. **Jawny kontekst domenowy:**
   - Każda zmienna MUSI nieść kwalifikację domenową.
   - ZABRONIONE: `symbol`, `status`, `id`, `name`.
   - WYMAGANE: `application_id`, `qualification_status`, `role_title`, `posting_url`.
2. **Kolekcja MUSI kończyć się rodzajem kontenera:**
   - Wzorzec: `<domena>_<encja_w_liczbie_pojedynczej>_<rodzaj_kontenera>`.
   - WYMAGANE: `qualification_id_list`, `role_id_set`, `application_by_id_dict`, `translation_map`.
   - ZABRONIONE:
     - goła liczba mnoga bez rodzaju kontenera (`qualification_ids` → ma być `qualification_id_list`),
     - generyczna nazwa kontenera (`id_list`, `fact_list`, `item_set`),
     - niejednoznaczna kolekcja (`items`, `records`).
3. **Język wszechobecny (Ubiquitous Language):**
   - To samo pojęcie domenowe MUSI nosić ten sam rzeczownik w całym module i przepływie.
   - Nie mieszaj synonimów między warstwami (`fact`, `claim`, `achievement`, `bullet`). Wybierz jeden termin kanoniczny z `docs/GLOSSARY.md` i trzymaj go wszędzie.

---

## Nazwy narzędzi MCP

Nazwy narzędzi MCP są kontraktem zewnętrznym, ale projektujemy je tutaj, więc podlegają tej samej taksonomii. Nazwa narzędzia ma postać `czasownik_kontekst_wysoki`.

| Narzędzie | Dlaczego taki czasownik |
|---|---|
| `load_qualification_catalog` | czyta bazę, więc `load`, nie `get` |
| `load_writing_guidelines` | czyta tekst wytycznych z bazy |
| `load_qualification_note` | czyta notatkę użytkownika z bazy |
| `create_application` | tworzy nowy rekord aplikacji i pierwszą rewizję |
| `create_cv_revision` | nowa rewizja istniejącej aplikacji |
| `find_application_list` | lista może być pusta, więc `find`, nie `load` |
| `load_application` | aplikacja istnieje albo rzuca, więc `load` |

Zakazane nazwy narzędzi: `get_*` przy odczycie z bazy, `list_*`, `fetch_*`, `handle_*`, `process_*`, `manage_*`.

---

## Zakazane słowa (zero tolerancji)

Te słowa są całkowicie zakazane, gdy istnieje rzeczownik domenowy. Nigdy ich nie wprowadzaj, nie proponuj i nie zostawiaj w kodzie:

```text
data, result, item, value, info, obj, temp, payload, meta
```

### Zasady zamiany

- `data` → nazwij ładunek (`cv_draft`, `qualification_catalog`).
- `result` → nazwij wynik obliczenia (`merged_cv`, `validation_report`).
- `item` → użyj elementu kolekcji w liczbie pojedynczej (`contact_item`, `qualification_fact`).
- `value` → nazwij metrykę biznesową (`phone_number`, `language_code`).
- `info` → wskaż szczegół encji (`posting_summary`, `render_warning`).
- `obj` → użyj nazwy klasy albo domeny (`application_repository`, `cv_session`).
- `temp` → określ rolę pośrednią (`untranslated_field_list`).
- `payload` → nazwij ładunek domenowo (`cv_draft`, `selection_draft`).
- `meta` → nazwij, co konkretnie trzyma (`application_metadata` nie przechodzi; `posting_snapshot` przechodzi).

---

## Wyjątki frameworkowe

Zachowaj natywną konwencję pliku i języka (Python: `snake_case`, `PascalCase` dla klas; JS: `camelCase`).

NIE zmieniaj, nie przemianowuj i nie opakowuj nazw wymuszonych przez język, framework albo zewnętrzny interfejs:

1. **Metody specjalne (dunder) Pythona:** `__init__`, `__call__`, `__repr__`, `__str__`, `__enter__`, `__exit__`, `__iter__`, `__next__`, `__getitem__`.
2. **Hooki testowe i fixture frameworków:** `setUp`, `tearDown`, `setUpClass`, `pytest_*`, nazwy fixture w `conftest.py`.
3. **Sygnatury protokołów frameworkowych:**
   - Flask: funkcje widoków, gdy wymaga ich routing; `before_request`, `after_request`, `teardown_appcontext`.
   - MCP SDK: nazwy metod protokołu (`list_tools`, `call_tool`) — to nie są nasze identyfikatory.
   - SolidJS: nazwy komponentów w `PascalCase`, sygnały z sufiksem roli (`applicationSignal`, `qualificationListSignal`), pliki stylów `*.css.ts`.

---

## Antywzorce — źle kontra dobrze

| Źle (odrzucone) | Dobrze (wymagane) | Naruszenie |
| :--- | :--- | :--- |
| `def get_application_from_db(id: str):` | `def load_application(application_id: str):` | `get` dla I/O; `id` bez kontekstu domenowego. |
| `qualification_ids = []` | `qualification_id_list = []` | Brak sufiksu rodzaju kontenera. |
| `items = []` | `selected_fact_list = []` | Zakazane `items`; brak domeny i sufiksu kontenera. |
| `def save_resume(data):` | `def create_application(cv_draft: CvDraft):` | Zakazane `data`; `resume` to termin porzucony. |
| `def check_translations(app):` | `def is_translation_complete(application: Application) -> bool:` | Niejasny czasownik `check`; brak prefiksu predykatu. |
| `def delete_fact_from_draft(fact_id):` | `def remove_fact_from_draft(fact_id):` | `delete` zamiast `remove` dla usunięcia z kolekcji w pamięci. |
| `def remove_application(application_id):` | `def delete_application(application_id):` | `remove` zamiast `delete` dla wymazania z bazy. |
| `payload = request.json()` | `cv_draft = request.get_json()` | Zakazane `payload`. |
| `temp_val = a + b` | `total_bullet_count = role_bullet_count + project_bullet_count` | Zakazane `temp`, `val`; zmienne bez znaczenia. |
| `def find_application(application_id) -> Application:` | `def load_application(application_id) -> Application` | `find` MUSI pokazywać możliwość braku; tu wynik jest gwarantowany albo rzuca. |
| `def process(payload):` | `def create_application(cv_draft: CvDraft):` | Podwójna generyczność (`process` bez encji, zakazane `payload`). |
