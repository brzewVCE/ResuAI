# 02: Katalog kwalifikacji z bazy kwalifikacyjnej

**Co dostarcza:** `load_qualification_catalog()` zwraca wszystko, co agent ma prawo widzieć: role z tytułem oficjalnym i szczeblem, fakty z `qualification_id`, tekstem, tagami i `level`, umiejętności i projekty. Dane pochodzą z `resuai.db` w wolumenie `resuai-qualifications`, zasilanego przez `fixtures/bruce_wayne` + `seed.py`. Pusty katalog przy pustej bazie jest poprawną odpowiedzią, nie błędem.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] świeży wolumen + seed → katalog zawiera role, fakty z czytelnymi `q_NNN`, umiejętności i projekty
- [ ] odpowiedź nie zawiera firmy, okresu, lokalizacji, edukacji, certyfikatów, kontaktu, zdjęcia ani imienia — sprawdzone asercją na klucze
- [ ] `qualification_home()` czyta `RESUAI_QUALIFICATION_HOME` w momencie wywołania; test podstawia katalog tymczasowy i widzi inną bazę
- [ ] UUID v7 powstaje wyłącznie w `core/ids.py`; identyfikatory faktów, umiejętności i projektów są czytelne i stabilne między seedami
- [ ] pusta baza → `status: ok` z pustymi listami
