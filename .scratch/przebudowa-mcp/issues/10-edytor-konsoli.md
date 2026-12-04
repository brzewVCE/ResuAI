# 10: Edytor danych osobowych i kwalifikacji w konsoli

**Co dostarcza:** drugie wejście obrazu robi to, czego agent nie może: człowiek wpisuje profil osobowy (imię, kontakt, edukacja, certyfikaty, firmy z okresami, zdjęcie) i utrzymuje kwalifikacje (role, fakty, umiejętności, projekty) w SPA. Po zapisie `create_application` scala świeże dane bez restartu kontenera MCP. `/applications` pokazuje listę aplikacji z linkami do PDF.

**Blocked by:** 04, 05

**Status:** ready-for-agent

- [ ] `/` w SPA pokazuje formularze profilu i kwalifikacji wypełnione stanem z `GET /api/personal` i `GET /api/qualification`
- [ ] `POST /api/personal/save` i `POST /api/qualification/save` zapisują i walidują; zły kształt → 400 w formacie `problem+json` z `errors` domenowymi, bez SQL-a w route
- [ ] `POST /api/photo/upload` przyjmuje `png`/`jpg`/`webp`, odrzuca inne rozszerzenia i plik powyżej limitu; zdjęcie jest serwowane z wolumenu, nie z bundla
- [ ] edycja faktu w konsoli jest widoczna w `load_qualification_catalog()` bez restartu procesu MCP
- [ ] `/applications` pokazuje firmę, tytuł prezentowany, datę i link do PDF; dodana trasa `GET /api/health` włącza healthcheck z `compose.yaml`
