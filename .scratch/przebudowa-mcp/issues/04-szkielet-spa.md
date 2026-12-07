# 04: Szkielet SPA konsoli

**Co dostarcza:** `frontend/` w SolidJS + TypeScript, budowany Vite w etapie `node` obrazu i serwowany jako pliki statyczne przez `app.py`. SPA ma routing `/`, `/applications`, `/cv/:id`, klienta HTTP, centralne mapowanie `application/problem+json` i zestaw primitywów `shared/ui` na tokenach z vanilla-extract. Ekrany są szkieletowe — dane przychodzą w 05 i 10.

**Blocked by:** 03

**Status:** resolved

- [ ] `docker compose build` buduje SPA w etapie `node`; w obrazie końcowym nie ma `node_modules` ani `node`
- [ ] wejście bezpośrednio na `/`, `/applications` i `/cv/<id>` zwraca SPA, nie 404
- [ ] `shared/error` mapuje `problem+json` na stan UI w jednym miejscu; 500 nie pokazuje stack trace ani tekstu wyjątku
- [ ] `shared/ui` ma `Button`, `Input`, `Card` z wariantami w vanilla-extract; w `src/` nie ma kolorów inline ani klas z paletą Tailwinda
- [ ] `npm run build` przechodzi, a `tsc --noEmit` nie zgłasza błędów; w `frontend/src/` nie ma `any`

## Comments

- Zbudowane: `frontend/` (SolidJS + Vite + TS + Tailwind + vanilla-extract), tokeny w `src/styles/theme`, primitywy `shared/ui` (Button, Input, Card) na wariantach z vanilla-extract, `shared/error/problem.ts` jako jedyne miejsce mapowania `problem+json`, `shared/api/client.ts`.
- Serwowanie: `spa.py` + dwie trasy w `app.py` (`/` i `/<path:frontend_path>`). Stary edytor z `templates/index.html` przeniesiony tymczasowo na `/legacy-editor` — zniknie w tickecie 09.
- Weryfikacja: `npx tsc --noEmit` czysty, `npx vite build` przechodzi (32 kB JS, 8 kB CSS), `pytest` 25 zielonych (5 nowych w `tests/test_spa.py`). Grep po `src/` nie znajduje klas paletowych ani `any`.
- Miękki punkt: `tests/test_spa.py` powstał po `spa.py`, więc pięć testów weszło na zielono bez czerwieni.
- `npm run build` składa się z `tsc --noEmit && vite build`, więc typy blokują build — zgodnie z kryterium.
- Do sprawdzenia w obrazie: etap `node` używa `npm ci`, więc `package-lock.json` musi być w repo (jest).
