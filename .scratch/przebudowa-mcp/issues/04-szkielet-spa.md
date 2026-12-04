# 04: Szkielet SPA konsoli

**Co dostarcza:** `frontend/` w SolidJS + TypeScript, budowany Vite w etapie `node` obrazu i serwowany jako pliki statyczne przez `app.py`. SPA ma routing `/`, `/applications`, `/cv/:id`, klienta HTTP, centralne mapowanie `application/problem+json` i zestaw primitywów `shared/ui` na tokenach z vanilla-extract. Ekrany są szkieletowe — dane przychodzą w 05 i 10.

**Blocked by:** 03

**Status:** ready-for-agent

- [ ] `docker compose build` buduje SPA w etapie `node`; w obrazie końcowym nie ma `node_modules` ani `node`
- [ ] wejście bezpośrednio na `/`, `/applications` i `/cv/<id>` zwraca SPA, nie 404
- [ ] `shared/error` mapuje `problem+json` na stan UI w jednym miejscu; 500 nie pokazuje stack trace ani tekstu wyjątku
- [ ] `shared/ui` ma `Button`, `Input`, `Card` z wariantami w vanilla-extract; w `src/` nie ma kolorów inline ani klas z paletą Tailwinda
- [ ] `npm run build` przechodzi, a `tsc --noEmit` nie zgłasza błędów; w `frontend/src/` nie ma `any`
