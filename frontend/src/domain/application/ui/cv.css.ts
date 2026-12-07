import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";
import { space } from "@/styles/tokens/spacing";

export const sheet = style({
  maxWidth: "48rem",
  margin: "0 auto",
  padding: "2.5rem",
  background: vars.color.bg.surface,
  color: vars.color.text.primary,
  fontFamily: vars.font.family.body,
  lineHeight: vars.font.lineHeight.relaxed,
});

export const headerRow = style({
  display: "flex",
  justifyContent: "space-between",
  alignItems: "flex-start",
  gap: space.lg,
});

export const headerText = style({
  display: "grid",
  gap: space.xs,
});

export const photo = style({
  width: "6rem",
  height: "6rem",
  borderRadius: "50%",
  objectFit: "cover",
  flexShrink: 0,
});

export const name = style({
  fontSize: vars.font.size.xl,
  fontWeight: vars.font.weight.semibold,
  margin: 0,
});

export const contactLine = style({
  fontSize: vars.font.size.sm,
  color: vars.color.text.secondary,
});

export const sectionTitle = style({
  marginTop: space.lg,
  marginBottom: space.sm,
  fontSize: vars.font.size.lg,
  fontWeight: vars.font.weight.semibold,
  borderBottom: `1px solid ${vars.color.border.default}`,
});

export const roleHeader = style({
  display: "flex",
  justifyContent: "space-between",
  gap: space.md,
});

export const roleTitle = style({
  fontWeight: vars.font.weight.semibold,
  margin: 0,
  fontSize: vars.font.size.md,
});

export const roleMeta = style({
  fontSize: vars.font.size.sm,
  color: vars.color.text.secondary,
});

export const bulletList = style({
  margin: `${space.sm} 0 0`,
  paddingLeft: space.lg,
  fontSize: vars.font.size.sm,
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
