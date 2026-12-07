# Domain Docs

Jak skille inżynierskie mają czytać dokumentację domenową tego repo podczas poznawania kodu.

## Zanim zaczniesz poznawać kod, przeczytaj

- **`docs/GLOSSARY.md`** — wspólny język: fakt, rola, tytuł oficjalny i prezentowany, oferta, aplikacja, rewizja. _(Odstępstwo od domyślnego układu: glossary leży w `docs/`, nie w roocie — `docs/` jest jedynym miejscem na dokumenty tego repo, zgodnie z `docs/README.md`.)_
- **`docs/adr/`** — decyzje architektoniczne dotyczące obszaru, w którym pracujesz. Katalog jeszcze nie istnieje; powstaje leniwie przy pierwszej decyzji.
- **`.github/tasks/AGENT_MCP_REDESIGN.md`** — 15 decyzji przebudowy z uzasadnieniami. To nie ADR-y, ale pełni tu ich rolę dla obecnego etapu.

Jeśli któregoś pliku nie ma, **przejdź dalej po cichu**. Nie zgłaszaj braku i nie proponuj tworzenia na zapas. Skill `/domain-modeling` (osiągalny przez `/grill-with-docs` i `/improve-codebase-architecture`) tworzy je, gdy terminy albo decyzje faktycznie się rozstrzygną.

## Układ plików

Repo jedno-kontekstowe (bez `GLOSSARY-MAP.md`, bez monorepo):

```
/
├── AGENTS.md
├── docs/
│   ├── GLOSSARY.md
│   ├── adr/                       ← decyzje systemowe, powstaje leniwie
│   │   ├── 0001-....
│   │   └── 0002-....
│   ├── agents/                    ← ten plik, tracker, etykiety
│   ├── system/
│   ├── standards/
│   └── process/
└── core/, app.py, mcp_server.py   ← kod, gdy powstanie
```

## Używaj słownictwa glossary

Gdy twoja odpowiedź nazywa pojęcie domenowe (w tytule ticketu, propozycji refaktoru, hipotezie, nazwie testu), użyj terminu z `docs/GLOSSARY.md`. Nie dryfuj w stronę synonimów, których glossary wprost unika.

Jeśli pojęcia nie ma w glossary, to sygnał: albo wymyślasz język, którego projekt nie używa (przemyśl), albo jest realna luka (odnotuj dla `/domain-modeling`).

## Zgłaszaj sprzeczności z ADR

Jeśli twoja praca przeczy istniejącej decyzji, powiedz to wprost, zamiast po cichu nadpisywać:

> _Sprzeczne z decyzją A16 (Docker), ale warto otworzyć ponownie, bo…_
