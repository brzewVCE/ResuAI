# 11: Testy kontraktu — prywatność i odrzucenia

**Co dostarcza:** kryteria akceptacji 2, 3, 5 i 6 ze specu przestają być deklaracją, a stają się asercjami. Granica prywatności ma test, który padnie przy pierwszym wycieku pola; walidator ma test na każdy kod błędu z tabeli; golden path przechodzi całą drogę od katalogu do rewizji.

**Blocked by:** 08

**Status:** ready-for-agent

- [ ] `tests/test_privacy.py`: żadne z sześciu narzędzi nie zwraca kluczy z listy zakazanej ani pól osobowych (imię, firma, okres, edukacja, certyfikat, kontakt, zdjęcie)
- [ ] `tests/test_privacy.py`: w procesie MCP nie powstaje połączenie z `personal.db` — sprawdzone podstawionym `connect_personal`, które rzuca, jeśli zostanie wywołane
- [ ] `tests/test_validate.py`: każdy kod z tabeli błędów ma test z `code` i `errors`, w tym wymyślony `q_id` i tytuł regulowany
- [ ] golden path: katalog → draft → `create_application` → `load_application` → `create_cv_revision`, wszystko zielone
- [ ] testy działają jednym poleceniem w kontenerze, na katalogach tymczasowych — nie dotykają prawdziwych wolumenów
