# Assety frontendu

> **Dla kogo:** każdy, kto dodaje ikonę, obraz albo font
> **Wersja:** 1.0 | przycięte z dokumentów Politrade do skali ResuAI

Asset jest częścią systemu projektowego, nie plikiem wrzuconym do `public/`.

## 1. Kategorie

```txt
frontend/src/assets/brand/          # logo, favicon, znak
frontend/src/assets/icons/          # ikony aplikacyjne
frontend/src/assets/illustrations/  # empty state, błąd
frontend/src/assets/images/         # obrazy statyczne
frontend/src/assets/fonts/          # tylko gdy licencja albo branding wymaga
```

## 2. `src/assets` kontra `public`

- `src/assets` — asset importowany przez bundler: `import logoUrl from "@/assets/brand/logo.svg"`.
- `public/` — wyłącznie stabilne URL-e: `/favicon.ico`, `/robots.txt`, `/manifest.webmanifest`.

Przypadkowe obrazki nie lądują w `public/`.

## 3. Ikony

- **R-A1** — domena nie importuje paczki ikon sama. Ikona idzie przez `shared/ui/icon`: `<Icon name="application" />`.
- **R-A2** — SVG zoptymalizowany, bez metadanych, bez inline style, z `currentColor` zamiast zaszytego koloru.

## 4. Obrazy

Formaty: AVIF > WebP > PNG/JPEG. Zdjęcia w AVIF/WebP, przezroczystość w WebP/PNG, logo i ikony w SVG. Każdy obraz ma właściwy rozmiar fizyczny i sensowną kompresję.

## 5. Nazwy plików

kebab-case: `cv-empty-state.svg`, `logo-mark.svg`. Nie `IMG_1234.PNG` ani `newLogoFinal2.svg`.

## 6. Ładowanie i alt

Duże obrazy: `loading="lazy" decoding="async"`. Ciężkie ilustracje: `lazy(() => import(...))`. Każdy `<img>` ma świadome `alt`; `alt=""` tylko dla dekoracji.

## 7. Zdjęcie profilowe użytkownika

Zdjęcie wgrywane przez `POST /api/photo/upload` **nie jest assetem bundla**. Leży w wolumenie `resuai-personal`, jest serwowane z backendu pod tokenem, przechodzi walidację MIME (`png`, `jpg`, `webp`) i limit rozmiaru. Nie importujemy go do `src/assets` i nie wstawiamy jako inline SVG.

## 8. Budżety

```txt
logo SVG            < 20 KB
ikona SVG           < 5 KB
ilustracja SVG      < 150 KB
obraz w UI          < 100 KB
plik fontu          < 150 KB na wariant
```

Powyżej budżetu potrzebne uzasadnienie w opisie zmiany.

## 9. Fonty

Preferowane systemowe. Lokalne tylko z znaną licencją, ograniczoną liczbą wariantów i `font-display: swap`. Żadnych fontów z zewnętrznego CDN w runtime.
