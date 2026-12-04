# ResuAI

Narzędzie lokalne: agent generuje CV pod konkretną ofertę, ResuAI trzyma kwalifikacje, scala je z danymi osobowymi i zapisuje niezmienny rekord każdej aplikacji.

## Kwalifikacje

**Fakt** (`qualification`, `qualification_id`):
Atomowe twierdzenie o tym, co zrobiłeś, przypisane do jednej roli. Najmniejsza jednostka, którą agent może wybrać. Agent może fakt wybrać i przeformułować, nie może go wymyślić. Wartość ID ma postać `q_042`.
_Avoid_: wpis, punkt, bullet, achievement, kwalifikacja (jako nazwa obiektu)

**Rola** (`role`, `role_id`):
Stanowisko w jednej firmie. Niesie tytuł oficjalny i zbiór faktów. Klucz łączący część agenta z częścią człowieka.
_Avoid_: pozycja, wpis w doświadczeniu, job

**Tytuł oficjalny** (`title_official`):
Nazwa stanowiska z umowy albo świadectwa pracy. Niezmienny, jeden na rolę, zawsze w rekordzie aplikacji.
_Avoid_: prawdziwy tytuł, tytuł z CV

**Tytuł prezentowany** (`title_presented`):
Nazwa stanowiska pokazana w CV dla danej oferty. Proponuje agent, zatwierdza użytkownik. Nie może być tytułem regulowanym ani podnosić szczebla bez pokrycia w faktach.
_Avoid_: tytuł docelowy, title

**Umiejętność** (`skill`, `skill_id`):
Pojedyncza kompetencja z nazwą i tagami. Agent wybiera i grupuje, nie tworzy nowych.
_Avoid_: kompetencja, technologia, skill

**Projekt** (`project`, `project_id`):
Opisany projekt z technologiami i tagami. Treść niezmienna, agent wybiera i układa kolejność.
_Avoid_: portfolio, realizacja

**Wytyczne stylu** (`writing_guidelines`):
Tekst czytany przez agenta przed układaniem CV, wpisywany w konsoli i trzymany w `resuai.db`. Jeden dla obu języków: język wynika z draftu. Składa się z `style` (reguły, wymagane — ich brak to błąd `missing_guidelines`) i `context` (notatki użytkownika, opcjonalne; kontekst doboru faktów, nie źródło treści). Hash obu tekstów trafia do `cv_versions`, więc rewizja wie, według jakich reguł powstała.
_Avoid_: prompt, instrukcja, plik z regułami

## Oferta i aplikacja

**Oferta** (`posting`, `posting_id`):
Ogłoszenie o pracę: URL, data zapisu, język, streszczenie wymagań. Treści nie kopiujemy — agent otwiera ofertę sam.
_Avoid_: ogłoszenie, wakat, job description, JD

**Aplikacja** (`application`, `application_id`):
Jedno wysłane CV powiązane z jedną ofertą. Rekord niezmienny: czego użyto, w jakim języku, kiedy.
_Avoid_: podanie, zgłoszenie, wniosek, wysyłka

**Konsola** (`app.py`, UI):
Lokalna strona do wpisywania danych osobowych, podglądu CV i listy aplikacji. Nie mylić z **Aplikacją** (rekrutacyjną).
_Avoid_: aplikacja webowa, front, panel

**Rewizja** (`cv_version`, `revision`):
Kolejna wersja CV w obrębie jednej aplikacji. Poprzednia zostaje, nowa dostaje numer o jeden wyżej.
_Avoid_: wersja, snapshot, zapis

**Kompozycja** (`merged_cv`):
Wynik scalenia kwalifikacji wybranych przez agenta z danymi osobowymi. To, co faktycznie poszło do PDF-a.
_Avoid_: zmergowane CV, final JSON

**Zdarzenie** (`cv_event`):
Zapis w dzienniku tylko do dopisywania: co, kiedy i przez co zostało zmienione. Źródło odtwarzalności rekordów.
_Avoid_: log, audit, historia

## Granica prywatności

**Część kwalifikacyjna** (`resuai.db`):
Wszystko, co agent widzi: fakty, tytuły oficjalne, umiejętności, projekty, tagi.
_Avoid_: dane publiczne, store agenta

**Profil osobowy** (`personal.db`):
Wszystko, czego agent nie widzi nigdy: imię, kontakt, zdjęcie, edukacja, certyfikaty, nazwy firm, okresy zatrudnienia, lokalizacje.
_Avoid_: dane prywatne, PII, dane wrażliwe

**Wolumen kwalifikacji** (`resuai-qualifications`):
Wolumen Dockera z `resuai.db` i `pdf/`. Zamontowany w konsoli i w kontenerze MCP.
_Avoid_: wolumen główny, data volume

**Wolumen profilu osobowego** (`resuai-personal`):
Wolumen Dockera z `personal.db` i `uploads/`. Zamontowany **wyłącznie** w konsoli. Jego brak w kontenerze MCP jest tym, co czyni granicę prywatności fizyczną.
_Avoid_: wolumen prywatny, PII volume

**Brak tłumaczenia** (`missing_translation`):
Błąd zwracany, gdy CV w danym języku wymaga pola, którego użytkownik jeszcze nie przetłumaczył. Twardy błąd, nie ostrzeżenie; EN nigdy nie spada na polski. Tłumaczenia faktów i projektów leżą w `qualification_translations` i `project_translations`, klucz `(id, language)` — ten sam fakt w dwóch aplikacjach EN ma zawsze tę samą treść.
_Avoid_: brakujące pole, warning

**Wpis dwujęzyczny**:
Wpis profilu osobowego, który istnieje w CV w obu językach: nazwa uczelni (PL i EN), tytuł edukacji (PL i EN), opis edukacji (PL i EN), nazwa certyfikatu (PL i EN). Zasada „oba albo żaden”: pola wymagane muszą być wypełnione w obu językach, pola opcjonalne — w obu albo w żadnym. Zapis profilu odrzuca wpis z dziurą w jednym języku (`invalid_payload` ze ścieżką pola), bo CV w tym języku pokazałoby puste miejsce.
_Avoid_: tłumaczenie opcjonalne, pole na później

**Kasowanie roli** (`role_in_use`):
Usunięcie roli jest dwustronne: kasuje `role_private` z profilu i rolę z faktami z katalogu, więc agent przestaje ją widzieć. Rola wskazana przez zapisaną aplikację jest nieusuwalna — odpowiedź 409 `role_in_use` z listą aplikacji, bo rekord aplikacji jest niezmienny. `role_id` zostaje kluczem łączenia i nie pokazuje się w interfejsie; użytkownik rozpoznaje rolę po firmie, okresie i mieście.
_Avoid_: usuwanie firmy, twarde kasowanie, cascade

**Dodawanie roli**:
Nowa firma powstaje w dwóch miejscach naraz: rola w katalogu (UUID v7 nadany przez serwer, szczebel ze słów w tytule oficjalnym) i `role_private` w profilu. Rola bez faktów jest widoczna dla agenta, ale nie da się jej użyć — walidacja wymaga minimum dwóch faktów na rolę, więc fakty dopisuje się w edytorze kwalifikacji.
_Avoid_: dodawanie firmy tylko do profilu, ręczny identyfikator
