import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";
import { space } from "@/styles/tokens/spacing";

export const form = style({
  display: "grid",
  gap: space.md,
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

export const row = style({
  display: "grid",
  gap: space.sm,
  gridTemplateColumns: "repeat(auto-fit, minmax(9rem, 1fr))",
  alignItems: "end",
});

export const factRow = style({
  display: "grid",
  gap: space.sm,
  gridTemplateColumns: "3fr 2fr 5rem auto",
  alignItems: "end",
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

export const textArea = style({
  width: "100%",
  minHeight: "10rem",
  padding: space.sm,
  fontFamily: vars.font.family.body,
  fontSize: vars.font.size.sm,
  color: vars.color.text.primary,
  background: vars.color.bg.surface,
  border: `1px solid ${vars.color.border.default}`,
  borderRadius: vars.radius.sm,
  resize: "vertical",
});

export const fieldLabel = style({
  display: "grid",
  gap: "0.25rem",
  fontSize: vars.font.size.sm,
  color: vars.color.text.secondary,
});

export const roleRow = style({
  display: "grid",
  gap: space.sm,
  gridTemplateColumns: "2fr 1fr 1fr",
  alignItems: "end",
});

export const roleTextArea = style([textArea, { minHeight: "4rem" }]);
