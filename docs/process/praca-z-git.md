# Praca z gitem

Projekt jednoosobowy: jeden temat = jeden branch = jeden PR. Recenzentem jest agent (skill `code-review`) albo nikt — dlatego PR ma być czytelny sam z siebie.

## 1. Zasady ogólne

- Nowy temat zaczyna się od brancha i **draft PR od razu**, nawet gdy kod nie jest gotowy.
- Autor odpowiada za doprowadzenie PR-a do merge, nie za „wypchnięcie kodu”.
- Jeden otwarty PR na raz. Kolejny temat zaczyna się po zamknięciu poprzedniego.
- PR, który czeka, ma komentarz: na co czeka i dlaczego nie jest mergowany.
- Zmiana ustalenia w `docs/` idzie w tym samym PR co zmiana kodu, który to ustalenie realizuje.

## 2. Branch

```text
<type>/<short-description>
```

- angielski, małe litery, kebab-case, bez podkreśleń i wielbłąda,
- `type` ten sam co w commicie,
- opis mówi, co branch robi, nie powtarza typu.

Przykład: `feat/mcp-server`, `refactor/split-qualification-and-personal-db`.

Gdy istnieje zgłoszenie w GitHub Issues, dopisz numer na początku: `#12-feat/mcp-server`.

## 3. Commit

Conventional Commits po angielsku:

```text
<type>: <short description>
```

- `type`: `feat` | `fix` | `chore` | `docs` | `refactor` | `test` | `ci` | `perf`; `!` przy zmianie łamiącej (`feat!`),
- krótki opis małą literą, bez kropki na końcu,
- numer zgłoszenia w suffixie, gdy istnieje: `feat: add mcp server (#12)`,
- body tylko wtedy, gdy „dlaczego” nie wynika z tematu; breaking change → footer `BREAKING CHANGE:`.

Przykład: `feat: split personal db from qualification db`.

## 4. Tytuł i opis PR

Tytuł ma ten sam kształt co commit. Opis po polsku, w czterech sekcjach:

```markdown
## Zmiany
Delty: pliki, zachowanie. Nie lista commitów.

## Poza zakresem
Czego recenzent nie ma oczekiwać. Brak pozycji = `brak`.

## Plan testów
Tylko ścieżki faktycznie sprawdzone, z komendą i wynikiem.

## Dokumenty
Które pliki z `docs/` zmienione i dlaczego. Brak zmian = `brak`.
```

## 5. Odbiór

| Obszar | Co sprawdza odbierający |
|---|---|
| Backend | pobiera branch, buduje obraz, przechodzi ścieżkę z Planu testów |
| Kontrakt MCP | `tests/test_validate.py` i `tests/test_privacy.py` przechodzą |
| Dokumentacja | dokument i kod mówią to samo |

- Wynik odbioru to komentarz w PR: `Odbiór: OK` albo lista uwag.
- Self-merge dozwolony po wykonaniu Planu testów; `docs` i `chore` bez wpływu na runtime — od razu.
- Odbierający nie czyta linia po linii. Patrzy na granice zmiany i na to, czy PR robi to, co deklaruje.

## 6. Merge

- **Zawsze rebase, nigdy merge commit** z brancha docelowego.
- Rebase na świeży `main` tuż przed merge; po rebase uruchamiamy testy i build obrazu.
- Konflikty rozwiązujemy przed zgłoszeniem PR-a do merge.
- Wszystkie wątki rozwiązane. Wątek zamyka ten, kto go otworzył.
- Po rebase push `--force-with-lease`. Branch usuwamy po merge.

## 7. Czego nie robimy

- Merge commitów i merge'owania `main` do brancha.
- `git push --force` bez `--force-with-lease`.
- Commitów z danymi osobowymi, `personal.db`, PDF-ami i wolumenami — to nie wchodzi do repo w żadnym wariancie.
- `git add -f` na katalogu danych. Jeśli plik z danymi jest w repo, to błąd konfiguracji, nie wyjątek.
- Tagów i wersjonowania do czasu, gdy coś faktycznie jest wydawane.
