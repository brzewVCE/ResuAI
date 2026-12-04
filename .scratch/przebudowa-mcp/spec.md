# Spec: przebudowa ResuAI na serwer MCP

Ten katalog trzyma tickety implementacyjne. **Spec nie jest tu kopiowany** — źródła ustaleń leżą w repo i tylko one się liczą:

| Źródło | Co trzyma |
|---|---|
| [../../.github/tasks/AGENT_MCP_REDESIGN.md](../../.github/tasks/AGENT_MCP_REDESIGN.md) | 15 decyzji z uzasadnieniami, docelowa struktura, kolejność etapów, kryteria akceptacji |
| [../../docs/system/architektura.md](../../docs/system/architektura.md) | moduły, kto pisze do której bazy, przepływ od oferty do PDF-a, granica prywatności |
| [../../docs/system/mcp-contract.md](../../docs/system/mcp-contract.md) | 6 narzędzi, payloady, tabela kodów błędów, limity, HTTP konsoli |
| [../../docs/system/docker.md](../../docs/system/docker.md) | obraz, dwa wejścia, wolumeny, `compose.yaml`, `RESUAI_HOST_PORT` |
| [../../docs/standards/backend/python-conventions.md](../../docs/standards/backend/python-conventions.md) | R1–R8: granice modułów, walidacja, wyjątki, UUID v7, logowanie, `cv_events` |
| [../../docs/GLOSSARY.md](../../docs/GLOSSARY.md) | słownictwo: fakt, rola, tytuł prezentowany, aplikacja, rewizja, kompozycja |
| [../../docs/standards/frontend/](../../docs/standards/frontend/frontend-architecture.md) | domeny i warstwy SPA (SolidJS + TS), podział Tailwind/vanilla-extract, assety; decyzja A17 |

Przy rozbieżności wygrywa dokument, nie ten plik i nie ticket.


## Zmiana po wdrożeniu (2026-02)

Katalog kwalifikacji z identyfikatorami został zastąpiony jednym polem tekstowym (notatka kwalifikacyjna). Agent dostaje notatkę przez `load_qualification_note()` i buduje z niej treść CV: doświadczenie z firmą i okresem, umiejętności, projekty. Znika walidacja `unknown_qualification_id` i `seniority_mismatch` oraz cache tłumaczeń per fakt; zostają limity, tytuły regulowane, pary językowe w profilu i niezmienność rekordów. Powód: użytkownik chce wklejać notatki w naturalnym języku zamiast utrzymywać strukturę pod agenta.
