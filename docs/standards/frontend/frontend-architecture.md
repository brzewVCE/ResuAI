# Architektura frontendu

> **Dla kogo:** każdy, kto zmienia `frontend/`
> **Wersja:** 1.0 | przycięte z dokumentów Politrade do skali ResuAI

Konsola to SPA w **SolidJS + TypeScript**, budowane Vite, serwowane statycznie przez `app.py`. Rozmawia z backendem wyłącznie po JSON-ie. Reguły wizualne: [frontend-style.md](frontend-style.md). Assety: [frontend-assets.md](frontend-assets.md).

## 1. Domeny są jednostką organizacyjną

Kod grupujemy po domenie biznesowej, nie po typie technicznym. Domeny ResuAI:

```txt
frontend/src/domain/personal/        # profil osobowy: dane, kontakt, edukacja, certyfikaty, firmy, zdjęcie
frontend/src/domain/qualification/   # role, fakty, umiejętności, projekty, tłumaczenia, wytyczne stylu
frontend/src/domain/application/     # lista aplikacji, odczyt z diffem, rewizje, dokument CV
```

Nie tworzymy `component/`, `service/`, `page/`, `api/` na poziomie całej aplikacji.

## 2. Kontrakt domeny

```txt
frontend/src/domain/<domena>/
  model/       # typy, ID, enumy, kontrakty
  api/         # komunikacja HTTP
  service/     # logika aplikacyjna, mapowanie DTO → model, orkiestracja
  store/       # stan współdzielony domeny
  ui/          # strony domenowe
  component/   # prywatne komponenty domeny
  index.ts     # publiczne API domeny
```

Katalogi modułów w liczbie pojedynczej, zbiory zasobów w mnogiej (`assets/`, `styles/`). Nazwa domeny też w pojedynczej: `domain/application/`, nie `domain/applications/`.

## 3. Granice

- **R-F1** — import między domenami tylko przez `@/domain/<domena>`. Import `@/domain/application/component/CvTable` jest błędem.
- **R-F2** — `shared/` nie zna żadnej domeny: brak importów z `domain/`, brak modeli biznesowych.
- **R-F3** — `app/` składa domeny: routing, shell, provider tree, composition root. Zero logiki biznesowej i zero fetchowania danych domenowych.
- **R-F4** — `api/` robi wyłącznie transport: request, mapowanie payloadu, znajomość endpointu i DTO. Nie renderuje, nie robi redirectów, nie pokazuje toastów.
- **R-F5** — `service/` orkiestruje: woła `api/`, mapuje DTO na model, agreguje. Sam nie wykonuje `fetch`.
- **R-F6** — `ui/` i `component/` nie znają `fetch` ani klienta HTTP. Korzystają z `service/` albo `store/`.
- **R-F7** — `store/` powstaje tylko dla stanu realnie współdzielonego, który przeżywa routing. Lokalny stan formularza zostaje w komponencie; w ResuAI nie ma sesji ani uprawnień, więc store jest wyjątkiem, nie domyślną warstwą.

## 4. Routing

Routing należy do `app/route`. Domeny eksportują strony i strażników, nie definiują globalnego drzewa tras. Trasy ResuAI:

| Ścieżka | Domena | Co pokazuje |
|---|---|---|
| `/` | `personal`, `qualification` | edytor profilu i kwalifikacji |
| `/applications` | `application` | lista aplikacji z linkiem do PDF |
| `/cv/preview` | `application` | podgląd CV: dane osobowe i atrapa treści agenta |
| `/cv/:applicationId` | `application` | dokument CV, ten sam, z którego powstaje PDF |

`/cv/:applicationId` musi działać także przy wejściu z zewnątrz, bo `preview_url` z `create_application` prowadzi dokładnie tutaj, z tokenem w query. Backend serwuje `index.html` dla tej ścieżki.

## 5. Dokument CV i PDF

Podgląd CV i PDF to jedno źródło: Playwright w kontenerze otwiera `/cv/:id` na własnym loopbacku, czeka na znacznik gotowości dokumentu i drukuje PDF. Nie istnieje druga, serwerowa kopia szablonu CV — gdyby istniała, podgląd i PDF rozjechałyby się przy pierwszej zmianie stylu.

Ta sama powłoka rysuje dwa dokumenty: `/cv/:applicationId` (zapisana aplikacja) i `/cv/preview` (profil osobowy plus lorem ipsum w polach, które pisze agent). Różnią się tylko źródłem kompozycji i trasą PDF, więc oba składają się w `CvSheetPage`.

Znacznik gotowości to element z `data-cv-ready` ustawiany po wczytaniu kompozycji. Render bez tego znacznika to błąd `render_failed`, nie PDF z pustymi sekcjami.

Arkusz CV ma stałą geometrię A4 (`210mm`/`297mm`, `11pt`), a `@page` w `global.css` ustawia `size: A4; margin: 0` — marginesy robi padding arkusza, więc podgląd i PDF stoją w tym samym miejscu. Dokument używa własnej rodziny `font.family.document` (Liberation Sans, DejaVu Sans, Arial, fallback `sans-serif`), a nie `body`: `system-ui` dobiera kroj per glif i polskie znaki wychodziły w PDF-ie inną czcionką niż reszta zdania. Wydruk ukrywa chrome aplikacji — nawigację, pasek akcji i tło shella (`@media print` w `shell.css.ts` i `cv.css.ts`), bo do PDF-a ma trafić sam dokument.

## 6. Typowanie

- **R-F8** — `any` jest zakazany. Dozwolone: `unknown` w obsłudze ścieżek błędów, typy generyczne, unie dyskryminowane, dokładne typy DTO.
- **R-F9** — DTO i model domenowy mogą się różnić; mapowanie siedzi w `service/`, nigdy w komponencie.
- **R-F10** — każda domena eksportuje własne typy encji i ID (`ApplicationId`, `QualificationId`). nie powtarza typów z `shared/`.

## 7. Błędy

- **R-F11** — `catch (e) {}` jest błędem. Błąd albo jest obsłużony świadomie, albo leci dalej.
- **R-F12** — mapowanie odpowiedzi `application/problem+json` na stan UI siedzi w jednym miejscu: `shared/error`. `if (status === 404)` rozsiane po komponentach jest błędem. Kształt błędu jest w [../../system/mcp-contract.md](../../system/mcp-contract.md).

## 8. Nazewnictwo plików

```txt
PascalCase.tsx       # komponent
<domena>.service.ts  # serwis domeny
<domena>.api.ts      # transport domeny
kebab-case.ts        # util, model, token
```

## 9. Czego tu nie ma

- **Uwierzytelniania i uprawnień.** Jest jeden użytkownik i jedno urządzenie. Nie ma `RequireAuth`, `PermissionGate` ani roli w kodzie; konsola nasłuchuje wyłącznie na `127.0.0.1`.
- **Wielu organizacji i motywów marki.** Jeden produkt, jedna marka.
- **Internacjonalizacji interfejsu.** Interfejs jest po polsku; `pl|en` dotyczy treści CV i danych w bazie, nie UI.

## 10. Zakazane praktyki

Cross-domain imports przez ścieżkę wewnętrzną. `fetch` w `ui/`. Logika biznesowa w JSX. Komponenty powyżej 500 linii. `shared/` jako skład wszystkiego (`utils2/`, `misc/`, `helper/`).
