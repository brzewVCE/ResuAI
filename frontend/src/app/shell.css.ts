import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";
import { space } from "@/styles/tokens/spacing";

export const shell = style({
  minHeight: "100vh",
  background: vars.color.bg.app,
  color: vars.color.text.primary,
  fontFamily: vars.font.family.body,
});

export const navigation = style({
  display: "flex",
  gap: space.lg,
  padding: `${space.sm} ${space.lg}`,
  background: vars.color.bg.surface,
  borderBottom: `1px solid ${vars.color.border.default}`,
  fontSize: vars.font.size.sm,
});

export const main = style({
  maxWidth: "56rem",
  margin: "0 auto",
  padding: space.lg,
});

export const heading = style({
  fontSize: vars.font.size.xl,
  fontWeight: vars.font.weight.semibold,
  margin: 0,
});

export const note = style({
  marginTop: space.sm,
  fontSize: vars.font.size.sm,
  color: vars.color.text.secondary,
});

export const editorStack = style({
  display: "grid",
  gap: space.lg,
});
