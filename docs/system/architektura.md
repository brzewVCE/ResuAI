# Architektura ResuAI

> **Dla kogo:** każdy, kto zmienia kod ResuAI
> **Wersja:** 1.0 | uzgodnione z projektem przebudowy na MCP

Ten dokument mówi, które moduły istnieją, kto do czego pisze i jak wygląda przepływ od oferty do PDF-a. Kontrakt narzędzi MCP jest w [mcp-contract.md](mcp-contract.md). Standardy kodu są w [../standards/backend/python-conventions.md](../standards/backend/python-conventions.md).

Odpowiedź jest zawsze synchroniczna. Nie ma kolejki, workera ani schedulera. Nie ma klienta LLM ani klucza API — myślenie robi agent wywołujący narzędzia MCP.

## Mapa modułów

```mermaid
flowchart LR
  Agent([agent: Claude Code / Cursor / Vibe])
  Browser([przeglądarka])
  Spa["SPA SolidJS\nbuild z frontend/"]
  MCP["kontener mcp\ndocker run -i --network none"]
  Console["kontener console\nFlask, 127.0.0.1:$RESUAI_HOST_PORT"]
  Core["core/\ndb · qualification · application · personal · merge · preview · render · validate · guidelines · ids"]
  Qual[("wolumen resuai-qualifications\n/data: resuai.db, pdf/")]
  Pers[("wolumen resuai-personal\n/personal: personal.db, uploads/")]

  Agent <-->|stdio| MCP
  Browser <-->|HTTP| Spa
  Spa <-->|JSON| Console
  MCP --> Core
  Console --> Core
  Core --> Qual
  Console --> Pers
```

## Kto do czego pisze

| Magazyn | Kto czyta | Kto zapisuje |
|---|---|---|
| `resuai.db` (wolumen `resuai-qualifications`, w kontenerze `/data`) | proces MCP, konsola | proces MCP (aplikacje, rewizje, zdarzenia), konsola (katalog ról, notatka, wytyczne) |
| `personal.db` (wolumen `resuai-personal`, w kontenerze `/personal`) | **wyłącznie konsola** | wyłącznie konsola |
| `/data/pdf/` | konsola, proces MCP (ścieżka) | `core/render.py` |
| `/personal/uploads/` | konsola | konsola |

Proces MCP nie ma zamontowanego wolumenu `resuai-personal` i nie importuje modułów, które znają `personal.db`. Połączenie z `personal.db` należy do `app.py`, nie do `core/db.py` w wariancie używanym przez MCP. Obraz, porty i podłączenie agenta są w [docker.md](docker.md).

## Przepływ: od oferty do PDF-a

```text
1. Użytkownik podaje agentowi URL oferty. Agent otwiera ją sam — ResuAI nie pobiera treści.
2. Agent: load_writing_guidelines(language) + load_qualification_note() + load_role_catalog() — wszystkie trzy czytają `resuai.db`
3. Agent układa CV: wybiera fakty, kolejność, projekty, grupy umiejętności, proponuje tytuły prezentowane.
4. Agent: create_application(cv_draft)
5. core/validate.py odrzuca albo przepuszcza cały draft.
6. core/merge.py dokłada do treści agenta dane z personal.db: imię, kontakt, edukację, certyfikaty i zdjęcie.
7. core/render.py: HTML (document.css) → PDF (Playwright) → zapis w /data/pdf/.
8. Zapis: postings, applications, cv_versions, cv_events.
9. Odpowiedź: application_id, cv_version_id, preview_url, pdf_path.
```

Doświadczenie jest strukturą użytkownika: firmy i okresy leżą w katalogu ról (`resuai.db`), a agent dopisuje do każdej roli tytuł i punkty pod ofertę. Każda rola katalogu musi wystąpić w CV, więc doświadczenie nie wypada; kolejność narzuca serwer, sortując po `period_start` malejąco. Firma i okres trafiają do zapisanego draftu, więc późniejsza zmiana katalogu nie przepisuje historii.

Ponowny render po uzupełnieniu danych osobowych to `create_cv_revision(application_id)`: nowa rewizja, stara zostaje.

## Frontend

Konsola jest SPA w SolidJS + TypeScript, budowanym Vite w etapie `node` obrazu i serwowanym jako pliki statyczne przez `app.py`. Rozmawia z backendem wyłącznie po JSON-ie, z wyjątkiem dwóch rzeczy: `index.html` dla tras SPA oraz pliku PDF.

Podgląd CV i PDF mają jedno źródło wyglądu. Playwright otwiera `/cv/{application_id}` na loopbacku kontenera, czeka na znacznik `data-cv-ready` i drukuje PDF. Druga, serwerowa kopia szablonu CV nie istnieje — rozjechałaby się z podglądem przy pierwszej zmianie stylu. Reguły frontendu: [../standards/frontend/frontend-architecture.md](../standards/frontend/frontend-architecture.md).

## Granica prywatności

Trzy warstwy, każda niezależna:

1. **Brak kodu.** `mcp_server.py` i moduły `core/` używane przez MCP nie otwierają `personal.db`.
2. **Brak wolumenu.** Dane osobowe leżą w wolumenie `resuai-personal`, którego kontener MCP nie ma zamontowanego; repo i host nie zawierają `personal.db`.
3. **Test kontraktu.** `tests/test_privacy.py` sprawdza, że żadne narzędzie MCP nie zwraca zakazanych kluczy i że w procesie MCP nie powstaje połączenie z `personal.db`.

Naruszenie którejkolwiek warstwy to błąd blokujący, nie uwaga w review.

## Czego tu nie ma

- Klienta LLM, klucza API, promptów wysyłanych do modelu. Reguły stylu to plik czytany przez agenta.
- Mikroserwisów, kolejek, workerów. Jedna maszyna, jeden użytkownik, odpowiedź synchroniczna.
- Pobierania ofert z sieci. Agent ma przeglądarkę, ResuAI dostaje URL.
- Uwierzytelniania w konsoli. Nasłuch wyłącznie na `127.0.0.1` z losowym portem i tokenem w URL-u podglądu.
