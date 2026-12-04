# Styl frontendu

> **Dla kogo:** każdy, kto dotyka wyglądu konsoli albo dokumentu CV
> **Wersja:** 1.0 | przycięte z dokumentów Politrade do skali ResuAI

Dwa narzędzia, dwie odpowiedzialności, nie są zamienne:

- **Tailwind** — kompozycja widoku: layout, spacing, flex, grid, responsywność, drobne style jednorazowe.
- **vanilla-extract** — system wizualny: tokeny, theme contract, warianty komponentów, stany.

## 1. Główna zasada

Tailwind układa, vanilla-extract definiuje wygląd. Mieszanie ich bez powodu jest błędem.

## 2. Kiedy Tailwind

```txt
✅ flex, grid, gap
✅ padding, margin, width, height
✅ modyfikatory responsywne
✅ wyrównanie
✅ layout strony
✅ jednorazowy drobny styl
```

## 3. Kiedy vanilla-extract

```txt
✅ warianty Button, Badge, Dialog
✅ stany Input (focus, invalid, disabled)
✅ tokeny: kolory, typografia, radius, cienie, z-index
✅ kolory semantyczne
✅ wszystko, co ma się powtarzać między ekranami
```

## 4. Tokeny

Jedno źródło: `frontend/src/styles/tokens/` — `colors.ts`, `typography.ts`, `spacing.ts`, `radius.ts`, `shadows.ts`, `z-index.ts`. Theme contract w `frontend/src/styles/theme/contract.css.ts`, motyw bazowy w `base-theme.css.ts`.

Dokument CV czyta te same tokeny co konsola. To jest powód, dla którego podgląd i PDF nie mogą się rozjechać.

## 5. Zakazy

- **R-S1** — kolor inline w komponencie: `style={{ color: "#2563eb" }}` jest błędem. Kolor bierze się z `vars.color.*`.
- **R-S2** — dublowanie wariantu klasami: `<Button class="bg-blue-600 text-white" intent="primary" />` jest błędem. Wariant już to niesie.
- **R-S3** — kolor brandowy z Tailwinda w domenie: `class="text-blue-600"` jest błędem. Albo `tone="info"`, albo `vars.color.semantic.info.fg`.
- **R-S4** — drugi system kolorów w `tailwind.config.ts`. Tailwind dostaje tylko rozszerzenia zgodne z tokenami, nie własną paletę.
- **R-S5** — hardkodowany kolor w assetach i SVG, jeśli mają być theme-aware. Ikony używają `currentColor`.

## 6. Stany i dostępność

Każdy element interaktywny ma `:focus-visible` z `vars.shadow.focus`. Stan `:disabled` bierze `vars.color.action.disabled`. Kontrast tekstu na tle musi przechodzić WCAG AA — przy zmianie tokenów sprawdzasz pary `text`/`bg`, których używasz.

## 7. Gdzie co leży

```txt
frontend/src/styles/
  theme/      contract.css.ts, base-theme.css.ts, dark-theme.css.ts
  tokens/     colors.ts, typography.ts, spacing.ts, radius.ts, shadows.ts, z-index.ts
  global.css.ts
  reset.css
```

Style komponentu shared leżą obok komponentu: `shared/ui/button/button.css.ts`. Style domenowe zostają w domenie; nic nie ląduje w globalnym pliku „na potem”.
