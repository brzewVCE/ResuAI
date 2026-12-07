import { createTheme } from "@vanilla-extract/css";

import { vars } from "./contract.css";

export const baseThemeClass = createTheme(vars, {
  color: {
    bg: {
      app: "#f8fafc",
      surface: "#ffffff",
      subtle: "#f1f5f9",
    },
    text: {
      primary: "#0f172a",
      secondary: "#475569",
      inverse: "#ffffff",
      brand: "#2563eb",
    },
    border: {
      default: "#e2e8f0",
      focus: "#2563eb",
    },
    action: {
      primary: "#2563eb",
      primaryHover: "#1d4ed8",
      danger: "#dc2626",
      disabled: "#cbd5e1",
    },
    semantic: {
      success: { bg: "#dcfce7", fg: "#166534" },
      danger: { bg: "#fee2e2", fg: "#991b1b" },
    },
  },
  font: {
    family: {
      body: "Inter, system-ui, sans-serif",
      // Dokument CV musi mieć polskie znaki z jednej rodziny: `system-ui` dobiera kroj per glif
      // i w PDF-ie „ś" wychodzi inną czcionką niż reszta zdania.
      document: '"Liberation Sans", "DejaVu Sans", Arial, Helvetica, sans-serif',
      mono: "JetBrains Mono, monospace",
    },
    size: {
      sm: "0.875rem",
      md: "1rem",
      lg: "1.125rem",
      xl: "1.5rem",
    },
    weight: {
      regular: "400",
      medium: "500",
      semibold: "600",
    },
    lineHeight: {
      normal: "1.5",
      relaxed: "1.7",
    },
  },
  radius: {
    sm: "0.25rem",
    md: "0.375rem",
    lg: "0.5rem",
  },
  shadow: {
    sm: "0 1px 2px rgb(15 23 42 / 0.08)",
    md: "0 4px 12px rgb(15 23 42 / 0.10)",
    focus: "0 0 0 3px rgb(37 99 235 / 0.35)",
  },
  zIndex: {
    overlay: "1200",
    modal: "1300",
  },
});
