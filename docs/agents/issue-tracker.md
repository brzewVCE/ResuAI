# Issue tracker: Local Markdown

Tickety i specy tego repo żyją jako pliki markdown w `.scratch/`. Pliki są commitowane — historia ticketów jest częścią repo, nie stanem jednej maszyny.

## Konwencje

- Jedna funkcja = jeden katalog: `.scratch/<feature-slug>/`
- Spec: `.scratch/<feature-slug>/spec.md`
- Ticket implementacyjny: jeden plik na ticket, `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numeracja od `01`, nigdy jeden wspólny plik z listą ticketów
- Stan triage: linia `Status:` blisko góry pliku ticketu (role w `triage-labels.md`)
- Komentarze i historia rozmowy: dopisywane na końcu pliku pod nagłówkiem `## Comments`

## Gdy skill mówi „opublikuj w issue trackerze”

Utwórz nowy plik pod `.scratch/<feature-slug>/`, tworząc katalog, jeśli go nie ma.

## Gdy skill mówi „pobierz właściwy ticket”

Przeczytaj plik pod wskazaną ścieżką. Użytkownik zwykle poda ścieżkę albo numer ticketu.

## Operacje wayfindera

Używane przez `/wayfinder`. **Mapa** to plik, a każdy ticket to jej plik podrzędny.

- **Mapa**: `.scratch/<effort>/map.md` (treść: Notes / Decisions-so-far / Fog).
- **Ticket podrzędny**: `.scratch/<effort>/issues/NN-<slug>.md`, numeracja od `01`, pytanie w treści. Linia `Type:` zapisuje typ ticketu (`research`/`prototype`/`grilling`/`task`), linia `Status:` zapisuje `claimed`/`resolved`.
- **Blokady**: linia `Blocked by: NN, NN` blisko góry. Ticket jest odblokowany, gdy każdy wymieniony plik ma `Status: resolved`.
- **Frontier**: przeszukaj `.scratch/<effort>/issues/` po pliki otwarte, odblokowane i nieprzypisane; wygrywa najniższy numer.
- **Claim**: ustaw `Status: claimed` i zapisz, zanim zaczniesz pracę.
- **Resolve**: dopisz odpowiedź pod nagłówkiem `## Answer`, ustaw `Status: resolved`, następnie dopisz wskaźnik kontekstu (skrót + link) do sekcji Decisions-so-far w `map.md`.

## Dlaczego nie GitHub

Remote wskazuje na `github.com/brzewVCE/ResuAI`, ale `gh` nie jest zainstalowany w środowisku pracy, a tickety są tu narzędziem roboczym jednej osoby, nie powierzchnią współpracy. Przejście na GitHub to edycja tego pliku plus `gh auth login` — nic więcej.
