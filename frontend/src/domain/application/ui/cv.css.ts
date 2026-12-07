import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";
import { space } from "@/styles/tokens/spacing";

/** Arkusz A4: ten sam rozmiar w podglądzie i w PDF-ie, więc nic się nie przesuwa przy druku. */
export const sheet = style({
  boxSizing: "border-box",
  width: "210mm",
  minHeight: "297mm",
  margin: "0 auto",
  padding: "40px",
  background: vars.color.bg.surface,
  color: vars.color.text.primary,
  fontFamily: vars.font.family.document,
  fontSize: "11pt",
  lineHeight: "1.6",
  "@media": {
    print: {
      margin: 0,
      boxShadow: "none",
    },
  },
});

export const headerRow = style({
  display: "flex",
  justifyContent: "space-between",
  alignItems: "flex-start",
  gap: "30px",
});

export const headerText = style({
  display: "grid",
  gap: space.xs,
  flex: 1,
});

export const photo = style({
  width: "120px",
  height: "120px",
  borderRadius: "50%",
  objectFit: "cover",
  border: `2px solid ${vars.color.border.default}`,
  flexShrink: 0,
});

export const name = style({
  margin: 0,
  paddingBottom: "0.2em",
  fontSize: "2.5em",
  letterSpacing: "0.1em",
  fontWeight: vars.font.weight.semibold,
  borderBottom: `1px solid ${vars.color.text.secondary}`,
});

export const contactLine = style({
  margin: 0,
  fontSize: "0.95em",
  color: vars.color.text.secondary,
});

export const sectionTitle = style({
  marginTop: "1em",
  marginBottom: "0.25em",
  paddingBottom: "0.1em",
  fontSize: "1.2em",
  fontWeight: vars.font.weight.semibold,
  borderBottom: `1px solid ${vars.color.text.secondary}`,
  breakAfter: "avoid",
});

export const roleHeader = style({
  display: "flex",
  justifyContent: "space-between",
  gap: space.md,
});

export const roleTitle = style({
  margin: 0,
  fontSize: "1em",
  fontWeight: vars.font.weight.semibold,
});

export const roleMeta = style({
  margin: "0.2em 0 0",
  fontSize: "0.9em",
  color: vars.color.text.secondary,
});

export const bulletList = style({
  margin: "0.2em 0 1em",
  paddingLeft: "1.5em",
  fontSize: "0.95em",
});

export const status = style({
  maxWidth: "48rem",
  margin: "0 auto",
  padding: "2.5rem",
  fontSize: vars.font.size.sm,
  color: vars.color.text.secondary,
});

export const printActionBar = style({
  display: "flex",
  gap: space.sm,
  alignItems: "center",
  padding: `${space.sm} ${space.lg}`,
  background: vars.color.bg.surface,
  borderBottom: `1px solid ${vars.color.border.default}`,
  fontSize: vars.font.size.sm,
  "@media": {
    print: {
      display: "none",
    },
  },
});
