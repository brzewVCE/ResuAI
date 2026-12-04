# 03: `create_application` — walidacja i niezmienny zapis draftu

**Co dostarcza:** agent wysyła draft CV. Walidator albo odrzuca całość z konkretnym kodem błędu i listą wskazówek, albo zapisuje ofertę, aplikację, rewizję 1 i zdarzenie w jednej transakcji. Zapisany draft jest odtwarzalny po restarcie co do znaku. Scalanie z danymi osobowymi i PDF **nie** wchodzą tutaj — to 05 i 06.

**Blocked by:** 02

**Status:** resolved

- [ ] każde odrzucenie z tabeli błędów działa: `unknown_qualification_id`, `regulated_title`, `seniority_mismatch`, `invalid_language`, `empty_experience`, `limit_exceeded` — z kodem i `errors`
- [ ] odrzucony draft nie zostawia śladu w bazie: liczba wierszy w `postings`, `applications`, `cv_versions`, `cv_events` bez zmian
- [ ] przyjęty draft dostaje `application_id` i `cv_version_id` z UUID v7, `revision` = 1, a wiersz `cv_events` powstaje w tej samej transakcji
- [ ] `cv_draft_json` odczytany po ponownym uruchomieniu procesu jest identyczny z wysłanym draftem
- [ ] `title_presented` różny od `title_official` trafia do `warning_list`, a `status` zostaje `ok`

## Comments

- Zbudowane przez TDD na szwie `dispatch_tool_call("create_application")`. 11 testów: happy path, osiem odrzuceń (`unknown_qualification_id` ×2, `regulated_title`, `seniority_mismatch`, `invalid_language`, `empty_experience` ×2, `limit_exceeded`), brak śladu po odrzuceniu, zdarzenie `application_create` w tej samej transakcji, draft odczytany co do znaku.
- Doszedł kod `invalid_payload`, którego nie było w tabeli błędów: R2.3 wymaga sprawdzenia kształtu, a kontrakt nie miał kodu dla brakującego pola. Dopisany do `mcp-contract.md` razem z mapą słów szczebla (`LEVEL_BY_TITLE_KEYWORD`), bo wybór słów to decyzja, nie detal.
- Ostatnie dwa testy (zdarzenie + niezmienność draftu) weszły na zielono bez czerwieni — implementacja już je spełniała. Reszta cykli miała czerwień przed implementacją.
- Poza kryteriami, do 05: `postings.posting_summary` i `applications.current_version_id` są zapisywane, ale jeszcze nic ich nie czyta.
