# ResuAI

Narzędzie lokalne: agent generuje CV pod konkretną ofertę, ResuAI trzyma kwalifikacje, scala je z danymi osobowymi i zapisuje niezmienny rekord każdej aplikacji.

## Kwalifikacje

**Rola** (`role`):
Wpis katalogu doświadczenia: firma, okres i opis roli pisany przez użytkownika. Struktura CV jest stała — agent dostaje katalog przez `load_role_catalog()` i dopisuje do każdej roli tytuł prezentowany i punkty pod konkretną ofertę, więc firma i data nigdy nie pochodzą od agenta. Pusty katalog to błąd `missing_role_catalog`. Leży w `resuai.db`, bo agent musi go widzieć.
_Avoid_: firma, wpis doświadczenia, employment, pozycja w CV

**Notatka kwalifikacyjna** (`qualification_note`):
Wolny tekst o tym, czego nie ma w katalogu ról: umiejętności, projekty, efekty i kontekst pracy. Agent czyta ją przez `load_qualification_note()`; pusty tekst to błąd `missing_qualification_note`. Firmy, okresy i opisy ról są w katalogu ról, nie tutaj.
_Avoid_: katalog, fakty, kwalifikacje z ID, baza faktów

**Wytyczne stylu** (`writing_guidelines`):
Jeden tekst wpisywany w konsoli jako zwykłe pole, trzymany w `resuai.db`. Agent czyta go przed układaniem CV: opisuje styl i kontekst, nie jest źródłem faktów. Wspólny dla `pl` i `en`, bo język CV wynika z draftu. Pusty tekst to błąd `missing_guidelines`; hash tekstu trafia do `cv_versions`, więc rewizja wie, według jakich reguł powstała.
_Avoid_: prompt, instrukcja, plik z regułami

**Brak tłumaczenia** (`missing_translation`):
Błąd zwracany, gdy CV w danym języku wymaga pola z `personal.db`, którego użytkownik jeszcze nie przetłumaczył. Twardy błąd, nie ostrzeżenie; EN nigdy nie spada na polski.
_Avoid_: brakujące pole, warning

**Wpis dwujęzyczny**:
Wpis profilu osobowego, który istnieje w CV w obu językach: nazwa uczelni (PL i EN), tytuł edukacji (PL i EN), opis edukacji (PL i EN), nazwa certyfikatu (PL i EN). Zasada „oba albo żaden”: pola wymagane muszą być wypełnione w obu językach, pola opcjonalne — w obu albo w żadnym. Zapis profilu odrzuca wpis z dziurą w jednym języku (`invalid_payload` ze ścieżką pola).
_Avoid_: tłumaczenie opcjonalne, pole na później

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
Wynik scalenia treści napisanej przez agenta z notatki z danymi osobowymi z profilu. To, co faktycznie poszło do PDF-a.
_Avoid_: zmergowane CV, final JSON

**Podgląd CV** (`cv_preview`):
Dokument CV bez aplikacji: dane osobowe z profilu plus lorem ipsum w miejscach, które pisze agent. Służy do sprawdzenia układu i pobrania przykładowego PDF-a, zanim powstanie aplikacja. Nie tworzy rewizji ani wiersza w `resuai.db`.
_Avoid_: szablon CV, template, preview

**Zdarzenie** (`cv_event`):
Zapis w dzienniku tylko do dopisywania: co, kiedy i przez co zostało zmienione. Źródło odtwarzalności rekordów.
_Avoid_: log, audit, historia

## Granica prywatności

**Część kwalifikacyjna** (`resuai.db`):
Wszystko, co agent widzi: notatka kwalifikacyjna, tekst wytycznych stylu, aplikacje i rewizje.
_Avoid_: dane publiczne, store agenta

**Profil osobowy** (`personal.db`):
Wszystko, czego agent nie widzi nigdy: imię, kontakt, zdjęcie, edukacja, certyfikaty. Firmy i okresy są w notatce użytkownika, więc agent je zna.
_Avoid_: dane prywatne, PII, dane wrażliwe

**Wolumen kwalifikacji** (`resuai-qualifications`):
Wolumen Dockera z `resuai.db` i `pdf/`. Zamontowany w konsoli i w kontenerze MCP.
_Avoid_: wolumen główny, data volume

**Wolumen profilu osobowego** (`resuai-personal`):
Wolumen Dockera z `personal.db` i `uploads/`. Zamontowany **wyłącznie** w konsoli. Jego brak w kontenerze MCP jest tym, co czyni granicę prywatności fizyczną.
_Avoid_: wolumen prywatny, PII volume

**Brak tłumaczenia** (`missing_translation`):
Błąd zwracany, gdy CV w danym języku wymaga pola z profilu, którego użytkownik jeszcze nie przetłumaczył. Twardy błąd, nie ostrzeżenie; EN nigdy nie spada na polski.
_Avoid_: brakujące pole, warning

**Wpis dwujęzyczny**:
Wpis profilu osobowego, który istnieje w CV w obu językach: nazwa uczelni (PL i EN), tytuł edukacji (PL i EN), opis edukacji (PL i EN), nazwa certyfikatu (PL i EN). Zasada „oba albo żaden”: pola wymagane muszą być wypełnione w obu językach, pola opcjonalne — w obu albo w żadnym. Zapis profilu odrzuca wpis z dziurą w jednym języku (`invalid_payload` ze ścieżką pola), bo CV w tym języku pokazałoby puste miejsce.
_Avoid_: tłumaczenie opcjonalne, pole na później

