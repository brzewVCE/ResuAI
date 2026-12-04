# 08: Brak tłumaczenia to błąd, nie ostrzeżenie

**Co dostarcza:** CV angielskie, w którym którykolwiek pokazany element nie ma angielskiej wersji, kończy się twardym błędem `missing_translation` z listą braków — zamiast cichego mixed-language CV. Tłumaczenia faktów i projektów są cache'owane per `(id, language)`, więc dwie aplikacje EN nigdy nie mają dwóch różnych wersji tego samego faktu.

**Blocked by:** 05

**Status:** ready-for-agent

- [ ] draft EN z faktem bez tłumaczenia → `status: error`, `code: missing_translation`, `errors` listuje konkretne pola
- [ ] draft PL nie wymaga żadnych tłumaczeń i przechodzi
- [ ] ten sam fakt użyty w dwóch aplikacjach EN renderuje identyczną treść — cache per `(qualification_id, language)`
- [ ] przyjęty draft EN renderuje PDF w całości po angielsku; brak fallbacku na polski w którymkolwiek polu
- [ ] uzupełnienie tłumaczenia w bazie + `create_cv_revision` daje CV bez braków, a poprzednia rewizja zostaje
