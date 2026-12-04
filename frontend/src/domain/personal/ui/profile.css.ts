import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";
import { space } from "@/styles/tokens/spacing";

export const form = style({
  display: "grid",
  gap: space.md,
});

export const row = style({
  display: "grid",
  gap: space.sm,
  gridTemplateColumns: "repeat(auto-fit, minmax(12rem, 1fr))",
  alignItems: "end",
});

export const group = style({
  display: "grid",
  gap: space.sm,
  paddingTop: space.md,
  borderTop: `1px solid ${vars.color.border.default}`,
});

export const entry = style({
  display: "grid",
  gap: space.sm,
  padding: space.sm,
  border: `1px solid ${vars.color.border.default}`,
  borderRadius: vars.radius.sm,
});

export const langRow = style({
  display: "grid",
  gap: space.sm,
  gridTemplateColumns: "2.5rem repeat(auto-fit, minmax(12rem, 1fr))",
  alignItems: "center",
});

export const langTag = style({
  fontSize: vars.font.size.sm,
  fontWeight: "600",
  color: vars.color.text.secondary,
  textTransform: "uppercase",
});

export const label = style({
  display: "grid",
  gap: "0.25rem",
  fontSize: vars.font.size.sm,
  color: vars.color.text.secondary,
});

export const actionRow = style({
  display: "flex",
  gap: space.sm,
  paddingTop: space.md,
});

export const problemBox = style({
  padding: space.sm,
  borderRadius: vars.radius.sm,
  background: vars.color.semantic.danger.bg,
  color: vars.color.semantic.danger.fg,
  fontSize: vars.font.size.sm,
});

export const photoBox = style({
  display: "grid",
  gap: space.sm,
  gridTemplateColumns: "auto 1fr",
  alignItems: "center",
});

export const photoPreview = style({
  width: "6rem",
  height: "6rem",
  objectFit: "cover",
  borderRadius: vars.radius.sm,
  border: `1px solid ${vars.color.border.default}`,
});
